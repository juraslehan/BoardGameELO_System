"""Validate the War of the Ring data. Run: py wotr/check.py"""
import csv
import sys
from pathlib import Path

DATA = Path(__file__).parent / "data"
TEAMS = {"Shadow": ("shadow_sauron", "shadow_saruman"), "Free": ("free_gondor", "free_rohan")}
VICTORIES = {"Shadow": ("military_shadow", "corruption"), "Free": ("ring", "military_free")}
FLAGS = ("exp_kings", "exp_warriors", "exp_erebor", "exp_lords", "is_league_game")


def read():
    """Return the games as dictionaries."""
    with open(DATA / "games.csv", newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def players_of(game, team):
    """Return the two players of a team."""
    return [game[role] for role in TEAMS[team]]


def find_problems(games):
    """Return a list of readable problems found in the data."""
    problems = []
    if [g["game_order"] for g in games] != [str(i) for i in range(1, len(games) + 1)]:
        problems.append("game_order must run 1, 2, 3... without gaps")
    for g in games:
        winner = g["winning_team"]
        players = players_of(g, "Shadow") + players_of(g, "Free")
        checks = {
            "all four roles need a different player": all(players) and len(set(players)) == 4,
            "winning_team must be Shadow or Free": winner in TEAMS,
            "victory_condition does not fit the winning team": g["victory_condition"] in VICTORIES.get(winner, ()),
            "individual_win must be a player of the winning team":
                winner in TEAMS and g["individual_win"] in players_of(g, winner),
            "shadow_vp, corruption and free_vp must be numbers, or empty if unknown":
                all(g[c] == "" or g[c].isdigit() for c in ("shadow_vp", "corruption", "free_vp")),
            "mordor_step must be 0-5 or none, or empty if unknown": g["mordor_step"] in ("", "none", *"012345"),
            "expansions and is_league_game must be 0 or 1": all(g[f] in ("0", "1") for f in FLAGS),
        }
        problems += [f"game {g['game_order']}: {text}" for text, ok in checks.items() if not ok]
    return problems


if __name__ == "__main__":
    games = read()
    problems = find_problems(games)
    players = {p for g in games for team in TEAMS for p in players_of(g, team)}
    print("\n".join(problems) or f"OK: {len(games)} games, {len(players)} players")
    sys.exit(bool(problems))
