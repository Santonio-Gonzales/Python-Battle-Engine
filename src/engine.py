from __future__ import annotations
from typing import List, Tuple, Generator, Dict, Any, Callable
import random
from .entities import Creature, Move, Coroutine, Event

class BattleEngine:
    def __init__(self, a: Creature, b: Creature, seed: int = 42):
        self.a = a
        self.b = b
        self.rng = random.Random(seed)
        self.turn = 1
        self.log: List[Event] = []

    def order(self) -> Tuple[Creature, Creature]:
        if self.a.stats.speed > self.b.stats.speed:
            return self.a, self.b
        if self.b.stats.speed > self.a.stats.speed:
            return self.b, self.a
        return (self.a, self.b) if self.rng.random() < 0.5 else (self.b, self.a)

    def run(self, chooser_a: Callable[[Creature], Move], chooser_b: Callable[[Creature], Move]) -> Generator[Event, None, None]:
        yield {"type": "start", "a": self.a.name, "b": self.b.name}

        while self.a.alive and self.b.alive:
            yield {"type": "turn", "turn": self.turn}

            # Turn start: run status start hooks and check for stun
            skip_a = False
            skip_b = False
            for c in (self.a, self.b):
                for s in list(c.statuses):
                    for ev in s.on_turn_start(c, self.rng) or ():
                        yield self._log(ev)
                        if ev.get("type") == "stun_skip":
                            if c is self.a: skip_a = True
                            else:          skip_b = True

            # Choose moves with priority order
            first, second = self.order()
            move1 = chooser_a(first) if first is self.a else chooser_b(first)
            move2 = chooser_b(second) if second is self.b else chooser_a(second)

            # execute actions
            for actor, target, move in [(first, second, move1), (second, first, move2)]:
                if not actor.alive or not target.alive:
                    continue

                if (actor is self.a and skip_a) or (actor is self.b and skip_b):
                    yield self._log({"type": "skip", "actor": actor.name, "reason": "stun"})
                    continue

                for ev in self._execute_move(actor, target, move):
                    yield self._log(ev)

                if not target.alive:
                    yield self._log({"type": "faint", "target": target.name})
                    break

            # Turn end: run all status end hooks, auto-decrement durations
            for c in (self.a, self.b):
                if not c.alive:
                    continue
                for s in list(c.statuses):
                    for ev in s.on_turn_end(c, self.rng) or ():
                        yield self._log(ev)
                    # duration countdown
                    for ev in s.after_turn_end(c, self.rng) or ():
                        yield self._log(ev)
                        if ev.get("type") == "status_end" and ev.get("status") == getattr(s, "name", ""):
                            # remove expired status
                            if s in c.statuses:
                                c.statuses.remove(s)

            self.turn += 1

        winner = self.a.name if self.a.alive else self.b.name
        yield self._log({"type": "win", "winner": winner})

    def _execute_move(self, actor: Creature, target: Creature, move: Move) -> Generator[Event, None, None]:
        if not move.has_pp():
            yield {"type": "no_pp", "actor": actor.name, "move": move.name}
            return
        move.pp -= 1

        yield {"type": "announce", "actor": actor.name, "move": move.name}

        if self.rng.random() > move.accuracy:
            yield {"type": "miss", "actor": actor.name, "move": move.name}
            return

        base = move.power * (actor.stats.attack / (target.stats.defense + 1))
        variance = self.rng.uniform(0.85, 1.00)
        dmg = max(1, int(base * variance)) if move.power > 0 else 0

        if dmg > 0:
            dealt = target.take_damage(dmg)
            yield {"type": "hit", "actor": actor.name, "target": target.name, "damage": dealt, "hp": target.hp}

        if move.effect is not None:
            for ev in move.effect(actor, target, self.rng) or ():
                yield ev

    def _log(self, ev: Event) -> Event:
        self.log.append(ev)
        return ev
