"""Kimi streaming transport. Never fall back to another provider or credential."""
import asyncio
import json
import os
import time
from typing import NamedTuple


class Endpoint(NamedTuple):
    provider: str
    model: str
    base_url: str
    key_env: str


NVIDIA = Endpoint("nvidia", "moonshotai/kimi-k3.1-pro", "https://integrate.api.nvidia.com/v1", "NVIDIA_API_KEY")
MOONSHOT = Endpoint("moonshot", "kimi-k3.1-pro-highspeed", "https://api.moonshot.ai/v1", "MOONSHOT_API_KEY")


def configured_endpoint():
    provider = os.getenv("KIMI_PROVIDER", "nvidia")
    endpoint = {"nvidia": NVIDIA, "moonshot": MOONSHOT}.get(provider)
    if not endpoint or os.getenv("KIMI_MODEL", "") not in ("", endpoint.model):
        raise ValueError("KIMI_PROVIDER hoặc KIMI_MODEL không hợp lệ")
    return endpoint


class KimiError(RuntimeError):
    pass


async def read_stream(lines, started, timing, model, progress=None):
    parts, usage, stopped = [], {}, False
    async for line in lines:
        if not line or line.startswith(":"):
            continue
        if not line.startswith("data:"):
            raise KimiError("kimi_bad_stream")
        data = line[5:].strip()
        if data == "[DONE]":
            if not stopped or not "".join(parts).strip():
                break
            return {"answer": "".join(parts), "usage": usage, "elapsed_seconds": time.monotonic() - started}
        event = json.loads(data)
        if "error" in event or event.get("model", model) != model:
            raise KimiError("kimi_invalid_response")
        if event.get("usage"):
            usage = {k: v for k, v in event["usage"].items()
                     if k in ("prompt_tokens", "completion_tokens") and type(v) is int and v >= 0}
        if not event.get("choices") and usage:
            continue
        choice = event["choices"][0]
        content = choice.get("delta", {}).get("content")
        if content:
            if stopped or not isinstance(content, str):
                raise KimiError("kimi_bad_stream")
            if timing.get("first_ms") is None:
                timing["first_ms"] = round(1000 * (time.monotonic() - started), 2)
                if progress:
                    progress("Mô hình đang viết câu trả lời…")
            parts.append(content)
        if choice.get("finish_reason") is not None:
            if choice["finish_reason"] != "stop":
                if choice["finish_reason"] == "content_filter":
                    raise KimiError("kimi_content_filtered")
                if choice["finish_reason"] in {"tool_calls", "function_call"}:
                    raise KimiError("kimi_unexpected_tool_response")
                if choice["finish_reason"] != "length":
                    raise KimiError("kimi_invalid_finish_reason")
                raise KimiError("kimi_truncated")
            stopped = True
    raise KimiError("kimi_incomplete")


class KimiClient:
    """One event loop and connection pool per sequential backend worker."""
    def __init__(self, *, transport=None, endpoint=None):
        self.endpoint = endpoint if endpoint is not None else configured_endpoint()
        self.model = self.endpoint.model
        self._key = os.getenv(self.endpoint.key_env, "").strip()
        self.connection = "not_checked" if self._key else "missing_key"
        self._loop = None
        if self.ready:
            import httpx
            self._loop = asyncio.Runner()
            # Limit setup failures, but let the provider queue and stream without a deadline.
            timeout = httpx.Timeout(15.0, read=None)
            self._client = httpx.AsyncClient(transport=transport, timeout=timeout, trust_env=False,
                                             headers={"Authorization": "Bearer " + self._key})

    @property
    def ready(self):
        return bool(self._key)

    def check_access(self):
        """Probe authentication once at web startup, without sending prompts."""
        if not self.ready:
            return self.connection
        if self.endpoint.provider == "gemini":
            self.connection = "configured"
            return self.connection
        if self.endpoint == NVIDIA:
            # NVIDIA's model catalog is public. Only an inference verifies this key.
            self.connection = "configured"
            return self.connection
        import httpx
        try:
            response = self._loop.run(self._client.get(self.endpoint.base_url + "/models", timeout=8))
            if response.status_code == 401:
                self.connection = "invalid_key"
            elif response.status_code == 200 and isinstance(response.json().get("data"), list):
                self.connection = "authenticated"
            else:
                self.connection = "not_checked"
        except (httpx.HTTPError, OSError, ValueError, AttributeError):
            self.connection = "not_checked"
        return self.connection

    def close(self):
        if self._loop:
            self._loop.run(self._client.aclose())
            self._loop.close()
            self._loop = None

    async def _http_error(self, response):
        return KimiError(f"kimi_http_{response.status_code}")

    def _request(self, body):
        return self.endpoint.base_url + "/chat/completions", body

    def _response_lines(self, response):
        return response.aiter_lines()

    async def _chat(self, body, timing, progress):
        import httpx
        started = time.monotonic()
        bind = getattr(progress, "bind_generation", None)
        if bind and not bind(asyncio.current_task()):
            raise KimiError("kimi_cancelled")
        try:
            timing["llm_calls"] += 1
            url, payload = self._request(body)
            async with self._client.stream("POST", url,
                                           headers={"Accept": "text/event-stream"}, json=payload) as response:
                if response.status_code == 401:
                    self.connection = "invalid_key"
                if response.status_code != 200:
                    raise await self._http_error(response)
                result = await read_stream(self._response_lines(response), started, timing, self.model, progress)
                self.connection = "authenticated"
                return result
        except asyncio.CancelledError:
            if not bind:
                raise
            raise KimiError("kimi_cancelled") from None
        except (TimeoutError, httpx.TimeoutException):
            raise KimiError("kimi_timeout") from None
        except (httpx.HTTPError, OSError):
            raise KimiError("kimi_network") from None
        except (ValueError, KeyError, AttributeError, IndexError, TypeError, RecursionError):
            raise KimiError("kimi_bad_stream") from None
        finally:
            if bind:
                bind(None)

    def generate(self, messages, *, complex_query, timing, output_tokens=4096, json_mode=True,
                 on_progress=None, response_schema=None, reasoning_effort=None, **_):
        if not self._loop:
            raise KimiError("kimi_missing_key")
        if self.connection == "invalid_key":
            raise KimiError("kimi_http_401")
        reasoning_tokens = 24576 if self.endpoint.provider == "gemini" and complex_query else (8192 if complex_query else 4096)
        body = {"model": self.model, "stream": True, "messages": messages,
                "stream_options": {"include_usage": True},
                "reasoning_effort": "high" if complex_query else "low",
                "max_tokens": output_tokens + reasoning_tokens}
        if reasoning_effort is not None:
            if self.endpoint.provider != "gemini" or reasoning_effort not in {"minimal", "low", "medium", "high", "xhigh"}:
                raise ValueError("Unsupported reasoning effort for this endpoint")
            body["reasoning_effort"] = reasoning_effort
        if json_mode and self.endpoint.provider in ("moonshot", "gemini"):
            body["response_format"] = {"type": "json_object"}
        if response_schema is not None and self.endpoint.provider == "gemini":
            body["response_format"] = {"type": "json_schema", "json_schema": {
                "name": "legal_answer", "strict": True, "schema": response_schema}}
        started = time.monotonic()
        try:
            result = self._loop.run(self._chat(body, timing, on_progress))
            for stat, key in (("input_tokens", "prompt_tokens"), ("output_tokens", "completion_tokens")):
                if key in result["usage"]:
                    timing[stat] = (timing.get(stat) or 0) + result["usage"][key]
            return result
        finally:
            timing["llm_ms"] += (time.monotonic() - started) * 1000
