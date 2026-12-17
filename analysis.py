"""Functions that answer questions about Pokemon types and moves."""


def read_type_chart(file_path: str) -> dict:
    """
    Reads the type chart CSV into a dictionary.
    Keys are (attack_type, defense_type) tuples, values are multipliers.
    """
    chart = {}
    with open(file_path, "r") as chart_file:
        lines = chart_file.read().splitlines()
    for line in lines[1:]:          # lines[0] is the header row
        attack_type, defense_type, multiplier = line.split(",")
        chart[(attack_type, defense_type)] = float(multiplier)
    return chart


# Tests
# chart = read_type_chart("data/type_chart.csv")
# print(chart[("fire", "grass")])   # 2.0


def get_matchup(chart: dict, attack_type: str, defense_types: list) -> tuple:
    """
    Returns (multiplier, verdict) for an attack type against a Pokemon
    with one or two types. Raises ValueError for an unknown type.
    """
    multiplier = 1.0
    for defense_type in defense_types:
        if (attack_type, defense_type) not in chart:
            raise ValueError("Unknown type. Check the spelling: "
                             + attack_type + ", " + defense_type)
        multiplier = multiplier * chart[(attack_type, defense_type)]

    if multiplier == 0:
        verdict = "It has no effect."
    elif multiplier > 1:
        verdict = "It's super effective!"
    elif multiplier < 1:
        verdict = "It's not very effective."
    else:
        verdict = "Normal damage."
    return (multiplier, verdict)


# Tests

# print(get_matchup(chart, "fire", ["grass", "steel"]))   # (4.0, "It's super effective!")
# print(get_matchup(chart, "normal", ["ghost"]))          # (0.0, 'It has no effect.')
