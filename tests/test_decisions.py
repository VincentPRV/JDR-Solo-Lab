import unittest
from unittest.mock import patch
from decisions import validate,commit_approved

class DecisionTests(unittest.TestCase):
    def test_approval(self):
        p={'narration':'Un achat.','changes':[{'op':'money','actor':'pj','delta':-10}]}
        token=validate(p)
        with patch('decisions.apply',return_value=1) as apply:
            self.assertEqual(commit_approved(None,p,token),1)
            p['changes'][0]['delta']=-100
            with self.assertRaises(ValueError): commit_approved(None,p,token)
            self.assertEqual(apply.call_count,1)
    def test_unknown(self):
        with self.assertRaises(ValueError): validate({'narration':'Test','changes':[{'op':'resurrect'}]})
