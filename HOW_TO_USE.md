# How to use this repo

You need Python and git. The scripts need no extra packages. Run all commands from the main folder of the repo. On Mac or Linux, use `python3` instead of `py`.

## Look something up
| Question | Where |
|---|---|
| Who is leading? | `dune/standings.md` |
| Why did the ratings change? | `dune/updates.md` |
| What happened in a game? | `dune/history.md` |
| Who wins most, and with which factions? | `dune/stats.md` |
| How does the Elo work? | `dune/decisions.md` |

Do not edit `standings.md`, `history.md`, `updates.md` or `stats.md` for Dune by hand. The scripts write them.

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
games.csv      15,1,1,5,6,0,solo
results.csv    15,Stef,Atreides,1
               15,Ari,Emperor,0
               (one row for each other player)
```

## Predict a planned game
`py dune/predict.py "Stef:Atreides, Ari:Emperor, Jura:Fremen"`, with every player and their faction.

It prints each player's expected share of the win. The shares add up to 100%, and an alliance win is split between the two allies. The chance of being among the winners is therefore higher than the share. The script also shows how well the Elo has predicted past games compared with equal odds. So far it is no better, so treat the predictions as fun.

## Fix a mistake in an old game
Correct the row in `dune/data/`, then do steps 4 to 8 with a reason such as "Corrected the faction in game 12". All games are replayed, so later ratings update too.

## Change the Elo rules
The four main settings are in `SETTINGS` at the top of `dune/elo.py`. Agree the change first, note it in `dune/decisions.md`, then do steps 5, 6 and 8 with a reason that explains it to the players.

## War of the Ring
Not covered yet. Its standings still use the old rules.
