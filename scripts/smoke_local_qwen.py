#!/usr/bin/env python3
"""Readiness and synthetic API smoke, without legal correctness claims."""

import argparse
import json
import os
import time
from urllib.error import URLError
from urllib.request import Request, urlopen


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--health-only", action="store_true")
    args = parser.parse_args()
    base = os.environ.get("RAG_QWEN_BASE_URL", "http://legal-qwen-local:8080/v1").rstrip("/")
    model = "legal-qwen35-4b-q4"
    ready = False
    for _ in range(60):
        try:
            with urlopen(base.removesuffix("/v1") + "/health", timeout=2) as response:
                health = json.load(response)
            with urlopen(base + "/models", timeout=2) as response:
                models = json.load(response)
            assert any(row["id"] == model for row in models["data"]), "Wrong server model alias"
            ready = True
            break
        except URLError:
            time.sleep(1)
    if not ready:
        raise RuntimeError("Local Qwen did not become ready")
    if args.health_only:
        print(json.dumps({"health": health, "model": model}))
        return
    body = {"model": model, "messages": [
        {"role": "system", "content": "Chỉ dùng đoạn nguồn. Giữ nguyên định dạng ngày, trả lời một câu và dẫn [S1]."},
        {"role": "user", "content": "Hạn nộp bản thử là ngày nào?\n[S1] Hạn nộp bản thử là ngày 15/12/2026."}],
        "temperature": 0, "max_tokens": 64}

    def post(path):
        request = Request(base + path, data=json.dumps(body).encode(),
                          headers={"Content-Type": "application/json"})
        with urlopen(request, timeout=120) as response:
            return json.load(response)

    count = post("/chat/completions/input_tokens")["input_tokens"]
    assert 0 < count <= 3648, count
    started = time.monotonic()
    result = post("/chat/completions")
    choice = result["choices"][0]
    answer = choice["message"]["content"] or ""
    assert result["model"] == model and choice["finish_reason"] == "stop", result
    assert not (choice["message"].get("reasoning_content") or "").strip(), result
    assert "<think>" not in answer and "15/12/2026" in answer and "[S1]" in answer, result
    print(json.dumps({"status": "PASS_SYNTHETIC_ONLY", "health": health, "model": model,
                      "input_tokens": count, "generation_requests": 1,
                      "elapsed_seconds": time.monotonic() - started, "response": result}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
