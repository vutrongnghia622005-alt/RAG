# Initial independent runner QA — FAIL

Task: `current_benchmark_50_20261119`. Reviewer `/root/article_final_qa`, 19/11/2026. Scope: evaluation runner only; no model calls or product edits by QA.

**FAIL — EVAL-001, must fix, owner root.** Original runner SHA-256: `d9600e6840307c4c8a4b4829ca4157927cb9b10aa2212c51c3715f2443b6974a` (preserved in v1 manifest/snapshot).

`generate()` unpacks `**answer['_diagnostics']` when recording debug data. Normal current detailed answers use a list for this field. On the first completed model response this raises `TypeError: 'list' object is not a mapping` before the public answer checkpoint. The resulting attempt is orphaned and the run cannot safely resume.

Independent reproduction used the existing real native audit's diagnostics list and the same dictionary-unpack expression; it raises that exact TypeError without any model call. All six original focused tests pass (0.207s), but none tests the normal detailed result through generate/checkpoint.

Small fix: preserve diagnostics as a value under a diagnostics key, checkpoint the public answer before optional private debug output, and add a no-model generation-stage regression using list diagnostics. Preserve v1 and its orphan ledger; do not resume or silently retry in place. Re-review fixed runner/tests before a new v2 run. The Leader confirmed the observed v1 failure and selected this recovery.

Other initial static checks found no gold passed to retrieval or generation: only question text, requested as-of date, and staged retrieval enter those calls. Fresh query cache is disabled; answer cache is None; parent coverage is explicitly labelled a source proxy; negative cases are scored separately; staged timing is labelled. Full result/usage QA remains pending the corrected 50-answer run.
