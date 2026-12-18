import sqlite3
import json

class Context:
    def __init__(self, path):
        self.db = sqlite3.connect(path)
        self.db.execute('PRAGMA foreign_keys=ON')
        self.db.executescript('''CREATE TABLE IF NOT EXISTS facts(id TEXT PRIMARY KEY, subject TEXT NOT NULL, body TEXT NOT NULL, public INTEGER NOT NULL CHECK(public IN (0,1))); CREATE TABLE IF NOT EXISTS knowledge(fact TEXT REFERENCES facts(id), actor TEXT NOT NULL, PRIMARY KEY(fact,actor));''')
    def record(self, id, subject, body, public=False, actors=()):
        with self.db:
            self.db.execute('INSERT INTO facts VALUES(?,?,?,?)',(id,subject,body,int(public)))
            self.db.executemany('INSERT INTO knowledge VALUES(?,?)',[(id,a) for a in actors])
    def learn(self, fact, actor):
        with self.db:
            self.db.execute('INSERT OR IGNORE INTO knowledge VALUES(?,?)',(fact,actor))
    def brief(self, subjects, actor):
        return [dict(id=i,subject=s,body=b) for i,s,b in self.db.execute('SELECT id,subject,body FROM facts WHERE (public=1 OR EXISTS(SELECT 1 FROM knowledge WHERE fact=facts.id AND actor=?)) ORDER BY id',(actor,)) if s in subjects]
    def close(self):
        self.db.close()
