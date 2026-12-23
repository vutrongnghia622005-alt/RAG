"""Small native-decoder probe; synthetic text, no legal conclusions."""

import json

from src.generation.qwen38_client import QwenClientError, count_input_tokens, generate


quotes = {"S2": ["nội dung thứ nhất"], "S3": ["nội dung thứ hai"]}
sections = [{"citation_id": "S2", "header": "Khoản 1:"},
            {"citation_id": "S3", "header": "Khoản 2:"}]
messages = [
    {"role": "system", "content": 'Chỉ trả JSON {"claims":[{"text":"...","sources":'
     '[{"citation_id":"S2","quote":"..."}]}]}. Đây là kiểm thử định dạng bằng dữ liệu giả. '
     'Trả đúng hai claims, theo thứ tự Khoản 1: [S2] rồi Khoản 2: [S3]. '
     'Mỗi text gồm nhãn Khoản và một câu ngắn. Mỗi claim chỉ dẫn đúng nguồn tương ứng, '
     'quote đúng bốn từ được cung cấp.'},
    {"role": "user", "content": '[S2] nội dung thứ nhất\n[S3] nội dung thứ hai'},
]
options = {"output_tokens": 256, "source_quotes": quotes, "detailed": True,
           "required_sections": sections}
try:
    count = count_input_tokens(messages, **options)
    assert count + 256 + 64 <= 4096
    result = generate(messages, **options)
    claims = json.loads(result["answer"])["claims"]
    valid = len(claims) == 2 and all(
        claim["text"].startswith(section["header"] + " ")
        and len(claim["sources"]) == 1
        and claim["sources"][0]["citation_id"] == section["citation_id"]
        and claim["sources"][0]["quote"] in quotes[section["citation_id"]]
        for claim, section in zip(claims, sections))
    print(json.dumps({"valid": valid, "input_tokens": count, "output_tokens": 256,
                      "result": result}, ensure_ascii=False, indent=2))
except (QwenClientError, ValueError, KeyError, AssertionError) as error:
    print(json.dumps({"valid": False, "error": getattr(error, "code", str(error))}, ensure_ascii=False))
