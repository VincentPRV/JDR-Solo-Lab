import sqlite3

class World:
    def __init__(self,path):
        self.db=sqlite3.connect(path)
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS clock(id INTEGER PRIMARY KEY CHECK(id=1), minute INTEGER NOT NULL);
        INSERT OR IGNORE INTO clock VALUES(1,0);
        CREATE TABLE IF NOT EXISTS deadlines(id TEXT PRIMARY KEY, actor TEXT NOT NULL, due INTEGER NOT NULL, objective TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'pending');
        """)
    def now(self):
        return self.db.execute('SELECT minute FROM clock WHERE id=1').fetchone()[0]
    def schedule(self,id,actor,due,objective):
        with self.db:
            if type(due) is not int or due<self.now(): raise ValueError('Invalid deadline')
            self.db.execute('INSERT INTO deadlines(id,actor,due,objective) VALUES(?,?,?,?)',(id,actor,due,objective))
    def advance(self,minutes):
        if type(minutes) is not int or minutes<0: raise ValueError('Invalid duration')
        with self.db:
            self.db.execute('UPDATE clock SET minute=minute+? WHERE id=1',(minutes,))
        return self.pending()
    def pending(self):
        return [dict(id=i,actor=a,due=d,objective=o) for i,a,d,o in self.db.execute("SELECT id,actor,due,objective FROM deadlines WHERE status='pending' AND due<=? ORDER BY due,id",(self.now(),))]
    def resolve(self,id,status):
        if status not in ('fulfilled','failed','cancelled'): raise ValueError('Invalid status')
        with self.db:
            if self.db.execute("UPDATE deadlines SET status=? WHERE id=? AND status='pending'",(status,id)).rowcount!=1: raise ValueError('Unknown or resolved deadline')
    def close(self):
        self.db.close()
