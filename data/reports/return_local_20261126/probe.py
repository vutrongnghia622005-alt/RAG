import json
import sys
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
from src.retrieval.legal_retriever import LegalRetriever
from src.generation.legal_answer import load_pages
from src.generation.legal_pipeline import answer_from_retrieval,public_result,write_audit
root=Path(__file__).resolve().parent
question="Theo khoản 2 Điều 45 Luật Đất đai 31/2024/QH15, ngoài Luật Đất đai còn phải tuân theo những luật nào?"
retrieval=LegalRetriever().search_for_answer(question)
(root/"retrieval.json").write_text(json.dumps(retrieval,ensure_ascii=False,indent=2)+"\n")
result=answer_from_retrieval(question,retrieval,load_pages(),live=True,detailed=True,
 allow_broad_questions=True,answer_cache_dir=None,question_id="return_local_20261126",
 before_generate=lambda row:write_audit(root/"audit.jsonl",{"event":"request_attempt",**row}))
(root/"result.json").write_text(json.dumps(public_result(result),ensure_ascii=False,indent=2)+"\n")
(root/"debug.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n")
write_audit(root/"audit.jsonl",public_result(result))
print(json.dumps({"status":result["status"],"model":result.get("model"),"generation_requests":result["generation_requests"],"usage":result.get("usage")},ensure_ascii=False))
