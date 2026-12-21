"""Offline request-budget, interruption, resume, and model-consistency checks."""
import json
import os
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path
from unittest.mock import Mock, patch

import eval as evaluation
from app import classifier
from app import evaluation_runner as runner
from app.model_config import runtime_settings


class EvaluationTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.folder = Path(self.directory.name)
        self.cases_path = self.folder / 'cases.json'
        self.cases = [
            {'id':'case-a','question_id':'q1','category':'single','student_answer':'No motion means zero acceleration.',
             'expected_misconceptions':['velocity_acceleration_confusion']},
            {'id':'case-b','question_id':'q3','category':'correct','student_answer':'Both arrive together.',
             'expected_misconceptions':[]},
        ]
        self.cases_path.write_text(json.dumps({'kind':'test_fixture','cases':self.cases}),encoding='utf-8')
        self.env = patch.dict(os.environ, {'LLM_PROFILE':'nvidia','LLM_API_KEY':'offline-private-key'},clear=True)
        self.env.start()
        self.addCleanup(self.env.stop)
        self.calls = []

    def args(self, budget=1, total=10, resume=False, retry=False, systems=('taxonomy','baseline')):
        values = ['--cases',str(self.cases_path),'--run-dir',str(self.folder/'run'),
                  '--max-requests',str(budget),'--max-total-requests',str(total),
                  '--delay-seconds','0','--systems',*systems]
        if resume: values.append('--resume')
        if retry: values.append('--retry-failed')
        return runner.parser().parse_args(values)

    def taxonomy(self, case, questions):
        self.calls.append((case['id'],'taxonomy'))
        return {'case_id':case['id'],'category':case['category'],'expected':case['expected_misconceptions'],
                'predicted':case['expected_misconceptions'],'exact_match':True,
                'is_correct':not case['expected_misconceptions'],'expected_is_correct':not case['expected_misconceptions'],
                'correctness_call_matches':True,'explanation':'Test fixture only.'}

    def baseline(self, case, questions):
        self.calls.append((case['id'],'baseline'))
        return {'case_id':case['id'],'category':case['category'],'baseline_is_correct':not case['expected_misconceptions'],
                'expected_is_correct':not case['expected_misconceptions'],'correctness_call_matches':True,'error_label':''}

    def execute(self, args, taxonomy=None, baseline=None):
        return runner.execute(args,taxonomy or self.taxonomy,baseline or self.baseline,
                              evaluation.macro_f1_and_per_class,evaluation.novel_detection_stats)

    def checkpoint(self):
        return json.loads((self.folder/'run/checkpoint.json').read_text(encoding='utf-8'))

    def test_taxonomy_continuation_retains_failed_slot_and_skips_baseline(self):
        from scripts import continue_evaluation as continuation
        from contextlib import redirect_stdout
        from io import StringIO
        error = ValueError("invalid evidence")
        self.execute(self.args(systems=("taxonomy",)), taxonomy=Mock(side_effect=error))
        folder = self.folder / "remaining"
        argv = ["continue_evaluation", "--original", str(self.folder / "run"),
                "--continuation", str(folder), "--cases", str(self.cases_path)]
        def classify(case, questions):
            if case["id"] == "case-a":
                raise error
            return self.taxonomy(case, questions)
        with patch("sys.argv", argv), patch.object(continuation.time, "sleep"), \
                patch.object(evaluation, "run_taxonomy_classifier", side_effect=classify) as call, \
                patch.object(evaluation, "run_baseline") as baseline, redirect_stdout(StringIO()):
            self.assertEqual(continuation.main(), 0)
            self.assertEqual(continuation.main(), 0)
            self.assertEqual(call.call_count, 2)
            baseline.assert_not_called()
        report = continuation.read(folder / "report.json")
        self.assertEqual(report["requests_total"], 3)
        self.assertEqual(report["failed_cases"], ["case-a"])
        self.assertNotIn("paired", report["metrics"])
        self.assertEqual(report["metrics"]["taxonomy"]["n_valid"], 1)

    def test_budget_resume_skips_success_and_complete_resume_spends_nothing(self):
        first=self.execute(self.args(budget=1))
        self.assertEqual(first['requests_this_invocation'],1)
        self.assertEqual(first['status'],'invocation_budget_paused')
        self.assertIsNone(first['metrics'])
        second=self.execute(self.args(budget=2,resume=True))
        self.assertEqual(second['requests_this_invocation'],2)
        third=self.execute(self.args(budget=1,resume=True))
        self.assertTrue(third['complete'])
        self.assertTrue(third['metrics']['paired_comparison_complete'])
        self.assertEqual(third['requests_total'],4)
        with patch.object(runner,'api_key',side_effect=AssertionError('No key lookup expected')):
            fourth=self.execute(self.args(budget=10,resume=True))
        self.assertEqual(fourth['requests_this_invocation'],0)
        self.assertEqual(len(self.calls),4)
        self.assertEqual(len(set(self.calls)),4)
        args=self.args(resume=True)
        args.plan=True
        plan=self.execute(args)
        self.assertEqual(plan['remaining_slots'],0)
        self.assertEqual(plan['requests_already_attempted'],4)
        self.assertEqual(plan['next_invocation_request_ceiling'],0)

    def test_request_is_reserved_on_disk_before_provider_call(self):
        def checked(case,questions):
            checkpoint=self.checkpoint()
            self.assertEqual(checkpoint['slots']['case-a:taxonomy']['status'],'in_flight')
            self.assertEqual(len(checkpoint['attempts']),1)
            return self.taxonomy(case,questions)
        self.execute(self.args(),taxonomy=checked)

    def test_lifetime_ceiling_applies_across_resumes(self):
        first=self.execute(self.args(budget=10,total=1))
        self.assertEqual(first['requests_total'],1)
        self.assertEqual(first['status'],'total_budget_exhausted')
        second=self.execute(self.args(budget=10,total=1,resume=True))
        self.assertEqual(second['requests_this_invocation'],0)
        self.assertEqual(len(self.calls),1)
        with self.assertRaisesRegex(ValueError,'ceiling'):
            self.execute(self.args(total=2,resume=True))

    def test_quota_failure_stops_and_requires_explicit_retry(self):
        error=RuntimeError('provider detail offline-private-key')
        error.status_code=429
        with patch.object(runner,'api_key',return_value='offline-private-key'):
            first=self.execute(self.args(budget=10),taxonomy=Mock(side_effect=error))
        self.assertEqual(first['requests_total'],1)
        self.assertIsNone(first['metrics'])
        self.assertEqual(first['attempt_outcomes']['failed'],1)
        self.assertEqual(self.checkpoint()['attempts'][0]['http_status'],429)
        second=self.execute(self.args(budget=10,resume=True))
        self.assertEqual(second['requests_this_invocation'],0)
        self.assertEqual(second['status'],'retry_flag_required')
        third=self.execute(self.args(budget=1,resume=True,retry=True))
        self.assertEqual(third['requests_total'],2)
        serialized=(self.folder/'run/checkpoint.json').read_text(encoding='utf-8')
        self.assertNotIn('offline-private-key',serialized)
        self.assertNotIn('provider detail',serialized)

    def test_timeout_and_bad_json_each_stop_after_one_attempt(self):
        for error in (TimeoutError('private detail'),ValueError('bad model JSON')):
            with self.subTest(error=type(error).__name__):
                args=self.args(budget=10)
                args.run_dir=self.folder/type(error).__name__
                report=self.execute(args,taxonomy=Mock(side_effect=error))
                self.assertEqual(report['requests_total'],1)
                self.assertEqual(report['slot_counts']['pending'],3)
                self.assertIsNone(report['metrics'])

    def test_literal_empty_response_is_failed_spent_and_never_scored_or_retried(self):
        for system in ('taxonomy','baseline'):
            for index, raw in enumerate(('', '   ', None)):
                with self.subTest(system=system, raw=raw):
                    args=self.args(budget=10,systems=(system,))
                    args.run_dir=self.folder/f'empty-{system}-{index}'
                    with patch.object(classifier,'_call_llm',return_value=raw) as call:
                        result=runner.execute(args,evaluation.run_taxonomy_classifier,evaluation.run_baseline,
                                              evaluation.macro_f1_and_per_class,evaluation.novel_detection_stats)
                        self.assertEqual(call.call_count,1)
                        self.assertEqual(result['n_failed'],1)
                        self.assertEqual(result['failed_cases'],['case-a'])
                        self.assertEqual(result['requests_total'],1)
                        self.assertIsNone(result['metrics'])
                        args.resume=True
                        resumed=runner.execute(args,evaluation.run_taxonomy_classifier,evaluation.run_baseline,
                                               evaluation.macro_f1_and_per_class,evaluation.novel_detection_stats)
                        self.assertEqual(resumed['requests_this_invocation'],0)
                        self.assertEqual(call.call_count,1)
                        self.assertEqual(resumed['status'],'retry_flag_required')

    def test_interrupt_is_spent_and_not_silently_retried(self):
        first=self.execute(self.args(budget=10),taxonomy=Mock(side_effect=KeyboardInterrupt))
        self.assertEqual(first['status'],'interrupted')
        self.assertEqual(first['requests_total'],1)
        second=self.execute(self.args(resume=True))
        self.assertEqual(second['requests_this_invocation'],0)
        third=self.execute(self.args(resume=True,retry=True))
        self.assertEqual(third['requests_total'],2)

    def test_hard_crash_reservation_requires_retry_and_still_counts(self):
        self.execute(self.args(),taxonomy=Mock(side_effect=KeyboardInterrupt))
        checkpoint=self.checkpoint()
        checkpoint['slots']['case-a:taxonomy']['status']='in_flight'
        checkpoint['attempts'][0]['status']='in_flight'
        runner.atomic_json(self.folder/'run/checkpoint.json',checkpoint)
        self.assertEqual(self.execute(self.args(resume=True))['requests_this_invocation'],0)
        self.assertEqual(self.execute(self.args(resume=True,retry=True))['requests_total'],2)

    def test_model_or_case_drift_refuses_resume_without_calling(self):
        self.execute(self.args())
        self.calls.clear()
        changed=replace(runtime_settings(),model='different-model')
        with patch.object(runner,'runtime_settings',return_value=changed):
            with self.assertRaisesRegex(ValueError,'Cannot resume'):
                self.execute(self.args(resume=True))
        self.cases[0]['student_answer']='Changed content'
        self.cases_path.write_text(json.dumps({'kind':'test_fixture','cases':self.cases}),encoding='utf-8')
        with self.assertRaisesRegex(ValueError,'Cannot resume'):
            self.execute(self.args(resume=True))
        self.assertEqual(self.calls,[])

    def test_existing_or_corrupt_checkpoint_is_not_overwritten(self):
        self.execute(self.args())
        with self.assertRaisesRegex(ValueError,'checkpoint exists'):
            self.execute(self.args())
        p=self.folder/'run/checkpoint.json'
        p.write_text('{broken',encoding='utf-8')
        with self.assertRaises(ValueError): self.execute(self.args(resume=True))
        self.assertEqual(p.read_text(encoding='utf-8'),'{broken')

    def test_missing_key_and_plan_make_no_requests(self):
        args=self.args()
        args.plan=True
        with patch.object(runner,'api_key',side_effect=AssertionError('No key needed')):
            self.assertEqual(self.execute(args)['status'],'plan_only')
        self.assertFalse((self.folder/'run').exists())
        with patch.dict(os.environ,{'LLM_API_KEY':''}):
            with self.assertRaises(RuntimeError): self.execute(self.args())
        self.assertEqual(len(self.checkpoint()['attempts']),0)
        self.assertEqual(self.calls,[])

    def test_other_provider_is_rejected_before_calls(self):
        with patch.dict(os.environ,{'LLM_PROFILE':'groq'}):
            with self.assertRaisesRegex(ValueError,'shipping NVIDIA'):
                self.execute(self.args())
        self.assertEqual(self.calls,[])

    def test_development_smoke_suppresses_benchmark_metrics(self):
        self.cases_path.write_text(json.dumps({'kind':'development_smoke','cases':self.cases}),encoding='utf-8')
        result=self.execute(self.args(budget=4))
        self.assertTrue(result['complete'])
        self.assertIsNone(result['metrics'])
        self.assertIn('not a model-quality benchmark',result['claim_note'])

    def test_subset_is_not_a_completed_full_dataset(self):
        args=self.args(budget=2)
        args.limit=1
        result=self.execute(args)
        self.assertTrue(result['complete'])
        self.assertTrue(result['is_subset'])
        self.assertEqual(result['dataset_case_count'],2)
        self.assertIn('not a completed full-dataset',result['claim_note'])

    def test_same_run_directory_rejects_concurrent_writer(self):
        self.folder.joinpath('locked').mkdir()
        with runner.run_lock(self.folder/'locked'):
            with self.assertRaisesRegex(ValueError,'Another evaluator'):
                with runner.run_lock(self.folder/'locked'): pass
        with runner.run_lock(self.folder/'locked'): pass


class ModelConfigTests(unittest.TestCase):
    def test_baseline_string_boolean_is_a_failure_not_a_prediction(self):
        case={'id':'test','category':'correct','question_id':'q','student_answer':'An answer','expected_misconceptions':[]}
        with patch.object(evaluation,'naive_baseline_diagnose',return_value={'is_correct':'false'}):
            with self.assertRaisesRegex(ValueError,'JSON boolean'):
                evaluation.run_baseline(case,{'q':{'prompt':'Question','correct_answer':'Reference'}})

    def test_profile_rejects_a_different_model_override(self):
        with patch.dict(os.environ,{'LLM_PROFILE':'nvidia','LLM_MODEL':'wrong-model'},clear=True):
            with self.assertRaisesRegex(ValueError,'conflicts'):runtime_settings()

    def test_public_settings_never_include_key(self):
        with patch.dict(os.environ,{'LLM_PROFILE':'nvidia','LLM_API_KEY':'offline-private-key'},clear=True):
            settings=runtime_settings()
        self.assertEqual(settings.profile,'nvidia')
        self.assertNotIn('offline-private-key',json.dumps(settings.public_metadata()))
        self.assertNotIn('api_key',settings.public_metadata())

    def test_sdk_has_no_hidden_retry_and_uses_locked_parameters(self):
        with patch.dict(os.environ,{'LLM_PROFILE':'nvidia','LLM_API_KEY':'offline-private-key'},clear=True), \
             patch('openai.OpenAI') as factory:
            factory.return_value.chat.completions.create.return_value.choices[0].message.content='{"ok": true}'
            self.assertEqual(classifier._call_llm('A prompt'),'{"ok": true}')
        self.assertEqual(factory.call_args.kwargs['max_retries'],0)
        self.assertEqual(factory.call_args.kwargs['timeout'],90)
        sent=factory.return_value.chat.completions.create.call_args.kwargs
        self.assertEqual(sent['model'],'nvidia/nemotron-3.5-lightning-30b-a3b')
        self.assertEqual(sent['temperature'],0.2)
        self.assertEqual(sent['top_p'],1.0)
        self.assertEqual(sent['max_tokens'],4096)
        self.assertEqual(sent['extra_body'], {'chat_template_kwargs': {'enable_thinking': False}})



if __name__=='__main__':unittest.main()
