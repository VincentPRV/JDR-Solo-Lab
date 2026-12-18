import sqlite3

class Graph:
    def __init__(self,path):
        self.db=sqlite3.connect(path)
        self.db.execute('PRAGMA foreign_keys=ON')
        with self.db:
            self.db.execute('CREATE TABLE IF NOT EXISTS graph_nodes (id TEXT PRIMARY KEY, kind TEXT NOT NULL, label TEXT NOT NULL, private INTEGER NOT NULL)')
            self.db.execute('CREATE TABLE IF NOT EXISTS graph_edges (source TEXT REFERENCES graph_nodes(id), target TEXT REFERENCES graph_nodes(id), relation TEXT NOT NULL, event INTEGER NOT NULL REFERENCES events(id), private INTEGER NOT NULL, PRIMARY KEY(source,target,relation,event))')
    def node(self,id,kind,label,private=False):
        with self.db:
            self.db.execute('INSERT INTO graph_nodes VALUES(?,?,?,?)',(id,kind,label,int(private)))
    def link(self,source,target,relation,event,private=False):
        with self.db:
            self.db.execute('INSERT INTO graph_edges VALUES(?,?,?,?,?)',(source,target,relation,event,int(private)))
    def neighbors(self,id,gm=False):
        sql='SELECT e.source,e.target,e.relation,e.event FROM graph_edges e JOIN graph_nodes a ON a.id=e.source JOIN graph_nodes b ON b.id=e.target JOIN events v ON v.id=e.event WHERE (e.source=? OR e.target=?)'
        if not gm: sql+=' AND e.private=0 AND a.private=0 AND b.private=0 AND v.private=0'
        return [dict(zip(('source','target','relation','event'),row)) for row in self.db.execute(sql+' ORDER BY e.event,e.source,e.target,e.relation',(id,id))]
    def close(self): self.db.close()
