"""Build a versioned EmbeddingGemma 2 index from the accepted legal corpus."""

import argparse
import hashlib
import json
import os
import platform
import resource
import time
from pathlib import Path

import numpy as np
import sentence_transformers
import torch
import transformers
from huggingface_hub import HfApi
from sentence_transformers import SentenceTransformer


MODEL_ID = "google/embeddinggemma-2"
DOC_PREFIX = "title: none | text: "
QUERY_PREFIX = "task: search result | query: "
QUERIES = [
    "Luật Đất đai có hiệu lực từ ngày nào?",
    "Khoản 2 Điều 251 được sửa đổi thế nào?",
    "Luật Nhà ở có hiệu lực từ ngày nào?",
    "Luật Kinh doanh bất động sản có hiệu lực từ ngày nào?",
    "Luật Các tổ chức tín dụng có hiệu lực từ ngày nào?",
]


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def check_vectors(vectors, count):
    if vectors.shape != (count, 768) or vectors.dtype != np.float32:
        raise ValueError(f"Invalid vector shape/dtype: {vectors.shape}, {vectors.dtype}")
    if not np.isfinite(vectors).all():
        raise ValueError("Vectors contain NaN or Inf")
    if not np.allclose(np.linalg.norm(vectors, axis=1), 1.0, atol=1e-4):
        raise ValueError("Vectors are not L2-normalized")


def passages_for(chunk, tokenizer):
    text = chunk["text"]
    count = len(tokenizer(DOC_PREFIX + text, add_special_tokens=True, truncation=False)["input_ids"])
    if count <= 8192:
        return [(0, len(text), count)]
    offsets = tokenizer(text, add_special_tokens=False, truncation=False,
                        return_offsets_mapping=True)["offset_mapping"]
    parts, start, token_start = [], 0, 0
    while start < len(text):
        token_end = min(token_start + 3000, len(offsets))
        hard_end = offsets[token_end - 1][1] if token_end < len(offsets) else len(text)
        newline = text.rfind("\n", start + (hard_end - start) * 3 // 4, hard_end)
        end = newline + 1 if newline >= 0 else hard_end
        if end <= start:
            raise ValueError(f"Cannot split long chunk {chunk['chunk_id']}")
        size = len(tokenizer(DOC_PREFIX + text[start:end], add_special_tokens=True,
                             truncation=False)["input_ids"])
        if size > 8192:
            raise ValueError(f"Split passage still exceeds 8192 tokens: {chunk['chunk_id']}")
        parts.append((start, end, size))
        start = end
        while token_start < len(offsets) and offsets[token_start][1] <= start:
            token_start += 1
    if "".join(text[start:end] for start, end, _ in parts) != text:
        raise ValueError(f"Split lost source text: {chunk['chunk_id']}")
    return parts


def write_progress(path, progress):
    temporary = path.with_suffix(".json.tmp")
    temporary.write_text(json.dumps(progress, sort_keys=True) + "\n")
    temporary.replace(path)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--device", default="cpu")
    parser.add_argument("--batch-size", type=int, default=4)
    args = parser.parse_args()
    if args.batch_size < 1 or args.output_dir.exists():
        parser.error("batch-size must be positive and output-dir must not exist")

    corpus_manifest = json.loads(Path("data/manifests/corpus_manifest.json").read_text())
    if corpus_manifest["status"] != "READY_FOR_CV02" or not corpus_manifest["indexable"]:
        raise ValueError("CV01 corpus is not ready")
    if sha256(args.input) != corpus_manifest["corpus_input_sha256"]:
        raise ValueError("Input differs from the frozen CV01 corpus")
    chunks = [json.loads(line) for line in args.input.read_text().splitlines() if line.strip()]
    entries = corpus_manifest["index_entries"]
    if not chunks or len(chunks) != corpus_manifest["accepted_chunk_count"] or len(entries) != len(chunks):
        raise ValueError("Corpus count differs from CV01 manifest")
    for index, (chunk, entry) in enumerate(zip(chunks, entries)):
        if chunk["quality_status"] != "accepted" or not chunk["text"].strip():
            raise ValueError(f"Unaccepted or empty chunk at row {index}")
        if (entry["vector_index"], entry["chunk_id"], entry["document_id"], entry["version_id"]) != (
            index, chunk["chunk_id"], chunk["document_id"], chunk["version_id"]
        ) or not chunk["source_spans"]:
            raise ValueError(f"CV01 source mapping mismatch at row {index}")

    started = time.monotonic()
    revision = HfApi().model_info(MODEL_ID).sha
    model = SentenceTransformer(
        MODEL_ID,
        revision=revision,
        device=args.device,
        config_kwargs={"vision_config": None, "audio_config": None},
        model_kwargs={"torch_dtype": torch.float32},
    )
    passage_rows = []
    for source_index, chunk in enumerate(chunks):
        parts = passages_for(chunk, model.tokenizer)
        for passage_index, (start, end, size) in enumerate(parts):
            passage_rows.append({"source_chunk_index": source_index, "passage_index": passage_index,
                                 "passage_count": len(parts), "embedding_char_start": start,
                                 "embedding_char_end": end, "token_count": size})
    documents = [DOC_PREFIX + chunks[row["source_chunk_index"]]["text"][row["embedding_char_start"]:row["embedding_char_end"]]
                 for row in passage_rows]
    queries = [QUERY_PREFIX + question for question in QUERIES]
    query_token_counts = [len(model.tokenizer(text, add_special_tokens=True, truncation=False)["input_ids"])
                          for text in queries]
    if max(query_token_counts) > 8192:
        raise ValueError("Query exceeds 8192 tokens")
    load_seconds = time.monotonic() - started
    args.output_dir.parent.mkdir(parents=True, exist_ok=True)
    stage = args.output_dir.with_name(args.output_dir.name + ".building")
    metadata_path = stage / "metadata.jsonl"
    progress_path = stage / "progress.json"
    vector_path = stage / "embeddings.npy"
    if not stage.exists():
        stage.mkdir()
        with metadata_path.open("w") as stream:
            for index, row in enumerate(passage_rows):
                stream.write(json.dumps({"vector_index": index, **chunks[row["source_chunk_index"]], **row},
                                        ensure_ascii=False, sort_keys=True) + "\n")
        vectors = np.lib.format.open_memmap(vector_path, mode="w+", dtype=np.float32,
                                            shape=(len(passage_rows), 768))
        vectors.flush()
        progress = {"completed": 0, "corpus_input_sha256": corpus_manifest["corpus_input_sha256"],
                    "model_revision": revision, "metadata_sha256": sha256(metadata_path),
                    "document_seconds": 0.0}
        write_progress(progress_path, progress)
    else:
        progress = json.loads(progress_path.read_text())
        if (progress["corpus_input_sha256"] != corpus_manifest["corpus_input_sha256"]
                or progress["model_revision"] != revision
                or progress["metadata_sha256"] != sha256(metadata_path)):
            raise ValueError("Resume checkpoint does not match frozen corpus/model/metadata")
        vectors = np.load(vector_path, mmap_mode="r+")
        if vectors.shape != (len(passage_rows), 768) or vectors.dtype != np.float32:
            raise ValueError("Resume vector shape/dtype mismatch")
        if progress["completed"]:
            check_vectors(np.asarray(vectors[:progress["completed"]]), progress["completed"])
    count = len(passage_rows)
    document_started = time.monotonic()
    index = progress["completed"]
    while index < count:
        end = min(index + 32, count)
        long_at = next((offset for offset in range(index, end)
                        if passage_rows[offset]["token_count"] > 1024), None)
        if long_at == index:
            end = index + 1
        elif long_at is not None:
            end = long_at
        batch = np.asarray(model.encode(documents[index:end], prompt="", batch_size=args.batch_size,
                                        normalize_embeddings=True, convert_to_numpy=True), dtype=np.float32)
        check_vectors(batch, end - index)
        vectors[index:end] = batch
        vectors.flush()
        progress["completed"] = end
        progress["document_seconds"] += time.monotonic() - document_started
        write_progress(progress_path, progress)
        document_started = time.monotonic()
        index = end
        print(f"embedded={index}/{count}", flush=True)
    check_vectors(np.asarray(vectors), count)
    query_vectors = np.asarray(model.encode(queries, prompt="", batch_size=args.batch_size,
                                            normalize_embeddings=True, convert_to_numpy=True), dtype=np.float32)
    check_vectors(query_vectors, len(queries))

    manifest = {
        "status": "EMBEDDED_ACCEPTED_CORPUS", "corpus_version": corpus_manifest["corpus_version"],
        "corpus_sha256": corpus_manifest["corpus_sha256"],
        "corpus_input_sha256": corpus_manifest["corpus_input_sha256"],
        "model_id": MODEL_ID, "model_revision": revision,
        "document_prefix": DOC_PREFIX, "query_prefix": QUERY_PREFIX,
        "dimension": 768, "dtype": "float32", "l2_normalized": True,
        "source_chunk_count": len(chunks), "vector_count": count,
        "split_chunk_ids": list(dict.fromkeys(chunks[row["source_chunk_index"]]["chunk_id"]
                                                for row in passage_rows if row["passage_count"] > 1)),
        "query_smoke_count": len(QUERIES),
        "max_document_tokens": max(row["token_count"] for row in passage_rows),
        "query_token_counts": query_token_counts,
        "batch_size": args.batch_size, "device": args.device,
        "python": platform.python_version(), "platform": platform.platform(),
        "torch": torch.__version__, "transformers": transformers.__version__,
        "sentence_transformers": sentence_transformers.__version__, "numpy": np.__version__,
        "model_cache": os.environ.get("HF_HOME", str(Path.home() / ".cache/huggingface")),
        "load_seconds": round(load_seconds, 2), "document_seconds": round(progress["document_seconds"], 2),
        "run_seconds": round(time.monotonic() - started, 2),
        "peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        "embeddings_sha256": sha256(vector_path),
        "metadata_sha256": sha256(metadata_path),
        "legal_status_scope": "article_legal_status remains unverified",
    }
    (stage / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
    progress_path.unlink()
    stage.rename(args.output_dir)
    print(json.dumps({"output_dir": str(args.output_dir), "vector_count": count,
                      "model_revision": revision, "run_seconds": manifest["run_seconds"]}))


if __name__ == "__main__":
    main()
