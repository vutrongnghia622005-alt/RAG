# Independent QA — zip_integration_20261119

**PASS with limits.** The final local application meets the integration acceptance criteria reviewed here. No open must-fix finding. Package verification and final Leader/Director approval remain separate.

What this change does: Adds a local browser interface and JSON API over the existing accepted legal corpus and detailed answer pipeline. It also adds source browsing, historical benchmark viewing, and contract source review without copying the ZIP's mock corpus, model-label fallback, or canned legal verdicts.

Reviewer: `/root/article_final_qa`, 19/11/2026. Read `md/AGENTS.md`; used verify-and-stop and ponytail-review. No product source edits. Only this QA report was written by the reviewer, apart from temporary/test side effects inherent in authorized verification. Assumed load: one private local workspace, one web pipeline worker. No paid/cloud requests or extra generation were initiated by this reviewer.

## Independent verification

- `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest tests.test_legal_service -v`: initial **5/5 PASS in 1.381s**.
- `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest tests.test_web_api -v`: **7/7 PASS in 3.049s**. Local socket permission was granted for loopback-only HTTP tests. Test services are stubs; no model calls.
- `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests`: **160 tests PASS in 9.723s** before the final contract-heading correction. Fixture output describing 50 scores is test data, not a newly executed benchmark.
- After the only subsequent backend behavior change, reran `tests.test_legal_service`: **6/6 PASS in 1.461s**, including the new heading regression. The complete final 161-test tree was not rerun in one command. The unchanged API module and prior tests retain their earlier passing evidence.
- Latest `node --check src/web/app.js`: PASS. Reviewed final DOM rendering, partial-result behavior, model descriptor changes and removal of the user-facing job ID.
- Independently executed final `bash scripts/local_rag.sh web`: exit 0; pinned local model health OK; existing web container waited and became Healthy before printing `http://127.0.0.1:8765`. This health/start check did not generate an answer or run a benchmark.
- Independently recomputed all **11/11 final source hashes**: match `source_hashes.json`. Recomputed all **10/10 protected baseline hashes**: unchanged. Only the three planned baseline files changed (launcher, compose, README). CLI, core generation/retrieval, accepted corpus, embedding/index files and benchmark gold remain unchanged.

## Acceptance and trust boundaries

| Area | Verdict | Evidence |
|---|---|---|
| Existing data and model | PASS | Service checks chunks/documents/files SHA against corpus manifest and index corpus/count identity. Current data remain 13 documents, 6,405 accepted chunks and 6,415 vectors. No ZIP seed/mock imports or dependency additions. |
| Source browsing | PASS | Pagination/filter validation; `file_id` must be in manifest; resolved path must stay inside `data/raw`; raw SHA is checked before streaming. Tests cover traversal and hash rejection. Static resources use three fixed paths. API smoke downloaded the PDF and matched manifest SHA `2558044082ee768192a311aee548eb9fae4daada546013aa5181eb91c8842637`. |
| Article/Clause and source gates | PASS | Existing CLI is invoked by argv with `--` before the question, not a shell. Core gate/provenance/token/citation code is unchanged. Live smoke returns one Article 45 parent with nine members and no generation; clause search returns only the requested clause. Temporal query is blocked with zero generation requests and no draft/model label. |
| Failure and provider transparency | PASS | Subprocess stdout uses a temporary file; only fixed progress prefixes are forwarded from stderr. Private stderr and underscore diagnostics are excluded from public responses; failed jobs expose `processing_failed` without raw draft, traceback or a fabricated model answer. Health explicitly reports configured local provider with `connection=not_checked`/`inference_performed=false`; UI repeats the distinction. No user-selected provider/URL/key path exists. |
| Queue and request validation | PASS | One executor worker; at most four queued/running jobs; completed job records bounded to 32 and progress to 50 entries. Tests prove serialization, overflow and snapshot isolation. JSON-only POST, bounded body, strict fields/types/date, Host/Origin restrictions and loopback publication preserve the intended local scope. |
| Contract review | PASS | Source lookup defaults to generate=false, at most eight parts, with validation before pipeline work. Original text is preserved; only the leading contract heading is removed from the retrieval question. Regression confirms “Điều 1” heading cannot add statute Article 1 while genuine Khoản 2 Điều 45 remains. Per-part progress works. No SAFE/HIGH verdict, hardcoded legal percentages, or demo amounts were imported. |
| UI safety and historical results | PASS | Untrusted strings use textContent; generated draft is shown only for needs_human_review; partial_review exposes only already-checked review_parts with an incomplete label. Source URLs use encoded manifest IDs. Benchmark view reads existing report/answers and makes no new model call or model ranking. |
| Deployment/docs | PASS | Source-only stdlib server reuses pinned images/runtime. Qwen and CLI keep the internal bridge and Qwen has no host port. Web also joins a frontend bridge so Docker publishes `127.0.0.1:8765`; therefore the web container is not described as internal-network-only. Docs accurately distinguish new web/detailed API from old evaluation helpers, note local audit logging, job loss on restart, and legal/source limits. |

## Native and browser evidence independently inspected

Leader's successful API smoke files and script were read rather than blindly accepted. The native job `local_7228788ef182` was independently matched to the actual local query audit: **one request_attempt plus one result**, and public fields exactly equal the API result. The filtered `native_audit.jsonl` contains the same two records. Raw output finished with `stop`; usage is **362 input / 123 output / 485 total tokens**; answer-cache miss; source is only Khoản 2 Điều 45. The claim correctly answers the narrow question by naming Luật Kinh doanh bất động sản and Luật Nhà ở; the source quote is exact. Status remains needs_human_review / semantic_support not_verified. Recorded retrieval 0.522s, generation 34.132s, total 35.271s are a single historical smoke measurement, not a new general speed benchmark.

The live contract smoke preserves its original “Điều 1” text but retrieves only Article 45 Clause 2 with zero generation. Article-only smoke returns one whole-Article source/nine members; temporal smoke has zero generation and no draft; benchmark API returns 50 historical records. The initial Docker port-publishing failure was followed by a successful rerun after the frontend bridge fix.

Read the final Chrome/CDP script, summary and console and inspected desktop/corpus/mobile screenshots. **11 browser assertions PASS**, no JavaScript exceptions: data/provider labels; 20-item pagination; nine Article 45 child chunks; source link; 50 historical answer cards; whole-Article retrieval; contract lookup; mobile width 390px without horizontal overflow. Rejected-draft hiding, XSS escaping and checked-partial rendering were deliberate synthetic renderer probes, not model inference. The browser checks made zero model requests. The reviewer inspected this browser proof; it did not independently rerun Chrome or initiate another native generation.

## Limits

- This passes local integration and source-trust controls, not legal correctness, current legal effect, source-selection completeness, or contract compliance. Accepted source text and exact quotes do not prove entailment or completeness.
- Queue serialization is per web process. Running separate CLI jobs or multiple server processes concurrently is outside this single-workspace check and can compete for memory/model capacity. No multi-user/load/endurance test was performed.
- Web joins a non-internal frontend bridge; absence of automatic cloud calls follows the current local adapter, endpoint validation, offline embedding configuration and code reviewed, not total network isolation of the web container.
- Contract selection remains the existing retrieval heuristic. Source review is not a comprehensive contract audit. Only retrieval-only contract mode received live end-to-end proof; generated contract comments reuse the tested pipeline but did not receive a separate native run here.
- Private audit files intentionally record local questions and submitted contract parts, as documented. In-memory job history is lost on restart. Long CPU jobs retain existing per-request limits and may take minutes; this is not a persistent job system.
- No new 50-question benchmark, cloud availability/ranking, or paid service evaluation was performed. Final packaging has not yet been created/verified at this QA snapshot.

Verdict: Ship for the documented local workspace scope. No source changes requested by this review. Final approval is separate.

## Exact reviewed source hashes

- `src/services/__init__.py`: `d3876441ea607f64c65463ee1b853d2fe047487a9c94632a075b0cc0af5c6782`
- `src/services/legal_service.py`: `7d729369cc0d161318746d2c1de126efaad2b0cce3bbf75adb394500825d9d4e`
- `scripts/serve_legal.py`: `5de3fcea8c61c44109c5f84c71fe71843d70ec786bdac9a8b88ca219c20ffcf5`
- `src/web/index.html`: `df77d00489d2a4ecb9379c74845b6ba2e283a111999eee26602c466457eeb3bb`
- `src/web/app.js`: `c3d1c1d8eca018408c2f8f7c8638a754db7175b20a32f4c7030bb2d752d7cf03`
- `src/web/styles.css`: `8e50d5941bd9175c6ff5c27ee14cc29856e5b3bab129884326eaf45a5179d49b`
- `tests/test_legal_service.py`: `042d397014ae1478d58f25e3e7802658c3b64c2053a9e9e8dfc0e8a3a298af3d`
- `tests/test_web_api.py`: `086b6ced0a56166aff4ed2f9df22c2e3a180a75c80b25ba300881b3bdd481980`
- `scripts/local_rag.sh`: `b0510924a03d225344a255e005e83b78ca6bd906dace7e04a4c2139dfd25fadc`
- `compose.local-rag.yaml`: `97f8d4fcf3a7f8774a473e945841ee76868b465f982626a82822afd5f33778bd`
- `md/README_LOCAL_RAG.md`: `8f373bd6f84afa716fbd6a93636cf215b9f85ff10fa8ef48a454cfdfbfe7c80b`

## Exact evidence snapshot hashes

- `baseline_hashes.json`: `acfa08e0c3cf606bbc4a62f1c2c7b29b164f294d33b7e6d18f887985f4601b9b`
- `source_hashes.json`: `5179a14bbc0c014a313ea3fb73d83a73f3973d83eddd935c16307a20747452a9`
- `integrity.json`: `bcb3b1fd37b1912b91db5267445f4861218d19eb75d9d64b60269ac37fb6d392`
- `integration_report.md`: `5ce484d127d8e8860e475f20779f00e7df90547978549af8aa131bc6971e1772`
- `api_smoke.py`: `dd0abce224fb0f42bf45c0a9e625b517dd3fe59dd45a8f988705a9fce1b5bb47`
- `api_smoke_summary.json`: `2538118bf4f84512d892d48c73ce7127e8add0d0dc2cc490a4bba3082ea4e497`
- `api_native_answer.json`: `19b3e70dbc2c98174eeebb8c9f9b456e9acff9a41ff276e5ce8d682ffbeeb8ee`
- `native_audit.jsonl`: `38eba12d80dcb66745bb6b64e570865d2a0ef16d32671924bb4fd35a093adb5b`
- `api_article_retrieval.json`: `bb8eb1daa37c03379b1e3082bef0cec8bbb6ef1f285eb4376fea8aedaa881c3d`
- `api_temporal_gate.json`: `25f63e0ba5c2f6973c9084acd47c895541d009fa51fefff551327c8b0bcb3b2d`
- `api_contract_retrieval.json`: `ed1a0c3b9b0f1a6a739555d5ebfc35f981b503d09a21c3e66557485ab375d5fa`
- `browser_smoke.mjs`: `dd9991169e9263ba8c099988cb61485340ad414f7d360514b99dca1b5764b068`
- `browser_smoke_summary.json`: `55a17d0a5aa87fe6c99cd7eaba1a8a568f897cf672ea669a0787867aaaccfe0c`
- `web_desktop.png`: `f5c02d67b4c5b0023b1812132cadbfef3a1491b43d8073414742f73b8a4b91a0`
- `web_corpus.png`: `8a732e91a1b5d72b4b0dfe0335d5cacfd8e01d5aaf42c0cbac7626e5b170656d`
- `web_mobile.png`: `80dd89017269ddba759cede3d6d9d6ed2ec281eb0cba71b73c8c5a71c89226ab`
- `web_start_final.log`: `fe2a35488a53aedef362c8e659a83010b4cbbdfa9910a33d6f56db9a7ec6e2a1`
