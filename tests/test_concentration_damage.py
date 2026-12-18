import tempfile
import unittest
from pathlib import Path
from campaign import Session
from transaction import apply

class ConcentrationDamageTests(unittest.TestCase):
    def test_damage_and_failure(self):
        with tempfile.TemporaryDirectory() as d:
            s=Session(Path(d)/'game.db')
            try:
                s.characters.create('hero','Ariane',40)
                s.concentration.start('hero','Bless',[('hero','bonus')])
                apply(s,'Blessure.',[{'op':'damage','actor':'hero','amount':25}])
                self.assertEqual(s.concentration.pending('hero')[0][1],12)
                self.assertFalse(s.concentration.resolve('hero',[5],2)['success'])
                self.assertIsNone(s.concentration.current('hero'))
                s.concentration.start('hero','Bless')
                apply(s,'Inconsciente.',[{'op':'damage','actor':'hero','amount':15}])
                self.assertIsNone(s.concentration.current('hero'))
                self.assertEqual(s.concentration.pending('hero'),[])
            finally: s.close()
