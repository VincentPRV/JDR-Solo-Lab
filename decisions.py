"""Explicit approval boundary for proposed model state changes."""
from transaction import apply
import json
import hashlib

def validate(proposal):
    if not isinstance(proposal,dict) or set(proposal)!={'narration','changes'}: raise ValueError('Invalid proposal')
    if not isinstance(proposal['narration'],str) or not proposal['narration'].strip(): raise ValueError('Missing narration')
    changes=proposal['changes']
    if not isinstance(changes,list) or len(changes)>32: raise ValueError('Invalid changes')
    schemas={'money':{'op','actor','delta'},'item':{'op','actor','item','delta'},'time':{'op','minutes'},'damage':{'op','actor','amount'},'heal':{'op','actor','amount'},'resource':{'op','actor','name','delta'}}
    for c in changes:
        if not isinstance(c,dict) or not isinstance(c.get('op'),str) or c['op'] not in schemas or set(c)!=schemas[c['op']]: raise ValueError('Invalid operation')
        for key in ('actor','item','name'):
            if key in c and (not isinstance(c[key],str) or not c[key].strip()): raise ValueError('Invalid identifier')
        for key in ('delta','minutes','amount'):
            if key in c and type(c[key]) is not int: raise ValueError('Invalid integer')
        if any(c[k]<0 for k in ('minutes','amount') if k in c): raise ValueError('Invalid amount')
    return hashlib.sha256(json.dumps(proposal,sort_keys=True,ensure_ascii=False).encode()).hexdigest()

def commit_approved(session,proposal,approval):
    if not isinstance(approval,str) or validate(proposal)!=approval: raise ValueError('Proposal not approved or changed')
    return apply(session,proposal['narration'],proposal['changes'])
