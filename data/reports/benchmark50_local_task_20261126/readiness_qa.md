# Independent readiness QA — local 50-question run, 26 November 2026

**PASS for readiness; final result QA pending all 50 records.** No additional tests, model requests, vendor calls, private-key reads or product edits were made by QA.

All **22 frozen input hashes** match live files and the November-20 awake-v2 baseline exactly, including restored local detailed policy `aae7c97739446d8e8a579f97c33a32c3d8e363375299b414801028206c50af8a`. All 13 source-snapshot members match live bytes. Wrapper and report-helper hash sidecars match. Existing evidence is eight focused readiness tests PASS in 0.334 s and the cleanup phase’s 189 local regression tests PASS; neither suite was repeated.

The wrapper refuses an existing output directory, verifies an idle model slot before its retrieval memory phase, restores Qwen in `finally`, preserves the web, uses bytecode-off child processes, and writes fresh staged retrieval/generation to `legal_benchmark_50_20261126_local_v17`. Saved slot evidence is idle; saved assertions show temporary caffeinate system/idle protection. Lid closure can still cause sleep, so final timing interpretation requires the completed run’s power-window evidence.

The unchanged runner uses `query_cache_dir=None`, `answer_cache_dir=None`, detailed live answers, and validated broad/conditional source policies. It keeps public answers before private diagnostics, checks checkpoint hashes/ordered prefixes, and refuses ambiguous orphan continuation. Runtime generation remains the pinned local Qwen path; no cloud adapter remains selected. Application caches are off; server prompt-prefix KV reuse is not disabled and must be separately disclosed from raw usage.

The frozen dataset remains 50 IDs, 40 positive questions and ten historical negative labels. Gold is used only for post-generation scoring, not retrieval, gates or prompts. Five historical clarification cases now intentionally take source-supported conditional paths and need separate policy review; no revised semantic gold is inferred. The known Q045 explicit-date/current-phrase conflict and existing content/citation/length defects are retained without tuning. The helper writes readable answers/policy/comparison artifacts and does not change raw answers, frozen gold or CSV scores.

Acceptance is measurement/source-trace integrity, not legal accuracy, semantic completeness or current-law verification. Final request counts, raw usage, failures, source/context contracts, scores and timing remain to be independently reconciled after completion.
