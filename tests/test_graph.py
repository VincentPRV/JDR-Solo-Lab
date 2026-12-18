import tempfile
import unittest
from pathlib import Path
from engine import Campaign
from graph import Graph

class GraphTests(unittest.TestCase):
    def test_evidence_and_visibility(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'game.db'
            c=Campaign(p); g=Graph(p)
            try:
                e=c.append('rp',{'text':'Une promesse.'})
                s=c.append('secret',{'text':'Un secret.'},True)
                g.node('a','pnj','A'); g.node('b','lieu','B')
                g.link('a','b','promesse',e)
                g.link('a','b','secret',s)
                self.assertEqual(len(g.neighbors('a')),1)
                self.assertEqual(len(g.neighbors('a',True)),2)
                with self.assertRaises(Exception): g.link('a','b','invalide',999)
            finally: g.close(); c.close()
