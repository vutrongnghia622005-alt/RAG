# Independent readiness QA — v17 benchmark50

**PASS for the frozen measurement runner; final result QA is pending.** Reviewer `/root/article_final_qa`, 20/11/2026. No inference or source edits by QA.

Independent command `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest tests.test_current_benchmark_50 -v`: **8/8 PASS in 0.411s**, including 50-answer mocked checkpointing, orphan/checksum refusal, private/public separation, parent-source proxies, phrase boundaries and failed-request wall timing.

Compared with the earlier frozen runner: changes are evaluation-only. generation_seconds now prefers generation_request_total (including failed requests); its distribution counts cases with requests. The report explicitly labels old clarification expectations as historical. Gold labels, score weights, generation/gate inputs and no-cache settings are unchanged. Gold is used for dataset validation/scoring, not model prompts or gates. Multiple requests and failed raw diagnostics will be reconciled by request ID, not assumed to be one per question.

All 17 accepted v17 product/data freeze hashes and every new run-manifest input hash match. The 50 retrieval records are ordered, unique and checksum-valid: {'ok': 45, 'temporal_verification_required': 4, 'needs_clarification': 1}. Q045 retains its original 10/11/2026 date but the new “còn hiệu lực không” current-time recognition causes a date conflict and needs_clarification instead of historical temporal_verification_required. Preserve and report this limitation; do not re-label it as an intended conditional success or change source during the run.

Q046–050 intentionally may reach isolated conditional answers under current policy. Keep their old needs_clarification labels and legacy scores, and review current policy separately after outputs exist. Nonzero requests or an answerable gate alone do not establish successful, source-faithful answers. Source/assumption labels, branch completion, failures and semantic limitations need separate reporting.

Proceed with serial local generation, no caches or tuning. No final 50 PASS, model-quality approval or claimed accuracy follows from readiness.

Snapshot hashes:
- runner: `69c799efc185679f080a5f8600afd7b9441b0d39ace05484440922ea2e12a8fe`
- tests: `92b3b2302109e31e069697dafdf0534b8b2e281ac30e55371bf5ace92565f55e`
- dataset: `a62f1f294967d2f8f753ff838ab5dfe0b3661bcd731939147ed33e34e36ddec3`
- completed retrieval: `e26b1227653f126c0fd2eb2ea461156cd8785392e22e0961a0b5294ad296f1a9`
- run manifest: `840e10a0a437cee1e5428aeb5c5fd06eca6ce7cee2f6bf5c8098ccea99e4e1e3`
