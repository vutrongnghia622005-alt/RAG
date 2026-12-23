# Independent preparation QA — 13 December, Q001–Q037

**PASS for fixed-prefix measurement/source integrity only. All-50 acceptance remains pending.** QA made no inference, runtime/vendor requests, tests, core/gold/saved-output edits or additional snapshot files.

Complete JSONL bytes were captured in memory against identical matching checksum sidecars before/after reading, then filtered to Q001–Q037. The original first-17 byte hashes remain exact, so their verified source/context proof is reused. The new **20 contexts** independently reconstruct accepted/source-hash/page-offset evidence and message/schema/grammar/budget/excerpt/source-contract hashes, using saved actual counts and no tokenizer endpoint. Captured complete/prefix hashes and sizes are recorded in the accompanying JSON.

The **37 ordered records / 37 actual requests** have **35 stop responses and two length failures**. Statuses: **34 drafts, two retrieval-only and one partial review**. Raw/public totals reconcile to **17,230 input / 8,311 output / 25,541 tokens** with no timeout or unknown usage. All 37 raw IDs are unique and absent from November 26; served status/gate/draft/claim/partial fields remain identical to that run. All models are the pinned local alias; answer caching is disabled. Server shared-prefix reuse is separate: **9,232 cached tokens across 32 requests**; this is not a cold-prompt benchmark.

Q003/Q019 preserve `length`/`response_incomplete` at 1,024 output tokens and serve no incomplete draft. Their **297.5643/281.1167 s request wall times** remain measurable even with absent success-only generation timing. Staged totals reconcile to retrieval plus answer-pipeline wall time. Across both prefix proofs, **50 structurally valid raw claims / 69 exact quote references**, including the preserved partial response, pass. This is not entailment/completeness verification.

Content/diagnostic limitations remain:

- **Q026:** answers only 30% initial payment, omitting requested pre-handover 70%, the specified foreign-invested seller’s 50%, and the construction-progress condition present in source. Its selected short quote does not itself substantiate the 30% proposition.
- **Q037:** combines Article 12 timing and Article 19’s 30%/250 foreign-owner limits but cites only S1/Article 12. The missing S2 is correctly retained as `partial_review` with `requested_source_not_addressed:S2`; no full draft or inserted citation is fabricated.
- **Q036:** both IDs are cited and missing-chunk IDs are empty, but `missing_requested_section_count=2`; this comparison/header diagnostic is inconsistent. Q037 likewise reports 2 while only one chunk is missing. Final scoring must continue using actual citations/evidence groups.
- Earlier Q016 wrong law number/missing existing-house requirement and Q017 unsupported contractor exclusion/metadata echo remain unchanged and documented in prefix17 QA.

All **22 frozen hashes** match live files and November 26. No prior benchmark artifacts were edited by QA. This is incremental measurement preparation and limited AI source review, not human legal scoring or semantic/current-validity approval. Q038–Q050 and complete report/score/timing/execution evidence await the final-ready handoff.
