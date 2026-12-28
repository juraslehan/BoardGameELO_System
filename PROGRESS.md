# Progress

**Now:** steps 1-8 finished. Dune is complete up to game 14, War of the Ring up to game 8. **Next:** step 9, starting similar projects.

After War of the Ring game 24, test the side and expansion effects again.

Still to add: the official Fate of Erebor rules sheet from the game box, typed up from photos into `rules_full/wotr/`. Then update the `rules-question` skill, which uses an unofficial summary for now.

## Order of work
- [x] **1. Foundation:** repo, split Dune data, data check, notes, War of the Ring folder
- [x] **2. Dune Elo:** decisions settled, `dune/elo.py`, old and new standings compared, generated `standings.md` and `history.md`, update log in `updates.md`
- [x] **3. Recording and statistics:** `record-dune-game` skill, `dune/stats.py`, which writes `dune/stats.md`
- [x] **4. Predictions:** `dune/predict.py` gives win shares from the Elo and compares it with equal odds
- [x] **5. Working without Claude:** `HOW_TO_USE.md` covers adding games of both kinds, updating the standings and statistics, and predictions
- [x] **6. War of the Ring:** rules agreed, the same scripts as Dune, `record-wotr-game` skill, and a section in the guide
- [x] **7. Rules help:** `rules-question` skill answers from the rulebooks with a citation, and searches online for a consensus only when they do not settle it
- [x] **8. Adding new board games:** checklists in `HOW_TO_USE.md` for a new War of the Ring expansion and for a new game, with Root and War for Arrakis as examples. No new game is planned
- [ ] **9. Starting similar projects:** reusable instructions for Claude to set up a project like this one (git, folder structure, notes, working rules); decide where to keep them

## Later
- Discuss the best league points and rules for a new league, then build league standings. Separate from Elo
- A more complex statistical and prediction model that includes interactions (player combinations, faction combinations, player with faction). It may also adjust the Elo rules, but only if it beats equal odds on unseen games (not before about 30 games)
