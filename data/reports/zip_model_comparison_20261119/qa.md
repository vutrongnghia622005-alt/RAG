# Independent QA — zip_model_comparison_20261119

**PASS with limits** for the static comparison in `comparison.md`. No material unsupported conclusion or factual error found in the reviewed draft. This is QA of the comparison, not acceptance of either system's legal accuracy or an approval to integrate/deploy.

Reviewer: `/root/article_final_qa`, 19/11/2026. Read `md/AGENTS.md`; used the verify-and-stop workflow. Only this QA file was written. No attached Python/bytecode was executed or imported, no project tests or model calls were run, no network requests were made, and no credential values were read or printed. JSON and numeric NPY artifacts were parsed as data; NPY used `allow_pickle=False`. NumPy calculations below were independently written analysis, not execution of attached source.

## Independent checks

| Check | Evidence and result |
|---|---|
| ZIP identity and inventory | Actual archive SHA-256 equals `9848882a1da06569752363457eb8a8aa7e1fbb2569a562db4304909012212d04`. All 84 file member paths match inventory; all 83 non-`.env` member hashes match. 445,631 uncompressed bytes. Counts match: 33 Python, 21 JSON, 2 TXT, 1 YAML, 1 example config, 1 `.env`, 1 NPY, 24 bytecode. `.env` contents were excluded from this independent review. |
| ZIP corpus and evaluation size | Parsed 12 chunk objects and 10 dataset questions. Three saved reports each contain 10 details. The name `dataset_50_qa.json` does not establish 50 questions. |
| Mock vector artifact | Independently rebuilt each contextual text from JSON and the static schema definition, seeded RNG from SHA-256, generated/normalized vectors, cast float32 and normalized as vector-store code does. All 12×1,024 NPY elements match exactly; maximum absolute difference 0.0. No attached code imports. This artifact does not establish Voyage embedding inference or semantic quality. |
| Fallback report artifacts | All three corresponding answer lists are identical. Independently computed each benchmark query's cache key, read its saved top-three chunks, and recreated the exact fallback template: **30/30 saved answers match byte-for-byte**. Reported average latencies 2.23/3.92/4.86ms are stored report values, not new measurements or evidence of comparative LLM generation speed. Historic execution logs are absent; reproduction establishes artifact correspondence, not a claim that no model was ever invoked elsewhere. |
| Configured names versus generation | Read provider factory, adapters and legal QA service. Configured names/adapters exist, but absence/error of keys selects fallback; response still uses active model name. QA service checks primary provider's key even when `llm_override` changes provider (`legal_qa_service.py:91–114`). Draft correctly avoids declaring model availability, relative quality, or actual inference for these reports. |
| Retrieval granularity | ZIP setting defaults to final Top-5 (`settings.yaml:26`); benchmark and contract audit explicitly request three. Static retrieval code has no whole-Article parent expansion. Contextual title prefix is not full-Article content. |
| ZIP citation/benchmark strength | Verifier regex compares only article numbers and returns True for no article reference (`citation_verifier.py:15–51`); it does not validate law/clause identity, quotes, entailment, or effectivity. Benchmark hit compares article number, and keyword coverage checks substrings (`benchmark_runner.py:188–209`). Response can contain unverified answer text. Draft does not treat 100% citation/Hit@3 as legal correctness. |
| Cache/index and audit limitations | Read cache/index signatures and deterministic audit rules. Cache omits corpus/config hash; index signature uses content length rather than content hash. Audit returns fixed demo figures for broad triggers and SAFE if no rule matches (`contract_audit_service.py:123–172`). Draft treats these as software observations without endorsing the underlying legal rules. |
| Current corpus/index | Parsed current matrix **6,415×768**, 6,415 metadata rows, 6,405 distinct child IDs, all accepted. Metadata and embedding SHA-256 match current manifest. The ten files in `article_scope_routing_hashes_20261112.json` still match exactly. |
| Current legal-source controls | Static inspection confirms document/version/source-unit parent boundaries, explicit Article parent versus Clause filtering (`legal_retriever.py:67–209`), raw source SHA plus page offsets/text and accepted/member checks (`legal_answer.py:74–175`), and exact citation/quote checks retaining `semantic_support=not_verified` (`341–403`). These are provenance controls, not proof of correct interpretation/current legal effect. |
| Historical evidence | Read reviewed DEV metrics and saved retrieval report: B Hit@5 47/51 > C42/51, but C Recall@20/MRR@10 exceed B. TEST B30/34=88.2%. Read 10/11 benchmark report: 35 requests, 11/35 citation-valid drafts, 24 post-generation fallbacks, five multi-source questions blocked. Read saved v14/replay evidence from earlier QA: one source/nine members/one request/eight claims, 1,879 input/1,180 output, 266.700s generation; replay 2.166s without generation. These are explicitly historical observations; no new benchmark was run. |
| UI/API versus legal trust | FastAPI health/QA/audit routes and Streamlit three-tab source exist. Draft reasonably recommends retaining current source controls and learning application packaging from ZIP. UI usability, endpoint operation and integration are not runtime-tested here. |

The draft's DEV comparison is metric-specific, its old benchmark limitations are separated from the current detailed CLI, and its recommendations do not imply superiority of Qwen versus the configured cloud model names or EmbeddingGemma versus Voyage.

## Limits

- Root's sanitized `.env` summary (five variable names/eight test-prefixed values) was inspected, but actual values were intentionally not independently read. No credentials are reproduced in this report.
- Worker reports reading/parsing all 58 non-secret text files. This reviewer verified inventory completeness and independently inspected the major claim-bearing source/data; it does not claim to have re-read every file or decompiled bytecode.
- Static comparison only: cloud availability, API correctness under live credentials, inference quality, production security, legal correctness/current effectivity, and two-system latency/cost rankings remain **NOT_VERIFIED**.
- No code fixes, integration, corpus replacement, new benchmark or deployment is authorized by this QA. Final Leader/Director acceptance remains separate. The reviewed report/evidence hashes below identify the QA snapshot; administrative status updates can be recorded separately.

## Reviewed snapshot SHA-256

- `comparison.md`: `9a483da79870c283c989b1c8b5f04c190e491c528de84c42bed3a8b00e3744ee`
- `inventory.json`: `7116d6509e381f5da1e1945731d34f80784333fc64eeb370a6271351aea79299`
- `static_evidence.json`: `ac8a267daec4883c7ac4973dfbcecf0a6dbd0c3af6b59361578b52c18c03b0b8`
- `zip_worker_review.md`: `afffbdd64b3c041c68d3f102eeeee420dbf30b5b9b3da6b850992779e0f5e76e`
