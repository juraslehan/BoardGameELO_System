"""Predict a planned War of the Ring game from the Elo.

py wotr/predict.py "Stef:Sauron, Jura:Saruman, Konrad:Gondor, Dominik:Rohan"

Without a line-up it only shows how well the Elo has predicted past games.
"""
import math
import sys

from check import TEAMS
from elo import replay, team_chances

ROLES = {role.split("_")[1].title(): team for team, roles in TEAMS.items() for role in roles}


if __name__ == "__main__":
    rating, played, history = replay()
    if len(sys.argv) > 1:
        lineup = dict([part.strip() for part in pair.split(":")] for pair in sys.argv[1].split(","))
        if sorted(lineup.values()) != sorted(ROLES):
            sys.exit(f"Give four different players, one for each role: {', '.join(ROLES)}")
        teams = {team: [p for p, role in lineup.items() if ROLES[role] == team] for team in TEAMS}
        chances, _ = team_chances(teams, rating, played)
        for team, pair in teams.items():
            names = " + ".join(f"{p} ({rating[p]:.0f})" if p in rating else f"{p} (new)" for p in pair)
            print(f"{team:7} {chances[team]:4.0%}  {names}")
        print()
    error = sum(-math.log(h["expected"][h["game"]["winning_team"]]) for h in history) / len(history)
    print(f"Prediction error over {len(history)} past games, lower is better:")
    print(f"Elo        {error:.3f}")
    print(f"Equal odds {math.log(2):.3f}")
