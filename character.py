import sqlite3
from rules import damage
from concentration import after_damage
from death import Life, hurt, heal, death_save, stabilize

class Characters:
    def __init__(self,path):
        self.db=sqlite3.connect(path)
        self.db.execute('PRAGMA foreign_keys=ON')
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS characters(id TEXT PRIMARY KEY, name TEXT NOT NULL, hp INTEGER NOT NULL, maximum INTEGER NOT NULL, temp INTEGER NOT NULL DEFAULT 0, copper INTEGER NOT NULL DEFAULT 0);
        CREATE TABLE IF NOT EXISTS inventory(actor TEXT REFERENCES characters(id), item TEXT, quantity INTEGER NOT NULL CHECK(quantity>=0), PRIMARY KEY(actor,item));
        CREATE TABLE IF NOT EXISTS resources(actor TEXT REFERENCES characters(id), name TEXT, current INTEGER NOT NULL, maximum INTEGER NOT NULL, PRIMARY KEY(actor,name));
        """)
        self.db.execute("CREATE TABLE IF NOT EXISTS vital(actor TEXT PRIMARY KEY REFERENCES characters(id), successes INTEGER NOT NULL, failures INTEGER NOT NULL, stable INTEGER NOT NULL, dead INTEGER NOT NULL)")
        self.db.commit()
    def life(self,id): return read_life(self.db,id)
    def save_against_death(self,id,roll):
        with self.db:
            state=death_save(read_life(self.db,id),roll)
            write_life(self.db,id,state)
            return state
    def create(self,id,name,hp,copper=0):
        if type(hp) is not int or hp<1 or type(copper) is not int or copper<0: raise ValueError('Invalid character')
        with self.db:
            self.db.execute('INSERT INTO characters VALUES(?,?,?,?,0,?)',(id,name,hp,hp,copper))
    def hurt(self,id,amount):
        with self.db:
            hp,temp=self.db.execute('SELECT hp,temp FROM characters WHERE id=?',(id,)).fetchone()
            result=damage(hp,temp,amount)
            state=hurt(read_life(self.db,id),amount)
            write_life(self.db,id,state)
            after_damage(self.db,id,amount,state)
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

def read_life(db,id):
    row=db.execute('SELECT c.hp,c.maximum,c.temp,COALESCE(v.successes,0),COALESCE(v.failures,0),COALESCE(v.stable,0),COALESCE(v.dead,0) FROM characters c LEFT JOIN vital v ON v.actor=c.id WHERE c.id=?',(id,)).fetchone()
    if row is None: raise ValueError('Unknown actor')
    return Life(*row[:5],bool(row[5]),bool(row[6]))

def write_life(db,id,state):
    db.execute('UPDATE characters SET hp=?,temp=? WHERE id=?',(state.hp,state.temp,id))
    db.execute('INSERT INTO vital VALUES(?,?,?,?,?) ON CONFLICT(actor) DO UPDATE SET successes=excluded.successes,failures=excluded.failures,stable=excluded.stable,dead=excluded.dead',(id,state.successes,state.failures,int(state.stable),int(state.dead)))
