# Independent cleanup QA — 26 November 2026

**PASS for the bounded cleanup and preserved local runtime.** QA made no product edits, test runs, inference or vendor calls.

- All **nine retired cloud-only files** matched their verified offline archive before removal; their removal manifest still matches archive bytes/hashes, and the files are absent. The local detailed pipeline is byte-identical to its pre-cloud archive, SHA-256 `aae7c97739446d8e8a579f97c33a32c3d8e363375299b414801028206c50af8a`.
- The first sweep records **10,939 generated files / 225,220,004 bytes**; the final sweep records **13 regenerated files / 251,942 bytes**. Every logged path conforms to the bytecode/desktop-metadata policy, is absent, and does not traverse a symlink. A fresh independent scan finds no remaining regular junk files. The final 13 are repeat deletion events after regeneration, not 13 additional original files.
- All **15 protected hashes** match, including local model weights, corpus, original index, frozen benchmark and local runtime code/config. The two final source hashes also match. No active cloud references remain in runtime source, scripts or tests.
- The credential file was preserved at `checkpoints/private/zip-models.env`; the old path is absent, directory permissions are **0700**, file permissions **0600**, and neither is a symlink. QA checked metadata only and did not read or hash secret values. `.gitignore` excludes private configuration and generated caches.
- The leader’s saved regression evidence is **189 tests PASS in 12.099 s**. Saved web/model health identifies local Qwen3.5-4B and EmbeddingGemma with **6,405 chunks / 6,415 vectors**. The Docker source preview is answerable for Article 45 clause 2, uses exact-reference retrieval and **zero generation requests**; its source text matches the saved page offsets.

This verifies cleanup boundaries and local operability, not model-answer quality or current legal validity. Caches may regenerate during normal use. Retired optional cloud functionality remains recoverable from the retained archive; datasets, user documents, model/cache assets and historical reports/checkpoints were outside the deletion policy.
