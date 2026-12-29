"""Validate the Dune data files. Run: py dune/check.py"""
import csv
import sys
from pathlib import Path

DATA = Path(__file__).parent / "data"
WINNERS = {"solo": 1, "alliance": 2, "tie": 0}
WIN_TYPES = {"strongholds", "guild", "fremen", "prediction", ""}
FACTIONS = {
    "Atreides", "Bene Gesserit", "CHOAM", "Ecaz", "Emperor", "Fremen",
    "Harkonnen", "Ixian", "Moritani", "Richese", "Spacing Guild", "Tleilaxu",
}


def read(name):
    """Return the rows of a data file as dictionaries."""
    with open(DATA / name, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def find_problems(games, results):
    """Return a list of readable problems found in the data."""
    problems = []
    orders = [g["game_order"] for g in games]
    if orders != [str(i) for i in range(len(games))]:
        problems.append("games.csv: game_order must run 0, 1, 2... without gaps")
    for order in sorted({r["game_order"] for r in results} - set(orders)):
        problems.append(f"game {order}: in results.csv but not in games.csv")

    for g in games:
        rows = [r for r in results if r["game_order"] == g["game_order"]]
        players = [r["player"] for r in rows]
        factions = [r["faction"] for r in rows]
        checks = {
            "is_league must be 0 or 1": g["is_league"] in ("0", "1"),
            "is_time_limit must be 0 or 1": g["is_time_limit"] in ("0", "1"),
            "league must be filled exactly when is_league is 1": (g["is_league"] == "1") == bool(g["league"]),
            "end_round must be 1-10": g["end_round"] in map(str, range(1, 11)),
            "unknown win_type": g["win_type"] in WIN_TYPES,
            "win_type must be empty for a tie": g["outcome"] != "tie" or not g["win_type"],
            "num_players does not match the result rows": g["num_players"] == str(len(rows)),
            "a player appears twice": len(players) == len(set(players)),
            "a faction appears twice": len(factions) == len(set(factions)),
            "unknown faction": set(factions) <= FACTIONS,
            "won must be 0 or 1": {r["won"] for r in rows} <= {"0", "1"},
            "number of winners does not match the outcome":
                WINNERS.get(g["outcome"]) == sum(r["won"] == "1" for r in rows),
        }
        problems += [f"game {g['game_order']}: {text}" for text, ok in checks.items() if not ok]
    return problems


if __name__ == "__main__":
    games, results = read("games.csv"), read("results.csv")
    problems = find_problems(games, results)
    print("\n".join(problems) or f"OK: {len(games)} games, {len({r['player'] for r in results})} players")
    sys.exit(bool(problems))
