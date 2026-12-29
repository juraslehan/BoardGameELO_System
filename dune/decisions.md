# Dune Elo decisions

## Agreed
- Everyone starts at 1000. Games are replayed in `game_order`.
- A non-league game counts half of a league game.
- A solo win is worth as much as both allies' wins combined, so each ally gets 1/2.
- Losing to an alliance costs 2/3 of losing to a solo win, before the no-gain step below. After that step it costs about as much as losing to a solo win.
- A tie changes nothing: no ratings, and no player or faction records.
- How a game was won is recorded in `win_type` since 29 December 2026, but it does not affect the Elo.
- A 6-player game is the standard and counts in full; a 5-player game counts 5/6 of it, for wins and losses. Since 29 December 2026; before, the 5-player game was the standard and a 6-player game counted 6/5. The ratio is the same, but every rating change is about a sixth smaller.
- Time-limit games: gains and losses x `end_round / 10`, with no speed bonus.
- Other games: an earlier finish means a bigger gain and a bigger loss.
- No table-strength bonus. The expected result already covers it.
- Winning with a weaker faction is worth more; losing with it costs less. Faction strength comes from its own results and changes over time.
- An ally gains less when the partner, or the partner's faction, is stronger. This applies to allies only.
- Player and faction records gain trust gradually: weight = games / (games + 6).
- Fix the faction smoothing: `(Fn + n)` instead of `(Fn + n / 2)`. The old version rated a faction with one loss above average.
- Remove the final multipliers (gains x0.728, losses x1.116). They only made the rebuilt script match earlier standings.
- No gain (29 December 2026): the points in each game add up to zero, so the average rating stays 1000. Any surplus is taken back equally from everyone who played. Before, alliance league games created about 13-20 points each, +145 in total, so ratings rose with games played. The Elo should show skill only, so this replaces the earlier decision that playing often may slowly raise a rating. A bonus of 3 points per player in solo games was considered and rejected. Taking part can be rewarded in the league points instead.
- K = 32 (was 64). Values 16-96 gave nearly the same order and none clearly predicted better than equal odds, so 32 was chosen to keep a visible spread without one game dominating. Confirmed on 29 December 2026: a higher K keeps the order and predicts slightly worse. Review after game 24.
- Speed bonus = 0.5 (was 0.796): each round earlier than round 10 adds 5% to gains and losses. Prediction differences were too small to decide it; 0.5 rewards fast wins and is easy to explain.
- Faction scale = 0.5 (was 0.704): a simple middle value. The order was the same for every value from 0 to 1.
- In a faction's record a solo win counts 1 and an alliance win counts 1/2. Before, both allies' factions got a full win, so average factions looked strong.
- Partner scale = 400: an ally gains 12.5% less when the partner is 100 points stronger. The stronger ally gains more by the same rule; this is intended.
- The partner effect compares both allies with their factions included (before, only the partner's faction counted). Since 29 December 2026 it uses the same trust-adjusted ratings as the expected result, so a high rating from few games counts less.
- Non-league games count fully in faction records. The half weight is about player performance, so it applies to ratings and player records only.
- A player is ranked after one game.
- Elo carries on between leagues and never resets. League points are separate.

## Open, for after game 24
- **Fitting:** refitting before each of games 8-14 predicted worse than the chosen settings, so there are too few games to fit yet. The old settings were fitted to earlier standings, not to game results. Any new fit should use game results and be tested on games it has not seen. With few games, prefer simple values.

## Known limits
- Predictions use the Elo. Simple models from player and faction win records were tested on the first 15 games, and none was clearly better than the Elo or equal odds.
- After 15 games the old Elo predicted winners no better than equal odds (log loss 1.75 against 1.74).
- Each player is dealt 2 random factions and picks 1. Rejected factions are not recorded.
