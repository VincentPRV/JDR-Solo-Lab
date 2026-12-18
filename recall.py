import re
import unicodedata
import json

def terms(text):
    text=unicodedata.normalize('NFKD',text.casefold())
    text=''.join(c for c in text if not unicodedata.combining(c))
    return set(re.findall(r'\w{3,}',text))

def recall(campaign,query,limit=12,recent=40):
    """Retrieve verbatim public events; no generated summaries."""
    history=campaign.history()
    tail=history[-recent:] if recent else []
    q=terms(query)
    ranked=[]
    for event in history[:-recent] if recent else history:
        score=len(q & terms(json.dumps(event['payload'],ensure_ascii=False)))
        if score: ranked.append((score,event['id'],event))
    selected=sorted(ranked,key=lambda x:(-x[0],-x[1]))[:limit]
    return {'recalled':sorted([x[2] for x in selected],key=lambda x:x['id']),'recent':tail}
