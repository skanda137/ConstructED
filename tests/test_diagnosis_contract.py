"""Strict evidence and abstention contracts; all responses are offline fixtures."""
import json
import unittest
from unittest.mock import patch
from app import classifier as c
import eval as evaluation

class DiagnosisContractTests(unittest.TestCase):
    text = 'At the top it stops, so acceleration is zero. The stored force runs out.'
    def payload(self):
        return {'misconceptions':[{'id':'velocity_acceleration_confusion','confidence':.9,'evidence_quote':'it stops, so acceleration is zero'}],
                'is_correct':False,'needs_clarification':False,'clarification_question':'',
                'explanation':'Velocity and acceleration are conflated.','socratic_followup':'What force acts at the top?'}
    def parse(self, payload, text=None):
        return c._parse_diagnosis(json.dumps(payload), c.load_misconceptions(), self.text if text is None else text)
    def test_compound_and_novel_quotes_are_verified_individually(self):
        data=self.payload()
        data['misconceptions'].extend([
            {'id':'impetus_force','confidence':.7,'evidence_quote':'The stored force runs out.'},
            {'id':'novel','confidence':.4,'evidence_quote':'At the top'}])
        d=self.parse(data)
        self.assertEqual(len(d.misconceptions),3)
        self.assertEqual(d.misconceptions[1].evidence_quote,'The stored force runs out.')
        data['misconceptions'][1]['evidence_quote']='stored force disappears'
        with self.assertRaisesRegex(ValueError,'verbatim substring'): self.parse(data)
    def test_missing_empty_paraphrased_and_case_changed_evidence_fail(self):
        for quote in (None,'','   ','It stops, so acceleration is zero','the ball stops','it stops ... zero'):
            data=self.payload(); data['misconceptions'][0]['evidence_quote']=quote
            with self.subTest(quote=quote), self.assertRaises(ValueError):self.parse(data)
    def test_clarification_is_abstention_not_correctness(self):
        data={'misconceptions':[],'is_correct':None,'needs_clarification':True,
              'clarification_question':'Why do you think that?','explanation':'The answer does not explain its reasoning.','socratic_followup':''}
        d=self.parse(data,'zero')
        self.assertTrue(d.needs_clarification); self.assertIsNone(d.is_correct)
        for key,value in [('is_correct',False),('is_correct',True),('clarification_question',''),('socratic_followup','A leading nudge?'),('misconceptions',self.payload()['misconceptions'])]:
            changed={**data,key:value}
            with self.subTest(key=key,value=value),self.assertRaises(ValueError): self.parse(changed)
    def test_schema_contradictions_and_invalid_confidence_fail(self):
        for changes in ({'is_correct':'false'},{'is_correct':True},{'is_correct':None},{'needs_clarification':'false'},
                        {'misconceptions':[]},{'socratic_followup':''},{'explanation':''}):
            with self.subTest(changes=changes),self.assertRaises(ValueError):self.parse({**self.payload(),**changes})
        for value in (True,-.1,1.1,float('nan'),float('inf'),'0.9'):
            data=self.payload();data['misconceptions'][0]['confidence']=value
            with self.subTest(value=value),self.assertRaises(ValueError):self.parse(data)
    def test_followup_quote_must_come_from_current_reply(self):
        data=self.payload()
        with patch.object(c,'_call_llm',return_value=json.dumps(data)) as call:
            with self.assertRaisesRegex(ValueError,'verbatim substring'):
                c.diagnose_followup('q','r',self.text,c.Diagnosis(), 'Gravity still acts downward.')
            call.assert_called_once()
    def test_clarification_is_not_exact_match_even_when_expected_labels_empty(self):
        case={'id':'a','question_id':'q','category':'correct','student_answer':'g','expected_misconceptions':[]}
        d=c.Diagnosis(is_correct=None,needs_clarification=True,clarification_question='Why?')
        with patch.object(evaluation,'diagnose',return_value=d):
            record=evaluation.run_taxonomy_classifier(case,{'q':{'prompt':'q','correct_answer':'r'}})
        self.assertTrue(record['needs_clarification'])
        self.assertFalse(record['exact_match']);self.assertFalse(record['correctness_call_matches'])
    def test_sound_reasoning_requires_no_labels_and_no_nudge(self):
        data={**self.payload(),'misconceptions':[],'is_correct':True,'socratic_followup':''}
        self.assertTrue(self.parse(data).is_correct)

    def test_all_known_beliefs_present_in_both_turns(self):
        taxonomy = c.load_misconceptions()
        self.assertEqual(set(c._BELIEFS), {m["id"] for m in taxonomy["misconceptions"]})
        rules = c._assessment_rules(taxonomy)
        self.assertIn(rules, c._build_diagnosis_prompt("q", "r", "answer", taxonomy))
        self.assertIn(rules, c._build_followup_prompt("q", "r", "old", "why", "new", [], taxonomy))
        for mid in c._BELIEFS:
            self.assertEqual(rules.count(" -> " + mid + "\n"), 1)

    def test_correction_does_not_inherit_previous_label(self):
        old = self.parse(self.payload())
        sound = {**self.payload(), "is_correct": True, "misconceptions": [],
                 "explanation": "Gravity continues to act.", "socratic_followup": ""}
        with patch.object(c, "_call_llm", return_value=json.dumps(sound)) as call:
            result = c.diagnose_followup("q", "r", self.text, old, "Gravity still acts.")
        call.assert_called_once()
        self.assertTrue(result.is_correct)
        self.assertEqual(result.misconception_ids, [])

    def test_novel_error_can_stand_alone(self):
        answer = "Gravity requires air to work."
        data = {**self.payload(), "misconceptions": [
            {"id": "novel", "confidence": 0.8, "evidence_quote": "requires air"}]}
        self.assertEqual(self.parse(data, answer).misconception_ids, ["novel"])
        del data["socratic_followup"]
        with self.assertRaisesRegex(ValueError, "missing required"):
            self.parse(data, answer)

if __name__=='__main__':unittest.main()
