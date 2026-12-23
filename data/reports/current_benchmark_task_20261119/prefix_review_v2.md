# Independent in-progress prefix QA — current benchmark v2

Task: `current_benchmark_50_20261119`. Reviewer `/root/article_final_qa`, 19/11/2026. Reviewed immutable prefix **benchmark50_001–028** from `data/reports/legal_benchmark_50_20261119_current_v2`. Initial snapshot progress was question 29 running, 28 finished. The run continued during read-only checks; later ledger rows are intentionally outside this prefix review. No inference, parameter tuning, product/data edits or retry was performed by QA.

**Technical prefix integrity: PASS. Five-answer content spot check: two concrete findings. Final 50-answer/report verdict: PENDING.** This is neither a semantic acceptance of all answers nor legal-effectivity approval.

## Prefix integrity evidence

- Complete retrieval file contains exactly the original 50 ordered unique dataset IDs. The first 28 answers/debug entries match the dataset order and question text; no duplicate/retry within these completed IDs.
- At initial read, SHA-256 sidecars matched retrieval, answers, request attempts and private debug files. Because generation continues, hashes below identify the exact first-N byte prefixes rather than future complete live files.
- The first 28 answers have exactly **28 corresponding model attempts**, one per question, and one matching private diagnostic each. Later/in-flight question attempts are not orphan failures merely because they are outside this 28-answer snapshot.
- **27 needs_human_review / 1 retrieval_only**. All 27 served claim lists equal the actual parsed raw response claims; their raw finish reason is stop. The unsuccessful Q003 response finished length and its raw text is confined to private debug.
- Recorded API usage equals actual raw response usage for every one of the 28 requests: **9,951 prompt + 4,819 completion = 14,770 total tokens**. This includes Q003's consumed tokens; no failure tokens were dropped from the prefix usage sum.
- Rebuilt all 28 evidence sets using `build_evidence` and current clean pages: exact equality to saved evidence, zero rejected sources. Replanned each one-source context with its recorded input-token counter (no token endpoint/model call): batch context, schema, grammar, source mapping and output budget hashes all match saved batches. Request-ledger context/schema/grammar hashes match those batches.
- All source quotes in served claims are exact substrings of the cited source. All answers report answer_cache=disabled and contain no private underscore diagnostic keys. This verifies provenance and public/private separation; it does not prove claim completeness.
- Every saved staged total equals its fresh retrieval wall time plus answer_pipeline time. All **22 run-manifest input hashes** and all **12 protected task-baseline hashes** remain unchanged. The manifest records fresh no-cache retrieval, detailed=True, allow_broad_questions=True, no answer cache and gold used only outside inference/gating.

## Five served narrow-answer checks

These five cases were checked against their provided source and frozen gold, not against external/current law. Findings concern served claim text, not whether its short quote happens to match.

| Question | Result of content spot check |
|---|---|
| Q001 — cadastral-map definition | No concrete omission found. Retains parcels/geographical objects, commune basis, district basis where no commune exists, and competent-state-authority confirmation. |
| Q002 — pesticides/fertilizers | No concrete missing source condition found. Retains soil/environment protection, climate adaptation and prohibition of abuse causing pollution/degradation. Extra paragraphs repeat these points. |
| Q019 — foreign housing limits | No concrete omission found. Retains subjects in points b/c khoản 1 Điều 17, all listed acquisition/ownership activities, 30% of apartments per building and 250 houses in an area with population equivalent to one ward, including villas/row houses. |
| Q026 — future-property payments | **CONTENT-001: significant omission.** Question explicitly asks the foreign-invested seller case. Claim states first payment ≤30% including deposit and pre-handover total ≤70%, then ends. Source adds “trường hợp bên bán là tổ chức kinh tế có vốn đầu tư nước ngoài quy định tại khoản 4 Điều 10 … tổng số không quá 50% giá trị hợp đồng.” The required **50%** limit is absent. The source's requirement that subsequent installments fit construction progress is also absent. Exact quote/citation and structural PASS do not cure this omission. Preserve the observed answer; do not rerun/tune this benchmark. |
| Q028 — required contract contents | **CONTENT-002: incorrect law identifier.** All 13 items a/b/c/d/đ/e/g/h/i/k/l/m/n are retained, including qualified bank-guarantee item and termination/remedies. Claim opens “Luật Kinh doanh bất động sản **2023/QH15**”; question/source metadata identify **29/2023/QH15**. The law title is recognizable, but its stated number is malformed. This error survives exact S1 quote validation. |

No new all-50 semantic score is assigned. The sample cannot establish an overall legal accuracy rate. Parent source coverage metrics for later broad questions must remain explicitly labelled source proxies.

## Q003 failed generation retained correctly

- One source clause, **315 input / 1,024 output / 1,339 total tokens**; planned output 1,024. Private raw payload finish_reason=length, batch error=response_incomplete.
- Raw answer repeats the same short classification statement until the length limit. This is a generation/format failure despite the relevant clause being present; it is not a missing-source finding or a timeout.
- Public result is retrieval_only, reason=detailed_answer_incomplete, no review_draft/claims, review_parts=[]; original source remains available. No automatic retry or replacement answer is present.
- Model request/client wall total **187.875859438s**; answer pipeline **188.097760420s**. Tokens are included in actual usage.

## Reporting issue requiring explicit reconciliation

**MEASURE-001:** frozen runner `score()` takes `elapsed_seconds.get('generation', 0)`. Q003 has no generation field but does have generation_request_total=187.875859438s. Therefore the original report would assign Q003 generation_seconds=0 and omit this consumed time from its generation latency sample. Prefix saved-generation sum is 799.823462916s, while request-total sum is 987.772985173s; definitions differ, chiefly due to this failure.

The Leader accepted a report-only reconciliation after all 50 finish: retain original report outputs separately and deterministically derive explicit request-wall latency from generation_request_total (including failed requests/client health), without changing answer/gate/score/source data or the frozen runner during generation. Final QA must check that correction and label its timing definition. Existing staged totals already include the failure time.

## Exact reviewed prefix hashes

Raw JSONL byte prefixes include line endings and recorded timestamps:

- Full 50-row retrieval: `4f92de780662a02228f9360deed4f97cacf91d7332824818c0670646abc1bd5f`
- First 28 answers: `7962c5824f53d62b9c5f4bee931331e6d743b9741a12a6995011564ea88a1a5f`
- First 28 request attempts: `8d4d272beac110c5d8612bf85d55dd5e9827dc5336de608cb8d65c520f7fe508`
- First 28 debug records: `359f82d018f6d0677e9fbaf2c94c6cfdf1d03385de2c406f02aa564b853f5696`
- Run manifest: `98b4f1960c1be19ad10599d78667afa78348f58d7eda295b7433d6c7383cdc1e`

V1's abandoned one-request instrumentation failure remains separate and is not included in these v2 counts. This report does not approve the unfinished run or final package.
