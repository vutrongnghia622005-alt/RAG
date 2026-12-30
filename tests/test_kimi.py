"""No credentials, paid requests, downloads or weight loading in unit tests."""
import asyncio
import copy
import json
import os
import threading
import time
import unittest
from pathlib import Path
from unittest.mock import patch

from evaluation.benchmark_kimi import measure, read_cases, summary
from scripts.serve_legal import Jobs, validate_payload
from src.generation.kimi_client import KimiClient, KimiError, NVIDIA
from src.generation.kimi_pipeline import CLAUSE_SYSTEM, pack, prepare, verify
from src.retrieval.hybrid_retriever import HybridRetriever
from src.retrieval.kimi_retrieval import contract_template
from src.services.kimi_runner import KimiRunner, metrics
from src.services.legal_service import LegalService

try:
    import httpx
except ImportError:
    httpx = None

EXPLAIN = "Giải thích khoản 1 Điều 29 Luật Đất đai 2024"
PAIR = "Đối chiếu khoản 1 Điều 29 và khoản 2 Điều 29 Luật Đất đai 2024"
PLAIN = "Khoản 1 Điều 5 Luật Đất đai 31/2024/QH15 quy định những nguyên tắc sử dụng đất nào?"


def claim(payload, group="G1"):
    source = payload["groups"][group]["direct"][0]
    row = next(r for r in payload["sources"] if r["citation_id"] == source)
    return {"text": row["text"][:50], "groups": [group],
            "sources": [{"citation_id": source, "quote": row["text"][:50]}]}


class Stub:
    ready = True
    endpoint = NVIDIA
    model = NVIDIA.model

    def generate(self, messages, *, timing, **options):
        timing["llm_calls"] += 1
        payload = json.loads(messages[1]["content"])
        return {"answer": json.dumps({"claims": [claim(payload, k) for k in payload["groups"]]})}


class Cases(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.runner = KimiRunner(warm=False, client=Stub())

    def prepared(self, question):
        retrieval = self.runner.retriever
        return prepare(question, retrieval.search(question), self.runner.pages, retrieval.h.metadata, approved=True)

    def test_full_article_and_explanation(self):
        answer = self.runner.answer("Trích toàn bộ Điều 29 Luật Đất đai 2024")
        self.assertEqual(answer["status"], "literal")
        self.assertEqual(answer["generation_requests"], 0)
        self.assertIn("2.", answer["answer"])
        self.assertEqual(len(answer["evidence"]), 1)
        self.assertEqual(len(answer["evidence"][0]["child_chunk_ids"]), 3)
        answer, _ = self.runner.run("Trích toàn bộ Điều 29 Luật Đất đai 2024 và giải thích", "C", approved=True)
        self.assertEqual(answer["generation_requests"], 1)
        self.assertEqual(answer["kimi_status"], "partial")
        self.assertTrue(answer["missing_groups"])
        self.assertNotIn("review_draft", answer)

    def test_whole_article_quote_must_match_the_named_clause(self):
        prepared = self.prepared("Giải thích toàn bộ Điều 29 Luật Đất đai 2024")
        code, = prepared["groups"]["G1"]["direct"]
        source = prepared["sources"][code]
        quotes = {m["clause"]: source["text"][m["text_char_start"]:m["text_char_end"]][:55]
                  for m in source["article_members"] if m["clause"]}

        def checked(clause):
            item = {"groups": ["G1"], "text": "Theo khoản 2 Điều 29",
                    "sources": [{"citation_id": code, "quote": quotes[clause]}]}
            return verify(json.dumps({"claims": [item]}), prepared, ["G1"])

        self.assertIsNone(checked("1"))
        self.assertEqual(checked("2")[1], ["Điều 29 khoản 1"])

    def test_broad_question_reads_whole_source_without_requiring_every_unasked_clause(self):
        question = "Những nhu cầu về lối đi của thửa đất liền kề được quy định thế nào?"
        found = self.runner.retriever.search("Giải thích toàn bộ Điều 29 Luật Đất đai 2024")
        found = copy.deepcopy(found)
        found["retrieval_route"] = "group_search"
        prepared = prepare(question, found, self.runner.pages, self.runner.retriever.h.metadata, approved=True)
        self.assertEqual(prepared["coverage_article_keys"], [])
        code, = prepared["groups"]["G1"]["direct"]
        source = prepared["sources"][code]
        member = next(m for m in source["article_members"] if m["clause"] == "1")
        quote = source["text"][member["text_char_start"]:member["text_char_end"]]
        raw = json.dumps({"claims": [{"groups": ["G1"], "text": "Theo khoản 1 Điều 29, áp dụng căn cứ được dẫn.",
                                     "sources": [{"citation_id": code, "quote": quote}]}]})
        checked = verify(raw, prepared, ["G1"])
        self.assertIsNotNone(checked)
        self.assertEqual(checked[1], [])

    def test_blank_contract_templates_do_not_replace_statutory_articles(self):
        metadata = self.runner.retriever.h.metadata
        template = next(i for i, row in enumerate(metadata)
                        if row["chunk_id"] == "decree_96_2024_article_8_2__article")
        law = next(i for i, row in enumerate(metadata)
                   if row["chunk_id"] == "amendment_law_43_2024_article_2_1__article")
        self.assertTrue(contract_template(metadata[template]))
        self.assertFalse(contract_template(metadata[law]))
        self.assertFalse(contract_template({**metadata[template], "document_type": "code",
                                            "document_id": "civil_code_2015", "appendix_of": None}))
        self.assertEqual(self.runner.retriever.source_indices("Điều kiện nhận đặt cọc căn hộ là gì?", [template, law]), [law])
        self.assertEqual(self.runner.retriever.source_indices("Xem Điều 8 mẫu hợp đồng mua bán căn hộ", [template, law]), [template, law])

    def test_exact_clause_generates_after_server_approval(self):
        r, _ = self.runner.run(EXPLAIN, "C", approved=True)
        self.assertEqual(r["kimi_status"], "pass")
        self.assertEqual(r["semantic_support"], "not_verified")
        self.assertEqual(r["generation_requests"], 1)
        self.assertNotIn("messages", r)
        self.assertIn("[S2]", r["review_draft"])

    def test_plain_clause_uses_only_the_verified_direct_source(self):
        for q in (PLAIN, PLAIN.replace("những ", ""), "Theo khoản 1 Điều 5 Luật Đất đai 2024 quy định gì?"):
            with self.subTest(question=q):
                r, _ = self.runner.run(q, "C", approved=True)
                self.assertEqual((r["kimi_status"], r["generation_requests"]), ("literal", 0))
                self.assertEqual([r["literal_citation_id"]], r["groups"]["G1"]["direct"])
                self.assertIn(r["evidence"][1]["text"], r["answer"])
                self.assertNotIn(r["evidence"][0]["text"], r["answer"])
        for q in ("Giải thích " + PLAIN, PLAIN + " Cho ví dụ.", PLAIN.replace("nguyên tắc", "điều kiện"),
                  "Điều 5 Luật Đất đai 2024 quy định gì?", PAIR):
            with self.subTest(question=q):
                r, _ = self.runner.run(q, "C", approved=True)
                self.assertEqual(r["generation_requests"], 1)
        self.assertEqual(pack(self.prepared("Giải thích " + PLAIN))[0][1][0]["content"], CLAUSE_SYSTEM)
        self.assertNotEqual(pack(self.prepared(PAIR))[0][1][0]["content"], CLAUSE_SYSTEM)

    @unittest.skipUnless(httpx, "Requires HTTPX")
    def test_stop_while_kimi_is_streaming_keeps_sources_and_frees_worker(self):
        waiting = threading.Event()
        timeouts = []

        class SlowStream(httpx.AsyncByteStream):
            async def __aiter__(self):
                yield b'data: {"choices":[{"delta":{"content":"unverified_draft"}}]}\n\n'
                waiting.set()
                await asyncio.sleep(5)

        def respond(request):
            timeouts.append(request.extensions["timeout"])
            return httpx.Response(200, stream=SlowStream())

        with patch.dict(os.environ, KIMI_PROVIDER="nvidia", KIMI_MODEL="", NVIDIA_API_KEY="mock-only"):
            client = KimiClient(transport=httpx.MockTransport(respond))
        self.addCleanup(client.close)
        with patch.object(self.runner, "client", client), patch.object(self.runner, "public_qa", True):
            jobs = Jobs(self.runner)
            try:
                first = jobs.submit("qa", {"question": EXPLAIN})["job_id"]
                self.assertTrue(waiting.wait(3))
                self.assertIsNone(timeouts[0]["read"])
                self.assertGreater(timeouts[0]["connect"], 0)
                row = jobs.get(first)
                self.assertTrue(row["cancellable"])
                self.assertTrue(row["preview"]["evidence"])
                self.assertNotIn("unverified_draft", json.dumps(row))
                self.assertNotIn("preview", jobs.get(first, include_preview=False))
                second = jobs.submit("qa", {"question": EXPLAIN})["job_id"]
                self.assertTrue(jobs.cancel(second))
                self.assertEqual(jobs.get(second)["state"], "cancelled")
                self.assertFalse(jobs.cancel("unknown"))
                third = jobs.submit("qa", {"question": PLAIN})["job_id"]
                self.assertTrue(jobs.cancel(first))
                for _ in range(200):
                    if jobs.get(third)["state"] == "done":
                        break
                    time.sleep(0.01)
                self.assertEqual(jobs.get(third)["state"], "done")
                self.assertEqual(jobs.get(third)["result"]["kimi_status"], "literal")
            finally:
                jobs.close()
            final = jobs.get(first)
            self.assertNotIn("preview", final)
            self.assertEqual(final["result"]["kimi_status"], "cancelled")
            self.assertEqual(final["result"]["evidence"], row["preview"]["evidence"])
            self.assertNotIn("unverified_draft", json.dumps(final))
            self.assertEqual(len(timeouts), 1)

    def test_reject_ambiguous_or_unverified(self):
        for q in ("Trích toàn bộ Điều 29", "Trích Điều 29 Luật Đất đai 2013", "Điều 29 Luật Đất đai còn hiệu lực không?",
                  "Quy định ngày 10/11/2026 theo Điều 29 Luật Đất đai 2024?", "Khoản 999 Điều 29 Luật Đất đai 2024"):
            r, _ = self.runner.run(q, "C", approved=True)
            self.assertEqual((r["kimi_status"], r["generation_requests"]), ("blocked", 0), q)

    def test_privacy_and_key(self):
        with self.assertRaises(ValueError):
            validate_payload("qa", {"question": EXPLAIN, "cloud_safe": True})
        self.assertEqual(self.runner.answer(EXPLAIN)["reason"], "cloud_not_approved")
        private, _ = self.runner.run(EXPLAIN + " CCCD 123456789012", "C", approved=True)
        self.assertEqual(private["reason"], "cloud_not_approved")
        with patch.dict(os.environ, KIMI_PROVIDER="moonshot", KIMI_MODEL="", MOONSHOT_API_KEY=""), patch.object(self.runner, "client", KimiClient()):
            for arm in ("B", "C"):
                r, _ = self.runner.run(EXPLAIN, arm, approved=True)
                self.assertEqual(r["reason"], "kimi_missing_key")
                self.assertEqual(r["generation_requests"], 0)
                self.assertTrue(r["evidence"])
                self.assertNotIn("review_draft", r)

    def test_default_web_uses_c_without_qwen_or_api_key(self):
        with patch.dict(os.environ, {}, clear=True), patch.object(
                self.runner.retriever.__class__, "warmup", return_value=None):
            service = LegalService()
        self.addCleanup(service.close)
        self.assertFalse(hasattr(service, "model_manifest"))
        health = service.health()
        self.assertEqual((health["arm"], health["generation_provider"]), ("C", "gemini"))
        self.assertEqual(health["provider"]["provider"], "gemini")
        self.assertEqual(health["generation_model"], "gemini-helium")
        self.assertEqual(health["provider"]["connection"], "missing_key")
        self.assertFalse(health["public_qa"])
        self.assertEqual(service.answer(EXPLAIN)["reason"], "kimi_missing_key")
        self.assertEqual(service.answer("Trích toàn bộ Điều 29 Luật Đất đai 2024")["status"], "literal")

    @unittest.skipUnless(httpx, "Requires HTTPX")
    def test_invalid_key_keeps_article_and_does_not_upload_question(self):
        calls = []
        def respond(request):
            calls.append((request.method, request.url.path))
            return httpx.Response(401, text="private provider response")

        with patch.dict(os.environ, KIMI_PROVIDER="moonshot", KIMI_MODEL="", MOONSHOT_API_KEY="mock-secret"):
            client = KimiClient(transport=httpx.MockTransport(respond))
        self.addCleanup(client.close)
        with patch.object(self.runner, "client", client):
            self.assertEqual(client.check_access(), "invalid_key")
            self.assertEqual(self.runner.health()["provider"]["connection"], "invalid_key")
            result, _ = self.runner.run("Điều 10 Luật Nhà ở 27/2023/QH15 quy định gì", "C", approved=True)
        self.assertEqual(calls, [("GET", "/v1/models")])
        self.assertEqual(result["generation_requests"], 0)
        self.assertEqual(result["reason"], "kimi_http_401")
        self.assertIn("401", result["safe_reply"])
        self.assertNotIn("mock-secret", str(result))
        self.assertNotIn("private provider response", str(result))
        code, = result["groups"]["G1"]["direct"]
        article, = [s for s in result["evidence"] if s["citation_id"] == code]
        self.assertEqual(article["article"], "10")
        self.assertTrue(article["article_members"])

    def test_public_qa_is_server_only_and_respects_private_data_and_allowlist(self):
        with self.assertRaises(ValueError):
            validate_payload("qa", {"question": EXPLAIN, "public_qa": True})
        with patch.dict(os.environ, KIMI_APPROVED_SHA256=""):
            runner = KimiRunner(client=Stub(), warm=False, public_qa=True)
        self.assertEqual(runner.answer(EXPLAIN)["kimi_status"], "pass")
        self.assertEqual(runner.answer(EXPLAIN, generate=False)["generation_requests"], 0)
        self.assertEqual(runner.answer(EXPLAIN + " CCCD 123456789012")["reason"], "cloud_not_approved")
        with patch.dict(os.environ, KIMI_APPROVED_SHA256="a" * 64):
            restricted = KimiRunner(client=Stub(), warm=False, public_qa=True)
        self.assertFalse(restricted.public_qa)
        self.assertEqual(restricted.answer(EXPLAIN)["reason"], "cloud_not_approved")

    def test_contract_never_uses_cloud(self):
        service = LegalService(runner=self.runner)
        with patch.object(service, "answer", return_value={}) as answer:
            service.audit_contract("Điều 1. Nội dung hồ sơ", generate=True)
            self.assertFalse(answer.call_args.kwargs["generate"])

    def test_shared_intro_and_wrong_group(self):
        p = self.prepared(PAIR)
        keys, messages, _ = pack(p)[0]
        data = json.loads(messages[1]["content"])
        self.assertEqual(keys, ["G1", "G2"])
        self.assertLess(len(data["sources"]), sum(len(g["required"]) for g in p["groups"].values()))
        self.assertEqual(len(data["sources"]), len({s["citation_id"] for s in data["sources"]}))
        c = claim(data)
        self.assertTrue(verify(json.dumps({"claims": [c]}), p, keys)[1])
        wrong = {**c, "text": "Điều 999 của Luật số 99/2099/QH99"}
        self.assertIsNone(verify(json.dumps({"claims": [wrong]}), p, keys))
        c["groups"] = ["G2"]
        self.assertIsNone(verify(json.dumps({"claims": [c]}), p, keys))
        c["sources"][0]["citation_id"] = "S999"
        self.assertIsNone(verify(json.dumps({"claims": [c]}), p, keys))
        with patch.dict(os.environ, KIMI_CONTEXT_TOKENS="200"):
            with self.assertRaises(OverflowError):
                pack(p)

    def test_related_sources_and_unchanged_literal(self):
        requested = "khoản 1 Điều 25 Luật Kinh doanh bất động sản 2023"
        p = self.prepared("Giải thích " + requested)
        linked = {(str(s["article"]), s["clause"]) for s in p["sources"].values()}
        self.assertIn(("10", "4"), linked)
        self.assertIn(("25", "1"), linked)
        p = self.prepared("Trích nguyên văn " + requested)
        self.assertEqual(len(p["sources"]), 1)
        self.assertTrue(p["literal_only"])

    def test_apartment_payment_groups_require_the_right_clause(self):
        case, = read_cases(Path("evaluation/kimi_internal_multi.jsonl"), False)
        prepared = self.prepared(case["question"])
        (keys, messages, _), = pack(prepared)
        self.assertEqual(keys, ["G1", "G2", "G3"])
        payload = json.loads(messages[1]["content"])
        src = prepared["sources"]
        def locator(code):
            return (src[code]["article"], src[code]["clause"])
        self.assertEqual([locator(prepared["groups"][k]["direct"][0]) for k in keys],
                         [("23", "5"), ("25", "1"), ("25", "3")])
        self.assertIn(("10", "4"), [locator(c) for c in prepared["groups"]["G2"]["required"]])
        claims = [claim(payload, key) for key in keys]
        def check(items):
            return verify(json.dumps({"claims": items}), prepared, keys)
        self.assertEqual(check(claims)[1], [])
        self.assertEqual(check(claims[:2])[1], ["Điều 25 khoản 3"])
        claims[1]["text"] = "Theo khoản 1 Điều 25"
        self.assertEqual(check(claims)[1], [])
        claims[1]["text"] = "Theo khoản 3 Điều 25"
        self.assertIsNone(check(claims))

    @unittest.skipUnless(httpx, "Requires HTTPX")
    def test_payment_stages_through_mock_stream(self):
        case, = read_cases(Path("evaluation/kimi_internal_multi.jsonl"), False)

        def respond(request):
            body = json.loads(request.content)
            self.assertEqual(body["reasoning_effort"], "high")
            payload = json.loads(body["messages"][1]["content"])
            sources = {row["citation_id"]: row["text"] for row in payload["sources"]}
            items = []
            for key, text, rate in [
                ("G1", "So sánh tiền cọc 8% với 5,0 phần trăm.", "5%"),
                ("G2", "So sánh lần đầu 35% với 30%.", "30%"),
                ("G2", "So sánh lũy kế 75% với 70% và 50%.", "70%"),
                ("G3", "So sánh 100% với 95%.", "95%"),
            ]:
                code, = payload["groups"][key]["direct"]
                start = sources[code].index(rate) - 20
                quote = sources[code][start:] if rate == "70%" else sources[code][start:start+45]
                items.append({"groups": [key], "text": text, "sources": [{"citation_id": code, "quote": quote}]})
            if variant == "wrong_rate":
                items[0]["text"] = "So sánh tiền cọc 8% với 50%."
            elif variant == "missing":
                items.pop()
            elif variant == "missing_stage":
                items.pop(2)
            elif variant == "unknown":
                items[0]["sources"][0]["citation_id"] = "S999"
            answer = json.dumps({"claims": items})
            frame = {"choices": [{"delta": {"content": answer}, "finish_reason": "stop"}]}
            return httpx.Response(200, text=f"data: {json.dumps(frame)}\n\ndata: [DONE]\n\n")

        with patch.dict(os.environ, KIMI_PROVIDER="nvidia", KIMI_MODEL="", NVIDIA_API_KEY="mock-only"):
            client = KimiClient(transport=httpx.MockTransport(respond))
        self.addCleanup(client.close)
        with patch.object(self.runner, "client", client):
            for variant, expected in (("complete", "pass"), ("missing", "partial"), ("missing_stage", "partial"),
                                      ("wrong_rate", "fallback"), ("unknown", "fallback")):
                with self.subTest(variant=variant):
                    result, _ = self.runner.run(case["question"], "C", approved=True)
                    self.assertEqual((result["kimi_status"], result["generation_requests"]), (expected, 1))
                    if expected == "pass":
                        self.assertEqual(len(result["claims"]), 4)
                    elif expected == "partial":
                        missing = ["mốc 75%"] if variant == "missing_stage" else ["Điều 25 khoản 3", "mốc 100%"]
                        self.assertEqual(result["missing_groups"], missing)
                    else:
                        self.assertNotIn("review_parts", result)
                        self.assertNotIn("review_draft", result)

    def test_split_keeps_group_ids_and_mandatory_sources(self):
        p = self.prepared(PAIR.replace("Đối chiếu", "Giải thích"))
        for g in p["groups"].values():
            p["sources"][g["direct"][0]]["text"] = "x" * 10000
        with patch.dict(os.environ, KIMI_CONTEXT_TOKENS="42000"):
            batches = pack(p)
            self.assertEqual([b[0] for b in batches], [["G1"], ["G2"]])
            for keys, messages, _ in batches:
                rows = json.loads(messages[1]["content"])["sources"]
                self.assertEqual([r["citation_id"] for r in rows], p["groups"][keys[0]]["required"])
            p["question"] = PAIR
            with self.assertRaises(OverflowError):
                pack(p)

    def test_benchmark_omits_private_text(self):
        case = {"id": "private_1", "group": "clause", "question": EXPLAIN + " CCCD 123456789012"}
        row = measure(case, "C", 1, self.runner, self.runner.client, False, False)
        self.assertEqual(row["status"], "blocked")
        self.assertNotIn("123456789012", json.dumps(row))
        self.assertEqual(row["llm_calls"], 0)

    @unittest.skipUnless(httpx, "Requires HTTPX")
    def test_kimi_transport_to_checker(self):
        def callback(request):
            body = json.loads(request.content)
            self.assertEqual(str(request.url), "https://integrate.api.nvidia.com/v1/chat/completions")
            self.assertEqual(request.headers["Authorization"], "Bearer mock-only")
            self.assertEqual(request.headers["Accept"], "text/event-stream")
            self.assertEqual(body["model"], "moonshotai/kimi-k3.1-pro")
            self.assertNotIn("response_format", body)
            self.assertTrue(body["stream_options"]["include_usage"])
            payload = json.loads(body["messages"][1]["content"])
            if payload["question"] == PAIR:
                self.assertEqual(body["reasoning_effort"], "high")
            self.assertFalse({"gold_answer", "gold_chunk_ids", "reference"} & payload.keys())
            response = json.dumps({"claims": [claim(payload, key) for key in payload["groups"]]})
            frame = {"model": body["model"], "choices": [{"delta": {"content": response}, "finish_reason": "stop"}]}
            return httpx.Response(200, text=f"data: {json.dumps(frame)}\n\ndata: [DONE]\n\n")
        with patch.dict(os.environ, KIMI_PROVIDER="nvidia", KIMI_MODEL="", NVIDIA_API_KEY="mock-only"):
            client = KimiClient(transport=httpx.MockTransport(callback))
        self.addCleanup(client.close)
        with patch.object(self.runner, "client", client):
            self.assertEqual(client.check_access(), "configured")
            r, _ = self.runner.run(PAIR, "C", approved=True)
            self.assertEqual(r["model"], NVIDIA.model)
            self.assertEqual(self.runner.health()["provider"]["connection"], "authenticated")
            self.assertEqual((r["generation_requests"], r["kimi_status"]), (1, "pass"))
            self.assertNotIn("mock-only", json.dumps(r))
            for case in read_cases(None, False):
                with self.subTest(case=case["id"]):
                    result, _ = self.runner.run(case["question"], "C", approved=True,
                                                as_of_date=case["as_of_date"])
                    expected = case["reference"]["expected_status"]
                    self.assertEqual(result["gate_status"], expected)
                    self.assertEqual((result["generation_requests"], result["kimi_status"]),
                                     (1, "pass") if expected == "answerable" else (0, "blocked"))

    def test_fallback_cannot_leak_draft(self):
        with patch.object(self.runner.client, "generate", return_value={"answer": "unvalidated_private_draft"}):
            r, _ = self.runner.run(EXPLAIN, "C", approved=True)
            self.assertEqual(r["kimi_status"], "fallback")
            self.assertNotIn("unvalidated_private_draft", json.dumps(r))
        with patch.object(self.runner.client, "generate", side_effect=KimiError("kimi_network")):
            r, _ = self.runner.run(EXPLAIN, "C", approved=True)
            self.assertEqual(r["kimi_status"], "error")
            self.assertNotIn("review_parts", r)

    def test_retry_only_missing_group(self):
        retriever = self.runner.retriever
        with patch.object(retriever, "dense_ready", True), patch.object(
                retriever, "_rank", return_value=([], ["B"], 1, 0)) as rank:
            r = retriever.search("Thủ tục chuyển nhượng đất không có giấy chứng nhận?")
            self.assertEqual(r["missing"], ["Thủ tục"])
            self.assertEqual(rank.call_count, 2)
            self.assertIn("không", rank.call_args.args[0])

    def test_passage_rrf(self):
        r = [{"chunk_id": "a", "vector_index": i, "score": 1} for i in range(2)]
        ranked = HybridRetriever.fuse(r, [r[1]], by_passage=True)
        self.assertEqual(len(ranked), 2)
        self.assertEqual(ranked[0]["vector_index"], 1)
        self.assertAlmostEqual(ranked[0]["score"], 1/62+1/61)

    def test_b_reuses_a_messages(self):
        captured = []
        def fake(messages, **kwargs):
            captured.append(messages)
            return {"answer": "{}"}
        with patch("src.generation.detailed_pipeline.config", return_value=dict(
                model="local-test", timeout=600, context_limit=8192)), patch(
                "src.generation.detailed_pipeline.count_input_tokens", return_value=500), patch(
                "src.generation.detailed_pipeline.generate", side_effect=fake), patch.object(
                self.runner.client, "generate", side_effect=fake):
            for arm in ("A", "B"):
                self.runner.run(EXPLAIN, arm, approved=True)
        self.assertEqual(len(captured), 2)
        self.assertEqual(captured[0], captured[1])

    def test_frozen_gates(self):
        for case in read_cases(None, False):
            r, _ = self.runner.run(case["question"], "C", generate=False, as_of_date=case["as_of_date"])
            self.assertEqual(r["gate_status"], case["reference"]["expected_status"], case["id"])
            self.assertEqual(r["generation_requests"], 0)

    def test_paired_summary(self):
        rows = [dict(id="q", group="multi", round=n, arm=arm, status=status, ms=ms,
                     llm_calls=int(status == "pass"), first_ms=None, error="")
                for arm, n, status, ms in [("A", 1, "pass", 500), ("A", 2, "pass", 800),
                                          ("C", 1, "pass", 30), ("C", 2, "blocked", 1)]]
        result = summary(rows)
        self.assertEqual(result["pairs"]["A_C"]["n"], 1)
        self.assertEqual(result["arms"]["C"]["completed_generation_ms"]["mean"], 30)


@unittest.skipUnless(httpx, "Install requirements-kimi.txt for HTTP transport tests")
class Streaming(unittest.TestCase):
    def test_free_provider_never_uses_moonshot_credentials_or_fallback(self):
        with patch.dict(os.environ, {"MOONSHOT_API_KEY": "paid-test-only"}, clear=True):
            client = KimiClient()
            self.assertEqual(client.check_access(), "missing_key")
            with self.assertRaisesRegex(KimiError, "kimi_missing_key"):
                client.generate([], complex_query=False, timing=metrics())
        calls = []
        def denied(request):
            calls.append((request.url.host, request.headers["authorization"]))
            return httpx.Response(429)
        with patch.dict(os.environ, {"NVIDIA_API_KEY": "demo", "MOONSHOT_API_KEY": "paid-test-only"}, clear=True):
            client = KimiClient(transport=httpx.MockTransport(denied))
        self.addCleanup(client.close)
        with self.assertRaisesRegex(KimiError, "kimi_http_429"):
            client.generate([], complex_query=False, timing=metrics())
        self.assertEqual(calls, [("integrate.api.nvidia.com", "Bearer demo")])

    def test_mismatched_provider_and_model_rejected(self):
        with patch.dict(os.environ, KIMI_PROVIDER="nvidia", KIMI_MODEL="kimi-k3.1-pro-highspeed"):
            with self.assertRaises(ValueError):
                KimiClient()

    def test_access_probe_and_key_revoked_after_start(self):
        def respond(request):
            if request.method == "GET":
                return httpx.Response(200, json={"data": [{"id": "test"}]})
            return httpx.Response(401)
        with patch.dict(os.environ, KIMI_PROVIDER="moonshot", KIMI_MODEL="", MOONSHOT_API_KEY="mock-only"):
            client = KimiClient(transport=httpx.MockTransport(respond))
        self.addCleanup(client.close)
        self.assertEqual(client.check_access(), "authenticated")
        with self.assertRaisesRegex(KimiError, "kimi_http_401"):
            client.generate([], complex_query=False, timing=metrics())
        self.assertEqual(client.connection, "invalid_key")

    def request(self, callback, timing=None):
        with patch.dict(os.environ, KIMI_PROVIDER="moonshot", KIMI_MODEL="", MOONSHOT_API_KEY="test-only"):
            client = KimiClient(transport=httpx.MockTransport(callback))
        try:
            return client.generate([{"role": "user", "content": "test"}], complex_query=True, timing=timing or metrics())
        finally:
            client.close()

    def test_sse(self):
        def response(request):
            self.assertEqual(json.loads(request.content)["reasoning_effort"], "high")
            return httpx.Response(200, text='data: {"choices":[{"delta":{"reasoning_content":"secret"}}]}\n\n'
                'data: {"choices":[{"delta":{"content":"answer"},"finish_reason":"stop"}]}\n\n'
                'data: {"choices":[],"usage":{"prompt_tokens":20,"completion_tokens":10}}\n\ndata: [DONE]\n\n')
        timing = metrics()
        out = self.request(response, timing)
        self.assertEqual(out["answer"], "answer")
        self.assertNotIn("secret", str(out))
        self.assertIsNotNone(timing["first_ms"])
        self.assertEqual(timing["input_tokens"], 20)

    def test_midstream_disconnect_length_and_http_error(self):
        for data in ['data: {"choices":[{"delta":{"content":"draft"},"finish_reason":"length"}]}\n',
                     'data: {"choices":[{"delta":{"content":"draft"},"finish_reason":"stop"}]}\n',
                     "data: [DONE]\n", "data: invalid\n"]:
            with self.assertRaises(KimiError):
                self.request(lambda _: httpx.Response(200, text=data))
        with self.assertRaisesRegex(KimiError, "kimi_http_429"):
            self.request(lambda _: httpx.Response(429, text="sensitive"))
        def network(_):
            raise httpx.ConnectError("secret")
        with self.assertRaisesRegex(KimiError, "kimi_network"):
            self.request(network)
