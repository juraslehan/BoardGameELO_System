"""
Dune Elo + simple outcome predictor.

Usage (put this file next to the CSV, or pass --csv):
    python dune_elo.py                       # replay all games, print standings
    python dune_elo.py --game 13             # also print per-player breakdown of one game
    python dune_elo.py --anchor anchor.json  # start game ANCHOR_GAME from saved ratings (JSON {"Stef":1154,...})
    python dune_elo.py --predict "Jura:Tleilaxu,Dominik:Spacing Guild,Stef:Ixian,Guza:Fremen,Konrad:Atreides,Filip:Emperor"

Add new games by appending rows to the CSV (one row per player per game, same columns).
Games are replayed in game_order, EXCEPT game_order 0 (the non-league game) is replayed first.
Elo is dynamic: re-running on the longer CSV updates everything.

Rules implemented (from the project notes):
  - everyone starts at 1000, K = 64
  - league game weight 1.0, non-league 0.5
  - alliance win = 2/3 of a solo win; losing to an alliance win costs 2/3 of losing to a solo win
  - ties: no rating change
  - 6-player win worth 6/5 of a 5-player win (factor n/5)
  - earlier end_round => bigger win bonus AND bigger loss (non-time-limit games)
  - time-limit games: losing cost multiplied by end_round/10, no speed bonus
  - winning at a stronger table (higher average rating) is worth more
  - alliance win worth less when the partner (player and faction) is stronger
  - expectation uses credibility-shrunk player rating, weight = games/(games+6)
  - faction strength from its (smoothed) win record, also credibility weighted
NOTE: this is a rebuild from the written rules. WIN_SCALE, LOSS_SCALE, FACTION_SCALE and
SPEED_BONUS were fitted (random search) so that replaying games 0-12 reproduces the saved
13-game standings within ~5 Elo RMSE (max error ~10).
That fit was done BEFORE the speed factor was also applied to losses; not re-fitted since. K, CRED, league weight and the 2/3
alliance ratio are fixed by the rules, not fitted. Re-fit if the standings are ever revised.
"""
import argparse, json, math
import numpy as np
import pandas as pd

PARAMS = dict(
    K=64, CRED=6, BASE=1000.0,
    NONLEAGUE_W=0.5, ALLIANCE_RATIO=2 / 3,
    SPEED_BONUS=0.796,      # speed factor (wins and losses) = 1 + SPEED_BONUS*(10-end_round)/10
    TABLE_SCALE=1000.0,   # table factor = 1 + (table_avg-1000)/TABLE_SCALE
    PARTNER_SCALE=400.0,  # partner factor = 1 - 0.5*(partner+partner_faction_elo-self)/PARTNER_SCALE
    FACTION_SCALE=0.704,   # share of faction log-odds converted to Elo points
    WIN_SCALE=0.728,        # extra multiplier on all rating gains (fit knob)
    LOSS_SCALE=1.116,       # extra multiplier on all rating losses (fit knob)
)


def load(csv):
    df = pd.read_csv(csv)
    for c in ("is_tie", "is_alliance_win"):
        df[c] = df[c].astype(str).str.upper() == "TRUE"
    return df


def replay(df, upto=None, anchor=None, anchor_game=None, P=PARAMS):
    R, G, Fw, Fn, log = {}, {}, {}, {}, []
    for g in sorted(df.game_order.unique()):
        if upto is not None and g > upto:
            break
        d = df[df.game_order == g]
        n = len(d)
        er = d.end_round.iloc[0]
        tie = bool(d.is_tie.iloc[0])
        ally = bool(d.is_alliance_win.iloc[0])
        league = d.is_league.iloc[0]
        tl = d.is_time_limit.iloc[0]
        for p in d.player:
            R.setdefault(p, P["BASE"]); G.setdefault(p, 0.0)
        for f in d.faction:
            Fw.setdefault(f, 0); Fn.setdefault(f, 0)
        if anchor and g == anchor_game:
            R.update({k: float(v) for k, v in anchor.items()})
            for p in d.player: R.setdefault(p, P["BASE"])

        eff, fac = {}, {}
        for _, r in d.iterrows():
            cr = G[r.player] / (G[r.player] + P["CRED"])
            if Fn[r.faction] > 0:
                fs = (Fw[r.faction] + 1) / (Fn[r.faction] + n / 2)
                fe = 400 * math.log10(max(fs, 1e-3) * n) * P["FACTION_SCALE"]
                fe *= Fn[r.faction] / (Fn[r.faction] + P["CRED"])
            else:
                fe = 0.0
            fac[r.player] = fe
            eff[r.player] = P["BASE"] + cr * (R[r.player] - P["BASE"]) + fe
        tot = sum(10 ** (e / 400) for e in eff.values())
        E = {p: 10 ** (eff[p] / 400) / tot for p in eff}

        w = 1.0 if league else P["NONLEAGUE_W"]
        winners = d[d.won == 1].player.tolist()
        tab = float(np.mean([R[p] for p in d.player]))
        delta = {p: 0.0 for p in d.player}
        if not tie:
            m = P["ALLIANCE_RATIO"] if ally else 1.0
            size = n / 5
            speed = 1.0 if tl else 1 + P["SPEED_BONUS"] * (10 - er) / 10
            tlm = er / 10 if tl else 1.0
            tabf = 1 + (tab - P["BASE"]) / P["TABLE_SCALE"]
            for _, r in d.iterrows():
                p = r.player
                if r.won == 1:
                    dl = P["WIN_SCALE"] * P["K"] * w * m * size * speed * (1 - E[p]) * tabf
                    if ally and len(winners) == 2:
                        partner = [x for x in winners if x != p][0]
                        dl *= 1 - 0.5 * (R[partner] + fac[partner] - R[p]) / P["PARTNER_SCALE"]
                    delta[p] = dl
                else:
                    delta[p] = -P["LOSS_SCALE"] * P["K"] * w * m * tlm * speed * E[p]
        before = dict(R)
        for _, r in d.iterrows():
            p = r.player
            R[p] += delta[p]
            G[p] += w
            Fn[r.faction] += 1
            Fw[r.faction] += int(r.won == 1)
        log.append(dict(game=g, before=before, E=E, delta=delta,
                        after={p: R[p] for p in d.player}, table_avg=tab))
    return R, log, dict(G=G, Fw=Fw, Fn=Fn)


def predict(df, lineup, shrink=4):
    """lineup: list of (player, faction). Returns win-share per player (sums to 1)."""
    tr = df[df.game_order.isin(df.game_order.unique())]
    pc, pg, fc, fg = {}, {}, {}, {}
    for _, gd in tr.groupby("game_order"):
        nw = gd.won.sum()
        for _, r in gd.iterrows():
            credit = 1 / nw if nw > 0 and r.won else 0
            pg[r.player] = pg.get(r.player, 0) + 1; pc[r.player] = pc.get(r.player, 0) + credit
            fg[r.faction] = fg.get(r.faction, 0) + 1; fc[r.faction] = fc.get(r.faction, 0) + credit
    base = sum(pc.values()) / sum(pg.values())
    sc = {}
    for p, f in lineup:
        ps = (pc.get(p, 0) + base * shrink) / (pg.get(p, 0) + shrink)
        fs = (fc.get(f, 0) + base * shrink) / (fg.get(f, 0) + shrink)
        sc[p] = ps * fs / base
    t = sum(sc.values())
    gm = tr.drop_duplicates("game_order")
    nt = gm[~gm.is_tie]
    info = dict(p_alliance=float(nt.is_alliance_win.mean()),
                median_end_round_same_size=float(gm[gm.num_players_in_game == len(lineup)].end_round.median()))
    return {p: v / t for p, v in sc.items()}, info


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", default="dune_board_game_ml_dataset-v2.csv")
    ap.add_argument("--game", type=int)
    ap.add_argument("--anchor")
    ap.add_argument("--anchor-game", type=int)
    ap.add_argument("--predict")
    a = ap.parse_args()
    df = load(a.csv)
    anchor = json.load(open(a.anchor)) if a.anchor else None
    ag = a.anchor_game if a.anchor_game is not None else int(df.game_order.max())
    R, log, state = replay(df, anchor=anchor, anchor_game=ag)
    print("Standings:")
    for p, v in sorted(R.items(), key=lambda x: -x[1]):
        print(f"  {p:10s} {v:7.1f}   ({state['G'][p]:.1f} weighted games)")
    if a.game is not None:
        e = next(x for x in log if x["game"] == a.game)
        print(f"\nGame {a.game} (table avg before: {e['table_avg']:.0f})")
        for p in e["E"]:
            print(f"  {p:10s} before {e['before'][p]:7.1f}  exp.share {e['E'][p]:.3f}  "
                  f"delta {e['delta'][p]:+6.1f}  after {e['after'][p]:7.1f}")
    if a.predict:
        lineup = [tuple(x.split(":")) for x in a.predict.split(",")]
        shares, info = predict(df, lineup)
        print("\nPrediction (win share):", {k: round(v, 3) for k, v in sorted(shares.items(), key=lambda x: -x[1])})
        print("P(alliance | non-tie):", round(info["p_alliance"], 2),
              "| median end round for this table size:", info["median_end_round_same_size"])
