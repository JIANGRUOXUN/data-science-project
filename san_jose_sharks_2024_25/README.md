# San Jose Sharks 2024–25 Regular Season Analysis

## Research question
How did the San Jose Sharks' scoring and win rate change during the 2024–25 NHL regular season?

## Data source and permissions
- Source: NHL public web API, schedule endpoint for San Jose (`SJS`) and season `20242025`.
- Endpoint used: `https://api-web.nhle.com/v1/club-schedule-season/SJS/20242025`
- API access and response formats are controlled by the NHL. Attribute the source, review applicable NHL terms, and do not imply endorsement. This student analysis is descriptive.
- The script downloads data when it runs; an internet connection is required.

## Methods and tools
Python, requests, pandas, and Matplotlib. The script filters regular-season games, keeps completed games with scores, calculates win/loss/overtime-loss counts and goal differential, and groups games by month.

## Visualizations
After running the script:
- `outputs/figures/goals_for_against_by_game.png`
- `outputs/figures/monthly_win_rate.png`

## How to run
1. Install Python 3.10 or newer.
2. Open a terminal in this folder.
3. Run `pip install -r requirements.txt`.
4. Run `python main.py`.
5. Review the generated CSVs, `outputs/findings.txt`, and the PNG files in `outputs/figures/`.

## Key findings
The script computes the team's record, points, goals scored/conceded, and monthly win rates directly from the downloaded completed-game data. The 2024–25 Sharks finished with a 20–50–12 record (20 wins, 50 regulation/overtime losses, and 12 overtime/shootout losses) and 52 points; compare this known season summary with the generated output after running the script.

## Limitation
This is descriptive analysis. It does not control for opponent strength, injuries, goalie starts, roster changes, or schedule difficulty. The NHL API schema and status labels may change, so check the generated row count and compare the final record with official NHL standings.

## Reproducibility
The script saves game-level data, a monthly summary, a findings report, and two charts in the `outputs/` folder.
