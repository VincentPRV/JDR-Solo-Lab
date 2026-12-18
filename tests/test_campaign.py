import unittest
import tempfile
from pathlib import Path
from campaign import Session, restore

class SessionTests(unittest.TestCase):
    def test_roundtrip(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            s=Session(p/'live.db')
            s.events.append('rp',{'text':'Bonjour'})
            s.context.record('F1','N1','secret',actors=['N2'])
            s.world.schedule('E1','N1',20,'Depart')
            s.world.advance(10)
            s.ambitions.create('A1','RP1','Found a guild')
            fingerprint=s.snapshot(p/'save.db')
            s.world.advance(30)
            s.close()
            r=restore(p/'save.db',p/'restored.db',fingerprint)
            self.assertEqual(r.world.now(),10)
            self.assertEqual(r.events.history()[0]['payload']['text'],'Bonjour')
            self.assertEqual(r.context.brief(['N1'],'N2')[0]['body'],'secret')
            self.assertEqual(r.context.brief(['N1'],'N3'),[])
            self.assertEqual(r.ambitions.db.execute('SELECT goal FROM ambitions').fetchone()[0],'Found a guild')
            self.assertEqual(r.world.advance(10)[0]['id'],'E1')
            r.close()
            with self.assertRaises(ValueError): restore(p/'save.db',p/'bad.db','bad')
