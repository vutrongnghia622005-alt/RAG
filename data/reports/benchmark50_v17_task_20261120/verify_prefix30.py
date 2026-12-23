"""Read-only, endpoint-free audit of captured awake-v2 prefix."""
import collections
import hashlib
import json
import socket
from pathlib import Path
from unittest.mock import patch
from src.generation.legal_answer import build_evidence, evidence_gate, load_pages
from src.generation import detailed_pipeline as dp

BASE = Path('data/reports/benchmark50_v17_task_20261120')
P = BASE / 'prefix30_snapshot'
def rows(name):
    return [json.loads(x) for x in (P/name).read_text().splitlines()]
A=rows('answers.prefix30.jsonl'); D=rows('generation_debug.prefix30.jsonl'); L=rows('request_attempts.prefix30.jsonl')
R={r['question_id']:r['retrieval'] for r in rows('retrieval.jsonl')}
assert [a['question_id'] for a in A] == [f'benchmark50_{i:03}' for i in range(1,31)]
assert [d['question_id'] for d in D] == [a['question_id'] for a in A]
assert len(L)==30 and len({(r['question_id'],r['request_id']) for r in L})==30
ledger={(r['question_id'],r['request_id']):r for r in L}
private={d['question_id']:d for d in D}
pages=load_pages(); usage=collections.Counter(); finish=collections.Counter(); cites=claims=cached_prompt_tokens=cached_prompt_requests=0
for a in A:
    qid=a['question_id']
    e=build_evidence(R[qid],pages,question=a['question'],max_results=None)
    assert e['evidence']==a['evidence'] and not e['rejected'] and evidence_gate(e,allow_broad_questions=True)=='answerable',qid
    saved=a['batches']; assert len(saved)==1
    def counter(*args,**kwargs):return saved[0]['input_tokens']
    with patch.object(socket,'create_connection',side_effect=AssertionError('Endpoint forbidden')), patch.object(dp,'count_input_tokens',side_effect=AssertionError('Endpoint counter forbidden')):
        batches,groups=dp.plan_batches(a['question'],e,context_limit=8192,counter=counter)
    rebuilt=dp._public_plan(batches); b=rebuilt[0]; c=batches[0]['context']; att=ledger[(qid,'batch_1')]
    for key in b:
        if key!='status':assert b[key]==saved[0][key],(qid,key)
    for key in ['context_sha256','response_schema_sha256','response_grammar_sha256','source_mapping_sha256','claim_count']:
        assert att[key]==c[key],(qid,key)
    assert att['output_tokens']==c['output_tokens'] and att['requested_output_tokens']==c['requested_output_tokens']
    contract={'policy':dp.POLICY,'batches':rebuilt,'groups':groups,'synthesis_instruction':dp.SYNTHESIS_INSTRUCTION,'sources':[{'chunk_id':r['chunk_id'],'text_sha256':dp._digest(r['text'])} for r in e['evidence']]}
    sections=dp._required_sections(a['question'],e)
    if sections:contract['required_sections']=sections
    assert dp._digest(contract)==a['context_sha256'],qid
    ds=private[qid]['diagnostics'];assert len(ds)==1
    d=ds[0];raw=d['raw_payload'];assert raw and d['request_id']=='batch_1'
    raw_usage={k:raw['usage'][k] for k in ['prompt_tokens','completion_tokens','total_tokens']}
    assert raw_usage==a['usage'] and raw_usage['prompt_tokens']==c['input_tokens'],qid
    usage.update(raw_usage);f=raw['choices'][0]['finish_reason'];finish[f]+=1
    cached=raw['usage'].get('prompt_tokens_details',{}).get('cached_tokens',0)
    cached_prompt_tokens+=cached; cached_prompt_requests+=bool(cached)
    assert a['generation_requests']==1 and a['answer_cache']=='disabled'
    if f=='length':
        assert d['error']=='response_incomplete' and a['status']=='retrieval_only' and not a.get('claims')
        assert raw_usage['completion_tokens']==1024
    else:
        assert f=='stop' and a['status']=='needs_human_review'
        assert d['raw_answer']==raw['choices'][0]['message']['content']
        check=dp._checked(d['raw_answer'],e,groups,pieces=batches[0]['pieces'],source_anchors=c['source_anchors'] or None)
        assert check['status']=='needs_human_review' and check['claims']==a['claims'],qid
        for claim in a['claims']:
            claims+=1
            for s in claim['sources']:
                assert s['quote'] in next(x['text'] for x in e['evidence'] if x['citation_id']==s['citation_id']);cites+=1
manifest=json.loads((P/'run_manifest.json').read_text());hashes=manifest['input_hashes']
for path,sha in hashes.items():assert hashlib.sha256(Path(path).read_bytes()).hexdigest()==sha,path
result={'scope':'First30 only; technical trace/citation checks are not semantic completeness acceptance','questions':30,'attempts':30,'statuses':dict(collections.Counter(a['status'] for a in A)),'raw_finish_reasons':dict(finish),'usage':dict(usage),'unknown_usage_requests':0,'timeouts':0,'server_cached_prompt_tokens':cached_prompt_tokens,'requests_with_server_cached_prompt_tokens':cached_prompt_requests,'validated_claims':claims,'exact_source_quote_references':cites,'reconstructed_context_schema_grammar_source_contracts':30,'live_manifest_input_hashes_matched':len(hashes),'length_failures':[a['question_id'] for a in A if a['status']=='retrieval_only'],'counter':'Saved actual input counts injected; no tokenizer endpoint or inference. Count consistency checked against raw usage.'}
(BASE/'prefix30_verification.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
