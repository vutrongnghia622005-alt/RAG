import unittest

from src.retrieval.hybrid_retriever import HybridRetriever, tokenize
from src.retrieval.legal_filters import parse_filters
from src.retrieval.legal_retriever import legal_query_paraphrase


class LegalRetrievalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.retriever = HybridRetriever()

    def test_vietnamese_legal_tokens_and_multiple_articles(self):
        self.assertEqual(tokenize("31/2024/QH15 NĐ-CP Điều 45 khoản 1 đ)"),
                         ["31/2024/qh15", "nđ-cp", "điều", "45", "khoản", "1", "đ"])
        query = "Tìm Điều 32 và Điều 33 Luật Đất đai 31/2024/QH15"
        self.assertEqual(parse_filters(query)["article_numbers"], ["32", "33"])
        found = self.retriever.search(query, mode="bm25", top_k=20)
        self.assertEqual(found["status"], "ok")
        self.assertEqual({row["metadata"]["article_number"] for row in found["results"]}, {"32", "33"})
        self.assertTrue(all(row["metadata"]["document_number"] == "31/2024/QH15"
                            for row in found["results"]))

    def test_reference_scope_and_temporal_gate(self):
        land = self.retriever.search("Điều 45 Luật Đất đai 31/2024/QH15", mode="bm25")
        decree = self.retriever.search("Điều 45 Nghị định 102/2024/NĐ-CP", mode="bm25")
        self.assertTrue(land["results"] and decree["results"])
        self.assertTrue(all(row["metadata"]["document_number"] == "31/2024/QH15" for row in land["results"]))
        self.assertTrue(all(row["metadata"]["document_number"] == "102/2024/NĐ-CP" for row in decree["results"]))
        current = self.retriever.search("Quy định hiện nay về đất đai?", mode="bm25")
        self.assertEqual(current["status"], "temporal_verification_required")
        self.assertEqual(current["results"], [])
        dated = self.retriever.search("Ngày 15/08/2025, Điều 50 Nghị định 101/2024 còn áp dụng không?",
                                       mode="bm25")
        self.assertEqual(dated["status"], "temporal_verification_required")
        self.assertEqual(self.retriever.search("Điều 45 quy định gì?", mode="bm25")["status"],
                         "needs_clarification")
        named = self.retriever.search("Điều 45 Luật Đất đai quy định gì?", mode="bm25")
        self.assertEqual(named["status"], "ok")
        self.assertTrue(all(row["metadata"]["document_number"] == "31/2024/QH15"
                            for row in named["results"]))
        both = self.retriever.search("Điều 45 Luật 31/2024/QH15 và Nghị định 102/2024/NĐ-CP",
                                     mode="bm25", top_k=20)
        self.assertEqual({row["metadata"]["document_number"] for row in both["results"]},
                         {"31/2024/QH15", "102/2024/NĐ-CP"})
        amendment = self.retriever.search("Luật 43/2024/QH15 sửa Luật Đất đai thế nào?", mode="bm25")
        self.assertEqual(amendment["status"], "ok")
        self.assertTrue(all(row["metadata"]["document_number"] == "43/2024/QH15"
                            for row in amendment["results"]))
        decrees = self.retriever.search("Các nghị định về đất đai", mode="bm25", top_k=20)
        self.assertEqual(decrees["status"], "ok")
        self.assertTrue(all("/NĐ-CP" in row["metadata"]["document_number"]
                            for row in decrees["results"]))

    def test_rrf_keeps_one_result_per_chunk_and_both_ranks(self):
        dense = [{"chunk_id": "a", "score": 0.8}, {"chunk_id": "b", "score": 0.7}]
        bm25 = [{"chunk_id": "b", "score": 12.0}, {"chunk_id": "c", "score": 11.0}]
        fused = HybridRetriever.fuse(dense, bm25)
        self.assertEqual([row["chunk_id"] for row in fused], ["b", "a", "c"])
        self.assertEqual((fused[0]["dense_rank"], fused[0]["bm25_rank"]), (2, 1))

    def test_legal_paraphrase_only_changes_supported_phrases(self):
        self.assertEqual(legal_query_paraphrase("Nhà nước phải làm gì cho người sử dụng đất?"),
                         "Nhà nước có trách nhiệm gì cho người sử dụng đất?")
        self.assertEqual(legal_query_paraphrase("Bán nhà chưa xây xong cần tuân thủ gì?"),
                         "Bán nhà hình thành trong tương lai cần tuân thủ gì?")
        self.assertEqual(legal_query_paraphrase("Điều 45 Luật Đất đai"), "Điều 45 Luật Đất đai")


if __name__ == "__main__":
    unittest.main()
