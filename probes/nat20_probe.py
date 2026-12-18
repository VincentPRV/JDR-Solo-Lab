"""Isolated feasibility probe; no production campaign data."""
import asyncio
import random
from dnd5e_engine import (PartyMemberSpec, EncounterMemberSpec, GridScene,
    PlayerIntent, cell_id, start_combat, submit_player_intent, end_combat)
from dnd5e_engine.testing import rng_factory
from dnd5e_engine.orchestrator import _get_live
from dnd5e_engine.events import AttackRolled

class PhysicalProbe(random.Random):
    def __init__(self, seed):
        super().__init__(seed)
        self.used = False
    def randint(self, a, b):
        if (a,b)==(1,20) and not self.used:
            self.used=True
            return 20
        return super().randint(a,b)

async def main():
    with rng_factory(PhysicalProbe):
        start=await start_combat(session_id="probe",
            party=[PartyMemberSpec(entity_id="char:hero",name="Ariane",
                initiative=20,hp_current=12,hp_max=12,zone_id=cell_id(0,0))],
            encounter=[EncounterMemberSpec(entity_id="mon:foe",entity_type="Monster",
                name="Training foe",initiative=1,hp_current=500,hp_max=500,
                ac=1,zone_id=cell_id(1,0))],
            grid_scene=GridScene(width=10,height=10),rng_seed=3)
        await submit_player_intent(start.handle,actor_id="char:hero",
            intent=PlayerIntent(intent_type="attack",weapon_id="longsword",target_id="mon:foe"))
        live=_get_live(start.handle)
        attacks=[e for e in live.event_log if isinstance(e,AttackRolled)]
        assert len(attacks)==1 and attacks[0].natural==20
        assert next(c for c in live.initiative if c.entity_id=="mon:foe").hp_current<500
        print("PASS: injected d20 and actual engine damage")
        await end_combat(start.handle)

if __name__=="__main__":
    asyncio.run(main())
