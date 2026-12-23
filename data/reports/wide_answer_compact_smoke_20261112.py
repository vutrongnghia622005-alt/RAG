"""Probe the compact whole-article wire with synthetic text and forced ordered headings."""

import json

from src.generation.qwen38_client import count_input_tokens, generate, request_body


headers = ["Khoản 1:", "Khoản 2:"]
messages = [{"role": "system", "content": 'Chỉ trả JSON {"paragraphs":["Khoản 1: ...","Khoản 2: ..."]}. '
             'Mỗi đoạn một câu ngắn, theo đúng thứ tự. Đây là dữ liệu kiểm thử giả.'},
            {"role": "user", "content": 'Khoản 1: nội dung thứ nhất. Khoản 2: nội dung thứ hai.'}]
options = {"output_tokens": 128, "source_quotes": {"S2": ["nội dung thứ nhất"], "S3": ["nội dung thứ hai"]},
           "detailed": True, "claim_count": 2, "ordered_headers": headers}
body = request_body(messages, **options)
count = count_input_tokens(messages, **options)
result = generate(messages, **options)
paragraphs = json.loads(result["answer"])["paragraphs"]
valid = len(paragraphs) == len(headers) and all(
    text.startswith(header + " ") and text[len(header):].strip()
    for text, header in zip(paragraphs, headers))
print(json.dumps({"valid": bool(valid), "input_tokens": count, "request_body": body,
                  "result": result}, ensure_ascii=False, indent=2))
