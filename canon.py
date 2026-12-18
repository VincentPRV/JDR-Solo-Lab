import sqlite3
import json

class Canon:
    def __init__(self,path):
        self.db=sqlite3.connect(path)
        self.db.execute('PRAGMA foreign_keys=ON')
        with self.db:
            self.db.execute("""CREATE TABLE IF NOT EXISTS canon_versions (
                id INTEGER PRIMARY KEY, subject TEXT NOT NULL, property TEXT NOT NULL,
                value TEXT NOT NULL, category TEXT NOT NULL, event INTEGER NOT NULL REFERENCES events(id),
                previous INTEGER REFERENCES canon_versions(id), private INTEGER NOT NULL,
                UNIQUE(previous))""")
    def record(self,subject,property,value,category,event,previous=None,private=False):
        if category not in ('fact','rumor','hypothesis','lie','secret'): raise ValueError('Invalid category')
        with self.db:
            if category in ('fact','secret'):
                current=self.db.execute("SELECT id,event FROM canon_versions WHERE subject=? AND property=? AND category IN ('fact','secret') ORDER BY id DESC LIMIT 1",(subject,property)).fetchone()
                if current and (previous!=current[0] or event<=current[1]): raise ValueError('Explicit newer evidence and previous version required')
                if not current and previous is not None: raise ValueError('Unexpected previous version')
            elif previous is not None: raise ValueError('Claims cannot replace canon')
            return self.db.execute('INSERT INTO canon_versions(subject,property,value,category,event,previous,private) VALUES(?,?,?,?,?,?,?)',(subject,property,json.dumps(value,ensure_ascii=False),category,event,previous,int(private or category=='secret'))).lastrowid
    def history(self,subject,gm=False):
        sql='SELECT c.id,c.property,c.value,c.category,c.event,c.previous FROM canon_versions c JOIN events e ON e.id=c.event WHERE c.subject=?'
        if not gm: sql+=' AND c.private=0 AND e.private=0'
        return [{'id':i,'property':p,'value':json.loads(v),'category':k,'event':e,'previous':old} for i,p,v,k,e,old in self.db.execute(sql+' ORDER BY c.id',(subject,))]
    def close(self): self.db.close()
