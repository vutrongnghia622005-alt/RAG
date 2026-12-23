"""Focused service tests using only the standard library."""

import hashlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src.retrieval.legal_filters import parse_filters
from src.services.legal_service import LegalService, LocalQwenRunner


ROOT = Path(__file__).resolve().parents[1]


class StubRunner:
    def __init__(self):
        self.questions = []

    def answer(self, question, generate=True, as_of_date=None, on_progress=None):
        self.questions.append(question)
        return {"status": "needs_human_review", "question": question, "model": "test-only"}


class ServiceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.service = LegalService(ROOT, runner=StubRunner())

    def test_real_corpus_browse_and_source_hash(self):
        health = self.service.health()
        self.assertEqual((health["document_count"], health["chunk_count"], health["vector_count"]),
                         (13, 6405, 6415))
        self.assertEqual(health["provider"]["connection"], "not_checked")
        documents = self.service.documents()["documents"]
        self.assertEqual(sum(row["chunk_count"] for row in documents), 6405)
        first = self.service.chunks(document_id=documents[0]["document_id"], page_size=1)
        self.assertEqual(first["total"], documents[0]["chunk_count"])
        self.assertTrue(first["chunks"][0]["source_spans"])
        file_id = first["chunks"][0]["source_files"][0]["file_id"]
        self.assertTrue(self.service.source(file_id).is_file())
        with self.assertRaises(KeyError):
            self.service.source("../../etc/passwd")

    def test_manifest_tamper_and_source_rejection(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for directory in ("data/manifests", "data/processed/embeddinggemma2/v1", "data/raw", "models"):
                (root / directory).mkdir(parents=True)
            (root / "data/processed/chunks_legal.jsonl").write_text("")
            (root / "data/processed/documents.jsonl").write_text("")
            files = root / "data/manifests/files.jsonl"
            files.write_text(json.dumps({"file_id": "bad", "raw_relative_path": "../outside", "sha256": "x"}) + "\n")
            manifest = {"corpus_version": "v1", "corpus_sha256": "x", "accepted_chunk_count": 0,
                        "corpus_input_sha256": hashlib.sha256(b"").hexdigest(),
                        "documents_sha256": hashlib.sha256(b"").hexdigest(),
                        "files_manifest_sha256": hashlib.sha256(files.read_bytes()).hexdigest()}
            (root / "data/manifests/corpus_manifest.json").write_text(json.dumps(manifest))
            (root / "data/processed/embeddinggemma2/v1/manifest.json").write_text(json.dumps({
                "vector_count": 0, "model_id": "x", "corpus_version": "v1", "corpus_sha256": "x",
                "source_chunk_count": 0}))
            (root / "models/local_qwen35_manifest.json").write_text('{"api_alias":"x","model_id":"x"}')
            service = LegalService(root, runner=StubRunner())
            with self.assertRaises(ValueError):
                service.source("bad")
            files.write_text(json.dumps({"file_id": "bad", "raw_relative_path": "data/raw/a.pdf", "sha256": "x"}) + "\n")
            (root / "data/raw/a.pdf").write_bytes(b"changed")
            manifest["files_manifest_sha256"] = hashlib.sha256(files.read_bytes()).hexdigest()
            (root / "data/manifests/corpus_manifest.json").write_text(json.dumps(manifest))
            service = LegalService(root, runner=StubRunner())
            with self.assertRaisesRegex(RuntimeError, "Hash"):
                service.source("bad")
            files.write_text(files.read_text() + "tamper")
            with self.assertRaisesRegex(RuntimeError, "Hash dữ liệu"):
                LegalService(root, runner=StubRunner())

    def test_benchmark_and_contract(self):
        runner = StubRunner()
        service = LegalService(ROOT, runner=runner)
        run_id = service.benchmarks()["runs"][0]["run_id"]
        self.assertEqual(len(service.benchmark(run_id)["answers"]), 50)
        with self.assertRaises(KeyError):
            service.benchmark("../secret")
        audit = service.audit_contract("Điều 1. Đặt cọc\nNội dung A\nĐiều 2. Thanh toán\nNội dung B")
        self.assertEqual(len(audit["findings"]), 2)
        self.assertEqual(len(runner.questions), 2)
        with self.assertRaises(ValueError):
            service.audit_contract("Điều 1. " + "x" * 12000)
        self.assertEqual(len(runner.questions), 2)

    def test_contract_heading_is_not_a_statutory_filter(self):
        runner = StubRunner()
        service = LegalService(ROOT, runner=runner)
        original = ("\nĐiều 1. Đặt cọc\nBên A tham chiếu Khoản 2 Điều 45 "
                    "Luật Đất đai 31/2024/QH15 để đối chiếu.\n")
        progress = []
        audit = service.audit_contract(original, on_progress=progress.append)
        self.assertEqual(audit["findings"][0]["original_text"], original)
        self.assertEqual(progress, ["Đang đối chiếu phần 1/1..."])
        self.assertIn("Đặt cọc", runner.questions[0])
        self.assertIn("Bên A tham chiếu", runner.questions[0])
        self.assertNotIn("Điều 1.", runner.questions[0])
        filters = parse_filters(runner.questions[0])
        self.assertEqual(filters["article_numbers"], ["45"])
        self.assertEqual(filters["clause"], "2")

    def test_runner_argv_progress_and_safe_error(self):
        class Process:
            def __init__(self, code):
                self.code = code
                self.stderr = io.StringIO("SECRET traceback\nĐã tìm 3 đoạn nguồn. Đang kiểm tra nguồn...\n")

            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

            def wait(self):
                return self.code

        def popen(command, **kwargs):
            self.assertEqual(command[:3], [sys.executable, "-m", "scripts.answer_legal_question"])
            self.assertEqual(command[-2:], ["--", "Điều 1?"])
            kwargs["stdout"].write('{"status":"needs_human_review","model":"legal-qwen35-4b-q4"}')
            return Process(0)

        progress = []
        with patch("subprocess.Popen", popen):
            result = LocalQwenRunner(ROOT).answer("Điều 1?", on_progress=progress.append)
        self.assertEqual(result["status"], "needs_human_review")
        self.assertEqual(progress, ["Đã tìm 3 đoạn nguồn. Đang kiểm tra nguồn..."])
        with patch("subprocess.Popen", lambda *args, **kwargs: Process(1)):
            with self.assertRaises(RuntimeError) as error:
                LocalQwenRunner(ROOT).answer("Điều 1?")
        self.assertNotIn("SECRET", str(error.exception))

    def test_real_subprocess_retrieval_only_exact_clause(self):
        # No generation request; the local retriever may still load its encoder.
        result = LocalQwenRunner(ROOT).answer("Khoản 1 Điều 5 Luật Đất đai 31/2024/QH15 quy định gì?",
                                              generate=False)
        self.assertEqual(result["corpus_version"], self.service.manifest["corpus_version"])
        self.assertEqual(result["status"], "answerable")
        self.assertEqual(result["generation_requests"], 0)
        self.assertIsNone(result.get("model"))
        self.assertTrue(result.get("evidence"))


if __name__ == "__main__":
    unittest.main()
