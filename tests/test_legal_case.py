"""Case-specific facts, conditional application and follow-ups on the actual corpus."""

import copy
import json
import unittest

from src.generation.gemini_client import GEMINI
from src.generation.legal_agent import PLANNER
from src.generation.legal_case import case_facts, is_case, read_case
from src.generation.kimi_pipeline import cloud_allowed, prepare, resolve_quotes
from src.services.kimi_runner import KimiRunner


QUESTION = ("Tôi đã thanh toán đủ tiền nhưng chưa nhận bàn giao nhà mua của cá nhân. "
            "Hợp đồng không có thỏa thuận khác về thời điểm sở hữu. "
            "Theo khoản 2 Điều 12 Luật Nhà ở 27/2023/QH15, tôi đã có quyền sở hữu nhà chưa?")


class CaseClient:
    ready = True
    endpoint = GEMINI
    model = GEMINI.model

    def __init__(self, *, bad_fact=False):
        self.bad_fact = bad_fact
        self.calls = []
        self.raw = None

    def generate(self, messages, *, timing, **options):
        self.calls.append(messages)
        timing["llm_calls"] += 1
        if messages[0]["content"] == PLANNER:
            return {"answer": '{"action":"finish"}'}
        data = json.loads(messages[1]["content"])
        assert data["case_facts"] == case_facts(QUESTION)
        assert options["complex_query"] is True
        claims = []
        sources = {row["citation_id"]: row for row in data["sources"]}
        for key, group in data["groups"].items():
            for code in group["direct"]:
                row = sources[code]
                claims.append({"groups": [key], "claim_type": "application",
                               "fact_ids": ["F999" if self.bad_fact else "F1"],
                               "text": "Với dữ kiện chưa nhận bàn giao, cần kiểm tra điều kiện bàn giao và hiệu lực hợp đồng trước khi kết luận.",
                               "sources": [{"citation_id": code, "quote_id": row["quote_choices"][0]["quote_id"]}]})
        self.raw = {"claims": claims, "case_analysis": {
            "follow_up_questions": ["Hợp đồng mua bán đã có hiệu lực chưa?"]}}
        return {"answer": json.dumps(self.raw, ensure_ascii=False)}


class LegalCaseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = CaseClient()
        cls.runner = KimiRunner(warm=False, client=cls.client, agentic=True)

    def test_detection_and_fact_spans_preserve_negation(self):
        self.assertTrue(is_case(QUESTION))
        self.assertFalse(is_case("Điều 12 Luật Nhà ở quy định gì?"))
        facts = case_facts(QUESTION)
        self.assertEqual(len(facts), 3)
        self.assertIn("chưa nhận bàn giao", facts[0]["text"])
        self.assertTrue(all(fact["text"] in QUESTION for fact in facts))
        self.assertTrue(is_case("Đất của tôi chưa có giấy tờ thì xử lý thế nào?"))
        self.assertTrue(is_case("Ông A đã nhận bàn giao nhà nhưng chưa thanh toán."))
        self.assertTrue(is_case("Tôi bị thu hồi đất thì được bồi thường thế nào?"))
        self.assertTrue(is_case("Một hộ gia đình đã sử dụng đất nhưng chưa có giấy tờ."))
        self.assertTrue(is_case("Công ty muốn nhận đặt cọc 10% giá bán căn hộ đang xây dựng."))
        self.assertTrue(is_case("Doanh nghiệp chúng tôi chưa có văn bản xác nhận đủ điều kiện bán."))
        self.assertFalse(is_case("Công ty kinh doanh bất động sản có những nghĩa vụ nào theo luật?"))

    def test_currency_amounts_are_allowed_but_identifiers_remain_blocked(self):
        question = QUESTION + " Giá nhà là 1.500.000.000 đồng."
        self.assertTrue(cloud_allowed(question, True))
        self.assertFalse(cloud_allowed(question, False))
        self.assertFalse(cloud_allowed(question + " CCCD 123456789012", True))
        self.assertFalse(cloud_allowed(QUESTION + " Liên hệ 0912345678", True))
        self.assertFalse(cloud_allowed(QUESTION + " Liên hệ 0912345678 1.500.000.000 đồng", True))
        self.assertTrue(cloud_allowed(QUESTION + " Giá 1.500.000.000 đ", True))

    def test_conditional_application_and_questions_reach_normal_runner(self):
        self.runner.client = CaseClient()
        result = self.runner.run(QUESTION, "C", approved=True)[0]
        self.assertEqual(result["kimi_status"], "pass")
        analysis = result["case_analysis"]
        self.assertEqual(analysis["facts"], case_facts(QUESTION))
        self.assertEqual(analysis["applications"][0]["fact_ids"], ["F1"])
        self.assertIn("chưa nhận bàn giao", result["review_draft"])
        self.assertEqual(analysis["follow_up_questions"], ["Hợp đồng mua bán đã có hiệu lực chưa?"])
        self.assertTrue(all(claim["sources"] for claim in result["claims"]))

    def test_invented_facts_are_rejected_even_with_valid_citations(self):
        self.runner.client = CaseClient(bad_fact=True)
        result = self.runner.run(QUESTION, "C", approved=True)[0]
        self.assertEqual(result["kimi_status"], "fallback")
        self.assertNotIn("review_draft", result)
        self.assertNotIn("case_analysis", result)

    def test_follow_up_limit_and_missing_application_are_enforced(self):
        client = CaseClient()
        self.runner.client = client
        self.runner.run(QUESTION, "C", approved=True)
        payload = copy.deepcopy(client.raw)
        payload["case_analysis"]["follow_up_questions"] = ["Câu hỏi?"] * 4
        with self.assertRaises(ValueError):
            read_case(payload, QUESTION)
        payload = copy.deepcopy(client.raw)
        for claim in payload["claims"]:
            claim["claim_type"] = "rule"
        with self.assertRaises(ValueError):
            read_case(payload, QUESTION)

    def test_case_fields_do_not_bypass_quote_verification(self):
        client = CaseClient()
        self.runner.client = client
        self.runner.run(QUESTION, "C", approved=True)
        found = self.runner.retriever.search(QUESTION)
        prepared = prepare(QUESTION, found, self.runner.pages, self.runner.retriever.h.metadata, approved=True)
        payload = copy.deepcopy(client.raw)
        payload["claims"][0]["sources"][0]["quote_id"] = "Q999"
        self.assertIsNone(resolve_quotes(json.dumps(payload), prepared))


if __name__ == "__main__":
    unittest.main()
