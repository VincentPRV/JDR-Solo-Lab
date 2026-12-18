import tempfile
import unittest
from pathlib import Path
from campaign import Session, restore
from decisions import validate, commit_approved

class IntegratedSessionTests(unittest.TestCase):
    def test_scene_and_restore(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            s=Session(root/'play.db')
            try:
                s.characters.create('hero','Ariane',12,100)
                s.events.append('player',{'text':'Je prends la corde.'})
                proposal={'narration':'Vous achetez une corde.','changes':[{'op':'money','actor':'hero','delta':-30},{'op':'item','actor':'hero','item':'rope','delta':1},{'op':'time','minutes':5}]}
                event=commit_approved(s,proposal,validate(proposal))
                s.graph.node('hero','person','Ariane')
                s.graph.node('rope','item','Corde')
                s.graph.link('hero','rope','possesses',event)
                s.canon.record('rope','owner','hero','fact',event)
                s.context.record('fact-rope','rope','Corde achetée',public=True)
                fingerprint=s.snapshot(root/'save.db')
            finally:
                s.close()
            restored=restore(root/'save.db',root/'resume.db',fingerprint)
            try:
                self.assertEqual(restored.world.now(),5)
                self.assertEqual(restored.characters.db.execute("SELECT copper FROM characters WHERE id='hero'").fetchone()[0],70)
                self.assertEqual(restored.characters.db.execute("SELECT quantity FROM inventory WHERE actor='hero' AND item='rope'").fetchone()[0],1)
                self.assertEqual(restored.context.brief(['rope'],'hero')[0]['body'],'Corde achetée')
                self.assertEqual(restored.graph.neighbors('hero')[0]['target'],'rope')
                self.assertEqual(restored.canon.history('rope')[0]['value'],'hero')
                self.assertEqual(restored.events.history()[-1]['payload']['text'],'Vous achetez une corde.')
            finally:
                restored.close()
