# Generated findings — Formula 1 2024 driver performance

- Race results downloaded: **479** rows across **24** rounds
- Sprint results downloaded: **120** rows
- Drivers represented: **24**
- Champion: **Max Verstappen** (Red Bull) with **437** points, 9 wins and 14 podiums; margin over second place (Lando Norris) is **63** points
- Most wins: **Max Verstappen** (9)
- Best average classified finish: **Max Verstappen** (3.62)
- Most retirements: **Alexander Albon** (6)

## Verification

The script reproduces the official 2024 championship totals once sprint points are included:

| Driver | Race points | Sprint points | Total |
| --- | --- | --- | --- |
| Max Verstappen | 399 | 38 | **437** |
| Lando Norris | 344 | 30 | **374** |
| Charles Leclerc | 327 | 29 | **356** |
| Oscar Piastri | 265 | 27 | **292** |
| Carlos Sainz | 262 | 28 | **290** |
| George Russell | 226 | 19 | **245** |
| Lewis Hamilton | 207 | 16 | **223** |
| Sergio Pérez | 138 | 14 | **152** |

These eight totals match the published 2024 Drivers' Championship standings (Verstappen 437, Norris 374, Leclerc 356, Piastri 292, Sainz 290, Russell 245, Hamilton 223, Perez 152).

## Interpretation

Championship points combine car performance, strategy, reliability and driver skill, so the ranking measures outcomes rather than talent. Average classified finish is a closer proxy for race pace, and the gap between the two views is the interesting part: a driver can score heavily through consistent top-six finishes without winning often.

## Limitation

Points and finishing positions do not separate driver skill from car performance, qualifying pace, pit strategy, penalties or race incidents. Average finish also excludes retirements, which flatters drivers in unreliable cars. A causal claim about driver quality would need team-mate comparisons and pace data such as qualifying gaps.

See `outputs/f1_2024_driver_summary.csv` and `outputs/figures/`.
