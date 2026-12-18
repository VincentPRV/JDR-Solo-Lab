import sqlite3

class Combat:
    def __init__(self,path):
        self.db=sqlite3.connect(path)
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS combatants(id TEXT PRIMARY KEY, initiative INTEGER NOT NULL, tie INTEGER NOT NULL, action INTEGER DEFAULT 1, bonus INTEGER DEFAULT 1, reaction INTEGER DEFAULT 1);
        CREATE TABLE IF NOT EXISTS combat_clock(id INTEGER PRIMARY KEY CHECK(id=1), round INTEGER NOT NULL, position INTEGER NOT NULL);
        """)
    def start(self,participants):
        if not participants or len({p[0] for p in participants})!=len(participants): raise ValueError('Invalid participants')
        with self.db:
            self.db.execute('DELETE FROM combatants')
            self.db.execute('DELETE FROM combat_clock')
            self.db.executemany('INSERT INTO combatants(id,initiative,tie) VALUES(?,?,?)',participants)
            self.db.execute('INSERT INTO combat_clock VALUES(1,1,0)')
    def order(self):
        return [r[0] for r in self.db.execute('SELECT id FROM combatants ORDER BY initiative DESC,tie,id')]
    def current(self):
        row=self.db.execute('SELECT round,position FROM combat_clock').fetchone()
        if row is None: raise ValueError('No active combat')
        return dict(round=row[0],actor=self.order()[row[1]])
    def spend(self,actor,kind):
        if kind not in ('action','bonus','reaction'): raise ValueError('Invalid action type')
        if kind!='reaction' and self.current()['actor']!=actor: raise ValueError('Not your turn')
        self.current()
        with self.db:
            if self.db.execute(f'UPDATE combatants SET {kind}=0 WHERE id=? AND {kind}=1',(actor,)).rowcount!=1: raise ValueError('Unavailable action')
    def advance(self):
        with self.db:
            self.current()
            r,p=self.db.execute('SELECT round,position FROM combat_clock').fetchone()
            order=self.order()
            p+=1
            if p==len(order): r+=1; p=0
            self.db.execute('UPDATE combat_clock SET round=?,position=?',(r,p))
            self.db.execute('UPDATE combatants SET action=1,bonus=1,reaction=1 WHERE id=?',(order[p],))
        return self.current()
    def close(self):
        self.db.close()
