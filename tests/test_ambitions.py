import unittest
from ambitions import Ambitions

class AmbitionTests(unittest.TestCase):
    def test_player_choice_and_conditions(self):
        a=Ambitions(':memory:')
        a.create('A1','RP1','Found a guild')
        with self.assertRaises(ValueError): a.transition('A1','active','RP2')
        a.transition('A1','active','RP2',True)
        a.condition('C1','A1','Obtain premises')
        with self.assertRaises(ValueError): a.transition('A1','completed','EV1')
        a.set_condition('C1','met','EV2: donated premises')
        a.transition('A1','completed','EV3')
        self.assertEqual(a.db.execute('SELECT status FROM ambitions').fetchone()[0],'completed')
        a.close()
