"""QA fixture probes only: no network, no inference, no product writes."""
import json,os
from unittest.mock import patch
from pathlib import Path
from src.generation.zip_cloud_client import CloudGeneration
from src.generation.qwen38_client import QwenClientError
from src.generation.detailed_pipeline import answer_detailed
from src.generation.legal_answer import load_pages
from src.retrieval.voyage_legal import VoyageLegalRetriever

rows=[]
messages=[{'role':'user','content':'fixture'}]
env={'RAG_ZIP_ALLOW_CLOUD':'1','GEMINI_API_KEY':'fixture','GROQ_API_KEY':'fixture'}
for label,payload in [('groq_choice_nonobject',{'model':'qwen/qwen3.8-27b','choices':[7]}),('groq_choice_string',{'model':'qwen/qwen3.8-27b','choices':['x']})]:
 with patch.dict(os.environ,env),patch('src.generation.zip_cloud_client.post_json',return_value=payload):
  try:CloudGeneration('secondary').generate(messages);out='ACCEPTED'
  except Exception as e:out=type(e).__name__+':'+str(e)
 rows.append({'case':label,'outcome':out})
q='Khoản 2 Điều 45 Luật Đất đai 31/2024/QH15';found=VoyageLegalRetriever().search_for_answer(q);pages=load_pages()
payload={'modelVersion':'gemini-4-hydrogen','candidates':[{'finishReason':'STOP','content':{'parts':[{'text':'{"claims":[]}'}]}}],'usageMetadata':['unexpected']}
with patch.dict(os.environ,env),patch('src.generation.zip_cloud_client.post_json',return_value=payload):
 try:r=answer_detailed(q,found,pages,live=True,backend=CloudGeneration('primary'),allow_broad_questions=True);out=r['status']
 except Exception as e:out=type(e).__name__+':'+str(e)
rows.append({'case':'gemini_nonobject_usage_metadata_pipeline','outcome':out})
Path('data/reports/zip_model_application_20261125/qa_adversarial.json').write_text(json.dumps(rows,indent=2)+'\n');print(json.dumps(rows,indent=2))

# Full vector-passage lineage audit and mocked resume failure (no model).
import collections,copy,tempfile
import numpy as np
from src.retrieval.voyage_legal import VoyageHybrid,build_index,DIMENSIONS,batches
from src.retrieval.hybrid_retriever import HybridRetriever
from evaluation.benchmark_current_50 import checkpoint
old=HybridRetriever();new=VoyageHybrid()
byid=collections.defaultdict(list)
for r in new.metadata:byid[r['chunk_id']].append(r)
expected=[]
for r in old.metadata:
 for left in range(r['embedding_char_start'],r['embedding_char_end'],7000):
  expected.append((r['chunk_id'],left,min(r['embedding_char_end'],left+7000),r['text']))
assert expected==[(r['chunk_id'],r['embedding_char_start'],r['embedding_char_end'],r['text']) for r in new.metadata]
assert len(byid)==6405 and len(new.metadata)==6458 and len(list(batches(new)))==153
small=VoyageHybrid();small.metadata=small.metadata[:3]
v=np.zeros((3,DIMENSIONS),dtype=np.float32);v[:,0]=1
with tempfile.TemporaryDirectory() as temp,patch.dict(os.environ,{'RAG_ZIP_ALLOW_CLOUD':'1','VOYAGE_API_KEY':'fixture'}),patch('src.retrieval.voyage_legal.VoyageHybrid',return_value=small),patch('src.retrieval.voyage_legal.embed',return_value=(v,{})) as provider:
 dest=Path(temp)/'index';build_index(dest);assert provider.call_count==1
 checkpoint(dest/'attempts.jsonl',{'batch':1,'indices':[3],'input_sha256':'unreturned'})
 try:build_index(dest,resume=True);raise AssertionError('Orphan accepted')
 except ValueError as ex:assert 'ambiguous' in str(ex)
 assert provider.call_count==1
rows.append({'case':'full_passage_lineage','accepted_chunks':len(byid),'passages':len(new.metadata),'groups':153,'outcome':'PASS exact source text/interval partitions'})
rows.append({'case':'orphan_resume_rejected_without_call','outcome':'PASS'})
Path('data/reports/zip_model_application_20261125/qa_adversarial.json').write_text(json.dumps(rows,indent=2)+'\n');print(json.dumps(rows[-2:],indent=2))
