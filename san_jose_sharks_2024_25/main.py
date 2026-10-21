"""
San Jose Sharks 2024-25 Regular Season Analysis
Downloads game schedule/results from the NHL public web API, creates CSV outputs,
two visualizations, and a findings report.

Run:
    pip install -r requirements.txt
    python main.py

Internet access is required to retrieve the data.
"""
from pathlib import Path
import requests
import pandas as pd
import matplotlib.pyplot as plt

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "outputs"
FIGURES_DIR = OUTPUT_DIR / "figures"
TEAM = "SJS"
SEASON = "20242025"
API_URL = f"https://api-web.nhle.com/v1/club-schedule-season/{TEAM}/{SEASON}"
HEADERS = {"User-Agent": "StudentDataSciencePortfolio/1.0"}

def fetch_games():
    response = requests.get(API_URL, headers=HEADERS, timeout=30)
    response.raise_for_status()
    payload = response.json()
    games = payload.get("games", [])
    if not games:
        raise RuntimeError(
            "No games returned. Check the NHL API response, network access, and season code."
        )
    rows = []
    for game in games:
        # NHL gameType 2 denotes regular-season games.
        if game.get("gameType") != 2:
            continue
        home = game.get("homeTeam", {})
        away = game.get("awayTeam", {})
        home_score = home.get("score")
        away_score = away.get("score")
        state = str(game.get("gameState", "")).upper()
        is_final = state in {"OFF", "FINAL"}
        rows.append({
            "game_id": game.get("id"),
            "date": game.get("gameDate"),
            "game_state": state,
            "is_final": is_final,
            "opponent": away.get("name", {}).get("default")
                if home.get("abbrev") == TEAM else home.get("name", {}).get("default"),
            "home_away": "Home" if home.get("abbrev") == TEAM else "Away",
            "sharks_goals": home_score if home.get("abbrev") == TEAM else away_score,
            "opponent_goals": away_score if home.get("abbrev") == TEAM else home_score,
            "last_period_type": (game.get("gameOutcome") or {}).get("lastPeriodType"),
        })
    df = pd.DataFrame(rows)
    if df.empty:
        raise RuntimeError("No regular-season games were found.")
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["sharks_goals"] = pd.to_numeric(df["sharks_goals"], errors="coerce")
    df["opponent_goals"] = pd.to_numeric(df["opponent_goals"], errors="coerce")
    df = df[df["is_final"] & df["sharks_goals"].notna() & df["opponent_goals"].notna()].copy()
    df = df.sort_values("date")
    if df.empty:
        raise RuntimeError("No completed regular-season games found in the API response.")
    df["result"] = "L"
    df.loc[df["sharks_goals"] > df["opponent_goals"], "result"] = "W"
    df.loc[
        (df["sharks_goals"] < df["opponent_goals"])
        & df["last_period_type"].astype(str).str.upper().isin(["OT", "SO"]),
        "result"
    ] = "OTL"
    df["goal_differential"] = df["sharks_goals"] - df["opponent_goals"]
    df["month"] = df["date"].dt.to_period("M").astype(str)
    return df

def main():
    OUTPUT_DIR.mkdir(exist_ok=True)
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    games = fetch_games()
    games.to_csv(OUTPUT_DIR / "sharks_2024_25_games.csv", index=False)

    monthly = games.groupby("month", as_index=False).agg(
        games=("result", "size"),
        wins=("result", lambda s: int((s == "W").sum())),
        overtime_losses=("result", lambda s: int((s == "OTL").sum())),
        goals_for=("sharks_goals", "sum"),
        goals_against=("opponent_goals", "sum"),
    )
    monthly["win_rate"] = monthly["wins"] / monthly["games"]
    monthly.to_csv(OUTPUT_DIR / "sharks_monthly_summary.csv", index=False)

    # Figure 1: goals scored and conceded over the season.
    plt.figure(figsize=(12, 5))
    plt.plot(games["date"], games["sharks_goals"], marker="o", linewidth=1, label="Sharks goals")
    plt.plot(games["date"], games["opponent_goals"], marker="o", linewidth=1, label="Opponent goals")
    plt.axhline(games["sharks_goals"].mean(), linestyle="--", linewidth=1,
                label=f"Sharks average ({games['sharks_goals'].mean():.2f})")
    plt.xlabel("Game date")
    plt.ylabel("Goals")
    plt.title("San Jose Sharks: Goals For and Against, 2024–25 Regular Season")
    plt.legend()
    plt.xticks(rotation=30, ha="right")
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "goals_for_against_by_game.png", dpi=180)
    plt.close()

    # Figure 2: monthly win rate.
    plt.figure(figsize=(10, 5))
    plt.bar(monthly["month"], monthly["win_rate"] * 100)
    plt.xlabel("Month")
    plt.ylabel("Wins as a percentage of completed games (%)")
    plt.title("San Jose Sharks: Monthly Win Rate, 2024–25")
    plt.ylim(0, 100)
    plt.xticks(rotation=30, ha="right")
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "monthly_win_rate.png", dpi=180)
    plt.close()

    wins = int((games["result"] == "W").sum())
    otl = int((games["result"] == "OTL").sum())
    losses = int((games["result"] == "L").sum())
    points = wins * 2 + otl
    report = [
        "SAN JOSE SHARKS 2024-25 REGULAR SEASON — GENERATED FINDINGS",
        f"Completed regular-season games found: {len(games)}",
        f"Record from game scores: {wins} wins, {losses} losses, {otl} overtime/shootout losses",
        f"Points calculated from W=2 points and OTL=1 point: {points}",
        f"Goals scored: {int(games['sharks_goals'].sum())}",
        f"Goals conceded: {int(games['opponent_goals'].sum())}",
        f"Average goals scored per game: {games['sharks_goals'].mean():.2f}",
        f"Average goal differential per game: {games['goal_differential'].mean():.2f}",
        "Interpretation: compare monthly win rates with the goals-for/goals-against chart to identify "
        "periods where results and scoring performance moved together or diverged.",
        "Limitation: these descriptive summaries do not adjust for opponent strength, injuries, goalie starts, "
        "or schedule difficulty. Verify the record against official NHL standings before publication.",
        "See outputs/sharks_2024_25_games.csv, outputs/sharks_monthly_summary.csv, and outputs/figures/."
    ]
    (OUTPUT_DIR / "findings.txt").write_text("\n".join(report), encoding="utf-8")
    print("\n".join(report))
    print(f"\nFiles saved in: {OUTPUT_DIR}")

if __name__ == "__main__":
    main()
