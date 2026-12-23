#!/usr/bin/env python3
"""Serve the source-audited legal workspace locally without extra dependencies."""

import argparse
import json
import mimetypes
import threading
import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, quote, unquote, urlsplit

from src.services.legal_service import LegalService


WEB_ROOT = Path(__file__).resolve().parents[1] / "src" / "web"
STATIC_FILES = {"/": "index.html", "/app.js": "app.js", "/styles.css": "styles.css", "/theme.css": "theme.css", "/favicon.svg": "favicon.svg", "/logo.svg": "logo.svg"}


def validate_payload(kind, payload):
    if not isinstance(payload, dict):
        raise ValueError("invalid_payload")
    fields = {"question", "generate", "as_of_date"} if kind == "qa" else {"contract_text", "title", "generate"}
    if set(payload) - fields:
        raise ValueError("unknown_fields")
    text_key, maximum = ("question", 12000) if kind == "qa" else ("contract_text", 24000)
    text = payload.get(text_key)
    if not isinstance(text, str) or not 5 <= len(text.strip()) <= maximum:
        raise ValueError("invalid_text")
    clean = {text_key: text.strip(), "generate": payload.get("generate", kind == "qa")}
    if type(clean["generate"]) is not bool:
        raise ValueError("invalid_generate")
    if kind == "qa":
        when = payload.get("as_of_date")
        if when is not None:
            if not isinstance(when, str) or date.fromisoformat(when).isoformat() != when:
                raise ValueError("invalid_date")
        clean["as_of_date"] = when
    else:
        title = payload.get("title", "")
        if not isinstance(title, str) or len(title) > 200:
            raise ValueError("invalid_title")
        clean["title"] = title.strip()
    return clean


class JobProgress:
    """Only a job's own HTTP task can be interrupted by its stop button."""

    def __init__(self, row, lock):
        self.row = row
        self.lock = lock
        self.task = None
        self.cancelled = False

    def __call__(self, message):
        if isinstance(message, str):
            with self.lock:
                messages = self.row["progress"]
                messages.append(message[:500])
                del messages[:-50]

    def preview(self, evidence, groups):
        with self.lock:
            self.row["preview"] = {"evidence": evidence, "groups": groups}

    def bind_generation(self, task):
        with self.lock:
            self.task = task if not self.cancelled else None
            self.row["cancellable"] = self.task is not None
            return not self.cancelled

    def cancel_locked(self):
        if self.cancelled:
            return
        self.cancelled = True
        if self.task is not None:
            self.task.get_loop().call_soon_threadsafe(self.task.cancel)


class Jobs:
    """One pipeline at a time keeps encoder/model memory use bounded."""

    def __init__(self, service, *, max_pending=4, history=32):
        self.service = service
        self.max_pending = max_pending
        self.history = history
        self.lock = threading.Lock()
        self.records = {}
        self.active = {}
        self.executor = ThreadPoolExecutor(max_workers=1, thread_name_prefix="legal-job")

    def submit(self, kind, payload):
        with self.lock:
            if sum(row["state"] in {"queued", "running"} for row in self.records.values()) >= self.max_pending:
                raise OverflowError("queue_full")
            finished = [key for key, row in self.records.items() if row["state"] in {"done", "failed", "cancelled"}]
            while len(self.records) >= self.history and finished:
                del self.records[finished.pop(0)]
            job_id = uuid.uuid4().hex
            row = {"job_id": job_id, "state": "queued", "progress": []}
            self.records[job_id] = row
            self.active[job_id] = JobProgress(row, self.lock)
        self.executor.submit(self._run, job_id, kind, payload)
        return {"job_id": job_id, "state": "queued"}

    def get(self, job_id, include_preview=True):
        with self.lock:
            row = self.records.get(job_id)
            if row and not include_preview:
                row = {key: value for key, value in row.items() if key != "preview"}
            return json.loads(json.dumps(row, ensure_ascii=False)) if row else None

    def cancel(self, job_id):
        with self.lock:
            progress = self.active.get(job_id)
            if progress:
                progress.cancel_locked()
                if progress.row["state"] == "queued":
                    progress.row["state"] = "cancelled"
                    del self.active[job_id]
            return job_id in self.records

    def _run(self, job_id, kind, payload):
        with self.lock:
            progress = self.active.get(job_id)
            if progress is None:
                return
            self.records[job_id]["state"] = "running"
        try:
            method = self.service.answer if kind == "qa" else self.service.audit_contract
            result = method(**payload, on_progress=progress)
            outcome = dict(state="done", result=result)
        except Exception:
            # Provider stderr and rejected raw answers belong in private pipeline logs.
            outcome = dict(state="failed", error="processing_failed")
        with self.lock:
            del self.active[job_id]
            row = self.records[job_id]
            row.pop("preview", None)
            row.pop("cancellable", None)
            row.update(outcome)

    def close(self):
        with self.lock:
            for progress in self.active.values():
                progress.cancel_locked()
        self.executor.shutdown(wait=True, cancel_futures=True)


class LegalServer(ThreadingHTTPServer):
    daemon_threads = True

    def __init__(self, address, service):
        self.service = service
        self.jobs = Jobs(service)
        super().__init__(address, LegalHandler)

    def server_close(self):
        super().server_close()
        self.jobs.close()
        if hasattr(self.service, "close"):
            self.service.close()


class LegalHandler(BaseHTTPRequestHandler):
    server_version = "LegalWorkspace/1.0"

    def setup(self):
        super().setup()
        self.connection.settimeout(15)

    def _local_request(self):
        authority = self.headers.get("Host", "")
        try:
            host = urlsplit("http://" + authority)
            if (host.hostname not in {"localhost", "127.0.0.1", "::1"}
                    or host.port != self.server.server_port or host.username or host.password
                    or host.path or host.query or host.fragment):
                return False
            origin = self.headers.get("Origin")
            if origin and origin != "http://" + authority:
                return False
        except ValueError:
            return False
        return True

    def _headers(self, status, content_type, size):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(size))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Content-Security-Policy", "default-src 'self'; script-src 'self'; style-src 'self'; "
                         "connect-src 'self'; object-src 'self'; base-uri 'none'; frame-ancestors 'none'")

    def _json(self, status, payload):
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self._headers(status, "application/json; charset=utf-8", len(data))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if not self._local_request():
            self._json(403, {"error": "local_origin_required"})
            return
        url = urlsplit(self.path)
        path = unquote(url.path)
        query = parse_qs(url.query, keep_blank_values=True)
        try:
            if path in STATIC_FILES:
                target = WEB_ROOT / STATIC_FILES[path]
                data = target.read_bytes()
                mime = mimetypes.guess_type(target.name)[0] or "application/octet-stream"
                self._headers(200, mime + "; charset=utf-8", len(data))
                self.end_headers()
                self.wfile.write(data)
            elif path == "/api/v1/health":
                self._json(200, self.server.service.health())
            elif path == "/api/v1/documents":
                self._json(200, self.server.service.documents())
            elif path == "/api/v1/chunks":
                if set(query) - {"document_id", "article", "clause", "q", "page", "page_size"}:
                    raise ValueError("unknown_query")
                options = {key: values[0] for key, values in query.items()}
                for key in ("page", "page_size"):
                    if key in options:
                        options[key] = int(options[key])
                self._json(200, self.server.service.chunks(**options))
            elif path == "/api/v1/benchmarks":
                self._json(200, self.server.service.benchmarks())
            elif path.startswith("/api/v1/benchmarks/"):
                self._json(200, self.server.service.benchmark(path.removeprefix("/api/v1/benchmarks/")))
            elif path.startswith("/api/v1/jobs/"):
                job = self.server.jobs.get(path.removeprefix("/api/v1/jobs/"),
                                           include_preview=query.get("preview") != ["0"])
                self._json(200 if job else 404, job or {"error": "not_found"})
            elif path.startswith("/api/v1/sources/"):
                target = self.server.service.source(path.removeprefix("/api/v1/sources/"))
                mime = mimetypes.guess_type(target.name)[0] or "application/octet-stream"
                self._headers(200, mime, target.stat().st_size)
                disposition = "inline" if mime == "application/pdf" else "attachment"
                self.send_header("Content-Disposition", f"{disposition}; filename*=UTF-8''{quote(target.name)}")
                self.end_headers()
                with target.open("rb") as stream:
                    while block := stream.read(65536):
                        self.wfile.write(block)
            else:
                self._json(404, {"error": "not_found"})
        except (KeyError, FileNotFoundError):
            self._json(404, {"error": "not_found"})
        except (ValueError, TypeError):
            self._json(400, {"error": "invalid_request"})
        except (BrokenPipeError, ConnectionResetError):
            pass
        except Exception:
            self._json(503, {"error": "workspace_unavailable"})

    def do_POST(self):
        if not self._local_request():
            self._json(403, {"error": "local_origin_required"})
            return
        path = urlsplit(self.path).path
        cancel = path.startswith("/api/v1/jobs/") and path.endswith("/cancel")
        if not cancel and path not in {"/api/v1/qa", "/api/v1/audit-contract"}:
            self._json(404, {"error": "not_found"})
            return
        if self.headers.get_content_type() != "application/json" or self.headers.get("Transfer-Encoding"):
            self._json(415, {"error": "json_required"})
            return
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 131072:
                self._json(413, {"error": "invalid_body_size"})
                return
            payload = json.loads(self.rfile.read(size))
            if cancel:
                if payload != {}:
                    raise ValueError("invalid_payload")
                job_id = path.removeprefix("/api/v1/jobs/").removesuffix("/cancel")
                if self.server.jobs.cancel(job_id):
                    self._json(202, {"job_id": job_id})
                else:
                    self._json(404, {"error": "not_found"})
                return
            kind = "qa" if path.endswith("/qa") else "contract"
            clean = validate_payload(kind, payload)
            self._json(202, self.server.jobs.submit(kind, clean))
        except (ValueError, TypeError, UnicodeError, RecursionError):
            self._json(400, {"error": "invalid_request"})
        except OverflowError:
            self._json(429, {"error": "queue_full"})

    def log_message(self, format, *args):
        # Avoid putting questions or contract text into HTTP access logs.
        pass


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", choices=["127.0.0.1", "0.0.0.0"], default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    if not 1 <= args.port <= 65535:
        parser.error("port must be between 1 and 65535")
    server = LegalServer((args.host, args.port), LegalService())
    print(f"Kho luật: http://127.0.0.1:{args.port}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
