"""Functions that answer questions about Pokemon types and moves."""

import matplotlib.pyplot as plt
import pandas as pd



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

def rank_type_effectiveness(chart: dict) -> pd.DataFrame:
    """
    Counts, for each attack type, how many types it hits for double,
    half and no damage. Sorted from most to least effective.
    """
    records = {}
    for (attack_type, defense_type), multiplier in chart.items():
        if attack_type not in records:
            records[attack_type] = {"type": attack_type, "super_effective": 0,
                                    "resisted": 0, "no_effect": 0}
        if multiplier == 2:
            records[attack_type]["super_effective"] += 1
        elif multiplier == 0.5:
            records[attack_type]["resisted"] += 1
        elif multiplier == 0:
            records[attack_type]["no_effect"] += 1

    # NOTE (beyond the videos): pd.DataFrame() builds a table from a list of
    # dictionaries, one row per dictionary. Then table["score"] = ... adds a new
    # column calculated for every row at once.
    table = pd.DataFrame(list(records.values()))
    table["score"] = table["super_effective"] - table["resisted"] - table["no_effect"]
    # NOTE (beyond the videos): sort_values() orders the rows by a column, and by
    # a second column when the first one ties. ascending=False puts the biggest first.
    return table.sort_values(by=["score", "super_effective"], ascending=False)


# Tests
# print(rank_type_effectiveness(chart).head(3))


def load_moves(file_path: str) -> pd.DataFrame:
    """Loads the move CSV into a pandas DataFrame."""
    # NOTE (beyond the videos): read_csv() loads a CSV file into a DataFrame,
    # a Pandas table you can filter, sort and group.
    return pd.read_csv(file_path)


# Tests
# moves = load_moves("data/moves.csv")
# print(moves.head())


def rank_type_strength(moves: pd.DataFrame) -> pd.DataFrame:
    """
    Summarizes damaging moves by type. Expected power is power x accuracy.
    Moves with no listed accuracy are treated as always hitting.
    One-use moves (PP of 1, mostly Z-Moves) are left out.
    """
    # NOTE (beyond the videos): moves[condition] keeps only the rows where the
    # condition is true. Here it drops the one-use moves (PP of 1).
    usable = moves[moves["pp"] != 1]
    # NOTE (beyond the videos): dropna(subset=["power"]) removes rows with no power
    # (status moves like Growl). .copy() makes a separate table so adding a column
    # below does not touch the original.
    damaging = usable.dropna(subset=["power"]).copy()
    # NOTE (beyond the videos): fillna(100) fills the empty accuracy cells with 100,
    # because moves with no accuracy listed never miss.
    damaging["expected_power"] = (damaging["power"]
                                  * damaging["accuracy"].fillna(100) / 100)
    # NOTE (beyond the videos): groupby("type") puts all moves of the same type in
    # one group. agg() then calculates one result per group: count, mean, max.
    summary = damaging.groupby("type").agg(
        moves=("name", "count"),
        average_power=("power", "mean"),
        expected_power=("expected_power", "mean"),
        max_power=("power", "max"),
    )
    # NOTE (beyond the videos): round(1) keeps one decimal place.
    return summary.round(1).sort_values(by="expected_power", ascending=False)


# Tests
# print(rank_type_strength(moves))

def save_strength_chart(summary: pd.DataFrame, file_path: str) -> None:
    """Saves a bar chart of average expected power by type."""
    # NOTE (beyond the videos): matplotlib (plt) draws the chart. figure() starts a
    # blank chart (size in inches), bar() draws the bars, xticks(rotation=60) tilts
    # the labels, tight_layout() stops labels being cut off, savefig() writes the
    # PNG file, and close() clears the chart from memory.
    plt.figure(figsize=(11, 6))
    plt.bar(summary.index, summary["expected_power"], color="crimson")
    plt.title("Average expected move power by type")
    plt.ylabel("Power x accuracy")
    plt.xticks(rotation=60)
    plt.tight_layout()
    plt.savefig(file_path)
    plt.close()


# Tests
# save_strength_chart(rank_type_strength(moves), "test_strength.png")


def save_matchup_heatmap(chart: dict, type_names: tuple, file_path: str) -> None:
    """Saves an 18 x 18 color grid of attack type against defense type."""
    grid = [[chart[(attack, defense)] for defense in type_names]
            for attack in type_names]
    # NOTE (beyond the videos): imshow() paints the grid as colored squares. cmap
    # picks the colors (red is weak, green is strong), vmin and vmax fix the scale
    # from 0 to 2, colorbar() adds the color key, and xticks/yticks put a type name
    # on each row and column.
    plt.figure(figsize=(10, 9))
    plt.imshow(grid, cmap="RdYlGn", vmin=0, vmax=2)
    plt.colorbar(label="Damage multiplier")
    plt.xticks(range(len(type_names)), type_names, rotation=90)
    plt.yticks(range(len(type_names)), type_names)
    plt.xlabel("Defending type")
    plt.ylabel("Attacking type")
    plt.tight_layout()
    plt.savefig(file_path)
    plt.close()


# Tests
# save_matchup_heatmap(chart, ("fire", "water"), "test_heatmap.png")