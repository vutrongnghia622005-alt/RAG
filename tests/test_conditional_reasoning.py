"""Supported ambiguity/inference may proceed; absent or invalid evidence may not."""
import copy
import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from src.generation.legal_answer import build_evidence, evidence_gate, load_pages
from src.generation.detailed_pipeline import _required_sections, _conditional_claim_valid, plan_batches
from src.generation.legal_pipeline import answer_from_retrieval
from src.retrieval.legal_retriever import LegalRetriever
from src.retrieval.legal_filters import parse_filters
from scripts.chat_legal import render_answer

class ConditionalReasoningTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.retriever=LegalRetriever();cls.pages=load_pages()

    def evidence(self, question):
        found=self.retriever.search_for_answer(question)
        return found,build_evidence(found,self.pages,question=question,max_results=None)

    def test_supported_multi_article_clauses_and_missing_group(self):
        question='Đối chiếu khoản 1 Điều 9 và khoản 1 Điều 26 Luật Đất đai 31/2024/QH15.'
        found,evidence=self.evidence(question)
        self.assertEqual(evidence_gate(evidence,allow_broad_questions=True),'answerable')
        self.assertEqual(evidence_gate(evidence),'insufficient_evidence')
        self.assertEqual({(s['article'],s['clause']) for s in evidence['evidence']},{('9','1'),('26','1')})
        found['results']=found['results'][:1]
        partial=build_evidence(found,self.pages,question=question,max_results=None)
        self.assertEqual(evidence_gate(partial,allow_broad_questions=True),'insufficient_evidence')

    def test_conflict_requires_actual_candidates_and_conditional_policy(self):
        question='Theo khoản 1 Điều 9 Luật Đất đai 27/2023/QH15, đất được phân nhóm ra sao?'
        found,evidence=self.evidence(question)
        self.assertEqual(evidence['rejected'],[])
        self.assertEqual(evidence_gate(evidence),'needs_clarification')
        self.assertEqual(evidence_gate(evidence,allow_broad_questions=True),'answerable')
        bad=copy.deepcopy(found)
        bad['conditional_context']['candidates'][0]['document_number']='999/2099/QH99'
        damaged=build_evidence(bad,self.pages,question=question,max_results=None)
        self.assertEqual(evidence_gate(damaged,allow_broad_questions=True),'insufficient_evidence')
        bad=copy.deepcopy(found);bad['conditional_context']['candidates'][0]['document_id']=[]
        damaged=build_evidence(bad,self.pages,question=question,max_results=None)
        self.assertEqual(evidence_gate(damaged,allow_broad_questions=True),'insufficient_evidence')

    def test_conditional_context_isolates_full_sources_and_scoped_questions(self):
        question='Theo khoản 1 Điều 9 Luật Đất đai 27/2023/QH15, đất được phân nhóm ra sao?'
        _,evidence=self.evidence(question)
        batches,_=plan_batches(question,evidence,counter=lambda *a,**k:500)
        self.assertEqual(len(batches),2)
        for batch,source in zip(batches,evidence['evidence']):
            context=batch['context'];body=context['messages'][1]['content']
            self.assertEqual(context['claim_count'],1)
            self.assertEqual(context['output_tokens'],4096)
            self.assertEqual(len(batch['pieces']),1)
            self.assertIn(source['text'],body)
            self.assertIn(source['document_number'],body)
            self.assertNotIn('Luật Đất đai 27/2023/QH15',body)
            for peer in evidence['evidence']:
                if peer['chunk_id']!=source['chunk_id']:
                    self.assertNotIn(peer['text'],body)
                    self.assertNotIn(peer['document_number'],body)
            self.assertIn('Không coi giả định là sự thật',context['messages'][0]['content'])
            self.assertTrue(context['messages'][0]['content'].endswith(context['ordered_headers'][-1]))

    def test_mock_generation_and_cache_preserve_visible_assumptions(self):
        question='Theo khoản 1 Điều 9 Luật Đất đai 27/2023/QH15, đất được phân nhóm ra sao?'
        found,evidence=self.evidence(question)
        sections=_required_sections(question,evidence)
        raw=[json.dumps({'paragraphs':[s['header']+' Nội dung kiểm thử định dạng.']},ensure_ascii=False) for s in sections]
        with tempfile.TemporaryDirectory() as temp, \
             patch('src.generation.detailed_pipeline.config',return_value={'model':'legal-qwen35-4b-q4','timeout':600,'context_limit':8192}), \
             patch('src.generation.detailed_pipeline.count_input_tokens',return_value=500), \
             patch('src.generation.detailed_pipeline.generate',side_effect=[{'model':'legal-qwen35-4b-q4','answer':part,'elapsed_seconds':0,'usage':{}} for part in raw]) as gen:
            first=answer_from_retrieval(question,found,self.pages,live=True,detailed=True,allow_broad_questions=True,answer_cache_dir=temp)
            second=answer_from_retrieval(question,found,self.pages,live=True,detailed=True,allow_broad_questions=True,answer_cache_dir=temp)
        self.assertEqual(first['status'],'needs_human_review')
        self.assertEqual(first['answer_scope'],'conditional_sources_only')
        self.assertTrue(first['scope_notice'])
        self.assertEqual(first['generation_requests'],2)
        self.assertEqual(gen.call_count,2)
        self.assertEqual(first['assembly']['strategy'],'ordered_model_sections')
        self.assertEqual(second['generation_requests'],0)
        self.assertEqual(first['scope_notice'],second['scope_notice'])
        with redirect_stdout(io.StringIO()) as printed:render_answer(first)
        self.assertIn('Phạm vi giả định:',printed.getvalue())

    def test_contaminated_conditional_branch_is_not_served_or_cached_as_complete(self):
        question='Theo khoản 1 Điều 9 Luật Đất đai 27/2023/QH15, đất được phân nhóm ra sao?'
        found,evidence=self.evidence(question);sections=_required_sections(question,evidence)
        for contamination in [sections[1]['header'], 'Theo Luật Nhà ở 27/2023/QH15', 'Văn bản 999/2099/QH99']:
            responses=[json.dumps({'paragraphs':[sections[0]['header']+' '+contamination]},ensure_ascii=False),
                       json.dumps({'paragraphs':[sections[1]['header']+' Nội dung kiểm thử hợp lệ.']},ensure_ascii=False)]
            with tempfile.TemporaryDirectory() as temp, \
                 patch('src.generation.detailed_pipeline.config',return_value={'model':'legal-qwen35-4b-q4','timeout':600,'context_limit':8192}), \
                 patch('src.generation.detailed_pipeline.count_input_tokens',return_value=500), \
                 patch('src.generation.detailed_pipeline.generate',side_effect=[{'answer':raw,'usage':{},'elapsed_seconds':0} for raw in responses]):
                result=answer_from_retrieval(question,found,self.pages,live=True,detailed=True,
                                             allow_broad_questions=True,answer_cache_dir=temp)
                self.assertEqual(list(Path(temp).glob('*.json')),[])
            self.assertEqual(result['status'],'partial_review')
            self.assertNotIn('review_draft',result)
            self.assertEqual(len(result['review_parts']),1)
            self.assertEqual(result['batches'][0]['error'],'conditional_source_scope_failed')
            self.assertFalse(result['coverage']['answer_complete'])

    def test_conditional_standard_caller_also_uses_isolated_pipeline(self):
        found,_=self.evidence('Khoản 1 Điều 19 giới hạn số lượng nhà ở của người nước ngoài ra sao?')
        with patch('src.generation.detailed_pipeline.answer_detailed',return_value={'isolated':True}) as detailed:
            result=answer_from_retrieval('question',found,self.pages,detailed=False,allow_broad_questions=True)
        self.assertEqual(result,{'isolated':True});detailed.assert_called_once()

    def test_conditional_guard_preserves_cross_references_present_in_source(self):
        evidence={'conditional_context':{'reason':'missing_document'},'evidence':[{
            'citation_id':'S1','document_id':'housing_law_2023','document_number':'27/2023/QH15',
            'article':'9','clause':'1','chunk_type':'clause',
            'text':'Áp dụng Luật Đất đai 31/2024/QH15 theo dẫn chiếu trong nguồn.'}]}
        section=_required_sections('question',evidence)[0]
        self.assertTrue(_conditional_claim_valid(section['header']+' Có dẫn chiếu Luật Đất đai 31/2024/QH15.',section))
        self.assertFalse(_conditional_claim_valid(section['header']+' Áp dụng 999/2099/QH99.',section))

    def test_unknown_info_and_temporal_stay_closed(self):
        for question in ['Khoản 1 Điều 99999 Luật Đất đai 31/2024/QH15 quy định gì?',
                         'Khoản 1 về zxqvmmmm nghĩa là gì?',
                         'Khoản 1 Điều 9 Luật Đất đai 31/2024/QH15 còn hiệu lực không?',
                         'Khoản 1 Điều 9 hiện nay còn hiệu lực không?']:
            found,evidence=self.evidence(question)
            self.assertNotEqual(evidence_gate(evidence,allow_broad_questions=True),'answerable')
            with patch('src.generation.detailed_pipeline.generate') as gen:
                answer_from_retrieval(question,found,self.pages,live=True,detailed=True,allow_broad_questions=True)
            gen.assert_not_called()
        self.assertIsNone(parse_filters('Luật Đất đai quy định điều kiện có hiệu lực của hợp đồng thế nào?')['as_of_date'])

    def test_recovered_article_keeps_complete_reading_order(self):
        question='Theo Điều 12, thời điểm xác lập quyền sở hữu khi tự xây dựng nhà ở là khi nào?'
        found,evidence=self.evidence(question)
        self.assertEqual(evidence_gate(evidence,allow_broad_questions=True),'answerable')
        self.assertTrue(all(row['chunk_type']=='article_parent' for row in evidence['evidence']))
        by_id={row['chunk_id']:row for row in self.retriever.hybrid.metadata}
        for parent in found['results']:
            members=parent['metadata']['article_members']
            self.assertEqual([m['source_chunk_index'] for m in members],sorted(m['source_chunk_index'] for m in members))
            self.assertEqual(parent['metadata']['text'],''.join(by_id[m['chunk_id']]['text'] for m in members))

    def test_both_citation_orders_and_multiple_clauses_bind_correctly(self):
        for question,expected in [
            ('Điều 9 khoản 1 và Điều 26 khoản 1 Luật Đất đai 31/2024/QH15', {('9','1'),('26','1')}),
            ('Khoản 1 và khoản 2 Điều 5 Luật Đất đai 31/2024/QH15', {('5','1'),('5','2')})]:
            with self.subTest(question=question):
                found,evidence=self.evidence(question)
                self.assertEqual(evidence_gate(evidence,allow_broad_questions=True),'answerable')
                self.assertEqual({(row['article'],row['clause']) for row in evidence['evidence']},expected)

    def test_conflict_cannot_drop_a_branch_or_change_recovery_reason(self):
        question='Theo khoản 1 Điều 9 Luật Đất đai 27/2023/QH15, đất được phân nhóm ra sao?'
        found,_=self.evidence(question)
        for change in ('drop_branch','unknown_reason'):
            bad=copy.deepcopy(found)
            if change=='drop_branch':
                bad['results']=[r for r in bad['results'] if r['metadata']['document_id']=='land_law_2024']
                bad['conditional_context']['candidates']=[c for c in bad['conditional_context']['candidates']
                                                          if c['document_id']=='land_law_2024']
            else:
                bad['conditional_context']['reason']='anything'
            damaged=build_evidence(bad,self.pages,question=question,max_results=None)
            self.assertEqual(evidence_gate(damaged,allow_broad_questions=True),'insufficient_evidence')

    def test_forged_self_consistent_context_cannot_ignore_query(self):
        found,_=self.evidence('Khoản 1 Điều 3 Luật Nhà ở 27/2023/QH15')
        row=found['results'][0]['metadata']
        found['conditional_context']={
            'original_status':'needs_clarification','not_a_definitive_resolution':True,
            'notice':'Nguồn ứng viên cần xác nhận','reason':'missing_article',
            'candidates':[{'document_id':row['document_id'],'document_number':row['document_number'],
                           'version_id':row.get('version_id'),'article_number':row['article_number'],'clause':row['clause']}]}
        for question in ['Khoản 1?', 'Khoản 1 về zxqvmmmm nghĩa là gì?',
                         'Khoản 1 về bản đồ địa chính theo Luật Đất đai 31/2024/QH15 là gì?']:
            damaged=build_evidence(found,self.pages,question=question,max_results=None)
            self.assertEqual(evidence_gate(damaged,allow_broad_questions=True),'insufficient_evidence')

    def test_short_decree_scope_is_preserved(self):
        question='Khoản 1 về bảo vệ môi trường theo Nghị định 96/2024 là gì?'
        found,evidence=self.evidence(question)
        self.assertTrue(all(r['metadata']['document_id']=='decree_96_2024' for r in found['results']))
        self.assertNotEqual(evidence_gate(evidence,allow_broad_questions=True),'answerable')
        found,evidence=self.evidence('Khoản 1 về bài thi theo Nghị định 96/2024 là gì?')
        self.assertEqual(evidence_gate(evidence,allow_broad_questions=True),'answerable')
        self.assertTrue(all(r['document_id']=='decree_96_2024' for r in evidence['evidence']))

    def test_cross_document_pairs_preserve_each_document_binding(self):
        for question,expected in [
            ('Đối chiếu khoản 1 Điều 25 Luật Kinh doanh bất động sản 29/2023/QH15 và '
             'khoản 1 Điều 19 Luật Nhà ở 27/2023/QH15.',
             {('real_estate_law_2023','25'),('housing_law_2023','19')}),
            ('Đối chiếu khoản 1 Điều 9 Luật Đất đai 31/2024/QH15 và '
             'khoản 1 Điều 9 Luật Nhà ở 27/2023/QH15.',
             {('land_law_2024','9'),('housing_law_2023','9')})]:
            with self.subTest(question=question):
                found,evidence=self.evidence(question)
                self.assertEqual(evidence_gate(evidence,allow_broad_questions=True),'answerable')
                self.assertEqual({(r['document_id'],r['article']) for r in evidence['evidence']},expected)
                found['results']=found['results'][:1]
                damaged=build_evidence(found,self.pages,question=question,max_results=None)
                self.assertEqual(evidence_gate(damaged,allow_broad_questions=True),'insufficient_evidence')
        # Both documents and clauses exist, but the query has not bound them to one another.
        _,evidence=self.evidence('Luật Đất đai và Luật Nhà ở: khoản 1 Điều 9 và khoản 1 Điều 19.')
        self.assertNotEqual(evidence_gate(evidence,allow_broad_questions=True),'answerable')

if __name__=='__main__':unittest.main()
