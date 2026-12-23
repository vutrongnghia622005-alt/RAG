"""Exact dense search, BM25 and rank fusion over a frozen legal index."""

import hashlib
import json
import math
import os
import re
import tempfile
import time
import unicodedata
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

from .legal_filters import filter_indices, parse_filters


TOKEN = re.compile(r"[^\W_]+(?:[/.-][^\W_]+)*", re.UNICODE)


def tokenize(value):
    return TOKEN.findall(unicodedata.normalize("NFC", value).lower())


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


class HybridRetriever:
    def __init__(self, index_dir="data/processed/embeddinggemma2/legal_f64d025715f6b133",
                 corpus_manifest="data/manifests/corpus_manifest.json",
                 documents_path="data/processed/documents.jsonl",
                 files_path="data/manifests/files.jsonl",
                 pages_path="data/interim/pages_clean.jsonl", query_cache_dir=None):
        self.index_dir = Path(index_dir)
        self.manifest = json.loads((self.index_dir / "manifest.json").read_text())
        corpus = json.loads(Path(corpus_manifest).read_text())
        if (self.manifest["corpus_sha256"] != corpus["corpus_sha256"]
                or self.manifest["corpus_input_sha256"] != corpus["corpus_input_sha256"]):
            raise ValueError("Index corpus differs from frozen corpus")
        if sha256(Path(documents_path)) != corpus["documents_sha256"] or sha256(Path(files_path)) != corpus["files_manifest_sha256"]:
            raise ValueError("Document or source manifest differs from frozen corpus")
        if sha256(Path(pages_path)) != corpus["pages_clean_sha256"]:
            raise ValueError("Source pages differ from frozen corpus")
        for name, key in (("embeddings.npy", "embeddings_sha256"), ("metadata.jsonl", "metadata_sha256")):
            if sha256(self.index_dir / name) != self.manifest[key]:
                raise ValueError(f"Index hash mismatch: {name}")
        self.vectors = np.load(self.index_dir / "embeddings.npy", mmap_mode="r")
        self.metadata = [json.loads(line) for line in (self.index_dir / "metadata.jsonl").read_text().splitlines()]
        self.documents = {row["document_id"]: row for row in
                          (json.loads(line) for line in Path(documents_path).read_text().splitlines())}
        self.files = {row["file_id"]: row for row in
                      (json.loads(line) for line in Path(files_path).read_text().splitlines())}
        for source in self.files.values():
            path = Path(source["raw_relative_path"])
            if not path.is_file() or sha256(path) != source["sha256"]:
                raise ValueError(f"Source file missing or changed: {path}")
        if self.vectors.shape != (len(self.metadata), 768) or self.vectors.dtype != np.float32:
            raise ValueError("Index vector shape/dtype mismatch")
        if len(self.metadata) != self.manifest["vector_count"] or not np.isfinite(self.vectors).all():
            raise ValueError("Index vector count or finite check failed")
        if not np.allclose(np.linalg.norm(self.vectors, axis=1), 1, atol=1e-4):
            raise ValueError("Index vectors are not normalized")
        if any(row["vector_index"] != index or row["document_id"] not in self.documents
               for index, row in enumerate(self.metadata)):
            raise ValueError("Index metadata order/source mismatch")
        if any(span["file_id"] not in self.files for row in self.metadata for span in row["source_spans"]):
            raise ValueError("Index references unknown source file")
        self._model = None
        self._postings = None
        self.query_cache_dir = Path(query_cache_dir) if query_cache_dir is not None else None
        self.query_embedding_cache = "not_used"

    def _query_cache_path(self, question):
        if self.query_cache_dir is None:
            return None
        contract = {"cache_version": 1, "model_id": self.manifest["model_id"],
                    "model_revision": self.manifest["model_revision"],
                    "query_prefix": self.manifest["query_prefix"], "question": question,
                    "output_dimension": 768}
        key = hashlib.sha256(json.dumps(contract, ensure_ascii=False,
                                        sort_keys=True).encode()).hexdigest()
        return self.query_cache_dir / f"{key}.npy"

    @staticmethod
    def _valid_query_vector(vector):
        return (isinstance(vector, np.ndarray) and vector.shape == (768,)
                and vector.dtype == np.float32 and np.isfinite(vector).all()
                and np.isclose(np.linalg.norm(vector), 1, atol=1e-4))

    def encode_query(self, question):
        if not isinstance(question, str) or not question.strip():
            raise ValueError("Câu hỏi không được rỗng")
        cache_path = self._query_cache_path(question)
        self.query_embedding_cache = "disabled" if cache_path is None else "miss"
        if cache_path is not None:
            try:
                cached = np.load(cache_path, allow_pickle=False)
                if self._valid_query_vector(cached):
                    self.query_embedding_cache = "hit"
                    return cached
                if hasattr(cached, "close"):
                    cached.close()
                self.query_embedding_cache = "invalid"
            except FileNotFoundError:
                pass
            except (OSError, ValueError, EOFError, zipfile.BadZipFile):
                self.query_embedding_cache = "invalid"
        if self._model is None:
            import torch
            from sentence_transformers import SentenceTransformer
            self._model = SentenceTransformer(
                self.manifest["model_id"], revision=self.manifest["model_revision"], device="cpu",
                config_kwargs={"vision_config": None, "audio_config": None},
                model_kwargs={"torch_dtype": torch.float32})
        prompt = self.manifest["query_prefix"] + question
        if len(self._model.tokenizer(prompt, add_special_tokens=True, truncation=False)["input_ids"]) > 8192:
            raise ValueError("Câu hỏi vượt 8192 token")
        vector = np.asarray(self._model.encode([prompt], prompt="", normalize_embeddings=True)[0], dtype=np.float32)
        if not self._valid_query_vector(vector):
            raise ValueError("Query embedding invalid")
        if cache_path is not None:
            temporary = None
            try:
                cache_path.parent.mkdir(parents=True, exist_ok=True)
                with tempfile.NamedTemporaryFile(dir=cache_path.parent, suffix=".npy", delete=False) as stream:
                    temporary = Path(stream.name)
                    np.save(stream, vector, allow_pickle=False)
                os.replace(temporary, cache_path)
            except OSError:
                pass  # Optional cache must not make a valid query fail.
            finally:
                if temporary is not None:
                    try:
                        temporary.unlink(missing_ok=True)
                    except OSError:
                        pass
        return vector

    def _result(self, index, score, branch):
        row = self.metadata[index]
        doc = self.documents[row["document_id"]]
        number = doc.get("document_number") or row.get("document_number") or row["document_id"]
        kind = ("Phụ lục Nghị định" if row.get("appendix_of") else
                "Bộ luật" if row["document_id"] == "civil_code_2015" else
                "Nghị định" if "/NĐ-CP" in number else
                "Nghị quyết" if row["document_id"].startswith("resolution_") else "Luật")
        return {"chunk_id": row["chunk_id"], "vector_index": index,
                "score": None if score is None else float(score),
                "branch": branch, "metadata": {**doc, **row,
                                                "display_title": doc.get("title") or f"{kind} số {number}",
                                                "source_files": [self.files[file_id] for file_id in
                                                                 dict.fromkeys(span["file_id"] for span in row["source_spans"])]}}

    def dense_search(self, query_vector, top_k=20, allowed=None, *, by_passage=False):
        start = time.monotonic()
        vector = np.asarray(query_vector, dtype=np.float32)
        if vector.shape != (768,) or not np.isfinite(vector).all():
            raise ValueError("Query vector must be 768 finite float32 values")
        indices = np.asarray(range(len(self.metadata)) if allowed is None else allowed, dtype=np.int32)
        if not len(indices):
            return [], time.monotonic() - start
        scores = self.vectors[indices] @ vector
        best = {}
        for index, score in zip(indices, scores):
            cid = int(index) if by_passage else self.metadata[int(index)]["chunk_id"]
            if cid not in best or score > best[cid][1]:
                best[cid] = (int(index), float(score))
        ranked = sorted(best.values(), key=lambda pair: (-pair[1], self.metadata[pair[0]]["chunk_id"]))[:top_k]
        return [self._result(index, score, "dense") for index, score in ranked], time.monotonic() - start

    def _build_bm25(self):
        postings, lengths = defaultdict(list), []
        for index, row in enumerate(self.metadata):
            doc = self.documents[row["document_id"]]
            text = " ".join(str(value) for value in
                            (doc.get("document_number") or "", doc.get("title") or "",
                             "Điều " + str(row.get("article_number") or ""),
                             "khoản " + str(row.get("clause") or ""),
                             row["text"][row["embedding_char_start"]:row["embedding_char_end"]]))
            tokens = tokenize(text)
            lengths.append(len(tokens))
            for term, frequency in Counter(tokens).items():
                postings[term].append((index, frequency))
        self._postings = postings
        self._lengths = lengths
        self._avg_length = sum(lengths) / len(lengths)

    def bm25_search(self, question, top_k=20, allowed=None, *, by_passage=False):
        start = time.monotonic()
        if self._postings is None:
            self._build_bm25()
        allowed_set = set(range(len(self.metadata)) if allowed is None else allowed)
        scores = defaultdict(float)
        n = len(self.metadata)
        for term in set(tokenize(question)):
            posting = self._postings.get(term, [])
            idf = math.log(1 + (n - len(posting) + 0.5) / (len(posting) + 0.5))
            for index, frequency in posting:
                if index in allowed_set:
                    length = self._lengths[index]
                    scores[index] += idf * frequency * 2.2 / (frequency + 1.2 * (0.25 + 0.75 * length / self._avg_length))
        if top_k is None:
            for index in allowed_set:
                scores.setdefault(index, 0.0)
        best = {}
        for index, score in scores.items():
            cid = index if by_passage else self.metadata[index]["chunk_id"]
            if cid not in best or score > best[cid][1]:
                best[cid] = (index, score)
        ranked = sorted(best.values(), key=lambda pair: (-pair[1], self.metadata[pair[0]]["chunk_id"]))[:top_k]
        return [self._result(index, score, "bm25") for index, score in ranked], time.monotonic() - start

    @staticmethod
    def fuse(dense, bm25, top_k=20, rrf_k=60, *, by_passage=False):
        if rrf_k <= 0:
            raise ValueError("rrf_k must be positive")
        combined = {}
        for branch, results in (("dense", dense), ("bm25", bm25)):
            for rank, item in enumerate(results, 1):
                cid = item["vector_index"] if by_passage else item["chunk_id"]
                if cid not in combined:
                    combined[cid] = {**item, "score": 0.0, "dense_rank": None, "bm25_rank": None,
                                     "dense_score": None, "bm25_score": None}
                combined[cid]["score"] += 1 / (rrf_k + rank)
                combined[cid][branch + "_rank"] = rank
                combined[cid][branch + "_score"] = item["score"]
        return sorted(combined.values(), key=lambda item: (-item["score"], item["chunk_id"]))[:top_k]

    def _exact_reference_indices(self, question, filters, allowed, top_k):
        unbounded = top_k is None
        if (filters.get("as_of_date") or not filters["article_numbers"]
                or (not unbounded and (len(filters["article_numbers"]) != 1 or not filters["clause"]))
                or len(filters["document_numbers"]) > 1 or len(filters["named_document_ids"]) > 1
                or not (filters["document_id"] or filters["document_numbers"] or filters["named_document_ids"])
                or len({self.metadata[index]["document_id"] for index in allowed}) != 1):
            return None
        clauses = set(re.findall(r"\bkhoản\s+(\d+)\b", question, flags=re.I))
        if ((len(clauses) > 1 if unbounded else len(clauses) != 1)
                or (clauses and len(filters["article_numbers"]) != 1)
                or re.search(r"\b(?:khoản|điều)\s+\d+\s*(?:,|và|hoặc|đến|[-–])\s*\d+\b", question, re.I)
                or (unbounded and re.search(
                    r"\b(?:khoản|điều)\s+\d+[a-z]?\s*(?:đến|tới|[-–])\s*(?:(?:khoản|điều)\s+)?\d+",
                    question, re.I))
                or re.search(r"\b(?:hiệu lực|hiện nay|hiện hành|bây giờ)\b", question, re.I)):
            return None
        if unbounded and (set(filters["article_numbers"]) !=
                          {str(self.metadata[index].get("article_number") or "").lower() for index in allowed}
                          or (clauses and not any(self.metadata[index].get("clause") in clauses
                                                  for index in allowed))):
            return None
        unique = {}
        for index in allowed:
            unique.setdefault(self.metadata[index]["chunk_id"], index)
        return list(unique.values()) if unbounded or len(unique) <= top_k else None

    def search(self, question, *, mode="hybrid", top_k=20, as_of_date=None, document_id=None,
               version_id=None, rrf_k=60, prefer_exact=False):
        if mode not in {"bm25", "dense", "hybrid"} or (top_k is not None and top_k < 1):
            raise ValueError("Invalid retrieval mode or top_k")
        filters = parse_filters(question, as_of_date=as_of_date, document_id=document_id, version_id=version_id)
        allowed, scope = filter_indices(self.metadata, self.documents, filters)
        result = {"status": scope["status"], "reason": scope.get("reason"), "filters": filters,
                  "scope": scope, "corpus_version": self.manifest["corpus_version"],
                  "model_revision": self.manifest["model_revision"], "rrf_k": rrf_k,
                  "dense": [], "bm25": [], "results": [], "elapsed_seconds": {},
                  "retrieval_route": mode, "query_embedding_cache": "not_used"}
        if scope["status"] != "ok":
            return result
        if prefer_exact and (mode == "dense" or top_k is None):
            start = time.monotonic()
            indices = self._exact_reference_indices(question, filters, allowed, top_k)
            if indices is not None:
                result["results"] = [self._result(index, None, "exact_reference") for index in indices]
                result["retrieval_route"] = "exact_reference"
                result["elapsed_seconds"]["exact_reference"] = time.monotonic() - start
                return result
        if mode in {"dense", "hybrid"}:
            start = time.monotonic()
            vector = self.encode_query(question)
            result["query_embedding_cache"] = self.query_embedding_cache
            result["elapsed_seconds"]["query_embedding"] = time.monotonic() - start
            result["dense"], result["elapsed_seconds"]["dense"] = self.dense_search(
                vector, None if top_k is None else 20, allowed)
        if mode in {"bm25", "hybrid"}:
            result["bm25"], result["elapsed_seconds"]["bm25"] = self.bm25_search(
                question, None if top_k is None else 20, allowed)
        if mode == "hybrid":
            start = time.monotonic()
            result["results"] = self.fuse(result["dense"], result["bm25"], top_k, rrf_k)
            result["elapsed_seconds"]["rrf"] = time.monotonic() - start
        else:
            result["results"] = result[mode][:top_k]
        return result
