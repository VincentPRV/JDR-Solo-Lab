import unittest
import tempfile
from pathlib import Path
from campaign import Session
from transaction import apply

class TransactionTests(unittest.TestCase):
    def test_commit_and_rollback(self):
        with tempfile.TemporaryDirectory() as d:
            s=Session(Path(d)/'game.db')
            try:
                s.characters.create('pj','Test',10,100)
                apply(s,'Achat.',[{'op':'money','actor':'pj','delta':-30},{'op':'item','actor':'pj','item':'rope','delta':1},{'op':'time','minutes':5}])
                before=s.events.history(gm=True)
                with self.assertRaises(ValueError):
                    apply(s,'Achat impossible.',[{'op':'time','minutes':20},{'op':'money','actor':'pj','delta':-100}])
                self.assertEqual(s.events.history(gm=True),before)
                self.assertEqual(s.world.now(),5)
                self.assertEqual(s.characters.db.execute("SELECT copper FROM characters WHERE id='pj'").fetchone()[0],70)
                self.assertEqual(s.characters.db.execute("SELECT quantity FROM inventory WHERE actor='pj'").fetchone()[0],1)
            finally: s.close()
