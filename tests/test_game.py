import unittest
import tempfile
from pathlib import Path
from campaign import Session
from game import Game

class FakeAdapter:
    def __init__(self,replies): self.replies=iter(replies)
    def complete(self,messages): return next(self.replies)

class GameTests(unittest.TestCase):
    def test_turn(self):
        with tempfile.TemporaryDirectory() as d:
            s=Session(Path(d)/'game.db')
            try:
                a=FakeAdapter(['{"operation":"ability_check","arguments":{"rolls":[11],"bonus":8,"dc":15}}','{"narration":"Vous trouvez une piste."}'])
                self.assertEqual(Game(s,a,'Test').turn('Je cherche. 11'),'Vous trouvez une piste.')
                self.assertEqual([x['kind'] for x in s.events.history()],['player','gm'])
                self.assertEqual(len(s.events.history(gm=True)),3)
            finally: s.close()
