"""Measure the current native JSON route with the archived synthetic two-source prompt."""

import json
from pathlib import Path

from src.generation.qwen38_client import count_input_tokens, generate, request_body


messages = json.loads(Path("data/reports/clause_schema_smoke_20261112_request.json").read_text())["messages"]
quotes = {"S2": ["nội dung thứ nhất"], "S3": ["nội dung thứ hai"]}
options = {"output_tokens": 256, "source_quotes": quotes, "detailed": True, "claim_count": 2}
body = request_body(messages, **options)
assert "grammar" in body and "json_schema" not in body and "response_format" not in body
count = count_input_tokens(messages, **options)
assert count + 256 + 64 <= 8192
result = generate(messages, **options)
claims = json.loads(result["answer"])["claims"]
valid = len(claims) == 2 and all(
    claim["text"].startswith(f"Khoản {index}:")
    and len(claim["sources"]) == 1
    and claim["sources"][0]["citation_id"] == code
    and claim["sources"][0]["quote"] in quotes[code]
    for index, (claim, code) in enumerate(zip(claims, quotes), 1))
print(json.dumps({"valid": valid, "input_tokens": count, "output_token_budget": 256,
                  "request_body": body, "result": result}, ensure_ascii=False, indent=2))
