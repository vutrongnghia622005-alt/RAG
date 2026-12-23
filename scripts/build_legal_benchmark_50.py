#!/usr/bin/env python3
"""Build 50 fixed development questions grounded in the accepted source corpus.

These labels describe the source text. They do not assert current legal validity
and remain drafts until a human reviewer accepts the source and answer mapping.
"""

import csv
import hashlib
import json
import re
from pathlib import Path

from src.retrieval.legal_filters import parse_filters


CORPUS = "legal_f64d025715f6b133"
DOCUMENTS = {
    "land_law_2024": "Luật Đất đai 31/2024/QH15",
    "housing_law_2023": "Luật Nhà ở 27/2023/QH15",
    "real_estate_law_2023": "Luật Kinh doanh bất động sản 29/2023/QH15",
    "decree_101_2024": "Nghị định 101/2024/NĐ-CP",
    "decree_96_2024": "Nghị định 96/2024/NĐ-CP",
}

# Every direct question names its legal unit so the benchmark can measure the
# current pipeline without giving the retriever or model an answer label.
DIRECT = [
    ("land_law_2024", "3", "1", "bản đồ địa chính thể hiện những gì, được lập theo đơn vị hành chính nào và do ai xác nhận", ["bản đồ", "đơn vị hành chính", "xác nhận"]),
    ("land_law_2024", "5", "3", "việc sử dụng thuốc bảo vệ thực vật, phân hóa học phải tuân thủ nguyên tắc bảo vệ đất và môi trường nào", ["bảo vệ", "biến đổi khí hậu", "lạm dụng"]),
    ("land_law_2024", "9", "1", "đất đai được chia thành những nhóm nào và dựa trên căn cứ phân loại gì", ["mục đích sử dụng", "nông nghiệp", "chưa sử dụng"]),
    ("land_law_2024", "17", "1", "Nhà nước bảo hộ những quyền và tài sản nào của người sử dụng đất", ["quyền sử dụng đất", "tài sản", "hợp pháp"]),
    ("land_law_2024", "25", "1", "công dân có nghĩa vụ chấp hành pháp luật về đất đai như thế nào", ["chấp hành đúng", "pháp luật về đất đai"]),
    ("land_law_2024", "26", "1", "khi nào người sử dụng đất có quyền được cấp Giấy chứng nhận quyền sử dụng đất và quyền sở hữu tài sản gắn liền với đất", ["Giấy chứng nhận", "đủ điều kiện"]),
    ("land_law_2024", "29", "1", "quyền đối với thửa đất liền kề bao gồm những nhu cầu nào", ["lối đi", "cấp nước", "thông tin liên lạc"]),
    ("land_law_2024", "31", "1", "người sử dụng đất phải tuân thủ yêu cầu gì về mục đích, ranh giới, độ sâu, chiều cao và công trình công cộng", ["đúng mục đích", "ranh giới", "công trình"]),
    ("land_law_2024", "49", "1", "địa giới đơn vị hành chính được lập theo những cấp nào và hồ sơ địa giới thể hiện thông tin gì", ["cấp xã", "cấp tỉnh", "hồ sơ"]),
    ("land_law_2024", "131", "1", "đăng ký đất đai có bắt buộc đối với người sử dụng đất và người được giao đất để quản lý không", ["bắt buộc", "quản lý"]),
    ("land_law_2024", "166", "1", "cơ sở dữ liệu quốc gia về đất đai phải đáp ứng yêu cầu gì về an ninh, an toàn", ["an ninh", "an toàn"]),
    ("land_law_2024", "170", "2", "các Bộ, ngành và cơ quan liên quan phải chia sẻ thông tin đất đai cho cơ quan nào và để làm gì", ["Bộ Tài nguyên và Môi trường", "cập nhật", "cơ sở dữ liệu"]),
    ("housing_law_2023", "3", "1", "hành vi xâm phạm quyền sở hữu nhà ở của tổ chức, cá nhân có thuộc nhóm bị nghiêm cấm không", ["xâm phạm", "quyền sở hữu nhà ở"]),
    ("housing_law_2023", "6", "1", "cá nhân có thể có chỗ ở thông qua những hình thức nào", ["đầu tư xây dựng", "thuê mua", "ở nhờ"]),
    ("housing_law_2023", "8", "1", "những nhóm đối tượng nào được sở hữu nhà ở tại Việt Nam", ["trong nước", "định cư ở nước ngoài", "nước ngoài"]),
    ("housing_law_2023", "9", "1", "quyền sở hữu nhà ở được công nhận bằng cách nào, nhà được ghi nhận phải là loại nào và có ngoại lệ nào đối với tài sản công", ["Giấy chứng nhận", "nhà ở có sẵn", "tài sản công"]),
    ("housing_law_2023", "12", "1", "người trực tiếp đầu tư xây dựng nhà ở xác lập quyền sở hữu vào thời điểm nào", ["hoàn thành", "xây dựng"]),
    ("housing_law_2023", "17", "1", "những tổ chức và cá nhân nước ngoài nào thuộc đối tượng được sở hữu nhà ở tại Việt Nam", ["tổ chức kinh tế", "tổ chức nước ngoài", "nhập cảnh"]),
    ("housing_law_2023", "19", "1", "những đối tượng nước ngoài nêu tại khoản này bị giới hạn số căn hộ và số nhà ở riêng lẻ như thế nào", ["30%", "250", "một phường"]),
    ("housing_law_2023", "21", "1", "tổ chức kinh tế có vốn đầu tư nước ngoài đầu tư xây dựng nhà ở theo dự án tại Việt Nam thực hiện nghĩa vụ chủ sở hữu nhà ở theo điều nào", ["Điều 11"]),
    ("real_estate_law_2023", "4", "1", "việc thỏa thuận hợp đồng kinh doanh bất động sản phải tuân thủ những nguyên tắc nào", ["công khai", "minh bạch", "điều cấm"]),
    ("real_estate_law_2023", "5", "1", "nhà ở có sẵn và nhà ở hình thành trong tương lai có thuộc loại bất động sản được đưa vào kinh doanh không", ["nhà ở có sẵn", "hình thành trong tương lai"]),
    ("real_estate_law_2023", "7", "1", "Nhà nước khuyến khích đầu tư kinh doanh bất động sản phù hợp với mục tiêu và phạm vi nào", ["kinh tế", "từng thời kỳ", "từng địa bàn"]),
    ("real_estate_law_2023", "15", "1", "những nhóm đối tượng nào được mua, thuê, thuê mua nhà ở hoặc công trình để sử dụng, kinh doanh", ["trong nước", "công dân Việt Nam", "vốn đầu tư nước ngoài"]),
    ("real_estate_law_2023", "23", "1", "chủ đầu tư có quyền kinh doanh những sản phẩm hình thành trong tương lai nào và bằng hình thức nào", ["bán", "cho thuê mua", "phần diện tích sàn"]),
    ("real_estate_law_2023", "25", "1", "thanh toán lần đầu và tổng số tiền trước bàn giao nhà hình thành trong tương lai bị giới hạn thế nào, kể cả trường hợp bên bán là tổ chức có vốn đầu tư nước ngoài", ["30%", "70%", "50%"]),
    ("real_estate_law_2023", "27", "1", "việc bàn giao nhà ở hình thành trong tương lai được thực hiện theo lĩnh vực pháp luật nào", ["pháp luật về nhà ở"]),
    ("real_estate_law_2023", "46", "1", "hợp đồng mua bán, thuê, thuê mua nhà ở hoặc công trình xây dựng phải có những nội dung chính nào", ["thanh toán", "bảo hành", "giải quyết tranh chấp"]),
    ("decree_101_2024", "55", "1", "dịch vụ công trực tuyến về đất đai được thực hiện qua những cổng dịch vụ công nào", ["Quốc gia", "Bộ Tài nguyên và Môi trường", "của tỉnh"]),
    ("decree_101_2024", "60", "1", "người yêu cầu cung cấp thông tin đất đai trực tiếp dùng mẫu nào, gửi cho ai và phải sử dụng dữ liệu đúng mục đích ra sao", ["13/ĐK", "cơ quan cung cấp", "đúng mục đích"]),
    ("decree_101_2024", "61", "1", "thông tin đất đai thuộc bí mật nhà nước được xử lý thế nào và khi được giải mật thì quyền tiếp cận ra sao", ["bí mật nhà nước", "giải mật", "tiếp cận"]),
    ("decree_96_2024", "27", "1", "người có nhu cầu cấp chứng chỉ môi giới bất động sản có thể đăng ký thi sát hạch ở phạm vi nào", ["toàn quốc"]),
    ("decree_96_2024", "28", "1", "bài thi kiến thức cơ sở và kiến thức chuyên môn phải đạt số điểm tối thiểu nào để đạt yêu cầu", ["70 điểm", "kiến thức cơ sở", "kiến thức chuyên môn"]),
    ("decree_96_2024", "31", "1", "người dự thi phải đáp ứng điều kiện về kết quả sát hạch và hồ sơ nào để được cấp chứng chỉ", ["Điều 28", "Điều 26"]),
    ("decree_96_2024", "32", "1", "người có chứng chỉ môi giới bất động sản đã hết hạn có được tiếp tục hành nghề không", ["hết hạn", "không được phép", "hành nghề"]),
]

MULTI = [
    ("land_law_2024", [("9", "1"), ("26", "1")], "những nhóm đất nào được phân loại và khi nào người sử dụng đất có quyền được cấp Giấy chứng nhận", ["nông nghiệp", "chưa sử dụng", "đủ điều kiện"]),
    ("housing_law_2023", [("12", "1"), ("19", "1")], "thời điểm xác lập quyền sở hữu khi tự xây dựng nhà ở khác với giới hạn số lượng nhà của đối tượng nước ngoài như thế nào", ["hoàn thành", "30%", "250"]),
    ("real_estate_law_2023", [("25", "1"), ("46", "1")], "giới hạn thanh toán nhà hình thành trong tương lai và các nội dung chính của hợp đồng phải được xác định ra sao", ["30%", "70%", "thanh toán"]),
    ("decree_101_2024", [("55", "1"), ("60", "1")], "dịch vụ trực tuyến về đất đai được thực hiện qua đâu và yêu cầu cung cấp dữ liệu theo hình thức trực tiếp phải làm thế nào", ["Quốc gia", "13/ĐK", "đúng mục đích"]),
    ("decree_96_2024", [("28", "1"), ("32", "1")], "điểm thi tối thiểu của người xin chứng chỉ môi giới và quyền hành nghề sau khi chứng chỉ hết hạn được quy định thế nào", ["70 điểm", "hết hạn", "không được phép"]),
]

TEMPORAL = [
    ("land_law_2024", "29", "1", "quyền đối với thửa đất liền kề có còn áp dụng nguyên vẹn không"),
    ("housing_law_2023", "19", "1", "giới hạn số lượng nhà ở của tổ chức, cá nhân nước ngoài có còn hiệu lực đầy đủ không"),
    ("real_estate_law_2023", "25", "1", "giới hạn thanh toán nhà hình thành trong tương lai có còn nguyên hiệu lực không"),
    ("decree_101_2024", "55", "1", "quy định về các cổng dịch vụ công trực tuyến về đất đai có còn được áp dụng không"),
    ("decree_96_2024", "32", "1", "quy định không tiếp tục hành nghề khi chứng chỉ môi giới hết hạn có còn hiệu lực không"),
]

CLARIFICATION = [
    ("Khoản 1 Điều 9 chia đất đai thành những nhóm nào?", "Cần xác định tên hoặc số văn bản chứa Điều 9 trước khi kết luận nội dung khoản 1.", [("land_law_2024", "9", "1")]),
    ("Khoản 1 về thanh toán nhà ở hình thành trong tương lai áp dụng như thế nào?", "Cần nêu Điều và văn bản chứa khoản 1; nội dung câu hỏi chưa định danh được đơn vị pháp lý.", [("real_estate_law_2023", "25", "1")]),
    ("Khoản 1 Điều 19 giới hạn số lượng nhà ở của người nước ngoài ra sao?", "Cần xác định tên hoặc số văn bản chứa Điều 19; không tự gán câu hỏi cho Luật Nhà ở.", [("housing_law_2023", "19", "1")]),
    ("Theo Điều 12, thời điểm xác lập quyền sở hữu khi tự xây dựng nhà ở là khi nào?", "Cần xác định tên hoặc số văn bản chứa Điều 12; chỉ số Điều và chủ đề chưa đủ để xác định nguồn.", [("housing_law_2023", "12", "1")]),
    ("Theo khoản 1 Điều 9 Luật Đất đai 27/2023/QH15, đất được phân nhóm ra sao?", "Tên Luật Đất đai mâu thuẫn với số 27/2023/QH15 của Luật Nhà ở; cần người hỏi sửa tên hoặc số văn bản.", [("land_law_2024", "9", "1"), ("housing_law_2023", "9", "1")]),
]


def rows(path):
    return [json.loads(line) for line in Path(path).read_text().splitlines()]


def digest(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def clean_quote(text):
    # Remove a trailing gazette running header from the reference answer only;
    # the corpus and all source offsets remain unchanged.
    return re.split(r"\n(?:\d+\s+)?CÔNG BÁO/", text, maxsplit=1)[0].strip()


def main():
    chunks = rows("data/processed/chunks_legal.jsonl")
    by_unit = {(row["document_id"], row["article_number"], row["clause"]): row
               for row in chunks if row.get("clause")}
    pages = {(row["file_id"], row["page_number"]): row for row in rows("data/interim/pages_clean.jsonl")}
    files = {row["file_id"]: row for row in rows("data/manifests/files.jsonl")}
    manifest = json.loads(Path("data/manifests/corpus_manifest.json").read_text())
    assert manifest["corpus_version"] == CORPUS
    verified_files = set()

    def citation(doc, article, clause):
        chunk = by_unit[(doc, article, clause)]
        assert chunk["quality_status"] == "accepted", chunk["chunk_id"]
        rebuilt = []
        source_files = []
        for span in chunk["source_spans"]:
            page = pages[(span["file_id"], span["page_number"])]
            file = files[span["file_id"]]
            assert file["document_id"] == doc and page["document_id"] == doc
            assert Path(file["raw_relative_path"]).is_file()
            if file["file_id"] not in verified_files:
                assert digest(file["raw_relative_path"]) == file["sha256"]
                verified_files.add(file["file_id"])
            assert 0 <= span["clean_char_start"] < span["clean_char_end"] <= len(page["text"])
            rebuilt.append(span.get("joiner_before", "") + page["text"][span["clean_char_start"]:span["clean_char_end"]])
            if not any(row["file_id"] == file["file_id"] for row in source_files):
                source_files.append({key: file[key] for key in ("file_id", "raw_relative_path", "sha256")})
        assert "".join(rebuilt) == chunk["text"], chunk["chunk_id"]
        quote = clean_quote(chunk["text"])
        quote_start = chunk["text"].index(quote)
        return {"chunk_id": chunk["chunk_id"], "document_id": doc,
                "document_number": chunk["document_number"], "article": article, "clause": clause,
                "quote": quote, "quote_char_start": quote_start, "quote_char_end": quote_start + len(quote),
                "chunk_text_sha256": hashlib.sha256(chunk["text"].encode()).hexdigest(),
                "source_spans": chunk["source_spans"], "source_files": source_files}

    built = []

    def add(question, category, status, citations, phrases, *, answer=None, candidates=None):
        assert question not in {row["question"] for row in built}
        ids = [row["chunk_id"] for row in citations]
        default_answer = "\n".join(
            f"Khoản {item['clause']} Điều {item['article']} ({item['document_number']}): "
            + re.sub(r"^\d+\.\s*", "", " ".join(item["quote"].split())) for item in citations)
        built.append({"question_id": f"benchmark50_{len(built) + 1:03d}",
                      "question": question, "category": category, "expected_status": status,
                      "gold_answer": answer or default_answer, "gold_chunk_ids": ids,
                      "gold_evidence_groups": [[cid] for cid in ids], "gold_citations": citations,
                      "required_phrases": phrases, "corpus_version": CORPUS,
                      "corpus_sha256": manifest["corpus_sha256"],
                      "as_of_date": "2026-11-10" if category == "temporal" else None,
                      "gold_review_status": "source_checked_draft", "legal_validity": "unverified",
                      "benchmark_split": "development_diagnostic",
                      "answer_scope": "source_text_only_not_current_law",
                      "candidate_citations": candidates or []})

    for doc, article, clause, topic, phrases in DIRECT:
        add(f"Theo khoản {clause} Điều {article} {DOCUMENTS[doc]}, {topic}?",
            "single_clause", "answerable", [citation(doc, article, clause)], phrases)
    for doc, refs, topic, phrases in MULTI:
        units = " và ".join(f"khoản {clause} Điều {article}" for article, clause in refs)
        add(f"Đối chiếu {units} {DOCUMENTS[doc]}, {topic}?", "multi_evidence", "answerable",
            [citation(doc, article, clause) for article, clause in refs], phrases)
    for doc, article, clause, topic in TEMPORAL:
        question = f"Ngày 10/11/2026, theo khoản {clause} Điều {article} {DOCUMENTS[doc]}, {topic}?"
        add(question, "temporal", "temporal_verification_required", [citation(doc, article, clause)], [],
            answer=f"Chưa đủ bằng chứng để kết luận hiệu lực khoản {clause} Điều {article} {DOCUMENTS[doc]} "
                   "tại ngày 10/11/2026. Corpus mới xác nhận chữ và ranh giới; hiệu lực cấp điều/khoản chưa được xác minh.")
    for question, answer, refs in CLARIFICATION:
        assert parse_filters(question)["status"] == "needs_clarification", question
        add(question, "clarification", "needs_clarification", [], [], answer=answer,
            candidates=[{**citation(doc, article, clause), "role": "illustrative_unresolved_candidate"}
                        for doc, article, clause in refs])

    assert len(built) == 50 and len(DIRECT) == 35 and len(MULTI) == 5 and len(TEMPORAL) == 5
    old_questions = {row["question"] for row in rows("evaluation/gold_questions_reviewed.jsonl")}
    assert not old_questions.intersection(row["question"] for row in built)
    for row in built:
        assert row["question"].endswith("?")
        assert len(row["gold_chunk_ids"]) == len(set(row["gold_chunk_ids"]))
        assert all(item["quote"] in by_unit[(item["document_id"], item["article"], item["clause"])]["text"]
                   for item in row["gold_citations"] + row["candidate_citations"])
        if row["category"] == "single_clause":
            filters = parse_filters(row["question"])
            assert filters["status"] == "ok" and len(filters["article_numbers"]) == 1
        normalized_answer = " ".join(row["gold_answer"].casefold().split())
        assert all(" ".join(phrase.casefold().split()) in normalized_answer for phrase in row["required_phrases"])

    target = Path("evaluation/legal_benchmark_50.jsonl")
    review = Path("data/review/legal_benchmark_50_gold_review.csv")
    if review.exists():
        with review.open(newline="", encoding="utf-8-sig") as stream:
            if any(any(row.get(field, "").strip() for field in ("reviewer_decision", "reviewer_name", "reviewer_note"))
                   for row in csv.DictReader(stream)):
                raise FileExistsError("Gold review contains reviewer input; refusing overwrite")
    target.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in built))
    fields = ["question_id", "question", "category", "expected_status", "gold_answer", "gold_chunk_ids",
              "gold_evidence_groups", "citations_and_source_pages", "candidate_sources_unresolved",
              "required_phrases", "gold_review_status", "reviewer_decision", "reviewer_name", "reviewer_note"]
    with review.open("w", newline="", encoding="utf-8-sig") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        for row in built:
            def display(items):
                result = []
                for item in items:
                    paths = {source["file_id"]: source["raw_relative_path"] for source in item["source_files"]}
                    sources = "; ".join(f"{paths[span['file_id']]} trang {span['page_number']}"
                                        for span in item["source_spans"])
                    result.append(f"{item['document_number']}, Điều {item['article']}, khoản {item['clause']}: {sources}")
                return " | ".join(result)
            writer.writerow({**{key: row[key] for key in fields if key in row and key not in {"gold_chunk_ids", "gold_evidence_groups", "required_phrases"}},
                             "gold_chunk_ids": json.dumps(row["gold_chunk_ids"], ensure_ascii=False),
                             "gold_evidence_groups": json.dumps(row["gold_evidence_groups"], ensure_ascii=False),
                             "citations_and_source_pages": display(row["gold_citations"]),
                             "candidate_sources_unresolved": display(row["candidate_citations"]),
                             "required_phrases": " | ".join(row["required_phrases"]),
                             "reviewer_decision": "", "reviewer_name": "", "reviewer_note": ""})
    print(json.dumps({"questions": len(built), "single_clause": len(DIRECT), "multi_evidence": len(MULTI),
                      "temporal": len(TEMPORAL), "clarification": len(CLARIFICATION),
                      "raw_sources_verified": len(verified_files), "dataset_sha256": digest(target),
                      "dataset": str(target), "review_csv": str(review)}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
