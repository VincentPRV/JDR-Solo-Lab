"""Persistent concentration and linked effects."""
import sqlite3

def concentration_dc(damage):
    if type(damage) is not int or damage<1: raise ValueError('Invalid damage')
    return min(30,max(10,damage//2))

class Concentration:
    def __init__(self,path):
        self.db=sqlite3.connect(path)
        self.db.execute('PRAGMA foreign_keys=ON')
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS concentration(actor TEXT PRIMARY KEY REFERENCES characters(id), spell TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS concentration_effects(actor TEXT REFERENCES concentration(actor) ON DELETE CASCADE, target TEXT NOT NULL, effect TEXT NOT NULL, PRIMARY KEY(actor,target,effect));
        """)
    def start(self,actor,spell,effects=()):
        if not isinstance(spell,str) or not spell.strip(): raise ValueError('Missing spell')
        with self.db:
            self.db.execute('DELETE FROM concentration WHERE actor=?',(actor,))
            self.db.execute('INSERT INTO concentration VALUES(?,?)',(actor,spell))
            self.db.executemany('INSERT INTO concentration_effects VALUES(?,?,?)',[(actor,target,effect) for target,effect in effects])
    def end(self,actor):
        with self.db:
            self.db.execute('DELETE FROM concentration WHERE actor=?',(actor,))
    def current(self,actor):
        row=self.db.execute('SELECT spell FROM concentration WHERE actor=?',(actor,)).fetchone()
        if row is None: return None
        return {'spell':row[0],'effects':list(self.db.execute('SELECT target,effect FROM concentration_effects WHERE actor=? ORDER BY target,effect',(actor,)))}
    def close(self): self.db.close()
