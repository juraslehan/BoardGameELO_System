# Progress

**Now:** steps 1-4 finished, Dune is complete up to game 14. **Next:** step 6, War of the Ring.

Start by going through `wotr/decisions.md` with Jura and settling the rules one at a time, comparing values as was done for Dune. Then build the `wotr/` versions of the Dune scripts (`check.py`, `elo.py`, `stats.py`, `predict.py`), the generated files, a recording skill and a section in `HOW_TO_USE.md`. The official standings stay on the old rules until the new ones are agreed.

Step 5 only needs Jura to read `HOW_TO_USE.md` and say if anything is unclear.

## Order of work
- [x] **1. Foundation:** repo, split Dune data, data check, notes, War of the Ring folder
- [x] **2. Dune Elo:** decisions settled, `dune/elo.py`, old and new standings compared, generated `standings.md` and `history.md`, update log in `updates.md`
- [x] **3. Recording and statistics:** `record-dune-game` skill, `dune/stats.py`, which writes `dune/stats.md`
- [x] **4. Predictions:** `dune/predict.py` gives win shares from the Elo and compares it with equal odds
- [ ] **5. Working without Claude:** `HOW_TO_USE.md` covers adding Dune games and updating the standings and statistics, and predictions
- [ ] **6. War of the Ring:** review its rules, then the same steps as Dune, including the guide
- [ ] **7. Rules help:** Jura asks a rules question or describes a dispute, and Claude resolves it from `rules.md`, `rules_full/` and the internet (official FAQs, errata, forums). The answer gives a ruling, cites its sources, says what it is based on and how certain it is, and separates official rules from opinions and house rules
- [ ] **8. Adding new board games:** make the structure and workflow flexible enough to add another game, based on what Dune and War of the Ring turn out to share
- [ ] **9. Starting similar projects:** reusable instructions for Claude to set up a project like this one (git, folder structure, notes, working rules); decide where to keep them

## Later
- Discuss the best league points and rules for a new league, then build league standings. Separate from Elo
- A more complex statistical and prediction model that includes interactions (player combinations, faction combinations, player with faction). It may also adjust the Elo rules, but only if it beats equal odds on unseen games (not before about 30 games)
