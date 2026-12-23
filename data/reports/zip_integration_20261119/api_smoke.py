"""Finite local API proof; one real generation request, no remote services."""
import hashlib
import json
import time
import urllib.request
from pathlib import Path

BASE = 'http://127.0.0.1:8765'
OUT = Path('data/reports/zip_integration_20261119')

def api(path, payload=None):
    data = json.dumps(payload, ensure_ascii=False).encode() if payload is not None else None
    request = urllib.request.Request(BASE + path, data=data, headers={'Content-Type': 'application/json'})
    with urllib.request.urlopen(request, timeout=15) as response:
        return json.load(response)

def job(path, payload, name):
    submitted = api(path, payload)
    started = time.monotonic()
    while time.monotonic() - started < 900:
        row = api('/api/v1/jobs/' + submitted['job_id'])
        if row['state'] in {'done', 'failed'}:
            (OUT / (name + '.json')).write_text(json.dumps(row, ensure_ascii=False, indent=2) + '\n')
            assert row['state'] == 'done', row
            return row['result']
        time.sleep(.3)
    raise AssertionError('job exceeded finite smoke limit')

health = api('/api/v1/health')
assert (health['chunk_count'], health['vector_count']) == (6405, 6415)
docs = api('/api/v1/documents')['documents']
assert len(docs) == 13 and sum(d['chunk_count'] for d in docs) == 6405
article = api('/api/v1/chunks?document_id=land_law_2024&article=45')
clause = api('/api/v1/chunks?document_id=land_law_2024&article=45&clause=2')
assert article['total'] == 9 and clause['total'] == 1
file_id = clause['chunks'][0]['source_spans'][0]['file_id']
with urllib.request.urlopen(BASE + '/api/v1/sources/' + file_id, timeout=15) as response:
    pdf = response.read()
assert pdf.startswith(b'%PDF-')
manifest = {r['file_id']: r for r in map(json.loads, Path('data/manifests/files.jsonl').read_text().splitlines())}
assert hashlib.sha256(pdf).hexdigest() == manifest[file_id]['sha256']
runs = api('/api/v1/benchmarks')['runs']
benchmark = api('/api/v1/benchmarks/' + runs[0]['run_id'])
assert len(benchmark['answers']) == 50
whole = job('/api/v1/qa', {'question': 'Giải thích toàn bộ Điều 45 Luật Đất đai 31/2024/QH15.', 'generate': False}, 'api_article_retrieval')
assert whole['generation_requests'] == 0 and len(whole['evidence']) == 1
assert whole['evidence'][0]['chunk_type'] == 'article_parent' and len(whole['evidence'][0]['article_members']) == 9
temporal = job('/api/v1/qa', {'question': 'Hiện nay khoản 1 Điều 5 Luật Đất đai 31/2024/QH15 còn hiệu lực không?', 'generate': True}, 'api_temporal_gate')
assert temporal['status'] == 'temporal_verification_required' and temporal['generation_requests'] == 0
contract_text = 'Điều 1. Điều kiện dự án\nKhoản 2 Điều 45 Luật Đất đai 31/2024/QH15 quy định điều kiện chuyển nhượng đất có hạ tầng kỹ thuật trong dự án bất động sản.'
contract = job('/api/v1/audit-contract', {'contract_text': contract_text, 'title': 'Kiểm chứng nguồn, không phải hợp đồng thực', 'generate': False}, 'api_contract_retrieval')
assert len(contract['findings']) == 1 and contract['findings'][0]['original_text'] == contract_text
finding = contract['findings'][0]['result']
assert finding['generation_requests'] == 0 and len(finding['evidence']) == 1 and finding['evidence'][0]['article'] == '45'
question = 'Theo khoản 2 Điều 45 Luật Đất đai 31/2024/QH15, chủ đầu tư chuyển nhượng quyền sử dụng đất đã có hạ tầng kỹ thuật trong dự án bất động sản phải đáp ứng thêm điều kiện của những luật nào?'
native = job('/api/v1/qa', {'question': question, 'generate': True}, 'api_native_answer')
assert native['status'] == 'needs_human_review', native.get('reason')
assert native['generation_requests'] == 1 and native['evidence'][0]['clause'] == '2'
assert 'nhà ở' in native['review_draft'].casefold() and 'kinh doanh bất động sản' in native['review_draft'].casefold()
proof = {'health': health, 'documents': len(docs), 'article_children': article['total'], 'clause_chunks': clause['total'],
         'pdf_sha256': hashlib.sha256(pdf).hexdigest(), 'benchmark_answers': len(benchmark['answers']),
         'article_parent_members': len(whole['evidence'][0]['article_members']), 'temporal_requests': temporal['generation_requests'],
         'contract_requests': finding['generation_requests'], 'native_status': native['status'],
         'native_requests': native['generation_requests'], 'native_elapsed': native['elapsed_seconds'], 'native_usage': native.get('usage'),
         'remote_calls': 0, 'new_benchmark_run': False}
(OUT / 'api_smoke_summary.json').write_text(json.dumps(proof, ensure_ascii=False, indent=2) + '\n')
print(json.dumps(proof, ensure_ascii=False))
