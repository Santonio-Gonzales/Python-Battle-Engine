from __future__ import annotations
import random
from .entities import Stats, Creature, Move
from .moves import make_moves
from .engine import BattleEngine

def prompt_chooser(player_creature: Creature):

    def choose(creature: Creature) -> Move:
        # Player's prompts
        if creature is player_creature:
            while True:
                print(f"\nChoose a move for {creature.name} (HP {creature.hp}/{creature.stats.max_hp}):")
                for i, mv in enumerate(creature.moves, start=1):
                    acc = f"{int(mv.accuracy * 100)}%"
                    print(f"  {i}) {mv.name}  (Pow {mv.power}, Acc {acc}, {mv.pp} PP)")

                choice = input("Enter move number: ").strip()
                if not choice.isdigit():
                    print("Please enter a number.")
                    continue
                idx = int(choice) - 1
                if not (0 <= idx < len(creature.moves)):
                    print("Invalid choice: out of range.")
                    continue

                move = creature.moves[idx]
                if move.pp <= 0:
                    print("That move is out of PP. Pick another.")
                    continue

                return move

        # Fallback AI
        usable = [m for m in creature.moves if m.pp > 0]
        return max(usable, key=lambda m: m.power) if usable else creature.moves[0]

    return choose

def cpu_chooser(opponent: Creature):

    def has_status(creature: Creature, name: str) -> bool:
        return any(getattr(s, "name", "") == name for s in creature.statuses)

    def find_move(creature: Creature, name: str) -> Move | None:
        for m in creature.moves:
            if m.name.lower() == name.lower():
                return m
        return None

    def choose(creature: Creature) -> Move:
        # References to key moves
        mv_leech  = find_move(creature, "Leech Seed")
        mv_stun   = find_move(creature, "Thunder Wave")
        mv_poison = find_move(creature, "Poison Sting")

        # chance to apply missing status effect
        try_status = random.random() < 0.60

        status_options = []
        if mv_leech and mv_leech.pp > 0 and not has_status(opponent, "leech"):
            status_options.append(mv_leech)
        if mv_stun and mv_stun.pp > 0 and not has_status(opponent, "stun"):
            status_options.append(mv_stun)
        if mv_poison and mv_poison.pp > 0 and not has_status(opponent, "poison"):
            status_options.append(mv_poison)

        if try_status and status_options:
            # status effect preference order: Leech > Stun > Poison
            for pref in ("Leech Seed", "Thunder Wave", "Poison Sting"):
                pick = next((m for m in status_options if m.name == pref), None)
                if pick:
                    return pick
            return status_options[0]

        # Otherwise: strongest damage move that's available
        usable = [m for m in creature.moves if m.pp > 0]
        if not usable:
            return creature.moves[0]
        return max(usable, key=lambda m: m.power)

    return choose

def main():
    # move instances so PP isn't shared
    T1, P1, R1, TW1, LS1 = make_moves()  # Pykachu's moves
    T2, P2, R2, TW2, LS2 = make_moves()  # Bulb-byte's moves

    pik = Creature(
        name="Pykachu",
        stats=Stats(max_hp=120, attack=55, defense=40, speed=90),
        moves=[T1, P1, R1, TW1, LS1],
    )
    bul = Creature(
        name="Bulb-byte",
        stats=Stats(max_hp=130, attack=49, defense=49, speed=45),
        moves=[T2, P2, R2, TW2, LS2],
    )

    eng = BattleEngine(pik, bul, seed=1337)

    # You control Pykachu; CPU controls Bulb-byte
    chooser_player = prompt_chooser(pik)
    chooser_cpu = cpu_chooser(pik)

    for ev in eng.run(chooser_player, chooser_cpu):
        t = ev.get("type")
        if t == "start":
            print(f"\nBattle start: {ev['a']} vs {ev['b']}")
        elif t == "turn":
            print(f"\n--- Turn {ev['turn']} ---")
        elif t == "announce":
            print(f"{ev['actor']} used {ev['move']}!")
        elif t == "miss":
            print(f"{ev['actor']}'s attack missed!")
        elif t == "hit":
            print(f"{ev['actor']} hit {ev['target']} for {ev['damage']} damage. {ev['target']} HP: {ev['hp']}")
        elif t == "status_tick":
            if ev.get("status") == "leech" and "message" in ev:
                print(ev["message"])
            else:
                print(f"{ev['target']} is hurt by {ev['status']} for {ev['damage']} damage.")
        elif t == "apply_status":
            print(f"{ev['target']} is afflicted by {ev['status']}!")
        elif t == "skip":
            print(f"{ev['actor']} is {ev.get('reason','stunned')} and can’t move this turn!")
        elif t == "status_end":
            print(f"{ev['target']}'s {ev['status']} wore off!")
        elif t == "no_pp":
            print(f"{ev['actor']} tried to use {ev['move']}, but it has no PP!")
        elif t == "faint":
            print(f"{ev['target']} fainted!")
        elif t == "win":
            print(f"\n{ev['winner']} wins!")

if __name__ == "__main__":
    main()
