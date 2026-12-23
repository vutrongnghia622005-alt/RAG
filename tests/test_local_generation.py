"""Local llama.cpp boundaries without loading a model or sending network requests."""

import io
import json
import os
import unittest
from unittest.mock import patch

from src.generation.legal_answer import check_citations, prepare_context
from src.generation.qwen38_client import (
    CLAIMS_SCHEMA, QwenClientError, config, count_input_tokens, generate, request_body, response_grammar, response_schema,
)


ALIAS = "legal-qwen35-4b-q4"
ENV = {"RAG_QWEN_BASE_URL": "http://legal-qwen-local:8080/v1", "RAG_QWEN_MODEL": ALIAS,
       "RAG_QWEN_CONTEXT_TOKENS": "4096", "RAG_QWEN_TIMEOUT_SECONDS": "120"}
MESSAGES = [{"role": "user", "content": "Câu hỏi"}]


def response(payload):
    return io.BytesIO(json.dumps(payload, ensure_ascii=False).encode())


def healthy():
    return [response({"status": "ok"}), response({"data": [{"id": ALIAS}]})]


class LocalGenerationTests(unittest.TestCase):
    def test_internal_endpoint_does_not_allow_arbitrary_hosts_or_models(self):
        for update in ({"RAG_QWEN_BASE_URL": "http://example.com/v1"},
                       {"RAG_QWEN_BASE_URL": "http://legal-qwen-local:9999/v1"},
                       {"RAG_QWEN_MODEL": "Qwen/Qwen3.8-27B"}):
            with self.subTest(update=update), patch.dict(os.environ, {**ENV, **update}):
                with self.assertRaises(QwenClientError):
                    config()

    def test_count_and_generation_send_identical_bodies(self):
        answer = '{"claims":[{"text":"Ngày thử.","sources":[{"citation_id":"S1","quote":"15/12/2026"}]}]}'
        final = {"model": ALIAS, "choices": [{"finish_reason": "stop", "message": {"content": answer}}]}
        replies = healthy() + [response({"input_tokens": 123})] + healthy() + [response(final)]
        with patch.dict(os.environ, ENV), patch("urllib.request.urlopen", side_effect=replies) as call:
            self.assertEqual(count_input_tokens(MESSAGES), 123)
            result = generate(MESSAGES)
        posts = [entry.args[0] for entry in call.call_args_list if entry.args[0].method == "POST"]
        self.assertEqual(posts[0].data, posts[1].data)
        self.assertTrue(posts[0].full_url.endswith("/v1/chat/completions/input_tokens"))
        self.assertTrue(posts[1].full_url.endswith("/v1/chat/completions"))
        self.assertEqual(result["answer"], answer)

    def test_user_grammar_preserves_legacy_defaults_and_source_quote_binding(self):
        choices = {"S1": ["nguồn thứ nhất"], "S2": ["nguồn thứ hai"]}
        with patch.dict(os.environ, ENV):
            original = request_body(MESSAGES)
            self.assertEqual(original["grammar"], response_grammar())
            self.assertNotIn("response_format", original)
            self.assertNotIn("json_schema", original)
            self.assertEqual(original["max_tokens"], 384)
            custom = request_body(MESSAGES, source_quotes=choices)
        alternatives = response_schema(choices)["properties"]["claims"]["items"]["properties"]["sources"]["items"]["oneOf"]
        self.assertEqual([(row["properties"]["citation_id"]["const"], row["properties"]["quote"]["enum"])
                          for row in alternatives], list(choices.items()))
        self.assertEqual(original["messages"], custom["messages"])
        rules = {line.split(" ::= ")[0]: line for line in custom["grammar"].splitlines()}
        for index, (code, quotes) in enumerate(choices.items()):
            self.assertIn(json.dumps(json.dumps(code)), rules[f"source-{index}"])
            self.assertIn(json.dumps(json.dumps(quotes[0], ensure_ascii=False), ensure_ascii=False), rules[f"source-{index}"])
        self.assertNotIn("nguồn thứ hai", rules["source-0"])
        self.assertEqual(CLAIMS_SCHEMA["properties"]["claims"]["maxItems"], 3)
        self.assertEqual(CLAIMS_SCHEMA["properties"]["claims"]["items"]["properties"]["sources"]["maxItems"], 5)
        self.assertNotIn("oneOf", CLAIMS_SCHEMA["properties"]["claims"]["items"]["properties"]["sources"]["items"])
        evidence = {"evidence": [{"citation_id": code, "text": quotes[0]} for code, quotes in choices.items()]}
        cross_match = {"claims": [{"text": "Sai nguồn.", "sources": [
            {"citation_id": "S1", "quote": choices["S2"][0]}]}]}
        self.assertEqual(check_citations(cross_match, evidence)["status"], "rejected")

    def test_fixed_grammar_bounds_and_escaped_source_literals(self):
        legacy = response_grammar()
        self.assertIn('claims ::= "[" ws claim ("," ws claim){0,2}', legacy)
        self.assertIn('sources ::= "[" ws source ("," ws source){0,4}', legacy)
        self.assertIn(r'citation ::= "\"S" [1-5] "\"" ws', legacy)
        self.assertIn(r'string ::= "\"" char+ "\"" ws', legacy)
        detailed = response_grammar(detailed=True)
        self.assertIn('claims ::= "[" ws claim ("," ws claim)*', detailed)
        self.assertIn('sources ::= "[" ws source ("," ws source)*', detailed)
        self.assertIn(r'citation ::= "\"S" [1-9] [0-9]* "\"" ws', detailed)
        exact = response_grammar(detailed=True, claim_count=8)
        self.assertIn('claims ::= "[" ws claim ("," ws claim){7,7}', exact)
        self.assertIn('sources ::= "[" ws source "]" ws', exact)
        self.assertNotIn('sources ::= "[" ws source (', exact)
        single = response_grammar(detailed=True, claim_count=1)
        self.assertIn('claims ::= "[" ws claim "]" ws', single)
        quote = 'Điều "đặc biệt": C:\\đất'
        grammar = response_grammar({"S7": [quote]}, detailed=True, claim_count=2)
        source_rule = next(line for line in grammar.splitlines() if line.startswith("source-0 ::= "))
        encoded = source_rule.split(" ws (", 1)[1].rsplit(") ws", 1)[0]
        self.assertEqual(json.loads(json.loads(encoded)), quote)
        self.assertEqual(len([line for line in grammar.splitlines() if line.startswith("source-0 ::= ")]), 1)
        with self.assertRaisesRegex(QwenClientError, "invalid_source_quote_choices"):
            response_grammar({"S7": ["hai dòng\nkhác nhau"]}, detailed=True)

    def test_compact_user_grammar_enforces_ordered_escaped_headers_without_citation_output(self):
        headers = ['Khoản "đặc biệt", điểm đ\\a:', "Khoản 2:"]
        choices = {"S7": ["nguồn đúng khoản này"], "S9": ["nguồn của khoản sau"]}
        grammar = response_grammar(choices, detailed=True, claim_count=2, ordered_headers=headers)
        root = grammar.splitlines()[0]
        self.assertLess(root.index("paragraph-0"), root.index("paragraph-1"))
        self.assertNotIn("citation_id", grammar)
        self.assertNotIn("quote", grammar)
        for index, header in enumerate(headers):
            line = next(line for line in grammar.splitlines() if line.startswith(f"paragraph-{index} ::= "))
            prefix = line.split(" ::= ", 1)[1].split(" char+", 1)[0]
            self.assertEqual(json.loads(json.loads(prefix) + '"'), header + " ")
            self.assertIn('char+ "\\\"" ws', line)
        for update in ({"claim_count": 1}, {"ordered_headers": []}, {"ordered_headers": ["Khoản 1:\n", "Khoản 2:"]},
                       {"source_quotes": {**choices, "S10": ["nguồn thứ ba"]}}, {"detailed": False}):
            options = {"source_quotes": choices, "detailed": True, "claim_count": 2, "ordered_headers": headers, **update}
            with self.subTest(update=update), self.assertRaises(QwenClientError):
                response_grammar(**options)
        shared = response_grammar({"S7": choices["S7"]}, detailed=True, claim_count=2, ordered_headers=headers)
        self.assertIn("paragraph-0", shared)
        self.assertIn("paragraph-1", shared)

    def test_count_and_generation_send_identical_custom_quote_schema(self):
        choices = {"S1": ["nguyên văn nguồn"]}
        final = {"model": ALIAS, "choices": [{"finish_reason": "stop", "message": {"content":
            '{"claims":[{"text":"Theo nguồn.","sources":[{"citation_id":"S1","quote":"nguyên văn nguồn"}]}]}'}}]}
        replies = healthy() + [response({"input_tokens": 123})] + healthy() + [response(final)]
        with patch.dict(os.environ, ENV), patch("urllib.request.urlopen", side_effect=replies) as call:
            self.assertEqual(count_input_tokens(MESSAGES, source_quotes=choices), 123)
            generate(MESSAGES, source_quotes=choices)
        posts = [entry.args[0] for entry in call.call_args_list if entry.args[0].method == "POST"]
        self.assertEqual(posts[0].data, posts[1].data)

    def test_quote_schema_rejects_unbounded_or_multiline_options(self):
        for choices in ({"S9": ["nguồn"]}, {"S1": []}, {"S1": ["hai dòng\nkhác nhau"]},
                        {"S1": ["xuống dòng cuối\n"]}, {"S1": ["x" * 81]},
                        {"S1": ["từ " * 9]}, {"S1": ["a"] * 17}):
            with self.subTest(choices=choices):
                with self.assertRaisesRegex(QwenClientError, "invalid_source_quote_choices"):
                    response_schema(choices)

    def test_wrong_model_in_listing_prevents_generation(self):
        with patch.dict(os.environ, ENV), patch("urllib.request.urlopen", side_effect=[
                response({"status": "ok"}), response({"data": [{"id": "wrong"}]})]) as call:
            with self.assertRaisesRegex(QwenClientError, "model_list_alias_mismatch"):
                generate(MESSAGES)
        self.assertEqual(len(call.call_args_list), 2)
        self.assertTrue(all(entry.args[0].method == "GET" for entry in call.call_args_list))

    def test_timeout_and_malformed_json_have_safe_codes(self):
        for payload, code in ((TimeoutError("private detail"), "endpoint_timeout"),
                              (io.BytesIO(b"not json"), "endpoint_invalid_json")):
            with self.subTest(code=code), patch.dict(os.environ, ENV):
                replies = healthy() + [payload]
                with patch("urllib.request.urlopen", side_effect=replies):
                    with self.assertRaises(QwenClientError) as raised:
                        generate(MESSAGES)
                self.assertEqual(str(raised.exception), code)
                if code == "endpoint_invalid_json":
                    self.assertEqual(raised.exception.raw_payload, "not json")

    def test_partial_answer_and_reasoning_are_not_usable_drafts(self):
        for choice, code in (({"finish_reason": "length", "message": {"content": "partial"}},
                              "response_incomplete"),
                             ({"finish_reason": "stop", "message": {"content": "answer", "reasoning_content": "hidden"}},
                              "response_contains_thinking")):
            payload = {"model": ALIAS, "choices": [choice]}
            with self.subTest(code=code), patch.dict(os.environ, ENV):
                with patch("urllib.request.urlopen", side_effect=healthy() + [response(payload)]):
                    with self.assertRaises(QwenClientError) as raised:
                        generate(MESSAGES)
                self.assertEqual(raised.exception.code, code)
                self.assertEqual(raised.exception.raw_payload, payload)

    def test_quotes_must_match_each_cited_source(self):
        evidence = {"evidence": [{"citation_id": "S1", "text": "Ngày thử là 15/12/2026."}]}
        for code, quote in (("S9", "15/12/2026"), ("S1", "16/12/2026")):
            answer = {"claims": [{"text": "Ngày thử.", "sources": [{"citation_id": code, "quote": quote}]}]}
            checked = check_citations(answer, evidence)
            self.assertEqual(checked["status"], "rejected")
            self.assertNotIn("rendered_answer", checked)
            self.assertNotIn("claims", checked)
        self.assertEqual(check_citations('{"claims":', evidence)["status"], "rejected")

    def test_blocked_gate_never_counts_tokens_or_calls_model(self):
        evidence = {"status": "temporal_verification_required", "evidence": []}
        with patch("src.generation.qwen38_client.count_input_tokens") as count:
            self.assertEqual(prepare_context("Hiện nay?", evidence)["status"],
                             "temporal_verification_required")
            count.assert_not_called()


if __name__ == "__main__":
    unittest.main()
