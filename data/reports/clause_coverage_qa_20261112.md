# Independent QA — clause coverage, 12/11/2026

Reviewer: `answer_speed_qa`. QA did not modify source code or call a model, Docker or the network.

## Final verdict

- **Final v6 safety rollback: technical PASS.** `.venv-embedding/bin/python -m unittest discover -s tests` — **122 tests passed in 4.116 seconds**.
- **Experimental whole-Article45 integration: FAIL.** The last v5 trial returned HTTP 500 after 472.653 seconds of generation waiting (473.657 seconds total), with no served draft.
- **Final rollback's full-Article45 runtime and legal content: NOT_VERIFIED.** No further model run was made after the rollback. The requested complete Article45 answer remains **BLOCKED**, not accepted.
- All seven frozen-file hashes match current tested files. `clause_coverage_safe_20261112.tar.gz` contains exactly those seven files plus the matching hash manifest; every archived file hash and the archive's saved SHA-256 match.

## Final safety rollback evidence

- All nine original Article45 sources were revalidated unchanged. Required substantive sources are S2–S9, corresponding to clauses 1–8; S1 is introductory.
- The active detailed request uses the previously established ordinary source/short-quote schema. The experimental per-claim client API and tuple/claim-branch schema were removed. Comparing current POST JSON with the pre-experiment client using the same messages, quote choices and budget yields identical bodies.
- The per-clause prompt and post-validation remain. Replaying the actual earlier three-claim answer reports 9/9 input processing versus 3/8 required answer coverage, returns partial review, exposes no complete draft and writes no complete-answer cache.
- Missing sources, duplicate claims, wrong order and wrong headers do not satisfy the complete-answer contract. A complete eight-source provider stub can be cached and reused without generation; this is a structural test, not legal-content proof.
- Explicit user groups retain their grouped contract with required-source coverage. Non-whole detailed contexts and legacy request bodies retain previous behavior.
- Count and generate use the same final ordinary schema and planned output budget. The independently exercised 2033 input + 1999 output + 64 reserve totals 4096 tokens. Detailed timeout is 600 seconds, standard timeout 120 and token-count timeout 10.
- Cache policy v6 invalidates experimental contracts. Terminal output distinguishes processed input sources from mandatory answer citations.

## Recorded native outcomes

| Attempt | Observed result | QA interpretation |
|---|---|---|
| Original 1024-token response | Truncated; no usable draft | Runtime/output failure |
| Adaptive ordinary response | Normal JSON, but only clauses 1–3 | Semantic completeness FAIL; cache quarantined |
| First tuple trial | 360-second timeout | Runtime FAIL; legal content not verified |
| 600-second tuple retry | HTTP 500 after 359.229 seconds | Backend PEG-native format FAIL |
| Tiny two-source v5 smoke | Normal completion, 120 input / 72 output | Tiny format case PASS only |
| Final full v5 trial | HTTP 500 after 472.653 seconds | Integration FAIL; no served draft/cache |

The saved backend logs confirm malformed PEG-native output, including duplicated `claims` keys and long quotes outside the intended enum. A successful tiny smoke did not establish full-Article45 compatibility.

`clause_schema_smoke_20261112.py` is historical v5 code and is not a current runnable client example. Its preserved exact HTTP body, `clause_schema_smoke_20261112_request.json`, independently reproduces the actual result's request SHA-256: `9ff6831fa40b9184b5f633abf1dfb605396e5f931e61351be038af1083724651`.

The failed 600-second tuple request retained all nine sources and budgeted 2197 input + 1835 output + 64 reserve = 4096; HTTP 500 was not a 600-second client timeout. The final v5 failure likewise produced no revised complete claim set for legal acceptance.

## Legal-content limits

Full Article45 review still requires all eight clauses, including all five plan elements in clause 6. Clause7's inheritance-line exception belongs to its specified gift-recipient/rice-land case and must not migrate to clause8(b)'s forest-area restriction. Clause5's listed financial-obligation operations must not be extended to inheritance. Required citation IDs alone cannot prove these conditions or exception scopes were preserved.

No full-Article45 legal-content PASS, speed improvement or general legal-accuracy acceptance is justified by these attempts. Further long model runs and repair cycles were stopped after the agreed limit.
