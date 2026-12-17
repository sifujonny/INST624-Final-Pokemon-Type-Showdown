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