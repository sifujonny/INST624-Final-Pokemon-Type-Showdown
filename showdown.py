"""
Pokemon Type Showdown: which move types hit hardest and which are most effective?

Run:  python3 showdown.py              (uses the saved data)
      python3 showdown.py --refresh    (downloads fresh data from PokeAPI)
"""

import os
import sys
import pandas as pd
import requests
import analysis
import poke_api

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
def download_data() -> None:
    """Downloads the type chart and moves from PokeAPI and saves them."""
    # NOTE (beyond the videos): makedirs() creates the data folder. Python can make
    # a file but not the folder around it. exist_ok=True means no error if it exists.
    os.makedirs("data", exist_ok=True)
    print("Downloading from PokeAPI. This takes a few minutes...")
    try:
        poke_api.save_type_chart(poke_api.build_type_chart(), TYPE_FILE)
        poke_api.save_moves(poke_api.build_move_list(), MOVE_FILE)
        print("Data saved.")
    # NOTE (beyond the videos): RequestException is the requests library's general
    # error for any network problem (no internet, timeout, bad status code).
    except requests.exceptions.RequestException as error:
        print("Download failed. Check your internet connection.")
        print(error)
        # NOTE (beyond the videos): sys.exit() stops the program right away.
        # The 1 means it ended because of an error.
        sys.exit(1)


# Tests
# download_data()   # creates data/type_chart.csv and data/moves.csv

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

def save_charts(chart: dict, moves: pd.DataFrame) -> None:
    """Saves both charts as PNG files in the charts folder."""
    # NOTE (beyond the videos): makedirs() creates the folder. exist_ok=True means
    # no error if it is already there.
    os.makedirs("charts", exist_ok=True)
    analysis.save_strength_chart(analysis.rank_type_strength(moves),
                                 "charts/strength_by_type.png")
    analysis.save_matchup_heatmap(chart, poke_api.TYPE_NAMES,
                                  "charts/type_matchups.png")
    print("Saved charts/strength_by_type.png and charts/type_matchups.png")


# Tests
# save_charts(analysis.read_type_chart(TYPE_FILE), analysis.load_moves(MOVE_FILE))

def main() -> None:
    """Loads the data, then shows the menu until the user quits."""
    # Work from the folder this script lives in, so data/ is always found.
    # NOTE (beyond the videos): __file__ is this script's own path, abspath() makes
    # it a full path, dirname() keeps just the folder, and os.chdir() moves the
    # program into that folder.
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    refresh = len(sys.argv) > 1 and sys.argv[1] == "--refresh"
    if refresh or not os.path.exists(TYPE_FILE) or not os.path.exists(MOVE_FILE):
        download_data()
    chart = analysis.read_type_chart(TYPE_FILE)
    moves = analysis.load_moves(MOVE_FILE)

    keep_going = True
    while keep_going:
        print(MENU)
        choice = input("Pick a number: ").strip()
        if choice == "1":
            print(analysis.rank_type_strength(moves).to_string())
        elif choice == "2":
            print(analysis.rank_type_effectiveness(chart).to_string(index=False))
        elif choice == "3":
            check_matchup(chart)
        elif choice == "4":
            look_up_move(moves)
        elif choice == "5":
            save_charts(chart, moves)
        elif choice == "6":
            print("See you, Trainer!")
            keep_going = False
        else:
            print("Please pick a number from 1 to 6.")


# Tests
# main()   # opens the menu; pick 6 to quit

def look_up_move(moves: pd.DataFrame) -> None:
    """Asks for a move name and prints its details."""
    move_name = input("Move name, like flamethrower: ").strip().lower().replace(" ", "-")
    # NOTE (beyond the videos): moves[condition] keeps only the table rows where
    # the condition is true, so this finds the row(s) for the move name typed.
    match = moves[moves["name"] == move_name]
    if len(match) == 0:
        print("No move called " + move_name + ".")
    else:
        # NOTE (beyond the videos): to_string() prints the table as plain text,
        # and index=False hides the row numbers.
        print(match.to_string(index=False))


# Tests
# look_up_move(analysis.load_moves(MOVE_FILE))   # type flamethrower

main()