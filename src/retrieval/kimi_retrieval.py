"""Optimized arm. Resolve scope before scoring. Preserve passage and source identities."""
import json
import os
import re
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from .hybrid_retriever import sha256
from .jina_reranker import JinaReranker
from .legal_filters import ALIASES, ARTICLE, CLAUSE, DATE, document_number, filter_indices, parse_filters
from .legal_retriever import (LegalRetriever, conditional_topic_supported, legal_query_paraphrase,
                              parse_reference_pairs)

INDEX = {"model_id": "google/embeddinggemma-2", "model_revision": "914f7f89142e33e77833254d9c9b90c3cef7303b",
         "query_prefix": "task: search result | query: ", "document_prefix": "title: none | text: ",
         "dimension": 768, "l2_normalized": True, "dtype": "float32", "source_chunk_count": 6405,
         "vector_count": 6415, "corpus_version": "legal_f64d025715f6b133"}
SMOKE = "Quyền đối với thửa đất liền kề bao gồm quyền về lối đi, cấp nước, thoát nước."
TOPICS = {
    "Điều kiện": r"\b(?:điều kiện|đáp ứng|đủ điều kiện|phải có)\b",
    "Hạn chế và ngoại lệ": r"\b(?:hạn chế|ngoại lệ|bị cấm|không được|trừ trường hợp|giới hạn)\b",
    "Thủ tục": r"\b(?:thủ tục|trình tự|các bước|hồ sơ)\b",
}
SOURCE_TOPICS = {**TOPICS, "Thủ tục": r"\b(?:thủ tục|trình tự|các bước|hồ sơ|giấy tờ|giấy phép|văn bản|thông báo|nghiệm thu)\b"}


def contract_template(metadata):
    """Identify blank contract clauses, not every OCR article candidate."""
    text = metadata.get("text", "")
    return (metadata.get("chunk_type") == "article_candidate"
            and (metadata.get("document_type") == "decree"
                 or metadata.get("document_id", "").startswith("decree_")
                 or bool(metadata.get("appendix_of")))
            and bool(re.search(r"\bhợp\s+đ.ng\s+này\b", text, re.I))
            and bool(re.search(r"\.{3}|…", text)))
LITERAL = re.compile(r"^(?:(?:xin|hãy|vui lòng|cho tôi|chỉ)\s+)*(?:trích(?: dẫn)?(?: nguyên văn)?|"
                     r"chép(?: lại)? nguyên văn|nguyên văn|hiển thị nguyên văn|cho xem nguyên văn)"
                     r"\s+(?:(?:toàn bộ|đầy đủ|nội dung|của)\s+)*(?:điều|khoản)\s+\d+", re.I)
VALIDITY = re.compile(r"\b(?:hiệu lực|hiện tại|còn áp dụng|hết hạn áp dụng|bị thay thế|bị bãi bỏ)\b", re.I)
CROSS = re.compile(r"\b(?:so sánh|đối chiếu|phân biệt|khác nhau|mâu thuẫn|kết hợp)\b", re.I)
LOCAL_REF = re.compile(r"\b(?:khoản\s+(\d+)\s+)?điều\s+(\d+[a-z]?)\s+(?:của\s+)?"
                       r"(?:luật|bộ luật|nghị định|nghị quyết)\s+này\b", re.I)
TRANSACTION = re.compile(r"\b(?:chuyển nhượng|thế chấp|cho thuê|mua bán|tặng cho|thừa kế|góp vốn)\b", re.I)


def literal_only(question):
    # Accept only a plain locator. Any extra task or point request needs interpretation.
    text = question.strip().rstrip(" .?!")
    if not LITERAL.match(text):
        return False
    rest = LITERAL.sub("", text, count=1)
    for pattern, _, _ in ALIASES:
        rest = pattern.sub("", rest)
    rest = re.sub(r"\b(?:điều|khoản|nghị định|nghị quyết|luật|số|năm|của|theo)\b", "", rest, flags=re.I)
    return bool(re.fullmatch(r"[\d\s,./-]*(?:(?:QH\d+|NĐ-CP))?", rest, re.I))


def validate_index(hybrid):
    if any(hybrid.manifest.get(k) != v for k, v in INDEX.items()):
        raise ValueError("index_contract_mismatch")
    path = Path("data/processed/chunks_legal.jsonl")
    if sha256(path) != hybrid.manifest["corpus_input_sha256"]:
        raise ValueError("corpus_changed")
    cursor = 0
    parents = set()
    with path.open() as stream:
        for index, line in enumerate(stream):
            chunk = json.loads(line)
            if chunk["chunk_id"] in parents:
                raise ValueError("duplicate_parent")
            parents.add(chunk["chunk_id"])
            offset = 0
            count = hybrid.metadata[cursor]["passage_count"]
            for part in range(count):
                row = hybrid.metadata[cursor]
                if (row["source_chunk_index"] != index or row["passage_index"] != part
                        or row["passage_count"] != count or row["embedding_char_start"] != offset
                        or row["embedding_char_end"] <= offset
                        or any(row.get(key) != value for key, value in chunk.items())):
                    raise ValueError("invalid_passage_mapping")
                offset = row["embedding_char_end"]
                cursor += 1
            if offset != len(chunk["text"]):
                raise ValueError("incomplete_parent")
    if len(parents) != 6405 or cursor != len(hybrid.metadata) or cursor != 6415:
        raise ValueError("index_counts")


def classify(question, filters):
    if filters.get("as_of_date") or VALIDITY.search(question):
        return "validity"
    if len(filters.get("article_numbers", [])) > 1 or len(parse_reference_pairs(question) or []) > 1:
        return "multi"
    if filters.get("clause") or CLAUSE.search(question):
        return "clause"
    if filters.get("article_numbers") or ARTICLE.search(question):
        return "article"
    return "multi" if len(topics(question)) > 1 else "semantic"


def topics(question):
    return [name for name, pattern in TOPICS.items() if re.search(pattern, question, re.I)]


def group(label, indices, direct, branches, **extra):
    return dict(label=label, indices=indices, direct=direct, branches=branches, **extra)


class GroupRetriever:
    def __init__(self, *, warm=True):
        self.base = LegalRetriever()
        self.h = self.base.hybrid
        validate_index(self.h)
        self.articles = {}
        for index, meta in enumerate(self.h.metadata):
            key = (meta["document_id"], meta["version_id"], str(meta["article_number"]).lower())
            self.articles.setdefault(key, []).append(index)
        self.encoder_lock = threading.Lock()
        self.jina_lock = threading.Lock()
        self.parallel = int(os.getenv("KIMI_PARALLEL_GROUPS", "2"))
        if self.parallel not in (1, 2):
            raise ValueError("KIMI_PARALLEL_GROUPS phải là 1 hoặc 2")
        self.dense_ready = False
        self.template_indices = {i for i, row in enumerate(self.h.metadata) if contract_template(row)}
        if warm:
            self.warmup()

    def source_indices(self, question, indices):
        if re.search(r"\b(?:mẫu\s+hợp\s+đ.ng|phụ\s+lục|biểu\s+mẫu)\b", question, re.I):
            return list(indices)
        return [i for i in indices if i not in self.template_indices]

    def warmup(self):
        from huggingface_hub import hf_hub_download
        for name, digest in (("tokenizer.json", "4d777ef5bdc1aa36227abdfb77c3e49e7b9c892d16e1b6bda41c393504828be4"),
                             ("tokenizer_config.json", "17bd5d6e9364ca49a534e1502076593317c298d4a663623091ed45388f004874")):
            path = hf_hub_download(INDEX["model_id"], name, revision=INDEX["model_revision"], local_files_only=True)
            if sha256(Path(path)) != digest:
                raise ValueError("tokenizer_mismatch")
        ranked, _ = self.h.dense_search(self.h.encode_query(SMOKE), 5)
        if not any(r["metadata"]["document_id"] == "land_law_2024"
                   and str(r["metadata"]["article_number"]) == "29" for r in ranked):
            raise ValueError("dense_smoke_failed")
        self.h._build_bm25()
        self.dense_ready = True

    def _rank(self, query, allowed, technical):
        branches = ["B"]
        with ThreadPoolExecutor(max_workers=1) as pool:
            lexical = pool.submit(self.h.bm25_search, query, 15, allowed, by_passage=True) if technical else None
            with self.encoder_lock:
                started = time.monotonic()
                vector = self.h.encode_query(query)
                embed_ms = (time.monotonic() - started) * 1000
            rows, _ = self.h.dense_search(vector, 15, allowed, by_passage=True)
            if lexical:
                rows = self.h.fuse(rows, lexical.result()[0], 10, rrf_k=60, by_passage=True)
                branches.extend(["A", "C"])
        rerank_ms = 0
        if (technical and len(rows) > 1 and rows[1]["score"] >= rows[0]["score"] * .96
                and self.base._article_key(rows[0]["metadata"]) != self.base._article_key(rows[1]["metadata"])):
            with self.jina_lock:
                started = time.monotonic()
                try:
                    if os.getenv("KIMI_JINA", "1") == "0":
                        branches.append("D_disabled")
                    else:
                        if self.base.reranker is None:
                            self.base.reranker = JinaReranker()
                        rows, _ = self.base.reranker.rerank(query, rows, top_k=5)
                        branches.append("D")
                except Exception:
                    branches.append("D_failed")
                rerank_ms = (time.monotonic() - started) * 1000
        return rows, branches, embed_ms, rerank_ms

    def _semantic(self, question, topic, allowed):
        query = f"{topic}. {question}" if topic else question
        technical = bool(re.search(r"\d|quyền sử dụng|thửa đất|thế chấp|chuyển nhượng|giấy chứng nhận|"
                                   r"bồi thường|tái định cư|chung cư|bất động sản|địa chính", query, re.I))
        elapsed, rerank, branches, direct = 0, 0, [], []
        for attempt in range(2):
            if attempt:
                branches.append("E")
                normalized = legal_query_paraphrase(" ".join(question.split()))
                # Keep the original negations, references and dates verbatim on the retry.
                query = question + (" " + normalized if normalized != question else "")
                if topic:
                    query += " " + topic
            ranked, route, embed, ms = self._rank(query, allowed, technical)
            branches.extend(route)
            elapsed += embed
            rerank += ms
            for row in ranked:
                meta = row["metadata"]
                text = " ".join(meta["text"].split())
                if meta["chunk_type"] == "article_intro" or not conditional_topic_supported(question, text):
                    continue
                if topic and not re.search(SOURCE_TOPICS[topic], text, re.I):
                    continue
                if direct and row["score"] < .90 * direct[0]["score"]:
                    break
                direct.append(row)
            if direct:
                break
        keys = {self.base._article_key(r["metadata"]) for r in direct}
        indices = [i for i in allowed if self.base._article_key(self.h.metadata[i]) in keys]
        return group(topic or "Nội dung", indices, [r["vector_index"] for r in direct], branches,
                     embed_ms=elapsed, rerank_ms=rerank)

    def _link_references(self, groups, filters, whole, question=""):
        """Follow explicit, one-hop same-document references only. Never cross versions."""
        missing, linked_articles = [], set()
        for g in groups:
            linked = set()
            for i in g["direct"]:
                row = self.h.metadata[i]
                for clause, number in LOCAL_REF.findall(row["text"]):
                    number = number.lower()
                    if number == str(row["article_number"]).lower():
                        continue
                    key = (row["document_id"], row["version_id"], number)
                    candidates = self.source_indices(question, self.articles.get(key, []))
                    if (not candidates or len({self.base._article_key(self.h.metadata[n]) for n in candidates}) != 1
                            or clause and not any(self.h.metadata[n]["clause"] == clause for n in candidates)):
                        missing.append(f"Điều {number} ({row['document_number']})")
                        continue
                    linked_articles.add(number)
                    linked.update(n for n in candidates if whole or not clause
                                  or self.h.metadata[n]["clause"] in (None, clause))
            if linked:
                g["indices"] = sorted(set(g["indices"]) | linked)
                g["branches"].append("linked")
        if linked_articles and filters["article_numbers"]:
            filters["article_numbers"] = list(dict.fromkeys(filters["article_numbers"] + sorted(linked_articles)))
        return list(dict.fromkeys(missing))

    def _exact(self, pairs, allowed, literal):
        groups = []
        for pair in pairs:
            article, clause = pair["article_number"], pair.get("clause")
            indices = [i for i in allowed if str(self.h.metadata[i]["article_number"]).lower() == article
                       and (not pair.get("document_id") or self.h.metadata[i]["document_id"] == pair["document_id"])
                       and (not pair.get("document_number") or
                            document_number(self.h.metadata[i]["document_number"]) == pair["document_number"])]
            if len({self.base._article_key(self.h.metadata[i]) for i in indices}) > 1:
                return None
            direct = [i for i in indices if not clause or self.h.metadata[i]["clause"] == clause]
            if clause:
                text = " ".join(self.h.metadata[i]["text"] for i in direct)
                linked = set(re.findall(r"\bkhoản\s+(\d+)\s+(?:của\s+)?[Đđ]iều này", text, re.I))
                indices = direct if literal else [i for i in indices if i in direct
                    or self.h.metadata[i]["clause"] in linked | {None}
                    or re.search(rf"\bkhoản\s+{clause}\s+[Đđ]iều này\b", self.h.metadata[i]["text"], re.I)]
                if not literal and not linked.issubset({self.h.metadata[i]["clause"] for i in indices}):
                    direct = []
            label = f"Điều {article}" + (f" khoản {clause}" if clause else "")
            groups.append(group(label, indices, direct, ["metadata"]))
        return groups

    def search(self, question, as_of_date=None):
        def blocked(status, reason, missing=()):
            return dict(status=status, reason=reason, results=[], filters=filters, groups=[],
                        missing=list(missing), kind=kind, corpus_version=INDEX["corpus_version"],
                        configuration="C", elapsed_seconds={})
        try:
            # A dated "còn hiệu lực không" refers to that date, not the server's current day.
            scope_question = (re.sub(r"\bcòn hiệu lực\b", "hiệu lực", question, flags=re.I)
                              if as_of_date or DATE.search(question) else question)
            filters = parse_filters(scope_question, as_of_date=as_of_date)
        except ValueError:
            filters = {"status": "needs_clarification", "reason": "Ngày tra cứu không hợp lệ"}
        kind = classify(question, filters)
        if filters["status"] != "ok":
            return blocked(filters["status"], filters["reason"])
        for pattern, _, number in ALIASES:
            match = pattern.search(question)
            year = re.match(r"\s+(?:năm\s+)?(\d{4})\b", question[match.end():], re.I) if match else None
            if year and year[1] != number.split("/")[1]:
                return blocked("needs_clarification", "Cần xác nhận đúng năm và số văn bản.")
        if kind == "validity" and not filters["as_of_date"]:
            return blocked("temporal_verification_required", "Cần xác định ngày áp dụng và hiệu lực của điều khoản.")
        pairs = parse_reference_pairs(question)
        if pairs is None:
            return blocked("needs_clarification", "Vui lòng ghi rõ từng cặp khoản và điều.")
        # Filter before both ranking branches. Keep sibling clauses for linked exceptions.
        scope_filters = {**filters, "clause": None}
        allowed, scope = filter_indices(self.h.metadata, self.h.documents, scope_filters)
        if scope["status"] != "ok":
            return blocked(scope["status"], scope.get("reason") or "Không có căn cứ trong phạm vi yêu cầu.")
        allowed = self.source_indices(question, allowed)
        articles = filters["article_numbers"]
        literal = bool(articles and literal_only(question))
        if articles:
            if not pairs:
                pairs = [dict(article_number=a) for a in articles]
            if {p["article_number"] for p in pairs} != set(articles):
                return blocked("needs_clarification", "Hãy ghi rõ từng điều và khoản cần đối chiếu.")
            groups = self._exact(pairs, allowed, literal)
            if groups is None:
                return blocked("needs_clarification", "Có nhiều văn bản hoặc phiên bản. Vui lòng ghi rõ số hiệu.")
        else:
            if not self.dense_ready:
                return blocked("insufficient_evidence", "Nhánh tìm kiếm ngữ nghĩa chưa sẵn sàng.")
            labels = topics(question) or [None]
            if re.search(r"\b(?:giao dịch|trường hợp|việc) này\b", question, re.I) and not TRANSACTION.search(question):
                return blocked("needs_clarification", "Vui lòng nêu rõ giao dịch và thời điểm áp dụng.")
            with ThreadPoolExecutor(max_workers=self.parallel) as pool:
                groups = list(pool.map(lambda label: self._semantic(question, label, allowed), labels))
            # An exception can be a sibling clause of another group's direct source.
            # Recheck applicability on full articles, not just the top scoring passages.
            subjects = {term.lower() for term in TRANSACTION.findall(question)}
            pool_indices = sorted({i for g in groups for i in g["indices"]})
            for g in groups:
                if not subjects or g["label"] not in TOPICS:
                    continue
                direct = []
                for i in pool_indices:
                    row = self.h.metadata[i]
                    text = " ".join(row["text"].lower().split())
                    if (row["chunk_type"] != "article_intro" and re.search(SOURCE_TOPICS[g["label"]], text)
                            and subjects.intersection(TRANSACTION.findall(text))):
                        direct.append(i)
                keys = {self.base._article_key(self.h.metadata[i]) for i in direct}
                g.update(direct=direct, indices=[i for i in pool_indices if self.base._article_key(self.h.metadata[i]) in keys])
        missing = [g["label"] for g in groups if not g["direct"]]
        full = bool(articles and all(not p.get("clause") for p in pairs))
        if not literal and not missing:
            missing.extend(self._link_references(groups, scope_filters, full, question))
        if missing:
            return {**blocked("insufficient_evidence", "Thiếu căn cứ cho " + ", ".join(missing), missing),
                    "groups": groups}
        indices = [i for g in groups for i in g["indices"]]
        if filters["as_of_date"]:
            permitted, _ = filter_indices(self.h.metadata, self.h.documents, scope_filters)
            if not set(indices).issubset(permitted):
                return blocked("temporal_verification_required", "Chưa xác minh hiệu lực của căn cứ dẫn chiếu.")
        result = self.base._answer_scope_result(question, scope_filters, indices, as_article_parents=full)
        result.update(kind=kind, literal=literal, groups=groups, configuration="C",
                      retrieval_route="metadata" if articles else "group_search")
        return result
