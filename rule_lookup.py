"""Source-aware rule retrieval; retrieval is not rules adjudication."""
import re
import sqlite3
from pathlib import Path
from srd_index import EXPECTED_BLOB

def lookup(index, query, overrides=(), limit=5):
    if not isinstance(query,str) or not query.strip() or len(query)>300:
        raise ValueError("Invalid query")
    if type(limit) is not int or not 1<=limit<=10:
        raise ValueError("Invalid limit")
    words=re.findall(r"\w+",query)
    if not words:
        raise ValueError("No searchable terms")
    # Explicit, validated house-rule mappings only; no inferred precedence.
    house=[dict(r) for r in overrides if r.get("validated") is True
           and r.get("query","").casefold()==query.casefold()
           and r.get("source") and r.get("text")]
    path=Path(index).resolve()
    if not path.is_file():
        return {"status":"index_unavailable","house_rules":house,"official":[]}
    with sqlite3.connect(path.as_uri()+"?mode=ro",uri=True) as db:
        source=db.execute("SELECT blob,pages FROM srd_source").fetchall()
        if source!=[(EXPECTED_BLOB,380)]:
            raise ValueError("Unverified SRD index")
        expression=" AND ".join('"'+w+'"' for w in words)
        rows=db.execute("SELECT page,body FROM srd_pages WHERE srd_pages MATCH ? ORDER BY rank LIMIT ?",(expression,limit)).fetchall()
    return {"status":"candidates" if rows or house else "not_found",
            "house_rules":house,
            "official":[{"source":"SRD 5.2.1 FR","page":int(p),"text":t} for p,t in rows],
            "precedence":"player_then_core_then_srd_then_validated_house_then_campaign",
            "requires_adjudication":True}
