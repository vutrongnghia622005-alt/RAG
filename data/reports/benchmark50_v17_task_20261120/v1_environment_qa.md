# Independent v1 environment QA

**PASS for artifact reconciliation and environment disclosure; unsuitable as an uncontaminated model-quality or latency comparison.** The preserved run is `legal_benchmark_50_20261120_v17`; the awake rerun must remain separate.

Read-only reconciliation found all 50 ordered question IDs and valid SHA-256 sidecars for answers, retrieval, request attempts, and private debug. Statuses: 25 `needs_human_review`, 20 `retrieval_only`, four temporal blocks, one clarification block. All 48 unique (question ID, request ID) ledger keys match private diagnostics: 25 stop responses, two length responses, and 21 endpoint timeouts across 18 questions. No additional inference or tests were run for this review.

The 27 returned responses sum to **12,454 input / 6,388 output / 18,842 total tokens**, matching the summary. This is the known subtotal, not exact consumption across all 48 attempts. The 21 timeout requests have no returned raw usage; missing usage is unknown, not zero. The report explicitly discloses this and identifies CSV input-token fallback values as context counts rather than confirmed server usage. The machine-readable summary’s unqualified `usage` field must be read with that disclosure.

The ledger begins at 2026-11-19 21:11:16 UTC (20 November 04:11:16 ICT); the final answer was checkpointed at 03:54:27 UTC (10:54:27 ICT). The saved macOS log records Clamshell Sleep at **04:31:18 +0700** followed by repeated Maintenance Sleep during this interval. The server log has 21 cancellation lines and prompt-processing entries below one token/second (e.g. 0.49 at 03:36:10 UTC). These independently support a material environment confound. They do not prove sleep was the exclusive cause of every timeout, nor establish a model-quality regression. The two output-length failures remain separately identifiable failures.

The fresh wrapper refuses an existing output directory, verifies an idle slot before its retrieval memory phase, restores Qwen in `finally`, and writes fresh retrieval/generation to `legal_benchmark_50_20261120_v17_awake_v2`. It records temporary caffeinate protection and explicitly acknowledges that lid closure can still cause sleep. This review does not certify the awake rerun before completion.

Evidence SHA-256:

- answers JSONL: `2283e22f612c3b5e11292d8bc7b676d7113260b431b13605a9315ce80b85e84e`
- retrieval JSONL: `e26b1227653f126c0fd2eb2ea461156cd8785392e22e0961a0b5294ad296f1a9`
- private debug JSONL: `4d0fcabc6c44c1d877a69ea4905e9c9fc398df802e3ff283af15cd648c08d64f`
- attempts JSONL: `116bcefbc9cd7fa319d68b403968728779bb53e08778bfce80b91d7edd0cbeaa`
- power_events_during_run.log: `bb7498d1f9a55dfc90bbb28e6625df02b61a459d443f1583b113b80a28a13e2c`
- server_during_run.log: `ee7dc84611cf565cf8fce3b779560504cccb709477569a5c53e8e8781162cd10`
