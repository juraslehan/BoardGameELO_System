---
name: record-dune-game
description: Record a finished Dune board game in this repo and update the Elo standings, history, update log and statistics. Use when Jura reports a Dune result, or asks to add, log or correct a Dune game.
---

# Record a Dune game

## 1. Collect the details
Run `git pull` first, because games can also be added from the phone.

Take what Jura already said and ask for everything missing in one message. Never guess.
- League game or not, and the league number
- Every player and their faction
- The round it ended in, and whether the time limit ended it
- Solo win, alliance win or tie, and who won
- How it was won: strongholds, Guild special, Fremen special or Bene Gesserit prediction

Match names to the players already in `dune/data/results.csv`. If a name is new, ask whether it is a new player or another spelling. The repo is public, so use the short name only.

## 2. Add the data
- Add one row to `dune/data/games.csv` with the next `game_order`, and one row per player to `dune/data/results.csv`. Column meanings are in `HOW_TO_USE.md`.
- To correct an old game, edit its rows instead.
- Run `py dune/check.py` and fix any problem before going on. If the fix needs a fact, ask.

## 3. Update the results
1. `py dune/elo.py "reason"`, once only, because every run adds a log entry. Write the reason for the players: game number, who won, how and in which round, or what was corrected.
2. `py dune/stats.py`

## 4. Report
Show the players in this game with their rating change and new place, taken from the top entry of `dune/updates.md`. Add one line on the biggest change. Do not commit unless Jura asks.
