import unittest
import tempfile
from pathlib import Path
from context import Context

class ContextTests(unittest.TestCase):
    def test_knowledge_and_reopen(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'world.db'
            c=Context(p)
            c.record('F1','N1','secret',actors=['N2'])
            c.record('F2','N1','public',public=True)
            c.record('F3','N3','unrelated',public=True)
            self.assertEqual([x['id'] for x in c.brief(['N1'],'N4')],['F2'])
            self.assertEqual([x['id'] for x in c.brief(['N1'],'N2')],['F1','F2'])
            c.learn('F1','N4'); c.close()
            c=Context(p)
            self.assertEqual([x['id'] for x in c.brief(['N1'],'N4')],['F1','F2'])
            c.close()
    def test_atomic_record(self):
        c=Context(':memory:')
        with self.assertRaises(Exception): c.record('F1','N1','secret',actors=['N2','N2'])
        self.assertEqual(c.brief(['N1'],'N2'),[])
        c.close()
