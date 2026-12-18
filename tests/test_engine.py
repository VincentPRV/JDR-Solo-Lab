import unittest
import tempfile
from pathlib import Path
from engine import Campaign, check

class EngineTests(unittest.TestCase):
    def test_persistence_and_secrets(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'a.db'
            c=Campaign(p)
            c.append('rp',{'text':'Je prie la Lune.'})
            c.append('secret',{'text':'secret'},True)
            c.close()
            c=Campaign(p)
            self.assertEqual(c.history()[0]['payload']['text'],'Je prie la Lune.')
            self.assertEqual(len(c.history()),1)
            self.assertEqual(len(c.history(gm=True)),2)
            c.close()
    def test_isolation(self):
        with tempfile.TemporaryDirectory() as d:
            a=Campaign(Path(d)/'a.db'); b=Campaign(Path(d)/'b.db')
            a.append('rp',{'text':'A'})
            self.assertEqual(b.history(),[])
            a.close(); b.close()
    def test_check(self):
        self.assertTrue(check(11,8,15)['success'])
        self.assertFalse(check(7,0,15)['success'])
        with self.assertRaises(ValueError): check(21,0,15)
