# San Jose Sharks 2024-25 — Regular Season Analysis

**Status:** completed · **Type:** descriptive data analysis · **Tools:** Python, pandas, matplotlib

An analysis of all 82 regular-season games of the San Jose Sharks in 2024-25,
asking how results and scoring changed over the season and how form evolved
month by month.

---

## 1. Research question

> How did the San Jose Sharks' results and scoring change across the 2024-25 NHL
> regular season, and how did their form evolve month to month?

Sub-questions:

1. **Results** — what was the record, and how were the 52 points earned?
2. **Scoring** — did the goals scored and conceded move together with the
   results, or did the team lose games it should have won?
3. **Form** — were there sustained good or bad runs, and when?

---

## 2. Key findings

| Finding | Evidence |
| --- | --- |
| The Sharks finished **20-50-12** for **52 points**, scoring 210 goals and conceding 315 (**−105**). | `outputs/sharks_2024_25_games.csv` |
| **November was the only month above 30% win rate** (6 wins in 15 games, 40%). February and April produced no wins at all, despite 15 games between them. | Figure 3 |
| The team lost the season on goal difference, not on close games: they were outscored by 105 goals across 82 games, an average of **1.28 per game**. | Figure 2 |
| **39 of 82 games were decided by one goal**, and the Sharks won only 12 of them (31%). Close games were not bad luck — they were a symptom of a team that scored 2.56 goals per game. | `outputs/sharks_2024_25_games.csv` |
| Home and away were almost identical: **26 points and 31.7%** in both. The difference was defensive — 3.63 goals conceded per game at home versus 4.05 on the road. | Figure 5 |
| Form never recovered: the rolling 10-game points percentage was above the season average for only two short blocks after December. | Figure 4 |

The generated record matches the **official 2024-25 NHL standings** for the
Sharks (20-50-12, 52 points, 210 goals for, 315 against) — see
`outputs/findings.md`.

---

## 3. Visualizations

### Figure 1 — Goal difference in every game

![Diverging bar chart of goal difference per game](outputs/figures/sharks_goal_differential_by_game.svg)

Each bar is one game. The pattern is heavily negative: long orange runs
dominate, with isolated teal spikes for wins. The single biggest defeat (1-8
against Tampa Bay in December) is visible as the deepest bar.

### Figure 2 — Cumulative goal difference

![Line chart of cumulative goal difference](outputs/figures/sharks_cumulative_goal_difference.svg)

Cumulative goal difference is the cleanest single summary of a season: it never
returns to zero after game 3, and the slope steepens from November onwards.

### Figure 3 — Win rate by month

![Bar chart of win rate by month](outputs/figures/sharks_monthly_win_rate.svg)

Games played are printed above each bar so that a 6-game month is not compared
naively with a 15-game month.

### Figure 4 — Rolling 10-game form

![Line chart of 10-game rolling points percentage](outputs/figures/sharks_rolling_form.svg)

A 10-game window smooths out single results. The dashed line is the season
average (31.7%); the team spent most of the second half of the season below it.

### Figure 5 — Home and away splits

![Two-panel chart of home and away points percentage and goals](outputs/figures/sharks_home_away_split.svg)

Points percentage is identical at home and away, but the goals panels show where
the difference lies: the Sharks conceded 0.4 more goals per game on the road.

---

## 4. Data source and permissions

| Item | Detail |
| --- | --- |
| Source | **NHL public web API**, club schedule endpoint: `https://api-web.nhle.com/v1/club-schedule-season/SJS/20242025` |
| Access | Public, no key required. The script sends a descriptive `User-Agent` and downloads a single JSON document. |
| Permissions | Used here for **non-commercial, educational** analysis of publicly published game results, with attribution to the NHL as the data source. The NHL owns the data and the marks; this project does not claim ownership and does not redistribute the data as a product. |
| Redistribution | `outputs/*.csv` are cached API responses included so the analysis can be inspected offline. Club names and abbreviations are used descriptively. |
| Trademarks | "San Jose Sharks", the NHL and club marks belong to their owners. This analysis is independent and is not endorsed by the NHL or the Sharks. |
| Personal data | None. Only public team-level game results are used — no player-level or personal information. |

---

## 5. Methods and tools

**Tools:** Python 3.10+, `requests`, `pandas`, `matplotlib`.

**Pipeline (`main.py`):**

1. **Collect** — download the club schedule for season `20242025`.
2. **Filter** — keep regular-season games (`gameType == 2`) that are finished
   (`gameState` in `OFF` / `FINAL` / `OFFICIAL`) and have scores. Preseason games
   are excluded.
3. **Reshape** — one row per game: opponent, home/away, goals for and against,
   goal difference, period the game ended in (`REG` / `OT` / `SO`) and result.
4. **Derive** — W / L / OTL using the hockey convention (a loss in overtime or a
   shootout earns one point), points as `2 × wins + 1 × OTL`, cumulative goal
   difference, and a 10-game rolling points percentage.
5. **Aggregate** — month-level table with games, wins, overtime losses, goals
   and win rate.
6. **Visualise** — five SVG figures.
7. **Verify** — write `outputs/findings.md` and compare the record with the
   official standings.

**Result definitions**

| Result | Rule |
| --- | --- |
| W | Sharks score > opponent score |
| OTL | Sharks lose, and the game ended in `OT` or `SO` |
| L | Sharks lose in regulation |

---

## 6. Reproducing the analysis

```bash
# 1. Move into this folder
cd san_jose_sharks_2024_25

# 2. Create an isolated environment (Python 3.10 or newer)
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# 3. Install the pinned dependencies
pip install -r requirements.txt

# 4. Run the analysis (internet connection required)
python main.py
```

**Expected runtime:** about 5 seconds (one API request plus five figures).

**Expected console output** (first lines):

```
82 games: 20-50-12, 52 points, goals 210-315
  month  games  wins  overtime_losses  losses  goals_for  goals_against  points  win_rate
2024-10     12     3                2       7         30             47       8  0.250000
2024-11     15     6                3       6         48             49      15  0.400000
```

**Outputs**

```
outputs/
├── sharks_2024_25_games.csv      one row per completed regular-season game
├── sharks_monthly_summary.csv    month-level record, goals and win rate
├── sharks_rolling_form.csv       rolling 10-game points percentage
├── findings.md                   generated report with the verification note
└── figures/                      five SVG figures
```

**How to check the result is correct:** the script prints the record and points
it derived from game scores. They should read `20-50-12, 52 points`, which is
the official Sharks record for 2024-25.

---

## 7. Limitations

- **One team, no opponent adjustment.** Every game counts the same regardless of
  opponent strength, rest days, injuries or goaltender.
- **Goals are a coarse signal.** Goal counts ignore shot quality; expected-goals
  data would describe performance much better than goals for and against.
- **Descriptive, not predictive.** The analysis describes what happened in one
  season and makes no forecast for 2025-26.
- **API schema risk.** The NHL endpoint returns a large nested document whose
  fields can change; the script checks for scores and finished states, but a
  schema change would still break the run.

## 8. Next steps

1. Add opponent-strength adjustment (average points percentage of opponents) to
   separate a hard schedule from a bad team.
2. Bring in shot and expected-goal data to test whether the low shooting
   percentage was skill or variance.
3. Compare the 2024-25 profile with the previous three seasons to see whether the
   goal differential is improving.

---

*Coursework for CISC7204 (University of Macau). Data retrieved from the NHL
public web API; analysis, code and figures are my own work.*
