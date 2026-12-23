# Independent prefix preparation — Q001–Q038

**PASS for fixed-prefix measurement/source integrity only. All-50 QA remains pending.** No inference, vendor requests, tests, core/gold/report edits or extra snapshot files were made by QA.

Stable full JSONL bytes were captured in memory against unchanged matching sidecars before filtering Q001–Q038. Exact prefix byte hashes/counts are recorded in `prefix38_qa_hashes.json`. The first 17 answer/debug/attempt/retrieval bytes match the earlier verified prefix exactly; their source-context checks were reused. New Q018–Q038 source evidence, source-page offsets/raw hashes and all 21 context/schema/grammar/budget/source-contract reconstructions pass with saved input-count injection. No tokenizer endpoint was called.

There are **38 ordered answers / 38 unique actual requests**, comprising **36 stop responses and two length failures**. Public statuses: {"needs_human_review": 35, "retrieval_only": 2, "partial_review": 1}. Raw/public totals reconcile to **18,101 input / 8,753 output / 26,854 tokens**, with **zero timeout/unknown-usage requests**. All model identities are the pinned local alias; answer caching remains disabled. Server prompt-prefix reuse reports **9,232 cached tokens across 32 requests**, so this is not a cold-prompt benchmark.

Q003 and Q019 both retain `length`/`response_incomplete` at 1,024 output tokens, return retrieval-only and serve no incomplete raw draft. Request-wall time is retained for failures even when successful `generation` timing is absent; staged totals reconcile to retrieval plus answer-pipeline wall time. Across the combined proofs, **52 structurally checked claims / 71 exact-source quote references** include the preserved partial response. Structure/quote success does not establish semantic entailment or completeness.

Content/diagnostic observations retained without tuning:

- **Q026** answers only 30% initial payment; the requested 70% pre-handover cap, specified foreign-invested seller’s 50% cap and subsequent-payment construction-progress condition are absent despite being in the source. Its short quote does not by itself support the stated 30% proposition.
- **Q037** combines Article 12 ownership timing with Article 19’s foreign-owner 30%/250 limits but cites only S1 (Article 12). The missing S2 is correctly retained as `partial_review`/`requested_source_not_addressed:S2`, with no full served draft and no inserted citation.
- **Q036/Q038** cite both requested sources and have no missing chunk IDs, yet `missing_requested_section_count` remains 2. This comparison/header diagnostic is inconsistent; final frozen scoring must use actual citations and evidence groups, not this count. Q037’s count 2 likewise differs from its one missing chunk.
- Earlier **Q016 wrong law number/missing existing-house condition** and **Q017 unsupported contractor exclusion/metadata echo** remain documented in the 17-record report; the bytes have not changed.

All 22 frozen inputs match live files and the November-20 awake-v2 freeze exactly. The report helper’s “generation/gate changed” comparison wording remains stale and requires a generated-prose correction after completion. No historical benchmark artifacts were edited during this audit.

This is partial measurement preparation and limited AI source review, not all-50 acceptance, human legal scoring or verification of current validity. Remaining Q039–Q050, final scores/summary, complete latency and sleep-window evidence await final-ready notification.
