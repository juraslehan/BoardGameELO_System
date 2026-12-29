# Website

A public website for Dune and War of the Ring that works on any phone. Everyone sees the results; only Jura enters them.

**Now:** the website is live at https://juraslehan.github.io/BoardGameELO_System/ and updates after every push. The forms for entering results are on GitHub but **not yet tested successfully**. **Next:** Jura tests both forms (point 16) and reports in a new chat, and tests the page on the phone (point 9).

To see it, run `py site/build.py` and open `site/dist/index.html`. The page is `site/page.html`; `site/build.py` puts the data into it. Predictions need an internet connection.

## Decided (29 December 2026)
- A website on GitHub Pages, not an app. It is public and needs no account to view.
- It covers both games, with separate sections and ratings.
- The site and the repo stay public. Hosting and publishing are free for a public repo on GitHub's standard machines, so do not switch to larger ones or make the repo private without checking the cost.
- Only Jura enters results, through GitHub's "Run workflow" form in the phone browser. Only accounts with write access can use it.
- The CSV files in `data/` stay the only source of data, and the existing Python scripts do all calculations.

## Step 1: the page
To discuss:
- [x] **1. Content.** Decided: current rankings first, then the last game with its Elo changes, Elo over time, statistics, all games, and a short fixed text on how the Elo works.
- [x] **2. Layout.** Decided: a Dune / War of the Ring switch at the top, with tabs Rankings, Games, Statistics and Predict. An "Add result" button at the top of the Games tab opens the GitHub form.
- [x] **3. Look.** Decided: simple, with dark mode, sand/orange for Dune and dark green/gold for War of the Ring. One Elo chart per game.
- [x] **4. Player pages.** Decided: tapping a player shows their Elo chart, games, and results by faction or role.
- [x] **5. Predictions.** Decided: included, running the existing `predict.py` in the browser, with a note that they are no better than equal odds so far.
- [x] **6. Language and name.** Decided: English, "Competitive Board Games".

To build:
- [x] **7.** Build the page from the data and scripts.
- [x] **8.** Publish it with GitHub Pages and update it after every push.
- [ ] **9.** Test it on a phone and share the link with the players.

## Step 2: entering results
To discuss:
- [x] **10. Form fields.** Decided: one form per game. GitHub allows 25 fields; Dune uses 21, for up to 6 players, and War of the Ring 19, including the closeness fields.
- [x] **11. New players.** Decided: choose "Other" and type the name. One new player per game.
- [x] **12. Mistakes.** Decided: corrected only on the computer.
- [x] **13. Update reason.** Decided: written automatically, with an optional extra text.

To build:
- [x] **14.** The two forms, opened by the "Add result" button and usable only by Jura.
- [x] **15.** The automatic steps after submitting: check the data, save the game, update the Elo and statistics, and refresh the page. If the check fails, save nothing and show the reason.
- [ ] **16.** Test both forms on GitHub with a wrong entry and a correct one, using "Only test, save nothing". **Not yet tested** (29 December 2026):
  - The first Dune try failed because GitHub leaves out empty text fields. Fixed for both forms in commit c2ab056, but not tried again since.
  - The War of the Ring form has not been tried at all.
  - The Elo and statistics update has not run on GitHub yet. "Only test" covers it, but not the final save and site refresh. Check those with the next real game.
  - If a run fails, ask Jura for the text of the red step, because the log needs a GitHub sign-in. Start a new run, not "Re-run", which uses the old version.
- [x] **17.** Add phone entry to `HOW_TO_USE.md`, including `git pull` before working on the computer.

## Later
- League standings and awards for Dune, when league 2 starts.
- Rules questions answered by an AI on the website. Needs a small server and a paid API key, so decide the cost and who may use it first.
- Mobile app. First step if wanted: make the website installable with its own icon and offline use. A store app only if the website turns out not to be enough.
