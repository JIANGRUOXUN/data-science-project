"""
F1 2024 Driver Performance Analysis
Downloads 2024 race results from the Jolpica F1 API, creates CSV outputs,
two visualizations, and a concise findings report.

Run:
    pip install -r requirements.txt
    python main.py

Internet access is required to retrieve the data.
"""
from pathlib import Path
import time
import requests
import pandas as pd
import matplotlib.pyplot as plt

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "outputs"
FIGURES_DIR = OUTPUT_DIR / "figures"
SEASON = 2024
API_BASE = "https://api.jolpi.ca/ergast/f1"
HEADERS = {"User-Agent": "StudentDataSciencePortfolio/1.0"}

def get_json(url, params=None):
    response = requests.get(url, params=params, headers=HEADERS, timeout=30)
    response.raise_for_status()
    return response.json()

def fetch_all_race_results():
    """Fetch all race results with pagination, following the API's total count."""
    rows = []
    offset = 0
    limit = 100
    while True:
        url = f"{API_BASE}/{SEASON}/results.json"
        payload = get_json(url, {"limit": limit, "offset": offset})
        mr = payload["MRData"]
        races = mr["RaceTable"]["Races"]
        for race in races:
            for result in race.get("Results", []):
                driver = result["Driver"]
                constructor = result["Constructor"]
                position_text = result.get("position")
                try:
                    finish_position = int(position_text)
                except (TypeError, ValueError):
                    finish_position = None
                rows.append({
                    "season": SEASON,
                    "round": int(race["round"]),
                    "race": race["raceName"],
                    "date": race.get("date"),
                    "driver_id": driver.get("driverId"),
                    "driver": f'{driver.get("givenName", "")} {driver.get("familyName", "")}'.strip(),
                    "constructor": constructor.get("name"),
                    "grid_position": pd.to_numeric(result.get("grid"), errors="coerce"),
                    "finish_position": finish_position,
                    "points": pd.to_numeric(result.get("points"), errors="coerce"),
                    "status": result.get("status"),
                })
        total = int(mr.get("total", 0))
        # The API limit/offset counts result rows, while JSON groups rows by race.
        result_count = sum(len(race.get("Results", [])) for race in races)
        if result_count == 0:
            break
        offset += result_count
        if offset >= total:
            break
        time.sleep(0.25)
    df = pd.DataFrame(rows)
    if df.empty:
        raise RuntimeError("The API returned no race results. Try again later.")
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["points"] = pd.to_numeric(df["points"], errors="coerce").fillna(0)
    df["grid_position"] = pd.to_numeric(df["grid_position"], errors="coerce")
    return df

def main():
    OUTPUT_DIR.mkdir(exist_ok=True)
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    results = fetch_all_race_results()
    results.to_csv(OUTPUT_DIR / "f1_2024_race_results.csv", index=False)

    # Finish-position averages are calculated only for results with numeric positions.
    classified = results.dropna(subset=["finish_position"]).copy()
    summary = (
        results.groupby(["driver_id", "driver"], as_index=False)
        .agg(
            points=("points", "sum"),
            race_entries=("race", "nunique"),
            wins=("finish_position", lambda s: int((s == 1).sum())),
            podiums=("finish_position", lambda s: int((s <= 3).sum())),
        )
    )
    avg_finish = (
        classified.groupby(["driver_id", "driver"], as_index=False)
        .agg(average_finish_position=("finish_position", "mean"))
    )
    summary = summary.merge(avg_finish, on=["driver_id", "driver"], how="left")
    summary = summary.sort_values(["points", "wins"], ascending=[False, False])
    summary.to_csv(OUTPUT_DIR / "f1_2024_driver_summary.csv", index=False)

    # Figure 1: championship points for the top 10 drivers.
    top10 = summary.head(10).sort_values("points")
    plt.figure(figsize=(10, 6))
    plt.barh(top10["driver"], top10["points"])
    plt.xlabel("Championship points")
    plt.ylabel("Driver")
    plt.title("F1 2024: Top 10 Drivers by Championship Points")
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "top10_driver_points.png", dpi=180)
    plt.close()

    # Figure 2: average classified finishing position among top 10 by points.
    top_names = summary.head(10)["driver"].tolist()
    avg10 = summary[summary["driver"].isin(top_names)].dropna(
        subset=["average_finish_position"]
    ).sort_values("average_finish_position", ascending=False)
    plt.figure(figsize=(10, 6))
    plt.barh(avg10["driver"], avg10["average_finish_position"])
    plt.xlabel("Average finishing position (lower is better)")
    plt.ylabel("Driver")
    plt.title("F1 2024: Average Classified Finish for Top 10 Point Scorers")
    plt.gca().invert_xaxis()
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "top10_average_finish.png", dpi=180)
    plt.close()

    winner = summary.iloc[0]
    most_wins = summary.sort_values(["wins", "points"], ascending=False).iloc[0]
    report = [
        f"F1 {SEASON} DRIVER PERFORMANCE — GENERATED FINDINGS",
        f"Race-result rows downloaded: {len(results)}",
        f"Drivers represented: {summary['driver'].nunique()}",
        f"Top points scorer: {winner['driver']} ({winner['points']:.0f} points)",
        f"Most wins: {most_wins['driver']} ({most_wins['wins']:.0f} wins)",
        "Interpretation: points summarize season-long scoring, while average finish position describes "
        "finishing consistency only among results with a numeric classified position.",
        "Limitation: this analysis does not model car performance, qualifying pace, pit strategy, or race incidents.",
        "See outputs/f1_2024_driver_summary.csv and outputs/figures/ for generated results."
    ]
    (OUTPUT_DIR / "findings.txt").write_text("\n".join(report), encoding="utf-8")
    print("\n".join(report))
    print(f"\nFiles saved in: {OUTPUT_DIR}")

if __name__ == "__main__":
    main()
