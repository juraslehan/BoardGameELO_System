# Progress

**Now:** step 1 finished. **Next:** step 2, starting with K: replay all games with K at 16, 32, 48, 64 and 96, and show Jura the standings, the biggest single-game swing and how well each predicts winners. This does not change the official standings.

## Order of work
- [x] **1. Foundation:** repo, split Dune data, data check, notes, War of the Ring folder
- [ ] **2. Dune Elo:** settle the open decisions in `dune/decisions.md`, build `dune/elo.py`, compare old and new standings, generate `standings.md` and a game-by-game history
- [ ] **3. Recording and statistics:** `record-dune-game` skill, `dune/stats.py`
- [ ] **4. Predictions:** simple win chances, compared with equal odds
- [ ] **5. War of the Ring:** review its rules, then the same steps as Dune

## Later
- League points, league standings and league rules
- Let a model adjust the Elo rules, only if it beats equal odds on unseen games (not before about 30 games)
