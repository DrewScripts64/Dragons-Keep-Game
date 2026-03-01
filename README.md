# Dragon's Keep 🐉
### A Text-Based RPG in Python

A dungeon-crawling adventure built in Python featuring turn-based combat, inventory management, character progression, and branching story paths.

---

## Features

- **3 playable classes** — Warrior, Rogue, and Mage, each with unique base stats
- **Turn-based combat** — Attack, use potions, or attempt to flee
- **Leveling system** — Gain XP from battles, level up to increase stats
- **Inventory & loot** — Equip weapons/armor dropped by enemies or bought from the shop
- **In-game merchant** — Spend gold to upgrade your gear between encounters
- **5 story rooms** — Courtyard → Dungeon → Tower → Dragon's Lair with a final boss

---

## How to Play

```bash
python game.py
```

No external libraries required — runs on Python 3.6+.

---

## Project Structure

```
dragons_keep/
│
├── game.py        # Main game file
└── README.md
```

---

## Concepts Demonstrated

| Concept | Where Used |
|---|---|
| Object-Oriented Programming | `Player`, `Enemy`, `Item` classes |
| Class inheritance & properties | `player.attack` computed via `@property` |
| Factory pattern | `make_enemy()` function |
| Game loop / state management | `main()` room progression |
| Randomisation | Combat damage rolls, loot drops, flee chance |
| Data structures | Inventory as list, item registry as dict |
| Input validation | All menu inputs sanitised |

---

## Potential Extensions

- Save/load game state using `json`
- Add more rooms and branching story paths
- Implement a spell system for the Mage class
- Add a map display using ASCII art
- Connect to a SQLite database to track high scores
