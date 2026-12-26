"""API behavior tests. Provider calls are mocked; these tests spend no quota."""
import os
import time
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient
from app import dashboard_api as api
from app.classifier import Diagnosis, MisconceptionHit


class DashboardApiTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(api.app)
        api.sessions.clear()
        self.environment = patch.dict(os.environ, {"LLM_API_KEY": "private-test-value", "LLM_SERVICE": "Test provider"})
        self.environment.start()
        self.addCleanup(self.environment.stop)

    def test_bootstrap_keeps_keys_and_seed_reference_private(self):
        response = self.client.get('/api/bootstrap')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()['questions']), 8)
        self.assertNotIn('private-test-value', response.text)
        self.assertNotIn('correct_answer', response.text)

    def test_seed_diagnosis_and_followup_use_server_context(self):
        d = Diagnosis([MisconceptionHit('velocity_acceleration_confusion', 'Velocity and acceleration', .9)], False, 'Zero velocity is not zero acceleration.', 'What does gravity do?')
        with patch.object(api, 'diagnose', return_value=d) as initial:
            response = self.client.post('/api/diagnose', json={'question_id':'q1','answer':'It stops so acceleration is zero.'})
        self.assertEqual(response.status_code, 200)
        self.assertNotIn('raw_model_output', response.text)
        self.assertIn('acceleration is still', initial.call_args.args[1])
        session = response.json()['session_id']
        with patch.object(api, 'diagnose_followup', return_value=Diagnosis(is_correct=True)) as followup:
            checked = self.client.post('/api/followup', json={'session_id':session, 'reply':'Gravity still accelerates it down.'})
        self.assertTrue(checked.json()['diagnosis']['is_correct'])
        self.assertEqual(followup.call_args.args[2], 'It stops so acceleration is zero.')

    def test_clarification_then_diagnosis_updates_session_context(self):
        unclear=Diagnosis(is_correct=None,needs_clarification=True,
                          clarification_question='Why do you think that?',explanation='No reasoning yet.')
        with patch.object(api,'diagnose',return_value=unclear):
            response=self.client.post('/api/diagnose',json={'question_id':'q1','answer':'zero'})
        self.assertIsNone(response.json()['diagnosis']['is_correct'])
        sid=response.json()['session_id']
        sound=Diagnosis(is_correct=True,explanation='Sound reasoning.')
        with patch.object(api,'diagnose_followup',return_value=sound) as call:
            checked=self.client.post('/api/followup',json={'session_id':sid,'reply':'Gravity still acts.'})
        self.assertTrue(checked.json()['diagnosis']['is_correct'])
        self.assertTrue(call.call_args.args[3].needs_clarification)
        self.assertEqual(api.sessions[sid][3],'Gravity still acts.')
        self.assertIs(api.sessions[sid][4],sound)

    def test_invalid_output_is_retried_once_and_logged_without_student_text(self):
        good = Diagnosis(is_correct=True, explanation="Sound.")
        bad = api.DiagnosisValidationError("Diagnosis is missing required fields.")
        body = {"question_id": "q1", "answer": "private student text"}
        for effects, status in (([bad, good], 200), ([bad, bad], 502), ([ValueError("private detail"), good], 200)):
            with patch.object(api, "diagnose", side_effect=effects) as call, \
                    self.assertLogs("uvicorn.error", "WARNING") as logs:
                self.assertEqual(self.client.post("/api/diagnose", json=body).status_code, status)
            self.assertEqual(call.call_count, 2)
            self.assertIn("retrying once", logs.output[0])
            self.assertNotIn("private", " ".join(logs.output))

    def test_provider_errors_are_not_retried(self):
        quota = RuntimeError("quota")
        quota.status_code = 429
        for error, status in ((TimeoutError(), 504), (quota, 429)):
            with patch.object(api, "diagnose", side_effect=error) as call:
                response = self.client.post("/api/diagnose", json={"question_id": "q1", "answer": "It stops."})
            self.assertEqual((response.status_code, call.call_count), (status, 1))

    def test_classroom_rows_carry_the_text_that_was_analyzed(self):
        rows = self.client.get("/api/bootstrap").json()["classroom"]["per_student"]
        self.assertEqual(len(rows), 25)
        self.assertTrue(all(row["answer"].strip() for row in rows))
        self.assertIn("no real outward force", next(r for r in rows if r["student_id"] == "S11")["answer"])

    def test_transfer_bank_covers_every_concept(self):
        import json
        bank = json.loads((api.DATA / "transfer_questions.json").read_text(encoding="utf-8"))["questions"]
        known = {m["id"] for m in api.load_misconceptions()["misconceptions"]}
        self.assertEqual(len(bank), 8)
        self.assertEqual({q["misconception_id"] for q in bank}, known)
        self.assertEqual(len({q["id"] for q in bank}), 8)
        self.assertFalse({q["prompt"] for q in bank} & {q["prompt"] for q in api.load_questions()["questions"]})

    def test_unfamiliar_error_offers_the_seed_questions_concept(self):
        novel = Diagnosis([MisconceptionHit("novel", None, .9)], False, "No.", "Why?")
        for question in api.load_questions()["questions"]:
            offer = api.transfer_question(novel, question["prompt"])
            self.assertEqual(offer["misconception_id"], question["likely_misconceptions"][0])
        self.assertIn("Moon", api.transfer_question(novel, api.load_questions()["questions"][2]["prompt"])["prompt"])
        self.assertIsNone(api.transfer_question(novel, "A teacher's own question"))
        self.assertIsNone(api.transfer_question(Diagnosis(is_correct=True), question["prompt"]))

    def test_transfer_requires_sound_reply_and_uses_independent_prompt(self):
        hit = MisconceptionHit("velocity_acceleration_confusion", "Velocity", .9)
        with patch.object(api, "diagnose", return_value=Diagnosis([hit], False)):
            initial = self.client.post("/api/diagnose", json={"question_id":"q1","answer":"It stops."}).json()
        body = {"session_id":initial["session_id"],"reply":"Gravity acts."}
        transfer = {**body,"question_id":"t6"}
        self.assertEqual(self.client.post("/api/transfer",json=transfer).status_code,409)
        with patch.object(api,"diagnose_followup",return_value=Diagnosis(is_correct=True)):
            checked = self.client.post("/api/followup",json=body).json()
        offer = checked["transfer_question"]
        self.assertEqual(offer["id"],"t6")
        self.assertEqual(set(offer),{"id","prompt"})
        with patch.object(api,"diagnose",return_value=Diagnosis(is_correct=True)) as call:
            self.assertEqual(self.client.post("/api/transfer",json={**transfer,"question_id":"t1"}).status_code,409)
            response = self.client.post("/api/transfer",json=transfer)
            self.assertEqual(response.status_code,200)
            self.assertTrue(response.json()["diagnosis"]["is_correct"])
            self.assertEqual(call.call_args.args[0],offer["prompt"])
            self.assertEqual(call.call_args.args[2],body["reply"])
            self.assertNotIn("It stops.",call.call_args.args)
            call.assert_called_once()
        with patch.object(api,"diagnose_followup",return_value=Diagnosis([hit],False)):
            checked = self.client.post("/api/followup",json=body).json()
        self.assertIsNone(checked["transfer_question"])
        self.assertEqual(self.client.post("/api/transfer",json=transfer).status_code,409)

    def test_custom_reference_is_required_and_passed_to_classifier(self):
        invalid = self.client.post('/api/diagnose', json={'question':'A custom question','answer':'An answer'})
        self.assertEqual(invalid.status_code, 422)
        with patch.object(api, 'diagnose', return_value=Diagnosis(is_correct=True)) as diagnose:
            valid = self.client.post('/api/diagnose', json={'question':'An elevator rises steadily?','reference':'Zero net force.','answer':'Forces balance.'})
        self.assertEqual(valid.status_code, 200)
        self.assertEqual(diagnose.call_args.args, ('An elevator rises steadily?', 'Zero net force.', 'Forces balance.'))

    def test_no_key_and_empty_answer_cannot_call_model(self):
        with patch.object(api, 'diagnose') as diagnose:
            self.assertEqual(self.client.post('/api/diagnose', json={'question_id':'q1','answer':'   '}).status_code, 422)
            with patch.dict(os.environ, {'LLM_API_KEY':'', 'NVIDIA_API_KEY':'', 'GROQ_API_KEY':''}):
                self.assertEqual(self.client.post('/api/diagnose', json={'question_id':'q1','answer':'Something'}).status_code, 503)
            diagnose.assert_not_called()

    def test_rate_limit_message_does_not_leak_provider_details(self):
        error = RuntimeError('secret provider detail private-test-value')
        error.status_code = 429
        with patch.object(api, 'diagnose', side_effect=error):
            response = self.client.post('/api/diagnose', json={'question_id':'q1','answer':'An answer'})
        self.assertEqual(response.status_code, 429)
        self.assertIn('allowance', response.json()['detail'])
        self.assertNotIn('private-test-value', response.text)

    def test_expired_followup_requires_new_diagnosis(self):
        api.sessions['expired-session'] = (time.monotonic()-3601, 'q', 'r', 'a', Diagnosis())
        with patch.object(api, 'diagnose_followup') as followup:
            response = self.client.post('/api/followup', json={'session_id':'expired-session','reply':'My reply'})
        self.assertEqual(response.status_code, 410)
        followup.assert_not_called()

    def test_unverifiable_evidence_fails_request_without_creating_session(self):
        import json
        from app import classifier
        payload={'misconceptions':[{'id':'velocity_acceleration_confusion','confidence':.9,'evidence_quote':'fabricated quote'}],
                 'is_correct':False,'needs_clarification':False,'clarification_question':'',
                 'explanation':'A model interpretation.','socratic_followup':'Why?'}
        with patch.object(classifier,'_call_llm',return_value=json.dumps(payload)) as call:
            response=self.client.post('/api/diagnose',json={'question_id':'q1','answer':'It stops so acceleration is zero.'})
        self.assertEqual(response.status_code,502)
        self.assertEqual(len(api.sessions),0)
        self.assertEqual(call.call_count, 2)  # one logged retry, then the error is shown
        self.assertNotIn('fabricated quote',response.text)

    def test_provider_timeout_is_a_distinct_recoverable_error(self):
        with patch.object(api, "diagnose", side_effect=TimeoutError("private detail")) as diagnose:
            response = self.client.post("/api/diagnose", json={"question_id":"q1", "answer":"An answer"})
        self.assertEqual(response.status_code, 504)
        self.assertIn("timed out", response.json()["detail"])
        self.assertNotIn("private detail", response.text)
        diagnose.assert_called_once()

    def test_invalid_model_json_is_recoverable(self):
        with patch.object(api, 'diagnose', side_effect=ValueError('bad JSON')):
            response = self.client.post('/api/diagnose', json={'question_id':'q1','answer':'An answer'})
        self.assertEqual(response.status_code, 502)
        self.assertIn('try again', response.json()['detail'])


if __name__ == '__main__':
    unittest.main()
