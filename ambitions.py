import sqlite3

class Ambitions:
    states = {'emerging','active','suspended','completed','abandoned','failed'}
    def __init__(self,path):
        self.db=sqlite3.connect(path)
        self.db.execute('PRAGMA foreign_keys=ON')
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS ambitions(id TEXT PRIMARY KEY, origin TEXT NOT NULL, goal TEXT NOT NULL, status TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS conditions(id TEXT PRIMARY KEY, ambition TEXT NOT NULL REFERENCES ambitions(id), goal TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'pending', evidence TEXT);
        CREATE TABLE IF NOT EXISTS ambition_log(seq INTEGER PRIMARY KEY, ambition TEXT NOT NULL REFERENCES ambitions(id), action TEXT NOT NULL, evidence TEXT NOT NULL);
        """)
    def create(self,id,origin,goal):
        if not origin.strip() or not goal.strip(): raise ValueError('Origin and goal required')
        with self.db:
            self.db.execute("INSERT INTO ambitions VALUES(?,?,?,'emerging')",(id,origin,goal))
    def condition(self,id,ambition,goal):
        with self.db:
            self.db.execute('INSERT INTO conditions(id,ambition,goal) VALUES(?,?,?)',(id,ambition,goal))
    def set_condition(self,id,status,evidence):
        if status not in ('pending','partial','blocked','met') or not evidence.strip(): raise ValueError('Evidence and valid status required')
        with self.db:
            row=self.db.execute('SELECT ambition FROM conditions WHERE id=?',(id,)).fetchone()
            if row is None: raise ValueError('Unknown condition')
            self.db.execute('UPDATE conditions SET status=?,evidence=? WHERE id=?',(status,evidence,id))
            self.db.execute('INSERT INTO ambition_log(ambition,action,evidence) VALUES(?,?,?)',(row[0],id+':'+status,evidence))
    def transition(self,id,status,evidence,player_confirmed=False):
        if status not in self.states or not evidence.strip(): raise ValueError('Invalid transition')
        if status in ('active','suspended','abandoned') and not player_confirmed: raise ValueError('Player decision required')
        with self.db:
            if status=='completed' and self.db.execute("SELECT COUNT(*) FROM conditions WHERE ambition=? AND status!='met'",(id,)).fetchone()[0]: raise ValueError('Unmet conditions')
            if self.db.execute('UPDATE ambitions SET status=? WHERE id=?',(status,id)).rowcount!=1: raise ValueError('Unknown ambition')
            self.db.execute('INSERT INTO ambition_log(ambition,action,evidence) VALUES(?,?,?)',(id,status,evidence))
    def close(self):
        self.db.close()
