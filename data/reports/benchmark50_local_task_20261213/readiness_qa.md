# Independent readiness QA — 13 December 2026

**PASS for run readiness; final 50-result QA pending.** QA performed read-only inspection and hashing only: no tests, inference, vendor calls, secret reads, product/gold/report edits or recreated instruction files.

All **22 frozen inputs match live hashes and the 26-November freeze exactly**. The **13 unique source-snapshot members match live bytes**, and both wrapper/report-helper SHA-256 sidecars match. The new output directory did not exist at verification time.

The wrapper refuses an existing output directory, checks the model slot is idle before stopping Qwen for retrieval RAM, restores Qwen in `finally`, retains the local web, and uses new run paths with bytecode disabled. It relies on the operator’s temporary caffeinate parent process; active assertions/idle evidence must be captured when the run starts. Caffeinate does not prevent lid-close sleep. Saved startup evidence already shows the pinned local alias `legal-qwen35-4b-q4` healthy and the web healthy at `127.0.0.1:8765`; no inference is inferred from health checks.

The unchanged runner disables application query-vector and answer caches, stages fresh retrieval separately from detailed live generation, writes ordered checksum-protected checkpoints and request ledgers, and refuses orphan continuation. Public answers are checkpointed before private diagnostics. Gold remains post-scoring only; failures must remain without selective retries. Server prompt-prefix KV reuse is enabled and must be disclosed separately from application caching.

The report helper now compares against **26 November** and explicitly states the same code/model/generation/gate policy, fixing the prior stale comparison wording. It reads answers/scores and writes readable/policy/comparison outputs without modifying raw answers, frozen gold or CSV scores. The five historical clarification labels require separate current-policy review, not revised semantic gold; the Q045 date-handling and known content/length/citation limits remain untouched.

The task records eight focused checks PASS in 0.408 s. No separate readiness test log was present at this inspection, so that timing is operator-reported evidence, not an independent QA rerun. The already-reviewed frozen runner/product state is unchanged; no additional suite was requested or run.

Final acceptance remains measurement/source-trace integrity rather than model quality or current legal validity. All-50 counts, actual raw usage, source/context contracts, scores, timing and execution-window evidence will be reconciled after completion.
