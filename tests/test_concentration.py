import unittest
import tempfile
from pathlib import Path
from campaign import Session, restore
from concentration import concentration_dc

class ConcentrationTests(unittest.TestCase):
    def test_dc(self):
        self.assertEqual(concentration_dc(7),10)
        self.assertEqual(concentration_dc(25),12)
        self.assertEqual(concentration_dc(100),30)
    def test_replacement_and_restore(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            s=Session(root/'live.db')
            try:
                s.characters.create('hero','Ariane',12)
                s.concentration.start('hero','Bless',[('ally','bonus')])
                s.concentration.start('hero','Shield of Faith',[('hero','AC+2')])
                self.assertEqual(s.concentration.current('hero')['effects'],[('hero','AC+2')])
                fingerprint=s.snapshot(root/'save.db')
            finally: s.close()
            s=restore(root/'save.db',root/'resume.db',fingerprint)
            try:
                self.assertEqual(s.concentration.current('hero')['spell'],'Shield of Faith')
                s.concentration.end('hero')
                self.assertIsNone(s.concentration.current('hero'))
                self.assertEqual(s.concentration.db.execute('SELECT COUNT(*) FROM concentration_effects').fetchone()[0],0)
            finally: s.close()
