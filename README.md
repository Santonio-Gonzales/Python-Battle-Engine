# Turn-Based Battle (Coroutines) 

This is a minimal Pokémon-style battle engine built in **Python** using **coroutines (generators)**
to model step-by-step actions (announce → select → resolve → end-of-turn). It’s designed for a CS
Programming Languages project to demonstrate the **coroutine paradigm** clearly.

## How it demonstrates the paradigm

This project implements a turn-based battle system where **coroutines (generators)** are used to model moves, status effects, and the battle loop itself.

- **BattleEngine** is a coroutine scheduler: it runs the main battle loop and yields events (`start`, `turn`, `announce`, `hit`, `miss`, `status_tick`, `skip`, `faint`, `win`) instead of executing everything at once.
- **Moves** can have coroutine effects. For example:
  - `Poison Sting` → yields an `"apply_status"` event when it applies the Poison status.
  - `Thunder Wave` → yields an `"apply_status"` for Stun.
  - `Leech Seed` → yields `"apply_status"` for Leech.
- **Status effects** themselves are coroutines:
  - **Poison** → coroutine that yields a `"status_tick"` event at the end of each turn to apply damage.
  - **Stun** → coroutine that yields a `"stun_skip"` event at turn start to skip that creature’s action.
  - **Leech** → coroutine that yields a `"status_tick"` event at turn end to drain HP from teh holder and heal the source.
- These coroutines are scheduled by the engine so they coexist naturally with other game events. This approach makes it easy to have ongoing, independent effects without deeply nested conditionals or state machines.

By structuring the game flow with `yield` and generators, the program can pause after any event, let other effects run, and then resume — showcasing **coroutine-based programming** in Python.


## Run
```bash
python -m src.main
```

## Test
```bash
pytest
```


