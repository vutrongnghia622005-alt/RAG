"""Gemini Helium through Google's native or OpenAI-compatible streaming API."""

import asyncio
import json
import math
import os
import random
import re
import time

from .kimi_client import Endpoint, KimiClient, KimiError


GEMINI = Endpoint("gemini", "gemini-helium", "https://generativelanguage.googleapis.com/v1beta/openai",
                  "GEMINI_API_KEY")
NATIVE_STREAM = "https://generativelanguage.googleapis.com/v1beta/models/gemini-helium:streamGenerateContent?alt=sse"


async def native_response_lines(lines, model):
    """Normalize Google's public answer and usage into the existing audited reader."""
    async for line in lines:
        if not line or line.startswith((":", "event:")):
            continue
        if not line.startswith("data:"):
            raise KimiError("kimi_bad_stream")
        event = json.loads(line[5:])
        if not isinstance(event, dict) or "error" in event:
            # Stream errors must not replay a partially delivered answer.
            raise KimiError("kimi_invalid_response")
        if event.get("promptFeedback", {}).get("blockReason"):
            raise KimiError("kimi_content_filtered")
        candidates = event.get("candidates", [])
        if not isinstance(candidates, list) or len(candidates) > 1:
            raise KimiError("kimi_invalid_response")
        for candidate in candidates:
            content = []
            for part in candidate.get("content", {}).get("parts", []):
                if part.get("thought"):
                    continue
                if "functionCall" in part:
                    raise KimiError("kimi_unexpected_tool_response")
                if "text" in part:
                    if not isinstance(part["text"], str):
                        raise KimiError("kimi_bad_stream")
                    content.append(part["text"])
            choice = {"delta": {"content": "".join(content)}}
            finish = candidate.get("finishReason")
            if finish is not None:
                if finish == "STOP":
                    choice["finish_reason"] = "stop"
                elif finish == "MAX_TOKENS":
                    choice["finish_reason"] = "length"
                elif finish in {"SAFETY", "RECITATION", "BLOCKLIST", "PROHIBITED_CONTENT", "SPII"}:
                    choice["finish_reason"] = "content_filter"
                else:
                    raise KimiError("kimi_invalid_finish_reason")
            yield "data: " + json.dumps({"model": model, "choices": [choice]})
        metadata = event.get("usageMetadata")
        if isinstance(metadata, dict):
            usage = {}
            prompt = metadata.get("promptTokenCount")
            if type(prompt) is int and prompt >= 0:
                usage["prompt_tokens"] = prompt
            completion = [metadata.get(key, 0) for key in ("candidatesTokenCount", "thoughtsTokenCount")]
            if all(type(value) is int and value >= 0 for value in completion):
                usage["completion_tokens"] = sum(completion)
            if usage:
                yield "data: " + json.dumps({"model": model, "choices": [], "usage": usage})
    yield "data: [DONE]"


def quota_details(payload, retry_after=None):
    """Read quota dimensions and wait hints, excluding project IDs and raw messages."""
    # Google's streaming compatibility endpoint can wrap RPC errors in an array.
    entries = payload if isinstance(payload, list) else [payload]
    errors = [row["error"] for row in entries
              if isinstance(row, dict) and isinstance(row.get("error"), dict)]
    limits, delays = [], []
    if isinstance(retry_after, str) and len(retry_after) <= 24 and re.fullmatch(r"\d+(?:\.\d+)?", retry_after.strip()):
        delays.append(float(retry_after))
    details = [detail for error in errors if isinstance(error.get("details"), list)
               for detail in error["details"]]
    for detail in details:
        if not isinstance(detail, dict):
            continue
        delay = detail.get("retryDelay")
        if isinstance(delay, str) and len(delay) <= 24 and re.fullmatch(r"\d+(?:\.\d+)?s", delay):
            delays.append(float(delay[:-1]))
        violations = detail.get("violations", [])
        for violation in violations if isinstance(violations, list) else []:
            if not isinstance(violation, dict):
                continue
            identifier = str(violation.get("quotaId", "")).lower()
            dimension = "unknown"
            for suffix, label in (("perday", "day"), ("perminute", "minute")):
                if suffix in identifier:
                    dimension = ("tokens_" if "token" in identifier else "requests_") + label
                    break
            raw_limit = str(violation.get("quotaValue", ""))
            limit = int(raw_limit) if raw_limit.isdigit() and len(raw_limit) <= 18 else None
            limits.append({"dimension": dimension, "limit": limit})
    message = "\n".join(str(error.get("message", "")) for error in errors)
    if not delays:
        match = re.search(r"retry (?:in|after)\s+(\d+(?:\.\d+)?)s", message, re.I)
        if match and len(match[1]) <= 24:
            delays.append(float(match[1]))
    daily = any(row["dimension"].endswith("_day") for row in limits) or bool(
        re.search(r"per.?day|daily|\bRPD\b|\bTPD\b", message, re.I))
    minute = any(row["dimension"].endswith("_minute") for row in limits) or bool(
        re.search(r"per.?minute|\bRPM\b|\bTPM\b", message, re.I))
    zero = any(row["limit"] == 0 for row in limits) or bool(re.search(r"\blimit:\s*0\b", message, re.I))
    delay = max(delays, default=60)
    delay = min(86400, max(1, math.ceil(delay)))
    if zero or (daily and not delays):
        delay = max(3600, delay)
    return {"scope": "day" if daily else "minute" if minute else "unknown", "limits": limits,
            "tier": "free" if re.search(r"free.?tier", message + str(details), re.I) else "unknown",
            "provider_retry_after_seconds": min(86400, max(1, math.ceil(max(delays)))) if delays else None,
            "zero_limit": zero, "retry_after_seconds": delay,
            "retryable": not daily and not zero and (minute or bool(delays))}


class GeminiClient(KimiClient):
    """Reuse streaming, cancellation, token accounting and the audited JSON interface."""

    def __init__(self, *, transport=None, api_format=None):
        if os.getenv("GEMINI_MODEL", "") not in ("", GEMINI.model):
            raise ValueError("GEMINI_MODEL phải là gemini-helium")
        self.api_format = api_format or os.getenv("GEMINI_API_FORMAT", "openai")
        if self.api_format not in ("native", "openai"):
            raise ValueError("GEMINI_API_FORMAT phải là native hoặc openai")
        super().__init__(transport=transport, endpoint=GEMINI)
        if self.ready and self.api_format == "native":
            del self._client.headers["Authorization"]
            self._client.headers["x-goog-api-key"] = self._key
        self._quota = None
        self._retry_at = 0

    def _request(self, body):
        if self.api_format != "native":
            return super()._request(body)
        payload = {
            "contents": [{"role": "model" if row["role"] == "assistant" else "user",
                          "parts": [{"text": row["content"]}]} for row in body["messages"]
                         if row["role"] != "system"],
            "systemInstruction": {"parts": [{"text": "\n".join(row["content"] for row in body["messages"]
                                                                  if row["role"] == "system")}]},
            "generationConfig": {"maxOutputTokens": body["max_tokens"],
                                 "thinkingConfig": {"thinkingLevel": body["reasoning_effort"].upper()}}}
        response_format = body.get("response_format", {})
        if response_format.get("type") in ("json_object", "json_schema"):
            payload["generationConfig"]["responseMimeType"] = "application/json"
        if response_format.get("type") == "json_schema":
            payload["generationConfig"]["responseJsonSchema"] = response_format["json_schema"]["schema"]
        return NATIVE_STREAM, payload

    def _response_lines(self, response):
        if self.api_format == "native":
            return native_response_lines(response.aiter_lines(), self.model)
        return super()._response_lines(response)

    def quota_status(self):
        if self._quota is None:
            return None
        remaining = max(0, math.ceil(self._retry_at - time.monotonic()))
        return {**self._quota, "retry_after_seconds": remaining, "cooldown_active": remaining > 0}

    async def _http_error(self, response):
        if response.status_code == 429:
            try:
                data = bytearray()
                async for block in response.aiter_bytes():
                    data.extend(block[:65536 - len(data)])
                    if len(data) >= 65536:
                        break
                payload = json.loads(data)
            except (ValueError, TypeError):
                payload = {}
            self._quota = quota_details(payload, response.headers.get("Retry-After"))
            self._retry_at = time.monotonic() + self._quota["retry_after_seconds"]
            self._quota["retry_at"] = math.ceil(time.time() + self._quota["retry_after_seconds"])
        return await super()._http_error(response)

    async def _wait(self, seconds, progress, message):
        if progress:
            progress(message)
        bind = getattr(progress, "bind_generation", None)
        if bind and not bind(asyncio.current_task()):
            raise KimiError("kimi_cancelled")
        try:
            await asyncio.sleep(seconds)
        except asyncio.CancelledError:
            if not bind:
                raise
            raise KimiError("kimi_cancelled") from None
        finally:
            if bind:
                bind(None)

    async def _chat(self, body, timing, progress):
        quota_retry = False
        for attempt in range(3):
            quota = self.quota_status()
            if quota and quota["cooldown_active"]:
                if not quota["retryable"] or quota["retry_after_seconds"] > 60:
                    raise KimiError("kimi_http_429")
                await self._wait(quota["retry_after_seconds"], progress,
                                 f"Đang chờ hạn mức Gemini trong {quota['retry_after_seconds']} giây…")
                # The wait may be mocked in tests. A real request still checks the clock.
                if self._retry_at > time.monotonic():
                    raise KimiError("kimi_http_429")
            try:
                result = await super()._chat(body, timing, progress)
                self._quota = None
                self._retry_at = 0
                return result
            except KimiError as error:
                # HTTP failures happen before the response stream starts. Partial
                # streams and invalid credentials are not replayed. Only a short,
                # explicit quota wait permits one retry; daily/zero limits stop.
                if str(error) == "kimi_http_429":
                    quota = self.quota_status()
                    if (attempt == 2 or quota_retry or not quota or not quota["retryable"]
                            or quota["retry_after_seconds"] > 60):
                        raise
                    quota_retry = True
                    timing["provider_retries"] = timing.get("provider_retries", 0) + 1
                    continue
                if str(error) not in {"kimi_http_502", "kimi_http_503", "kimi_http_504"} or attempt == 2:
                    raise
            await self._wait(2 ** attempt + random.uniform(0, 0.25), progress,
                             f"Google tạm thời gián đoạn. Đang thử lại {attempt + 1}/2…")
            timing["provider_retries"] = timing.get("provider_retries", 0) + 1


def generation_client():
    provider = os.getenv("DIALUAT_GENERATION_PROVIDER", "gemini")
    if provider == "gemini":
        return GeminiClient(api_format=os.getenv("GEMINI_API_FORMAT", "native"))
    if provider == "kimi":
        return KimiClient()
    raise ValueError("DIALUAT_GENERATION_PROVIDER phải là gemini hoặc kimi")
