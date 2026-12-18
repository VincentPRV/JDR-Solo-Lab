import unittest
import tempfile
from pathlib import Path
from campaign import Session
from protocol import Protocol

class ProtocolTests(unittest.TestCase):
    def test_dispatch(self):
        with tempfile.TemporaryDirectory() as d:
            s=Session(Path(d)/'game.db')
            try:
                p=Protocol(s)
                p.dispatch({'operation':'record_event','arguments':{'kind':'secret','payload':{'text':'hidden'},'private':True}})
                self.assertEqual(p.player_history(),[])
                self.assertEqual(len(p.dispatch({'operation':'history','arguments':{}})),1)
                self.assertEqual(p.dispatch({'operation':'ability_check','arguments':{'rolls':[11],'bonus':8,'dc':15}})['total'],19)
                with self.assertRaises(ValueError): p.dispatch({'operation':'close','arguments':{}})
            finally:
                s.close()
