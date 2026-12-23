# Independent prefix QA — 13 December 2026, Q001–Q017

**PASS for fixed-prefix measurement/source integrity only. Final all-50 QA remains pending.** QA made no tests, inference, vendor/runtime calls, core/gold/saved-output edits or extra snapshot-file writes.

All four JSONLs were captured as in-memory byte snapshots with unchanged matching checksum sidecars before/after reading, then filtered to the fixed first 17 IDs. Complete/prefix byte hashes and row counts are recorded in `prefix_qa_hashes.json`; later records are outside this verdict.

The 17 ordered public/debug/attempt records reconcile to **17 fresh physical requests**, with **16 stop drafts and Q003 length failure**; no timeout or unknown usage. All 17 raw response IDs are unique and absent from the November-26 run, and all returned/requested models are the pinned local alias. Usage totals **7,574 input / 3,738 output / 11,312 tokens** match raw/public data. All 17 served status/gate/draft/claim/partial fields are identical to November 26; this is fresh execution, not evidence of improved content.

Source reconstruction checks accepted metadata, raw-file hashes, page offsets and exact text. Offline planning with saved actual input counts reproduces all **17 message/schema/grammar/excerpt/budget/source-contract hashes**; those counts equal raw prompt usage but are not independently retokenized. All **23 served claims / 38 quote references** pass structural and exact-source checks. This does not establish semantic entailment or completeness.

Q003 retains `length`/`response_incomplete` at **1,024 output tokens**, returns `retrieval_only` and serves no incomplete raw draft. Its **297.5643 s request wall time** is preserved even though success-only `generation` time is absent; final latency must include it via `generation_request_total`. All staged totals reconcile to fresh retrieval plus answer-pipeline wall time. Application answer caches are disabled; server prefix reuse is separate: **4,030 cached prompt tokens across 14 requests**, so timing is not uniformly cold-prompt.

All **22 frozen input hashes** match live files and November 26. Source-based sample limits also recur unchanged:

- **Q016:** law number `27/2014/QH12` contradicts metadata `27/2023/QH15`; the explicitly requested **existing-house** requirement is absent despite being present in the supplied clause.
- **Q017:** the correct initial completion-of-construction answer is followed by an unsupported exclusion of investors who hire a construction unit. The supplied clause says “trực tiếp đầu tư xây dựng” and does not establish that exclusion. The draft also echoes “điểm None, đoạn chữ [0:175]” and adds interpretation beyond the short clause.

These are limited AI source observations, not all-17/all-50 legal-quality or current-validity approval. No semantic gold or human review labels were invented. Final counts, scores, complete usage/timing and execution-window evidence await all 50 results.
