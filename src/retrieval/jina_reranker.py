"""Pinned Jina v3.5 reranking with explicit token and index checks."""

import time


MODEL_ID = "jinaai/jina-reranker-v3.5"
REVISION = "e8a93f33f0b22108f8c2364f8484ce3422552fbc"


class JinaReranker:
    def __init__(self, max_total_tokens=8000):
        self.max_total_tokens = max_total_tokens
        self.model = None

    def _load(self):
        if self.model is None:
            from transformers import AutoModel
            from huggingface_hub import snapshot_download
            model_path = snapshot_download(MODEL_ID, revision=REVISION,
                                           allow_patterns=["*.py", "*.json", "*.txt", "*.md", "*.safetensors"])
            self.model = AutoModel.from_pretrained(model_path,
                                                    trust_remote_code=True, dtype="auto").eval()
            self.model._ensure_tokenizer()

    def rerank(self, question, candidates, top_k=5):
        if not question.strip() or not candidates:
            raise ValueError("Reranker needs a question and candidates")
        self._load()
        docs = [row["metadata"]["text"][row["metadata"]["embedding_char_start"]:
                                        row["metadata"]["embedding_char_end"]] for row in candidates]
        tokenizer = self.model._tokenizer
        query_tokens = len(tokenizer(question, truncation=False)["input_ids"])
        document_tokens = [len(tokenizer(doc, truncation=False)["input_ids"]) for doc in docs]
        if query_tokens >= 1024 or max(document_tokens) >= 8192:
            raise ValueError("Jina would truncate query or document; review chunking")
        total = 2 * query_tokens + sum(document_tokens)
        if total > self.max_total_tokens:
            raise ValueError(f"Jina token budget exceeded: {total}>{self.max_total_tokens}; no text truncated")
        started = time.monotonic()
        raw = self.model.rerank(question, docs, top_n=len(docs))
        positions = [int(item["index"]) for item in raw]
        if len(positions) != len(docs) or sorted(positions) != list(range(len(docs))):
            raise ValueError("Jina returned missing or duplicate candidate indices")
        ranked = []
        for rank, item in enumerate(raw[:top_k], 1):
            source = candidates[int(item["index"])]
            ranked.append({**source, "pre_rerank_rank": int(item["index"]) + 1,
                           "rerank_rank": rank, "rerank_score": float(item["relevance_score"]),
                           "score": float(item["relevance_score"])})
        return ranked, {"seconds": time.monotonic() - started, "query_tokens": query_tokens,
                        "document_tokens": document_tokens, "total_tokens": total,
                        "input_count": len(docs), "model_id": MODEL_ID, "model_revision": REVISION,
                        "license": "CC BY-NC 4.0"}
