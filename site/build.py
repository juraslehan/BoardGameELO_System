"""Build the website from the data into site/dist/index.html. Run: py site/build.py"""
import json
import sys
from pathlib import Path

SITE = Path(__file__).parent
ROOT = SITE.parent
WIN_TYPES = {"strongholds": "by strongholds", "guild": "Spacing Guild special win",
             "fremen": "Fremen special win", "prediction": "Bene Gesserit prediction"}
VICTORIES = {"military_shadow": "Military (Shadow)", "corruption": "Corruption",
             "ring": "Ring destroyed", "military_free": "Military (Free Peoples)"}


def load(folder):
    """Return a game's check and elo modules."""
    for name in ("check", "elo"):
        sys.modules.pop(name, None)
    sys.path.insert(0, str(ROOT / folder))
    import check
    import elo
    sys.path.pop(0)
    return check, elo


def shared(folder, ratings, elo):
    """Return the parts of the page data that are the same for both games."""
    files = ["check.py", "elo.py", *(f"data/{f.name}" for f in (ROOT / folder / "data").glob("*.csv"))]
    return {
        "standings": [[p, round(ratings[p])] for p in elo.by_rating(ratings)],
        "stats": (ROOT / folder / "stats.md").read_text(encoding="utf-8"),
        "updates": (ROOT / folder / "updates.md").read_text(encoding="utf-8"),
        "files": {f: (ROOT / folder / f).read_text(encoding="utf-8") for f in files},
    }


def dune():
    """Return the page data for Dune."""
    check, elo = load("dune")
    (ratings, *_), history = elo.replay(**elo.SETTINGS)
    entries = {h["game"]: h for h in history}
    results = check.read("results.csv")
    games = []
    for g in check.read("games.csv"):
        h = entries.get(g["game_order"])
        details = [WIN_TYPES.get(g["win_type"]), f"round {g['end_round']}",
                   "time limit" if g["is_time_limit"] == "1" else None,
                   f"league {g['league']}" if g["is_league"] == "1" else "non-league"]
        rows = [{"player": r["player"], "role": r["faction"], "won": r["won"] == "1"}
                for r in results if r["game_order"] == g["game_order"]]
        if h:
            for r in rows:
                r.update({key: h[key][r["player"]] for key in ("expected", "change", "after")})
        games.append({"game": int(g["game_order"]), "title": "Tie" if g["outcome"] == "tie" else f"{g['outcome'].title()} win",
                      "details": ", ".join(filter(None, details)), "rows": rows})
    return {**shared("dune", ratings, elo), "games": games, "roles": sorted(check.FACTIONS)}


def wotr():
    """Return the page data for War of the Ring."""
    check, elo = load("wotr")
    ratings, _, history = elo.replay()
    games = []
    for h in history:
        g = h["game"]
        details = [VICTORIES[g["victory_condition"]],
                   *(name[4:].title() for name in g if name.startswith("exp_") and g[name] == "1"),
                   "league" if g["is_league_game"] == "1" else "non-league"]
        rows = [{"player": g[role], "role": role.split("_")[1].title(), "won": team == g["winning_team"],
                 "individual": g[role] == g["individual_win"], "expected": h["expected"][team],
                 "change": h["change"][g[role]], "after": h["after"][g[role]]}
                for team, roles in check.TEAMS.items() for role in roles]
        games.append({"game": int(g["game_order"]), "details": ", ".join(details), "rows": rows,
                      "title": {"Shadow": "Shadow won", "Free": "Free Peoples won"}[g["winning_team"]]})
    data = {**shared("wotr", ratings, elo), "games": games,
            "roles": [role.split("_")[1].title() for roles in check.TEAMS.values() for role in roles]}
    for raw, label in VICTORIES.items():
        data["stats"] = data["stats"].replace(f"| {raw} |", f"| {label} |")
    return data


if __name__ == "__main__":
    data = json.dumps({"dune": dune(), "wotr": wotr()}, ensure_ascii=False).replace("</", "<\\/")
    page = (SITE / "page.html").read_text(encoding="utf-8").replace("PAGE_DATA", data)
    (SITE / "dist").mkdir(exist_ok=True)
    (SITE / "dist" / "index.html").write_text(page, encoding="utf-8")
    print("Saved site/dist/index.html")
