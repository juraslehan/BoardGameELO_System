"""Predict a planned Dune game from the Elo. Run: py dune/predict.py "Stef:Atreides, Ari:Emperor, ..."

Without a line-up it only shows how well the Elo has predicted past games.
"""
import math
import sys

from check import FACTIONS
from elo import SETTINGS, expected_shares, replay


def prediction_error(history, share):
    """Return the average log loss of the winners' shares; lower is better."""
    return sum(-math.log(share(h, w)) / len(h["winners"]) for h in history for w in h["winners"]) / len(history)


if __name__ == "__main__":
    records, history = replay(**SETTINGS)
    if len(sys.argv) > 1:
        lineup = dict([part.strip() for part in pair.split(":")] for pair in sys.argv[1].split(","))
        unknown = set(lineup.values()) - FACTIONS
        if unknown:
            sys.exit(f"Unknown faction: {', '.join(unknown)}")
        shares, _ = expected_shares(lineup, records, SETTINGS["faction_scale"])
        print(f"Expected share of the win (equal odds: {1 / len(lineup):.0%})")
        for p in sorted(shares, key=lambda p: -shares[p]):
            elo = f"{records[0][p]:.0f}" if p in records[0] else "new"
            print(f"{p:10} {lineup[p]:14} Elo {elo:>4}  {shares[p]:4.0%}")
        print()
    print(f"Prediction error over {len(history)} past games, lower is better:")
    print(f"Elo        {prediction_error(history, lambda h, w: h['expected'][w]):.3f}")
    print(f"Equal odds {prediction_error(history, lambda h, w: 1 / len(h['expected'])):.3f}")
