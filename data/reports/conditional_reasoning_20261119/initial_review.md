# Initial independent QA — FAIL pending repairs

Task: `conditional_reasoning_20261119`; reviewer `/root/article_final_qa`, 20/11/2026 local date. Read-only implementation review; no inference or product edits. Observations below precede the Leader's repair freeze.

## Verification

`PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests` (localhost test permission granted): **181 tests in 11.588s; FAIL, 2 failures and 3 errors**. Fixture benchmark output is not a new model run.

## Must fix

**COND-001 — scope validator trusts self-consistent claimed branches without enforcing the original ambiguity.** Reproduced with real accepted sources and no model call:

- Query `Theo khoản 1 Điều 9 Luật Đất đai 27/2023/QH15, đất được phân nhóm ra sao?` legitimately recovers Land and Housing branches. Removing Housing from both results and conditional candidates still yields rejected=[] and answerable. Conflict branch completeness is not independently checked.
- Attach matching candidate metadata for a valid source to the bare query `Khoản 1?`: gate becomes answerable despite normal no-information recovery being closed.
- A valid Housing Article 3 Clause 1 source plus matching missing_article metadata can pass for `Khoản 1 về bản đồ địa chính theo Luật Đất đai 31/2024/QH15 là gì?`. The source itself is authentic, but outside the original known document scope.

Fix: validate recognized reason, original ambiguity/topical-information policy, known original document constraints and required conflict branches independently of the supplied context. Matching source IDs alone must not authorize recovery.

**COND-002 — short decree constraint lost in normal recovery.** Query `Khoản 1 về bảo vệ môi trường theo Nghị định 96/2024 là gì?` returns decree101 Article13, decree102 Articles19/20, Housing Article69 and Land Article175; gate answerable, no rejected sources, and no source from requested decree96. Recovery extracts full DOCUMENT_NUMBER but omits the SHORT_DECREE form already recognized by strict parsing. Preserve that known scope; if no supported source exists in it, stay closed.

**COND-003 — same-Article multiple-clause selection stays closed incorrectly.** `Khoản 1 và khoản 2 Điều 5 Luật Đất đai 31/2024/QH15` returns no_candidates/missing_reference_pair because parsed filters.clause=1 restricts allowed rows before selecting both pairs. Clear only the global clause filter when selecting explicit pair sets, while preserving document/version/article bindings. Failing test: `tests.test_conditional_reasoning.ConditionalReasoningTests.test_both_citation_orders_and_multiple_clauses_bind_correctly`.

**COND-004 — incomplete evidence raises instead of failing closed.** `_explicit_coverage` indexes row['document_id'] without validation. Three subcases of `tests.test_legal_pipeline.PipelineTests.test_broad_mode_never_opens_invalid_or_specific_missing_evidence` raise KeyError: `Khoản 2 Điều 5?`, `Điểm b khoản 1 Điều 5?`, `Điều 6?`. Reject invalid scope metadata without raising or opening the model path.

## Test expectation update

The second failure is `tests.test_retrieval_coverage.CorpusExplicitCoverageTests.test_unbounded_does_not_bypass_ambiguous_temporal_or_complex_reference_gates`: default search_for_answer now intentionally recovers `Điều 45 quy định gì?`. Preserve the old strict assertion through search()/allow_conditional=False and add separate positive recovery assertions; do not restore the obsolete default-answer expectation or rewrite historical benchmark labels.

The Leader acknowledged these failures and is implementing repairs. Cross-document explicit-pair support is also evolving and requires its own binding review after freeze. Native calls should wait for the repaired focused/full gates. This report is not final QA approval.
