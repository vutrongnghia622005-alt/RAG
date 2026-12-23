"""Correct report-only latency from immutable answers, retaining original reports."""
import csv
import hashlib
import json
import shutil
import sys
from pathlib import Path

root=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(root))
from evaluation.evaluate_legal_answers import latency_summary

def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()

def reconcile(directory):
    answers_path=directory/'answers.jsonl'
    assert sha(answers_path)==(directory/'answers.sha256').read_text().strip()
    answers=[json.loads(line) for line in answers_path.read_text().splitlines()]
    with (directory/'scores_50.csv').open(encoding='utf-8-sig',newline='') as stream:
        scores=list(csv.DictReader(stream))
    assert len(answers)==len(scores)==50
    assert [r['question_id'] for r in scores]==[r['question_id'] for r in answers]
    backup=directory/'report_original'
    backup.mkdir(exist_ok=False)
    names=['scores_50.csv','summary.json','scores_50.md','benchmark_report.md']
    originals={name:sha(directory/name) for name in names}
    for name in names:shutil.copyfile(directory/name,backup/name)
    differences=[]
    for row,answer in zip(scores,answers):
        elapsed=answer['elapsed_seconds']
        wall=elapsed.get('generation_request_total',elapsed.get('generation',0))
        corrected=round(wall,4)
        if float(row['generation_seconds'])!=corrected:
            differences.append({'question_id':row['question_id'],'original':float(row['generation_seconds']),
                                'corrected':corrected,'status':answer['status']})
        row['generation_seconds']=corrected
    with (directory/'scores_50.csv').open('w',encoding='utf-8-sig',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(scores[0]));writer.writeheader();writer.writerows(scores)
    summary=json.loads((directory/'summary.json').read_text())
    values=[float(r['generation_seconds']) for r,a in zip(scores,answers) if a['generation_requests']>0]
    summary['latency_seconds']['generation']=latency_summary(values)
    summary['generation_latency_definition']='generation_request_total wall time, including failed attempts and client health/validation; fallback to generation only if absent'
    summary['reporting_errata']='Corrected post-report from immutable answers; original report files retained in report_original; no answer/score/model tuning'
    summary['instrumentation_v1_orphan_requests_excluded']=1
    (directory/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
    note=('\n## Lưu ý kiểm chứng thời gian\n\n'
          'Cột generation_seconds và phân vị generation được đối chiếu lại từ generation_request_total, '
          'gồm cả lượt thất bại và thời gian kiểm kết nối/xử lý phía client. Báo cáo ban đầu chỉ lấy generation '
          'nên bỏ sót thời gian của câu bị cắt đầu ra. Bản gốc được giữ trong report_original; '
          'không sửa đáp án, nguồn, điểm hoặc logic model. Xem timing_correction.json.\n\n'
          'Lượt v1 lỗi công cụ ghi log có một request đã hoàn tất nhưng mất bản ghi đáp án; '
          'lượt đó được giữ riêng và không tính trong 50 câu v2. Không gọi lại request mồ côi trong cùng checkpoint.\n')
    for name in ['scores_50.md','benchmark_report.md']:
        p=directory/name;p.write_text(p.read_text()+note)
    proof={'reason':'Include failed generation request wall time, e.g. truncated outputs',
           'answers_sha256_unchanged':sha(answers_path),'original_report_sha256':originals,
           'corrected_report_sha256':{name:sha(directory/name) for name in names},
           'differences':differences,'generation_latency':summary['latency_seconds']['generation'],
           'answers_source_gate_scores_unchanged':True,'inference_requests_from_correction':0}
    (directory/'timing_correction.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'corrected_rows':len(differences),'generation_latency':proof['generation_latency']}))

if __name__=='__main__':reconcile(Path(sys.argv[1]))
