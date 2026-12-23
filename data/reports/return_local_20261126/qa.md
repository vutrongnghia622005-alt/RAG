# Return to previous local model — independent QA

**PASS for local runtime selection/restoration.** No product edits, test runs, additional inference or vendor calls were made by QA.

All **nine baseline hashes** remain unchanged. The local launcher verifies the pinned GGUF and starts the existing local Qwen service/web; `LegalService` selects `LocalQwenRunner`, and CLI generation uses the local backend by default. The cancelled cloud task records inactive paid-call authorization and a local-only next action; optional cloud code remains installed but is not selected.

Saved startup evidence shows the web healthy at **http://127.0.0.1:8765**. Saved health/model-list evidence identifies **Qwen/Qwen3.5-4B Q4_K_M**, alias `legal-qwen35-4b-q4`, with **google/embeddinggemma-2**, 13 documents, **6,405 accepted chunks / 6,415 vectors**. This metadata alone is not treated as inference proof.

The single fresh probe supplies actual inference proof: one ledger attempt and one raw **stop** response identify the local alias, with **446 input / 106 output / 552 total tokens**, no answer-cache hit, and **48.5924 seconds request wall time**. Public, private and final audit results agree (the audit adds its timestamp). Evidence was independently reconstructed against raw-file hashes and page offsets; the exact quote maps to **Land Law 31/2024/QH15, Article 45 clause 2**. The draft correctly names **Luật Kinh doanh bất động sản** and **Luật Nhà ở** as the additional laws requested.

The result remains `needs_human_review`. This single source-backed check verifies the selected runtime and observed response; it is not a model-quality benchmark or verification of current legal validity. No cloud continuation is authorized for the current work.
