"""Verify the first source-isolated real clause before an eight-clause run."""

import json
from pathlib import Path

from src.generation.detailed_pipeline import _checked, plan_batches
from src.generation.legal_answer import build_evidence, load_pages
from src.generation.qwen38_client import generate, request_body
from src.retrieval.legal_retriever import LegalRetriever


question = json.loads(Path("data/reports/wide_answer_article45_v9_20261112.json").read_text())["question"]
retriever = LegalRetriever(query_cache_dir=".cache/legal_query_vectors")
retrieval = retriever.search_for_answer(question, configuration="B", as_of_date=None)
del retriever
evidence = build_evidence(retrieval, load_pages(), question=question, max_results=None)
batches, groups = plan_batches(question, evidence)
assert len(batches) == 8 and not groups
assert len({piece["chunk_id"] for batch in batches for piece in batch["pieces"]}) == 9
for batch in batches:
    assert len(batch["context"]["source_anchors"]) == 1
    assert batch["context"]["input_tokens"] + batch["context"]["output_tokens"] + 64 <= 8192
batch = batches[0]
context = batch["context"]
options = {"output_tokens": context["output_tokens"], "source_quotes": context["source_quotes"],
           "detailed": True, "claim_count": context["claim_count"],
           "ordered_headers": [anchor["header"] for anchor in context["source_anchors"]]}
result = generate(context["messages"], **options)
check = _checked(result["answer"], evidence, pieces=batch["pieces"], source_anchors=context["source_anchors"])
print(json.dumps({"valid_structure": check["status"] == "needs_human_review", "question": question,
                  "planned_batches": len(batches), "input_tokens": context["input_tokens"],
                  "output_token_budget": context["output_tokens"], "source_anchors": context["source_anchors"],
                  "request_body": request_body(context["messages"], **options),
                  "model_result": result, "check": check}, ensure_ascii=False, indent=2))
