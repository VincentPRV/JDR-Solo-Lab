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

    def test_rule_lookup(self):
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as d:
            s=Session(Path(d)/'game.db')
            try:
                a=FakeAdapter(['{"operation":"rule_lookup","arguments":{"query":"concentration"}}','{"narration":"SRD p. 190."}'])
                with patch('game.lookup',return_value={'status':'candidates','official':[{'page':190}]}) as lookup:
                    self.assertEqual(Game(s,a,'Test',srd_index='srd.db').turn('Je me concentre.'),'SRD p. 190.')
                    lookup.assert_called_once_with('srd.db','concentration',())
                self.assertEqual(s.events.history(gm=True)[1]['payload']['result']['official'][0]['page'],190)
            finally: s.close()
