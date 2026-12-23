#!/usr/bin/env python3
"""Measure opt-in retrieval speed and compare results with the frozen 50-question run."""

import argparse
import json
import time
from collections import Counter
from pathlib import Path

from src.retrieval.legal_retriever import LegalRetriever


SEMANTIC_QUESTION = "Trong Luật Đất đai 31/2024/QH15, tìm điều nói về sở hữu đất đai."


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    if args.output_dir.exists():
        parser.error("Choose a new output directory")
    args.output_dir.mkdir(parents=True)
    started = time.monotonic()
    retriever = LegalRetriever(query_cache_dir=".cache/legal_query_vectors")
    initialized = time.monotonic() - started
    started = time.monotonic()
    semantic = retriever.search(SEMANTIC_QUESTION, configuration="B", top_k=5, prefer_exact=True)
    semantic_wall = time.monotonic() - started
    (args.output_dir / "semantic_first.json").write_text(json.dumps({
        "question": SEMANTIC_QUESTION, "status": semantic["status"],
        "retrieval_route": semantic["retrieval_route"], "query_embedding_cache": semantic["query_embedding_cache"],
        "elapsed_seconds": semantic["elapsed_seconds"], "wall_seconds": semantic_wall,
        "chunk_ids": [r["chunk_id"] for r in semantic["results"]]}, ensure_ascii=False, indent=2) + "\n")
    questions = [json.loads(x) for x in Path("evaluation/legal_benchmark_50.jsonl").read_text().splitlines()]
    baseline = {row["question_id"]: row for row in (json.loads(x) for x in Path(
        "data/reports/legal_benchmark_50_20261110_v1/retrieval.jsonl").read_text().splitlines())}
    if len(questions) != 50 or set(baseline) != {q["question_id"] for q in questions}:
        raise ValueError("Speed comparison requires the same 50 benchmark IDs")
    checks = []
    for q in questions:
        started = time.monotonic()
        found = retriever.search(q["question"], configuration="B", top_k=5,
                                 as_of_date=q.get("as_of_date"), prefer_exact=True)
        ids = [r["chunk_id"] for r in found["results"]]
        old = baseline[q["question_id"]]["retrieval"]
        old_ids = [r["chunk_id"] for r in old["results"][:5]]
        check = {"question_id": q["question_id"], "status": found["status"],
                 "same_status": found["status"] == old["status"],
                 "same_top5_set": set(ids) == set(old_ids), "chunk_ids": ids,
                 "retrieval_route": found["retrieval_route"],
                 "query_embedding_cache": found["query_embedding_cache"],
                 "wall_seconds": time.monotonic() - started}
        checks.append(check)
        with (args.output_dir / "retrieval_checks.jsonl").open("a") as stream:
            stream.write(json.dumps(check, ensure_ascii=False) + "\n")
        print(q["question_id"], check["retrieval_route"], check["same_top5_set"], flush=True)
    summary = {"questions": len(checks), "retriever_initialization_seconds": initialized,
               "same_status": sum(r["same_status"] for r in checks),
               "same_top5_set": sum(r["same_top5_set"] for r in checks),
               "routes": dict(Counter(r["retrieval_route"] for r in checks)),
               "semantic_first_wall_seconds": semantic_wall,
               "semantic_first_cache": semantic["query_embedding_cache"],
               "generation_requests": 0, "gold_used_for_search": False}
    (args.output_dir / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    if summary["same_status"] != 50 or summary["same_top5_set"] != 50:
        raise SystemExit("Retrieval differs from the frozen baseline; inspect the comparison report")


if __name__ == "__main__":
    main()
