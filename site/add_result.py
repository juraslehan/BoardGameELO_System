"""Add a game entered in the GitHub form, then update its ratings and statistics.

Run by the workflows as: INPUTS='{...}' python3 site/add_result.py dune
"""
import csv
import json
import os
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).parent.parent
EMPTY = "-"
OTHER = "Other"
WIN_TEXT = {"strongholds": "by strongholds", "guild": "with the Spacing Guild special win",
            "fremen": "with the Fremen special win", "prediction": "with the Bene Gesserit prediction"}
VICTORIES = {"Shadow: military": ("Shadow", "military_shadow"), "Shadow: corruption": ("Shadow", "corruption"),
             "Free Peoples: ring": ("Free", "ring"), "Free Peoples: military": ("Free", "military_free")}
ROLES = {"Sauron": "shadow_sauron", "Saruman": "shadow_saruman", "Gondor": "free_gondor", "Rohan": "free_rohan"}
EXPANSIONS = ("kings", "warriors", "erebor", "lords")


def name_problems(form, known, chosen):
    """Return the problems with the typed name of a player who is not in the list."""
    name = form["other_name"].strip()
    if OTHER not in chosen:
        return ["A name is typed, but no player is set to Other"] if name else []
    if not re.fullmatch(r"[^\W\d_]+( [^\W\d_]+)*", name):
        return ["Type the name of the player set to Other, using only letters"]
    return [f"{name} is already recorded as {k}" for k in known if k != name and k.casefold() == name.casefold()]


def dune(form, check):
    """Return the problems, the new rows for each file and the reason for a Dune game."""
    games, results = check.read("games.csv"), check.read("results.csv")
    order = str(len(games))
    seats = [(form[f"player_{i}"], form[f"faction_{i}"]) for i in range(1, 7)]
    winners = [form["winner_1"], form["winner_2"]]
    problems = name_problems(form, {r["player"] for r in results}, [p for p, _ in seats])
    if any((p == EMPTY) != (f == EMPTY) for p, f in seats):
        problems.append("Every player needs a faction, and every faction a player")
    if winners[0] == EMPTY:
        problems.append("Choose the winner, or Tie")
    if winners[0] == "Tie" and winners[1] != EMPTY:
        problems.append("A tie has no second winner")
    if winners[0] != "Tie" and form["win_type"] == EMPTY:
        problems.append("Choose how the game was won")
    league = form["league"].strip()
    if league and not league.isdigit():
        problems.append("The league must be a number, or empty for a non-league game")

    def real(player):
        return form["other_name"].strip() if player == OTHER else player

    winners = [real(w) for w in winners if w not in (EMPTY, "Tie")]
    rows = [{"game_order": order, "player": real(p), "faction": f, "won": str(int(real(p) in winners))}
            for p, f in seats if p != EMPTY]
    if not set(winners) <= {r["player"] for r in rows}:
        problems.append("A winner is not among the players")
    game = {"game_order": order, "is_league": str(int(bool(league))), "league": league, "num_players": str(len(rows)),
            "end_round": form["end_round"], "is_time_limit": str(int(form["time_limit"])),
            "outcome": ("tie", "solo", "alliance")[len(winners)],
            "win_type": "" if form["win_type"] == EMPTY else form["win_type"]}
    problems += check.find_problems(games + [game], results + rows)

    names = " and ".join(f"{r['player']} ({r['faction']})" for r in rows if r["won"] == "1")
    result = f"{names} won{' as allies' if len(winners) == 2 else ''} {WIN_TEXT.get(game['win_type'])}" if names else "Tie"
    reason = f"**Game {order}.** {result} in round {game['end_round']}{', time limit' if form['time_limit'] else ''}. " \
             f"{f'League {league}' if league else 'Non-league'} game."
    return problems, {"games.csv": [game], "results.csv": rows}, reason


def wotr(form, check):
    """Return the problems, the new row and the reason for a War of the Ring game."""
    games = check.read()
    order = str(len(games) + 1)
    chosen = {role: form[role.lower()] for role in ROLES}
    if EMPTY in (*chosen.values(), form["victory"], form["individual_win"], form["mordor_step"]):
        return ["Choose all four players, the victory, the individual win and the Mordor step"], {}, ""
    known = {g[column] for g in games for column in ROLES.values()}
    problems = name_problems(form, known, chosen.values())
    players = {role: form["other_name"].strip() if p == OTHER else p for role, p in chosen.items()}
    team, victory = VICTORIES[form["victory"]]
    winner = players[form["individual_win"]]
    game = {"game_order": order, "winning_team": team, "victory_condition": victory,
            **{f"exp_{name}": str(int(form[name])) for name in EXPANSIONS},
            **{column: players[role] for role, column in ROLES.items()}, "individual_win": winner,
            "rule_understanding_lvl": str(int(games[-1]["rule_understanding_lvl"]) + form["new_rule"]),
            "is_league_game": str(int(form["league"])),
            **{column: form[column].strip() for column in ("shadow_vp", "corruption", "free_vp", "mordor_step")}}
    problems += check.find_problems(games + [game])

    partners = " and ".join(f"{p} ({role})" for role, p in players.items() if ROLES[role] in check.TEAMS[team])
    how = {"corruption": "corruption", "ring": "the ring"}.get(victory, "a military victory")
    reason = f"**Game {order}.** {partners} won with {how}. {winner} got the individual win. " \
             f"{'League' if form['league'] else 'Non-league'} game."
    return problems, {"games.csv": [game]}, reason


def report(text):
    """Show the text in the log and on the page of the GitHub run."""
    print(text)
    with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
        f.write(text + "\n")


if __name__ == "__main__":
    folder = ROOT / sys.argv[1]
    sys.path.insert(0, str(folder))
    import check

    form = defaultdict(str, json.loads(os.environ["INPUTS"]))
    problems, files, reason = {"dune": dune, "wotr": wotr}[sys.argv[1]](form, check)
    if problems:
        report("## Nothing was saved\n\n" + "\n".join(f"- {p}" for p in problems))
        sys.exit(1)
    for name, rows in files.items():
        with open(folder / "data" / name, "a", newline="", encoding="utf-8") as f:
            csv.DictWriter(f, rows[0], lineterminator="\n").writerows(rows)
    subprocess.run([sys.executable, folder / "elo.py", f"{reason} {form['note']}".strip()], check=True)
    subprocess.run([sys.executable, folder / "stats.py"], check=True)
    updates = (folder / "updates.md").read_text(encoding="utf-8")
    report(("# Test only, nothing was saved\n\n" if form["test_only"] else "# Saved\n\n") + "## " + updates.split("\n## ")[1])
