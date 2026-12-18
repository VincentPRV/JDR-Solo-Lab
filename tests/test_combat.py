import unittest
from combat import Combat
class CombatTests(unittest.TestCase):
    def test_turns(self):
        c=Combat(':memory:')
        c.start([('P',15,0),('N',10,0)])
        self.assertEqual(c.current()['actor'],'P')
        c.spend('P','action')
        with self.assertRaises(ValueError): c.spend('P','action')
        with self.assertRaises(ValueError): c.spend('N','bonus')
        c.spend('N','reaction')
        self.assertEqual(c.advance()['actor'],'N')
        c.spend('N','reaction')
        self.assertEqual(c.advance(),{'round':2,'actor':'P'})
        c.spend('P','action')
        c.close()
