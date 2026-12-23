"""Run three local DEV probes without gold labels or answer-cache reuse."""
import hashlib
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))
from src.generation.legal_answer import load_pages
from src.generation.legal_pipeline import answer_from_retrieval, public_result, write_audit
from src.retrieval.legal_retriever import LegalRetriever

ROOT = Path(__file__).resolve().parent
CASES = {
    "conditional": "Khoản 1 Điều 19 giới hạn số lượng nhà ở của người nước ngoài ra sao?",
    "conflict": "Theo khoản 1 Điều 9 Luật Đất đai 27/2023/QH15, đất được phân nhóm ra sao?",
    "reasoning": "Đối chiếu khoản 1 Điều 28 và khoản 1 Điều 32 Nghị định 96/2024/NĐ-CP, điểm thi tối thiểu của người xin chứng chỉ môi giới và quyền hành nghề sau khi chứng chỉ hết hạn được quy định thế nào?",
}

case = sys.argv[1]
question = CASES[case]
destination = ROOT / f"native_{case}.json"
if destination.exists():
    raise SystemExit("Existing native result preserved; use a new run directory.")
started = time.monotonic()
retriever = LegalRetriever()
retrieval = retriever.search_for_answer(question)
retrieval["elapsed_seconds"]["retrieval"] = time.monotonic() - started
del retriever
(ROOT / f"native_{case}_retrieval.json").write_text(json.dumps(retrieval, ensure_ascii=False, indent=2) + "\n")
result = answer_from_retrieval(
    question, retrieval, load_pages(), live=True, detailed=True,
    allow_broad_questions=True, answer_cache_dir=None, question_id=f"conditional_dev_{case}",
    before_generate=lambda row: write_audit(ROOT / "native_audit.jsonl", {"event": "request_attempt", **row}),
)
result["elapsed_seconds"]["total"] = time.monotonic() - started
destination.write_text(json.dumps(public_result(result), ensure_ascii=False, indent=2) + "\n")
(ROOT / f"native_{case}_debug.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
write_audit(ROOT / "native_audit.jsonl", public_result(result))
print(json.dumps({"case": case, "status": result["status"], "reason": result.get("reason"),
                  "requests": result["generation_requests"], "usage": result.get("usage"),
                  "seconds": result["elapsed_seconds"], "sha256": hashlib.sha256(destination.read_bytes()).hexdigest()},
                 ensure_ascii=False), flush=True)
