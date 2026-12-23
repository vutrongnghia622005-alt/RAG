# Independent native v16 review — FAIL / change approach

Reviewer `/root/article_final_qa`, 20/11/2026. No inference or product edits by QA.

**FAIL for conditional branch/source isolation.** The 185-test technical gate passed, but the actual two-source conflict answer does not satisfy the source-bound interpretation requirement. A separate isolation task and new acceptance proof are appropriate; do not relabel v16 as accepted after the three repair cycles.

## Reproduced actual failure

Query: `Theo khoản 1 Điều 9 Luật Đất đai 27/2023/QH15, đất được phân nhóm ra sao?`

- S1 is Land Law31/2024, Article9 Clause1, containing only the land-classification rule. The first generated claim cites **only S1** but includes an embedded second conditional heading for27/2023 and a full explanation of housing ownership/certificates from S2. This is cross-branch content attributed to the wrong source.
- The second claim is headed27/2023 correctly but calls it **“Luật Đất đai 27/2023/QH15”** inside its body. Correct law-number metadata and a forced initial header did not prevent the erroneous title-number pairing.
- Citation structure reports needs_human_review with no errors and source_anchor assignment. It verifies source anchors, not the content-source relationship of the entire claim.
- One actual request; **532 input /1,066 output /1,598 total tokens**; total201.543s. Public/raw/retrieval artifacts remain unchanged.

The earlier v16 single-source conditional probe retains30%/250 and no instruction echo, but its extra interpretation of points b/c as a transaction list and its aggregation statement still require source review. V15 echo and cancelled conflict evidence remain separate. The generic reasoning probe is pending and cannot repair this conditional failure by itself.

## Minimal acceptance for a narrow isolation task

1. Spy each generation call: one complete candidate source and a canonical candidate-scoped question, without peer-candidate payload or the original incorrect law title/number. Keep the original user question in public/audit trace. Authentic cross-references inside the source must remain intact.
2. N alternative candidates produce isolated candidate calls and deterministic assembly, with correct global citation IDs and canonical “Nếu…” headers; no model synthesis mixes alternatives. One whole Article still gets one context/call when it fits. Explicit, unambiguous multi-source comparisons keep their joint reasoning path.
3. Include a deliberately contaminated/failing mock branch. It must not become a complete cached answer; preserve a labelled partial result. Test peer heading/document identity and instruction-echo handling, not only successful source-anchor checks.
4. Cache identity includes isolation policy, scoped question and candidate source; repeated cache hits preserve visible assumptions and citation mapping. Existing missing-source, hash/span, temporal and forged-scope cases remain closed.
5. Actual same-conflict native proof: S1 claim only explains its supplied classification rule; S2 stays within housing recognition/existing-house/public-asset provisions or states that its source does not answer the classification topic. No peer header, wrong law identity, instruction echo or invented conditions. Report remaining model limitations rather than infer general legal accuracy.

REASONING_INSTRUCTION's demand for application/limits should not force an invented limitation when the source supplies none. Context isolation reduces observed contamination; native content still requires independent inspection.

## Immutable failure evidence hashes

- `native_v16/native_conflict.json`: `acc5ea45217d0792c2a84de3c598724288534a81efbf9a5e5e98d26d1adaa967`
- `native_v16/native_conflict_debug.json`: `a7a213bed1199736aca81434c94b052da1b53aceec545025f6fcdae592ea4995`
- `native_v16/native_conflict_retrieval.json`: `31f00615feb39dbcbf3fc4609b34f855fc81abaa372aa9b1bf6d26d49fee0f8d`
