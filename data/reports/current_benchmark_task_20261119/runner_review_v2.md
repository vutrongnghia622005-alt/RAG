# Independent runner readiness QA — PASS with limits

Task: `current_benchmark_50_20261119`. Reviewer `/root/article_final_qa`, 19/11/2026. Scope is the corrected evaluation runner and its tests before v2; this is not a PASS for unfinished benchmark outputs. No model calls or product edits by QA.

EVAL-001 from `runner_review_v1.md` is fixed: debug diagnostics are stored as a list/dict value, not unpacked as a mapping, and the public answer checkpoint is written first. The new regression drives 50 mocked detailed answers, records 50 attempts, checks private/public separation and preserved list diagnostics, validates checksums/ledger and asserts detailed mode plus disabled answer cache.

Independent command `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest tests.test_current_benchmark_50 -v`: **7/7 PASS in 0.300s**, exit 0. These are no-model tests. All 12 product/data baseline hashes still match.

Static review confirms:

- Fresh `LegalRetriever(query_cache_dir=None).search_for_answer` in B, no count cap override. Only question text and its frozen as-of date enter retrieval.
- Generation receives only question text, staged retrieval, source pages and fixed pipeline settings: live=True, detailed=True, allow_broad_questions=True, answer_cache_dir=None. Gold is read for dataset validation and post-run scoring; no gold answer/ID/group/phrase enters the inference or gate call.
- Parent child IDs are mapped for selected/cited source coverage. These are labelled proxies, not proof a parent citation addresses every child clause. Required-phrase checks use normalized token boundaries. Ten expected-block negatives are separate from forty positive content cases.
- Hashes pin dataset, corpus/index, pages/files/documents, runtime manifest and relevant product/evaluation source. Checkpoint checksum, ordered unique prefix and per-question attempt-count checks protect resume; orphan attempts explicitly refuse automatic retry.
- Retrieval/generation are staged to release encoder memory. Report calls summed per-question timing staged rather than concurrent web request latency. No automatic model-stop logic exists in this runner. Root's temporary model pause during retrieval is a separate resource operation, not part of per-question timing.
- The abandoned v1 remains separate with zero answer checkpoints and one orphan model attempt. `run_failure.json` records the instrumentation failure. Its observed 140 completion tokens are attributed to the Leader's server-log observation, not reconstructed as a completed answer by QA.

No additional must-fix runner defect found. V2 may start as a new fresh run. Do not combine v1's orphan with the valid 50-answer metrics; disclose it as extra consumed execution. Final QA must verify all 50 ordered outputs, attempts/debug/usage, hashes, CSV/report calculations and limits after completion. No parameter/product tuning during the run.

Exact corrected snapshot:

- `evaluation/benchmark_current_50.py`: `5d5b68f8655c7da22ba7b07b2d65f1a68ed2ef1cc588d2f4ec9a89519ea1b3f3`
- `tests/test_current_benchmark_50.py`: `0bb348f41c4091fbabb96d93a36c8584ba429f2fc28d49c4723d61c2ed272c42`
- `baseline_hashes.json`: `a9875c0c9160d60267ffe3143486789d0fd74bbc2abd5a9bae8ff27fe23d1a4b`
- v1 `run_failure.json`: `79d28f0ca72f7a6b9b4bcf700dc33c98dd7b5027a9b51642713ee7722aa7b811`
