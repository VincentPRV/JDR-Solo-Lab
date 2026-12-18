import tempfile
import unittest
from pathlib import Path
from engine import Campaign
from canon import Canon

class CanonTests(unittest.TestCase):
    def test_versions(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'game.db'
            c=Campaign(p); k=Canon(p)
            try:
                e=c.append('rp',{'text':'Aldric meurt.'})
                old=k.record('aldric','alive',False,'fact',e)
                e2=c.append('rp',{'text':'Une rumeur circule.'})
                k.record('aldric','alive',True,'rumor',e2)
                with self.assertRaises(ValueError): k.record('aldric','alive',True,'fact',e2)
                e3=c.append('rp',{'text':'Résurrection.'})
                k.record('aldric','alive',True,'fact',e3,previous=old)
                k.record('aldric','patron','X','secret',e3)
                self.assertEqual(len(k.history('aldric')),3)
                self.assertEqual(len(k.history('aldric',True)),4)
            finally: k.close(); c.close()
