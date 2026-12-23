"""Legal retrieval modes A/B/C/D with provenance and temporal gating."""

import argparse
import hashlib
import json
import re
from statistics import median

from .hybrid_retriever import HybridRetriever, tokenize
from .jina_reranker import JinaReranker
from .legal_filters import DOCUMENT_NUMBER, SHORT_DECREE, ALIASES, document_number, filter_indices, parse_filters


def requested_documents(question):
    numbers = list(dict.fromkeys(document_number(value) for value in DOCUMENT_NUMBER.findall(question)))
    numbers.extend(number for number in (f"{part}/{year}/NĐ-CP" for part, year in SHORT_DECREE.findall(question))
                   if number not in numbers)
    named = [(doc_id, number) for pattern, doc_id, number in ALIASES if pattern.search(question)]
    return numbers, named


def conditional_topic_words(question):
    topic = re.sub(r"\b(?:khoản|điều)\s+\d+[a-z]?\b", " ", question, flags=re.I)
    topic = SHORT_DECREE.sub(" ", DOCUMENT_NUMBER.sub(" ", topic))
    for pattern, _, _ in ALIASES:
        topic = pattern.sub(" ", topic)
    return set(tokenize(topic)) - {
        "theo", "quy", "định", "gì", "về", "là", "của", "và", "trong", "luật", "số", "nào",
        "những", "được", "đối", "với", "thế", "ra", "sao", "khi", "thì", "có", "áp", "dụng", "như", "một", "các",
        "hay", "hoặc", "nêu", "nghĩa", "hỏi", "biết", "cho", "tôi", "xin", "giải", "thích", "vui", "lòng", "trả", "lời"}


def conditional_topic_supported(question, text):
    words = conditional_topic_words(question)
    source = tokenize(text)
    if len(words) == 1:
        return bool(words.intersection(source))
    query = [word for word in tokenize(question) if word in words]
    return bool(set(zip(query, query[1:])).intersection(zip(source, source[1:])))


def legal_query_paraphrase(question):
    # shortcut: two reviewed legal paraphrases; extend only with new labeled examples.
    question = re.sub(r"\bphải\s+làm\s+gì\b", "có trách nhiệm gì", question, flags=re.I)
    return re.sub(r"\bnhà\s+chưa\s+xây\s+xong\b", "nhà hình thành trong tương lai", question, flags=re.I)


def parse_reference_pairs(question):
    """Return explicit Khoản–Điều pairs, or None for ambiguous numeric shorthand."""
    if (re.search(r"\b(?:khoản|điều)\s+\d+[a-z]?\s*(?:đến|tới|[-–])\s*(?:(?:khoản|điều)\s*)?\d+", question, re.I)
            or re.search(r"\b(?:khoản|điều)\s+\d+[a-z]?\s*(?:,|và|hoặc)\s*\d+\b", question, re.I)):
        return None
    articles = list(dict.fromkeys(re.findall(r"\bđiều\s+(\d+[a-z]?)\b", question, re.I)))
    clauses = list(dict.fromkeys(re.findall(r"\bkhoản\s+(\d+)\b", question, re.I)))
    if not articles:
        return []
    # Consume each pair once. In "khoản 5 Điều 23, khoản 1 Điều 25" the middle
    # "Điều 23, khoản 1" must not become an additional, overlapping reference.
    pattern = (r"\bkhoản\s+(\d+)\s*,?\s*điều\s+(\d+[a-z]?)\b|"
               r"\bđiều\s+(\d+[a-z]?)\s*,?\s*khoản\s+(\d+)\b")
    matches = [(m.start(), m.end(), (m[2] or m[3]).lower(), m[1] or m[4])
               for m in re.finditer(pattern, question, re.I)]
    clause_mentions = re.findall(r"\bkhoản\s+\d+\b", question, re.I)
    def scope(text):
        numbers, named = requested_documents(text)
        if len(numbers) == 1 and all(number == numbers[0] for _, number in named):
            return {"document_number": numbers[0]}
        if not numbers and len(named) == 1:
            return {"document_id": named[0][0]}
        return {}
    global_scope = scope(question)
    if len(clause_mentions) != len(matches):
        if len(articles) == 1 and clauses and global_scope:
            return [{"article_number": articles[0].lower(), "clause": clause, **global_scope} for clause in clauses]
        return None
    pairs = []
    for index, (_, end, article, clause) in enumerate(matches):
        tail = question[end:matches[index + 1][0] if index + 1 < len(matches) else len(question)]
        pair = {"article_number": article, "clause": clause, **(scope(tail) or global_scope)}
        if pair not in pairs:
            pairs.append(pair)
    return pairs


class LegalRetriever:
    def __init__(self, index_dir="data/processed/embeddinggemma2/legal_f64d025715f6b133", *, query_cache_dir=None):
        self.hybrid = HybridRetriever(index_dir=index_dir, query_cache_dir=query_cache_dir)
        self.reranker = None

    def search(self, question, *, configuration="B", top_k=5, as_of_date=None,
               document_id=None, version_id=None, rrf_k=60, prefer_exact=False):
        if configuration not in {"A", "B", "C", "D", "E"}:
            raise ValueError("configuration must be A, B, C, D or E")
        mode = {"A": "bm25", "B": "dense", "C": "hybrid", "D": "hybrid", "E": "dense"}[configuration]
        search_query = legal_query_paraphrase(question) if configuration == "E" else question
        result = self.hybrid.search(search_query, mode=mode,
                                    top_k=top_k if top_k is None or (prefer_exact and mode == "dense") else 20,
                                    as_of_date=as_of_date, document_id=document_id,
                                    version_id=version_id, rrf_k=rrf_k, prefer_exact=prefer_exact)
        result["configuration"] = configuration
        result["search_query"] = search_query
        if (configuration == "D" and result["status"] == "ok" and result["results"]
                and result.get("retrieval_route") != "exact_reference"):
            if self.reranker is None:
                self.reranker = JinaReranker()
            try:
                result["results"], result["rerank"] = self.reranker.rerank(question, result["results"], top_k=top_k)
                result["elapsed_seconds"]["rerank"] = result["rerank"]["seconds"]
            except ValueError as error:
                result["status"] = "reranker_budget_or_input_error"
                result["reason"] = str(error)
                result["results"] = []
        else:
            result["results"] = result["results"][:top_k]
        return result

    @staticmethod
    def _article_key(metadata):
        return (metadata["document_id"], metadata.get("version_id"),
                metadata.get("article_number"), metadata.get("source_unit_id"))

    @staticmethod
    def _reading_order(item):
        row = item["metadata"]
        natural = lambda value: tuple((0, int(part)) if part.isdigit() else (1, part)
                                      for part in re.split(r"(\d+)", str(value or "")))
        return (natural(row["document_id"]), natural(row.get("version_id")),
                natural(row.get("article_number")), natural(row.get("source_unit_id")),
                row.get("source_chunk_index", 0), row.get("passage_index", 0),
                row.get("embedding_char_start", 0), natural(item["chunk_id"]))

    def _article_parent(self, items):
        """Build a source-backed view; embedding passages are not additional text."""
        key = self._article_key(items[0]["metadata"])
        children, seen, spans, members, files, text_parts = [], {}, [], [], {}, []
        offset = 0
        identity_fields = ("text", "source_spans", "clause", "point", "chunk_type",
                           "quality_status", "article_legal_status")
        for item in items:
            row, cid = item["metadata"], item["chunk_id"]
            if self._article_key(row) != key or cid != row.get("chunk_id"):
                raise ValueError("Article child identity mismatch")
            if cid in seen:
                if any(row.get(field) != seen[cid].get(field) for field in identity_fields):
                    raise ValueError("Conflicting article child passages")
                continue
            seen[cid] = row
            child_spans = row.get("source_spans") or []
            for span in child_spans:
                start, end = span.get("clean_char_start"), span.get("clean_char_end")
                if (not isinstance(start, int) or not isinstance(end, int) or not 0 <= start < end
                        or not span.get("file_id") or not isinstance(span.get("page_number"), int)):
                    raise ValueError("Article child has invalid source spans")
                if any(previous["file_id"] == span["file_id"]
                       and previous["page_number"] == span["page_number"]
                       and previous["clean_char_start"] < end
                       and start < previous["clean_char_end"] for previous in spans):
                    raise ValueError("Overlapping article child source spans")
            if not child_spans:
                raise ValueError("Article child has no source spans")
            text = row["text"]
            members.append({"chunk_id": cid, "source_chunk_index": row.get("source_chunk_index"),
                            "clause": row.get("clause"), "point": row.get("point"),
                            "chunk_type": row.get("chunk_type"), "text_char_start": offset,
                            "text_char_end": offset + len(text), "source_spans": child_spans,
                            "quality_status": row.get("quality_status"),
                            "article_legal_status": row.get("article_legal_status", "unverified")})
            children.append(item)
            spans.extend(child_spans)
            text_parts.append(text)
            offset += len(text)
            for source in row.get("source_files", []):
                if source["file_id"] in files and files[source["file_id"]] != source:
                    raise ValueError("Conflicting article source files")
                files[source["file_id"]] = source
        cid = f"{key[3]}__article_parent_{hashlib.sha256(json.dumps(key).encode()).hexdigest()[:12]}"
        metadata = dict(children[0]["metadata"])
        for field in ("token_count", "passage_count", "passage_index"):
            metadata.pop(field, None)
        legal_statuses = {item["metadata"].get("article_legal_status", "unverified") for item in children}
        metadata.update(chunk_id=cid, chunk_type="article_parent", clause=None, point=None,
                        text="".join(text_parts), source_spans=spans, source_files=list(files.values()),
                        vector_index=None, embedding_char_start=0, embedding_char_end=offset,
                        child_chunk_ids=[item["chunk_id"] for item in children], article_members=members,
                        quality_status=("accepted" if all(item["metadata"].get("quality_status") == "accepted"
                                                         for item in children) else "unverified"),
                        article_legal_status=(legal_statuses.pop() if len(legal_statuses) == 1 else "unverified"))
        scores = [item["score"] for item in children if item.get("score") is not None]
        return {"chunk_id": cid, "vector_index": None, "score": max(scores) if scores else None,
                "branch": "article_aggregation", "metadata": metadata}

    def _answer_scope_result(self, question, filters, indices, *, reason=None, candidates=None,
                             reference_pairs=None, missing_pairs=None, ranking=None,
                             as_article_parents=False):
        """Make an answer-path result from source-backed rows without loading the encoder."""
        first = {}
        for index in indices:
            cid = self.hybrid.metadata[index]["chunk_id"]
            if cid not in first or (ranking and ranking.get(index, 0) > ranking.get(first[cid], 0)):
                first[cid] = index
        rows = [self.hybrid._result(index, ranking.get(index) if ranking else None,
                                    "conditional_reference" if reason else "paired_reference")
                for index in first.values()]
        rows.sort(key=(lambda row: (-row["score"], self._reading_order(row)))
                  if ranking else self._reading_order)
        if as_article_parents:
            grouped = {}
            for row in rows:
                grouped.setdefault(self._article_key(row["metadata"]), []).append(row)
            rows = [self._article_parent(sorted(items, key=self._reading_order)) for items in grouped.values()]
            rows.sort(key=self._reading_order)
        if reference_pairs is not None:
            filters = {**filters, "reference_pairs": reference_pairs}
        missing_pairs = missing_pairs or []
        result = {"status": "no_candidates" if missing_pairs or not rows else "ok",
                  "reason": ("missing_reference_pair" if missing_pairs else
                             "No chunks match the requested scope" if not rows else None),
                  "filters": filters, "scope": {"status": "ok"},
                  "corpus_version": self.hybrid.manifest["corpus_version"],
                  "model_revision": self.hybrid.manifest["model_revision"],
                  "rrf_k": 60, "dense": [], "bm25": [], "results": [] if missing_pairs else rows,
                  "elapsed_seconds": {}, "retrieval_route": "conditional_reference" if reason else "paired_reference",
                  "query_embedding_cache": "not_used", "configuration": "B", "search_query": question,
                  "coverage": {"algorithm": "source_backed_reference_scope", "hard_cap": None,
                               "ranking_pool_count": len(rows), "selected_chunk_ids":
                               [] if missing_pairs else [row["chunk_id"] for row in rows],
                               "source_child_ids": [row["chunk_id"] for row in rows],
                               "source_child_count": len(rows), "selected_chunk_count":
                               0 if missing_pairs else len(rows),
                               "missing_reference_pairs": missing_pairs,
                               "semantic_completeness_guaranteed": False}}
        result["coverage"]["source_child_ids"] = list(dict.fromkeys(
            cid for row in rows for cid in row["metadata"].get("child_chunk_ids", [row["chunk_id"]])))
        result["coverage"]["source_child_count"] = len(result["coverage"]["source_child_ids"])
        if reason and rows:
            candidates = list(dict.fromkeys((row["metadata"]["document_id"],
                row["metadata"].get("document_number"),
                str(row["metadata"].get("article_number") or ""),
                row["metadata"].get("clause"), row["metadata"].get("version_id")) for row in rows))
            candidates = [dict(zip(("document_id", "document_number", "article_number", "clause", "version_id"),
                                   candidate)) for candidate in candidates]
            result["conditional_context"] = {"reason": reason,
                "notice": "Có nhiều cách hiểu từ thông tin câu hỏi; các nguồn dưới đây là ứng viên cần xác nhận.",
                "original_status": "needs_clarification", "candidates": candidates,
                "not_a_definitive_resolution": True}
        return result

    def _paired_answer(self, question, pairs, *, as_of_date=None, document_id=None, version_id=None):
        filters = parse_filters(question, as_of_date=as_of_date, document_id=document_id, version_id=version_id)
        if filters["status"] != "ok":
            return None
        filters["clause"] = None
        allowed, scope = filter_indices(self.hybrid.metadata, self.hybrid.documents, filters)
        if scope["status"] != "ok":
            return None
        def matches(index, pair):
            row = self.hybrid.metadata[index]
            return (str(row.get("article_number") or "").lower() == pair["article_number"]
                    and row.get("clause") == pair["clause"]
                    and (not pair.get("document_id") or row["document_id"] == pair["document_id"])
                    and (not pair.get("document_number") or
                         document_number(self.hybrid.documents[row["document_id"]].get("document_number"))
                         == pair["document_number"]))
        selected = [index for index in allowed if any(matches(index, pair) for pair in pairs)]
        missing = [pair for pair in pairs if not any(matches(index, pair) for index in selected)]
        return self._answer_scope_result(question, filters, selected, reference_pairs=pairs,
                                         missing_pairs=missing)

    def _conditional_answer(self, question, original, *, as_of_date=None, document_id=None, version_id=None):
        if original["status"] != "needs_clarification" or as_of_date or re.search(
                r"\b(?:hiện nay|hiện hành|bây giờ|đang có hiệu lực|hiệu lực)\b|\b\d{1,2}[/-]\d{1,2}[/-]20\d{2}\b",
                question, re.I):
            return None
        articles = list(dict.fromkeys(re.findall(r"\bđiều\s+(\d+[a-z]?)\b", question, re.I)))
        clauses = list(dict.fromkeys(re.findall(r"\bkhoản\s+(\d+)\b", question, re.I)))
        number, named = requested_documents(question)
        conflict = bool(number and named and any(doc_number != n
                                                   for _, doc_number in named for n in number))
        if conflict:
            reason = "document_name_number_conflict"
            doc_ids = {doc_id for doc_id, _ in named}
            doc_ids.update(doc_id for doc_id, row in self.hybrid.documents.items()
                           if document_number(row.get("document_number")) in number)
            required = [{doc_id for doc_id, _ in named},
                        {doc_id for doc_id, row in self.hybrid.documents.items()
                         if document_number(row.get("document_number")) in number}]
        elif articles and not number and not named and not document_id:
            reason, doc_ids, required = "missing_document", set(self.hybrid.documents), []
        elif clauses and not articles:
            reason = "missing_article"
            doc_ids = ({document_id} if document_id else {doc_id for doc_id, _ in named} if named else
                       {doc_id for doc_id, row in self.hybrid.documents.items()
                        if document_number(row.get("document_number")) in number} if number else set(self.hybrid.documents))
            required = []
        else:
            return None
        if len(articles) > 1 or len(clauses) > 1 or parse_reference_pairs(question) is None:
            return None
        if not conflict:
            document_query = re.sub(r"\b(?:khoản|điều)\s+\d+[a-z]?\b", " ", question, flags=re.I)
            document_filters = parse_filters(document_query, document_id=document_id, version_id=version_id)
            allowed, _ = filter_indices(self.hybrid.metadata, self.hybrid.documents, document_filters)
            doc_ids.intersection_update(self.hybrid.metadata[index]["document_id"] for index in allowed)
        candidates = [index for index, row in enumerate(self.hybrid.metadata) if
                      row["document_id"] in doc_ids and
                      (not version_id or row.get("version_id") == version_id) and
                      (not articles or str(row.get("article_number") or "").lower() == articles[0].lower()) and
                      (not clauses or row.get("clause") == clauses[0])]
        words = conditional_topic_words(question)
        ranking = {index: len(words & set(tokenize(self.hybrid.metadata[index]["text"])))
                   for index in candidates} if words else {}
        if reason == "missing_document" and words:
            groups = {}
            for index in candidates:
                groups.setdefault(self._article_key(self.hybrid.metadata[index]), []).append(index)
            bm25, _ = self.hybrid.bm25_search(" ".join(sorted(words)), top_k=None, allowed=candidates)
            bm25_scores = {row["chunk_id"]: row["score"] for row in bm25}
            group_scores = {}
            for key, members in groups.items():
                body_scores = [bm25_scores.get(self.hybrid.metadata[index]["chunk_id"], 0)
                               for index in members
                               if self.hybrid.metadata[index].get("chunk_type") != "article_intro"]
                group_scores[key] = max(body_scores, default=0)
            peak = max(group_scores.values(), default=0)
            if peak <= 0:
                return None
            selected_groups = {key for key, score in group_scores.items() if abs(score - peak) < 1e-9}
            candidates = [index for index in candidates
                          if self._article_key(self.hybrid.metadata[index]) in selected_groups]
            ranking = {index: group_scores[self._article_key(self.hybrid.metadata[index])]
                       for index in candidates}
        if reason == "missing_article":
            if not words:
                return None
            peak = max(ranking.values(), default=0)
            if peak == 0:
                return None
            candidates = [index for index in candidates if ranking[index] == peak
                          and conditional_topic_supported(question, self.hybrid.metadata[index]["text"])]
        if required and any(not any(self.hybrid.metadata[index]["document_id"] in branch for index in candidates)
                            for branch in required):
            return None
        if not candidates:
            return None
        details = list(dict.fromkeys((self.hybrid.metadata[index]["document_id"],
                                      self.hybrid.documents[self.hybrid.metadata[index]["document_id"]].get("document_number"),
                                      str(self.hybrid.metadata[index].get("article_number") or ""),
                                      self.hybrid.metadata[index].get("clause"),
                                      self.hybrid.metadata[index].get("version_id")) for index in candidates))
        context = [dict(zip(("document_id", "document_number", "article_number", "clause", "version_id"), detail))
                   for detail in details]
        # Recovered filters describe the actual candidate set without carrying contradictory inputs.
        filters = parse_filters("quy định", version_id=version_id)
        if len({row["document_id"] for row in context}) == 1:
            filters["document_id"] = context[0]["document_id"]
        if articles:
            filters["article_numbers"] = [articles[0].lower()]
        if clauses and articles:
            filters["clause"] = clauses[0]
        return self._answer_scope_result(question, filters, candidates, reason=reason,
                                         candidates=context, ranking=ranking,
                                         as_article_parents=bool(articles and not clauses))

    def search_for_answer(self, question, *, configuration="B", as_of_date=None,
                          document_id=None, version_id=None, rrf_k=60, expand_articles=True,
                          allow_conditional=True):
        """Rank allowed chunks and match explicit Article/Clause reading scope.

        The score contrast threshold is a relevance heuristic, not a guarantee that
        every legally relevant article has been found. There is no count cutoff.
        """
        pairs = parse_reference_pairs(question)
        if pairs is None:
            blocked = self._answer_scope_result(question, parse_filters("quy định"), [],
                                                missing_pairs=[{"reason": "unsupported_numeric_range"}])
            blocked["reason"] = "unsupported_numeric_range"
            return blocked
        if len(pairs) > 1 and not as_of_date:
            paired = self._paired_answer(question, pairs, as_of_date=as_of_date,
                                         document_id=document_id, version_id=version_id)
            if paired is not None:
                paired["configuration"] = configuration
                paired["rrf_k"] = rrf_k
                return paired
        result = self.search(question, configuration=configuration, top_k=None,
                             as_of_date=as_of_date, document_id=document_id,
                             version_id=version_id, rrf_k=rrf_k, prefer_exact=True)
        if allow_conditional and result["status"] == "needs_clarification":
            recovered = self._conditional_answer(question, result, as_of_date=as_of_date,
                                                  document_id=document_id, version_id=version_id)
            if recovered is not None:
                recovered["configuration"] = configuration
                recovered["rrf_k"] = rrf_k
                return recovered
        ranked = result["results"]
        coverage = {"hard_cap": None, "ranking_pool_count": len(ranked),
                    "algorithm": "not_run", "seed_threshold": None,
                    "background_median_score": None, "peak_score": None,
                    "score_spread": None, "contrast_fraction": None,
                    "selection_warning": None, "seed_chunk_ids": [],
                    "selected_articles": [], "selected_chunk_ids": [],
                    "expand_articles": expand_articles,
                    "semantic_completeness_guaranteed": False}
        result["coverage"] = coverage
        if result["status"] != "ok":
            return result
        exact = result["retrieval_route"] == "exact_reference"
        explicit = bool(result["filters"]["article_numbers"])
        if exact or explicit:
            seeds = ranked
            coverage["algorithm"] = "all_filtered_explicit_references"
        elif not expand_articles:
            seeds = ranked
            coverage["algorithm"] = "all_ranked_candidates"
        else:
            # Common legal vocabulary raises cosine scores; measure excess over that background.
            scores = [row["score"] for row in ranked]
            peak = max(scores, default=0.0)
            background = median(scores) if scores else 0.0
            spread = peak - background
            threshold = max(0.0, background + 0.8 * spread)
            seeds = [row for row in ranked if row["score"] >= threshold and row["score"] > 0]
            coverage.update(algorithm="median_background_score_contrast", seed_threshold=threshold,
                            background_median_score=background, peak_score=peak,
                            score_spread=spread, contrast_fraction=0.8,
                            selection_warning=("no_positive_score_support" if not seeds else
                                               "no_score_separation" if spread == 0 else None))
        selected = dict.fromkeys(self._article_key(row["metadata"]) for row in seeds)
        coverage["seed_chunk_ids"] = [row["chunk_id"] for row in seeds]
        coverage["selected_articles"] = [dict(zip(
            ("document_id", "version_id", "article_number", "source_unit_id"), key)) for key in selected]
        if expand_articles and not explicit:
            allowed, scope = filter_indices(self.hybrid.metadata, self.hybrid.documents, result["filters"])
            coverage["allowed_pool_count"] = len(allowed)
            if scope["status"] != "ok":
                result.update(status=scope["status"], reason=scope.get("reason"), results=[])
                return result
            ranked_by_id = {row["chunk_id"]: row for row in ranked}
            expanded = {}
            for index in allowed:
                metadata = self.hybrid.metadata[index]
                if self._article_key(metadata) in selected:
                    cid = metadata["chunk_id"]
                    expanded.setdefault(cid, ranked_by_id.get(cid) or
                                        self.hybrid._result(index, None, "article_expansion"))
            result["results"] = list(expanded.values())
        else:
            result["results"] = seeds
        clause = result["filters"].get("clause")
        if clause:
            result["results"] = [row for row in result["results"] if row["metadata"].get("clause") == clause]
        result["results"].sort(key=self._reading_order)
        coverage["source_child_ids"] = list(dict.fromkeys(row["chunk_id"] for row in result["results"]))
        coverage["source_child_count"] = len(coverage["source_child_ids"])
        if explicit and not clause:
            grouped = {}
            for row in result["results"]:
                grouped.setdefault(self._article_key(row["metadata"]), []).append(row)
            try:
                result["results"] = [self._article_parent(items) for items in grouped.values()]
            except ValueError as error:
                result.update(status="article_aggregation_error", reason=str(error), results=[])
        if clause and not result["results"] and result["status"] == "ok":
            result.update(status="no_candidates", reason="No chunks match the requested scope")
        coverage["selected_chunk_ids"] = [row["chunk_id"] for row in result["results"]]
        coverage["selected_chunk_count"] = len(result["results"])
        coverage["selected_article_count"] = len(selected)
        return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("question")
    parser.add_argument("--index-dir", default="data/processed/embeddinggemma2/legal_f64d025715f6b133")
    parser.add_argument("--configuration", choices="ABCDE", default="B")
    parser.add_argument("--top-k", type=int, default=5)
    parser.add_argument("--as-of-date")
    parser.add_argument("--full-json", action="store_true")
    args = parser.parse_args()
    result = LegalRetriever(args.index_dir).search(args.question, configuration=args.configuration,
                                                 top_k=args.top_k, as_of_date=args.as_of_date)
    if args.full_json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return
    display = {"status": result["status"], "reason": result["reason"],
               "filters": result["filters"], "corpus_version": result["corpus_version"],
               "elapsed_seconds": result["elapsed_seconds"],
               "results": [{"chunk_id": row["chunk_id"], "score": row["score"],
                            "document": row["metadata"]["display_title"],
                            "article": row["metadata"].get("article_number"),
                            "clause": row["metadata"].get("clause"),
                            "text": row["metadata"]["text"][row["metadata"]["embedding_char_start"]:
                                                            row["metadata"]["embedding_char_end"]],
                            "source_spans": row["metadata"]["source_spans"],
                            "source_files": [{"file_id": file["file_id"],
                                              "raw_relative_path": file["raw_relative_path"]}
                                             for file in row["metadata"]["source_files"]]}
                           for row in result["results"]]}
    print(json.dumps(display, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
