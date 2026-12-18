from pathlib import Path
import sqlite3
import hashlib
from engine import Campaign
from context import Context
from world import World
from ambitions import Ambitions
from character import Characters
from combat import Combat
from graph import Graph
from canon import Canon
from concentration import Concentration

class Session:
    def __init__(self,path):
        self.path=Path(path)
        self.path.parent.mkdir(parents=True,exist_ok=True)
        self.events=Campaign(self.path)
        self.context=Context(self.path)
        self.world=World(self.path)
        self.ambitions=Ambitions(self.path)
        self.characters=Characters(self.path)
        self.combat=Combat(self.path)
        self.graph=Graph(self.path)
        self.canon=Canon(self.path)
        self.concentration=Concentration(self.path)
    def close(self):
        for module in (self.events,self.context,self.world,self.ambitions,self.characters,self.combat,self.graph,self.canon,self.concentration):
            module.close()
    def snapshot(self,destination):
        dest=Path(destination)
        if dest.resolve()==self.path.resolve() or dest.exists():
            raise ValueError('Snapshot must be a new file')
        dest.parent.mkdir(parents=True,exist_ok=True)
        with sqlite3.connect(dest) as target:
            self.events.db.backup(target)
            if target.execute('PRAGMA integrity_check').fetchone()[0]!='ok':
                raise ValueError('Invalid snapshot')
        return hashlib.sha256(dest.read_bytes()).hexdigest()

def restore(snapshot,destination,expected):
    source=Path(snapshot)
    dest=Path(destination)
    data=source.read_bytes()
    if hashlib.sha256(data).hexdigest()!=expected:
        raise ValueError('Snapshot fingerprint mismatch')
    with sqlite3.connect(source) as db:
        if db.execute('PRAGMA integrity_check').fetchone()[0]!='ok':
            raise ValueError('Invalid snapshot')
    dest.parent.mkdir(parents=True,exist_ok=True)
    with dest.open('xb') as f:
        f.write(data)
    return Session(dest)
