"""War of the Ring Elo.

py wotr/elo.py            print the standings
py wotr/elo.py "reason"   also update standings.md and history.md, and log the change in updates.md
"""
import sys
from collections import Counter
from datetime import date
from pathlib import Path

from check import TEAMS, players_of, read

WOTR = Path(__file__).parent
BASE = 1000
TRUST_GAMES = 6
K = 64
INDIVIDUAL_BONUS = 0.25


def trust(games):
    """Return how far a record of this many games is trusted, from 0 to 1."""
    return games / (games + TRUST_GAMES)


def rarity(count, total):
    """Return the multiplier for one of two outcomes seen count times in total."""
    full = min(2, max(0.5, (total + 2) / (2 * (count + 1))))
    return 1 + (full - 1) * trust(total)


def share(own, other):
    """Return the expected share of the first strength against the second."""
    return 1 / (1 + 10 ** ((other - own) / 400))


def team_chances(teams, rating, played):
    """Return each team's chance of winning and the strength of each player."""
    strength = {p: BASE + trust(played[p]) * (rating.get(p, BASE) - BASE) for pair in teams.values() for p in pair}
    average = {team: sum(strength[p] for p in pair) / 2 for team, pair in teams.items()}
    shadow = share(average["Shadow"], average["Free"])
    return {"Shadow": shadow, "Free": 1 - shadow}, strength


def replay():
    """Return the final ratings, the games played and one history entry per game."""
    rating, played = {}, Counter()
    team_wins, victories, individual_wins = Counter(), Counter(), Counter()
    history = []
    for g in read():
        winner, victory = g["winning_team"], g["victory_condition"]
        teams = {team: players_of(g, team) for team in TEAMS}
        weight = 1 if g["is_league_game"] == "1" else 0.5
        expected, strength = team_chances(teams, rating, played)
        loser = "Free" if winner == "Shadow" else "Shadow"

        role = next(r for r in TEAMS[winner] if g[r] == g["individual_win"])
        stake = K * weight * expected[loser] * rarity(victories[victory], team_wins[winner])
        bonus = INDIVIDUAL_BONUS * rarity(individual_wins[role], team_wins[winner])
        change = {}
        for team, pair in teams.items():
            for p, partner in (pair, pair[::-1]):
                points = stake * 2 * share(strength[p], strength[partner])
                if team == loser:
                    change[p] = -points * (1 + bonus / 2)
                else:
                    change[p] = points * (1 + bonus * (p == g["individual_win"]))

        for p in change:
            rating[p] = rating.get(p, BASE) + change[p]
            played[p] += weight
        team_wins[winner] += 1
        victories[victory] += 1
        individual_wins[role] += 1
        history.append({"game": g, "expected": expected, "change": change,
                        "after": {p: rating[p] for p in change}})
    return rating, played, history


def by_rating(ratings):
    """Return the players from highest to lowest rating."""
    return sorted(ratings, key=lambda p: -ratings[p])


def standings_text(ratings, last_game):
    """Return the content of standings.md."""
    lines = ["# War of the Ring standings", "", f"After game {last_game}. See `updates.md` for what changed and why, "
             "and `history.md` for every game.", "", "| # | Player | Elo |", "|---|---|---|"]
    lines += [f"| {i} | {p} | {ratings[p]:.0f} |" for i, p in enumerate(by_rating(ratings), 1)]
    return "\n".join(lines) + "\n"


def history_text(history):
    """Return the content of history.md, newest game first."""
    lines = ["# War of the Ring game history", "", "Every game under the current Elo rules, newest first. "
             "Expected is the chance of winning the Elo gave each team before the game."]
    for h in reversed(history):
        g = h["game"]
        kind = "league" if g["is_league_game"] == "1" else "non-league"
        lines += ["", f"## Game {g['game_order']}: {g['winning_team']} won, {g['victory_condition']}, {kind}", "",
                  "| Player | Role | Won | Individual win | Expected | Change | Elo after |",
                  "|---|---|---|---|---|---|---|"]
        for team, roles in TEAMS.items():
            for role in roles:
                p = g[role]
                lines.append(f"| {p} | {role.split('_')[1].title()} | {'yes' if team == g['winning_team'] else ''} "
                             f"| {'yes' if p == g['individual_win'] else ''} | {h['expected'][team]:.0%} "
                             f"| {h['change'][p]:+.1f} | {h['after'][p]:.0f} |")
    return "\n".join(lines) + "\n"


def read_standings():
    """Return the ratings currently in standings.md."""
    rows = [line.split("|") for line in (WOTR / "standings.md").read_text(encoding="utf-8").splitlines()]
    return {r[2].strip(): int(r[3]) for r in rows if len(r) > 3 and r[1].strip().isdigit()}


def log_update(reason, old, ratings, last_game):
    """Add an entry with the reason and every rating change to the top of updates.md."""
    path = WOTR / "updates.md"
    title, entries = path.read_text(encoding="utf-8").split("\n## ", 1) if path.exists() else (
        "# War of the Ring rating updates\n\nWhat changed in the ratings and why, newest first.\n", "")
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
    ratings, _, history = replay()
    for player in by_rating(ratings):
        print(f"{player:10} {ratings[player]:5.0f}")
    if len(sys.argv) > 1:
        last_game = history[-1]["game"]["game_order"]
        log_update(sys.argv[1], read_standings(), ratings, last_game)
        (WOTR / "standings.md").write_text(standings_text(ratings, last_game), encoding="utf-8")
        (WOTR / "history.md").write_text(history_text(history), encoding="utf-8")
