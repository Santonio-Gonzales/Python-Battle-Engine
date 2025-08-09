from __future__ import annotations
from dataclasses import dataclass, field
from typing import Callable, Generator, List, Optional, Dict, Any
import random

Event = Dict[str, Any]
Coroutine = Generator[Event, None, None]

@dataclass
class Stats:
    max_hp: int
    attack: int
    defense: int
    speed: int

@dataclass
class Move:
    name: str
    power: int
    accuracy: float
    pp: int
    effect: Optional[Callable[["Creature", "Creature", random.Random], Coroutine]] = None

    def has_pp(self) -> bool:
        return self.pp > 0

@dataclass
class Creature:
    name: str
    stats: Stats
    moves: List[Move]
    hp: int = field(init=False)
    # multiple status effects
    statuses: List["StatusEffect"] = field(default_factory=list)

    def __post_init__(self):
        self.hp = self.stats.max_hp

    @property
    def alive(self) -> bool:
        return self.hp > 0

    def take_damage(self, amount: int) -> int:
        amount = max(0, amount)
        self.hp = max(0, self.hp - amount)
        return amount

    def heal(self, amount: int) -> int:
        before = self.hp
        self.hp = min(self.stats.max_hp, self.hp + max(0, amount))
        return self.hp - before

class StatusEffect:
    """Base class for status effects as coroutines, with a 3-turn default duration."""
    name: str = "status"

    def __init__(self, duration: int = 3):
        self.duration = duration

    # Hooks that yield events
    def on_turn_start(self, holder: Creature, rng: random.Random) -> Coroutine:
        if False:
            yield {"type": "noop"}
        return
        yield

    def on_turn_end(self, holder: Creature, rng: random.Random) -> Coroutine:
        if False:
            yield {"type": "noop"}
        return
        yield

    def after_turn_end(self, holder: Creature, rng: random.Random) -> Coroutine:
        """Default duration countdown + end event."""
        if self.duration > 0:
            self.duration -= 1
            if self.duration == 0:
                yield {"type": "status_end", "status": self.name, "target": holder.name}

class Poison(StatusEffect):
    name = "poison"

    def __init__(self, damage_frac: float = 1/8, duration: int = 3):
        super().__init__(duration)
        self.damage_frac = damage_frac

    def on_turn_end(self, holder: Creature, rng: random.Random) -> Coroutine:
        dmg = max(1, int(holder.stats.max_hp * self.damage_frac))
        dealt = holder.take_damage(dmg)
        yield {"type": "status_tick", "status": self.name, "target": holder.name, "damage": dealt}

class Stun(StatusEffect):
    name = "stun"

    def __init__(self, skip_chance: float = 0.25, duration: int = 3):
        super().__init__(duration)
        self.skip_chance = skip_chance

    def on_turn_start(self, holder: Creature, rng: random.Random) -> Coroutine:
        if rng.random() < self.skip_chance:
            yield {"type": "stun_skip", "target": holder.name}

class Leech(StatusEffect):
    name = "leech"

    def __init__(self, source: Creature, heal_frac: float = 1/16, duration: int = 3):
        super().__init__(duration)
        self.source = source
        self.heal_frac = heal_frac

    def on_turn_end(self, holder: Creature, rng: random.Random) -> Coroutine:
        dmg = max(1, int(holder.stats.max_hp * self.heal_frac))
        dealt = holder.take_damage(dmg)
        healed = 0
        if self.source.alive:
            healed = self.source.heal(dealt)
        yield {
            "type": "status_tick",
            "status": self.name,
            "target": holder.name,
            "damage": dealt,
            "heal_to": self.source.name,
            "healed": healed,
            "message": f"{holder.name} was drained for {dealt} HP! "
                       f"{self.source.name} regained {healed} HP."
        }

