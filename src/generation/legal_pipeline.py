"""Run the evidence gate before local generation and keep source excerpts on failure."""

import json
import hashlib
import os
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

from .legal_answer import build_evidence, check_citations, evidence_gate, prepare_context
from .qwen38_client import QwenClientError, config, generate


def _answer_cache_path(directory, result, context, settings):
    runtime = result.get("runtime") or {}
    identity_keys = ("api_alias", "gguf_sha256", "gguf_revision", "server_image")
    if (directory is None or not result.get("index_manifest_sha256")
            or not all(isinstance(runtime.get(key), str) and runtime[key] for key in identity_keys)):
        return None
    contract = {"policy_version": 1, "context_sha256": context["context_sha256"],
                "runtime": result["runtime"], "index_manifest_sha256": result["index_manifest_sha256"],
                "model": settings["model"], "context_limit": settings["context_limit"],
                "output_tokens": context["output_tokens"], "safety_tokens": 64}
    if context.get("response_schema_sha256"):
        contract.update({"response_schema_sha256": context["response_schema_sha256"],
                         "source_quote_policy_version": context["source_quote_policy_version"]})
    if result.get("answer_scope") == "retrieved_sources_only":
        contract["broad_cache_policy_version"] = 2
    key = hashlib.sha256(json.dumps(contract, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
    return Path(directory) / f"{key}.json"


def _read_answer_cache(path):
    try:
        record = json.loads(path.read_text())
        if (not isinstance(record, dict) or set(record) != {"policy_version", "key", "answer"}
                or type(record["policy_version"]) is not int or record["policy_version"] != 1
                or record["key"] != path.stem
                or not isinstance(record["answer"], str) or not record["answer"].strip()):
            return None, "invalid"
        return record["answer"], "hit"
    except FileNotFoundError:
        return None, "miss"
    except (OSError, ValueError, UnicodeError, RecursionError):
        return None, "invalid"


def _write_answer_cache(path, answer):
    temporary = None
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent,
                                         suffix=".json", delete=False) as stream:
            temporary = Path(stream.name)
            json.dump({"policy_version": 1, "key": path.stem, "answer": answer}, stream, ensure_ascii=False)
        os.replace(temporary, path)
        return True
    except (OSError, ValueError, UnicodeError):
        return False
    finally:
        if temporary is not None:
            try:
                temporary.unlink(missing_ok=True)
            except OSError:
                pass


def _article_intro_only(check, evidence):
    kinds = {row["citation_id"]: row["chunk_type"] for row in evidence["evidence"]}
    used = check.get("used_citations") or []
    return bool(used) and all(kinds.get(citation_id) == "article_intro" for citation_id in used)


def answer_from_retrieval(question, retrieval, pages, *, live=False, question_id=None, before_generate=None,
                          allow_broad_questions=False, compact_context=False, answer_cache_dir=None, detailed=False):
    if detailed or (allow_broad_questions and retrieval.get("conditional_context")):
        from .detailed_pipeline import answer_detailed
        return answer_detailed(question, retrieval, pages, live=live, question_id=question_id,
                               before_generate=before_generate, allow_broad_questions=allow_broad_questions,
                               answer_cache_dir=answer_cache_dir)
    started = time.monotonic()
    evidence = build_evidence(retrieval, pages, question=question)
    gate = evidence_gate(evidence, allow_broad_questions=allow_broad_questions)
    broad_scope = gate == "answerable" and allow_broad_questions and evidence_gate(evidence) != "answerable"
    reason = evidence.get("reason")
    if gate != "answerable" and not reason:
        reason = ("invalid_source_evidence" if evidence["rejected"] else
                  "multi_article_coverage_unverified" if len(evidence["filters"].get("article_numbers") or []) > 1
                  else "article_legal_status_unverified" if gate == "temporal_verification_required"
                  else "question_scope_ambiguous" if gate == "needs_clarification"
                  else "evidence_coverage_unverified")
    result = {"question_id": question_id, "question": question, "status": gate,
              "gate_status": gate, "reason": reason,
              "corpus_version": evidence["corpus_version"],
              "retrieval_configuration": evidence["configuration"],
              "evidence": evidence["evidence"], "rejected": evidence["rejected"],
              "generation_requests": 0, "elapsed_seconds": dict(retrieval.get("elapsed_seconds", {})),
              "semantic_support": "not_verified", "answer_cache": "disabled"}
    if broad_scope:
        result.update({"answer_scope": "retrieved_sources_only", "coverage_verified": False})
    if evidence.get("conditional_context"):
        result.update(answer_scope="conditional_sources_only", coverage_verified=False,
                      conditional_context=evidence["conditional_context"],
                      scope_notice=evidence["conditional_context"]["notice"])
    result["elapsed_seconds"]["evidence_validation"] = time.monotonic() - started
    manifest_path = Path("models/local_qwen35_manifest.json")
    if manifest_path.is_file():
        manifest = json.loads(manifest_path.read_text())
        result["runtime"] = {key: manifest[key] for key in (
            "api_alias", "gguf_sha256", "gguf_revision", "server_image", "application_image_id")}
    result["retrieval_model_revision"] = retrieval.get("model_revision")
    index_manifest = Path("data/processed/embeddinggemma2/legal_f64d025715f6b133/manifest.json")
    if index_manifest.is_file():
        result["index_manifest_sha256"] = hashlib.sha256(index_manifest.read_bytes()).hexdigest()
    if gate != "answerable" or not live:
        result["presentation"] = "Kết quả tra cứu" if gate == "answerable" else "Cần bổ sung căn cứ hoặc xác minh"
        result["elapsed_seconds"]["answer_pipeline"] = time.monotonic() - started
        return result
    try:
        settings = config()
        result["model"] = settings["model"]
        phase = time.monotonic()
        context = prepare_context(question, evidence, context_limit=settings["context_limit"],
                                  output_tokens=384, allow_broad_questions=allow_broad_questions,
                                  compact_context=compact_context)
        result["elapsed_seconds"]["context"] = time.monotonic() - phase
        result["input_tokens"] = context.get("input_tokens")
        if context["status"] != "answerable":
            result.update({"status": "retrieval_only", "reason": context.get("reason", "context_unavailable"),
                           "presentation": "Kết quả tra cứu"})
        else:
            result["context_sha256"] = context["context_sha256"]
            request_options = {}
            citation_options = {}
            if context.get("answer_groups"):
                result["answer_groups"] = context["answer_groups"]
                citation_options["answer_groups"] = context["answer_groups"]
            if "source_quotes" in context:
                request_options["source_quotes"] = context["source_quotes"]
                result["response_schema_sha256"] = context["response_schema_sha256"]
            cache_path = _answer_cache_path(answer_cache_dir, result, context, settings)
            output, check = None, None
            if cache_path is not None:
                phase = time.monotonic()
                cached, result["answer_cache"] = _read_answer_cache(cache_path)
                if cached is not None:
                    check_started = time.monotonic()
                    cached_check = check_citations(cached, evidence, **citation_options)
                    result["elapsed_seconds"]["citation_check"] = time.monotonic() - check_started
                    if (cached_check["status"] == "needs_human_review"
                            and not (broad_scope and _article_intro_only(cached_check, evidence))):
                        output = {"answer": cached, "elapsed_seconds": 0}
                        check = cached_check
                        result["elapsed_seconds"]["generation_request_total"] = 0
                    else:
                        result["answer_cache"] = "invalid"
                result["elapsed_seconds"]["answer_cache"] = time.monotonic() - phase
            if output is None:
                if before_generate:
                    before_generate({"question_id": question_id, "model": settings["model"],
                                     "sent_at_utc": datetime.now(timezone.utc).isoformat(),
                                     "context_sha256": context["context_sha256"]})
                result["generation_requests"] = 1
                phase = time.monotonic()
                try:
                    output = generate(context["messages"], output_tokens=context["output_tokens"], **request_options)
                finally:
                    result["elapsed_seconds"]["generation_request_total"] = time.monotonic() - phase
                phase = time.monotonic()
                check = check_citations(output["answer"], evidence, **citation_options)
                result["elapsed_seconds"]["citation_check"] = time.monotonic() - phase
                intro_only = (check["status"] == "needs_human_review" and broad_scope
                              and _article_intro_only(check, evidence))
                if intro_only:
                    result["coverage_warning"] = "article_intro_only"
                if check["status"] == "needs_human_review" and cache_path is not None and not intro_only:
                    if not _write_answer_cache(cache_path, output["answer"]):
                        result["answer_cache_write"] = "failed"
            result["elapsed_seconds"]["generation"] = output["elapsed_seconds"]
            result["usage"] = output.get("usage", {})
            result["citation_check"] = {key: value for key, value in check.items()
                                        if key not in {"claims", "rendered_answer"}}
            result["_diagnostics"] = {"raw_answer": output["answer"], "raw_payload": output.get("raw_payload")}
            if check["status"] == "needs_human_review":
                result.update({"status": "needs_human_review", "presentation": "Bản nháp chờ duyệt nội dung",
                               "review_draft": check["rendered_answer"], "claims": check["claims"]})
            else:
                reason = ("answer_format_failed" if any(error.startswith("answer_group")
                                                        for error in check["errors"]) else "citation_check_failed")
                result.update({"status": "retrieval_only", "reason": reason,
                               "presentation": "Kết quả tra cứu"})
    except (QwenClientError, OSError, ValueError, KeyError, TypeError) as error:
        result.update({"status": "retrieval_only", "reason": getattr(error, "code", "generation_input_error"),
                       "presentation": "Kết quả tra cứu"})
        result["_diagnostics"] = {"error_type": type(error).__name__,
                                  "raw_payload": getattr(error, "raw_payload", None)}
    result["elapsed_seconds"]["answer_pipeline"] = time.monotonic() - started
    return result


def public_result(result):
    return {key: value for key, value in result.items() if not key.startswith("_")}


def write_audit(path, result):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a") as stream:
        stream.write(json.dumps({"recorded_at_utc": datetime.now(timezone.utc).isoformat(), **result},
                                ensure_ascii=False) + "\n")
