# How to use this repo

You need Python and git. The scripts need no extra packages. Run all commands from the main folder of the repo. On Mac or Linux, use `python3` instead of `py`.

## Look something up
| Question | Dune | War of the Ring |
|---|---|---|
| Who is leading? | `dune/standings.md` | `wotr/standings.md` |
| Why did the ratings change? | `dune/updates.md` | `wotr/updates.md` |
| What happened in a game? | `dune/history.md` | `wotr/history.md` |
| Who wins most, and with what? | `dune/stats.md` | `wotr/stats.md` |
| How does the Elo work? | `dune/decisions.md` | `wotr/decisions.md` |
| What are the league rules? | `dune/league_rules.md` | |
| Who won past leagues? | `dune/league_history.md` | |

Do not edit `standings.md`, `history.md`, `updates.md` or `stats.md` by hand. The scripts write them.

## Add a game from the phone
Only Jura can do this, signed in to GitHub in the phone browser.

1. On the [website](https://juraslehan.github.io/BoardGameELO_System/), open the game, then the Games tab, and tap "Add result" at the top.
2. Tap "Run workflow", fill in the form and tap the green button. Tick "Only test, save nothing" to see the new ratings without saving them.
3. Open the new run at the top of the list. It shows the new ratings, or what was wrong. If something was wrong, nothing was saved.

The website updates a few minutes after a saved game. Before working on the computer again, run `git pull`.

- **New player:** choose "Other" and type the name. This works for one new player per game. Later, add the name to the player lists in `.github/workflows/record-dune.yml` or `record-wotr.yml`.
- **Mistake in a saved game:** correct it on the computer, see "Fix a mistake in an old game".

## Add a Dune game
1. Get the latest version: `git pull`
2. Add one row to the end of `dune/data/games.csv`:

   | Column | What to enter |
   |---|---|
   | `game_order` | the next number |
   | `is_league` | 1 for a league game, otherwise 0 |
   | `league` | the league number, empty for a non-league game |
   | `num_players` | number of players |
   | `end_round` | the round the game ended in, 1 to 10 |
   | `is_time_limit` | 1 if the game was stopped by the time limit, otherwise 0 |
   | `outcome` | `solo`, `alliance` or `tie` |
   | `win_type` | how the game was won: `strongholds`, `guild` or `fremen` (their special win when nobody else has won by the last round or the time limit), or `prediction` (Bene Gesserit). Empty for a tie or if unknown |

3. Add one row per player to the end of `dune/data/results.csv`: `game_order`, `player`, `faction`, and `won` (1 or 0). Both allies get 1 in an alliance win. Everyone gets 0 in a tie. Spell player names exactly as before, because a different spelling becomes a new player.
4. Check the data: `py dune/check.py`. Fix anything it reports until it says OK.
5. Preview the new standings: `py dune/elo.py`. This saves nothing.
6. Save them with a short reason: `py dune/elo.py "Game 15: what happened"`. Run this once per game, because every run adds an entry to `updates.md`.
7. Update the statistics: `py dune/stats.py`
8. Share it:

   ```
   git add dune
   git commit -m "Add Dune game 15"
   git push
   ```

Example, a 5-player league game won solo in round 6:

```
games.csv      15,1,1,5,6,0,solo,strongholds
results.csv    15,Stef,Atreides,1
               15,Ari,Emperor,0
               (one row for each other player)
```

## Add a War of the Ring game
1. Get the latest version: `git pull`
2. Add one row to the end of `wotr/data/games.csv`:

   | Column | What to enter |
   |---|---|
   | `game_order` | the next number |
   | `winning_team` | `Shadow` or `Free` |
   | `victory_condition` | `military_shadow` or `corruption` if Shadow won, `ring` or `military_free` if the Free Peoples won |
   | `exp_kings`, `exp_warriors`, `exp_erebor`, `exp_lords` | 1 for each expansion used, otherwise 0 |
   | `shadow_sauron`, `shadow_saruman`, `free_gondor`, `free_rohan` | the player in each role |
   | `individual_win` | the player who got the individual win, always from the winning team |
   | `rule_understanding_lvl` | how well the group understood the rules: the same as the last game, or one higher if you discovered a rule you had missed before. Recorded but not used |
   | `is_league_game` | 1 for a league game, otherwise 0 |
   | `shadow_vp`, `corruption`, `free_vp` | Shadow victory points, corruption and Free Peoples victory points at the end. Empty if unknown |
   | `mordor_step` | the step on the Mordor Track at the end, 0 to 5, or `none` if never on it. Empty if unknown |

   Spell player names exactly as before, because a different spelling becomes a new player.
3. Check the data: `py wotr/check.py`. Fix anything it reports until it says OK.
4. Preview the new standings: `py wotr/elo.py`. This saves nothing.
5. Save them with a short reason: `py wotr/elo.py "Game 9: what happened"`. Run this once per game, because every run adds an entry to `updates.md`.
6. Update the statistics: `py wotr/stats.py`
7. Share it:

   ```
   git add wotr
   git commit -m "Add War of the Ring game 9"
   git push
   ```

Example, game 8: the Free Peoples won with the ring, using Kings and Lords, and Dominik got the individual win as Gondor:

```
8,Free,ring,1,0,0,1,Konrad,Jura,Dominik,Stef,Dominik,2,0,,,,
```

## Predict a planned game
**Dune:** `py dune/predict.py "Stef:Atreides, Ari:Emperor, Jura:Fremen"`, with every player and their faction.

It prints each player's expected share of the win. The shares add up to 100%, and an alliance win is split between the two allies. The chance of being among the winners is therefore higher than the share. The script also shows how well the Elo has predicted past games compared with equal odds. So far it is no better, so treat the predictions as fun.

**War of the Ring:** `py wotr/predict.py "Stef:Sauron, Jura:Saruman, Konrad:Gondor, Dominik:Rohan"`, with one player for each of the four roles.

It prints each team's chance of winning. Swapping roles between two partners changes nothing. These predictions are also no better than equal odds so far.

## Fix a mistake in an old game
Correct the row in `dune/data/` or `wotr/data/`, then follow the steps for adding a game from the data check onwards, with a reason such as "Corrected the faction in game 12". All games are replayed, so later ratings update too.

## Change the Elo rules
The main settings are at the top of `dune/elo.py` and `wotr/elo.py`. Agree the change first and note it in that game's `decisions.md`. Then preview the standings, save them with a reason that explains the change to the players, and share it.

## Add a War of the Ring expansion
1. In `wotr/data/games.csv`, add a column such as `exp_newname` next to the other expansions, with 0 for every old game.
2. Add the column to `FLAGS` in `wotr/check.py` and the name to `EXPANSIONS` in `wotr/stats.py`.
3. If it adds a new way to win, add it to `VICTORIES` in `wotr/check.py`. The victory rarity rule in `wotr/elo.py` assumes two ways per team, so agree how to change it first.
4. Add it to the form in `.github/workflows/record-wotr.yml`, `EXPANSIONS` in `site/add_result.py`, the table in this guide, the example row, and the `record-wotr-game` and `rules-question` skills. Put its rules in `rules_full/wotr/`.
5. Run `py wotr/check.py` and `py wotr/stats.py`. The ratings should not change.

## Add a new board game
Every game gets its own folder and its own ratings. Start from the game that is most similar:

| The new game has | Start from | Example |
|---|---|---|
| Players against each other, each with a faction | `dune/` | Root |
| Two fixed sides | `wotr/` | War for Arrakis |

1. Copy the scripts and the layout of the data files. Leave out the results and `legacy/`.
2. Decide what to record for each game, then adapt `check.py` to it.
3. Agree the Elo rules and write them in the new `decisions.md`. Good to reuse: everyone starts at 1000, K = 32, non-league games count half, and records gain trust gradually. Rethink everything specific to the old game, such as Dune's round limit and alliances, or the individual win in War of the Ring.
4. Adapt `elo.py`, then `stats.py` and `predict.py`.
5. Add a recording skill, the rulebooks, and the game's section in this guide and in `CLAUDE.md`.
