from __future__ import annotations
from typing import Generator, Dict, Any
import random
from .entities import Creature, Move, Coroutine, Event, Poison, Stun, Leech

def _has_status(creature: Creature, name: str) -> bool:
    return any(getattr(s, "name", "") == name for s in creature.statuses)

def make_moves():
    def poison_proc(actor: Creature, target: Creature, rng: random.Random) -> Coroutine:
        if not _has_status(target, "poison"):
            target.statuses.append(Poison())
            yield {"type": "apply_status", "status": "poison", "target": target.name}
        if False:
            yield {"type": "noop"}

    def stun_proc(actor: Creature, target: Creature, rng: random.Random) -> Coroutine:
        if not _has_status(target, "stun"):
            target.statuses.append(Stun())
            yield {"type": "apply_status", "status": "stun", "target": target.name}
        if False:
            yield {"type": "noop"}

    def leech_proc(actor: Creature, target: Creature, rng: random.Random) -> Coroutine:
        if not _has_status(target, "leech"):
            target.statuses.append(Leech(actor))
            yield {"type": "apply_status", "status": "leech", "target": target.name}
        if False:
            yield {"type": "noop"}

    TACKLE = Move(name="Tackle", power=40, accuracy=0.95, pp=35)
    POISON_STING = Move(name="Poison Sting", power=30, accuracy=0.90, pp=25, effect=poison_proc)
    RETURN = Move(name="Return", power=50, accuracy=0.80, pp=20)
    THUNDER_WAVE = Move(name="Thunder Wave", power=0, accuracy=1.00, pp=20, effect=stun_proc)
    LEECH_SEED = Move(name="Leech Seed", power=0, accuracy=0.90, pp=10, effect=leech_proc)

    return TACKLE, POISON_STING, RETURN, THUNDER_WAVE, LEECH_SEED
