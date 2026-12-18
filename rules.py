from secrets import randbelow

def modifier(score):
    if type(score) is not int or not 1<=score<=30: raise ValueError('Invalid ability')
    return (score-10)//2

def proficiency(level):
    if type(level) is not int or not 1<=level<=20: raise ValueError('Invalid level')
    return 2+(level-1)//4

def d20(rolls,mode='normal'):
    if mode not in ('normal','advantage','disadvantage'): raise ValueError('Invalid mode')
    if len(rolls)!=(1 if mode=='normal' else 2) or any(type(r) is not int or not 1<=r<=20 for r in rolls): raise ValueError('Invalid dice')
    return min(rolls) if mode=='disadvantage' else max(rolls)

def ability_check(rolls,bonus,dc,mode='normal'):
    raw=d20(rolls,mode)
    return dict(raw=raw,total=raw+bonus,success=raw+bonus>=dc)

def attack(rolls,bonus,ac,mode='normal'):
    raw=d20(rolls,mode)
    return dict(raw=raw,total=raw+bonus,hit=raw==20 or (raw!=1 and raw+bonus>=ac),critical=raw==20)

def world_roll(count,sides):
    if type(count) is not int or type(sides) is not int or not 1<=count<=100 or not 2<=sides<=1000: raise ValueError('Invalid dice')
    rolls=[randbelow(sides)+1 for _ in range(count)]
    return dict(rolls=rolls,total=sum(rolls))

def damage(hp,temp,amount):
    if any(type(x) is not int or x<0 for x in (hp,temp,amount)): raise ValueError('Invalid HP')
    remaining=max(0,amount-temp)
    return dict(hp=max(0,hp-remaining),temp=max(0,temp-amount),excess=max(0,remaining-hp))

def damage_dice(groups,critical=False):
    """Return required dice groups; fixed modifiers are not doubled."""
    if type(critical) is not bool: raise ValueError('Invalid critical flag')
    result=[]
    for count,sides in groups:
        if type(count) is not int or type(sides) is not int or not 1<=count<=50 or not 2<=sides<=1000: raise ValueError('Invalid dice group')
        result.append((count*(2 if critical else 1),sides))
    return result

def typed_damage(amount,adjustment=0,resistant=False,vulnerable=False,immune=False):
    """SRD 5.2.1 FR p.18; one damage type, after other adjustments."""
    if type(amount) is not int or amount<0 or type(adjustment) is not int or any(type(x) is not bool for x in (resistant,vulnerable,immune)): raise ValueError('Invalid damage')
    if immune: return 0
    total=max(0,amount+adjustment)
    if resistant: total//=2
    if vulnerable: total*=2
    return total
