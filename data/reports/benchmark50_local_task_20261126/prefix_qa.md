# Independent prefix QA — local benchmark, 26 November 2026

**PASS for measurement/source-trace integrity of Q001–Q017 only. Final all-50 QA remains pending.** QA made no inference/vendor calls, test runs, product/gold/report edits, or extra snapshot-file writes.

Each JSONL was captured as stable in-memory bytes with identical sidecars before/after reading and a matching SHA-256, then filtered to the fixed first 17 IDs. Captured row/byte counts and full/prefix hashes are in `prefix_qa_hashes.json`; later appends are outside this verdict.

All 17 ordered answers, debug records and unique physical attempt keys reconcile: **16 stop drafts and Q003 output-length failure**, no timeout or unknown usage. Raw/public totals are **7,574 input / 3,738 output / 11,312 total tokens**. Every model identity is `legal-qwen35-4b-q4`; application answer caches are disabled. Server shared-prefix reuse is separate: **4,030 cached prompt tokens across 14 requests**, so execution is not uniformly cold-prompt.

Evidence reconstruction validates raw-source hashes, accepted metadata, page offsets and exact text. Offline replay with saved actual input counts reproduces all 17 message/schema/grammar/source-mapping/budget and aggregate source-contract hashes. Raw prompt usage equals those saved counts; this is not independent tokenizer calibration. All **23 served claims / 38 quote references** pass structure/exact-source checks. Such checks do not prove entailment or completeness.

Q003 returns raw `length` at **1,024 output tokens**, preserved as `response_incomplete`/`retrieval_only` with no served draft. Its **208.1431 s request-wall time** is retained even though its success-only `generation` field is absent. Final generation latency must use `generation_request_total` and include failed requests. Staged totals reconcile to fresh retrieval plus answer-pipeline wall time; neither is concurrent web latency.

All **22 frozen hashes** still match live files and the **20261120 awake-v2 freeze exactly**. Consequently the helper’s statement “Chính sách generation/gate đã đổi” is stale for this comparison. It should be corrected in generated comparison prose after completion; the current run’s raw data/score inputs stay frozen.

Source-based content limitations (sample only):

- **Q016:** calls the law `27/2014/QH12` instead of source `27/2023/QH15` and omits the requested requirement that the recorded house be **nhà ở có sẵn**. Its short exact quote does not establish the entire explanation.
- **Q017:** its first statement correctly gives completion of construction under construction law. Later it asserts that hiring a construction unit excludes the investor from this rule, although the supplied clause establishes only “trực tiếp đầu tư xây dựng”, not that exclusion. It also echoes internal metadata “điểm None, đoạn chữ [0:175]”. The extra physical/legal-completion gloss is interpretive, not independently established by this short clause.

These semantic defects do not invalidate the recorded execution measurements. This limited AI source review assigns no human scores and gives no all-17/all-50 legal-quality or current-validity approval.
