"""Exercise the agent against the real corpus using an offline model double."""

import json
import re
import unittest
from unittest.mock import patch

from src.generation.legal_agent import PLANNER
from src.generation.kimi_client import KimiError, NVIDIA
from src.services.kimi_runner import KimiRunner


QUESTION = "Giải thích khoản 1 Điều 29 Luật Đất đai 2024 và nêu cách áp dụng vào tình huống giả định."


class AgentClient:
    ready = True
    endpoint = NVIDIA
    model = NVIDIA.model

    def __init__(self, actions, bad_answers=0):
        self.actions = iter(actions)
        self.bad_answers = bad_answers
        self.calls = []

    def generate(self, messages, *, timing, **kwargs):
        self.calls.append(messages)
        timing["llm_calls"] += 1
        if messages[0]["content"] == PLANNER:
            return {"answer": json.dumps(next(self.actions))}
        if self.bad_answers:
            self.bad_answers -= 1
            return {"answer": '{"claims":[]}'}
        payload = json.loads(messages[1]["content"])
        sources = {r["citation_id"]: r for r in payload["sources"]}
        claims = []
        for key, group in payload["groups"].items():
            for code in group["direct"]:
                text = sources[code]["text"]
                starts = [m.start() for m in re.finditer(r"(?m)^\d+\.\s", text)]
                quotes = [text[start:end].strip()[:80] for start, end in
                          zip(starts, starts[1:] + [len(text)])] if starts else [text[:80]]
                for quote in quotes:
                    claims.append({"groups": [key], "text": "Áp dụng có điều kiện theo căn cứ được dẫn.",
                                   "sources": [{"citation_id": code, "quote": quote}]})
        return {"answer": json.dumps({"claims": claims}, ensure_ascii=False)}


class LegalAgentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.runner = KimiRunner(warm=False, client=AgentClient([]), agentic=True)

    def run_agent(self, client, question=QUESTION, **kwargs):
        self.runner.client = client
        return self.runner.run(question, "C", approved=True, **kwargs)[0]

    def test_read_whole_article_and_apply_with_verified_citations(self):
        client = AgentClient([{"action": "read_article", "document_number": "31/2024/QH15", "article": "29"},
                              {"action": "finish"}])
        result = self.run_agent(client)
        self.assertEqual(result["agent"]["steps"][0]["status"], "accepted")
        self.assertEqual(result["agent"]["stop_reason"], "sources_ready")
        self.assertEqual(result["kimi_status"], "pass")
        self.assertIn("[S", result["review_draft"])
        self.assertEqual(result["generation_requests"], 3)
        self.assertEqual(result["semantic_support"], "not_verified")
        self.assertNotIn("messages", result)

    def test_repeated_search_stops_and_cross_document_scope_is_rejected(self):
        action = {"action": "read_article", "document_number": "27/2023/QH15", "article": "10"}
        result = self.run_agent(AgentClient([action, action]))
        self.assertEqual(result["agent"]["stop_reason"], "repeated_action")
        self.assertEqual(result["agent"]["steps"][0]["status"], "no_verified_evidence")
        self.assertTrue(all(s["document_number"] == "31/2024/QH15" for s in result["evidence"]))

    def test_invalid_tool_never_executes_and_synthesis_still_uses_verified_sources(self):
        result = self.run_agent(AgentClient([{"action": "shell", "command": "anything"}]))
        self.assertEqual(result["agent"]["stop_reason"], "invalid_action")
        self.assertEqual(result["kimi_status"], "pass")

    def test_search_tool_preserves_original_question_and_adds_verified_groups(self):
        query = "Khoản 2 Điều 29 Luật Đất đai 2024"
        result = self.run_agent(AgentClient([{"action": "search", "query": query}, {"action": "finish"}]))
        self.assertEqual(result["question"], QUESTION)
        self.assertEqual(result["agent"]["steps"][0]["status"], "accepted")
        self.assertGreater(len(result["groups"]), 1)
        self.assertEqual(result["kimi_status"], "pass")

    def test_tool_sources_can_support_original_topics_without_replacing_exact_anchors(self):
        class AddedSourceClient(AgentClient):
            def generate(self, messages, *, timing, **options):
                if messages[0]["content"] == PLANNER:
                    return super().generate(messages, timing=timing, **options)
                timing["llm_calls"] += 1
                payload = json.loads(messages[1]["content"])
                row = next(row for row in payload["sources"] if str(row["article"]) == "24")
                code = row["citation_id"]
                return {"answer": json.dumps({"claims": [
                    {"groups": [key], "text": "Áp dụng căn cứ đã đọc thêm cho vấn đề được hỏi.",
                     "sources": [{"citation_id": code, "quote": row["text"][:80]}]}
                    for key, group in payload["groups"].items() if group.get("required_for_answer", True)]}, ensure_ascii=False)}

        exact = "Giải thích khoản 5 Điều 23 Luật Kinh doanh bất động sản 2023"
        found = self.runner.retriever.search(exact)
        found["filters"]["article_numbers"] = []
        found["filters"]["clause"] = None
        found["retrieval_route"] = "group_search"
        found["groups"][0]["label"] = "Điều kiện"
        action = {"action": "read_article", "document_number": "29/2023/QH15", "article": "24"}
        client = AddedSourceClient([action, {"action": "finish"}])
        with patch.object(self.runner.retriever, "search", return_value=found):
            result = self.run_agent(client, "Điều kiện nhận đặt cọc căn hộ là gì?")
        self.assertEqual(result["agent"]["steps"][0]["status"], "accepted")
        self.assertEqual(result["kimi_status"], "pass")
        result = self.run_agent(AddedSourceClient([action, {"action": "finish"}]), exact)
        self.assertEqual(result["kimi_status"], "fallback")

    def test_one_repair_then_stop(self):
        result = self.run_agent(AgentClient([{"action": "finish"}], bad_answers=1))
        self.assertEqual(result["agent"]["citation_repair_attempts"], 1)
        self.assertEqual(result["kimi_status"], "pass")
        self.assertIsNone(result["reason"])
        self.assertEqual(result["safe_reply"], "")
        result = self.run_agent(AgentClient([{"action": "finish"}], bad_answers=2))
        self.assertEqual(result["generation_requests"], 3)
        self.assertEqual(result["kimi_status"], "fallback")
        self.assertNotIn("review_draft", result)

    def test_incomplete_planner_uses_existing_verified_sources(self):
        class IncompletePlanner(AgentClient):
            def generate(self, messages, *, timing, **options):
                if messages[0]["content"] == PLANNER:
                    timing["llm_calls"] += 1
                    raise KimiError("kimi_truncated")
                return super().generate(messages, timing=timing, **options)

        result = self.run_agent(IncompletePlanner([]))
        self.assertEqual(result["kimi_status"], "pass")
        self.assertEqual(result["agent"]["stop_reason"], "planning_response_incomplete")
        self.assertEqual(result["agent"]["planning_error"], "kimi_truncated")
        self.assertTrue(result["evidence"])

    def test_cancelled_planning_does_not_start_synthesis(self):
        class CancelledPlanner(AgentClient):
            def generate(self, messages, *, timing, **options):
                timing["llm_calls"] += 1
                raise KimiError("kimi_cancelled")

        result = self.run_agent(CancelledPlanner([]))
        self.assertEqual(result["kimi_status"], "cancelled")
        self.assertEqual(result["generation_requests"], 1)
        self.assertNotIn("review_draft", result)

    def test_blocked_private_temporal_and_retrieval_requests_never_plan(self):
        for question, options in [
            (QUESTION + " CCCD 123456789012", {}),
            ("Điều 29 Luật Đất đai còn hiệu lực không?", {}),
            (QUESTION, {"generate": False}),
            ("Trích toàn bộ Điều 29 Luật Đất đai 2024", {}),
            (QUESTION, {"preflight": True}),
        ]:
            with self.subTest(question=question, options=options):
                client = AgentClient([])
                result = self.run_agent(client, question, **options)
                self.assertEqual(client.calls, [])
                self.assertNotIn("agent", result)


if __name__ == "__main__":
    unittest.main()
