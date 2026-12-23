"""Opt-in retrieval speed paths preserve filtering and avoid heavyweight model loads."""

import builtins
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import numpy as np

from src.retrieval.hybrid_retriever import HybridRetriever
from src.retrieval.legal_retriever import LegalRetriever


REFERENCE = "Khoản 1 Điều 5 Luật Đất đai 31/2024/QH15 quy định gì?"


def unit_vector():
    vector = np.zeros(768, dtype=np.float32)
    vector[0] = 1
    return vector


class ExactReferenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.retriever = HybridRetriever()

    def test_exact_reference_returns_all_matching_chunks_without_encoder(self):
        with patch.object(self.retriever, "encode_query", side_effect=AssertionError("encoder called")):
            result = self.retriever.search(REFERENCE, mode="dense", top_k=5, prefer_exact=True)
        self.assertEqual(result["status"], "ok")
        self.assertEqual(result["retrieval_route"], "exact_reference")
        self.assertEqual(result["query_embedding_cache"], "not_used")
        self.assertEqual({row["chunk_id"] for row in result["results"]}, {
            "land_law_2024_article_5_1__intro", "land_law_2024_article_5_1__clause_1"})
        self.assertTrue(all(row["score"] is None and row["branch"] == "exact_reference"
                            for row in result["results"]))
        self.assertTrue(all(row["metadata"]["source_files"] for row in result["results"]))

    def test_temporal_and_ambiguous_filters_still_block_before_encoder(self):
        for question, status in ((REFERENCE + " Hiện nay?", "temporal_verification_required"),
                                  ("Khoản 1 Điều 5 quy định gì?", "needs_clarification")):
            with self.subTest(question=question), patch.object(self.retriever, "encode_query",
                                                              side_effect=AssertionError("encoder called")):
                result = self.retriever.search(question, mode="dense", prefer_exact=True)
                self.assertEqual(result["status"], status)
                self.assertEqual(result["results"], [])

    def test_complex_references_and_small_limit_keep_dense_route(self):
        for question, limit in ((REFERENCE, 1), (REFERENCE.replace("Khoản 1", "Khoản 1, 2"), 5),
                                 (REFERENCE.replace("Điều 5", "Điều 5-6"), 5),
                                 (REFERENCE.replace("Khoản 1", "Khoản 1 và khoản 2"), 5),
                                 (REFERENCE.replace("Điều 5", "Điều 5 và Điều 6"), 5)):
            with self.subTest(question=question, limit=limit):
                with patch.object(self.retriever, "encode_query", return_value=unit_vector()) as encode:
                    result = self.retriever.search(question, mode="dense", top_k=limit, prefer_exact=True)
                encode.assert_called_once_with(question)
                self.assertEqual(result["retrieval_route"], "dense")

    def test_default_dense_still_encodes_exact_reference(self):
        with patch.object(self.retriever, "encode_query", return_value=unit_vector()) as encode:
            result = self.retriever.search(REFERENCE, mode="dense", top_k=5)
        encode.assert_called_once_with(REFERENCE)
        self.assertEqual(result["retrieval_route"], "dense")

    def test_legal_wrapper_passes_user_limit_only_to_opted_dense(self):
        wrapper = LegalRetriever.__new__(LegalRetriever)
        wrapper.hybrid = Mock()
        wrapper.reranker = None
        wrapper.hybrid.search.return_value = {"status": "ok", "results": [], "elapsed_seconds": {}}
        wrapper.search(REFERENCE, configuration="B", top_k=5, prefer_exact=True)
        self.assertEqual(wrapper.hybrid.search.call_args.kwargs["top_k"], 5)
        wrapper.search(REFERENCE, configuration="B", top_k=5)
        self.assertEqual(wrapper.hybrid.search.call_args.kwargs["top_k"], 20)
        wrapper.search(REFERENCE, configuration="C", top_k=5, prefer_exact=True)
        self.assertEqual(wrapper.hybrid.search.call_args.kwargs["top_k"], 20)


class QueryVectorCacheTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.retriever = HybridRetriever.__new__(HybridRetriever)
        self.retriever.query_cache_dir = Path(self.directory.name)
        self.retriever.manifest = {"model_id": "encoder", "model_revision": "revision-a",
                                   "query_prefix": "query: "}
        self.retriever._model = Mock()
        self.retriever._model.tokenizer.return_value = {"input_ids": [1, 2, 3]}
        self.retriever._model.encode.return_value = [unit_vector()]

    def test_valid_hit_does_not_import_torch_or_load_model(self):
        expected = self.retriever.encode_query("Câu hỏi mới")
        self.assertEqual(self.retriever.query_embedding_cache, "miss")
        self.retriever._model = None
        real_import = builtins.__import__

        def guarded_import(name, *args, **kwargs):
            if name in {"torch", "sentence_transformers"}:
                raise AssertionError("cache hit imported encoder")
            return real_import(name, *args, **kwargs)

        with patch("builtins.__import__", side_effect=guarded_import):
            actual = self.retriever.encode_query("Câu hỏi mới")
        np.testing.assert_array_equal(actual, expected)
        self.assertEqual(self.retriever.query_embedding_cache, "hit")
        self.assertIsNone(self.retriever._model)

    def test_corrupt_or_invalid_vectors_regenerate_atomically(self):
        cache_path = self.retriever._query_cache_path("Câu hỏi")
        for broken in (b"not a numpy file", np.zeros(768, dtype=np.float32),
                       np.ones(768, dtype=np.float64), np.array([float("nan")], dtype=np.float32)):
            with self.subTest(broken=str(type(broken))):
                if isinstance(broken, bytes):
                    cache_path.write_bytes(broken)
                else:
                    np.save(cache_path, broken, allow_pickle=False)
                vector = self.retriever.encode_query("Câu hỏi")
                self.assertEqual(self.retriever.query_embedding_cache, "invalid")
                np.testing.assert_array_equal(vector, unit_vector())
                np.testing.assert_array_equal(np.load(cache_path, allow_pickle=False), unit_vector())
                self.assertEqual(list(Path(self.directory.name).iterdir()), [cache_path])

    def test_cache_key_separates_revision_prefix_model_and_question(self):
        first = self.retriever._query_cache_path("Câu hỏi")
        paths = {first, self.retriever._query_cache_path("Câu hỏi khác")}
        for field in ("model_id", "model_revision", "query_prefix"):
            original = self.retriever.manifest[field]
            self.retriever.manifest[field] = original + "changed"
            paths.add(self.retriever._query_cache_path("Câu hỏi"))
            self.retriever.manifest[field] = original
        self.assertEqual(len(paths), 5)

    def test_cache_is_disabled_by_default(self):
        self.retriever.query_cache_dir = None
        with patch("numpy.load", side_effect=AssertionError("default read cache")):
            self.retriever.encode_query("Câu hỏi")
        self.assertEqual(self.retriever.query_embedding_cache, "disabled")
        self.assertEqual(list(Path(self.directory.name).iterdir()), [])


if __name__ == "__main__":
    unittest.main()
