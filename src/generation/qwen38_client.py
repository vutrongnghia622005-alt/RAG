"""OpenAI-compatible client for the local Qwen3.5-4B llama.cpp server.

The module path is retained for existing callers; the selected model is local.
"""

import hashlib
import json
import math
import os
import socket
import time
import re
from copy import deepcopy
import urllib.error
import urllib.parse
import urllib.request

from .legal_answer import QWEN_MODEL


CLAIMS_SCHEMA = {
    "type": "object", "additionalProperties": False, "required": ["claims"],
    "properties": {"claims": {"type": "array", "minItems": 1, "maxItems": 3, "items": {
        "type": "object", "additionalProperties": False, "required": ["text", "sources"],
        "properties": {
            "text": {"type": "string", "minLength": 1},
            "sources": {"type": "array", "minItems": 1, "maxItems": 5, "items": {
                "type": "object", "additionalProperties": False,
                "required": ["citation_id", "quote"],
                "properties": {"citation_id": {"type": "string", "pattern": "^S[1-5]$"},
                               "quote": {"type": "string", "minLength": 1}}}}}}}}}


class QwenClientError(RuntimeError):
    """Safe public error code with a separate payload for private evaluation logs."""

    def __init__(self, code, *, raw_payload=None):
        super().__init__(code)
        self.code = code
        self.raw_payload = raw_payload


def config(*, detailed=False):
    base = os.environ.get("RAG_QWEN_BASE_URL", "").rstrip("/")
    if not base:
        raise QwenClientError("RAG_QWEN_BASE_URL_missing")
    model = os.environ.get("RAG_QWEN_MODEL", QWEN_MODEL)
    if model != QWEN_MODEL:
        raise QwenClientError("local_model_alias_mismatch")
    parsed = urllib.parse.urlparse(base)
    try:
        port = parsed.port
        timeout = 600.0 if detailed else float(os.environ.get("RAG_QWEN_TIMEOUT_SECONDS", "120"))
        context = int(os.environ.get("RAG_QWEN_CONTEXT_TOKENS", "4096"))
    except ValueError as error:
        raise QwenClientError("invalid_local_configuration") from error
    local = parsed.hostname in {"localhost", "127.0.0.1", "::1"}
    internal = parsed.hostname == "legal-qwen-local" and port == 8080
    if (parsed.scheme != "http" or not (local or internal) or parsed.path != "/v1"
            or parsed.username or parsed.password or parsed.query or parsed.fragment):
        raise QwenClientError("endpoint_must_be_local_http_v1")
    if not math.isfinite(timeout) or timeout <= 0 or not 1 <= context <= 8192:
        raise QwenClientError("invalid_local_configuration")
    return {"base_url": base, "model": model, "timeout": timeout, "context_limit": context}


def response_schema(source_quotes=None, *, detailed=False, claim_count=None, ordered_headers=None):
    if claim_count is not None and (not detailed or not isinstance(claim_count, int)
                                    or isinstance(claim_count, bool) or claim_count < 1):
        raise QwenClientError("invalid_claim_count")
    if ordered_headers is not None and (
            not detailed or not isinstance(ordered_headers, (list, tuple)) or not ordered_headers
            or claim_count != len(ordered_headers) or not isinstance(source_quotes, dict)
            or len(source_quotes) not in (1, len(ordered_headers))
            or any(not isinstance(header, str) or not header.strip() or header.splitlines() != [header]
                   for header in ordered_headers)):
        raise QwenClientError("invalid_ordered_headers")
    if source_quotes is None and not detailed:
        return CLAIMS_SCHEMA
    schema = deepcopy(CLAIMS_SCHEMA)
    if detailed:
        del schema["properties"]["claims"]["maxItems"]
        sources = schema["properties"]["claims"]["items"]["properties"]["sources"]
        del sources["maxItems"]
        sources["items"]["properties"]["citation_id"]["pattern"] = r"^S[1-9][0-9]*$"
        if claim_count is not None:
            schema["properties"]["claims"].update(minItems=claim_count, maxItems=claim_count)
            sources["maxItems"] = 1
    if source_quotes is None:
        return schema
    if (not isinstance(source_quotes, dict) or not source_quotes
            or (not detailed and len(source_quotes) > 5)):
        raise QwenClientError("invalid_source_quote_choices")
    alternatives = []
    for citation_id, quotes in source_quotes.items():
        citation_pattern = r"S[1-9][0-9]*" if detailed else r"S[1-5]"
        if (not isinstance(citation_id, str) or not re.fullmatch(citation_pattern, citation_id)
                or not isinstance(quotes, list) or not 1 <= len(quotes) <= 16
                or any(not isinstance(quote, str) or not quote.strip() or len(quote) > 80
                       or quote.splitlines() != [quote] or not 1 <= len(re.findall(r"\S+", quote)) <= 8
                       for quote in quotes) or len(set(quotes)) != len(quotes)):
            raise QwenClientError("invalid_source_quote_choices")
        alternatives.append({"type": "object", "additionalProperties": False,
                             "required": ["citation_id", "quote"], "properties": {
                                 "citation_id": {"type": "string", "const": citation_id},
                                 "quote": {"type": "string", "enum": quotes}}})
    schema["properties"]["claims"]["items"]["properties"]["sources"]["items"] = {"oneOf": alternatives}
    if ordered_headers is not None:
        return {"type": "object", "additionalProperties": False, "required": ["paragraphs"],
                "properties": {"paragraphs": {"type": "array", "minItems": claim_count, "maxItems": claim_count,
                                               "items": {"type": "string", "minLength": 1}}}}
    return schema


def response_grammar(source_quotes=None, *, detailed=False, claim_count=None, ordered_headers=None):
    """Compile only this client's fixed answer shape as a user grammar (no chat-prefix prefill)."""
    schema = response_schema(source_quotes, detailed=detailed, claim_count=claim_count, ordered_headers=ordered_headers)

    def array_rule(item, limits):
        minimum, maximum = limits["minItems"], limits.get("maxItems")
        if maximum == 1:
            tail = ""
        else:
            repeat = ("*" if maximum is None else f"{{{minimum - 1},{maximum - 1}}}")
            tail = f' ("," ws {item}){repeat}'
        return f'"[" ws {item}{tail} "]" ws'

    def literal(value):
        return json.dumps(json.dumps(value, ensure_ascii=False), ensure_ascii=False)

    if ordered_headers is not None:
        paragraphs = ' "," ws '.join(f"paragraph-{index}" for index in range(len(ordered_headers)))
        rules = [r'root ::= "{" ws "\"paragraphs\"" ws ":" ws "[" ws ' + paragraphs + r' "]" ws "}" ws',
                 r'char ::= [^"\\\x7F\x00-\x1F] | [\\] (["\\/bfnrt] | "u" [0-9a-fA-F]{4})',
                 r'ws ::= [ \t\n\r]{0,8}']
        for index, header in enumerate(ordered_headers):
            prefix = json.dumps(json.dumps(header + " ", ensure_ascii=False)[:-1], ensure_ascii=False)
            rules.append(f'paragraph-{index} ::= {prefix} char+ "\\\"" ws')
        return "\n".join(rules) + "\n"

    claims = schema["properties"]["claims"]
    rules = [
        r'root ::= "{" ws "\"claims\"" ws ":" ws claims "}" ws',
        "claims ::= " + array_rule("claim", claims),
        r'claim ::= "{" ws "\"text\"" ws ":" ws string "," ws "\"sources\"" ws ":" ws sources "}" ws',
        "sources ::= " + array_rule("source", claims["items"]["properties"]["sources"]),
        r'string ::= "\"" char+ "\"" ws',
        r'char ::= [^"\\\x7F\x00-\x1F] | [\\] (["\\/bfnrt] | "u" [0-9a-fA-F]{4})',
        r'ws ::= [ \t\n\r]{0,8}',
    ]
    if source_quotes is None:
        citation = r'"\"S" [1-9] [0-9]* "\"" ws' if detailed else r'"\"S" [1-5] "\"" ws'
        rules += ["citation ::= " + citation,
                  r'source ::= "{" ws "\"citation_id\"" ws ":" ws citation "," ws "\"quote\"" ws ":" ws string "}" ws']
    else:
        rules.append("source ::= " + " | ".join(f"source-{index}" for index in range(len(source_quotes))))
        for index, (code, quotes) in enumerate(source_quotes.items()):
            options = " | ".join(literal(quote) for quote in quotes)
            rules.append(f'source-{index} ::= "{{" ws {literal("citation_id")} ws ":" ws {literal(code)} ws '
                         f'"," ws {literal("quote")} ws ":" ws ({options}) ws "}}" ws')
    return "\n".join(rules) + "\n"


def request_body(messages, *, output_tokens=384, source_quotes=None, detailed=False, claim_count=None, ordered_headers=None):
    settings = config(detailed=detailed)
    if (not isinstance(output_tokens, int) or isinstance(output_tokens, bool)
            or not 1 <= output_tokens <= (4096 if detailed else 384)):
        raise QwenClientError("invalid_output_token_budget")
    if (not isinstance(messages, list) or not messages
            or any(not isinstance(row, dict) or row.get("role") not in {"system", "user", "assistant"}
                   or not isinstance(row.get("content"), str) for row in messages)):
        raise QwenClientError("invalid_messages")
    return {"model": settings["model"], "messages": messages, "max_tokens": output_tokens,
            "temperature": 0, "chat_template_kwargs": {"enable_thinking": False},
            "grammar": response_grammar(source_quotes, detailed=detailed, claim_count=claim_count,
                                        ordered_headers=ordered_headers)}


def _request(path, *, body=None, timeout=None, root=False):
    settings = config()
    key = os.environ.get("RAG_QWEN_API_KEY", "")
    encoded = json.dumps(body, ensure_ascii=False).encode("utf-8") if body is not None else None
    headers = {"Content-Type": "application/json"}
    if key:
        headers["Authorization"] = f"Bearer {key}"
    base = settings["base_url"].removesuffix("/v1") if root else settings["base_url"]
    request = urllib.request.Request(base + path, data=encoded, headers=headers,
                                     method="POST" if encoded is not None else "GET")
    try:
        with urllib.request.urlopen(request, timeout=timeout or settings["timeout"]) as response:
            raw = response.read()
    except urllib.error.HTTPError as error:
        raise QwenClientError(f"endpoint_http_{error.code}") from None
    except (TimeoutError, socket.timeout):
        raise QwenClientError("endpoint_timeout") from None
    except urllib.error.URLError as error:
        if isinstance(error.reason, (TimeoutError, socket.timeout)):
            raise QwenClientError("endpoint_timeout") from None
        raise QwenClientError("endpoint_unavailable") from None
    except OSError:
        raise QwenClientError("endpoint_unavailable") from None
    try:
        payload = json.loads(raw)
    except (ValueError, UnicodeDecodeError):
        raise QwenClientError("endpoint_invalid_json", raw_payload=raw.decode("utf-8", errors="replace")) from None
    if not isinstance(payload, dict):
        raise QwenClientError("endpoint_invalid_response", raw_payload=payload)
    return payload


def verify_server():
    settings = config()
    health = _request("/health", timeout=min(settings["timeout"], 10), root=True)
    models = _request("/models", timeout=min(settings["timeout"], 10))
    if health.get("status") != "ok":
        raise QwenClientError("endpoint_not_healthy", raw_payload=health)
    available = models.get("data")
    if not isinstance(available, list) or not any(
            isinstance(row, dict) and row.get("id") == settings["model"] for row in available):
        raise QwenClientError("model_list_alias_mismatch", raw_payload=models)
    return {"health": health, "model": settings["model"], "models": available}


def count_input_tokens(messages, *, output_tokens=384, source_quotes=None, detailed=False, claim_count=None, ordered_headers=None):
    body = request_body(messages, output_tokens=output_tokens, source_quotes=source_quotes, detailed=detailed,
                        claim_count=claim_count, ordered_headers=ordered_headers)
    verify_server()
    payload = _request("/chat/completions/input_tokens", body=body,
                       timeout=min(config(detailed=detailed)["timeout"], 10))
    count = payload.get("input_tokens")
    if not isinstance(count, int) or isinstance(count, bool) or count <= 0:
        raise QwenClientError("invalid_input_token_count", raw_payload=payload)
    return count


def generate(messages, *, output_tokens=384, source_quotes=None, detailed=False, claim_count=None, ordered_headers=None):
    body = request_body(messages, output_tokens=output_tokens, source_quotes=source_quotes, detailed=detailed,
                        claim_count=claim_count, ordered_headers=ordered_headers)
    verify_server()
    started = time.monotonic()
    payload = _request("/chat/completions", body=body, timeout=config(detailed=detailed)["timeout"])
    elapsed = time.monotonic() - started
    if payload.get("model") != QWEN_MODEL:
        raise QwenClientError("response_model_alias_mismatch", raw_payload=payload)
    try:
        choice = payload["choices"][0]
        message = choice["message"]
        answer = message["content"]
    except (KeyError, IndexError, TypeError):
        raise QwenClientError("endpoint_invalid_response", raw_payload=payload) from None
    if choice.get("finish_reason") != "stop":
        raise QwenClientError("response_incomplete", raw_payload=payload)
    if message.get("reasoning_content") or (isinstance(answer, str) and
                                            ("<think>" in answer or "</think>" in answer)):
        raise QwenClientError("response_contains_thinking", raw_payload=payload)
    if not isinstance(answer, str) or not answer.strip():
        raise QwenClientError("response_empty_answer", raw_payload=payload)
    return {"model": payload["model"], "answer": answer,
            "usage": payload.get("usage", {}), "finish_reason": choice["finish_reason"],
            "elapsed_seconds": elapsed, "provider_model_revision": payload.get("model_revision"),
            "system_fingerprint": payload.get("system_fingerprint"), "raw_payload": payload,
            "request_sha256": hashlib.sha256(json.dumps(body, ensure_ascii=False).encode()).hexdigest()}
