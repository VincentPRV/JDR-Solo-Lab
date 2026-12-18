import sqlite3
import tempfile
import unittest
from pathlib import Path
from rule_lookup import lookup
from srd_index import EXPECTED_BLOB

class RuleLookupTest(unittest.TestCase):
    def test_sources_and_missing(self):
        with tempfile.TemporaryDirectory() as folder:
            p=Path(folder)/"srd.db"
            self.assertEqual(lookup(p,"concentration")["status"],"index_unavailable")
            self.assertFalse(p.exists())
            with sqlite3.connect(p) as db:
                db.execute("CREATE TABLE srd_source(blob,pages)")
                db.execute("INSERT INTO srd_source VALUES(?,380)",(EXPECTED_BLOB,))
                db.execute("CREATE VIRTUAL TABLE srd_pages USING fts5(page UNINDEXED,body,tokenize='unicode61 remove_diacritics 2')")
                db.execute("INSERT INTO srd_pages VALUES(96,'Épée courte Ouverture')")
            result=lookup(p,"epee courte",[
                {"query":"epee courte","validated":True,"source":"test maison","text":"exemple"},
                {"query":"epee courte","validated":False,"source":"proposition","text":"non"}])
            self.assertEqual(result["official"][0]["page"],96)
            self.assertEqual(len(result["house_rules"]),1)
            self.assertTrue(result["requires_adjudication"])
            self.assertEqual(result['precedence'],'player_then_core_then_srd_then_validated_house_then_campaign')
            self.assertEqual(lookup(p,"inexistant")["status"],"not_found")
            with sqlite3.connect(p) as db:
                db.execute("UPDATE srd_source SET blob='wrong'")
            with self.assertRaises(ValueError):
                lookup(p,"epee")
