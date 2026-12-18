import sqlite3
import json
from pathlib import Path

class Campaign:
    def __init__(self, path):
        self.db = sqlite3.connect(path)
        self.db.execute('CREATE TABLE IF NOT EXISTS events (id INTEGER PRIMARY KEY, kind TEXT NOT NULL, payload TEXT NOT NULL, private INTEGER NOT NULL CHECK(private IN (0,1)))')
        self.db.commit()
    def append(self, kind, payload, private=False):
        with self.db:
            return self.db.execute('INSERT INTO events(kind,payload,private) VALUES(?,?,?)',(kind,json.dumps(payload,ensure_ascii=False),int(private))).lastrowid
    def history(self, gm=False):
        sql='SELECT id,kind,payload FROM events'+('' if gm else ' WHERE private=0')+' ORDER BY id'
        return [{'id':i,'kind':k,'payload':json.loads(p)} for i,k,p in self.db.execute(sql)]
    def close(self):
        self.db.close()

def check(roll, modifier, dc):
    if type(roll) is not int or not 1<=roll<=20:
        raise ValueError('Dé physique invalide')
    return {'total':roll+modifier,'success':roll+modifier>=dc}
