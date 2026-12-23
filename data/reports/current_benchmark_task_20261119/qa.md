# Final independent QA — benchmark 50 current pipeline v2

**PASS with limits for benchmark execution, source integrity and reporting.** This is not semantic/legal acceptance of the model or its answers. Known failures remain in the measured results. Package verification and final approval are separate.

Reviewer: `/root/article_final_qa`, 19/11/2026. Task: `current_benchmark_50_20261119`. Valid run: `data/reports/legal_benchmark_50_20261119_current_v2`. QA made no inference calls, product/data edits, tuning or retries.

## Independently recomputed results

| Measure | Verified result |
|---|---:|
| Ordered unique retrieval / answer records | 50 / 50 |
| Positive / expected-negative cases | 40 / 10 |
| Actual v2 requests / private debug records | 35 / 35 |
| Raw response finishes | 34 stop / 1 length |
| Served structurally valid drafts | 34/40 positives |
| Other positive results | Q003 retrieval_only; Q036–040 insufficient_evidence |
| Expected negative gate and zero requests | 10/10 |
| Selected gold source groups | 40/40 positives; mean ID recall 1.0 |
| Positive proxy mean / all-case proxy mean | 89.0 / 91.2 out of 100 |
| Actual prompt / completion / total tokens | 12,349 / 5,812 / 18,161 |
| Fresh retrieval p50 / p95, n=50 | 0.0183s / 0.2713s |
| Generation request-wall p50 / p95, n=35 | 29.0304s / 50.4169s |
| Staged total p50 / p95, n=50 | 21.0587s / 48.2568s |

Every scoring component was recalculated directly from frozen questions, selected/cited child IDs, served text and the published rubric, without using runner.score() or treating summary.json as evidence. Positive scores are 32×100, 2×90 and 6×30. All CSV components and summary metrics agree. Human scoring/decision/note columns remain blank; human_reviewed=0. **89.0 is a proxy, not 89% legal accuracy.**

## Verification performed

- All four JSONL checksum sidecars match. Retrieval/answers have exactly the dataset's 50 IDs and question texts in order. Attempts/debug exactly match Q001–035, one request each; v2 has no orphan or duplicate attempt. The 15 zero-request cases have no served draft.
- Rebuilt all **50 evidence sets and gates** from saved retrieval/current clean pages: exact equality, no rejected sources. Rebuilt all **35 actual contexts** with recorded token counters and no endpoint call: context/schema/grammar/source-mapping/budget hashes match saved batches and request ledger.
- All **34 served claim lists** equal parsed raw responses; every quote is inside its cited source. Q003's rejected raw response is private. Usage for all 35 requests exactly equals raw API usage, including failure tokens; runtime alias/descriptors match the pinned local configuration.
- All **22 run input hashes**, **12 protected baseline hashes**, and corrected runner/test readiness hashes match. Source snapshot has 12 safe regular members matching live files. The earlier first-28 answer/attempt/debug byte prefixes remain unchanged in the final outputs.
- Static review and rebuilt actual context hashes confirm question/as-of-date/source text enter inference, with no gold answer/group/phrase injected into prompt or gate. Fresh query cache and answer cache are disabled; every result reports answer_cache=disabled. Server KV prompt state was not explicitly cleared per question.
- Seven focused runner tests passed independently in **0.300s**, including a mocked 50-answer checkpoint path. Hashes are unchanged, so those results remain applicable. No further benchmark/model run was initiated by QA.
- Reviewed the successful web-visibility proof: the new run exposes 50 historical answer records in the existing benchmark viewer. Viewing it does not run inference.

## Preserved findings

| Case | Concrete finding |
|---|---|
| Q003 | Relevant source was present, but repetitive raw output reached the 1,024-token cap: finish_reason=length, response_incomplete. Actual usage 315 input + 1,024 output. Public result has no review_draft/claims, review_parts=[]; no retry/replacement. Request wall 187.875859s; pipeline 188.097760s. |
| Q009 — CONTENT-003 | Claim lists commune/district/province but omits the explicitly asked boundary-file information: establishment, merger, division/adjustment, markers and boundary lines. Exact quotes contain some missing words but do not add them to claim text. Proxy=90. |
| Q026 — CONTENT-001 | Claim omits the explicitly asked foreign-invested seller's 50% limit; it also omits the source's construction-progress condition. A matching quote and structural pass do not repair the answer. Proxy=90. |
| Q028 — CONTENT-002 | All 13 listed contract-content items remain, but claim says “2023/QH15” instead of source/question number “29/2023/QH15”. Proxy still=100. |
| Q036–040 | Correct parents contain both gold Clause 1 sources. Gate first fails because parent clause=None does not satisfy requested clause 1. A read-only in-memory diagnostic confirms that recognizing members alone would still meet the later conservative multiple-Article guard: required_groups_checked=false. These are blocked positive cases, not successful negative controls or missing-corpus evidence. |

Q001/Q002/Q019 received earlier content spot checks without a concrete omission found. This sample plus the Q009 metric-outlier follow-up is **not** a complete semantic grading of all 34 drafts; no overall semantic accuracy rate is asserted. See `prefix_review_v2.md` and run `case_notes.md`. No product change was made to improve these outputs.

## Timing correction and abandoned v1

The frozen runner's initial report would count Q003 generation time as zero because the error has generation_request_total but no generation field. QA verified the separate report-only correction:

- Original four report files and their hashes remain in report_original/.
- **generation_seconds is the only changed CSV column**; every other column, answer, source, score, status, token value, staged total and blank human-review field is identical.
- There are 35 timing differences, including Q003 0→187.8759s and small client-overhead differences on successful calls. Summary changes only generation latency plus three explicit definition/errata/excluded-v1 fields; other metrics/distributions remain identical.
- Every original/corrected report hash in timing_correction.json matches. Markdown retains the original text and appends the disclosure. Answers SHA remains `b674fc72a3de0df7414fd9c9b7bbf6789ac9a6e7dbc17f8942804b711c884fa0`.

The corrected distribution covers **35 questions with requests**, includes failed-request/client validation time, and is not 50 inference samples. Staged totals already included Q003. Correction performs zero inference and changes no model score.

V1's instrumentation error is separately preserved: one orphan model attempt, zero answer checkpoints, no in-place resume. The Leader's captured server log reports a 140-token completion, but its answer was not persisted. It is excluded from valid v2 score/token denominators. Physical execution across the work is **35 v2 + one excluded v1 = 36 requests**; exact 18,161 usage above covers v2 only. The evaluation-only fix was tested before fresh v2; product code was not tuned.

## Limits and handoff

This passes an honest measurement of the unchanged pipeline, including its failures. It does not pass a target of all 40 positives answered or certify legal effectivity/completeness. Source selection and parent citation metrics are proxies; gold is source_checked_draft and the set is development diagnostic. Dates remain 10/11/2026 as originally written. Staged timing excludes initialization/resource-transition/web overhead, includes blocked cases in n=50, and is not concurrent serving or a controlled comparison with the old Top-5/384-token benchmark. The idle model was temporarily paused/restored for retrieval resources; no automatic stop trap was introduced, and web remained available.

Exact reviewed run/source/evidence/QA hashes are in **verification_hashes.json** (61 files). It includes this report, v2 results and separate v1 failure proof. Later administrative task/package/Director files are outside that snapshot. Final package integrity remains pending.
