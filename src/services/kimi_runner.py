"""Resident backend for the two Kimi arms and the uncached benchmark control."""
import hashlib
import os
import time
from datetime import date

from src.generation.detailed_pipeline import answer_detailed
from src.generation.kimi_client import KimiClient, KimiError, NVIDIA
from src.generation.kimi_pipeline import answer_optimized, cloud_allowed, pack, prepare
from src.generation.legal_answer import load_pages
from src.generation.legal_pipeline import public_result
from src.retrieval.kimi_retrieval import CROSS, GroupRetriever, INDEX, classify


KIMI_MESSAGES = {
    "kimi_missing_key": "Máy chủ chưa cấu hình khóa Kimi.",
    "kimi_http_401": "Moonshot từ chối khóa API (401). Hãy nhập lại khóa từ Kimi Console bằng lệnh KIMI_PROVIDER=moonshot bash scripts/kimi_rag.sh web-connect trong Terminal.",
    "kimi_http_403": "Moonshot từ chối quyền truy cập (403). Hãy kiểm tra quyền của tài khoản và giới hạn địa chỉ IP.",
    "kimi_http_429": "Kimi báo quá giới hạn hoặc thiếu hạn mức (429). Hãy kiểm tra hạn mức và số dư API.",
    "kimi_timeout": "Không kết nối hoặc gửi được yêu cầu tới Kimi. Hãy kiểm tra mạng.",
    "kimi_cancelled": "Đã dừng soạn câu trả lời.",
    "kimi_http_504": "Máy chủ trung gian đã ngắt lượt chờ Kimi (504).",
    "kimi_network": "Máy chủ không kết nối được với Kimi. Hãy kiểm tra mạng.",
}

NVIDIA_MESSAGES = {
    "kimi_missing_key": "Chưa có khóa NVIDIA. Chạy bash scripts/kimi_rag.sh web-free trong Terminal để nhập khóa.",
    "kimi_http_401": "NVIDIA từ chối khóa (401). Tạo khóa tại NVIDIA Build rồi chạy lại bash scripts/kimi_rag.sh web-free.",
    "kimi_http_403": "NVIDIA từ chối quyền truy cập (403). Hãy kiểm tra quyền sử dụng model của tài khoản.",
    "kimi_http_429": "Đã chạm giới hạn của NVIDIA (429). Hãy thử lại sau.",
}

GEMINI_MESSAGES = {
    "kimi_truncated": "Gemini đã dừng do giới hạn đầu ra. Hãy thu hẹp các vấn đề cần phân tích trong một lượt.",
    "kimi_content_filtered": "Google đã dừng phản hồi theo bộ lọc nội dung của dịch vụ.",
    "kimi_unexpected_tool_response": "Gemini trả dạng công cụ chưa phù hợp với giao diện hiện tại. Hãy thử lại.",
    "kimi_missing_key": "Chưa có khóa Gemini. Chạy bash scripts/gemini_rag.sh web trong Terminal để nhập GEMINI_API_KEY.",
    "kimi_http_400": "Google từ chối yêu cầu (400). Kiểm tra khóa API và quyền dùng Gemini Helium.",
    "kimi_http_401": "Google từ chối khóa Gemini (401). Hãy nhập lại GEMINI_API_KEY.",
    "kimi_http_403": "Google từ chối quyền truy cập Gemini (403). Kiểm tra quyền khóa và tài khoản.",
    "kimi_http_404": "Tài khoản chưa truy cập được model gemini-helium (404).",
    "kimi_http_429": "Đã chạm hạn mức Gemini (429). Kiểm tra quota và thử lại sau.",
    "kimi_http_502": "Cổng dịch vụ Google tạm thời gặp lỗi (502). Hãy thử lại sau.",
    "kimi_http_503": "Gemini tạm thời không khả dụng (503). Đã thử lại nhưng Google vẫn chưa phục hồi. Hãy thử lại sau.",
    "kimi_http_504": "Google đã ngắt lượt chờ Gemini (504).",
    "kimi_timeout": "Không kết nối hoặc gửi được yêu cầu tới Gemini. Hãy kiểm tra mạng.",
    "kimi_network": "Máy chủ không kết nối được với Gemini. Hãy kiểm tra mạng.",
    "kimi_cancelled": "Đã dừng soạn câu trả lời.",
}


def selected_arm():
    arm = os.getenv("DIALUAT_ARM", "C").upper()
    if arm not in ("A", "B", "C"):
        raise ValueError("DIALUAT_ARM phải là A, B hoặc C")
    return arm


def metrics():
    return dict(first_ms=None, embed_ms=0, retrieve_ms=0, rerank_ms=0, pack_ms=0,
                llm_ms=0, llm_calls=0, verify_ms=0, input_tokens=None, output_tokens=None,
                approved_ms=None)


def legacy(question, found, pages, live, client, timing, progress):
    # B deliberately uses the local tokenizer and Qwen context limit for batch parity.
    def generate(messages, **kwargs):
        progress("Đang soạn câu trả lời…")
        return client.generate(messages, timing=timing, complex_query=complex_query, on_progress=progress, **kwargs)

    complex_query = (classify(question, found["filters"]) in ("multi", "article")
                     or bool(CROSS.search(question)))
    result = public_result(answer_detailed(question, found, pages, live=live, allow_broad_questions=True,
                                           generator=generate if client else None))
    elapsed = result["elapsed_seconds"]
    timing["pack_ms"] = elapsed.get("context", 0) * 1000
    timing["embed_ms"] = elapsed.get("query_embedding", 0) * 1000
    timing["verify_ms"] = elapsed.get("verification", 0) * 1000
    if not client:
        timing.update(llm_calls=result["generation_requests"],
                      llm_ms=elapsed.get("generation_request_total", 0) * 1000,
                      input_tokens=result.get("usage", {}).get("prompt_tokens"),
                      output_tokens=result.get("usage", {}).get("completion_tokens"))
    result["kimi_status"] = {"needs_human_review": "pass", "partial_review": "partial",
                             "answerable": "sources", "retrieval_only": "fallback"}.get(result["status"], "blocked")
    errors = [b.get("error", "") for b in result.get("batches", [])] + [result.get("reason") or ""]
    for error in errors:
        if error.startswith(("endpoint_", "response_", "RAG_QWEN_")):
            result.update(kimi_status="error", reason=error)
            break
    if client:
        result.update(model=client.model)
        result.pop("runtime", None)
    return result


class KimiRunner:
    def __init__(self, arm="C", *, client=None, warm=True, public_qa=False, agentic=False):
        self.arm = arm
        self.agentic = agentic and arm == "C"
        self.retriever = GroupRetriever(warm=False)
        self.pages = load_pages()
        self.client = client if client is not None else KimiClient()
        self.approved = set(os.getenv("KIMI_APPROVED_SHA256", "").split())
        # Only the server operator can enable public questions. An explicit
        # allowlist always wins, and cloud_allowed still screens the question.
        self.public_qa = arm == "C" and public_qa and not self.approved
        self.dense_error = None
        if warm:
            try:
                self.retriever.warmup()
            except Exception as error:
                self.dense_error = type(error).__name__

    def close(self):
        self.client.close()

    def health(self):
        endpoint = self.client.endpoint
        return dict(arm=self.arm, dense_ready=self.retriever.dense_ready, dense_error=self.dense_error,
                    public_qa=self.public_qa, agentic=self.agentic,
                    rate_limit=getattr(self.client, "quota_status", lambda: None)(),
                    generation_provider="gemini" if endpoint.provider == "gemini" else "kimi",
                    generation_model=endpoint.model, generation_model_id=endpoint.model,
                    provider=dict(provider=endpoint.provider, mode="cloud", model=endpoint.model,
                                  connection=getattr(self.client, "connection", "not_checked")))

    def answer(self, question, generate=True, as_of_date=None, on_progress=None):
        if not isinstance(question, str) or not 1 <= len(question.strip()) <= 12000 or type(generate) is not bool:
            raise ValueError("Câu hỏi hoặc chế độ sinh không hợp lệ")
        if as_of_date:
            date.fromisoformat(as_of_date)
        digest = hashlib.sha256(question.encode()).hexdigest()
        result, _ = self.run(question, self.arm, generate=generate, as_of_date=as_of_date,
                             approved=self.public_qa or digest in self.approved, progress=on_progress)
        return result

    def run(self, question, arm, *, generate=True, as_of_date=None, approved=False, progress=None,
            preflight=False):
        if arm not in ("A", "B", "C"):
            raise ValueError("unknown_arm")
        progress = progress or (lambda _: None)
        timing = metrics()
        started = time.monotonic()
        progress("Đang tìm và đối chiếu nguồn…")
        if arm == "C":
            found = self.retriever.search(question, as_of_date)
        elif self.dense_error:
            found = dict(status="insufficient_evidence", filters={}, results=[], reason="dense_unavailable",
                         corpus_version=INDEX["corpus_version"])
        else:
            found = self.retriever.base.search_for_answer(question, as_of_date=as_of_date)
        timing["retrieve_ms"] = (time.monotonic() - started) * 1000
        for key in ("embed_ms", "rerank_ms"):
            timing[key] = sum(g.get(key, 0) for g in found.get("groups", []))
        if found["results"]:
            progress("Đã tìm thấy căn cứ. Đang kiểm tra phạm vi và nguồn gốc…")
        prepared = None
        if arm == "C":
            phase = time.monotonic()
            prepared = prepare(question, found, self.pages, self.retriever.h.metadata, approved=approved)
            timing["verify_ms"] = (time.monotonic() - phase) * 1000
            gate = prepared["gate_status"]
            result = dict(status=gate, gate_status=gate, kimi_status="blocked" if gate != "answerable" else "sources",
                          question=question, evidence=prepared["evidence"]["evidence"], groups=prepared["groups"],
                          kind=found["kind"], reason=found.get("reason"), safe_reply=prepared["safe_reply"],
                          elapsed_seconds={}, semantic_support="not_verified")
        permitted = prepared["cloud_safe"] if prepared else cloud_allowed(question, approved)
        try:
            if arm in ("A", "B"):
                live = generate and (arm == "A" or (permitted and self.client.ready))
                result = legacy(question, found, self.pages, live, self.client if arm == "B" else None,
                                timing, progress)
            if result["gate_status"] == "answerable" and arm != "A":
                literal = prepared and prepared["literal_only"] and prepared["exact_complete"]
                if literal:
                    answer_optimized(prepared, result, self.client, timing, progress)
                elif preflight and prepared:
                    if not prepared["cloud_safe"]:
                        raise ValueError("not_approved")
                    phase = time.monotonic()
                    pack(prepared)
                    timing["pack_ms"] = (time.monotonic() - phase)*1000
                    result["kimi_status"] = "prepared"
                elif not generate:
                    pass
                elif not self.client.ready:
                    raise KimiError("kimi_missing_key")
                elif not permitted:
                    result.update(status="retrieval_only", kimi_status="blocked", reason="cloud_not_approved",
                                  safe_reply="Câu hỏi chưa được phép gửi tới API. Chỉ hiển thị nguồn trên máy.")
                elif arm == "C":
                    if hasattr(progress, "preview"):
                        progress.preview(result["evidence"], result["groups"])
                    if self.agentic:
                        from src.generation.legal_agent import answer_agent
                        answer_agent(prepared, result, self.client, timing, progress,
                                     retriever=self.retriever, pages=self.pages, found=found)
                    else:
                        answer_optimized(prepared, result, self.client, timing, progress)
        except KimiError as error:
            if arm == "B":
                result = legacy(question, found, self.pages, False, self.client, timing, progress)
            message = KIMI_MESSAGES.get(str(error), "Kimi không trả về kết quả hoàn chỉnh.")
            if self.client.endpoint == NVIDIA:
                message = NVIDIA_MESSAGES.get(str(error), message)
            elif self.client.endpoint.provider == "gemini":
                message = GEMINI_MESSAGES.get(str(error), "Gemini không trả về kết quả hoàn chỉnh.")
                if str(error) == "kimi_http_429":
                    quota = getattr(self.client, "quota_status", lambda: None)()
                    result["rate_limit"] = quota
                    if quota:
                        if quota["zero_limit"]:
                            message = "Gemini báo hạn mức bằng 0 (429). Kiểm tra quyền dùng model và quota project trong AI Studio."
                        elif quota["scope"] == "day":
                            message = "Gemini báo hết hạn mức ngày (429). Cần chờ quota ngày được đặt lại hoặc kiểm tra project trong AI Studio."
                            daily_limit = next((row["limit"] for row in quota["limits"]
                                                if row["dimension"] == "requests_day" and row["limit"] is not None), None)
                            if daily_limit is not None:
                                tier = " miễn phí" if quota.get("tier") == "free" else ""
                                message = f"Gemini Helium đã hết hạn mức{tier} {daily_limit} request/ngày (429)."
                            if quota.get("provider_retry_after_seconds"):
                                minutes = max(1, (quota["retry_after_seconds"] + 59) // 60)
                                message += f" Google đề nghị thử lại sau khoảng {minutes} phút."
                        elif quota["scope"] == "minute":
                            message = f"Gemini đang giới hạn lượt gọi hoặc token theo phút (429). Thử lại sau ít nhất {quota['retry_after_seconds']} giây."
                        else:
                            message = "Gemini từ chối do hạn mức (429), chưa cung cấp loại hạn mức hoặc thời điểm phục hồi. Kiểm tra quota project trong AI Studio."
            result.update(status="retrieval_only", kimi_status="cancelled" if str(error) == "kimi_cancelled" else "error",
                          reason=str(error),
                          safe_reply=message + " Bạn vẫn có thể đọc nguyên văn nguồn bên dưới.")
        elapsed = time.monotonic() - started
        timing["ms"] = elapsed * 1000
        if result["kimi_status"] in ("literal", "pass", "partial"):
            timing["approved_ms"] = timing["ms"]
        result["elapsed_seconds"].update(total=elapsed, retrieval=timing["retrieve_ms"]/1000,
                                         generation_request_total=timing["llm_ms"]/1000)
        result.update(timing=timing, generation_requests=timing["llm_calls"], arm=arm,
                      corpus_version=INDEX["corpus_version"], answer_cache="disabled",
                      retrieval_route=found.get("retrieval_route"))
        if arm != "A":
            result.update(model=self.client.model, usage={"prompt_tokens": timing["input_tokens"],
                                              "completion_tokens": timing["output_tokens"]})
        return result, found
