# Progress

**Now:** all steps finished. Dune is complete up to game 14, War of the Ring up to game 8. **Next:** discuss the new Dune league rules (`dune/league_rules_draft.md`, review notes at the end), go through the Elo review below with Jura, and record new games.

After War of the Ring game 24, test the side and expansion effects again.

Still to add: the official Fate of Erebor rules sheet from the game box, typed up from photos into `rules_full/wotr/`. Then update the `rules-question` skill, which uses an unofficial summary for now.

## Elo review todos (28 December 2026)
Jura has not read these yet and nothing is decided. When Jura continues, present them one at a time in plain words, with the recommendation, and wait for a decision on each before editing anything.

The review found the calculations in both games correct. It covered Dune up to game 14 and War of the Ring up to game 8, so refresh the numbers if there are newer games.

- [ ] **1. Dune: alliance games create points.** Solo games cancel out, but each alliance league game adds about 13-20 points in total, +145 so far over 10 alliance wins. Jura is at 1025 with a 23% win rate, and new players start further behind over time. A slow rise was accepted in `decisions.md`, but its size was not known then.
  - Proposed: after each game, subtract the surplus equally from everyone who played.
  - Tested result: Stef 1053, Konrad 1026, Guza 1018, Dominik 1012, Ari 1010, Jura 1001, Filip 996, Martin 993, Severinac 982, Oleksi 975, Balog 933. Dominik moves from 6th to 4th. Prediction error is about the same (1.745, now 1.742).
  - Catch: losing to an alliance would cost about as much as losing to a solo win, which mostly undoes the agreed 2/3 rule.
  - Recommendation: do it, if Jura accepts the catch.
- [ ] **2. Dune: partner effect.** It uses full ratings, while expected results and the War of the Ring partner effect use trust-adjusted ones. Matching them moves nobody by more than about 2 points now. Recommendation: do it, for consistency.
- [ ] **3. Dune: record how each game was won.** Strongholds, Guild special, Fremen special, Bene Gesserit prediction or time limit. Game 14 (round 10, alliance with the Guild) could be strongholds or the Guild special. Recommendation: add the column, but do not use it in the Elo yet. Ask Jura about past games; leave unknown ones blank.
- [ ] **4. War of the Ring: record how close each game was.** Final turn, victory points captured and corruption. Recommendation: add the columns, not used in the Elo. Ask Jura about past games; leave unknown ones blank.
- [ ] **5. War of the Ring: Free Peoples individual win, after game 24.** The rulebook gives it to whoever lost fewer victory points, which partly depends on whom the Shadow attacks. Rohan has 4 of the 5. The rarity rule already softens this. Recommendation: consider a smaller Free bonus then, no change now.
- [ ] **6. Both games: make the Elo work with few games.** Jura's idea: possibly increase the Elo impact (higher K), because there will never be many games.
  - Dune: 14-15 games in 2026, which was the peak year. Expect that or fewer per year.
  - War of the Ring: 7 games in the last 2-3 months, which was the peak. Expect fewer from now on.
  - Consequence: the planned checks at about 30 Dune games and after War of the Ring game 24 may be a year or more away, so do not rely on them to settle open questions soon.
  - Catch: a higher K moves ratings faster but also makes single lucky games count more. K was halved from 64 to 32 for that reason.

Recommended to leave alone for now, apart from the K question in point 6: K, speed bonus, faction scale, and the side and expansion effects. The Dune Elo does not yet predict better than equal odds (1.742 against 1.740, lower is better), so there is nothing to tune against.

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
- Minor: keep a short league history, just a note of who won each league, not a database. Ask Jura who officially won league 1
- Discuss the best league points and rules for a new league, then build league standings. Separate from Elo. In progress: the suggestion, open points and questions are in `dune/league_rules_draft.md`, nothing decided yet
- A more complex statistical and prediction model that includes interactions (player combinations, faction combinations, player with faction). It may also adjust the Elo rules, but only if it beats equal odds on unseen games (not before about 30 games)
- Let the other players see the current rankings, Elo, league standings and statistics. Either an app or reports that Jura sends to the group; not decided yet
