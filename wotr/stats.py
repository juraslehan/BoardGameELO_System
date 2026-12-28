"""Write the War of the Ring statistics to stats.md. Run: py wotr/stats.py"""
from collections import Counter
from pathlib import Path

from check import TEAMS, VICTORIES, read

EXPANSIONS = ("kings", "warriors", "erebor", "lords")


def player_rows(games):
    """Return one row per player per game."""
    return [{"player": g[role], "role": role.split("_")[1].title(), "team": team,
             "won": team == g["winning_team"], "individual": g[role] == g["individual_win"]}
            for g in games for team, roles in TEAMS.items() for role in roles]


def table(headers, rows):
    """Return a table from its headers and rows."""
    return ["| " + " | ".join(headers) + " |", "|" + "---|" * len(headers)] + [
        "| " + " | ".join(map(str, row)) + " |" for row in rows]


def record(rows):
    """Return wins/games for these rows."""
    return f"{sum(r['won'] for r in rows)}/{len(rows)}"


def record_table(rows, column):
    """Return a table of wins, win rate and individual wins for each player or role."""
    lines = []
    for name in sorted({r[column] for r in rows}):
        own = [r for r in rows if r[column] == name]
        wins = sum(r["won"] for r in own)
        lines.append((name, len(own), wins, f"{wins / len(own):.0%}", sum(r["individual"] for r in own)))
    lines.sort(key=lambda line: (-line[2] / line[1], -line[4]))
    return table((column.capitalize(), "Games", "Wins", "Win rate", "Individual wins"), lines)


def player_role_table(rows):
    """Return a table of wins/games for each player with each team and role."""
    roles = [role.split("_")[1].title() for pair in TEAMS.values() for role in pair]
    lines = []
    for player in sorted({r["player"] for r in rows}):
        own = [r for r in rows if r["player"] == player]
        lines.append([player] + [record([r for r in own if r["team"] == team]) for team in TEAMS]
                     + [record([r for r in own if r["role"] == role]) for role in roles])
    return table(["Player", *TEAMS, *roles], lines)


def partner_table(games):
    """Return a table of games and wins for each pair of partners."""
    played, won = Counter(), Counter()
    for g in games:
        for team, roles in TEAMS.items():
            pair = " + ".join(sorted(g[role] for role in roles))
            played[pair] += 1
            won[pair] += team == g["winning_team"]
    return table(("Partners", "Games", "Wins"),
                 [(pair, played[pair], won[pair]) for pair in sorted(played, key=lambda p: (-won[p], played[p], p))])


def expansion_table(games):
    """Return a table of Free Peoples wins/games with and without each expansion."""
    lines = []
    for name in EXPANSIONS:
        results = {flag: [g["winning_team"] == "Free" for g in games if g[f"exp_{name}"] == flag] for flag in "10"}
        lines.append([name.capitalize()] + [f"{sum(r)}/{len(r)}" for r in results.values()])
    return table(("Expansion", "Free wins with it", "Free wins without it"), lines)


if __name__ == "__main__":
    games = read()
    rows = player_rows(games)
    victories = Counter(g["victory_condition"] for g in games)
    lineups = {tuple(g[role] for roles in TEAMS.values() for role in roles) for g in games}
    lines = [
        "# War of the Ring statistics", "",
        f"{len(games)} games, with {len(lineups)} different line-ups of players and roles. "
        "Where two numbers are shown, they are wins/games.", "",
        "## Victories", "", *table(("Team", "Victory", "Times"), [
            (team, victory, victories[victory]) for team, types in VICTORIES.items() for victory in types]), "",
        "## Players", "", *record_table(rows, "player"), "",
        "## Roles", "", *record_table(rows, "role"), "",
        "## Players by team and role", "", *player_role_table(rows), "",
        "## Partners", "", *partner_table(games), "",
        "## Expansions", "", *expansion_table(games),
    ]
    (Path(__file__).parent / "stats.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("Saved wotr/stats.md")
