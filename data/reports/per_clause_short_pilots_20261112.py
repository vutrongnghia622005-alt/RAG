"""Probe the previously incorrect financial-obligation and gift-exception clauses."""

import json
from pathlib import Path

from src.generation.detailed_pipeline import _checked, plan_batches
from src.generation.legal_answer import build_evidence, load_pages
from src.generation.qwen38_client import generate
from src.retrieval.legal_retriever import LegalRetriever


question = json.loads(Path("data/reports/wide_answer_article45_v9_20261112.json").read_text())["question"]
retriever = LegalRetriever(query_cache_dir=".cache/legal_query_vectors")
retrieval = retriever.search_for_answer(question, configuration="B", as_of_date=None)
del retriever
evidence = build_evidence(retrieval, load_pages(), question=question, max_results=None)
batches, groups = plan_batches(question, evidence)
assert len(batches) == 8 and not groups
results = []
for index in (4, 6):
    batch = batches[index]
    context = batch["context"]
    result = generate(context["messages"], output_tokens=context["output_tokens"],
                      source_quotes=context["source_quotes"], detailed=True, claim_count=1,
                      ordered_headers=context["ordered_headers"])
    check = _checked(result["answer"], evidence, pieces=batch["pieces"], source_anchors=context["source_anchors"])
    results.append({"clause": index + 1, "input_tokens": context["input_tokens"],
                    "messages": context["messages"], "model_result": result, "check": check})
print(json.dumps({"planned_input_tokens": sum(batch["context"]["input_tokens"] for batch in batches),
                  "planned_answer_output_budget": sum(batch["context"]["output_tokens"] for batch in batches),
                  "pilots": results}, ensure_ascii=False, indent=2))
