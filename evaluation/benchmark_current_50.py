"""Measure the current detailed RAG pipeline on the frozen 50-question dataset."""
import argparse
import csv
import json
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from evaluation.benchmark_legal_50 import digest, input_hashes, load_dataset, normalize, rows, validate_prefix
from evaluation.evaluate_legal_answers import latency_summary
from src.generation.legal_answer import load_pages
from src.generation.legal_pipeline import answer_from_retrieval, public_result, write_audit

EXTRA_CODE = ["evaluation/benchmark_current_50.py", "src/generation/detailed_pipeline.py",
              "scripts/answer_legal_question.py", "src/services/legal_service.py", "evaluation/evaluate_legal_answers.py"]


def hashes(dataset):
    return {**input_hashes(dataset), **{p: digest(p) for p in EXTRA_CODE}}


def checkpoint(path, row):
    write_audit(path, row)
    path.with_suffix('.sha256').write_text(digest(path) + '\n')


def checked_rows(path):
    if not path.exists():
        return []
    checksum = path.with_suffix('.sha256')
    if not checksum.exists() or checksum.read_text().strip() != digest(path):
        raise ValueError(f'Checkpoint checksum mismatch: {path.name}')
    return rows(path)


def progress(directory, **data):
    target = directory / 'progress.json'
    temporary = target.with_suffix('.tmp')
    temporary.write_text(json.dumps({'updated_at_utc': datetime.now(timezone.utc).isoformat(), **data},
                                    ensure_ascii=False, indent=2) + '\n')
    temporary.replace(target)


def verify(directory, dataset):
    manifest = json.loads((directory / 'run_manifest.json').read_text())
    if manifest['input_hashes'] != hashes(dataset):
        raise ValueError('Dataset, corpus, model or code changed; start a new run')
    return manifest


def retrieve(questions, directory, dataset, resume):
    from src.retrieval.legal_retriever import LegalRetriever
    if directory.exists():
        if not resume:
            raise ValueError('Output exists; use new directory or --resume')
        verify(directory, dataset)
    else:
        directory.mkdir(parents=True)
        manifest = {'started_at_utc': datetime.now(timezone.utc).isoformat(), 'dataset': str(dataset),
                    'benchmark_role': 'development_diagnostic_not_untouched_TEST',
                    'pipeline': 'current_CLI_detailed_without_answer_cache', 'configuration': 'B',
                    'retrieval': 'fresh_search_for_answer_no_count_cap', 'query_vector_cache': False,
                    'answer_cache': False, 'detailed': True, 'allow_broad_questions': True,
                    'gold_used_for_gate_or_prompt': False, 'input_hashes': hashes(dataset),
                    'runtime': json.loads(Path('models/local_qwen35_manifest.json').read_text()),
                    'timing_scope': 'retrieval and generation staged; not concurrent web request latency'}
        (directory / 'run_manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n')
    path = directory / 'retrieval.jsonl'
    completed = checked_rows(path)
    validate_prefix(completed, questions)
    if len(completed) == 50:
        return
    retriever = LegalRetriever(query_cache_dir=None)
    for index, question in enumerate(questions[len(completed):], len(completed) + 1):
        progress(directory, stage='retrieve', question_id=question['question_id'], index=index, finished=index-1)
        started = time.monotonic()
        found = retriever.search_for_answer(question['question'], configuration='B', as_of_date=question.get('as_of_date'))
        checkpoint(path, {'question_id': question['question_id'], 'retrieval_wall_seconds': time.monotonic()-started,
                          'retrieval': found})
        print(f"retrieval {index}/50 {question['question_id']}: {found['status']}", flush=True)
    verify(directory, dataset)
    progress(directory, stage='retrieval_complete', finished=50)


def validate_generation(completed, attempts, questions):
    validate_prefix(completed, questions)
    done = {row['question_id'] for row in completed}
    orphan = {row['question_id'] for row in attempts} - done
    if orphan:
        raise ValueError(f'Unfinished model attempts need inspection before retry: {sorted(orphan)}')
    counts = Counter(row['question_id'] for row in attempts)
    if any(counts[row['question_id']] != row['generation_requests'] for row in completed):
        raise ValueError('Attempt ledger differs from completed request counts')


def generate(questions, directory, dataset, resume):
    verify(directory, dataset)
    retrieval = checked_rows(directory / 'retrieval.jsonl')
    validate_prefix(retrieval, questions)
    if len(retrieval) != 50:
        raise ValueError('Retrieve all 50 before generation')
    path, attempt_path = directory / 'answers.jsonl', directory / 'request_attempts.jsonl'
    completed, attempts = checked_rows(path), checked_rows(attempt_path)
    if (completed or attempts) and not resume:
        raise ValueError('Generation exists; use --resume')
    validate_generation(completed, attempts, questions)
    pages = load_pages()
    for index in range(len(completed), 50):
        question, found = questions[index], retrieval[index]
        progress(directory, stage='generate', question_id=question['question_id'], index=index+1, finished=index)
        print(f"start {index+1}/50 {question['question_id']}", flush=True)
        def before(attempt):
            checkpoint(attempt_path, attempt)
            progress(directory, stage='generate', question_id=question['question_id'], index=index+1,
                     finished=index, request=attempt.get('request_id'), batch_index=attempt.get('batch_index'),
                     batch_count=attempt.get('batch_count'))
        answer = answer_from_retrieval(question['question'], found['retrieval'], pages, live=True,
                                       detailed=True, allow_broad_questions=True, answer_cache_dir=None,
                                       question_id=question['question_id'], before_generate=before)
        answer['retrieval_wall_seconds'] = found['retrieval_wall_seconds']
        answer['staged_total_seconds'] = found['retrieval_wall_seconds'] + answer['elapsed_seconds']['answer_pipeline']
        checkpoint(path, public_result(answer))
        if '_diagnostics' in answer:
            checkpoint(directory / 'generation_debug.jsonl', {'question_id': question['question_id'],
                                                             'diagnostics': answer['_diagnostics']})
        print(f"generation {index+1}/50 {question['question_id']}: {answer['status']} ({answer['generation_requests']} request)", flush=True)
    verify(directory, dataset)
    progress(directory, stage='generation_complete', finished=50)


def child_ids(row):
    metadata = row.get('metadata', row)
    return set(metadata.get('child_chunk_ids') or [row['chunk_id']])


def score(question, found, answer):
    positive = question['expected_status'] == 'answerable'
    groups = [set(group) for group in question['gold_evidence_groups']]
    selected = set().union(*(child_ids(row) for row in found['retrieval']['results']))
    evidence = {row['citation_id']: child_ids(row) for row in answer['evidence']}
    cited = set().union(*(evidence.get(code, set()) for code in answer.get('citation_check', {}).get('used_citations', [])))
    coverage = lambda ids: sum(bool(group & ids) for group in groups) / len(groups) if groups else None
    gold = set(question['gold_chunk_ids'])
    served = answer.get('review_draft', '') if answer['status'] == 'needs_human_review' else '\n'.join(
        row['text'] for row in answer.get('review_parts', []) if answer['status'] == 'partial_review')
    text = ' ' + normalize(served) + ' '
    phrases = question.get('required_phrases', [])
    phrase = sum(' '+normalize(p)+' ' in text for p in phrases) / len(phrases) if phrases else None
    structural = answer['status'] == 'needs_human_review' and answer.get('citation_check', {}).get('status') == 'needs_human_review'
    behavior = structural if positive else answer['gate_status'] == question['expected_status'] and answer['generation_requests'] == 0
    automatic = (30*(coverage(selected) or 0) + 30*(phrase or 0) + 20*(coverage(cited) or 0) + 20*structural
                 if positive else 100*behavior)
    return {'question_id': question['question_id'], 'category': question['category'], 'question': question['question'],
            'gold_answer': question['gold_answer'], 'expected_status': question['expected_status'],
            'actual_gate': answer['gate_status'], 'actual_status': answer['status'],
            'selected_gold_recall': len(gold & selected)/len(gold) if gold else None,
            'selected_gold_group_coverage': coverage(selected),
            'cited_gold_source_group_coverage_proxy': coverage(cited), 'required_phrase_coverage_proxy': phrase,
            'citation_structure_pass': int(structural), 'expected_behavior_pass': int(behavior),
            'automatic_score_100': round(automatic, 2), 'model_answer': served, 'reason': answer.get('reason'),
            'model_requests': answer['generation_requests'], 'input_tokens': answer.get('usage', {}).get('prompt_tokens', answer.get('input_tokens')),
            'output_tokens': answer.get('usage', {}).get('completion_tokens'),
            'retrieval_seconds': round(found['retrieval_wall_seconds'],4),
            'generation_seconds': round(answer['elapsed_seconds'].get('generation_request_total',
                                                                       answer['elapsed_seconds'].get('generation',0)),4),
            'staged_total_seconds': round(answer['staged_total_seconds'],4),
            'gold_chunk_ids': ';'.join(question['gold_chunk_ids']),
            'gold_citations': json.dumps(question['gold_citations'],ensure_ascii=False),
            'human_content_score_0_4': '', 'reviewer_decision': '', 'reviewer_note': ''}


def report(questions, directory, dataset):
    verify(directory, dataset)
    retrieval, answers = checked_rows(directory/'retrieval.jsonl'), checked_rows(directory/'answers.jsonl')
    validate_prefix(retrieval, questions)
    if len(retrieval)!=50 or len(answers)!=50:
        raise ValueError('Report needs 50 retrieval and 50 answer records')
    validate_generation(answers, checked_rows(directory/'request_attempts.jsonl'), questions)
    scored = [score(q,r,a) for q,r,a in zip(questions,retrieval,answers)]
    positive=[r for r in scored if r['expected_status']=='answerable'];negative=[r for r in scored if r['expected_status']!='answerable']
    summary={'status':'DEVELOPMENT_CURRENT_PIPELINE_NOT_LEGAL_ACCEPTANCE','questions':50,
             'answerable_questions':len(positive),'negative_questions':len(negative),
             'model_requests':sum(a['generation_requests'] for a in answers),
             'answer_status_counts':dict(Counter(a['status'] for a in answers)),
             'selected_gold_recall_mean':sum(r['selected_gold_recall'] for r in positive)/len(positive),
             'all_selected_gold_groups':sum(r['selected_gold_group_coverage']==1 for r in positive),
             'served_structural_drafts':sum(r['citation_structure_pass'] for r in positive),
             'negative_behavior_pass':sum(r['expected_behavior_pass'] for r in negative),
             'mean_automatic_score_positive':sum(r['automatic_score_100'] for r in positive)/len(positive),
             'mean_automatic_score_all':sum(r['automatic_score_100'] for r in scored)/50,
             'usage':{k:sum(a.get('usage',{}).get(k,0) for a in answers) for k in ['prompt_tokens','completion_tokens','total_tokens']},
             'latency_seconds':{k:latency_summary(v) for k,v in {
                 'fresh_retrieval':[r['retrieval_seconds'] for r in scored],
                 'generation':[r['generation_seconds'] for r in scored if r['model_requests']>0],
                 'staged_total':[r['staged_total_seconds'] for r in scored]}.items()},
             'generation_latency_definition':'generation_request_total wall time including failed attempts; fallback to generation if absent',
             'answer_cache':False,'gold_used_for_gate_or_prompt':False,'human_reviewed':0,
             'semantic_quality':'needs_independent_source_review','legal_validity':'unverified'}
    with (directory/'scores_50.csv').open('w',newline='',encoding='utf-8-sig') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(scored[0]));writer.writeheader();writer.writerows(scored)
    lines=['# Benchmark 50 câu — pipeline hiện tại','',
           'Chạy lại bộ 50 câu cố định trên detailed CLI, truy xuất không giới hạn số chunk và không dùng cache đáp án. Không đưa gold vào prompt/cổng.',
           'Đây là benchmark phát triển theo nguồn, chưa phải nghiệm thu pháp lý. Bộ câu hỏi giữ nguyên ngày được hỏi trong dữ liệu, không đổi thành hôm nay.','',
           f"- Hoàn tất: 50/50. Requests model: {summary['model_requests']}.",
           f"- Bản nháp qua cấu trúc: {summary['served_structural_drafts']}/{len(positive)} câu có đáp án.",
           f"- Khớp nhãn chặn lịch sử và 0 request: {summary['negative_behavior_pass']}/{len(negative)}.",
           f"- Tìm đủ mọi nhóm gold đã chọn: {summary['all_selected_gold_groups']}/{len(positive)}.",
           f"- Điểm proxy trung bình nhóm có đáp án: {summary['mean_automatic_score_positive']:.2f}/100.",'',
           'Điểm proxy: 30 bao phủ nhóm nguồn đã chọn + 30 cụm từ bắt buộc + 20 nhóm nguồn gold được dẫn + 20 cấu trúc. Nhóm cần chặn chấm riêng. Parent được ánh xạ child ID; dẫn parent không chứng minh đã diễn giải mọi khoản.',
           'Nhãn needs_clarification trong gold giữ tiêu chí lịch sử. Chính sách mới có thể trả lời theo giả định; điểm lịch sử 0 ở các câu này không tự chứng minh lỗi. Đánh giá chính sách hiện tại cần xem riêng nguồn, nhãn giả định và hành vi thực tế.',
           'Thời gian staged là tổng hai giai đoạn, không phải độ trễ web đồng thời. Không so trực tiếp điểm/tốc độ này với benchmark cũ Top-5/384 token. Không gọi dịch vụ trả phí; chưa có điểm nội dung do người duyệt.','',
           'Mở `scores_50.csv` để xem câu hỏi, đáp án tham chiếu, đáp án được phục vụ, nguồn, thời gian/token/điểm và các cột duyệt trống. `answers.jsonl` là kết quả public; raw lỗi chỉ nằm trong `generation_debug.jsonl`.','',
           '| ID | Câu hỏi | Gate / kết quả | Điểm proxy /100 | Tổng staged (s) |','|---|---|---|---:|---:|']
    for r in scored:
        lines.append(f"| {r['question_id']} | {r['question'].replace('|','/')} | {r['actual_gate']} / {r['actual_status']} | {r['automatic_score_100']} | {r['staged_total_seconds']} |")
    (directory/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
    (directory/'scores_50.md').write_text('\n'.join(lines)+'\n')
    (directory/'benchmark_report.md').write_text('\n'.join(lines)+'\n')
    progress(directory,stage='complete',finished=50,model_requests=summary['model_requests'])
    print(json.dumps(summary,ensure_ascii=False,indent=2))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dataset',type=Path,default=Path('evaluation/legal_benchmark_50.jsonl'))
    parser.add_argument('--output-dir',type=Path,required=True)
    parser.add_argument('--stage',choices=['retrieve','generate','report'],required=True)
    parser.add_argument('--resume',action='store_true')
    args=parser.parse_args();questions=load_dataset(args.dataset)
    if args.stage=='retrieve':retrieve(questions,args.output_dir,args.dataset,args.resume)
    elif args.stage=='generate':generate(questions,args.output_dir,args.dataset,args.resume)
    else:report(questions,args.output_dir,args.dataset)

if __name__=='__main__':main()
