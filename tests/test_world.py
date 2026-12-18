import unittest
from world import World

class WorldTests(unittest.TestCase):
    def test_deadlines(self):
        w=World(':memory:')
        w.schedule('E2','N2',20,'Depart')
        w.schedule('E1','N1',10,'Deliver')
        self.assertEqual(w.advance(9),[])
        self.assertEqual([x['id'] for x in w.advance(11)],['E1','E2'])
        w.resolve('E1','fulfilled')
        self.assertEqual([x['id'] for x in w.pending()],['E2'])
        with self.assertRaises(ValueError): w.resolve('E1','failed')
        with self.assertRaises(ValueError): w.advance(-1)
        w.close()
