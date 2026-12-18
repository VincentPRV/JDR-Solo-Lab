import unittest
from rules import modifier, proficiency, ability_check, attack, damage, world_roll
class RulesTests(unittest.TestCase):
    def test_checks(self):
        self.assertEqual(modifier(8),-1)
        self.assertEqual(proficiency(5),3)
        self.assertFalse(ability_check([20],0,25)['success'])
        self.assertTrue(ability_check([2,15],2,15,'advantage')['success'])
    def test_attacks(self):
        self.assertFalse(attack([1],99,10)['hit'])
        self.assertTrue(attack([20],0,99)['critical'])
    def test_damage(self):
        self.assertEqual(damage(5,3,10),dict(hp=0,temp=0,excess=2))
    def test_world_roll(self):
        r=world_roll(2,6)
        self.assertEqual(r['total'],sum(r['rolls']))
        self.assertTrue(all(1<=x<=6 for x in r['rolls']))
