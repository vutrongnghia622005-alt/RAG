"""Evaluation-only regression checks; no model/network requests."""
import copy
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from evaluation.benchmark_current_50 import checked_rows, checkpoint, score, validate_generation, generate
from evaluation.benchmark_legal_50 import load_dataset

class CurrentBenchmarkTests(unittest.TestCase):
    def setUp(self):
        self.q={'question_id':'q','category':'multi','question':'Câu hỏi','gold_answer':'Trong 30 ngày',
                'expected_status':'answerable','gold_chunk_ids':['a','b'],'gold_evidence_groups':[['a'],['b']],
                'required_phrases':['30 ngày'],'gold_citations':[]}
        self.f={'retrieval_wall_seconds':.1,'retrieval':{'results':[{'chunk_id':'parent','metadata':{'child_chunk_ids':['a','b']}}]}}
        self.a={'status':'needs_human_review','gate_status':'answerable','generation_requests':1,
                'evidence':[{'citation_id':'S1','chunk_id':'parent','child_chunk_ids':['a','b']}],
                'citation_check':{'status':'needs_human_review','used_citations':['S1']},
                'review_draft':'Trong 30 ngày.','elapsed_seconds':{'generation':1},'staged_total_seconds':1.1}

    def test_parent_source_ids_map_to_children_but_score_is_labelled_proxy(self):
        row=score(self.q,self.f,self.a)
        self.assertEqual(row['selected_gold_recall'],1)
        self.assertEqual(row['cited_gold_source_group_coverage_proxy'],1)
        self.assertEqual(row['automatic_score_100'],100)
        self.assertNotIn('hit_at_5',row)

    def test_no_answer_and_unchecked_raw_draft_cannot_get_content_credit(self):
        answer={**self.a,'status':'retrieval_only','review_draft':'Trong 30 ngày.','citation_check':{}}
        row=score(self.q,self.f,answer)
        self.assertEqual(row['model_answer'],'')
        self.assertEqual(row['required_phrase_coverage_proxy'],0)
        self.assertEqual(row['automatic_score_100'],30)

    def test_phrase_numeric_boundaries(self):
        self.a['review_draft']='Trong 130 ngày.'
        self.assertEqual(score(self.q,self.f,self.a)['required_phrase_coverage_proxy'],0)

    def test_failed_generation_retains_actual_request_wall_time(self):
        answer={**self.a,'status':'retrieval_only','elapsed_seconds':{'generation_request_total':187.87591}}
        self.assertEqual(score(self.q,self.f,answer)['generation_seconds'],187.8759)
        answer['elapsed_seconds']['generation']=1
        self.assertEqual(score(self.q,self.f,answer)['generation_seconds'],187.8759)

    def test_negative_requires_expected_gate_and_zero_requests(self):
        q={**self.q,'expected_status':'needs_clarification','gold_chunk_ids':[],'gold_evidence_groups':[]}
        a={**self.a,'gate_status':'needs_clarification'}
        self.assertEqual(score(q,self.f,a)['automatic_score_100'],0)
        a['generation_requests']=0
        self.assertEqual(score(q,self.f,a)['automatic_score_100'],100)

    def test_changed_checkpoint_and_orphan_attempt_refuse_resume(self):
        with tempfile.TemporaryDirectory() as temp:
            p=Path(temp)/'answers.jsonl';checkpoint(p,{'question_id':'q'})
            self.assertEqual(checked_rows(p)[0]['question_id'],'q')
            p.write_text(p.read_text()+'\n')
            with self.assertRaises(ValueError):checked_rows(p)
        with self.assertRaisesRegex(ValueError,'Unfinished'):
            validate_generation([], [{'question_id':'q'}],[self.q])
        with self.assertRaisesRegex(ValueError,'ledger'):
            validate_generation([self.a|{'question_id':'q'}],[],[self.q])

    def test_real_dataset_remains_fifty_distinct_source_checked_rows(self):
        qs=load_dataset('evaluation/legal_benchmark_50.jsonl')
        self.assertEqual(len(qs),50)
        self.assertEqual(sum(q['expected_status']=='answerable' for q in qs),40)

    def test_generation_preserves_list_diagnostics_and_checkpoints_all_answers(self):
        questions=[{'question_id':f'q{i}','question':'source question'} for i in range(50)]
        with tempfile.TemporaryDirectory() as temp:
            directory=Path(temp)
            for q in questions:
                checkpoint(directory/'retrieval.jsonl',{'question_id':q['question_id'],
                           'retrieval_wall_seconds':.1,'retrieval':{}})
            def fake_answer(question, found, pages, **kwargs):
                self.assertTrue(kwargs['detailed'])
                self.assertIsNone(kwargs['answer_cache_dir'])
                kwargs['before_generate']({'question_id':kwargs['question_id'],'request_id':'batch_1'})
                return {'question_id':kwargs['question_id'],'status':'needs_human_review',
                        'generation_requests':1,'elapsed_seconds':{'answer_pipeline':1},
                        '_diagnostics':[{'raw_answer':'private only'}]}
            with patch('evaluation.benchmark_current_50.verify'), \
                 patch('evaluation.benchmark_current_50.load_pages',return_value={}), \
                 patch('evaluation.benchmark_current_50.answer_from_retrieval',side_effect=fake_answer), \
                 patch('builtins.print'):
                generate(questions,directory,Path('unused'),False)
            answers=checked_rows(directory/'answers.jsonl')
            self.assertEqual(len(answers),50)
            self.assertFalse(any('_diagnostics' in row for row in answers))
            debug=checked_rows(directory/'generation_debug.jsonl')
            self.assertEqual(debug[0]['diagnostics'],[{'raw_answer':'private only'}])
            validate_generation(answers,checked_rows(directory/'request_attempts.jsonl'),questions)

if __name__=='__main__':unittest.main()
