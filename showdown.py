"""
Pokemon Type Showdown: which move types hit hardest and which are most effective?

Run:  python3 showdown.py              (uses the saved data)
"""

import os
import sys

import analysis

TYPE_FILE = "data/type_chart.csv"
MOVE_FILE = "data/moves.csv"

MENU = """
=== Pokemon Type Showdown ===
1. Rank types by move strength
2. Rank types by effectiveness
3. Check a matchup
4. Look up a move
5. Save charts
6. Quit
"""


def check_matchup(chart: dict) -> None:
    """Asks for an attack type and defending type(s), then prints the result."""
    attack_type = input("Attacking move type: ").strip().lower()
    defense_text = input("Defending type(s), like grass or grass,steel: ")
    defense_types = [name.strip().lower() for name in defense_text.split(",")]
    try:
        multiplier, verdict = analysis.get_matchup(chart, attack_type, defense_types)
        print(f"{verdict} ({multiplier}x damage)")
    except ValueError as error:
        print(error)


# Tests
# check_matchup(analysis.read_type_chart(TYPE_FILE))   # type fire, then grass


def main() -> None:
    """Loads the data, then shows the menu until the user quits."""
    # Work from the folder this script lives in, so data/ is always found.
    # NOTE (beyond the videos): __file__ is this script's own path, abspath() makes
    # it a full path, dirname() keeps just the folder, and os.chdir() moves the
    # program into that folder.
    os.chdir(os.path.dirname(os.path.abspath(__file__)))

    chart = analysis.read_type_chart(TYPE_FILE)

    keep_going = True
    while keep_going:
        print(MENU)
        choice = input("Pick a number: ").strip()
        if choice == "3":
            check_matchup(chart)
        elif choice == "6":
            print("See you, Trainer!")
            keep_going = False
        else:
            print("Please pick a number from 1 to 6.")


# Tests
# main()   # opens the menu; pick 6 to quit


main()