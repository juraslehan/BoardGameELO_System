---
name: record-wotr-game
description: Record a finished War of the Ring board game in this repo and update the Elo standings, history, update log and statistics. Use when Jura reports a War of the Ring result, or asks to add, log or correct a War of the Ring game.
---

# Record a War of the Ring game

## 1. Collect the details
**Game 9 reminder:** remind Jura that the closeness columns still have to be added (point 5 of the Elo review in `PROGRESS.md`). Ask for the four numbers, add the columns with this game, then replace this reminder with the four numbers in the list below.

Take what Jura already said and ask for everything missing in one message. Never guess.
- Who played Sauron, Saruman, Gondor and Rohan
- Which team won, and how: military or corruption for Shadow, ring or military for the Free Peoples
- Who got the individual win
- Which expansions were used: Kings, Warriors, Erebor, Lords, or none
- League game or not
- Whether they discovered a rule they had missed before. If so, `rule_understanding_lvl` is one higher than in the last game, otherwise the same

Match names to the players already in `wotr/data/games.csv`. If a name is new, ask whether it is a new player or another spelling. The repo is public, so use the short name only.

## 2. Add the data
- Add one row to `wotr/data/games.csv` with the next `game_order`. Column meanings are in `HOW_TO_USE.md`.
- To correct an old game, edit its row instead.
- Run `py wotr/check.py` and fix any problem before going on. If the fix needs a fact, ask.

## 3. Update the results
1. `py wotr/elo.py "reason"`, once only, because every run adds a log entry. Write the reason for the players: game number, which team won and how, who got the individual win, or what was corrected.
2. `py wotr/stats.py`

## 4. Report
Show the four players with their rating change and new place, taken from the top entry of `wotr/updates.md`. Add one line on the biggest change. If this was game 24, remind Jura that the side and expansion effects are due for a test. Do not commit unless Jura asks.
