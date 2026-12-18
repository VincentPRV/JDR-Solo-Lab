import unittest
from unittest.mock import patch
import io
import json
from adapter import ChatAdapter

class AdapterTests(unittest.TestCase):
    def test_completion(self):
        a=ChatAdapter('http://localhost:11434/v1','local-model')
        with patch('urllib.request.urlopen',return_value=io.BytesIO(b'{"choices":[{"message":{"content":"Bonjour"}}]}')) as call:
            self.assertEqual(a.complete([{'role':'user','content':'Salut'}]),'Bonjour')
            req=call.call_args.args[0]
            self.assertEqual(req.full_url,'http://localhost:11434/v1/chat/completions')
            self.assertEqual(json.loads(req.data)['model'],'local-model')
    def test_insecure_remote(self):
        with self.assertRaises(ValueError): ChatAdapter('http://example.org/v1','test')
