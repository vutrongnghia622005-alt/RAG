"""Answer-only recovery must remain source bounded and preserve ambiguity."""

import unittest

from src.retrieval.legal_retriever import LegalRetriever, parse_reference_pairs


class ConditionalRetrievalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.retriever = LegalRetriever()

    def test_missing_document_preserves_all_valid_candidates(self):
        question = "Khoản 1 Điều 5 quy định gì?"
        strict = self.retriever.search(question, prefer_exact=True)
        self.assertEqual(strict["status"], "needs_clarification")
        result = self.retriever.search_for_answer(question)
        self.assertEqual(result["status"], "ok")
        self.assertEqual(result["conditional_context"]["reason"], "missing_document")
        self.assertGreater(len({c["document_id"] for c in result["conditional_context"]["candidates"]}), 1)
        self.assertTrue(result["conditional_context"]["not_a_definitive_resolution"])
        self.assertEqual(self.retriever.search_for_answer(question, allow_conditional=False)["status"],
                         "needs_clarification")

    def test_missing_article_uses_topic_but_bare_clause_stays_blocked(self):
        result = self.retriever.search_for_answer(
            "Khoản 1 về bản đồ địa chính theo Luật Đất đai 31/2024/QH15 là gì?")
        self.assertEqual(result["status"], "ok")
        self.assertEqual(result["conditional_context"]["reason"], "missing_article")
        self.assertTrue(all(row["metadata"]["clause"] == "1" for row in result["results"]))
        self.assertTrue(all(row["metadata"]["document_id"] == "land_law_2024" for row in result["results"]))
        bare = self.retriever.search_for_answer("Khoản 1 Luật Đất đai 31/2024/QH15 là gì?")
        self.assertEqual(bare["status"], "needs_clarification")

    def test_conflicting_name_and_number_retains_both_branches(self):
        result = self.retriever.search_for_answer(
            "Khoản 1 Điều 45 Luật Đất đai 27/2023/QH15 quy định gì?")
        self.assertEqual(result["status"], "ok")
        self.assertEqual(result["conditional_context"]["reason"], "document_name_number_conflict")
        self.assertEqual({row["document_id"] for row in result["conditional_context"]["candidates"]},
                         {"land_law_2024", "housing_law_2023"})
        self.assertEqual({row["metadata"]["document_id"] for row in result["results"]},
                         {"land_law_2024", "housing_law_2023"})

    def test_unknown_reference_and_dates_fail_closed(self):
        unknown = self.retriever.search_for_answer(
            "Khoản 1 Điều 99999 Luật Đất đai 31/2024/QH15 quy định gì?")
        self.assertEqual(unknown["status"], "no_candidates")
        temporal = self.retriever.search_for_answer(
            "Khoản 1 Điều 45 Luật Đất đai 31/2024/QH15 hiện nay còn hiệu lực không?")
        self.assertEqual(temporal["status"], "temporal_verification_required")
        self.assertNotIn("conditional_context", temporal)

    def test_five_explicit_pairs_only_return_requested_clauses(self):
        metadata = self.retriever.hybrid.metadata
        articles = list(dict.fromkeys(str(row["article_number"]) for row in metadata
                                      if row["document_id"] == "land_law_2024" and row.get("clause") == "1"))[:5]
        self.assertEqual(len(articles), 5)
        question = ("Luật Đất đai 31/2024/QH15: " +
                    " và ".join(f"khoản 1 Điều {article}" for article in articles) + " quy định gì?")
        result = self.retriever.search_for_answer(question)
        self.assertEqual(result["status"], "ok")
        self.assertEqual(len(result["filters"]["reference_pairs"]), 5)
        self.assertEqual({(row["metadata"]["article_number"], row["metadata"]["clause"])
                          for row in result["results"]}, {(article, "1") for article in articles})
        self.assertTrue(all(row["metadata"]["chunk_type"] != "article_parent" for row in result["results"]))
        missing = self.retriever.search_for_answer(question + " và khoản 1 Điều 99999")
        self.assertEqual(missing["status"], "no_candidates")
        self.assertEqual(missing["reason"], "missing_reference_pair")
        self.assertEqual(missing["results"], [])

    def test_pairs_separated_by_commas_do_not_overlap(self):
        for listing in ("khoản 5 Điều 23, khoản 1 Điều 25 và khoản 3 Điều 25",
                        "Điều 23 khoản 5, Điều 25 khoản 1, Điều 25 khoản 3"):
            with self.subTest(listing=listing):
                question = f"Đối chiếu {listing} Luật Kinh doanh bất động sản 29/2023/QH15"
                pairs = parse_reference_pairs(question)
                self.assertEqual([(p["article_number"], p["clause"]) for p in pairs],
                                 [("23", "5"), ("25", "1"), ("25", "3")])
                found = self.retriever.search_for_answer(question)
                self.assertEqual([r["metadata"]["clause"] for r in found["results"]], ["5", "1", "3"])

    def test_numeric_ranges_are_not_silently_expanded(self):
        self.assertIsNone(parse_reference_pairs("Khoản 1 Điều 5-9 Luật Đất đai"))
        result = self.retriever.search_for_answer("Khoản 1 Điều 5-9 Luật Đất đai 31/2024/QH15")
        self.assertEqual(result["status"], "no_candidates")
        self.assertEqual(result["reason"], "unsupported_numeric_range")


if __name__ == "__main__":
    unittest.main()
