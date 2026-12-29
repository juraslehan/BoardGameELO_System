# Progress

**Now:** all steps finished. Dune is complete up to game 14, War of the Ring up to game 8. The Dune league rules for league 2 are agreed (`dune/league_rules.md`). **Next:** record new games. The league standings and awards wait until league 2 starts.

After game 24 in each game, review the Elo settings: K in both, the open points in `dune/decisions.md`, and the side and expansion effects in War of the Ring.

Still to add: the official Fate of Erebor rules sheet from the game box, typed up from photos into `rules_full/wotr/`. Then update the `rules-question` skill, which uses an unofficial summary for now.

## Elo review todos (28 December 2026)
All points are decided; only adding the columns of point 5 remains, when game 9 is recorded.

The review found the calculations in both games correct. It covered Dune up to game 14 and War of the Ring up to game 8, so refresh the numbers if there are newer games.

- [x] **1. Both games: make the Elo work with few games.** Decided 29 December 2026: Dune keeps K = 32, War of the Ring goes from 32 to 64. Both games are reviewed after game 24, which may be a year or more away, so do not wait for that to settle open questions.
- [x] **2. Dune: alliance games created points.** Decided 29 December 2026: no gain. The points in each game now add up to zero. War of the Ring is left as it is, because its total has moved by only 1 point in 8 games.
- [x] **3. Dune: partner effect.** Decided 29 December 2026: it now uses trust-adjusted ratings, like the expected results. The stronger ally still gains more.
- [x] **4. Dune: record how each game was won.** Decided 29 December 2026: added as `win_type`, not used in the Elo. Games 4 and 14 were Guild special wins, game 7 a Fremen special win, game 3 stays a tie, and the rest were won by strongholds.
- [ ] **5. War of the Ring: record how close each game was.** Decided 29 December 2026: from game 9, record Shadow victory points, corruption, Free victory points and the Mordor step (0 to 5, `none` if never on the Mordor Track). Not used in the Elo. Games 1 to 8 are unknown and stay blank. The columns are not added yet: remind Jura and add them when game 9 is recorded.
- [x] **6. War of the Ring: Free Peoples individual win.** Decided 29 December 2026: no change now. Rohan has 4 of the 5, which could be chance, and the rarity rule already softens it. After game 24, if Rohan still dominates, consider a smaller Free Peoples bonus, for example half.

Recommended to leave alone for now: speed bonus, faction scale, and the side and expansion effects. The Dune Elo does not yet predict better than equal odds (1.745 against 1.740, lower is better), so there is nothing to tune against.

## Order of work
- [x] **1. Foundation:** repo, split Dune data, data check, notes, War of the Ring folder
- [x] **2. Dune Elo:** decisions settled, `dune/elo.py`, old and new standings compared, generated `standings.md` and `history.md`, update log in `updates.md`
- [x] **3. Recording and statistics:** `record-dune-game` skill, `dune/stats.py`, which writes `dune/stats.md`
- [x] **4. Predictions:** `dune/predict.py` gives win shares from the Elo and compares it with equal odds
- [x] **5. Working without Claude:** `HOW_TO_USE.md` covers adding games of both kinds, updating the standings and statistics, and predictions
- [x] **6. War of the Ring:** rules agreed, the same scripts as Dune, `record-wotr-game` skill, and a section in the guide
- [x] **7. Rules help:** `rules-question` skill answers from the rulebooks with a citation, and searches online for a consensus only when they do not settle it
- [x] **8. Adding new board games:** checklists in `HOW_TO_USE.md` for a new War of the Ring expansion and for a new game, with Root and War for Arrakis as examples. No new game is planned
- [x] **9. Starting similar projects:** `NEW_PROJECT.md` in the folder above this repo, with setup steps, working rules and GitHub help. It is kept outside this repo

## Later
- Phone access for Jura: enter results, see predictions and see standings, possibly through an app. It must work without the repo and without this Claude account, as Jura has neither on the phone. Decide together with the point below on sharing with the other players, since one app could cover both
- When league 2 starts: decide the awards with Jura, including who chooses first, and build the league standings from `dune/league_rules.md`. Separate from Elo. After each league, add its winners and final standings to `dune/league_history.md`
- A more complex statistical and prediction model that includes interactions (player combinations, faction combinations, player with faction). It may also adjust the Elo rules, but only if it beats equal odds on unseen games (not before game 24)
- Let the other players see the current rankings, Elo, league standings and statistics. Either an app or reports that Jura sends to the group; not decided yet
