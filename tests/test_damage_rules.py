import unittest
from rules import damage_dice, typed_damage

class DamageRulesTests(unittest.TestCase):
    def test_critical_all_groups(self):
        self.assertEqual(damage_dice([(1,6),(2,6),(1,4)],True),[(2,6),(4,6),(2,4)])
        self.assertEqual(damage_dice([(1,6)],False),[(1,6)])
    def test_srd_example(self):
        self.assertEqual(typed_damage(28,-5,True,True),22)
        self.assertEqual(typed_damage(7,resistant=True),3)
        self.assertEqual(typed_damage(7,vulnerable=True),14)
        self.assertEqual(typed_damage(7,immune=True),0)
        self.assertEqual(typed_damage(3,-5),0)
    def test_invalid(self):
        with self.assertRaises(ValueError): damage_dice([(0,6)],True)
        with self.assertRaises(ValueError): typed_damage(-1)
