# Pokemon Type Showdown

Finds which Pokemon move types hit hardest and which are most effective,
using data from PokeAPI. Built for INST624.

## Setup
Needs Python 3.9 or newer.

    git clone https://github.com/sifujonny/INST624-Final-Pokemon-Type-Showdown.git
    cd INST624-Final-Pokemon-Type-Showdown
    python3 -m venv .venv
    source .venv/bin/activate      (Windows: .venv\Scripts\activate)
    pip install -r requirements.txt
    python3 showdown.py            (Windows: python showdown.py)

Saved data is included. To download it again (takes a few minutes):

    python3 showdown.py --refresh

## Features
1. Rank types by average move power and power x accuracy
2. Rank types by super effective, resisted and no effect matchups
3. Check any attack type against one or two defending types
4. Look up a move
5. Save a bar chart and a heatmap to the charts folder

## Limitations
- Strength ignores side effects, recoil and multi-hit moves.
  Explosion counts as 250 power even though the user faints.
- Moves with PP of 1 (mostly Z-Moves) are left out of strength rankings.
- Effectiveness only measures attacking, not defending.
- The move list includes moves that not every game has.

## Credits
- Data: PokeAPI (https://pokeapi.co)
- Course: INST624, University of Maryland

Pokemon names belong to Nintendo, Game Freak and Creatures.
This is an unofficial student project.

## License
MIT, see LICENSE.