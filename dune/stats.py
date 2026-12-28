"""Write the Dune statistics to stats.md. Run: py dune/stats.py"""
from collections import Counter
from pathlib import Path

from check import read


def record_table(rows, column):
    """Return a table of games, wins and win rate for each player or faction."""
    names = {r[column] for r in rows}
    table = []
    for name in names:
        count = Counter(r["outcome"] for r in rows if r[column] == name)
        wins = Counter(r["outcome"] for r in rows if r[column] == name and r["won"] == "1")
        decided = count["solo"] + count["alliance"]
        rate = wins.total() / decided if decided else 0
        table.append((rate, count.total(), name, wins["solo"], wins["alliance"], count["tie"]))
    lines = [f"| {column.capitalize()} | Games | Solo wins | Alliance wins | Ties | Win rate |", "|---|---|---|---|---|---|"]
    lines += [f"| {name} | {games} | {solo} | {alliance} | {ties} | {rate:.0%} |"
              for rate, games, name, solo, alliance, ties in sorted(table, key=lambda t: (-t[0], -t[1], t[2]))]
    return lines


def count_table(title, counts):
    """Return a table of counts, highest first."""
    return [f"| {title} | Times |", "|---|---|"] + [
        f"| {name} | {n} |" for name, n in sorted(counts.items(), key=lambda c: (-c[1], c[0]))]


def winning_pairs(rows, column):
    """Count the pairs that won together in an alliance."""
    allies = {}
    for r in rows:
        if r["outcome"] == "alliance" and r["won"] == "1":
            allies.setdefault(r["game_order"], []).append(r[column])
    return Counter(" + ".join(sorted(pair)) for pair in allies.values())


def factions_by_player(rows):
    """Return a table of the factions each player has used."""
    lines = ["| Player | Factions |", "|---|---|"]
    for player in sorted({r["player"] for r in rows}):
        used = Counter(r["faction"] for r in rows if r["player"] == player)
        won = Counter(r["faction"] for r in rows if r["player"] == player and r["won"] == "1")
        lines.append(f"| {player} | " + ", ".join(
            f"{f} {won[f]}/{n}" for f, n in sorted(used.items(), key=lambda c: (-c[1], c[0]))) + " |")
    return lines


if __name__ == "__main__":
    games = read("games.csv")
    outcomes = {g["game_order"]: g["outcome"] for g in games}
    rows = [{**r, "outcome": outcomes[r["game_order"]]} for r in read("results.csv")]
    average_round = sum(int(g["end_round"]) for g in games) / len(games)
    lines = [
        "# Dune statistics", "",
        f"{len(games)} games, up to game {games[-1]['game_order']}. Games end in round {average_round:.1f} on average. "
        "Win rate counts solo and alliance wins and leaves out ties.", "",
        "## Outcomes", "", *count_table("Outcome", Counter(outcomes.values())), "",
        "## Players", "", *record_table(rows, "player"), "",
        "## Factions", "", *record_table(rows, "faction"), "",
        "## Player pairs that won together", "", *count_table("Players", winning_pairs(rows, "player")), "",
        "## Faction pairs that won together", "", *count_table("Factions", winning_pairs(rows, "faction")), "",
        "## Factions by player", "", "Wins/games with each faction.", "", *factions_by_player(rows),
    ]
    (Path(__file__).parent / "stats.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("Saved dune/stats.md")
