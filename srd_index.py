"""Index the existing French SRD locally, preserving page provenance."""
import argparse
import hashlib
import sqlite3
from pathlib import Path

EXPECTED_BLOB='81920f8ee67bd40b078116c76c1ab2857c416718'

def build(pdf,destination):
    from pypdf import PdfReader
    data=Path(pdf).read_bytes()
    blob=hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
    if blob!=EXPECTED_BLOB: raise ValueError('SRD source differs from production reference')
    reader=PdfReader(pdf)
    pages=[(i+1,p.extract_text() or '') for i,p in enumerate(reader.pages)]
    if not pages or any(not t.strip() for _,t in pages): raise ValueError('Empty extracted page: manual review required')
    with sqlite3.connect(destination) as db:
        db.execute('CREATE TABLE IF NOT EXISTS srd_source (blob TEXT, pages INTEGER)')
        db.execute("CREATE VIRTUAL TABLE IF NOT EXISTS srd_pages USING fts5(page UNINDEXED, body, tokenize='unicode61 remove_diacritics 2')")
        db.execute('DELETE FROM srd_pages')
        db.execute('DELETE FROM srd_source')
        db.executemany('INSERT INTO srd_pages VALUES(?,?)',pages)
        db.execute('INSERT INTO srd_source VALUES(?,?)',(blob,len(pages)))
    return len(pages)

def search(index,query,limit=5):
    import re
    words=re.findall(r'\w+',query)
    if not words: return []
    expression=' OR '.join('"'+w+'"' for w in words)
    with sqlite3.connect(index) as db:
        return [{'page':p,'text':t} for p,t in db.execute('SELECT page,body FROM srd_pages WHERE srd_pages MATCH ? ORDER BY rank LIMIT ?',(expression,limit))]

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('pdf'); p.add_argument('index')
    args=p.parse_args()
    print('Pages indexées :',build(args.pdf,args.index))
