# War of the Ring Elo decisions

Parked until Dune is finished. These are carried over from earlier notes and will be reviewed in step 6.

## Setup
- Always 2 against 2: Shadow (Sauron, Saruman) against Free Peoples (Gondor, Rohan). One player also gets the individual win.
- Ratings are separate from Dune.

## Earlier decisions
- Winning with the side that usually wins gains less; losing with it costs more.
- Expansions count, because they change each side's chances.
- A rarer victory condition is worth more to the winners and costs the losers more.
- An individual win is worth 25% of a win, and more for a role that rarely gets it.
- Winning with a weaker partner gains more.
- `rule_understanding_lvl` is recorded but not used.

## To review
- The parameters were never fitted; a re-fit was planned after game 12 or 24.
- Check for the same uneven gains and losses found in Dune, especially in the individual-win bonus.
- First finding from replaying the 8 games with the old rules: gains and losses nearly cancel out in every game (at most 1.3 points off), so the uneven gains seen in Dune do not appear here.
- Rarity multipliers move quickly with so few games: a ring win was down to x0.60 by game 8, while the first individual win by Gondor got the maximum x3 on its bonus.
- `wotr/legacy/wotr_elo.py` needs pandas, which is not installed.
- When each factor should start to count.
- Goal: try all 24 player and role combinations without repeats.
