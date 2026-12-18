import unittest
from death import Life,hurt,heal,stabilize,death_save

class DeathTests(unittest.TestCase):
    def test_massive(self):
        self.assertTrue(hurt(Life(6,12),18).dead)
        self.assertFalse(hurt(Life(6,12),17).dead)
        self.assertTrue(hurt(Life(6,12),6,monster=True).dead)
    def test_saves(self):
        s=Life(0,12)
        self.assertEqual(death_save(s,1).failures,2)
        self.assertTrue(death_save(death_save(s,1),9).dead)
        self.assertEqual(death_save(s,20).hp,1)
        s=death_save(death_save(death_save(s,10),11),12)
        self.assertTrue(s.stable)
        self.assertEqual(s.successes,0)
        s=hurt(s,1,critical=True)
        self.assertFalse(s.stable)
        self.assertEqual(s.failures,2)
        self.assertEqual(heal(s,3),Life(3,12))
    def test_temporary_hp(self):
        self.assertEqual(hurt(Life(6,12,5),7),Life(4,12))
        self.assertTrue(hurt(Life(0,12),12).dead)
