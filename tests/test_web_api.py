"""Local API must preserve job isolation, source boundaries and safe failures."""

import http.client
import json
import threading
import time
import unittest

from scripts.serve_legal import Jobs, LegalServer


class ServiceFixture:
    def __init__(self):
        self.calls = []

    def health(self):
        return {"chunk_count": 6405, "provider": {"mode": "local", "model": "fixture"}}

    def documents(self):
        return {"documents": []}

    def chunks(self, **options):
        if options.get("page", 1) < 1:
            raise ValueError("invalid_page")
        return {"chunks": [], "total": 0, **options}

    def benchmarks(self):
        return {"runs": []}

    def benchmark(self, name):
        raise KeyError(name)

    def source(self, file_id):
        raise KeyError(file_id)

    def answer(self, question, *, generate, as_of_date, on_progress):
        self.calls.append((question, generate, as_of_date))
        on_progress("Đang kiểm tra nguồn...")
        if question == "error please":
            raise RuntimeError("private provider credential or raw rejected draft")
        return {"status": "answerable", "evidence": [], "generation_requests": 0}

    def audit_contract(self, **options):
        return {"findings": [], "needs_human_review": True}


class WebAPITests(unittest.TestCase):
    def setUp(self):
        self.service = ServiceFixture()
        self.server = LegalServer(("127.0.0.1", 0), self.service)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.addCleanup(self.close)

    def close(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=2)

    def request(self, method, path, payload=None, headers=None):
        client = http.client.HTTPConnection("127.0.0.1", self.server.server_port, timeout=5)
        data = json.dumps(payload) if payload is not None else None
        base = {"Content-Type": "application/json"} if payload is not None else {}
        client.request(method, path, body=data, headers={**base, **(headers or {})})
        response = client.getresponse()
        body = response.read()
        result = (response.status, dict(response.getheaders()), body)
        client.close()
        return result

    def finish(self, job_id):
        for _ in range(100):
            status, _, body = self.request("GET", "/api/v1/jobs/" + job_id)
            self.assertEqual(status, 200)
            row = json.loads(body)
            if row["state"] in {"done", "failed"}:
                return row
            time.sleep(0.01)
        self.fail("job did not finish")

    def test_job_uses_validated_question_and_explicit_retrieval_only(self):
        status, _, body = self.request("POST", "/api/v1/qa", {
            "question": "  Khoản 2 Điều 45?  ", "generate": False, "as_of_date": None})
        self.assertEqual(status, 202)
        job = self.finish(json.loads(body)["job_id"])
        self.assertEqual(job["state"], "done")
        self.assertEqual(job["result"]["generation_requests"], 0)
        self.assertEqual(self.service.calls, [("Khoản 2 Điều 45?", False, None)])
        self.assertEqual(job["progress"], ["Đang kiểm tra nguồn..."])

    def test_failed_job_never_exposes_exception_or_fabricated_model_output(self):
        _, _, body = self.request("POST", "/api/v1/qa", {"question": "error please"})
        job = self.finish(json.loads(body)["job_id"])
        self.assertEqual(job["state"], "failed")
        self.assertEqual(job["error"], "processing_failed")
        self.assertNotIn("result", job)
        self.assertNotIn("credential", json.dumps(job))
        self.assertNotIn("model", job)

    def test_cross_origin_and_rebinding_hosts_are_rejected(self):
        for headers in ({"Origin": "https://attacker.invalid"}, {"Host": "attacker.invalid:8765"}):
            with self.subTest(headers=headers):
                status, _, _ = self.request("POST", "/api/v1/qa", {"question": "Question?"}, headers)
                self.assertEqual(status, 403)
        self.assertEqual(self.service.calls, [])

    def test_cancel_checks_origin_body_and_job_id(self):
        _, _, data = self.request("POST", "/api/v1/qa", {"question": "Khoản 2 Điều 45?"})
        path = "/api/v1/jobs/" + json.loads(data)["job_id"] + "/cancel"
        self.assertEqual(self.request("POST", path, {}, {"Origin": "https://attacker.invalid"})[0], 403)
        self.assertEqual(self.request("POST", path, {"job_id": "other"})[0], 400)
        self.assertEqual(self.request("POST", "/api/v1/jobs/unknown/cancel", {})[0], 404)
        self.assertEqual(self.request("POST", path, {})[0], 202)

    def test_bad_input_cannot_queue_or_select_arbitrary_provider(self):
        cases = [{"question": "x"}, {"question": "question", "generate": "true"},
                 {"question": "question", "as_of_date": "not-a-date"},
                 {"question": "question", "provider": "remote"}, ["question"]]
        for payload in cases:
            with self.subTest(payload=payload):
                self.assertEqual(self.request("POST", "/api/v1/qa", payload)[0], 400)
        self.assertEqual(self.service.calls, [])

    def test_static_allowlist_and_source_whitelist_block_local_file_reads(self):
        for path in ("/.env", "/../md/AGENTS.md", "/api/v1/sources/..%2F..%2F.env"):
            with self.subTest(path=path):
                self.assertEqual(self.request("GET", path)[0], 404)
        status, headers, _ = self.request("GET", "/api/v1/health")
        self.assertEqual(status, 200)
        self.assertIn("script-src 'self'", headers["Content-Security-Policy"])
        self.assertEqual(headers["X-Content-Type-Options"], "nosniff")

    def test_query_values_are_parsed_and_bad_pages_rejected(self):
        status, _, data = self.request("GET", "/api/v1/chunks?document_id=land_law_2024&article=45&page=2")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(data)["page"], 2)
        self.assertEqual(self.request("GET", "/api/v1/chunks?page=-1")[0], 400)
        self.assertEqual(self.request("GET", "/api/v1/chunks?path=.env")[0], 400)


class SerializedJobsTests(unittest.TestCase):
    def test_one_pipeline_runs_at_a_time_and_queue_is_bounded(self):
        entered, release, second_entered = threading.Event(), threading.Event(), threading.Event()
        active = []

        class WaitingService:
            def answer(self, **options):
                active.append(options["question"])
                entered.set()
                if options["question"] == "second":
                    second_entered.set()
                release.wait(5)
                return {"generation_requests": 0}

        jobs = Jobs(WaitingService(), max_pending=2)
        try:
            first = jobs.submit("qa", {"question": "first"})
            self.assertTrue(entered.wait(2))
            second = jobs.submit("qa", {"question": "second"})
            with self.assertRaises(OverflowError):
                jobs.submit("qa", {"question": "third"})
            self.assertEqual(active, ["first"])
            self.assertEqual(jobs.get(second["job_id"])["state"], "queued")
            snapshot = jobs.get(first["job_id"])
            snapshot["progress"].append("tampered")
            self.assertEqual(jobs.get(first["job_id"])["progress"], [])
            release.set()
            self.assertTrue(second_entered.wait(2))
        finally:
            release.set()
            jobs.close()
        self.assertEqual(active, ["first", "second"])


if __name__ == "__main__":
    unittest.main()
