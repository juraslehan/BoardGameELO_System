# Progress

**Now:** step 4 finished. **Next:** step 5, a last look at `HOW_TO_USE.md`, then War of the Ring.

## Order of work
- [x] **1. Foundation:** repo, split Dune data, data check, notes, War of the Ring folder
- [x] **2. Dune Elo:** decisions settled, `dune/elo.py`, old and new standings compared, generated `standings.md` and `history.md`, update log in `updates.md`
- [x] **3. Recording and statistics:** `record-dune-game` skill, `dune/stats.py`, which writes `dune/stats.md`
- [x] **4. Predictions:** `dune/predict.py` gives win shares from the Elo and compares it with equal odds
- [ ] **5. Working without Claude:** `HOW_TO_USE.md` covers adding Dune games and updating the standings and statistics, and predictions
- [ ] **6. War of the Ring:** review its rules, then the same steps as Dune, including the guide
- [ ] **7. Adding new board games:** make the structure and workflow flexible enough to add another game, based on what Dune and War of the Ring turn out to share
- [ ] **8. Starting similar projects:** reusable instructions for Claude to set up a project like this one (git, folder structure, notes, working rules); decide where to keep them

## Later
- Discuss the best league points and rules for a new league, then build league standings. Separate from Elo
- A more complex statistical and prediction model that includes interactions (player combinations, faction combinations, player with faction). It may also adjust the Elo rules, but only if it beats equal odds on unseen games (not before about 30 games)
