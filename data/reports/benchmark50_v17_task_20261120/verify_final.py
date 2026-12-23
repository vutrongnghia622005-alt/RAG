"""Offline final artifact audit; no inference and no product modifications."""
import collections,csv,hashlib,json,re,socket,unicodedata
from pathlib import Path
from unittest.mock import patch
from src.generation import detailed_pipeline as dp
from src.generation.legal_answer import build_evidence,evidence_gate,load_pages
B=Path('data/reports/benchmark50_v17_task_20261120');P=B/'final_snapshot'
def load(name):return [json.loads(x) for x in (P/name).read_text().splitlines()]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
A=load('answers.jsonl');R=load('retrieval.jsonl');D=load('generation_debug.jsonl');L=load('request_attempts.jsonl')
Q=[json.loads(l) for l in Path('evaluation/legal_benchmark_50.jsonl').read_text().splitlines()]
assert len(A)==len(R)==len(Q)==50 and len(D)==45 and len(L)==48
assert [r['question_id'] for r in A]==[r['question_id'] for r in R]==[r['question_id'] for r in Q]==[f'benchmark50_{i:03}' for i in range(1,51)]
assert {d['question_id'] for d in D}=={a['question_id'] for a in A if a['generation_requests']}
assert len({(r['question_id'],r['request_id']) for r in L})==48
ledger={(r['question_id'],r['request_id']):r for r in L};private={d['question_id']:d for d in D}
for name in ['answers','retrieval','generation_debug','request_attempts']:assert sha(P/(name+'.jsonl')) in (P/(name+'.sha256')).read_text()
prefix=Path(B/'prefix30_snapshot');assert A[:30]==[json.loads(l) for l in (prefix/'answers.prefix30.jsonl').read_text().splitlines()]
assert D[:30]==[json.loads(l) for l in (prefix/'generation_debug.prefix30.jsonl').read_text().splitlines()]
manifest=json.loads((P/'run_manifest.json').read_text())
for path,value in manifest['input_hashes'].items():assert sha(path)==value,path
freeze=json.loads((B/'freeze_hashes.json').read_text())
for path,value in freeze.items():assert sha(path)==value,path
legacy=json.loads(Path('data/reports/current_benchmark_task_20261119/verification_hashes.json').read_text())
legacy={p:v for p,v in legacy['files'].items() if p.startswith(('data/reports/legal_benchmark_50_20261119_current_v1/','data/reports/legal_benchmark_50_20261119_current_v2/'))}
for path,value in legacy.items():assert sha(path)==value,path
pages=load_pages();usage=collections.Counter();finishes=collections.Counter();cached=cache_requests=contexts=claims=refs=0
for a,r in zip(A,R):
    qid=a['question_id'];assert a['question']==Q[int(qid[-3:])-1]['question']
    e=build_evidence(r['retrieval'],pages,question=a['question'],max_results=None)
    assert e['evidence']==a['evidence'] and not e['rejected'],qid
    assert evidence_gate(e,allow_broad_questions=True)==a['gate_status'],qid
    assert a['answer_cache']=='disabled'
    if not a['generation_requests']:
        assert qid not in private and not any(k[0]==qid for k in ledger) and not a.get('usage');continue
    saved=a['batches'];counts={b['context_sha256']:b['input_tokens'] for b in saved}
    def counter(messages,**kw):return counts[dp._digest(messages)]
    with patch.object(socket,'create_connection',side_effect=AssertionError('Endpoint forbidden')),patch.object(dp,'count_input_tokens',side_effect=AssertionError('Endpoint count forbidden')):
        batches,groups=dp.plan_batches(a['question'],e,context_limit=8192,counter=counter)
    rebuilt=dp._public_plan(batches);assert len(rebuilt)==len(saved)==a['generation_requests']
    for b,s in zip(rebuilt,saved):
        for k in b:
            if k!='status':assert b[k]==s[k],(qid,k)
    contract={'policy':dp.POLICY,'batches':rebuilt,'groups':groups,'synthesis_instruction':dp.SYNTHESIS_INSTRUCTION,'sources':[{'chunk_id':x['chunk_id'],'text_sha256':dp._digest(x['text'])} for x in e['evidence']]}
    sections=dp._required_sections(a['question'],e)
    if sections:contract['required_sections']=sections
    if e.get('conditional_context'):contract['conditional_context']=e['conditional_context']
    assert dp._digest(contract)==a['context_sha256'],qid
    ds=private[qid]['diagnostics'];responses=[d for d in ds if d.get('raw_payload')]
    assert len(responses)==len(batches)
    caseusage=collections.Counter();checks=[]
    for index,(batch,d) in enumerate(zip(batches,responses),1):
        c=batch['context'];key=(qid,f'batch_{index}');assert d['request_id']==key[1];att=ledger[key]
        for k in ['context_sha256','response_schema_sha256','response_grammar_sha256','source_mapping_sha256','claim_count']:assert c[k]==att[k],(key,k)
        contexts+=1;raw=d['raw_payload'];u={k:raw['usage'][k] for k in ['prompt_tokens','completion_tokens','total_tokens']};caseusage.update(u)
        assert u['prompt_tokens']==c['input_tokens'];f=raw['choices'][0]['finish_reason'];finishes[f]+=1
        cp=raw['usage'].get('prompt_tokens_details',{}).get('cached_tokens',0);cached+=cp;cache_requests+=bool(cp)
        if f=='length':assert d['error']=='response_incomplete' and a['status']=='retrieval_only' and not a.get('claims');continue
        assert f=='stop' and d['raw_answer']==raw['choices'][0]['message']['content']
        check=dp._checked(d['raw_answer'],e,groups if len(batches)==1 else (),pieces=batch['pieces'],source_anchors=c['source_anchors'] or None)
        assert check['status']=='needs_human_review',qid;checks.append(check)
        for claim in check['claims']:
            claims+=1
            for s in claim['sources']:assert s['quote'] in next(v['text'] for v in e['evidence'] if v['citation_id']==s['citation_id']);refs+=1
        if e.get('conditional_context'):
            assert len(batch['pieces'])==1
            bs=[s for s in sections if s['citation_id']==batch['pieces'][0]['citation_id']]
            assert dp._section_format_valid(check,bs,[]),qid
            assert c['messages'][1]['content'].find(a['question'])<0 or a['question']==dp._conditional_question(a['question'],batch['pieces'][0]['source'])
    assert dict(caseusage)==a['usage'];usage.update(caseusage)
    if a['status']=='needs_human_review':
        final=checks[0]
        if e.get('conditional_context'):
            assembled,anchors=dp._assemble_sections(checks,sections)
            final=dp._checked(assembled,e,source_anchors=anchors)
        assert final['claims']==a['claims'],qid
    elif a['status']=='partial_review':
        assert len(checks)==1 and a['review_parts'][0]['claims']==checks[0]['claims'] and not a.get('review_draft')
    else:assert a['status']=='retrieval_only'
assert sum(a['generation_requests'] for a in A)==contexts==48
# Independent reimplementation of the fixed historical score, without invoking runner.score.
with (P/'scores_50.csv').open(encoding='utf-8-sig',newline='') as f:csvrows=list(csv.DictReader(f))
def norm(s):return ' '.join(re.findall(r'\w+',unicodedata.normalize('NFC',s).casefold()))
def ids(row):return set(row.get('metadata',row).get('child_chunk_ids') or [row['chunk_id']])
metrics=[]
for q,r,a,row in zip(Q,R,A,csvrows):
    assert q['question_id']==row['question_id'];positive=q['expected_status']=='answerable';groups=list(map(set,q['gold_evidence_groups']))
    selected=set().union(*(ids(x) for x in r['retrieval']['results']));em={x['citation_id']:ids(x) for x in a['evidence']}
    cited=set().union(*(em.get(c,set()) for c in a.get('citation_check',{}).get('used_citations',[])))
    coverage=lambda v:sum(bool(v&g) for g in groups)/len(groups) if groups else None
    served=a.get('review_draft','') if a['status']=='needs_human_review' else '\n'.join(p['text'] for p in a.get('review_parts',[]) if a['status']=='partial_review')
    phrases=q.get('required_phrases',[]);ph=sum(' '+norm(s)+' ' in ' '+norm(served)+' ' for s in phrases)/len(phrases) if phrases else None
    st=int(a['status']=='needs_human_review' and a.get('citation_check',{}).get('status')=='needs_human_review')
    behavior=st if positive else int(a['gate_status']==q['expected_status'] and a['generation_requests']==0)
    auto=round(30*(coverage(selected) or 0)+30*(ph or 0)+20*(coverage(cited) or 0)+20*st if positive else 100*behavior,2)
    gold=set(q['gold_chunk_ids']);recall=len(gold&selected)/len(gold) if gold else None
    expected={'selected_gold_recall':recall,'selected_gold_group_coverage':coverage(selected),'cited_gold_source_group_coverage_proxy':coverage(cited),'required_phrase_coverage_proxy':ph,'citation_structure_pass':st,'expected_behavior_pass':behavior,'automatic_score_100':auto,'retrieval_seconds':round(r['retrieval_wall_seconds'],4),'generation_seconds':round(a['elapsed_seconds'].get('generation_request_total',a['elapsed_seconds'].get('generation',0)),4),'staged_total_seconds':round(a['staged_total_seconds'],4),'model_requests':a['generation_requests'],'input_tokens':a.get('usage',{}).get('prompt_tokens',a.get('input_tokens')),'output_tokens':a.get('usage',{}).get('completion_tokens')}
    for k,v in expected.items():assert row[k]=='' if v is None else float(row[k])==v,(q['question_id'],k,row[k],v)
    assert row['model_answer']==served and not any(row[k] for k in ['human_content_score_0_4','reviewer_decision','reviewer_note'])
    metrics.append(expected)
s=json.loads((P/'summary.json').read_text());pos=metrics[:40];neg=metrics[40:]
assert s['mean_automatic_score_positive']==sum(r['automatic_score_100'] for r in pos)/40
assert s['mean_automatic_score_all']==sum(r['automatic_score_100'] for r in metrics)/50
assert s['selected_gold_recall_mean']==sum(r['selected_gold_recall'] for r in pos)/40
assert s['all_selected_gold_groups']==sum(r['selected_gold_group_coverage']==1 for r in pos)
assert s['served_structural_drafts']==sum(r['citation_structure_pass'] for r in pos)
assert s['negative_behavior_pass']==sum(r['expected_behavior_pass'] for r in neg)
assert s['usage']==dict(usage) and s['model_requests']==48 and s['answer_status_counts']==dict(collections.Counter(a['status'] for a in A))
def latency(v):
    v=sorted(v)
    def pct(f):
        x=(len(v)-1)*f;i=int(x);return round(v[i]+(v[min(i+1,len(v)-1)]-v[i])*(x-i),4)
    return {'count':len(v),'p50':pct(.5),'p95':pct(.95)}
for k,values in {'fresh_retrieval':[r['retrieval_seconds'] for r in metrics],'generation':[r['generation_seconds'] for r in metrics if r['model_requests']],'staged_total':[r['staged_total_seconds'] for r in metrics]}.items():assert latency(values)==s['latency_seconds'][k]
policy=json.loads((P/'policy_review.json').read_text());assert policy['conditional_controls_pass_count']==5
for a,pr in zip(A[45:],policy['conditional_cases']):
    assert pr['conditional_controls_pass'] and a['status']=='needs_human_review' and a['answer_scope']=='conditional_sources_only' and a['scope_notice']
    assert a['generation_requests']==len(a['evidence']) and a['assembly']['strategy']=='ordered_model_sections' and not a.get('synthesis')
result={'verdict':'PASS scoped measurement/source-trace controls; not semantic approval','questions':50,'model_cases':45,'requests':48,'finish_reasons':dict(finishes),'statuses':s['answer_status_counts'],'usage':dict(usage),'unknown_usage_requests':0,'timeouts':0,'server_cached_prompt_tokens':cached,'requests_with_server_cached_prompt_tokens':cache_requests,'reconstructed_contexts':contexts,'structurally_checked_claims':claims,'exact_source_quote_references':refs,'all_score_rows_recomputed':50,'summary_metrics_recomputed':True,'latency':s['latency_seconds'],'positive_proxy_mean':s['mean_automatic_score_positive'],'historical_mixed_proxy_mean':s['mean_automatic_score_all'],'conditional_controls_pass':5,'run_input_hashes_matched':len(manifest['input_hashes']),'freeze_hashes_matched':len(freeze),'historical_report_hashes_matched':len(legacy),'prefix30_unchanged':True,'counter':'Saved input counts keyed by reconstructed message digest; no endpoint calls. Counts independently compared to saved raw prompt usage.'}
(B/'final_verification.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
