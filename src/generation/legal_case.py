"""Public case facts and follow-up questions, anchored to the user's own text."""

import re


CASE = re.compile(r"\b(?:tình huống|trường hợp của|gia đình (?:tôi|em)|"
                  r"(?:tôi|em|chúng tôi)\s+(?:đã|đang|chưa|có|muốn|mua|bán|thuê|nhận|sử dụng|bị|được|cho|vừa|sở hữu)|"
                  r"(?:nhà|đất|thửa đất|căn hộ)\s+(?:của\s+)?(?:tôi|em|gia đình)|"
                  r"(?:ông|bà|anh|chị)\s+[A-Z]\s+(?:đã|đang|chưa|mua|bán|thuê|nhận)|"
                  r"(?:một người|một cá nhân|một hộ gia đình)\s+(?:đã|đang|chưa|mua|bán|thuê|nhận|bị)|"
                  r"(?:công ty|doanh nghiệp)\s+(?:(?:tôi|chúng tôi)\s+)?(?:đã|đang|chưa|muốn|dự định|chuẩn bị)|"
                  r"(?:bên mua|người mua|bên bán|chủ đầu tư)\s+(?:đã|chưa|đang))\b", re.I)

CASE_SYSTEM = """Đây là câu hỏi áp dụng vào tình huống cụ thể.
Mở đầu bằng nhận định trực tiếp về trường hợp được hỏi, nêu rõ điều kiện của kết luận.
Tách dữ kiện do người hỏi cung cấp khỏi giả định. Dữ kiện chưa nêu phải được coi là chưa biết.
Đối chiếu từng điều kiện luật với dữ kiện tương ứng: điều kiện đã có, chưa đáp ứng hoặc chưa biết.
Nếu có nhiều cách hiểu làm đổi kết luận, trả lời có điều kiện theo từng khả năng có căn cứ.
Ưu tiên các dữ kiện phủ định: chưa thanh toán, chưa bàn giao, không có giấy tờ, không thỏa thuận.
Phân biệt thông tin bổ sung với lời đính chính. Nếu dữ kiện mâu thuẫn chưa rõ, hỏi xác nhận.
Nêu ngoại lệ và nguồn dẫn chiếu còn thiếu; không suy diễn nguồn thiếu thành quy định pháp luật.
Đưa ra việc nên kiểm tra hoặc thực hiện tiếp theo dựa trên căn cứ đã dẫn.
Khi thiếu dữ kiện quyết định, đặt tối đa 3 câu hỏi cụ thể trong case_analysis.follow_up_questions.
Không hỏi tên thật, số định danh, số tài khoản hoặc địa chỉ nhà chi tiết.
Mỗi claim phải có claim_type (rule, application hoặc next_step) và fact_ids.
Claim application phải chỉ rõ ít nhất một fact_id trong case_facts của người hỏi.
Các fact_id chỉ liên kết lời kể của người hỏi; không xác nhận lời kể đã được chứng minh.
Tất cả nhận định về quy định và áp dụng phải có trích dẫn như schema yêu cầu.
Không kết luận chắc chắn khi thiếu dữ kiện hoặc chưa xác minh hiệu lực hiện hành."""


def is_case(question):
    return bool(CASE.search(question))


def case_facts(question):
    # Keep negations, amounts and dates intact. These are verbatim user statements.
    statements = [part.strip() for part in re.split(r"(?<=[.!?;])\s+|\n+", question) if part.strip()]
    return [{"fact_id": f"F{n}", "text": text} for n, text in enumerate(statements, 1)]


def read_case(payload, question):
    """Accept only known fact IDs and a small set of public clarification questions."""
    analysis = payload.get("case_analysis")
    if not isinstance(analysis, dict) or set(analysis) != {"follow_up_questions"}:
        raise ValueError("invalid_case_analysis")
    questions = analysis["follow_up_questions"]
    if (not isinstance(questions, list) or len(questions) > 3
            or any(not isinstance(q, str) or not 1 <= len(q.strip()) <= 400 for q in questions)):
        raise ValueError("invalid_case_questions")
    if any(re.search(r"cccd|cmnd|hộ chiếu|số tài khoản|mã số thuế|địa chỉ nhà|họ và tên|tên thật", q, re.I)
           for q in questions):
        raise ValueError("case_questions_request_private_identifiers")
    facts = case_facts(question)
    ids = {fact["fact_id"] for fact in facts}
    applications = []
    for claim in payload["claims"]:
        if claim.get("claim_type") not in {"rule", "application", "next_step"}:
            raise ValueError("invalid_case_claim_type")
        selected = claim.get("fact_ids")
        if not isinstance(selected, list) or any(not isinstance(code, str) or code not in ids for code in selected):
            raise ValueError("invalid_case_facts")
        if claim["claim_type"] == "application":
            if not selected:
                raise ValueError("application_requires_facts")
            applications.append({"text": claim["text"], "fact_ids": list(dict.fromkeys(selected))})
    if not applications:
        raise ValueError("missing_case_application")
    return {"facts": facts, "applications": applications,
            "follow_up_questions": list(dict.fromkeys(q.strip() for q in questions))}
