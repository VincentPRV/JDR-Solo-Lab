import unittest
import tempfile
from pathlib import Path
from campaign import Session, restore
from transaction import apply

class VitalPersistenceTests(unittest.TestCase):
    def test_restore_and_death(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            s=Session(root/'live.db')
            try:
                s.characters.create('hero','Ariane',12)
                apply(s,'Inconsciente.',[{'op':'damage','actor':'hero','amount':12}])
                s.characters.save_against_death('hero',1)
                fingerprint=s.snapshot(root/'save.db')
            finally: s.close()
            s=restore(root/'save.db',root/'resume.db',fingerprint)
            try:
                self.assertEqual(s.characters.life('hero').failures,2)
                apply(s,'Nouvelle blessure.',[{'op':'damage','actor':'hero','amount':1}])
                self.assertTrue(s.characters.life('hero').dead)
                with self.assertRaises(ValueError):
                    apply(s,'Soins.',[{'op':'heal','actor':'hero','amount':5}])
                self.assertTrue(s.characters.life('hero').dead)
            finally: s.close()
