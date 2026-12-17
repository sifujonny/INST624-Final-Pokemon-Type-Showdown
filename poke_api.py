""" Functions that download data from PokeAPI (https://pokeapi.co) and save it as CSV."""

import requests

BASE_URL = "https://pokeapi.co/api/v2/"

# The 18 battle types. PokeAPI also lists specual types that we skip.

TYPE_NAMES = ("normal", "fire", "water", "electric", "grass", "ice", "fighting", "poison", "ground", "flying", "psychic", "bug", "rock", "ghost", "dragon", "dark", "steel", "fairy")

def fetch_json(url: str) -> dict:
    """
    Requests one PokeAPI address and returns the answer as a dictionary.
    Raises an error if the server does not answer successfully.
    """
    response = requests.get(url, timeout=30)
    response.raise_for_status()
    return response.json()


# Tests
# print(fetch_json(BASE_URL + "type/fire")["name"]) #fire

def build_type_chart() -> list:
    """
    Downloads all 18 types and returns a list of rows:
    (attack_type, defense_type, damage_multiplier)
    """

    multipliers = {"double_damage_to": 2.0,
                    "half_damage_to": 0.5,
                    "no_damage_to": 0.0}
    rows = []
    for attack_type in TYPE_NAMES:
        relations = fetch_json(BASE_URL + "type/" + attack_type)["damage_relations"]

        # Every match up starts as normal damage, then we change the special ones
        matchups = {}
        for defense_type in TYPE_NAMES:
            matchups[defense_type] = 1.0
        for relation_name in multipliers:
            for defender in relations[relation_name]:
                matchups[defender["name"]] = multipliers[relation_name]

        for defense_type in TYPE_NAMES:
            rows.append((attack_type, defense_type, matchups[defense_type]))
    return rows


# Tests
# print(len(build_type_chart())) # 324

def save_type_chart(rows: list, file_path: str) -> None:
    """Writes the type chart rows to a CSV file."""
    with open(file_path, "w") as output_file:
        output_file.write("attack_type,defense_type,multiplier\n")
        for attack_type, defense_type, multiplier in rows:
            output_file.write(f"{attack_type},{defense_type},{multiplier}\n")


# Tests
# save_type_chart([("fire", "grass", 2.0)], "test_chart.csv")

def get_english_name(move_data: dict) -> str:
    """Returns the English display name of a move, or the plain name if none."""
    for entry in move_data["names"]:
        if entry["language"]["name"] == "en":
            return entry["name"]
    return move_data["name"]


# Tests
# print(get_english_name({"name": "razor-wind", "names": [{"language": {"name": "fr"}, "name": "Tranch'Air"}, {"language": {"name": "en"}, "name": "Razor Wind"}]}))   # Razor Wind


def build_move_list(limit: int = 2000) -> list:
    """
    Downloads up to `limit` moves and returns a list of dictionaries.
    A move that cannot be downloaded is reported and skipped.
    """
    index = fetch_json(BASE_URL + "move?limit=" + str(limit))["results"]
    moves = []
    number = 0
    for entry in index:
        number += 1
        try:
            details = fetch_json(entry["url"])
        # NOTE (beyond the videos): RequestException is the requests library's general
        # error for any network problem (no internet, timeout, bad status code).
        except requests.exceptions.RequestException:
            print("Could not download " + entry["name"] + ", skipping it.")
            continue

        if details["type"]["name"] in TYPE_NAMES:
            move = {"name": details["name"],
                    "type": details["type"]["name"],
                    "category": details["damage_class"]["name"],
                    "power": details["power"],
                    "accuracy": details["accuracy"],
                    "pp": details["pp"],
                    "display_name": get_english_name(details)}
            moves.append(move)

        if number % 100 == 0:
            print(f"Downloaded {number} of {len(index)} moves...")
    return moves


# Tests
# print(build_move_list(limit=3))


def save_moves(moves: list, file_path: str) -> None:
    """Writes the move dictionaries to a CSV file. Missing numbers stay empty."""
    columns = ["name", "type", "category", "power", "accuracy", "pp", "display_name"]
    with open(file_path, "w") as output_file:
        output_file.write(",".join(columns) + "\n")
        for move in moves:
            values = []
            for column in columns:
                text = "" if move[column] is None else str(move[column])
                # A name with commas, like 10,000,000 Volt Thunderbolt, goes inside
                # quotes so it stays one CSV column. Pandas understands the quotes.
                if "," in text:
                    text = '"' + text + '"'
                values.append(text)
            output_file.write(",".join(values) + "\n")


# Tests
# save_moves([{"name": "pound", "type": "normal", "category": "physical",
#              "power": 40, "accuracy": 100, "pp": 35, "display_name": "Pound"}], "test_moves.csv")