# Independent QA: per-clause Article 45 generation

Task: `per_clause_speed_20261112`. Reviewer: independent QA agent, read-only source review under `md/AGENTS.md`; code-review method: `ponytail-review`. No source edits, Docker commands, inference requests or external legal-status checks were performed by QA.

## Current verdict

**Final v12: PASS for the assigned finite Article 45 content, structure and single-trial latency criteria. V11: FAIL, superseded and quarantined.** V12 preserves all material content of the eight supplied clauses and completes in 373.126 seconds, 24.26% less than the 492.642-second v9 baseline. Code/cache/default tests pass. This is independent AI comparison to supplied legal sources, not human legal approval, confirmation of current legal effect or a general performance/accuracy guarantee. Production semantic flags correctly remain `not_verified`.

## v11 versions reviewed

- `src/generation/detailed_pipeline.py`: `279d65cde9d6feb882d862a6aa83b2f98f64ad481dd2c1a0c5c18196d4be05a3`.
- `src/generation/qwen38_client.py`: `68a3bf40068e110571bfe1376232d9aa14ef42befcb8af04d5d162b9b62fb92e`; unchanged from before-task checkpoint.
- Pilot: `data/reports/per_clause_first_pilot_20261112.json`, SHA-256 `4cff8502ed0043db18d5b80e5d642bf688a08686e5ed3a50efe649db797a7a84`.
- Comparison source: actual S2 evidence in `data/reports/wide_answer_article45_v9_20261112.json`, SHA-256 `76cef1dc3a54e6af61c6603cd53d35958df43d52a450835e06549bce9f0dc2c0`.
- Changes compared against `checkpoints/per_clause_speed_before_20261112.tar.gz`; connected callers, citation checker, cache helpers, CLI renderer and relevant README inspected.

## Independent pilot comparison

The pilot's original `paragraphs[0]`, after removal of its `Khoản 1:` heading, equals actual S2 in full after whitespace normalization, removal of the source's leading `1.` and removal of the printed Công báo page marker. This comparison uses the entire source body, not the assigned citation or short anchor.

All five conditions (a, b, c, d, đ), all four certificate forms, inheritance, agricultural consolidation/exchange, gifts to the State and communities, references to Article 124(7) and Article 127(4)(a), resolved-dispute alternatives, enforcement restrictions and interim emergency measures are retained. No overview or different clause replaces Clause 1. The source body's legal wording is preserved; the page marker is not legal substance.

Pilot request contains only substantive S2 followed by background intro S1; its grammar forces one `Khoản 1:` paragraph. Structural check explicitly retains `semantic_support=not_verified`, `citation_origin=assigned_from_requested_section`, `quote_origin=source_anchor`.

Recorded pilot: 936 input tokens, 2048 output budget, 306 completion tokens, stop finish, 113.985187 seconds, zero reported prompt-cache tokens. This establishes no whole-article latency result.

## Code, cache and defaults

PASS for the intended explicit whole-article path:

- Required sections derive from source metadata. Narrow clause/point requests and custom grouped answers retain their existing paths.
- Each normal batch has one substantive clause. The intro is preserved once, after Clause 1 as background. The oversized-source path retains offsets and declines full assembly when multiple fragments no longer match one paragraph per requested clause.
- Compact grammar fixes paragraph count and header; parser rejects duplicates, extra keys, empty bodies and wrong headers. Anchors must match the actual source/excerpt. These are structural/provenance checks, not proof of legal meaning.
- Local assembly preserves each checked model paragraph string in requested metadata order. No final LLM synthesis or output slice applies to this path.
- Compact requests receive 1024 output tokens, or 2048 when substantive source text exceeds 1200 characters; other wide requests retain 4096. Context accounting includes output and 64 reserved tokens. Configured deployment is 8192 context, pinned local Qwen3.5-4B Q4, four CPU threads, one slot. Legacy transport retains 384 output tokens and its prior timeout; detailed timeout remains 600 seconds per request.
- Policy v11 and source/context/schema/grammar/mapping/model/index identities separate cache contracts. Cache hits recheck every raw part, recompute exact ordered assembly and reject a different cached final string. Missing, malformed, failed and partial parts cannot become a full-answer cache record. Atomic cache replacement remains in use.
- The aggregate `answer_output_token_budget` is the sum of per-request budgets (9216 expected for this Article 45 source), not a global output cap.
- The renderer identifies assigned sources and explicitly requests source comparison. Production semantic flags remain `not_verified` even when all source IDs and headings pass.

No blocking code finding was found for the assigned single-query local CPU scenario. Multi-user load and long arbitrary articles were not performance-tested.

## Independent tests

`PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v`: **133 tests PASS**, 3.963 seconds. This ran on core SHA `b8f240560e1cc9de34b41c0a6049851e86656f859a3e918f38b2716484b7bfe9`.

Root then added only aggregate output-budget metadata. QA inspected the delta and independently ran `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest tests.test_detailed_generation -q`: **32 tests PASS**, 0.181 seconds, on the current SHA above. Tests cover eight isolated clauses/nine lossless sources, raw-text preservation, cache replay and forged partial/reordered cache rejection, failed-clause retention without caching, context limits, legacy/default/grouped paths, and the fact that citations cannot verify exception scope. No real model was called.

## Actual v11 result: FAIL

Artifact: `data/reports/per_clause_article45_v11_20261112.json`, SHA-256 `dc6eb82784b492c330462c743488ada748484d9e3a110a0ccc44afd9187305a0`. Its audit contains eight source-batch attempts and the final result. `data/reports/rejected_per_clause_v11_cache_20261112.json` preserves the quarantined raw parts and local assembly for independent comparison.

### Must fix

1. **Clause 7 expands the gift-only exception to transfer recipients.** Source S8 says `trừ trường hợp người nhận tặng cho là người thuộc hàng thừa kế`. Generated Clause 7 says `trường hợp người nhận là người thuộc hàng thừa kế` and removes the conditions for that general recipient. This can wrongly exempt a person receiving a transfer merely because they belong to an inheritance rank. Preserve both the gift transaction and inheritance-rank recipient restriction, and preserve exemption from the complete entity/plan/approval requirement. Severity: high. Reproduce by comparing public claim 7 or raw part 7 with source S8.
2. **Clause 5 changes permission and adds an unsupported exception.** Source S6 covers persons `được chậm thực hiện nghĩa vụ tài chính hoặc được ghi nợ`. The generated clause says `bị chậm` and adds `ngoại lệ duy nhất` for persons who have paid or have no obligations. The source has no such exception text; those persons are outside the stated antecedent. The wording also says `bất kỳ quyền nào` before an enumeration that excludes inheritance, risking a wider obligation than the specified transactions. Preserve authorized delay, the exact transaction scope and the source's actual conditions without inventing an exception. Severity: high. Reproduce by comparing claim/raw part 5 with S6.
3. **Latency target not met.** Uncached v11 took **619.924292 seconds** end to end (618.576238 seconds model generation), versus **492.641707 seconds** for v9. This is **127.282585 seconds slower, +25.84%**. It used 5323 prompt tokens and 1790 completion tokens, versus v9's 2197/1268. The runtime identity in both result artifacts is identical. This measured result cannot support a speed-up claim.

Clause 2 also adds an unsupported purpose statement about legal/project feasibility and participation of management agencies. Clauses 3 and 4 add unnecessary commentary about what their own clauses do not cover. These additions show why structural validity does not establish source-only fidelity.

### Actual structural checks: PASS

- All nine full source texts are byte-for-byte identical to corresponding v9 source texts. Planned offsets cover each full source, including the intro; first batch is substantive S2 followed by background S1.
- Eight unique clauses are returned in order, with no failures and eight requests. No model synthesis request appears.
- Every public paragraph exactly equals its corresponding original paragraph in the quarantined raw model part. Cached local assembly exactly equals those eight original strings in order. No final truncation occurred.
- Batch `(input, output budget, input+output+64)` values are: `(936,2048,3048)`, `(550,1024,1638)`, `(715,1024,1803)`, `(641,1024,1729)`, `(560,1024,1648)`, `(593,1024,1681)`, `(588,1024,1676)`, `(740,1024,1828)`. Every request fits 8192. Aggregate output capacity is 9216.
- `answer_cache=miss`; eight model requests occurred. The failed semantic draft was cached after structural checks, as expected from the documented nonsemantic cache policy, and root quarantined it after content review. This is not evidence that structural cache validation verifies legal meaning.
- Clause 1 reproduces all material source text. Clause 2 retains its core additive laws. Clause 3 retains its three source cases and cross-references. Clause 4 retains all four certificate forms and certificate eligibility. Clause 6 retains district acceptance and all five plan contents. Clause 8 retains its three groups, prohibited land/transaction scopes and planning exception; its residency wording is awkward but includes the source's nonresident prohibition. None of these passes repairs the Clause 5/7 failures.
- Public semantic flags remain `not_verified`, with assigned citation/source-anchor origins. `needs_human_review` and `answer_complete=true` only establish the documented structural state.

### Limits of the time comparison

Both artifacts report the same pinned model/server/application/index identities and the same nine source texts. V11 has an application answer-cache miss and actual eight model requests. This is one local CPU trial with a longer generated answer, not a controlled repeated benchmark; operating-system swap, server token-cache state and concurrent host load were not independently measured by QA. The acceptance threshold nevertheless fails directly for this trial. Quarantined semantic output must not be restored merely because it has all source IDs.

## v12 compact-prompt revision and targeted pilots

Independent delta review against `checkpoints/per_clause_v11_before_short_prompt_20261112.tar.gz`: **PASS**. Detailed pipeline SHA-256 `bc6c1123dda9012838903057f423ef14393a46d4a9ea5783c35755b3ddf93168`; detailed tests SHA-256 `0c9cf577810454fc1ab1c3467608b0e6668068b96396576ec1b41353b2360b06`.

V12 shortens only the isolated-clause system instruction and source descriptor, removes the whole user question from each isolated request, preserves every `piece.text`, and keeps noncompact/grouped prompt bodies. It explicitly disallows invented purposes, exceptions and unsupported conclusions while requiring full preservation of source scope. It adds no Article 45-specific legal wording. Policy changes to v12, so structurally valid v11 cache output cannot be silently reused. Grammar, anchors, budgets and local ordered assembly are unchanged.

Independent `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest tests.test_detailed_generation -q`: **32 tests PASS**, 0.272 seconds. Independent final v12 `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -q`: **133 tests PASS**, 4.084 seconds. Root also separately reports its full suite passed.

Artifact `data/reports/per_clause_short_pilots_20261112.json`: **Clause 5 PASS, Clause 7 PASS**. Each original output body equals its entire actual source body (S6/S8 in the v9 evidence) after only whitespace normalization and leading label removal. Clause 5 retains authorized delay and the exact enumerated transactions, with no invented exception. Clause 7 retains the gift-only inheritance-rank exception after the complete organization/plan/district-approval requirement. This is direct full-body comparison, not a citation-only assessment.

Clause 5: 226 prompt tokens, 79 completion tokens, 35.873883 seconds. Clause 7: 254 prompt tokens, 103 completion tokens, 32.294111 seconds. Both finish with `stop`, report zero cached prompt tokens and retain `semantic_support=not_verified` in production checks. Planned full-run prompt total is 2629 and aggregate output budget remains 9216.

## Final actual v12 result: PASS

Artifact: `data/reports/per_clause_article45_v12_20261112.json`, SHA-256 `a3ceb64c3d3e4905553e594d3189f27ae457ac569d73f7215827012cd91ef0cf`; audit: `data/reports/per_clause_article45_v12_20261112_audit.jsonl`. Current detailed source hash remains the independently tested `bc6c1123dda9012838903057f423ef14393a46d4a9ea5783c35755b3ddf93168`.

### Full-body legal comparison: PASS for all eight supplied clauses

QA read all eight original generated paragraphs and compared them with their entire corresponding source bodies. Clauses 1, 2, 3, 4, 5, 7 and 8 equal the source in full after only whitespace normalization, label removal and printed Công báo page-marker removal. Clause 6 changes only the source's `. Phương án` to `; phương án`; every legal term and list item remains. No missing condition, shifted exception or unsupported legal statement was found in v12.

| Clause | Independently verified material content | Result |
| --- | --- | --- |
| 1 | Five conditions, all four certificate forms, every certificate exception, 124(7)/127(4)(a), resolved disputes, enforcement and interim-measure restrictions | PASS |
| 2 | Serviced project land investor transfers add Real Estate Business Law/Housing Law conditions to Clause 1 | PASS |
| 3 | Annual-rent asset/lease-right case (46), agricultural exchange (47), ethnic-minority individual rights (16(3), 48) | PASS |
| 4 | Inherited rights: four certificate alternatives or eligibility for the specified certificate | PASS |
| 5 | Authorized financial deferral/debt recording; completion before the exact enumerated transactions; no invented exception or inheritance addition | PASS |
| 6 | Economic organization receiving agricultural land; district acceptance; all five plan contents | PASS |
| 7 | Non-farming individual, paddy land above 176 limit, economic organization and Clause 6-content plan/district approval; gift-only inheritance-rank exception after the entire requirement | PASS |
| 8 | All three prohibited-recipient groups, exact forest/residency/transaction scopes, approved planning-based change-of-purpose exception and full subject list | PASS |

This result establishes fidelity to Article 45 as supplied. It does not supply or verify the substantive text of the cross-referenced Articles 16, 46–48, 124, 127 or 176 or the other named laws.

### Source, request, assembly and cache evidence: PASS

- All nine full source texts are byte-for-byte identical to the v9 baseline. QA recreated the current planner using the recorded source texts and an inert local counter; all eight recreated message SHA-256 values equal the actual recorded batch context hashes. Each request has exactly one substantive clause (S2 through S9); S1 is preserved once after Clause 1 as background. Reconstructed source bytes and recorded full offsets cover all nine sources without loss.
- The audit contains exactly eight source-batch attempts and eight original raw answers. Every answer finishes with `stop`. Each raw payload reports zero cached prompt tokens. No model synthesis request occurred.
- Each original raw model paragraph exactly equals the public claim text. The order is Clause 1 through Clause 8. No model rewrite, paragraph edit or final slice occurred in local assembly.
- Actual cache `.cache/legal_answers/f1c9e1ab8836eeff9c6b3d14ee38737bccc14dd3545de3c5469aa6ffb98c9322.json`, SHA-256 `37d366a2ee991a9ff68dfc7c6c1a678961c21cf35486a64202eb7a07fb51bf50`, has policy v12. Its eight raw paragraph strings exactly equal the public claims, and its stored local assembly exactly equals those originals in order. Its assembly digest equals the public result's digest. Independent cache-hit/corruption/partial-failure unit tests pass; final actual CLI replay was independently checked below.
- All nine sources are processed; eight required sections are present; no batch/excerpt failed or remains unprocessed. Intro S1 is not falsely cited as a substantive paragraph.
- `(input, output budget, input+output+64)` values: `(580,2048,2692)`, `(216,1024,1304)`, `(381,1024,1469)`, `(307,1024,1395)`, `(226,1024,1314)`, `(259,1024,1347)`, `(254,1024,1342)`, `(406,1024,1494)`. All fit 8192; aggregate output capacity is 9216, exceeding the old global 2048 constraint.
- `semantic_support` and `semantic_coverage` remain `not_verified`; assigned citation/anchor origins remain explicit. Source-check PASS in this report is separate from those automated structural fields.

### Latency acceptance: PASS for this one uncached case

V12: **373.125663 seconds** end to end; model generation **371.814038 seconds**; 2629 prompt and 1223 completion tokens. Application answer cache is a miss and eight actual model calls are recorded; all eight raw payloads report zero cached prompt tokens. V9: **492.641707 seconds**. V12 saves **119.516044 seconds, 24.2602%**, with the same nine source texts and matching runtime/index identities. The model is the pinned local Qwen3.5-4B Q4 deployment with 8192 context/four CPU threads/one slot.

The baseline lacks required visible clause headings while v12 includes them; both cover all eight legal source bodies under independent review. This is a finite, same-source-scope comparison, not a claim of identical wire output or broad benchmark speed-up. Host swap and concurrent load were not independently controlled. V11 is a failed semantic candidate and must not be used as the quality-equivalent timing baseline.

### Final handoff

**Handoff package and actual cache replay: PASS.** QA independently inspected `data/reports/per_clause_article45_v12_cache_20261112.json` and `_audit.jsonl`: cache hit, **zero generation requests**, zero generation timing and **1.840111 seconds** end to end. The audit contains one final-result row and no request-attempt events. Claims and rendered draft are byte-identical to the uncached result; assembly and coverage are identical. This is a cache-path measurement, separate from the uncached latency result.

`checkpoints/per_clause_speed_v12_20261112.tar.gz` SHA-256 is **`ec4d111cd2db0d95e7b7dff8bf68751f645c6f34f0bf5ef6b788b46f89fa5a0c`**, matching its `.sha256` sidecar. QA checked all eleven entries: exactly the ten files in the final hash manifest plus `data/reports/per_clause_speed_hashes_20261112.json`, no duplicates or additional entries, all regular files. Each entry equals its current workspace file byte for byte; all ten content hashes match the packaged manifest, and the packaged manifest equals the current manifest. Frozen core/client hashes remain the tested versions. Documentation-only changes do not change the reviewed source.

The ten packaged source/config/test/documentation files are: `src/generation/qwen38_client.py`, `src/generation/detailed_pipeline.py`, `tests/test_detailed_generation.py`, `tests/test_local_generation.py`, `scripts/chat_legal.py`, `tests/test_terminal_chat.py`, `compose.local-rag.yaml`, `scripts/prepare_local_qwen.py`, `models/local_qwen35_manifest.json`, and `md/README_LOCAL_RAG.md`.

QA also checked `data/reports/per_clause_speed_metrics_20261112.json` and `per_clause_cache_evidence_20261112.json` against actual result/audit values. `per_clause_article45_v12_readable_20261112.md` preserves every original paragraph body and citation, rendering the existing clause prefix as a Markdown heading. It adds no legal content.

No code blocker or required QA action remains for this finite acceptance; root may present the package for the project's Director decision. The report preserves the failed v11 findings so the incorrect draft is not mistaken for a passed release. This handoff remains limited to one Article 45 case, independent source comparison and the tested structural/cache behavior. It grants no general legal, current-validity, production-load or benchmark claim. No additional inference was performed by QA.

## Checklist for any revised actual run

Review must compare all eight original generated paragraphs to actual full source bodies, including these material rules:

1. Clause 1: all five conditions, four certificate forms and every exception/reference above.
2. Clause 2: investor transfer of serviced project land adds Real Estate Business Law and Housing Law conditions to Clause 1.
3. Clause 3: additional conditions for annual-rent attached-asset/lease-right transactions (46), agricultural land exchange (47), and relevant ethnic-minority individual land rights (16(3), 48).
4. Clause 4: inherited land rights may be exercised with any listed certificate or eligibility for the specified certificate.
5. Clause 5: deferred/recorded financial obligations must be completed before the enumerated transactions; inheritance must not be added to that enumeration.
6. Clause 6: economic organizations receiving agricultural land transfers require district approval of an agricultural land-use plan with all five contents.
7. Clause 7: non-farming individuals acquiring paddy land above Article 176 limit require an economic organization and the Clause 6-content plan with district approval. The inheritance-rank gift-recipient exception must cover the entire requirement, not merely approval or entity formation.
8. Clause 8: each prohibited recipient group and each land/transaction scope, including the approved planning-based land-purpose-change exception in (a), the resident/location restriction in (b), and the complete subject list in (c).

The full artifact must also establish nine original source texts preserved, eight unique ordered paragraphs unchanged by assembly, eight requests with no model synthesis, no failed batches, valid context budgets, actual cache conditions and end-to-end time below the 492.641707-second v9 baseline. A timing result alone cannot pass legal completeness.
