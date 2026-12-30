"""Gemini transport and agent integration without credentials or live API requests."""

import asyncio
import json
import os
import unittest
from unittest.mock import AsyncMock, patch

from src.generation.gemini_client import GEMINI, GeminiClient, generation_client, quota_details
from src.generation.kimi_client import KimiClient, KimiError
from src.generation.legal_agent import PLANNER
from src.generation.kimi_pipeline import prepare, quote_choices, resolve_quotes, verify
from src.services.kimi_runner import KimiRunner, metrics

try:
    import httpx
except ImportError:
    httpx = None


def stream(answer):
    events = [
        {"model": GEMINI.model, "choices": [{"delta": {"reasoning_content": "hidden"}}]},
        {"model": GEMINI.model, "choices": [{"delta": {"content": answer}}]},
        {"model": GEMINI.model, "choices": [{"delta": {}, "finish_reason": "stop"}]},
        {"model": GEMINI.model, "choices": [], "usage": {"prompt_tokens": 15, "completion_tokens": 12}},
    ]
    return "".join("data: " + json.dumps(event) + "\n\n" for event in events) + "data: [DONE]\n\n"


def native_stream(answer, finish="STOP"):
    events = [
        {"candidates": [{"content": {"parts": [{"thought": True, "text": "hidden-native-reasoning"}]}}]},
        {"candidates": [{"content": {"parts": [{"text": answer}]}}]},
        {"candidates": [{"finishReason": finish}], "usageMetadata": {
            "promptTokenCount": 15, "candidatesTokenCount": 12, "thoughtsTokenCount": 5}},
    ]
    return "".join("data: " + json.dumps(event) + "\n\n" for event in events)


class GeminiConfigurationTests(unittest.TestCase):
    def test_factory_uses_native_google_api_and_rejects_unknown_format(self):
        with patch.dict(os.environ, {}, clear=True):
            self.assertEqual(generation_client().api_format, "native")
        with self.assertRaises(ValueError):
            GeminiClient(api_format="untrusted")
    def test_quota_dimensions_and_retry_hints_exclude_raw_provider_data(self):
        error = {"error": {"message": "project/private-project request limit", "details": [
            {"violations": [{"quotaId": "GenerateRequestsPerMinutePerProject", "quotaValue": "10",
                             "quotaDimensions": {"project": "private-project"}}]},
            {"retryDelay": "2.3s"}]}}
        quota = quota_details(error)
        self.assertEqual(quota["scope"], "minute")
        self.assertEqual(quota["retry_after_seconds"], 3)
        self.assertTrue(quota["retryable"])
        self.assertNotIn("private-project", json.dumps(quota))
        self.assertEqual(quota["limits"], [{"dimension": "requests_minute", "limit": 10}])
        error["error"]["details"][0]["violations"][0]["quotaId"] = "GenerateTokensPerDayPerProject"
        daily = quota_details(error)
        self.assertEqual(daily["scope"], "day")
        self.assertFalse(daily["retryable"])
        self.assertEqual(daily["retry_after_seconds"], 3)

    def test_streaming_array_error_keeps_daily_limit_and_google_wait_hint(self):
        error = [{"error": {"code": 429, "status": "RESOURCE_EXHAUSTED",
            "message": "Generate content requests per day limit exceeded on Free Tier. Please retry in 56m55s.",
            "details": [
                {"@type": "type.googleapis.com/google.rpc.QuotaFailure", "violations": [
                    {"quotaId": "GenerateRequestsPerDayPerProjectPerModel-FreeTier",
                     "quotaValue": "20", "quotaDimensions": {"model": "gemini-helium", "project": "private-project"}}]},
                {"@type": "type.googleapis.com/google.rpc.RetryInfo", "retryDelay": "3415.570175709s"}]}}]
        quota = quota_details(error)
        self.assertEqual(quota["scope"], "day")
        self.assertEqual(quota["limits"], [{"dimension": "requests_day", "limit": 20}])
        self.assertEqual(quota["tier"], "free")
        self.assertEqual(quota["retry_after_seconds"], 3416)
        self.assertEqual(quota["provider_retry_after_seconds"], 3416)
        self.assertFalse(quota["retryable"])
        self.assertNotIn("private-project", json.dumps(quota))

    def test_array_errors_use_strictest_quota_and_longest_provider_wait(self):
        quota = quota_details([None, "invalid", {"error": None},
            {"error": {"message": "RPM exhausted", "details": [{"retryDelay": "3s"}]}},
            {"error": {"message": "RPD exhausted", "details": [{"retryDelay": "120s"}]}}])
        self.assertEqual(quota["scope"], "day")
        self.assertEqual(quota["retry_after_seconds"], 120)
        self.assertFalse(quota["retryable"])

    def test_zero_unknown_and_malformed_quota_do_not_trigger_retries(self):
        for payload in ({}, {"error": None}, {"error": {"details": [None, {}]}}):
            self.assertFalse(quota_details(payload)["retryable"])
        zero = quota_details({"error": {"message": "PerMinute limit: 0. Please retry in 2s."}})
        self.assertTrue(zero["zero_limit"])
        self.assertFalse(zero["retryable"])
        self.assertEqual(quota_details({}, "5")["retry_after_seconds"], 5)
        self.assertEqual(quota_details({}, "9" * 400)["retry_after_seconds"], 60)

    def test_default_provider_and_credentials_are_isolated(self):
        with patch.dict(os.environ, {"NVIDIA_API_KEY": "mock-nvidia", "MOONSHOT_API_KEY": "mock-moonshot"}, clear=True):
            client = generation_client()
            self.assertIsInstance(client, GeminiClient)
            self.assertFalse(client.ready)
            self.assertEqual(client.endpoint, GEMINI)
            self.assertEqual(client.check_access(), "missing_key")

    def test_legacy_provider_remains_explicit_and_model_is_pinned(self):
        with patch.dict(os.environ, {"DIALUAT_GENERATION_PROVIDER": "kimi"}, clear=True):
            self.assertIsInstance(generation_client(), KimiClient)
        with patch.dict(os.environ, {"GEMINI_MODEL": "different-model"}, clear=True):
            with self.assertRaises(ValueError):
                GeminiClient()


@unittest.skipUnless(httpx, "Requires HTTPX")
class GeminiTransportTests(unittest.TestCase):
    def client(self, handler):
        with patch.dict(os.environ, {"GEMINI_API_KEY": "mock-only", "GEMINI_MODEL": ""}):
            client = GeminiClient(transport=httpx.MockTransport(handler))
        self.addCleanup(client.close)
        return client

    def test_google_endpoint_json_mode_usage_and_hidden_reasoning(self):
        requests = []

        def handler(request):
            requests.append(request)
            return httpx.Response(200, text=stream('{"action":"finish"}'))

        client = self.client(handler)
        self.assertEqual(client.check_access(), "configured")
        self.assertEqual(requests, [])
        timing = metrics()
        reply = client.generate([{"role": "user", "content": "Public question"}],
                                complex_query=False, timing=timing, output_tokens=512)
        request, = requests
        self.assertEqual(str(request.url), GEMINI.base_url + "/chat/completions")
        self.assertEqual(request.headers["Authorization"], "Bearer mock-only")
        self.assertNotIn("key=", str(request.url))
        payload = json.loads(request.content)
        self.assertEqual(payload["model"], "gemini-helium")
        self.assertEqual(payload["response_format"], {"type": "json_object"})
        self.assertEqual(payload["reasoning_effort"], "low")
        self.assertIsNone(request.extensions["timeout"]["read"])
        self.assertEqual(json.loads(reply["answer"]), {"action": "finish"})
        self.assertEqual((timing["llm_calls"], timing["input_tokens"], timing["output_tokens"]), (1, 15, 12))
        self.assertEqual(client.connection, "authenticated")

    def test_http_errors_and_truncated_content_are_not_answers(self):
        for status in (400, 401, 403, 404, 429, 504):
            client = self.client(lambda request, status=status: httpx.Response(status))
            with self.subTest(status=status), patch("src.generation.gemini_client.asyncio.sleep", new_callable=AsyncMock), self.assertRaisesRegex(KimiError, f"kimi_http_{status}"):
                client.generate([], complex_query=False, timing=metrics())
        client = self.client(lambda request: httpx.Response(200, text=stream('incomplete').replace('"stop"', '"length"')))
        with self.assertRaisesRegex(KimiError, "kimi_truncated"):
            client.generate([], complex_query=False, timing=metrics())

    def test_complex_generation_reserves_thinking_and_final_output_tokens(self):
        requests = []

        def handler(request):
            requests.append(json.loads(request.content))
            return httpx.Response(200, text=stream('{"claims":[]}'))

        client = self.client(handler)
        client.generate([], complex_query=True, output_tokens=8192, timing=metrics())
        self.assertEqual(requests[0]["max_tokens"], 32768)
        self.assertEqual(requests[0]["reasoning_effort"], "high")

    def test_filter_and_tool_stops_are_distinct_from_token_exhaustion(self):
        for finish, reason in (("content_filter", "kimi_content_filtered"), ("tool_calls", "kimi_unexpected_tool_response")):
            client = self.client(lambda request, finish=finish: httpx.Response(
                200, text=stream('incomplete').replace('"stop"', json.dumps(finish))))
            with self.subTest(finish=finish), self.assertRaisesRegex(KimiError, reason):
                client.generate([], complex_query=False, timing=metrics())

    def test_transient_failure_retries_same_model_and_preserves_usage(self):
        requests = []

        def handler(request):
            requests.append(json.loads(request.content))
            return httpx.Response(503) if len(requests) < 3 else httpx.Response(200, text=stream('{"action":"finish"}'))

        client = self.client(handler)
        timing = metrics()
        with patch("src.generation.gemini_client.asyncio.sleep", new_callable=AsyncMock) as sleep:
            result = client.generate([], complex_query=False, timing=timing)
        self.assertEqual(len(requests), 3)
        self.assertEqual(requests[0], requests[1])
        self.assertEqual(requests[1], requests[2])
        self.assertEqual(sleep.await_count, 2)
        self.assertEqual((timing["llm_calls"], timing["provider_retries"], timing["input_tokens"]), (3, 2, 15))
        self.assertEqual(json.loads(result["answer"]), {"action": "finish"})

    def test_retry_budget_is_bounded_and_client_errors_are_not_replayed(self):
        for status, count in ((502, 3), (503, 3), (504, 3), (400, 1), (401, 1), (403, 1), (429, 1)):
            calls = []

            def handler(request):
                calls.append(request)
                return httpx.Response(status)

            client = self.client(handler)
            with self.subTest(status=status), patch("src.generation.gemini_client.asyncio.sleep", new_callable=AsyncMock), self.assertRaisesRegex(KimiError, f"kimi_http_{status}"):
                client.generate([], complex_query=False, timing=metrics())
            self.assertEqual(len(calls), count)

    def test_stop_during_backoff_cancels_without_another_request(self):
        calls = []

        def handler(request):
            calls.append(request)
            return httpx.Response(503)

        class Progress:
            def __call__(self, message):
                pass

            def bind_generation(self, task):
                return True

        client = self.client(handler)
        with patch("src.generation.gemini_client.asyncio.sleep", new_callable=AsyncMock,
                   side_effect=asyncio.CancelledError), self.assertRaisesRegex(KimiError, "kimi_cancelled"):
            client.generate([], complex_query=False, timing=metrics(), on_progress=Progress())
        self.assertEqual(len(calls), 1)

    def test_unknown_quota_blocks_repeated_generations_without_network(self):
        calls = []

        def handler(request):
            calls.append(request)
            return httpx.Response(429, json={"error": {"message": "Resource exhausted"}})

        client = self.client(handler)
        for _ in range(2):
            with self.assertRaisesRegex(KimiError, "kimi_http_429"):
                client.generate([], complex_query=False, timing=metrics())
        self.assertEqual(len(calls), 1)
        self.assertTrue(client.quota_status()["cooldown_active"])

    def test_minute_quota_retries_once_after_provider_delay_and_clears_state(self):
        calls, clock = [], [100.0]

        def handler(request):
            calls.append(request)
            return (httpx.Response(429, headers={"Retry-After": "2"}) if len(calls) == 1
                    else httpx.Response(200, text=stream('{"action":"finish"}')))

        async def wait(seconds):
            clock[0] += seconds

        client = self.client(handler)
        timing = metrics()
        with patch("src.generation.gemini_client.time.monotonic", side_effect=lambda: clock[0]), \
                patch("src.generation.gemini_client.asyncio.sleep", side_effect=wait) as sleep:
            result = client.generate([], complex_query=False, timing=timing)
        self.assertEqual(len(calls), 2)
        self.assertEqual(calls[0].content, calls[1].content)
        sleep.assert_awaited_once_with(2)
        self.assertEqual(timing["provider_retries"], 1)
        self.assertIsNone(client.quota_status())
        self.assertEqual(json.loads(result["answer"]), {"action": "finish"})

    def test_minute_quota_retry_is_bounded_and_cancelable(self):
        calls, clock = [], [100.0]

        def handler(request):
            calls.append(request)
            return httpx.Response(429, headers={"Retry-After": "2"})

        async def wait(seconds):
            clock[0] += seconds

        client = self.client(handler)
        with patch("src.generation.gemini_client.time.monotonic", side_effect=lambda: clock[0]), \
                patch("src.generation.gemini_client.asyncio.sleep", side_effect=wait), \
                self.assertRaisesRegex(KimiError, "kimi_http_429"):
            client.generate([], complex_query=False, timing=metrics())
        self.assertEqual(len(calls), 2)
        client = self.client(handler)

        class Progress:
            def __call__(self, message):
                pass

            def bind_generation(self, task):
                return True

        with patch("src.generation.gemini_client.asyncio.sleep", side_effect=asyncio.CancelledError), \
                self.assertRaisesRegex(KimiError, "kimi_cancelled"):
            client.generate([], complex_query=False, timing=metrics(), on_progress=Progress())
        self.assertEqual(len(calls), 3)

    def test_daily_zero_and_long_quota_hints_never_retry(self):
        for message in ("PerDay limit: 100. Please retry in 2s.",
                        "PerMinute limit: 0. Please retry in 2s.", "Please retry in 120s."):
            calls = []

            def handler(request):
                calls.append(request)
                return httpx.Response(429, json={"error": {"message": message}})

            client = self.client(handler)
            with self.subTest(message=message), self.assertRaisesRegex(KimiError, "kimi_http_429"):
                client.generate([], complex_query=False, timing=metrics())
            self.assertEqual(len(calls), 1)

    def test_runner_preserves_sources_and_exposes_safe_quota_state(self):
        client = self.client(lambda request: httpx.Response(429, json={
            "error": {"message": "PerDay limit: 100. Please retry in 2s."}}))
        runner = KimiRunner(warm=False, client=client, agentic=True)
        result, _ = runner.run("Giải thích khoản 1 Điều 29 Luật Đất đai 2024", "C", approved=True)
        self.assertEqual(result["reason"], "kimi_http_429")
        self.assertIn("hạn mức ngày", result["safe_reply"])
        self.assertTrue(result["evidence"])
        self.assertNotIn("review_draft", result)
        self.assertEqual(result["rate_limit"]["scope"], "day")
        self.assertEqual(runner.health()["rate_limit"]["scope"], "day")

    def test_daily_array_error_is_visible_without_repeated_provider_calls(self):
        calls = []

        def handler(request):
            calls.append(request)
            return httpx.Response(429, json=[{"error": {
                "message": "Generate content requests per day limit exceeded on Free Tier.",
                "details": [{"violations": [{"quotaId": "GenerateRequestsPerDayPerProjectPerModel-FreeTier",
                                              "quotaValue": "20"}]}, {"retryDelay": "3415s"}]}}])

        runner = KimiRunner(warm=False, client=self.client(handler), agentic=True)
        question = "Giải thích khoản 1 Điều 29 Luật Đất đai 2024"
        for _ in range(2):
            result, _ = runner.run(question, "C", approved=True)
            self.assertEqual(result["reason"], "kimi_http_429")
            self.assertIn("miễn phí 20 request/ngày", result["safe_reply"])
            self.assertIn("57 phút", result["safe_reply"])
            self.assertIsInstance(result["rate_limit"]["retry_at"], int)
        self.assertEqual(result["generation_requests"], 0)
        self.assertEqual(len(calls), 1)

    def test_agent_plans_and_synthesizes_on_same_gemini_endpoint(self):
        requests = []

        def handler(request):
            payload = json.loads(request.content)
            requests.append(payload)
            if payload["messages"][0]["content"] == PLANNER:
                answer = {"action": "finish"}
            else:
                data = json.loads(payload["messages"][1]["content"])
                source = data["groups"]["G1"]["direct"][0]
                row = next(r for r in data["sources"] if r["citation_id"] == source)
                answer = {"claims": [{"groups": ["G1"], "text": "Áp dụng có điều kiện theo căn cứ.",
                                      "sources": [{"citation_id": source, "quote_id": row["quote_choices"][0]["quote_id"]}]}]}
                self.assertEqual(payload["response_format"]["type"], "json_schema")
            return httpx.Response(200, text=stream(json.dumps(answer, ensure_ascii=False)))

        runner = KimiRunner(warm=False, client=self.client(handler), agentic=True)
        result, _ = runner.run("Giải thích khoản 1 Điều 29 Luật Đất đai 2024", "C", approved=True)
        self.assertEqual(result["kimi_status"], "pass")
        self.assertEqual(result["model"], "gemini-helium")
        self.assertEqual(result["agent"]["stop_reason"], "sources_ready")
        self.assertEqual(len(requests), 2)
        self.assertEqual(requests[0]["reasoning_effort"], "minimal")
        self.assertTrue(all(r["model"] == "gemini-helium" for r in requests))
        self.assertEqual(runner.health()["generation_provider"], "gemini")

    def test_missing_google_key_returns_gemini_setup_message(self):
        with patch.dict(os.environ, {"GEMINI_API_KEY": "", "GEMINI_MODEL": ""}):
            runner = KimiRunner(warm=False, client=GeminiClient(), agentic=True)
        result, _ = runner.run("Giải thích khoản 1 Điều 29 Luật Đất đai 2024", "C", approved=True)
        self.assertEqual(result["generation_requests"], 0)
        self.assertIn("GEMINI_API_KEY", result["safe_reply"])
        self.assertNotIn("NVIDIA", result["safe_reply"])

    def test_whole_article_12_uses_all_seven_exact_clause_spans(self):
        def handler(request):
            payload = json.loads(request.content)
            if payload["messages"][0]["content"] == PLANNER:
                answer = {"action": "finish"}
            else:
                data = json.loads(payload["messages"][1]["content"])
                row = data["sources"][0]
                self.assertEqual(len(row["quote_choices"]), 7)
                answer = {"claims": [{"groups": ["G1"],
                                      "text": f"Theo khoản {choice['clause']} Điều 12, áp dụng căn cứ được dẫn.",
                                      "sources": [{"citation_id": row["citation_id"], "quote_id": choice["quote_id"]}]}
                                     for choice in row["quote_choices"]]}
            return httpx.Response(200, text=stream(json.dumps(answer, ensure_ascii=False)))

        runner = KimiRunner(warm=False, client=self.client(handler), agentic=True)
        question = "Điều 12 Luật Nhà ở 27/2023/QH15 quy định gì về thời điểm xác lập quyền sở hữu nhà ở?"
        result, _ = runner.run(question, "C", approved=True)
        self.assertEqual(result["kimi_status"], "pass")
        self.assertEqual(len(result["claims"]), 7)
        self.assertEqual(result["agent"]["citation_repair_attempts"], 0)
        source = result["evidence"][0]["text"]
        self.assertTrue(all(claim["sources"][0]["quote"] in source for claim in result["claims"]))
        self.assertTrue(all(line.count("[S1]") == 1 for line in result["review_draft"].splitlines()))

    def test_invalid_quote_ids_and_wrong_clause_attribution_are_rejected(self):
        with patch.dict(os.environ, {"GEMINI_API_KEY": "", "GEMINI_MODEL": ""}):
            runner = KimiRunner(warm=False, client=GeminiClient())
        question = "Giải thích Điều 12 Luật Nhà ở 27/2023/QH15"
        found = runner.retriever.search(question)
        prepared = prepare(question, found, runner.pages, runner.retriever.h.metadata, approved=True)
        code = prepared["groups"]["G1"]["direct"][0]
        self.assertEqual(len(quote_choices(prepared["sources"][code])), 7)

        def raw(quote_id, text):
            return json.dumps({"claims": [{"groups": ["G1"], "text": text,
                                           "sources": [{"citation_id": code, "quote_id": quote_id}]}]})

        self.assertIsNone(resolve_quotes(raw("Q999", "Thông tin"), prepared))
        wrong = resolve_quotes(raw("Q1", "Theo khoản 2 Điều 12"), prepared)
        self.assertIsNone(verify(wrong, prepared, ["G1"]))
        right = resolve_quotes(raw("Q1", "Theo khoản 1 Điều 12"), prepared)
        checked = verify(right, prepared, ["G1"])
        self.assertEqual(len(checked[1]), 6)
        combined = json.dumps({"claims": [{"groups": ["G1"], "text": "Đối chiếu các quy định được dẫn.",
                                            "sources": [{"citation_id": code, "quote_id": "Q1"},
                                                        {"citation_id": code, "quote_id": "Q2"}]}]})
        checked = verify(resolve_quotes(combined, prepared), prepared, ["G1"])
        self.assertEqual(len(checked[0]["claims"][0]["sources"]), 2)
        self.assertEqual(checked[0]["rendered_answer"].count(f"[{code}]"), 1)


@unittest.skipUnless(httpx, "Requires HTTPX")
class NativeGeminiTransportTests(unittest.TestCase):
    def client(self, handler):
        with patch.dict(os.environ, {"GEMINI_API_KEY": "mock-only", "GEMINI_MODEL": ""}):
            client = GeminiClient(transport=httpx.MockTransport(handler), api_format="native")
        self.addCleanup(client.close)
        return client

    def test_native_request_schema_usage_and_hidden_reasoning(self):
        requests = []

        def handler(request):
            requests.append(request)
            return httpx.Response(200, text=native_stream('{"action":"finish"}'))

        schema = {"type": "object", "properties": {"action": {"type": "string"}}}
        client = self.client(handler)
        timing = metrics()
        result = client.generate([{"role": "system", "content": "System rules"},
                                  {"role": "user", "content": "Public question"}],
                                 complex_query=True, output_tokens=8192, timing=timing, response_schema=schema)
        request, = requests
        self.assertEqual(str(request.url), 'https://generativelanguage.googleapis.com/v1beta/models/gemini-helium:streamGenerateContent?alt=sse')
        self.assertEqual(request.headers["x-goog-api-key"], "mock-only")
        self.assertNotIn("Authorization", request.headers)
        self.assertIsNone(request.extensions["timeout"]["read"])
        payload = json.loads(request.content)
        self.assertEqual(payload["systemInstruction"]["parts"], [{"text": "System rules"}])
        self.assertEqual(payload["contents"], [{"role": "user", "parts": [{"text": "Public question"}]}])
        self.assertEqual(payload["generationConfig"]["thinkingConfig"], {"thinkingLevel": "HIGH"})
        self.assertEqual(payload["generationConfig"]["maxOutputTokens"], 32768)
        self.assertEqual(payload["generationConfig"]["responseJsonSchema"], schema)
        self.assertEqual(payload["generationConfig"]["responseMimeType"], "application/json")
        self.assertEqual(result["answer"], '{"action":"finish"}')
        self.assertEqual((timing["input_tokens"], timing["output_tokens"]), (15, 17))
        self.assertEqual(client.connection, "authenticated")

    def test_native_stops_are_checked_and_incomplete_stream_is_rejected(self):
        for finish, error in (("MAX_TOKENS", "kimi_truncated"), ("SAFETY", "kimi_content_filtered"),
                              ("OTHER", "kimi_invalid_finish_reason")):
            client = self.client(lambda request, finish=finish: httpx.Response(200, text=native_stream('text', finish)))
            with self.subTest(finish=finish), self.assertRaisesRegex(KimiError, error):
                client.generate([], complex_query=False, timing=metrics())
        client = self.client(lambda request: httpx.Response(200, text='data: {"candidates":[{"content":{"parts":[{"text":"partial"}]}}]}\n\n'))
        with self.assertRaisesRegex(KimiError, "kimi_incomplete"):
            client.generate([], complex_query=False, timing=metrics())

    def test_native_blocked_prompts_and_unrequested_functions_are_rejected(self):
        for event, error in (({"promptFeedback": {"blockReason": "SAFETY"}}, "kimi_content_filtered"),
                             ({"candidates": [{"content": {"parts": [{"functionCall": {"name": "unknown"}}]}}]},
                              "kimi_unexpected_tool_response")):
            client = self.client(lambda request, event=event: httpx.Response(200, text='data: '+json.dumps(event)+'\n\n'))
            with self.subTest(error=error), self.assertRaisesRegex(KimiError, error):
                client.generate([], complex_query=False, timing=metrics())

    def test_native_daily_quota_and_partial_stream_errors_are_not_replayed(self):
        for response in (httpx.Response(429, json={"error": {"message": "RPD limit exceeded", "details": [{"retryDelay": "120s"}]}}),
                         httpx.Response(200, text='data: {"error":{"code":503}}\n\n')):
            calls = []

            def handler(request):
                calls.append(request)
                return response

            client = self.client(handler)
            timing = metrics()
            with self.assertRaises(KimiError):
                client.generate([], complex_query=False, timing=timing)
            self.assertEqual(len(calls), 1)
            if response.status_code == 429:
                self.assertEqual(client.quota_status()["scope"], "day")

    def test_native_service_retry_keeps_payload_and_provider(self):
        calls = []

        def handler(request):
            calls.append(request)
            return httpx.Response(503) if len(calls) == 1 else httpx.Response(200, text=native_stream('{"action":"finish"}'))

        client = self.client(handler)
        timing = metrics()
        with patch("src.generation.gemini_client.asyncio.sleep", new_callable=AsyncMock):
            client.generate([], complex_query=False, timing=timing)
        self.assertEqual(len(calls), 2)
        self.assertEqual(calls[0].content, calls[1].content)
        self.assertEqual(str(calls[0].url), str(calls[1].url))
        self.assertEqual(timing["provider_retries"], 1)

    def test_native_agent_plans_and_validates_exact_quotes(self):
        requests = []

        def handler(request):
            payload = json.loads(request.content)
            requests.append(payload)
            if payload["systemInstruction"]["parts"][0]["text"] == PLANNER:
                answer = {"action": "finish"}
            else:
                data = json.loads(payload["contents"][0]["parts"][0]["text"])
                source = data["groups"]["G1"]["direct"][0]
                row = next(r for r in data["sources"] if r["citation_id"] == source)
                answer = {"claims": [{"groups": ["G1"], "text": "Áp dụng theo căn cứ được dẫn.",
                                      "sources": [{"citation_id": source, "quote_id": row["quote_choices"][0]["quote_id"]}]}]}
            return httpx.Response(200, text=native_stream(json.dumps(answer, ensure_ascii=False)))

        runner = KimiRunner(warm=False, client=self.client(handler), agentic=True)
        result, _ = runner.run("Giải thích khoản 1 Điều 29 Luật Đất đai 2024", "C", approved=True)
        self.assertEqual(result["kimi_status"], "pass")
        self.assertEqual(result["model"], "gemini-helium")
        self.assertEqual(len(requests), 2)
        self.assertEqual(requests[0]["generationConfig"]["thinkingConfig"], {"thinkingLevel": "MINIMAL"})
        self.assertIn("responseJsonSchema", requests[1]["generationConfig"])


if __name__ == "__main__":
    unittest.main()
