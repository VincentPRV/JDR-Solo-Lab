"""Isolated feasibility probe; no production campaign data."""
import asyncio
import random
import json
import tempfile
import subprocess
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from campaign import Session, restore
from game import Game
from dnd5e_engine import CharacterBuildSpec, CombatInstance, build_party_member
from dnd5e_srd_data.loader import BundledAssetLoader
from dnd5e_engine import (PartyMemberSpec, EncounterMemberSpec, GridScene,
    PlayerIntent, cell_id, start_combat, submit_player_intent, end_combat, advance_monster_turn)
from dnd5e_engine.testing import rng_factory
from dnd5e_engine.orchestrator import _get_live
from dnd5e_engine.events import AttackRolled

class PhysicalProbe(random.Random):
    def __init__(self, seed):
        super().__init__(seed)
        self.used = False
        self.player_phase = False
        self.world_draws = []
        self.damage_rolls = iter((3,4))
        self.damage_used = []
    def randint(self, a, b):
        if self.player_phase and (a,b)==(1,20) and not self.used:
            self.used=True
            return self.physical
        if self.player_phase and (a,b)==(1,8) and self.used and len(self.damage_used)<self.damage_count:
            value=next(self.damage_rolls)
            self.damage_used.append(value)
            return value
        value=super().randint(a,b)
        self.world_draws.append((a,b,value))
        return value

async def fight(raw,damage=(3,4)):
    if type(raw) is not int or not 1<=raw<=20 or any(type(x) is not int or not 1<=x<=8 for x in damage):
        raise ValueError("Invalid physical dice")
    PhysicalProbe.physical=raw
    instances=[]
    def factory(seed):
        rng=PhysicalProbe(seed)
        rng.damage_rolls=iter(damage)
        rng.damage_count=len(damage)
        instances.append(rng)
        return rng
    with rng_factory(factory):
        start=await start_combat(session_id="probe",
            party=[PartyMemberSpec(entity_id="char:hero",name="Ariane",
                initiative=20,hp_current=12,hp_max=12,zone_id=cell_id(0,0))],
            encounter=[EncounterMemberSpec(entity_id="mon:foe",entity_type="Monster",
                name="Goblin Warrior",monster_template_slug="goblin-warrior",initiative=1,hp_current=500,hp_max=500,
                ac=1,zone_id=cell_id(1,0))],
            grid_scene=GridScene(width=10,height=10),rng_seed=3)
        instances[0].player_phase=True
        await submit_player_intent(start.handle,actor_id="char:hero",
            intent=PlayerIntent(intent_type="attack",weapon_id="longsword",target_id="mon:foe"))
        live=_get_live(start.handle)
        attacks=[e for e in live.event_log if isinstance(e,AttackRolled)]
        assert len(attacks)==1 and attacks[0].natural==raw
        assert instances[0].damage_used==list(damage), instances[0].damage_used
        assert (next(c for c in live.initiative if c.entity_id=="mon:foe").hp_current<500)==attacks[0].is_hit
        instances[0].player_phase=False
        mark=len(instances[0].world_draws)
        await advance_monster_turn(start.handle)
        assert len(instances[0].world_draws)>mark, "No NPC dice observed"
        assert instances[0].damage_used==list(damage)
        print("PASS: player attack/damage and separate seeded NPC dice")
        result=[(c.entity_id,c.hp_current) for c in live.initiative]
        await end_combat(start.handle)
        return result

class ScriptedGM:
    """Deterministic stand-in, not a real language model."""
    def __init__(self):
        self.replies=iter([
            {"narration":"Une vieille borne marque le chemin."},
            {"narration":"Le garde indique le pont."},
            {"narration":"Un gobelin surgit."}
        ])
    def complete(self,messages):
        return json.dumps(next(self.replies))

async def main():
    spec=CharacterBuildSpec(species_slug="human",classes={"rogue":1,"cleric":1})
    member=build_party_member(spec,CombatInstance(entity_id="char:test",name="Ariane",hp_current=17,hp_max=17),loader=BundledAssetLoader())
    assert member.spell_slots=={1:2}, member.spell_slots
    print("PASS: rogue/cleric spell slots")
    await fight(1,())
    await fight(15,(5,))
    with tempfile.TemporaryDirectory() as d:
        path=Path(d)/"campaign.db"
        before=await fight(20)
        session=Session(path)
        game=Game(session,ScriptedGM(),"Test fictif de continuité.")
        game.turn("Je regarde le chemin.")
        game.turn("Je demande au garde où se trouve le pont.")
        game.turn("Je traverse le pont.")
        session.events.append("player",{"text":"Je frappe : 20, dégâts 3 et 4."})
        session.events.append("gm",{"text":"Ariane frappe."})
        session.events.append("nat20_checkpoint",{"physical":20,"damage":[3,4],"expected":before},private=True)
        snapshot=Path(d)/"snapshot.db"
        fingerprint=session.snapshot(snapshot)
        session.close()
        restored=restore(snapshot,Path(d)/"restored.db",fingerprint)
        texts=[e["payload"].get("text") for e in restored.events.history()]
        assert "Une vieille borne marque le chemin." in texts
        assert "Le garde indique le pont." in texts
        assert "Ariane frappe." in texts
        assert "Je frappe : 20, dégâts 3 et 4." in texts
        restored.close()
        subprocess.run([sys.executable,__file__,"--restore",str(Path(d)/"restored.db")],check=True)
        print("PASS: reconstruction of attack and HP from recorded die")

if __name__=="__main__":
    if len(sys.argv)==3 and sys.argv[1]=="--restore":
        session=Session(sys.argv[2])
        saved=next(e["payload"] for e in session.events.history(gm=True) if e["kind"]=="nat20_checkpoint")
        session.close()
        after=asyncio.run(fight(saved["physical"],saved.get("damage",[3,4])))
        assert json.loads(json.dumps(after))==saved["expected"]
        print("PASS: cold process reconstruction")
    elif len(sys.argv)==2 and sys.argv[1]=="--play":
        print("Prototype: Ariane contre un gobelin. Échange unique (test limité).")
        raw=int(input("Résultat du d20 : "))
        damage=tuple(map(int,input("D8 de dégâts (aucun si échec, séparés par un espace) : ").split()))
        result=asyncio.run(fight(raw,damage))
        print("PV après échange :",result)
    else:
        asyncio.run(main())
