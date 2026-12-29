# War of the Ring Elo decisions

Reviewed one rule at a time in step 6. `elo.py` uses the agreed rules.

## Setup
- Always 2 against 2: Shadow (Sauron, Saruman) against Free Peoples (Gondor, Rohan). One player also gets the individual win.
- Ratings are separate from Dune.

## Agreed
- K = 64, raised from 32 on 29 December 2026 because there will be few games and the ratings barely moved (biggest change 11 points in 8 games). Dune stays at 32, where one game already moves a rating by up to 37 (44 before the 6-player game became the standard). Values 16-96 gave the same order and none clearly predicted better than equal odds, so this makes results easier to see, not more accurate. Review after game 24.
- A non-league game counts half of a league game.
- A rarer victory condition is worth more to the winners and costs the losers more. The multiplier compares how often that team has won each way, stays between x0.5 and x2, and gains trust gradually: weight = team wins / (team wins + 6). Before, five ring wins already cut a ring win to x0.58, and a first Free military win would have counted x3.
- An individual win adds 25% of a win, and the two losers split its cost. The winner's partner pays nothing. The bonus is bigger for the role that gets it less often within its team, with the same gradual trust and x0.5 to x2 limits as victory rarity, so it stays between 12.5% and 50% of a win.
- Partner effect: the stronger partner gains more from a win and loses more from a loss. Partners 100 points apart (after gradual trust) get x1.28 and x0.72. Before, the stronger partner lost less, so partners drifted apart even with equal wins and losses.
- New players may join at any time. They start at 1000, and no rule or script may assume a fixed list of players.
- All values can be changed once there are more games and experience.
- Side and expansion effects count in neither the ratings nor the predictions for now. Over 8 games they predicted slightly worse (log loss 0.715 with both, 0.692 without). Test each again after game 24 and switch it on only if it improves the predictions.

## Not used for now
- Sides: winning with the side that usually wins gains less, losing with it costs more. Test after game 24.
- Expansions: they change each side's chances. Test after game 24.
- `rule_understanding_lvl` is recorded but not used. It goes up by one each time the group discovers a rule it had missed before.
- `shadow_vp`, `corruption`, `free_vp` and `mordor_step` show how close a game was. Recorded from game 9 but not used.

## Notes
- The settings were chosen, not fitted. 8 games are too few to fit anything.
- Gains and losses cancel out in every game, to within 0.2 points so far.
- Goal: try all 24 player and role combinations without repeats.
