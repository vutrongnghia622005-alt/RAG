# Independent QA — wide answer capacity and time, 12/11/2026

Reviewer: `answer_speed_qa`. QA made no model, Docker or network calls and did not modify application source.

## Current verdict

- **Frozen v10 structural implementation: PASS.** Full suite: `.venv-embedding/bin/python -m unittest discover -s tests` — **130 tests passed in 8.095 seconds**. All ten entries in `wide_answer_speed_hashes_20261112.json` match the tested files.
- **Actual v10 native transport and structural format: PASS. Semantic completeness/source attribution: FAIL. Accepted time-reduction objective: FAIL.** Although the run completed in 415.213 seconds, it misassigned paragraph content and omitted the actual clause2 condition. A faster materially incorrect answer is not an accepted improvement. The known-bad cache is quarantined.

## Independent structural checks

- The ordinary USER grammar permits one legal JSON object with expected claim/source keys. An independent recognizer for its acyclic GBNF exercised escaped quotation marks, backslashes, Unicode and escaped newlines. Unknown IDs, crossed ID/quote pairs, altered quote spacing, wrong claim counts, extra keys and empty text were rejected. Whole-article v10 uses the separate compact mode described below.
- Legacy semantic shape remains one to three claims and one to five sources; standard output budget remains 384. Detailed output allows larger arrays. An explicit whole-article claim count fixes the number of claims and allows exactly one source per claim, matching the postcheck and removing repeated reference overhead. Grouped and ordinary detailed requests keep their flexible source arrays.
- The wire intentionally migrates to a top-level USER `grammar`; no `response_format` or `json_schema` output-format path remains in generated bodies. Count/generate POST bodies are identical. Their grammar hash matches the audited grammar.
- All nine original Article45 sources were revalidated unchanged. All source text remains in the prompt, while required body citations are S2–S9. Source, quote, group, required-clause and order checks remain separate from semantic legal verification.
- A representative 2197-input whole-article context requests 4096 output tokens and fits the 8192-token context including 64 reserve. Normal planning counts once; a clamped budget is recounted at most once, and a changed recount that would overflow is not accepted as fitting.
- Runtime settings agree across compose, preparation and manifest: context 8192, one slot, four generation/prefill threads, `--skip-chat-parsing`, detailed output ceiling 4096. The model, revision, GGUF hash, server image and application image remain pinned to their pre-task identities. A new application/chat process is needed to inherit the new context environment.
- A 2501-word fake provider claim with a valid literal source quote survives the detailed public-result and terminal-render paths character-for-character, including its end marker. This proves there is no final 2048-sized text slice; it is not an actual token-count measurement or legal-quality test. The synthetic path requests a 4096-token allowance and retains `semantic_support=not_verified`.

## Native smoke and performance limits

Read the saved four-thread and eight-thread USER-grammar probes without executing them. Both have the same request body and matching request SHA, 120 input tokens, 72 output tokens, zero cached prompt tokens and normal completion. The four-thread run took 23.905 seconds; the eight-thread run took 80.629 seconds. Retaining four threads is supported by this finite comparison, not a general speed benchmark.

The earlier 473.657-second Article45 baseline failed: it spent about 377.131 seconds decoding 1835 tokens and duplicated full source text inside quote fields. A new result must retain all clauses and pass independent content review before its timing can count as a useful-answer improvement. Cache-hit time must be reported separately; no raw token-speed improvement has been established.

## Required actual Article45 review

Review clauses 1–8, not only JSON completion or citation count. Check all clause1 conditions and certificate exceptions; clause3(c)'s Article16(3) scope; clause4's certificate-or-eligible alternative; clause5's financial operations without extending them to inheritance; all five clause6 plan elements and its approving authority; clause7's specific gift-recipient inheritance-line exception; and clause8's precise activity, residency and land-zone restrictions without importing that exception. Partial, malformed or semantically incomplete answers must not be accepted as complete legal responses.

## Final v10 compact whole-article checks

For whole-article requests without custom groups, the model emits only an exact ordered `paragraphs` array. USER grammar forces each metadata heading and a nonempty JSON string body; an independent recognizer checked exact count/order and escaped quote/backslash/Unicode/newline cases. Missing paragraphs, reversed/duplicate headings, empty substantive content and duplicate JSON root keys are rejected. Ordinary/grouped and legacy modes retain their claim/source representation.

The application attaches one validated source anchor per paragraph and reports `citation_origin=assigned_from_requested_section`, `quote_origin=source_anchor` and `semantic_support=not_verified`. These are **assigned anchors, not model-selected quotes or proof of entailment**. Every original model paragraph is preserved exactly; only its corresponding source data is added. The source mapping is fingerprinted alongside grammar, budgets, input and policy v10.

Independent fresh/cache replay preserved all nine input sources and eight paragraph texts, with identical assigned-origin metadata and a zero-generation cache hit. A malformed cached paragraph count was invalidated and regenerated. More than 2560 synthetic words survived public output and terminal rendering without slicing. Terminal text explicitly calls the references assigned clause anchors and asks for semantic comparison.

The saved compact native smoke request SHA matches its actual result: 77 input tokens, 26 output tokens, normal completion in 9.025 seconds. This proved the tiny format case; the full v10 result below demonstrates why structural format does not establish semantic attribution.

## Actual v9 result

`wide_answer_article45_v9_20261112.json` completed normally with valid JSON: 2197 input tokens, 1268 output tokens, eight claims in source order S2–S9, one exact short quote per claim, and no PEG-native/HTTP error. All nine input sources were processed and all eight required body sources were cited. The missing `Khoản N:` text prefixes correctly cause `requested_section_format_failed`; no complete public draft or answer-cache entry is created.

Independent source comparison passes for this finite draft. All five clause1 conditions and its certificate exceptions/references remain; clause3(c) retains Article16(3); clause4 preserves the certificate-or-eligible alternative; clause5 does not extend financial-obligation operations to inheritance; clause6 retains all five plan items and district approval; clause7 keeps its gift-recipient inheritance-line exception within its rice-land case; and clause8 contains no invented forest-area inheritance exception. Certificate variants are summarized as related certificates rather than individually enumerated, so that wording remains a precision/review caveat. This is not general legal-accuracy or current-validity approval.

Total CLI time is **492.642 seconds**, versus **473.657 seconds for the earlier failed baseline**: approximately 18.985 seconds (4.0%) longer. Decoder time is 347.718 seconds at 3.644 tokens/second, with 142.662 seconds of prompt evaluation. Output-format waste is lower, but this measurement does not prove faster end-to-end answering or a raw token-speed improvement.

## Actual v10 result — rejected

`wide_answer_article45_v10_20261112.json` returned normal JSON with 2180 input / 1131 output tokens in **415.213 seconds total**. It has eight syntactically ordered headings and assigned anchors, but independent semantic comparison fails:

- Paragraph1 is an overview of Article45 rather than clause1's conditions, yet it is labeled clause1 and assigned S2.
- Paragraph2 states clause1's five conditions, yet it is labeled clause2 and assigned S3. Clause2's project-infrastructure condition and its Housing/Real-Estate-Business-law requirements are missing entirely.
- Paragraph7 describes the inheritance-line exception as only removing the obligation to establish an economic organisation. The source places that exception after the combined organisation/plan/approval requirement; the narrower exception scope is unsupported.

Clause8(b) does not contain the earlier invented inheritance exception, and several other paragraphs preserve source content, but these do not cure the material omission and misattribution. Automatic 8/8 anchors are therefore not evidence that all eight clauses were explained correctly.

The quarantined record `rejected_wide_v10_cache_20261112.json` independently matches the exact raw provider paragraphs. Its corresponding answer-cache file is absent. The original v10 result/audit remain intact as failure evidence.

The Director stopped monolithic eight-paragraph attempts and opened a separate source-isolated strategy. No full legal-answer or accepted performance success is claimed for v10; its 415.213-second timing is a rejected-result measurement only.
