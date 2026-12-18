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
                a=FakeAdapter(['{"roll_request":{"kind":"check","bonus":8,"target":15,"mode":"normal","reason":"Perception"}}'])
                self.assertIn('1d20',Game(s,a,'Test').turn('Je cherche.'))
                with self.assertRaises(ValueError):
                    Game(s,a,'Test').turn('21')
                b=FakeAdapter(['{"narration":"Vous trouvez une piste."}'])
                self.assertEqual(Game(s,b,'Test').turn('11'),'Vous trouvez une piste.')
                result=next(x for x in s.events.history() if x['kind']=='roll_result')
                self.assertEqual(result['payload']['result']['total'],19)
                with self.assertRaises(ValueError):
                    Game(s,FakeAdapter(['{"operation":"ability_check","arguments":{"rolls":[20],"bonus":8,"dc":15}}']),'Test').turn('Je cherche encore.')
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

    def test_atomic_purchase(self):
        import json
        with tempfile.TemporaryDirectory() as d:
            s=Session(Path(d)/'game.db')
            try:
                s.characters.create('hero','Ariane',12,100)
                proposal={'narration':'Vous achetez une corde.','changes':[{'op':'money','actor':'hero','delta':-30},{'op':'item','actor':'hero','item':'rope','delta':1},{'op':'time','minutes':5}]}
                self.assertEqual(Game(s,FakeAdapter([json.dumps(proposal)]),'Test').turn('J’achète la corde pour 30 pc.'),proposal['narration'])
                self.assertEqual(s.world.now(),5)
                self.assertEqual(s.characters.db.execute("SELECT copper FROM characters WHERE id='hero'").fetchone()[0],70)
                self.assertEqual(s.events.history()[-1]['payload']['player_event'],1)
                proposal['changes'][0]['delta']=-100
                with self.assertRaises(ValueError):
                    Game(s,FakeAdapter([json.dumps(proposal)]),'Test').turn('Nouvel achat.')
                self.assertEqual(s.world.now(),5)
                self.assertEqual(s.characters.db.execute("SELECT quantity FROM inventory WHERE actor='hero' AND item='rope'").fetchone()[0],1)
                self.assertEqual([e['kind'] for e in s.events.history()],['player','gm','player'])
            finally: s.close()

    def test_hp_and_resources_atomic(self):
        import json
        with tempfile.TemporaryDirectory() as d:
            s=Session(Path(d)/'game.db')
            try:
                s.characters.create('hero','Ariane',12)
                s.characters.resource('hero','slot1',2)
                def turn(changes):
                    return Game(s,FakeAdapter([json.dumps({'narration':'Résolution.','changes':changes})]),'Test').turn('Action de test')
                turn([{'op':'damage','actor':'hero','amount':7}])
                turn([{'op':'heal','actor':'hero','amount':20},{'op':'resource','actor':'hero','name':'slot1','delta':-1}])
                self.assertEqual(s.characters.db.execute("SELECT hp FROM characters").fetchone()[0],12)
                with self.assertRaises(ValueError):
                    turn([{'op':'damage','actor':'hero','amount':3},{'op':'resource','actor':'hero','name':'slot1','delta':-2}])
                self.assertEqual(s.characters.db.execute("SELECT hp FROM characters").fetchone()[0],12)
                self.assertEqual(s.characters.db.execute("SELECT current FROM resources").fetchone()[0],1)
            finally: s.close()

    def test_damage_dice_and_simulation(self):
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as d:
            s=Session(Path(d)/'game.db')
            try:
                request='{"roll_request":{"kind":"dice","count":2,"sides":6,"bonus":2,"reason":"Dégâts"}}'
                self.assertIn('2d6',Game(s,FakeAdapter([request]),'Test').turn('Je frappe.'))
                with self.assertRaises(ValueError):
                    Game(s,FakeAdapter([]),'Test').turn('7 1')
                Game(s,FakeAdapter(['{"narration":"Touché."}']),'Test').turn('3 4')
                result=[e for e in s.events.history() if e['kind']=='roll_result'][-1]['payload']['result']
                self.assertEqual(result['total'],9)
                self.assertFalse(result['simulated'])
                Game(s,FakeAdapter([request]),'Test').turn('Autre attaque.')
                with patch('game.world_roll',return_value={'rolls':[2,5],'total':7}):
                    Game(s,FakeAdapter(['{"narration":"Touché."}']),'Test').turn('simule')
                result=[e for e in s.events.history() if e['kind']=='roll_result'][-1]['payload']['result']
                self.assertTrue(result['simulated'])
                self.assertEqual(result['total'],9)
            finally: s.close()
