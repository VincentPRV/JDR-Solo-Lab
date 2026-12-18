import unittest
import sqlite3
from character import Characters
class CharacterTests(unittest.TestCase):
    def test_resources(self):
        c=Characters(':memory:')
        c.create('P1','Test',17,100)
        c.money('P1',-80)
        with self.assertRaises(ValueError): c.money('P1',-21)
        c.item('P1','arrow',14)
        c.item('P1','arrow',-1)
        with self.assertRaises(sqlite3.IntegrityError): c.item('P1','arrow',-14)
        c.resource('P1','slot1',2)
        c.spend('P1','slot1',2)
        with self.assertRaises(ValueError): c.spend('P1','slot1')
        self.assertEqual(c.hurt('P1',5)['hp'],12)
        c.close()
