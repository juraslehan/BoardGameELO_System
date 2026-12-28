# Dune Elo decisions

## Agreed
- Everyone starts at 1000. Games are replayed in `game_order`.
- A non-league game counts half of a league game.
- A solo win is worth as much as both allies' wins combined, so each ally gets 1/2.
- Losing to an alliance costs 2/3 of losing to a solo win.
- A tie changes nothing.
- A 6-player game counts 6/5 of a 5-player game, for wins and losses.
- Time-limit games: gains and losses x `end_round / 10`, with no speed bonus.
- Other games: an earlier finish means a bigger gain and a bigger loss.
- No table-strength bonus. The expected result already covers it.
- Winning with a weaker faction is worth more; losing with it costs less. Faction strength comes from its own results and changes over time.
- An ally gains less when the partner, or the partner's faction, is stronger. This applies to allies only.
- Player and faction records gain trust gradually: weight = games / (games + 6).
- Fix the faction smoothing: `(Fn + n)` instead of `(Fn + n / 2)`. The old version rated a faction with one loss above average.
- Remove the final multipliers (gains x0.728, losses x1.116). They only made the rebuilt script match earlier standings.
- Playing often may slowly raise a rating. This is accepted and encouraged.

## Open, for step 2
- **Fitting:** the old settings were fitted to earlier standings, not to game results. Any new fit should use game results and be tested on games it has not seen. With few games, prefer simple values.
- **K:** 64 was chosen to spread the ratings out. Compare values.
- **Speed bonus (0.796) and faction scale (0.704):** these were fitted to the earlier standings together with the multipliers, so they need choosing again.
- **Partner scale (400):** confirm the size of the partner effect.

## Known limits
- After 15 games the old Elo predicted winners no better than equal odds (log loss 1.75 against 1.74).
- Each player is dealt 2 random factions and picks 1. Rejected factions are not recorded.
