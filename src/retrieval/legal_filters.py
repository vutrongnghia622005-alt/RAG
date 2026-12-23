"""Parse explicit legal references without inferring legal validity."""

import re
from datetime import date


DOCUMENT_NUMBER = re.compile(r"(?<!\d)(\d{1,3}\s*/\s*20\d{2}\s*/\s*(?:QH\d{2}|NĐ\s*[-–]\s*CP))(?!\w)", re.I)
SHORT_DECREE = re.compile(r"\bnghị\s+định\s+(?:số\s+)?(\d{1,3})\s*/\s*(20\d{2})(?!\s*/)", re.I)
ARTICLE = re.compile(r"\bđiều\s+(\d+[a-z]?)\b", re.I)
CLAUSE = re.compile(r"\bkhoản\s+(\d+)\b", re.I)
DATE = re.compile(r"\b(\d{1,2})[/-](\d{1,2})[/-](20\d{2})\b")
CURRENT = re.compile(r"\b(?:hiện nay|hiện hành|bây giờ|đang có hiệu lực|còn hiệu lực\s+(?:hay\s+)?(?:không|chưa))\b", re.I)
ALIASES = (
    (re.compile(r"\bluật đất đai\b", re.I), "land_law_2024", "31/2024/QH15"),
    (re.compile(r"\bluật nhà ở\b", re.I), "housing_law_2023", "27/2023/QH15"),
    (re.compile(r"\bluật kinh doanh bất động sản\b", re.I), "real_estate_law_2023", "29/2023/QH15"),
    (re.compile(r"\bbộ luật dân sự\b", re.I), "civil_code_2015", "91/2015/QH13"),
)


def document_number(value):
    return re.sub(r"\s+", "", value).replace("–", "-").upper() if value else None


def parse_filters(question, *, as_of_date=None, document_id=None, version_id=None):
    if not isinstance(question, str) or not question.strip():
        raise ValueError("Câu hỏi không được rỗng")
    numbers = list(dict.fromkeys(document_number(value) for value in DOCUMENT_NUMBER.findall(question)))
    numbers.extend(number for number in (f"{part}/{year}/NĐ-CP" for part, year in SHORT_DECREE.findall(question))
                   if number not in numbers)
    articles = list(dict.fromkeys(value.lower() for value in ARTICLE.findall(question)))
    named = [(doc_id, number) for pattern, doc_id, number in ALIASES if pattern.search(question)]
    kind = ("decree" if re.search(r"\bnghị\s+định\b", question, re.I) else
            "resolution" if re.search(r"\bnghị\s+quyết\b", question, re.I) else
            "code" if re.search(r"\bbộ\s+luật\b", question, re.I) else
            "law" if re.search(r"\bluật\b", question, re.I) else None)
    amendment_target = (numbers == ["43/2024/QH15"] and named
                        and all(doc_id in {"land_law_2024", "housing_law_2023", "real_estate_law_2023"}
                                for doc_id, _ in named))
    if numbers and any(number not in numbers for _, number in named) and not amendment_target:
        return {"status": "needs_clarification", "reason": "Tên văn bản mâu thuẫn với số văn bản"}
    if document_id and named and document_id not in {doc_id for doc_id, _ in named}:
        return {"status": "needs_clarification", "reason": "Tên văn bản mâu thuẫn với document_id"}
    if articles and not numbers and not document_id and not named:
        return {"status": "needs_clarification", "reason": "Cần nêu số hoặc ID văn bản khi hỏi Điều cụ thể"}
    clause = CLAUSE.search(question)
    if clause and not articles:
        return {"status": "needs_clarification", "reason": "Cần nêu Điều khi hỏi Khoản cụ thể"}
    dates = DATE.findall(question)
    if len(set(dates)) > 1:
        return {"status": "needs_clarification", "reason": "Câu hỏi chứa nhiều thời điểm khác nhau"}
    if as_of_date and dates:
        found = date(int(dates[0][2]), int(dates[0][1]), int(dates[0][0])).isoformat()
        if found != as_of_date:
            return {"status": "needs_clarification", "reason": "Ngày trong câu hỏi khác as_of_date"}
    if not as_of_date and dates:
        as_of_date = date(int(dates[0][2]), int(dates[0][1]), int(dates[0][0])).isoformat()
    if as_of_date:
        date.fromisoformat(as_of_date)
    if CURRENT.search(question):
        today = date.today().isoformat()
        if as_of_date and as_of_date != today:
            return {"status": "needs_clarification", "reason": "'Hiện nay' mâu thuẫn ngày cụ thể"}
        as_of_date = today
    return {"status": "ok", "document_numbers": numbers, "document_id": document_id,
            "named_document_ids": [doc_id for doc_id, _ in named] if not numbers else [],
            "document_kind": kind if not numbers and not named else None,
            "version_id": version_id, "article_numbers": articles,
            "clause": clause.group(1) if clause and len(articles) == 1 else None,
            "as_of_date": as_of_date}


def filter_indices(metadata, documents, filters):
    if filters["status"] != "ok":
        return [], {"status": filters["status"], "reason": filters["reason"]}
    allowed, rejected = [], {}
    for index, row in enumerate(metadata):
        doc = documents[row["document_id"]]
        reason = None
        if filters["document_id"] and row["document_id"] != filters["document_id"]:
            reason = "document_id_mismatch"
        elif filters["named_document_ids"] and row["document_id"] not in filters["named_document_ids"]:
            reason = "document_name_mismatch"
        elif filters["document_numbers"] and document_number(doc.get("document_number")) not in filters["document_numbers"]:
            reason = "document_number_mismatch"
        elif filters["document_kind"] == "decree" and "/NĐ-CP" not in (doc.get("document_number") or ""):
            reason = "document_type_mismatch"
        elif filters["document_kind"] == "resolution" and not row["document_id"].startswith("resolution_"):
            reason = "document_type_mismatch"
        elif filters["document_kind"] == "code" and row["document_id"] != "civil_code_2015":
            reason = "document_type_mismatch"
        elif filters["document_kind"] == "law" and ("/NĐ-CP" in (doc.get("document_number") or "")
                                                     or row["document_id"].startswith("resolution_")
                                                     or row["document_id"] == "civil_code_2015"):
            reason = "document_type_mismatch"
        elif filters["version_id"] and row["version_id"] != filters["version_id"]:
            reason = "version_id_mismatch"
        elif filters["article_numbers"] and str(row.get("article_number") or "").lower() not in filters["article_numbers"]:
            reason = "article_number_mismatch"
        elif filters["clause"] and row.get("clause") not in (filters["clause"], None):
            reason = "clause_mismatch"
        elif filters["as_of_date"] and (row.get("article_legal_status") != "verified_in_force"
                                            or not row.get("article_effective_from")):
            reason = "article_legal_status_unverified"
        elif filters["as_of_date"] and filters["as_of_date"] < row["article_effective_from"]:
            reason = "before_article_effective_date"
        elif filters["as_of_date"] and row.get("article_effective_to") and filters["as_of_date"] >= row["article_effective_to"]:
            reason = "after_article_effective_date"
        if reason:
            rejected[reason] = rejected.get(reason, 0) + 1
        else:
            allowed.append(index)
    if filters["as_of_date"] and rejected.get("article_legal_status_unverified"):
        return [], {"status": "temporal_verification_required", "reason": "Hiệu lực cấp điều/khoản chưa được xác minh",
                    "rejected": rejected, "as_of_date": filters["as_of_date"]}
    return allowed, {"status": "ok" if allowed else "no_candidates", "rejected": rejected,
                     "as_of_date": filters["as_of_date"]}
