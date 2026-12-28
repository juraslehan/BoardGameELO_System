# Progress

**Now:** steps 1-4 and 6 finished. Dune is complete up to game 14, War of the Ring up to game 8. **Next:** step 7, rules help.

Step 5 only needs Jura to read `HOW_TO_USE.md`, which now covers both games, and say if anything is unclear.

After War of the Ring game 24, test the side and expansion effects again.

## Order of work
- [x] **1. Foundation:** repo, split Dune data, data check, notes, War of the Ring folder
- [x] **2. Dune Elo:** decisions settled, `dune/elo.py`, old and new standings compared, generated `standings.md` and `history.md`, update log in `updates.md`
- [x] **3. Recording and statistics:** `record-dune-game` skill, `dune/stats.py`, which writes `dune/stats.md`
- [x] **4. Predictions:** `dune/predict.py` gives win shares from the Elo and compares it with equal odds
- [ ] **5. Working without Claude:** `HOW_TO_USE.md` covers adding games of both kinds, updating the standings and statistics, and predictions
- [x] **6. War of the Ring:** rules agreed, the same scripts as Dune, `record-wotr-game` skill, and a section in the guide
- [ ] **7. Rules help:** Jura asks a rules question or describes a dispute, and Claude resolves it from `rules.md`, `rules_full/` and the internet (official FAQs, errata, forums). The answer gives a ruling, cites its sources, says what it is based on and how certain it is, and separates official rules from opinions and house rules
- [ ] **8. Adding new board games:** make the structure and workflow flexible enough to add another game, based on what Dune and War of the Ring turn out to share
- [ ] **9. Starting similar projects:** reusable instructions for Claude to set up a project like this one (git, folder structure, notes, working rules); decide where to keep them

## Later
- Discuss the best league points and rules for a new league, then build league standings. Separate from Elo
- A more complex statistical and prediction model that includes interactions (player combinations, faction combinations, player with faction). It may also adjust the Elo rules, but only if it beats equal odds on unseen games (not before about 30 games)
