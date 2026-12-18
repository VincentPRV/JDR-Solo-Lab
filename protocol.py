from rules import ability_check, attack, world_roll

class Protocol:
    """Trusted GM adapter only. Never expose dispatch directly to players."""
    def __init__(self,session):
        self.session=session
    def dispatch(self,request):
        if not isinstance(request,dict) or set(request)!={'operation','arguments'} or not isinstance(request['arguments'],dict):
            raise ValueError('Invalid request')
        s=self.session
        operations={
            'history':lambda: s.events.history(gm=True),
            'actor_context':s.context.brief,
            'record_event':s.events.append,
            'clock':s.world.now,
            'advance_time':s.world.advance,
            'pending_deadlines':s.world.pending,
            'resolve_deadline':s.world.resolve,
            'ability_check':ability_check,
            'attack':attack,
            'world_roll':world_roll,
            'combat_turn':s.combat.current,
            'combat_advance':s.combat.advance,
            'combat_spend':s.combat.spend,
        }
        op=request['operation']
        if op not in operations: raise ValueError('Unknown operation')
        return operations[op](**request['arguments'])
    def player_history(self):
        return self.session.events.history(gm=False)
