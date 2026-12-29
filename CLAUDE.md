# BoardGameELO_System

Tracks results, Elo and statistics for two board games with separate ratings: Dune (`dune/`) and War of the Ring (`wotr/`). Jura reports results; Claude records them and reports standings.

## Working rules
- Work step by step. `PROGRESS.md` holds the order of work; read it when asked what is next, and update it when a step is finished.
- Agree Elo rule changes with Jura before editing code, and record the decision in that game's `decisions.md`.
- Edit data only in `data/`. Never invent missing game details; ask.
- Run `py dune/check.py` or `py wotr/check.py` after every data change in that game.
- After a new game or an Elo rule change, run `py dune/elo.py "reason"` or `py wotr/elo.py "reason"`. The reason goes into that game's `updates.md` for the players, so say plainly what changed and why.
- Commit when Jura asks. Push only when Jura asks.
- The repo is public: use only the player names already in the data, and no emails or private links.

## Token budget
This is a private side project on a company subscription, so keep usage low.
- Let scripts calculate. Never work out Elo or statistics by hand from the CSVs.
- Read only the files the task needs. Print summaries, not whole datasets.
- Never open the files in `rules_full/` whole (about 480 KB). Use `rules.md` first, then grep for the specific rule.
- Do not read `legacy/` unless comparing with the old Elo.
- No subagents, workflows, web searches or connectors unless Jura asks. Exception: a rules question that the rulebooks do not settle may be searched online (`rules-question` skill).
- Keep replies short.
- Keep project knowledge in this repo, not in Claude memory.

## Dune data
- `dune/data/games.csv`: one row per game. `game_order` is the timeline and starts at 0; new games take the next number. `is_league` feeds the Elo; `league` is the league number, blank for non-league games. `outcome` is `solo`, `alliance` or `tie`. `win_type` is `strongholds`, `guild`, `fremen` or `prediction`, blank for a tie or if unknown.
- `dune/data/results.csv`: one row per player per game.

## War of the Ring data
- `wotr/data/games.csv`: one row per game, always the same four roles.
