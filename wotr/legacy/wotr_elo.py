"""
War of the Ring Elo (separate from the Dune Elo) + next-game win-probability predictor.

Usage (put this file next to the CSV, or pass --csv):
    python wotr_elo.py                          # replay all games, print standings + progression
    python wotr_elo.py --game 4                 # also print the full breakdown of one game
    python wotr_elo.py --export progression.csv # write one row per player per game
    python wotr_elo.py --predict "sauron=Konrad,saruman=Jura,gondor=Dominik,rohan=Stef" --exp kings,lords

Add new games by appending a row to the CSV (same columns). Games are replayed in game_order,
so re-running on the longer CSV updates everything (the Elo is dynamic).

Rules implemented (from the project notes):
  - 2 v 2 every game: Shadow (Sauron + Saruman) vs Free Peoples (Gondor + Rohan)
  - everyone starts at 1000, K = 64, league game weight 1.0, non-league 0.5
  - expectation = team vs team: team strength = mean of the two credibility-shrunk player ratings
    + side offset (Free vs Shadow record) + expansion offsets
  - credibility weight = games / (games + 6) for players, sides and expansions (no hard thresholds)
  - victory rarity: a win by a rarer victory condition (within the winning team) is worth more,
    and the same multiplier takes more from the losers
  - individual win: +25% of a win, scaled by how rare that subfaction's individual win is
    (rare, e.g. Gondor, counts more; common, e.g. Rohan, counts less); the two losers share
    the same bonus as extra loss
  - partner effect: the partner's share of team strength explains part of the result:
    win credit x 2(1 - share), loss cost x 2 * share (weaker partner -> win worth more, loss costs less)
  - ties: none in this dataset; rule_understanding_lvl is ignored for now
All parameters here are priors (borrowed from the Dune fit or set by the rules), NOT fitted:
7 games are too few to fit anything. Re-fit after game 12 / 24.
"""
import argparse
import math
import pandas as pd

PARAMS = dict(
    K=64, CRED=6, BASE=1000.0, NONLEAGUE_W=0.5,
    SIDE_SCALE=0.704,          # share of side log-odds converted to Elo (Dune's fitted faction scale)
    EXP_SCALE=0.704,           # same for expansion effects
    CRED_EXP=6,                # expansion credibility: m / (m + 6), m = min(games with, games without)
    INDIVIDUAL_BONUS=0.25,     # 4 individual wins = 1 win
    RARITY_CAP=3.0, RARITY_FLOOR=0.25,
)

ROLE_COL = {"sauron": "shadow_sauron", "saruman": "shadow_saruman",
            "gondor": "free_gondor", "rohan": "free_rohan"}
TEAM_ROLES = {"Shadow": ["sauron", "saruman"], "Free": ["gondor", "rohan"]}
ROLE_TEAM = {r: t for t, rs in TEAM_ROLES.items() for r in rs}
VC_TYPES = {"Shadow": ["military_shadow", "corruption"], "Free": ["ring", "military_free"]}
EXPS = ["kings", "warriors", "erebor", "lords"]


def odds(p):
    return p / (1 - p)


def lg(o):
    return 400 * math.log10(o)


def new_state():
    return dict(
        R={}, G={}, side=[0, 0],  # [free wins, games]
        exp={e: dict(nw=0, fw_w=0, no=0, fw_o=0) for e in EXPS},
        vc={t: {v: 0 for v in VC_TYPES[t]} for t in VC_TYPES},
        twins={"Shadow": 0, "Free": 0},
        ind={t: {r: 0 for r in TEAM_ROLES[t]} for t in TEAM_ROLES},
        ind_tot={"Shadow": 0, "Free": 0},
    )


def rarity(count, total, ntypes, P):
    """Smoothed share p = (count+1)/(total+ntypes); multiplier = (1/ntypes)/p, clipped."""
    p = (count + 1) / (total + ntypes)
    return min(P["RARITY_CAP"], max(P["RARITY_FLOOR"], (1 / ntypes) / p)), p


def eff_rating(S, p, P):
    G = S["G"].get(p, 0.0)
    cr = G / (G + P["CRED"])
    return P["BASE"] + cr * (S["R"].get(p, P["BASE"]) - P["BASE"])


def side_offset(S, P):
    fw, n = S["side"]
    return lg(odds((fw + 1) / (n + 2))) * P["SIDE_SCALE"] * n / (n + P["CRED"])


def exp_offset(S, flags, P):
    tot, parts = 0.0, {}
    for e in EXPS:
        s = S["exp"][e]
        m = min(s["nw"], s["no"])
        pw = (s["fw_w"] + 1) / (s["nw"] + 2)
        po = (s["fw_o"] + 1) / (s["no"] + 2)
        d = lg(odds(pw) / odds(po)) * P["EXP_SCALE"] * m / (m + P["CRED_EXP"])
        parts[e] = d / 2 if flags[e] else -d / 2
        tot += parts[e]
    return tot, parts


def expected_free(S, teams, flags, P):
    eff = {p: eff_rating(S, p, P) for t in teams.values() for p in t}
    T = {t: sum(eff[p] for p in ps) / 2 for t, ps in teams.items()}
    so = side_offset(S, P)
    eo, _ = exp_offset(S, flags, P)
    diff = T["Free"] - T["Shadow"] + so + eo
    return 1 / (1 + 10 ** (-diff / 400)), eff, so, eo


def replay(df, upto=None, P=PARAMS):
    S, log = new_state(), []
    for _, row in df.sort_values("game_order").iterrows():
        g = int(row.game_order)
        if upto is not None and g > upto:
            break
        teams = {t: [row[ROLE_COL[r]] for r in rs] for t, rs in TEAM_ROLES.items()}
        roles = {row[ROLE_COL[r]]: r for r in ROLE_COL}
        for p in roles:
            S["R"].setdefault(p, P["BASE"])
            S["G"].setdefault(p, 0.0)
        flags = {e: bool(row[f"exp_{e}"]) for e in EXPS}
        winner = row.winning_team
        loser = "Shadow" if winner == "Free" else "Free"
        league = int(row.is_league_game)
        w = 1.0 if league else P["NONLEAGUE_W"]

        E_free, eff, so, eo = expected_free(S, teams, flags, P)
        E_team = {"Free": E_free, "Shadow": 1 - E_free}

        vc = row.victory_condition
        if vc in S["vc"][winner]:
            vc_m, vc_p = rarity(S["vc"][winner][vc], S["twins"][winner], 2, P)
        else:
            vc_m, vc_p = 1.0, float("nan")

        ind_player = row.individual_win if isinstance(row.individual_win, str) else None
        ind_role = roles.get(ind_player)
        if ind_role is not None:
            ind_team = ROLE_TEAM[ind_role]
            ind_m, ind_p = rarity(S["ind"][ind_team][ind_role], S["ind_tot"][ind_team], 2, P)
        else:
            ind_m, ind_p = 1.0, float("nan")

        delta, partner_m = {}, {}
        for t, ps in teams.items():
            for p in ps:
                q = [x for x in ps if x != p][0]
                a, b = 10 ** (eff[p] / 400), 10 ** (eff[q] / 400)
                share = b / (a + b)  # partner's share of team strength
                if t == winner:
                    pm = 2 * (1 - share)
                    bonus = P["INDIVIDUAL_BONUS"] * ind_m if p == ind_player else 0.0
                    delta[p] = P["K"] * w * (1 - E_team[t]) * pm * vc_m * (1 + bonus)
                else:
                    pm = 2 * share
                    shared = 0.5 * P["INDIVIDUAL_BONUS"] * ind_m if ind_role is not None else 0.0
                    delta[p] = -P["K"] * w * E_team[t] * pm * vc_m * (1 + shared)
                partner_m[p] = pm

        before = dict(S["R"])
        for p, d in delta.items():
            S["R"][p] += d
            S["G"][p] += w
        # update point-in-time statistics AFTER the game
        S["side"][0] += int(winner == "Free")
        S["side"][1] += 1
        for e in EXPS:
            k = "nw" if flags[e] else "no"
            S["exp"][e][k] += 1
            S["exp"][e]["fw_w" if flags[e] else "fw_o"] += int(winner == "Free")
        if vc in S["vc"][winner]:
            S["vc"][winner][vc] += 1
        S["twins"][winner] += 1
        if ind_role is not None:
            S["ind"][ind_team][ind_role] += 1
            S["ind_tot"][ind_team] += 1

        log.append(dict(game=g, teams=teams, roles=roles, winner=winner, vc=vc, flags=flags,
                        E_free=E_free, side_off=so, exp_off=eo, vc_m=vc_m, vc_p=vc_p,
                        ind_player=ind_player, ind_role=ind_role, ind_m=ind_m, ind_p=ind_p,
                        partner_m=partner_m, before=before, delta=delta,
                        after={p: S["R"][p] for p in delta}))
    return S["R"], log, S


def predict(S, teams, exps, P=PARAMS):
    flags = {e: e in exps for e in EXPS}
    for ps in teams.values():
        for p in ps:
            S["R"].setdefault(p, P["BASE"])
            S["G"].setdefault(p, 0.0)
    E_free, *_ = expected_free(S, teams, flags, P)
    return E_free


def export(log, path):
    rows = []
    for e in log:
        for t, ps in e["teams"].items():
            for p in ps:
                rows.append(dict(game=e["game"], player=p, team=t, role=e["roles"][p],
                                 won=int(t == e["winner"]), victory=e["vc"],
                                 team_exp_win=(e["E_free"] if t == "Free" else 1 - e["E_free"]),
                                 rating_before=e["before"][p], delta=e["delta"][p],
                                 rating_after=e["after"][p]))
    pd.DataFrame(rows).round(2).to_csv(path, index=False)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", default="War_of_the_Ring_ML_Dataset_2.csv")
    ap.add_argument("--game", type=int)
    ap.add_argument("--export")
    ap.add_argument("--predict")
    ap.add_argument("--exp", default="")
    a = ap.parse_args()
    df = pd.read_csv(a.csv)
    R, log, S = replay(df)

    print("Standings:")
    for p, v in sorted(R.items(), key=lambda x: -x[1]):
        print(f"  {p:9s} {v:7.1f}   ({S['G'][p]:.1f} weighted games)")

    players = sorted(R, key=lambda x: -R[x])
    print("\nProgression (rating after game, change in brackets):")
    print("  game " + "".join(f"{p:>16s}" for p in players))
    print("  0    " + "".join(f"{1000.0:16.1f}" for _ in players))
    for e in log:
        print(f"  {e['game']:<4d} " + "".join(
            f"{e['after'][p]:9.1f} ({e['delta'][p]:+5.1f})" for p in players))

    if a.game is not None:
        e = next(x for x in log if x["game"] == a.game)
        print(f"\nGame {e['game']}: {e['winner']} won by {e['vc']}, "
              f"exp. P(Free) {e['E_free']:.3f} (side {e['side_off']:+.1f}, expansions {e['exp_off']:+.1f})")
        print(f"  victory multiplier x{e['vc_m']:.2f} (smoothed share {e['vc_p']:.2f}); "
              f"individual: {e['ind_player']} as {e['ind_role']}, rarity x{e['ind_m']:.2f}")
        for p, d in e["delta"].items():
            print(f"  {p:9s} {e['roles'][p]:8s} before {e['before'][p]:7.1f}  partner x{e['partner_m'][p]:.2f}  "
                  f"delta {d:+6.1f}  after {e['after'][p]:7.1f}")

    if a.export:
        export(log, a.export)

    if a.predict:
        roles = dict(x.split("=") for x in a.predict.split(","))
        teams = {t: [roles[r] for r in rs] for t, rs in TEAM_ROLES.items()}
        exps = {x for x in a.exp.split(",") if x}
        pf = predict(S, teams, exps)
        print(f"\nPrediction: P(Free wins) = {pf:.3f}, P(Shadow wins) = {1 - pf:.3f}")
