# Formula 1 2024 — Driver Performance Analysis

**Status:** completed · **Type:** descriptive data analysis · **Tools:** Python, pandas, matplotlib

A reproducible analysis of every race and sprint result of the 2024 Formula 1
season, asking how drivers differed in **scoring**, **race pace** and
**reliability**, and how the championship fight developed round by round.

---

## 1. Research question

> How did the 2024 Formula 1 drivers differ in championship scoring, race pace
> and reliability, and how did the championship lead change across the season?

Three sub-questions make the main question testable:

1. **Scoring** — who accumulated the most points, and how much of that came from
   sprint weekends?
2. **Pace** — does the championship order survive if we look at average
   classified finishing position instead of points?
3. **Reliability** — how many races did each driver lose to retirements, and
   does that change the reading of the table?

---

## 2. Key findings

| Finding | Evidence |
| --- | --- |
| Max Verstappen won the title with **437 points**, 63 ahead of Lando Norris (374), from 9 wins and 14 podiums. | `outputs/f1_2024_driver_summary.csv` |
| **38 of those 437 points came from sprint races.** Sprint points sit in a separate endpoint, so a race-only analysis understates the champion by 9% and changes the gap to second place. | `outputs/f1_2024_sprint_results.csv` |
| Points and average finish move together (Pearson **r = -0.90**, n = 24), but the relationship breaks in the middle of the table: Pérez scores 152 points from an average finish of 9.6, while Alonso scores 70 from 10.2 — similar finishing position, very different points, because Pérez's results were far more variable. | Figure 3 |
| Reliability is a real differentiator. The champion retired once in 24 starts, while Albon lost 6 starts (25% of his season) and Pérez 5 (21%). | Figure 5 |
| The title was effectively decided early. Verstappen led by 18 points after round 1 and by **84 after round 12**; the gap never dropped below 47 points again. | Figure 2 |

The script reproduces the **official 2024 championship totals exactly** once
sprint points are added (437 / 374 / 356 / 292 / 290 / 245 / 223 / 152). That is
the main correctness check for this project — see `outputs/findings.md`.

---

## 3. Visualizations

### Figure 1 — Championship points, race + sprint

![Bar chart of championship points by driver](outputs/figures/f1_points_by_driver.svg)

Bars are coloured by constructor. The long tail after eighth place shows how
steeply points fall away in the current scoring system: the top four drivers
scored 1,459 points between them, more than the other twenty combined (1,200).

### Figure 2 — Cumulative points, round by round

![Line chart of cumulative points for the top five drivers](outputs/figures/f1_cumulative_points.svg)

Cumulative points make the shape of the season visible. Verstappen's curve is
steepest in the first third of the year; from round 12 onwards the McLaren and
Ferrari lines rise faster, but the gap is already too large to close.

### Figure 3 — Points vs average classified finish

![Scatter plot of points against average finishing position](outputs/figures/f1_points_vs_finish.svg)

Bubble size is the number of podiums. The trend is strong but not perfect:
Pérez sits above the trend line, scoring twice as many points as Alonso from an
almost identical average finish.

### Figure 4 — Wins and podiums

![Stacked bar chart of wins and podiums](outputs/figures/f1_wins_podiums.svg)

Teal is wins, grey is other podium finishes. Verstappen converted 14 podiums
into 9 wins; Norris converted 13 into 4.

### Figure 5 — Retirements

![Bar chart of retirements per driver](outputs/figures/f1_reliability.svg)

Retirements are not random noise in a season-long points table — they remove a
driver from a race entirely, which is why the reliability panel belongs next to
the scoring panel.

---

## 4. Data source and permissions

| Item | Detail |
| --- | --- |
| Source | **Jolpica F1 API**, an open-source, Ergast-compatible API: <https://github.com/jolpica/jolpica-f1> |
| Endpoints | `/ergast/f1/2024/results.json` (race results) and `/ergast/f1/2024/sprint.json` (sprint results) |
| Access | Public, no key required, rate-limited. The script pauses 0.3 s between pages and sends a descriptive `User-Agent`. |
| Permissions | The API is published for free **non-commercial and educational** use with attribution. This project is university coursework and credits the source in this README, in the generated figures and on the portfolio page. |
| Redistribution | The CSV files in `outputs/` are cached API responses kept so the analysis can be inspected without re-downloading. They are not presented as an original dataset, and no third-party data is re-published as a standalone product. |
| Trademarks | Formula 1, team names and driver names belong to their respective owners. This analysis is independent and is not endorsed by Formula 1, the FIA or any team. |
| Personal data | None. The dataset contains public sporting results only; no personal, sensitive or restricted material is included. |

---

## 5. Methods and tools

**Tools:** Python 3.10+, `requests`, `pandas`, `matplotlib`. No proprietary data
and no API keys.

**Pipeline (`main.py`):**

1. **Collect** — paginate the results and sprint endpoints until the API's
   reported total is reached, pausing between requests.
2. **Clean** — cast `grid`, `position` and `points` to numeric, parse dates, and
   normalise the free-text `status` field into `finished` / `retired` /
   `not_started` (`Finished` and `Lapped` both count as a classified finish).
3. **Aggregate** — one row per driver: race points, sprint points, wins,
   podiums, points finishes, retirements, average classified finish, average
   grid position and average positions gained.
4. **Derive** — cumulative points after every round, for the title-fight chart.
5. **Visualise** — five figures saved as **SVG** so they stay sharp in this
   README and on the portfolio site.
6. **Verify** — write `outputs/findings.md`, including the comparison against
   the published championship standings.

**Metric definitions**

| Metric | Definition |
| --- | --- |
| Points | Race points + sprint points, as awarded by the official scoring system |
| Average finish | Mean of classified finishing positions only (retirements excluded) |
| Positions gained | `grid − finish` for races started from a grid slot; negative means places lost |
| Finish rate | `1 − retirements / race entries` |

---

## 6. Reproducing the analysis

```bash
# 1. Move into this folder
cd f1_2024_driver_performance

# 2. Create an isolated environment (Python 3.10 or newer)
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# 3. Install the pinned dependencies
pip install -r requirements.txt

# 4. Run the analysis (internet connection required)
python main.py
```

**Expected runtime:** about 15 seconds (six paginated API requests plus five
figures).

**Expected console output** (first rows):

```
Downloaded 479 race results and 120 sprint results.
 rank          driver  points  wins  podiums  avg_finish  retirements
    1  Max Verstappen   437.0     9       14    3.625000            1
    2    Lando Norris   374.0     4       13    4.291667            0
    3 Charles Leclerc   356.0     3       13    4.541667            1
```

**Outputs**

```
outputs/
├── f1_2024_race_results.csv      479 rows, one per race result
├── f1_2024_sprint_results.csv    120 rows, one per sprint result
├── f1_2024_driver_summary.csv    one row per driver (24 drivers)
├── f1_2024_points_by_round.csv   cumulative points by round and driver
├── findings.md                   generated report with the verification table
└── figures/                      five SVG figures
```

**How to check the result is correct:** compare the eight totals in
`outputs/findings.md` with the published 2024 Drivers' Championship standings.
They match to the point, which means the pagination, the status handling and the
sprint merge are all working.

---

## 7. Limitations

- **Outcome, not skill.** Points reflect the car, strategy, reliability and luck
  as much as the driver. This analysis cannot separate them, so it should not be
  read as a ranking of driver ability.
- **Survivorship in the average.** Average finishing position ignores
  retirements, which flatters drivers in unreliable cars and penalises drivers
  who retired from strong positions.
- **No qualifying or pace data.** Qualifying gaps and race-pace deltas would be
  a much better measure of driver performance; they are out of scope here.
- **Single snapshot.** The numbers come from one API call. If the provider
  revises a result the totals move slightly, which is why the verification table
  is generated on every run instead of being typed into the README.

## 8. Next steps

1. Compare team-mates directly (same car, same strategy) to isolate the driver
   effect — a paired comparison removes most of the car effect.
2. Add qualifying-gap data to separate one-lap pace from race pace.
3. Model points as a function of grid and finishing position to estimate how
   much of each driver's total came from overtaking.

---

*Coursework for CISC7204 (University of Macau). Data retrieved from the Jolpica
F1 API; analysis, code and figures are my own work.*
