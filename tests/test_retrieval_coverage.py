"""Answer retrieval preserves coverage while matching Article/Clause scope."""

import hashlib
import json
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np

from src.retrieval.hybrid_retriever import HybridRetriever
from src.retrieval.legal_retriever import LegalRetriever


def vector():
    result = np.zeros(768, dtype=np.float32)
    result[0] = 1
    return result


def synthetic_retriever(specifications):
    retriever = HybridRetriever.__new__(HybridRetriever)
    retriever.metadata, vectors = [], []
    retriever.documents = {}
    retriever.files = {"source": {"file_id": "source", "raw_relative_path": "source.pdf"}}
    retriever.manifest = {"corpus_version": "test", "model_revision": "test"}
    retriever.query_embedding_cache = "not_used"
    retriever._postings = None
    for index, (doc, version, article, clause, score) in enumerate(specifications):
        retriever.documents[doc] = {"document_id": doc, "document_number": "1/2024/QH15"}
        text = f"Quyền sử dụng đất. Khoản {clause}. Toàn bộ nội dung {index}."
        retriever.metadata.append({
            "chunk_id": f"{doc}_{version}_{article}_{clause}", "vector_index": index,
            "document_id": doc, "version_id": version, "article_number": article,
            "source_unit_id": f"{doc}_article_{article}", "clause": clause,
            "chunk_type": "article_intro" if clause is None else "clause",
            "text": text, "embedding_char_start": 0, "embedding_char_end": len(text),
            "source_chunk_index": index, "passage_index": 0,
            "source_spans": [{"file_id": "source", "page_number": index + 1,
                              "clean_char_start": 0, "clean_char_end": len(text)}],
            "quality_status": "accepted", "article_legal_status": "unverified"})
        item = np.zeros(768, dtype=np.float32)
        item[0], item[1] = score, np.sqrt(1 - score * score)
        vectors.append(item)
    retriever.vectors = np.array(vectors)
    wrapper = LegalRetriever.__new__(LegalRetriever)
    wrapper.hybrid, wrapper.reranker = retriever, None
    return wrapper


class UnboundedRankingTests(unittest.TestCase):
    def setUp(self):
        specs = [("doc", "v1", str(number), "1", 0.9) for number in range(1, 36)]
        self.wrapper = synthetic_retriever(specs + [specs[0]])

    def test_all_branches_rank_beyond_twenty_and_deduplicate(self):
        hybrid = self.wrapper.hybrid
        for mode in ("dense", "bm25", "hybrid"):
            with self.subTest(mode=mode), patch.object(hybrid, "encode_query", return_value=vector()):
                result = hybrid.search("Quyền sử dụng đất", mode=mode, top_k=None)
            self.assertEqual(len(result["results"]), 35)
            self.assertEqual(len({row["chunk_id"] for row in result["results"]}), 35)
            if mode in {"dense", "hybrid"}:
                self.assertEqual(len(result["dense"]), 35)
            if mode in {"bm25", "hybrid"}:
                self.assertEqual(len(result["bm25"]), 35)

    def test_finite_defaults_keep_twenty_candidates_and_five_results(self):
        with patch.object(self.wrapper.hybrid, "encode_query", return_value=vector()):
            hybrid = self.wrapper.hybrid.search("Quyền sử dụng đất", mode="dense")
            wrapped = self.wrapper.search("Quyền sử dụng đất")
        self.assertEqual(len(hybrid["results"]), 20)
        self.assertEqual(len(wrapped["dense"]), 20)
        self.assertEqual(len(wrapped["results"]), 5)

    def test_unbounded_bm25_includes_zero_score_allowed_candidates(self):
        all_rows, _ = self.wrapper.hybrid.bm25_search("unmatchedword", top_k=None)
        finite_rows, _ = self.wrapper.hybrid.bm25_search("unmatchedword")
        self.assertEqual(len(all_rows), 35)
        self.assertTrue(all(row["score"] == 0 for row in all_rows))
        self.assertEqual(finite_rows, [])

    def test_related_article_count_has_no_five_or_twenty_cap(self):
        with patch.object(self.wrapper.hybrid, "encode_query", return_value=vector()):
            result = self.wrapper.search_for_answer("Quyền sử dụng đất")
        self.assertEqual(len(result["results"]), 35)
        coverage = result["coverage"]
        self.assertEqual(coverage["ranking_pool_count"], 35)
        self.assertEqual(coverage["selected_article_count"], 35)
        self.assertEqual(coverage["selected_chunk_count"], 35)
        self.assertIsNone(coverage["hard_cap"])
        self.assertFalse(coverage["semantic_completeness_guaranteed"])
        self.assertEqual(coverage["score_spread"], 0)
        self.assertEqual(coverage["selection_warning"], "no_score_separation")

    def test_expansion_can_be_disabled_without_reintroducing_a_cap(self):
        with patch.object(self.wrapper.hybrid, "encode_query", return_value=vector()):
            result = self.wrapper.search_for_answer("Quyền sử dụng đất", expand_articles=False)
        self.assertEqual(len(result["results"]), 35)
        self.assertEqual(result["coverage"]["algorithm"], "all_ranked_candidates")

    def test_semantic_query_without_positive_support_keeps_existing_status(self):
        wrapper = synthetic_retriever([("doc", "v1", "2", "1", 0.0)])
        with patch.object(wrapper.hybrid, "encode_query", return_value=vector()):
            result = wrapper.search_for_answer("Quyền sử dụng đất")
        self.assertEqual(result["status"], "ok")
        self.assertEqual(result["results"], [])
        self.assertEqual(result["coverage"]["selection_warning"], "no_positive_score_support")


class ArticleExpansionTests(unittest.TestCase):
    def setUp(self):
        self.wrapper = synthetic_retriever([
            ("doc", "v1", "10", "1", 0.80), ("doc", "v1", "10", "2", 0.10),
            ("doc", "v1", "2", "1", 0.90), ("doc", "v1", "2", "2", 0.20),
            ("doc", "v1", "2", "3", 0.10), ("doc", "v1", "20", "1", 0.40),
            ("other", "v1", "2", "1", 0.99), ("doc", "v2", "2", "1", 0.99)])

    def test_seed_articles_expand_low_scoring_clauses_with_original_provenance(self):
        with patch.object(self.wrapper.hybrid, "encode_query", return_value=vector()):
            result = self.wrapper.search_for_answer("Quyền sử dụng đất", document_id="doc", version_id="v1")
        self.assertEqual([row["metadata"]["article_number"] for row in result["results"]],
                         ["2", "2", "2", "10", "10"])
        self.assertEqual(len(result["coverage"]["seed_chunk_ids"]), 2)
        self.assertEqual(result["coverage"]["ranking_pool_count"], 6)
        self.assertAlmostEqual(result["coverage"]["background_median_score"], 0.30, places=5)
        self.assertAlmostEqual(result["coverage"]["peak_score"], 0.90, places=5)
        self.assertAlmostEqual(result["coverage"]["score_spread"], 0.60, places=5)
        self.assertAlmostEqual(result["coverage"]["seed_threshold"], 0.78, places=5)
        self.assertEqual(result["coverage"]["contrast_fraction"], 0.8)
        self.assertEqual(result["coverage"]["algorithm"], "median_background_score_contrast")
        for row in result["results"]:
            original = self.wrapper.hybrid.metadata[row["vector_index"]]
            for field in ("text", "source_spans", "quality_status", "article_legal_status"):
                self.assertEqual(row["metadata"][field], original[field])
            self.assertEqual(row["metadata"]["document_id"], "doc")
            self.assertEqual(row["metadata"]["version_id"], "v1")
            self.assertTrue(row["metadata"]["source_files"])

    def test_temporal_gate_is_preserved_before_ranking_or_expansion(self):
        with patch.object(self.wrapper.hybrid, "encode_query", side_effect=AssertionError("encoder called")):
            result = self.wrapper.search_for_answer("Quyền sử dụng đất", as_of_date="2025-01-01")
        self.assertEqual(result["status"], "temporal_verification_required")
        self.assertEqual(result["results"], [])


class ArticleParentTests(unittest.TestCase):
    def test_explicit_parents_preserve_document_version_and_source_unit_boundaries(self):
        wrapper = synthetic_retriever([
            ("doc", "v1", "2", "1", 0.9), ("doc", "v1", "2", "2", 0.8),
            ("doc", "v2", "2", "1", 0.7), ("other", "v1", "2", "1", 0.6),
            ("doc", "v1", "2", "3", 0.5)])
        wrapper.hybrid.metadata[-1]["source_unit_id"] += "_other_source"
        with patch.object(wrapper.hybrid, "encode_query", return_value=vector()):
            result = wrapper.search_for_answer("Điều 2 văn bản 1/2024/QH15")
        self.assertEqual(result["status"], "ok")
        self.assertEqual(len(result["results"]), 4)
        self.assertEqual(len({item["chunk_id"] for item in result["results"]}), 4)
        self.assertEqual(result["coverage"]["source_child_count"], 5)
        for item in result["results"]:
            key = wrapper._article_key(item["metadata"])
            children = {row["chunk_id"]: row for row in wrapper.hybrid.metadata}
            self.assertTrue(all(wrapper._article_key(children[cid]) == key
                                for cid in item["metadata"]["child_chunk_ids"]))

    def test_duplicate_embedding_passages_are_not_repeated_and_joiners_are_preserved(self):
        wrapper = synthetic_retriever([("doc", "v1", "2", "1", 0.9), ("doc", "v1", "2", "2", 0.8)])
        second = wrapper.hybrid.metadata[1]
        second["text"] = "\n" + second["text"]
        second["source_spans"][0]["joiner_before"] = "\n"
        items = [wrapper.hybrid._result(index, 0.9, "dense") for index in (0, 0, 1)]
        items[1]["metadata"]["passage_index"] = 1
        parent = wrapper._article_parent(items)["metadata"]
        self.assertEqual(parent["text"], items[0]["metadata"]["text"] + second["text"])
        self.assertEqual(len(parent["child_chunk_ids"]), 2)
        self.assertEqual(len(parent["source_spans"]), 2)
        self.assertEqual(parent["source_spans"][1]["joiner_before"], "\n")
        self.assertEqual(parent["article_members"][1]["text_char_start"], len(items[0]["metadata"]["text"]))

    def test_overlapping_children_and_conflicting_duplicate_passages_fail_closed(self):
        wrapper = synthetic_retriever([("doc", "v1", "2", "1", 0.9), ("doc", "v1", "2", "2", 0.8)])
        wrapper.hybrid.metadata[1]["source_spans"] = wrapper.hybrid.metadata[0]["source_spans"]
        result = wrapper.search_for_answer("Điều 2 văn bản 1/2024/QH15")
        self.assertEqual(result["status"], "article_aggregation_error")
        self.assertEqual(result["results"], [])
        items = [wrapper.hybrid._result(0, None, "dense") for _ in range(2)]
        items[1]["metadata"]["text"] += "changed"
        with self.assertRaisesRegex(ValueError, "Conflicting"):
            wrapper._article_parent(items)

    def test_unaccepted_child_does_not_promote_parent_quality(self):
        wrapper = synthetic_retriever([("doc", "v1", "2", "1", 0.9), ("doc", "v1", "2", "2", 0.8)])
        wrapper.hybrid.metadata[1]["quality_status"] = "unverified"
        parent = wrapper._article_parent([wrapper.hybrid._result(index, None, "dense") for index in (0, 1)])
        self.assertEqual(parent["metadata"]["quality_status"], "unverified")

    def test_nonexistent_clause_does_not_return_intro(self):
        wrapper = synthetic_retriever([("doc", "v1", "2", None, 0.9), ("doc", "v1", "2", "1", 0.8)])
        with patch.object(wrapper.hybrid, "encode_query", return_value=vector()):
            result = wrapper.search_for_answer("Khoản 3 Điều 2 văn bản 1/2024/QH15")
        self.assertEqual(result["status"], "no_candidates")
        self.assertEqual(result["results"], [])


class CorpusExplicitCoverageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.wrapper = LegalRetriever()

    def test_whole_articles_return_one_parent_and_clause_only_its_chunks_without_encoder(self):
        for reference, child_count in (("Điều 45", 9), ("Điều 138", 11), ("Khoản 1 Điều 29", 1),
                                       ("Khoản 2 Điều 45", 1)):
            question = f"Toàn bộ {reference} Luật Đất đai 31/2024/QH15"
            with self.subTest(reference=reference), patch.object(
                    self.wrapper.hybrid, "encode_query", side_effect=AssertionError("encoder called")):
                result = self.wrapper.search_for_answer(question)
            self.assertEqual(result["status"], "ok")
            self.assertEqual(result["retrieval_route"], "exact_reference")
            self.assertEqual(len(result["results"]), 1)
            self.assertEqual(result["coverage"]["selected_chunk_count"], 1)
            self.assertEqual(result["coverage"]["source_child_count"], child_count)
            self.assertTrue(all(row["metadata"]["document_number"] == "31/2024/QH15"
                                for row in result["results"]))
            metadata = result["results"][0]["metadata"]
            if reference.startswith("Điều"):
                self.assertEqual(metadata["chunk_type"], "article_parent")
                self.assertEqual(len(metadata["child_chunk_ids"]), child_count)
                children = {row["chunk_id"]: row for row in self.wrapper.hybrid.metadata}
                self.assertEqual(metadata["text"], "".join(children[cid]["text"]
                                                        for cid in metadata["child_chunk_ids"]))
            else:
                self.assertEqual(metadata["clause"], reference.split()[1])
                self.assertNotEqual(metadata["chunk_type"], "article_intro")

    def test_housing_article_one_and_clause_two_use_distinct_scopes(self):
        for reference, child_count in (("Điều 1", 3), ("Khoản 2 Điều 1", 1)):
            with self.subTest(reference=reference), patch.object(
                    self.wrapper.hybrid, "encode_query", side_effect=AssertionError("encoder called")):
                result = self.wrapper.search_for_answer(reference + " Luật Nhà ở 27/2023/QH15")
            self.assertEqual(result["status"], "ok")
            self.assertEqual(len(result["results"]), 1)
            self.assertEqual(result["coverage"]["source_child_count"], child_count)
            metadata = result["results"][0]["metadata"]
            if reference.startswith("Điều"):
                self.assertEqual([member["clause"] for member in metadata["article_members"]], [None, "1", "2"])
            else:
                self.assertEqual(metadata["clause"], "2")

    def test_parent_source_spans_and_member_offsets_reconstruct_original_text(self):
        result = self.wrapper.search_for_answer("Điều 45 Luật Đất đai 31/2024/QH15")
        item = result["results"][0]
        metadata = item["metadata"]
        pages = {(row["file_id"], row["page_number"]): row["text"] for row in
                 map(json.loads, Path("data/interim/pages_clean.jsonl").read_text().splitlines())}
        self.assertEqual(metadata["text"], "".join(span.get("joiner_before", "") +
                         pages[span["file_id"], span["page_number"]][span["clean_char_start"]:span["clean_char_end"]]
                         for span in metadata["source_spans"]))
        for member in metadata["article_members"]:
            self.assertEqual(metadata["text"][member["text_char_start"]:member["text_char_end"]],
                             "".join(span.get("joiner_before", "") +
                             pages[span["file_id"], span["page_number"]][span["clean_char_start"]:span["clean_char_end"]]
                             for span in member["source_spans"]))
        for source in metadata["source_files"]:
            self.assertEqual(hashlib.sha256(Path(source["raw_relative_path"]).read_bytes()).hexdigest(), source["sha256"])
        self.assertIsNone(item["vector_index"])
        self.assertIsNone(metadata["vector_index"])
        self.assertEqual(item["branch"], "article_aggregation")
        self.assertEqual(metadata["quality_status"], "accepted")
        self.assertEqual(result["coverage"]["selected_chunk_ids"], [item["chunk_id"]])
        self.assertEqual(result["coverage"]["source_child_ids"], metadata["child_chunk_ids"])

    def test_multiple_explicit_articles_have_no_count_cap(self):
        articles = ("45", "138", "29", "30", "31", "32")
        question = " và ".join(f"Điều {number}" for number in articles) + " Luật Đất đai 31/2024/QH15"
        expected = {row["chunk_id"] for row in self.wrapper.hybrid.metadata
                    if row["document_id"] == "land_law_2024" and row.get("article_number") in articles}
        with patch.object(self.wrapper.hybrid, "encode_query", side_effect=AssertionError("encoder called")):
            result = self.wrapper.search_for_answer(question)
        self.assertGreater(len(expected), 20)
        self.assertEqual({cid for row in result["results"] for cid in row["metadata"]["child_chunk_ids"]}, expected)
        self.assertEqual(len(result["results"]), 6)
        self.assertEqual(result["coverage"]["selected_article_count"], 6)

    def test_unbounded_does_not_bypass_ambiguous_temporal_or_complex_reference_gates(self):
        for question, status in (("Điều 45 quy định gì?", "needs_clarification"),
                                 ("Điều 45 Luật Đất đai hiện nay?", "temporal_verification_required")):
            with self.subTest(question=question), patch.object(
                    self.wrapper.hybrid, "encode_query", side_effect=AssertionError("encoder called")):
                result = self.wrapper.search_for_answer(question, allow_conditional=False)
            self.assertEqual(result["status"], status)
        for reference in ("Điều 45-46", "Điều 45 đến Điều 46", "Khoản 1, 2 Điều 29",
                          "Khoản 1 và khoản 2 Điều 29"):
            with self.subTest(reference=reference), patch.object(
                    self.wrapper.hybrid, "encode_query", return_value=vector()) as encode:
                result = self.wrapper.hybrid.search(reference + " Luật Đất đai 31/2024/QH15",
                                                    mode="dense", top_k=None, prefer_exact=True)
            encode.assert_called_once()
            self.assertEqual(result["retrieval_route"], "dense")


if __name__ == "__main__":
    unittest.main()
