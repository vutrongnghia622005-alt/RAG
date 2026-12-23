# Awake v2 prefix QA

**PASS for technical reconciliation of Q001–Q030 only, with content limitations. Final all-50 QA remains pending.** No inference, endpoint calls, repeated tests, or product edits were performed.

The capture retained complete checkpoint bytes only when their SHA-256 matched unchanged sidecars before/after reading. It contains 30 answers, 30 private-debug records, 31 attempt rows (Q031 was in flight), and all 50 retrieval records. The analysis filters this immutable capture to the first 30 question IDs; it does not depend on later appends. Capture hashes are in `prefix30_snapshot/capture.json`.

The ordered prefix has exactly 30 unique physical attempts matched to raw responses: 28 stop responses and two length failures (Q003/Q019, each 1,024 completion tokens). Public statuses are 28 `needs_human_review` and two `retrieval_only`; no partial model text is served as a draft for the failures. There are no timeout or unknown-usage requests in this prefix. Raw usage totals **13,814 input / 6,856 output / 20,670 total tokens**, equal to public per-case usage sums.

An endpoint-free replay rebuilt evidence against live page offsets, accepted metadata, raw-file SHA checks, and source text for all 30. Public evidence matched exactly. Using saved actual input counts as the injected offline counter, it reconstructed all 30 batch context, schema, grammar, excerpt mapping, output-budget and aggregate source-contract hashes; these match public plans and attempt ledgers. Saved input counts also equal raw prompt usage. This establishes deterministic context identity; it is not independent tokenizer calibration. All 22 run-manifest input hashes still match live files. All 39 served claims pass the reconstructed structural checker, and all 55 quote references occur exactly in their assigned sources.

Application answer caches are disabled and fresh retrieval was saved. Separately, server usage reports **7,787 cached prompt tokens across Q004–Q030 (27 requests)**, consistent with common prompt-prefix reuse. This is not evidence of reused generated answers. Do not describe the run as having zero server KV/prompt caching or as uniformly cold model execution.

Content spot checks against supplied sources:

- **Q026: incomplete.** Answer states only “không quá 30%”. The supplied clause also requires subsequent payments to follow construction progress, caps pre-handover total at **70%**, and caps the specified foreign-invested seller case at **50%**. All are requested or directly relevant and absent. Its exact quote “lần tiếp theo phải phù hợp với tiến” does not substantiate the answer’s 30% proposition by itself. Structural citation success does not establish entailment or completeness.
- **Q009:** includes commune/district/province levels and boundary-file information on establishment, merger, division, adjustment, boundary markers and boundary lines, consistent with the supplied clause.
- **Q028:** uses **29/2023/QH15** and retains all 13 listed contract contents, a–n including đ, consistent with the supplied clause.

This is a limited source-based sample, not semantic acceptance of all 30 or 50 answers, current-law verification, or a human legal score. Human review scores remain unassigned.
