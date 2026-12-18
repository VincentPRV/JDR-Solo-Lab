import sqlite3
from rules import damage

class Characters:
    def __init__(self,path):
        self.db=sqlite3.connect(path)
        self.db.execute('PRAGMA foreign_keys=ON')
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS characters(id TEXT PRIMARY KEY, name TEXT NOT NULL, hp INTEGER NOT NULL, maximum INTEGER NOT NULL, temp INTEGER NOT NULL DEFAULT 0, copper INTEGER NOT NULL DEFAULT 0);
        CREATE TABLE IF NOT EXISTS inventory(actor TEXT REFERENCES characters(id), item TEXT, quantity INTEGER NOT NULL CHECK(quantity>=0), PRIMARY KEY(actor,item));
        CREATE TABLE IF NOT EXISTS resources(actor TEXT REFERENCES characters(id), name TEXT, current INTEGER NOT NULL, maximum INTEGER NOT NULL, PRIMARY KEY(actor,name));
        """)
    def create(self,id,name,hp,copper=0):
        if type(hp) is not int or hp<1 or type(copper) is not int or copper<0: raise ValueError('Invalid character')
        with self.db:
            self.db.execute('INSERT INTO characters VALUES(?,?,?,?,0,?)',(id,name,hp,hp,copper))
    def hurt(self,id,amount):
        with self.db:
            hp,temp=self.db.execute('SELECT hp,temp FROM characters WHERE id=?',(id,)).fetchone()
            result=damage(hp,temp,amount)
            self.db.execute('UPDATE characters SET hp=?,temp=? WHERE id=?',(result['hp'],result['temp'],id))
        return result
    def money(self,id,delta):
        if type(delta) is not int: raise ValueError('Invalid amount')
        with self.db:
            if self.db.execute('UPDATE characters SET copper=copper+? WHERE id=? AND copper+?>=0',(delta,id,delta)).rowcount!=1: raise ValueError('Insufficient funds or unknown actor')
    def item(self,id,item,delta):
        if type(delta) is not int: raise ValueError('Invalid quantity')
        with self.db:
            self.db.execute('INSERT OR IGNORE INTO inventory VALUES(?,?,0)',(id,item))
            self.db.execute('UPDATE inventory SET quantity=quantity+? WHERE actor=? AND item=?',(delta,id,item))
    def resource(self,id,name,maximum):
        if type(maximum) is not int or maximum<0: raise ValueError('Invalid maximum')
        with self.db:
            self.db.execute('INSERT INTO resources VALUES(?,?,?,?)',(id,name,maximum,maximum))
    def spend(self,id,name,amount=1):
        if type(amount) is not int or amount<1: raise ValueError('Invalid amount')
        with self.db:
            if self.db.execute('UPDATE resources SET current=current-? WHERE actor=? AND name=? AND current>=?',(amount,id,name,amount)).rowcount!=1: raise ValueError('Insufficient resource')
    def close(self):
        self.db.close()
