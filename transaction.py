"""Atomic, trusted application operations; not exposed directly to models."""
import sqlite3
import json
from rules import damage

def apply(session,text,changes,player_event=None):
    if not isinstance(text,str) or not text.strip(): raise ValueError('Missing narrative')
    if not isinstance(changes,list): raise ValueError('Invalid changes')
    db=sqlite3.connect(session.path)
    db.execute('PRAGMA foreign_keys=ON')
    try:
        with db:
            db.execute('BEGIN IMMEDIATE')
            event=db.execute('INSERT INTO events(kind,payload,private) VALUES(?,?,0)',('gm',json.dumps({'text':text,**({'player_event':player_event} if player_event is not None else {})},ensure_ascii=False))).lastrowid
            for change in changes:
                op=change['op']
                if op=='money':
                    actor,delta=change['actor'],change['delta']
                    if type(delta) is not int: raise ValueError('Invalid money')
                    if db.execute('UPDATE characters SET copper=copper+? WHERE id=? AND copper+?>=0',(delta,actor,delta)).rowcount!=1: raise ValueError('Insufficient funds or unknown actor')
                elif op=='item':
                    actor,item,delta=change['actor'],change['item'],change['delta']
                    if type(delta) is not int: raise ValueError('Invalid quantity')
                    db.execute('INSERT OR IGNORE INTO inventory VALUES(?,?,0)',(actor,item))
                    db.execute('UPDATE inventory SET quantity=quantity+? WHERE actor=? AND item=?',(delta,actor,item))
                elif op in ('damage','heal'):
                    actor,amount=change['actor'],change['amount']
                    if type(amount) is not int or amount<0: raise ValueError('Invalid HP amount')
                    row=db.execute('SELECT hp,temp,maximum FROM characters WHERE id=?',(actor,)).fetchone()
                    if row is None: raise ValueError('Unknown actor')
                    hp,temp,maximum=row
                    if op=='damage':
                        result=damage(hp,temp,amount)
                        hp,temp=result['hp'],result['temp']
                    else: hp=min(maximum,hp+amount)
                    db.execute('UPDATE characters SET hp=?,temp=? WHERE id=?',(hp,temp,actor))
                elif op=='resource':
                    actor,name,delta=change['actor'],change['name'],change['delta']
                    if type(delta) is not int: raise ValueError('Invalid resource amount')
                    if db.execute('UPDATE resources SET current=current+? WHERE actor=? AND name=? AND current+? BETWEEN 0 AND maximum',(delta,actor,name,delta)).rowcount!=1: raise ValueError('Invalid resource change')
                elif op=='time':
                    minutes=change['minutes']
                    if type(minutes) is not int or minutes<0: raise ValueError('Invalid duration')
                    db.execute('UPDATE clock SET minute=minute+? WHERE id=1',(minutes,))
                else: raise ValueError('Unsupported operation')
            db.execute('INSERT INTO events(kind,payload,private) VALUES(?,?,1)',('transaction',json.dumps({'event':event,'changes':changes},ensure_ascii=False)))
        return event
    finally: db.close()
