"""Dune Elo.

py dune/elo.py            print the standings
py dune/elo.py "reason"   also update standings.md and history.md, and log the change in updates.md
"""
import math
import sys
from datetime import date
from pathlib import Path

from check import read

DUNE = Path(__file__).parent
BASE = 1000
TRUST_GAMES = 6
SETTINGS = {"k": 32, "speed_bonus": 0.5, "faction_scale": 0.5, "partner_scale": 400}


def trust(games):
    """Return how far a record of this many games is trusted, from 0 to 1."""
    return games / (games + TRUST_GAMES)


def expected_shares(lineup, records, faction_scale):
    """Return each player's expected share of the win and the Elo value of their faction."""
    rating, played, faction_wins, faction_games = records
    n = len(lineup)
    faction_elo, strength = {}, {}
    for player, faction in lineup.items():
        games = faction_games.get(faction, 0)
        win_rate = (faction_wins.get(faction, 0) + 1) / (games + n)
        faction_elo[player] = 400 * math.log10(win_rate * n) * faction_scale * trust(games)
        shrunk = trust(played.get(player, 0)) * (rating.get(player, BASE) - BASE)
        strength[player] = 10 ** ((shrunk + faction_elo[player]) / 400)
    return {p: s / sum(strength.values()) for p, s in strength.items()}, faction_elo


def replay(k, speed_bonus, faction_scale, partner_scale):
    """Return the final records and one history entry per game, leaving out ties.

    The records are ratings, games played, faction wins and faction games.
    """
    records = rating, played, faction_wins, faction_games = {}, {}, {}, {}
    history = []
    results = read("results.csv")
    for g in read("games.csv"):
        rows = [r for r in results if r["game_order"] == g["game_order"]]
        n, end_round = len(rows), int(g["end_round"])
        weight = 1 if g["is_league"] == "1" else 0.5
        for r in rows:
            rating.setdefault(r["player"], BASE)
        if g["outcome"] == "tie":
            continue

        lineup = {r["player"]: r["faction"] for r in rows}
        expected, faction_elo = expected_shares(lineup, records, faction_scale)

        if g["is_time_limit"] == "1":
            speed = end_round / 10
        else:
            speed = 1 + speed_bonus * (10 - end_round) / 10
        stake = k * weight * n / 5 * speed
        winners = [r["player"] for r in rows if r["won"] == "1"]
        change = {}
        for p in expected:
            if p not in winners:
                change[p] = -stake * expected[p] * (2 / 3 if g["outcome"] == "alliance" else 1)
            elif g["outcome"] == "alliance":
                partner = next(w for w in winners if w != p)
                gap = rating[partner] + faction_elo[partner] - rating[p] - faction_elo[p]
                change[p] = stake * (1 - expected[p]) / 2 * (1 - 0.5 * gap / partner_scale)
            else:
                change[p] = stake * (1 - expected[p])

        surplus = sum(change.values()) / n
        change = {p: c - surplus for p, c in change.items()}

        for r in rows:
            player, faction = r["player"], r["faction"]
            rating[player] += change[player]
            played[player] = played.get(player, 0) + weight
            faction_games[faction] = faction_games.get(faction, 0) + 1
            faction_wins[faction] = faction_wins.get(faction, 0) + (1 / len(winners) if player in winners else 0)
        history.append({"game": g["game_order"], "expected": expected, "winners": winners, "change": change,
                        "after": {p: rating[p] for p in change}})
    return records, history


def by_rating(ratings):
    """Return the players from highest to lowest rating."""
    return sorted(ratings, key=lambda p: -ratings[p])


def standings_text(ratings, last_game):
    """Return the content of standings.md."""
    lines = ["# Dune standings", "", f"After game {last_game}. See `updates.md` for what changed and why, "
             "and `history.md` for every game.", "", "| # | Player | Elo |", "|---|---|---|"]
    lines += [f"| {i} | {p} | {ratings[p]:.0f} |" for i, p in enumerate(by_rating(ratings), 1)]
    return "\n".join(lines) + "\n"


def history_text(history):
    """Return the content of history.md, newest game first."""
    entries = {h["game"]: h for h in history}
    results = read("results.csv")
    lines = ["# Dune game history", "", "Every game under the current Elo rules, newest first. "
             "Expected is the share of the win the Elo gave each player before the game."]
    for g in reversed(read("games.csv")):
        kind = f"league {g['league']}" if g["is_league"] == "1" else "non-league"
        limit = ", time limit" if g["is_time_limit"] == "1" else ""
        lines += ["", f"## Game {g['game_order']}: {g['outcome']}, round {g['end_round']}{limit}, {kind}", ""]
        if g["outcome"] == "tie":
            lines.append("No rating changes.")
            continue
        h = entries[g["game_order"]]
        lines += ["| Player | Faction | Won | Expected | Change | Elo after |", "|---|---|---|---|---|---|"]
        for r in results:
            if r["game_order"] == g["game_order"]:
                p = r["player"]
                lines.append(f"| {p} | {r['faction']} | {'yes' if r['won'] == '1' else ''} | {h['expected'][p]:.0%} "
                             f"| {h['change'][p]:+.1f} | {h['after'][p]:.0f} |")
    return "\n".join(lines) + "\n"


def read_standings():
    """Return the ratings currently in standings.md."""
    rows = [line.split("|") for line in (DUNE / "standings.md").read_text(encoding="utf-8").splitlines()]
    return {r[2].strip(): int(r[3]) for r in rows if len(r) > 3 and r[1].strip().isdigit()}


def log_update(reason, old, ratings, last_game):
    """Add an entry with the reason and every rating change to the top of updates.md."""
    path = DUNE / "updates.md"
    title, entries = path.read_text(encoding="utf-8").split("\n## ", 1) if path.exists() else (
        "# Dune rating updates\n\nWhat changed in the ratings and why, newest first.\n", "")
    old_order, new_order = by_rating(old), by_rating(ratings)
    lines = [f"\n## {date.today()}, after game {last_game}", "", reason, "",
             "| Player | Before | After | Change | Place |", "|---|---|---|---|---|"]
    for place, p in enumerate(new_order, 1):
        after = round(ratings[p])
        if p in old:
            before = old_order.index(p) + 1
            moved = str(place) if place == before else f"{before} → {place}"
            lines.append(f"| {p} | {old[p]} | {after} | {after - old[p]:+} | {moved} |")
        else:
            lines.append(f"| {p} | new | {after} | {after - BASE:+} | {place} |")
    path.write_text(title + "\n".join(lines) + "\n" + (f"\n## {entries}" if entries else ""), encoding="utf-8")


if __name__ == "__main__":
    (ratings, *_), history = replay(**SETTINGS)
    for player in by_rating(ratings):
        print(f"{player:10} {ratings[player]:5.0f}")
    if len(sys.argv) > 1:
        last_game = read("games.csv")[-1]["game_order"]
        log_update(sys.argv[1], read_standings(), ratings, last_game)
        (DUNE / "standings.md").write_text(standings_text(ratings, last_game), encoding="utf-8")
        (DUNE / "history.md").write_text(history_text(history), encoding="utf-8")
