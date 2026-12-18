"""Pure state transitions for SRD 5.2.1 FR pp. 18–19."""
from dataclasses import dataclass, replace
from rules import damage

@dataclass(frozen=True)
class Life:
    hp: int
    maximum: int
    temp: int = 0
    successes: int = 0
    failures: int = 0
    stable: bool = False
    dead: bool = False

def hurt(state, amount, critical=False, monster=False):
    if state.dead: raise ValueError('Dead creature')
    result=damage(state.hp,state.temp,amount)
    s=replace(state,hp=result['hp'],temp=result['temp'])
    if s.hp>0: return s
    if monster or result['excess']>=s.maximum or s.maximum==0:
        return replace(s,dead=True,stable=False)
    if state.hp==0 and amount>0:
        failures=min(3,s.failures+(2 if critical else 1))
        return replace(s,failures=failures,stable=False,dead=failures==3)
    return s

def heal(state, amount):
    if state.dead or type(amount) is not int or amount<0: raise ValueError('Invalid healing')
    hp=min(state.maximum,state.hp+amount)
    return replace(state,hp=hp,successes=0,failures=0,stable=False) if hp>0 else state

def stabilize(state):
    if state.dead or state.hp!=0: raise ValueError('Cannot stabilize')
    return replace(state,stable=True,successes=0,failures=0)

def death_save(state, roll):
    if state.dead or state.stable or state.hp!=0 or type(roll) is not int or not 1<=roll<=20: raise ValueError('Invalid death save')
    if roll==20: return heal(state,1)
    if roll>=10:
        s=replace(state,successes=state.successes+1)
        return stabilize(s) if s.successes==3 else s
    failures=min(3,state.failures+(2 if roll==1 else 1))
    return replace(state,failures=failures,dead=failures==3)
