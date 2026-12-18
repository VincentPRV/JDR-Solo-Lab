import unittest
from engine import Campaign
from recall import recall
class RecallTests(unittest.TestCase):
    def test_old_verbatim_and_private(self):
        c=Campaign(':memory:')
        c.append('rp',{'text':'Éloïse a promis de revenir.'})
        c.append('secret',{'text':'Éloïse est espionne.'},True)
        for i in range(60): c.append('rp',{'text':'Voyage ordinaire.'})
        r=recall(c,'Eloise')
        self.assertEqual(len(r['recent']),40)
        self.assertEqual(r['recalled'][0]['payload']['text'],'Éloïse a promis de revenir.')
        self.assertEqual(len(r['recalled']),1)
        c.close()
