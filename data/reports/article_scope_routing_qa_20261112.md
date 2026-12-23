# Independent QA — article_scope_routing_20261112

Verdict: **PASS with limits** for the tested Article/Clause routing and recorded native v14 source fidelity. This is QA_PASSED, not final project approval. Packaging verification is pending a separate handoff check.

Reviewer: independent QA agent `/root/article_final_qa`; reviewed 2026-11-13. Read `md/AGENTS.md`; no product code changes, corpus/index rewrites, model requests, or paid calls. The only file written by this QA is this report. Skill: `verify-and-stop`.

## Verification evidence

- Independently ran `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest tests.test_article_scope tests.test_retrieval_coverage tests.test_local_generation -v`: **36 tests PASS in 1.682s**, exit 0. Generation and endpoint behavior in these tests use mocks. Coverage includes whole-Article single context/call/cache, specific-Clause isolation, Housing Article 1/Clause 2, membership corruption rejection, source reconstruction, document/version/source-unit boundaries, legacy finite ranking, and gate preservation.
- Inspected root's saved `data/reports/article_scope_tests_20261112.log`: **148 tests PASS in 7.954s**. This is inspected root evidence, not an independent rerun of 148 tests in this review. Root and prior QA reported the earlier full-corpus check of 1,791 parents / 6,405 children / 6,415 vectors; this review does not repeat that whole-corpus scan.
- Independently recomputed all 10 files in the code/test/documentation hash manifest; every SHA-256 matches. Exact values are recorded below.
- Fresh local exact retrieval for the native v14 question plus `build_evidence` produces **byte-for-byte equal evidence objects** to v14, no rejected sources. Parent `land_law_2024_article_45_1__article_parent_2fc040708437` has 5,030 characters, 12 source spans, nine accepted members (intro + Khoản 1–8), continuous offsets 0–5,030, each text slice equal to its indexed child, and `vector_index=None`. `build_evidence` validates source spans and the raw PDF hash. Source PDF SHA-256: `2558044082ee768192a311aee548eb9fae4daada546013aa5181eb91c8842637`.
- Rebuilt the plan locally using the recorded token count as an injected counter (no endpoint call). It yields one batch / one piece / no synthesis groups; the entire 5,030-character source occurs exactly once in the prompt. Batch context, schema, grammar, and anchor mapping hashes exactly match native evidence. Batch context SHA-256: `d33ef2e8889033b222eab7c79c6bf2cb036e4ad62ac831569921c0f1538caaf9`; schema `644b838d65679bd1a2c44134cda49ebcfac260b3262f983a53b66fc52c74651c`; grammar `75cb2187ebacbcbf47ad8f81e4bfd81042548882c1b0f4ec335ab0d71b6df555`; mapping `a1555c03d5ea270b76285f7a6cb166caf88335293c5286a2dc550597a3c96910`.
- Native audit has exactly one `request_attempt`, then one result. Removing audit-only timestamp/diagnostics yields the saved result exactly. Its one raw diagnostic response contains exactly the eight saved claim texts, finish reason `stop`, input 1,879 / completion 1,180 / total 3,059 tokens, requested output budget 4,096. Generation elapsed 266.7004079899925s; total 267.4963652489969s. Planned input + budget + 64 reserve = 6,039 < 8,192. There is one complete source excerpt at offsets 0–5,030, one model context, eight ordered paragraphs, and no assembly/synthesis request. Token usage/timing are validated as consistent recorded native evidence, not remeasured inference.
- Independently compared saved replay and replay audit: cache `hit`, zero generation requests, generation time 0, eight claims and full evidence identical to v14, total 2.165608840994537s. This review inspected replay evidence; it did not initiate another replay.

## All eight claims against source

Every claim cites S1; each quote is inside the corresponding member's exact offsets. Manual full-text comparison and a normalization comparison (strip numbered clause prefix and printed gazette header/footer, collapse whitespace) show Khoản 2–8 match their source wording exactly. Khoản 1 only changes “sau đây:” to “sau:”; no condition, alternative, or exception is removed.

| Claim | Verdict | Source fidelity checked |
|---|---|---|
| Khoản 1 | PASS | All five conditions a/b/c/d/đ; all four certificate alternatives: land-use-rights certificate; house-ownership-and-residential-land-use-rights certificate; land-use-rights/house-ownership/other-land-attached-assets certificate; land-use-rights/land-attached-assets certificate. Preserves certificate exceptions for inheritance, agricultural consolidation/exchange, gift to State/community, khoản 7 Điều 124 and điểm a khoản 4 Điều 127; preserves dispute resolution, enforcement, term, and interim-measure scopes. |
| Khoản 2 | PASS | Developer transfer of rights with technical infrastructure in a real-estate project retains khoản 1 and additional Real Estate Business Law/Housing Law conditions. |
| Khoản 3 | PASS | All three additional cases preserved: annual-rent State lease asset/lease-right sales → Điều 46; agricultural land exchange → Điều 47; minority individual's rights under khoản 3 Điều 16 → Điều 48; retains khoản 1 linkage. |
| Khoản 4 | PASS | Inheritance recipient keeps all four certificate alternatives listed in Khoản 1, plus the alternative of eligibility for issuance of the land-use-rights/land-attached-assets certificate. No automatic certificate requirement substituted for eligibility. |
| Khoản 5 | PASS | Applies to an authorized delay or recorded debt of financial obligations; completion must precede the exact listed rights. Retains “được chậm” and “được ghi nợ”; does not add inheritance to this list. |
| Khoản 6 | PASS | Economic organization receiving agricultural rights needs district People's Committee acceptance. All five plan items retained: location/area/purpose; agricultural production/business plan; investment capital; land-use term; land-use schedule. |
| Khoản 7 | PASS | Non-direct agricultural producer acquiring paddy rights above Điều 176 limit must form an economic organization and have the Khoản 6 plan approved by district People's Committee. The inheritance-line exception is restricted to gift recipients (“người nhận tặng cho”), not transfer recipients or inheritance generally. |
| Khoản 8 | PASS | All three prohibition categories retained. (a) Economic organizations receiving protective/special-use forest rights from individuals, with only the stated approved-planning land-use-conversion exception. (b) Nonresident individuals receiving residential/other land in protective forest, strict-protection subzone, or ecological-restoration subzone of the special-use forest. (c) All seven listed entity types for which law disallows transfer/gift receipt. No extra exceptions or narrower entity/activity scope added. |

## Limits and unresolved work

No source-fidelity or routing defect found in the reviewed version. The native answer remains `needs_human_review`, `semantic_support=not_verified`, and `coverage_verified=false` in the saved machine output; this QA does not rewrite those fields. This PASS is an independent source-fidelity review of the recorded v14 answer, not an automatic semantic guarantee for future answers, a legal interpretation endorsement, or verification of current legal effect. Source metadata retains `source_original_unverified` / legal status `unverified`; accepted chunk quality does not imply current legal validity. The answer largely restates source clauses; referenced articles/laws are not independently explained here. One CPU timing is not a performance benchmark. No new 50-question benchmark was run (50-question fixture output in the test log is not such a run). Long-Article lossless splitting is covered by existing behavior/tests rather than a new long native inference in this QA.

Final package creation/extraction and package hash verification remain for the Leader's separate handoff step. The hashes below identify the exact reviewed snapshot; later report/task/metrics status updates must be tracked by the package manifest.

## Exact SHA-256 snapshot

### Code, tests, documentation manifest (10/10 match)

- `src/retrieval/legal_retriever.py`: `cd267cb810a2122f907e5c3db02f09b49688792c06c5962ebe8ca870c06ef383`
- `src/generation/legal_answer.py`: `2a39308a26c3647e737476932965ed1eaf67c4cc25dcfa2b2e312d527737ea8a`
- `src/generation/detailed_pipeline.py`: `2a4a313a8d4cde92bd59ee6d493a8aef7d74b4847dcb7c9ced5ba29d0a2d1252`
- `src/generation/qwen38_client.py`: `ca1f6d2d0f1d19bb952117ca8bc6178d5bd2ed81ab71424791c89db3d76cf788`
- `scripts/chat_legal.py`: `7d572a80b31310e6e5df27961960d009084e19adb8adcf72adabc8bb27956c12`
- `tests/test_retrieval_coverage.py`: `20adb95a6803b750eab6e1dabe1370e52cdcbb6cc6098e94d1a70fccee203286`
- `tests/test_article_scope.py`: `399e6abd68fe661008ec9e9e9bc1243eb15c2fbb1d30c4f2b6395a1b8abaf90c`
- `tests/test_local_generation.py`: `42d821e4b2d020d8e3d93c8be6d6e6a94622193d355f7d372e3ce422d3a224d0`
- `tests/test_terminal_chat.py`: `ad7f949b7e49ad2fca5e58b3b46e0ecdace282cf2626543290700bab18ec8c62`
- `md/README_LOCAL_RAG.md`: `b459c523ab0ee900a071e2f56c9b3dc55cf5ca5c1002d5249b5a8402e948ae5f`

### Reviewed artifacts and clean-page source

- `data/reports/article_scope_article45_v14_20261112.json`: `a461cf62610fc509a62f407fd6dff31f57def4785267efeb2cf505b69355f2bf`
- `data/reports/article_scope_article45_v14_20261112_audit.jsonl`: `aa396dcd0c3821273431224744f4f37e06312f1bd2124a6c2da03081464fe725`
- `data/reports/article_scope_article45_v14_replay_20261112.json`: `19e48ab34d933a870d7c12ab7b04989dc90ce8220a0698d3f921682a37ebef7e`
- `data/reports/article_scope_article45_v14_replay_20261112_audit.jsonl`: `4636b32ad243e4746d8e127de907e9f75a9b026705c2a0b77ca76a44b575f40a`
- `data/reports/article_scope_routing_hashes_20261112.json`: `265ebc6126107a6b04f3e7a85aa667b1ec909e0ec1f30972f22471973948c073`
- `data/reports/article_scope_routing_20261112.md`: `b57dfde3eccb169bc24fa54de494cf330f382b4a1586d5cebc33119a67131dfa`
- `data/reports/article_scope_routing_task_20261112.json`: `951d531ac0c713bdd8fa90dc232b5e324677cfbbb045ea444a339db912448c7d`
- `data/reports/article_scope_routing_metrics_20261112.json`: `fca2f410a6545d4493d94f63eabfe63232bd6925df3f949ff946618287771c48`
- `data/reports/article_scope_tests_20261112.log`: `6ec62e005320ebe06ef730a01c1e7ef8471eed6f6b8b99feacf3320bf63db01e`
- `data/interim/pages_clean.jsonl`: `e777e9710e17d93363e2588dde8b25a73519bf3b0fa5804b05a6dcffb21904ff`
