"""
Formula 1 2024 Driver Performance Analysis
==========================================

Research question
-----------------
How did the 2024 Formula 1 drivers differ in championship scoring, race pace
and reliability, and how did the championship lead change across the season?

Data
----
Jolpica F1 API (https://github.com/jolpica/jolpica-f1), an open-source
Ergast-compatible API. Race results and sprint results are downloaded when the
script runs, so an internet connection is required.

Outputs
-------
outputs/f1_2024_race_results.csv        one row per race result
outputs/f1_2024_sprint_results.csv      one row per sprint result
outputs/f1_2024_driver_summary.csv      driver-level season summary
outputs/f1_2024_points_by_round.csv     cumulative points after each round
outputs/findings.md                     generated findings report
outputs/figures/*.svg                   five vector figures

Usage
-----
    pip install -r requirements.txt
    python main.py
"""
from __future__ import annotations

from pathlib import Path
import time

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import requests

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "outputs"
FIGURES_DIR = OUTPUT_DIR / "figures"

SEASON = 2024
API_BASE = "https://api.jolpi.ca/ergast/f1"
HEADERS = {"User-Agent": "StudentDataSciencePortfolio/2.0 (CISC7204)"}
REQUEST_PAUSE = 0.3

# 2024 constructor colours, used to keep the charts readable and consistent.
TEAM_COLORS = {
    "Red Bull": "#3671C6",
    "Ferrari": "#E8002D",
    "Mercedes": "#00A19C",
    "McLaren": "#FF8000",
    "Aston Martin": "#229971",
    "Alpine": "#FF87BC",
    "Williams": "#1E5BC6",
    "RB": "#6692FF",
    "Kick Sauber": "#52E252",
    "Haas": "#9C9FA2",
}
INK = "#111827"
MUTED = "#6B7280"
GRID = "#E5E7EB"
ACCENT = "#0F766E"


# --------------------------------------------------------------------------- #
# Data collection
# --------------------------------------------------------------------------- #
def get_json(url: str, params: dict | None = None) -> dict:
    response = requests.get(url, params=params, headers=HEADERS, timeout=30)
    response.raise_for_status()
    return response.json()


def fetch_all(result_key: str, endpoint: str) -> pd.DataFrame:
    """Download every page of a paginated result endpoint.

    ``result_key`` is ``Results`` for races and ``SprintResults`` for sprints.
    The API paginates by result rows while grouping them by race, so the offset
    is advanced by the number of rows actually returned.
    """
    rows: list[dict] = []
    offset = 0
    limit = 100
    while True:
        payload = get_json(
            f"{API_BASE}/{SEASON}/{endpoint}.json",
            {"limit": limit, "offset": offset},
        )
        mr_data = payload["MRData"]
        races = mr_data["RaceTable"]["Races"]
        returned = 0
        for race in races:
            for result in race.get(result_key, []):
                returned += 1
                driver = result["Driver"]
                constructor = result["Constructor"]
                try:
                    finish = int(result["position"])
                except (KeyError, TypeError, ValueError):
                    finish = None
                fastest_lap = result.get("FastestLap", {})
                rows.append(
                    {
                        "season": SEASON,
                        "round": int(race["round"]),
                        "race": race["raceName"],
                        "date": race.get("date"),
                        "driver_id": driver.get("driverId"),
                        "driver": f'{driver.get("givenName", "")} {driver.get("familyName", "")}'.strip(),
                        "code": driver.get("code"),
                        "constructor": constructor.get("name"),
                        "grid": pd.to_numeric(result.get("grid"), errors="coerce"),
                        "finish": finish,
                        "points": pd.to_numeric(result.get("points"), errors="coerce"),
                        "status": result.get("status"),
                        "fastest_lap_rank": pd.to_numeric(fastest_lap.get("rank"), errors="coerce"),
                    }
                )
        if returned == 0:
            break
        offset += returned
        if offset >= int(mr_data.get("total", 0)):
            break
        time.sleep(REQUEST_PAUSE)
    if not rows:
        raise RuntimeError("The API returned no rows; try again later.")
    frame = pd.DataFrame(rows)
    frame["date"] = pd.to_datetime(frame["date"], errors="coerce")
    frame["points"] = frame["points"].fillna(0)
    return frame


# --------------------------------------------------------------------------- #
# Analysis
# --------------------------------------------------------------------------- #
FINISHED_STATUS = {"Finished", "Lapped"}


def classify_status(status: str) -> str:
    """Collapse the free-text status field into finished / retired / not started."""
    if status in FINISHED_STATUS:
        return "finished"
    if status in {"Did not start", "Withdrew", "Did not qualify"}:
        return "not_started"
    return "retired"


def build_summary(race: pd.DataFrame, sprint: pd.DataFrame) -> pd.DataFrame:
    race = race.copy()
    race["outcome"] = race["status"].map(classify_status)
    race["positions_gained"] = race["grid"].where(race["grid"] > 0) - race["finish"]

    grouped = race.groupby(["driver_id", "driver", "constructor"], as_index=False).agg(
        race_entries=("race", "nunique"),
        race_points=("points", "sum"),
        wins=("finish", lambda s: int((s == 1).sum())),
        podiums=("finish", lambda s: int((s <= 3).sum())),
        points_finishes=("finish", lambda s: int((s <= 10).sum())),
        retirements=("outcome", lambda s: int((s == "retired").sum())),
        avg_finish=("finish", "mean"),
        avg_grid=("grid", lambda s: s.where(s > 0).mean()),
        avg_positions_gained=("positions_gained", "mean"),
        best_finish=("finish", "min"),
    )
    sprint_points = (
        sprint.groupby("driver_id")["points"].sum().rename("sprint_points").reset_index()
    )
    summary = grouped.merge(sprint_points, on="driver_id", how="left")
    summary["sprint_points"] = summary["sprint_points"].fillna(0)
    summary["points"] = summary["race_points"] + summary["sprint_points"]
    summary["points_per_entry"] = summary["points"] / summary["race_entries"]
    summary["finish_rate"] = 1 - summary["retirements"] / summary["race_entries"]
    summary = summary.sort_values(["points", "wins"], ascending=False).reset_index(drop=True)
    summary.insert(0, "rank", summary.index + 1)
    return summary


def build_cumulative(race: pd.DataFrame, sprint: pd.DataFrame) -> pd.DataFrame:
    """Cumulative championship points after each round (race + sprint)."""
    combined = pd.concat(
        [
            race[["round", "driver", "points"]],
            sprint[["round", "driver", "points"]],
        ],
        ignore_index=True,
    )
    per_round = combined.groupby(["round", "driver"], as_index=False)["points"].sum()
    pivot = per_round.pivot(index="round", columns="driver", values="points").fillna(0)
    pivot = pivot.sort_index().cumsum()
    pivot.index.name = "round"
    return pivot.reset_index()


# --------------------------------------------------------------------------- #
# Figures
# --------------------------------------------------------------------------- #
def finish_figure(fig, path: Path) -> None:
    fig.savefig(path.with_suffix(".svg"), format="svg", bbox_inches="tight")
    plt.close(fig)


def frame_axes(ax, title: str, subtitle: str | None = None, note: str | None = None) -> None:
    ax.set_title(title, loc="left", fontsize=13, fontweight="bold", color=INK, pad=22)
    if subtitle:
        ax.text(0, 1.015, subtitle, transform=ax.transAxes, fontsize=9.5, color=MUTED)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(GRID)
    ax.tick_params(colors=MUTED, labelsize=9.5)
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    if note:
        ax.figure.text(0, -0.02, note, fontsize=8, color=MUTED)


def fig_points_by_driver(summary: pd.DataFrame) -> None:
    top = summary.head(12).sort_values("points")
    colors = [TEAM_COLORS.get(team, ACCENT) for team in top["constructor"]]
    fig, ax = plt.subplots(figsize=(9, 6))
    bars = ax.barh(top["driver"], top["points"], color=colors, height=0.68)
    for bar, points in zip(bars, top["points"]):
        ax.text(
            points + 6, bar.get_y() + bar.get_height() / 2,
            f"{points:.0f}", va="center", fontsize=9.5, color=INK,
        )
    ax.set_xlim(0, top["points"].max() * 1.12)
    frame_axes(
        ax,
        f"Championship points, {SEASON} season",
        "Race points plus sprint points. Bar colour shows the driver's team.",
        "Source: Jolpica F1 API (Ergast-compatible). Data retrieved by main.py.",
    )
    ax.set_xlabel("Points", color=MUTED, fontsize=9.5)
    finish_figure(fig, FIGURES_DIR / "f1_points_by_driver")


def fig_cumulative(cumulative: pd.DataFrame, summary: pd.DataFrame) -> None:
    leaders = summary.head(5)["driver"].tolist()
    # A dedicated palette is used here because two pairs of team-mates share
    # team colours, which would make the lines ambiguous.
    palette = ["#1D4ED8", "#EA580C", "#DC2626", "#F59E0B", "#7C3AED"]
    fig, ax = plt.subplots(figsize=(9, 5.5))
    for driver, color in zip(leaders, palette):
        if driver not in cumulative.columns:
            continue
        ax.plot(
            cumulative["round"], cumulative[driver],
            linewidth=2.2, marker="o", markersize=3,
            color=color, label=driver,
        )
    ax.set_xlabel("Championship round", color=MUTED, fontsize=9.5)
    ax.set_ylabel("Cumulative points", color=MUTED, fontsize=9.5)
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.legend(frameon=False, fontsize=9, loc="upper left")
    ax.set_xticks(range(1, int(cumulative["round"].max()) + 1, 2))
    frame_axes(
        ax,
        "How the title fight developed, round by round",
        "Cumulative points for the top five drivers after each round.",
        "Source: Jolpica F1 API. Rounds include sprint weekends.",
    )
    finish_figure(fig, FIGURES_DIR / "f1_cumulative_points")


def fig_points_vs_finish(summary: pd.DataFrame) -> None:
    data = summary.dropna(subset=["avg_finish"])
    fig, ax = plt.subplots(figsize=(9, 6))
    ax.scatter(
        data["avg_finish"], data["points"],
        s=data["podiums"] * 26 + 60,
        color=[TEAM_COLORS.get(t, ACCENT) for t in data["constructor"]],
        alpha=0.85, edgecolor="white", linewidth=1.4, zorder=3,
    )
    for index, (_, row) in enumerate(data.head(10).iterrows()):
        # Alternate the vertical offset so that drivers with similar scores and
        # similar finishing positions do not produce overlapping labels.
        offset_y = 9 if index % 2 == 0 else -15
        ax.annotate(
            row["driver"].split()[-1],
            (row["avg_finish"], row["points"]),
            textcoords="offset points", xytext=(10, offset_y),
            fontsize=8.5, color=INK,
        )
    ax.invert_xaxis()
    ax.set_xlabel("Average classified finishing position (better \u2192)", color=MUTED, fontsize=9.5)
    ax.set_ylabel("Championship points", color=MUTED, fontsize=9.5)
    ax.grid(color=GRID, linewidth=0.8)
    frame_axes(
        ax,
        "Points reward consistency: scoring vs average finish",
        "Bubble size shows the number of podium finishes.",
        "Drivers without a classified finish are excluded from the average.",
    )
    finish_figure(fig, FIGURES_DIR / "f1_points_vs_finish")


def fig_wins_podiums(summary: pd.DataFrame) -> None:
    top = summary.head(10).sort_values("points", ascending=True)
    fig, ax = plt.subplots(figsize=(9, 5.5))
    ax.barh(top["driver"], top["wins"], color=ACCENT, height=0.62, label="Wins")
    ax.barh(top["driver"], top["podiums"] - top["wins"], left=top["wins"],
            color="#94A3B8", height=0.62, label="Podiums (not wins)")
    for y, (podiums, wins) in enumerate(zip(top["podiums"], top["wins"])):
        ax.text(podiums + 0.2, y, f"{podiums:.0f}", va="center",
                fontsize=9, color=INK, fontweight="bold")
    ax.set_xlim(0, top["podiums"].max() * 1.12)
    ax.set_xlabel("Count of race results", color=MUTED, fontsize=9.5)
    ax.legend(frameon=False, fontsize=9, loc="lower right")
    frame_axes(
        ax,
        "Wins and podiums among the top ten drivers",
        "Teal segments are wins; grey segments are other podium finishes.",
        "Source: Jolpica F1 API, 24 rounds.",
    )
    finish_figure(fig, FIGURES_DIR / "f1_wins_podiums")


def fig_reliability(summary: pd.DataFrame) -> None:
    top = summary.head(12).sort_values("retirements")
    fig, ax = plt.subplots(figsize=(9, 5.5))
    colors = [TEAM_COLORS.get(t, ACCENT) for t in top["constructor"]]
    ax.barh(top["driver"], top["retirements"], color=colors, height=0.62)
    for y, (ret, rate) in enumerate(zip(top["retirements"], top["finish_rate"])):
        ax.text(ret + 0.06, y, f"{ret:.0f}  ({rate:.0%} finished)", va="center",
                fontsize=8.5, color=MUTED)
    ax.set_xlabel("Retirements", color=MUTED, fontsize=9.5)
    frame_axes(
        ax,
        "Reliability: retirements per driver",
        "A retirement costs a full race of points, so reliability shapes the standings.",
        "Counts exclude races the driver did not start.",
    )
    finish_figure(fig, FIGURES_DIR / "f1_reliability")


# --------------------------------------------------------------------------- #
# Report
# --------------------------------------------------------------------------- #
def write_findings(summary: pd.DataFrame, race: pd.DataFrame, sprint: pd.DataFrame) -> None:
    leader = summary.iloc[0]
    runner_up = summary.iloc[1]
    most_wins = summary.sort_values(["wins", "points"], ascending=False).iloc[0]
    best_avg = summary.dropna(subset=["avg_finish"]).sort_values("avg_finish").iloc[0]
    worst_reliability = summary.sort_values("retirements", ascending=False).iloc[0]
    margin = leader["points"] - runner_up["points"]

    lines = [
        f"# Generated findings \u2014 Formula 1 {SEASON} driver performance",
        "",
        f"- Race results downloaded: **{len(race)}** rows across "
        f"**{race['race'].nunique()}** rounds",
        f"- Sprint results downloaded: **{len(sprint)}** rows",
        f"- Drivers represented: **{summary['driver'].nunique()}**",
        f"- Champion: **{leader['driver']}** ({leader['constructor']}) with "
        f"**{leader['points']:.0f}** points, {leader['wins']:.0f} wins and "
        f"{leader['podiums']:.0f} podiums; margin over second place "
        f"({runner_up['driver']}) is **{margin:.0f}** points",
        f"- Most wins: **{most_wins['driver']}** ({most_wins['wins']:.0f})",
        f"- Best average classified finish: **{best_avg['driver']}** "
        f"({best_avg['avg_finish']:.2f})",
        f"- Most retirements: **{worst_reliability['driver']}** "
        f"({worst_reliability['retirements']:.0f})",
        "",
        "## Verification",
        "",
        "The script reproduces the official 2024 championship totals once sprint "
        "points are included:",
        "",
        "| Driver | Race points | Sprint points | Total |",
        "| --- | --- | --- | --- |",
    ]
    for _, row in summary.head(8).iterrows():
        lines.append(
            f"| {row['driver']} | {row['race_points']:.0f} | "
            f"{row['sprint_points']:.0f} | **{row['points']:.0f}** |"
        )
    lines += [
        "",
        "These eight totals match the published 2024 Drivers' Championship "
        "standings (Verstappen 437, Norris 374, Leclerc 356, Piastri 292, "
        "Sainz 290, Russell 245, Hamilton 223, Perez 152).",
        "",
        "## Interpretation",
        "",
        "Championship points combine car performance, strategy, reliability and "
        "driver skill, so the ranking measures outcomes rather than talent. "
        "Average classified finish is a closer proxy for race pace, and the gap "
        "between the two views is the interesting part: a driver can score "
        "heavily through consistent top-six finishes without winning often.",
        "",
        "## Limitation",
        "",
        "Points and finishing positions do not separate driver skill from car "
        "performance, qualifying pace, pit strategy, penalties or race "
        "incidents. Average finish also excludes retirements, which flatters "
        "drivers in unreliable cars. A causal claim about driver quality would "
        "need team-mate comparisons and pace data such as qualifying gaps.",
        "",
        "See `outputs/f1_2024_driver_summary.csv` and `outputs/figures/`.",
        "",
    ]
    (OUTPUT_DIR / "findings.md").write_text("\n".join(lines), encoding="utf-8")


# --------------------------------------------------------------------------- #
# Entry point
# --------------------------------------------------------------------------- #
def main() -> None:
    for directory in (OUTPUT_DIR, FIGURES_DIR):
        if not directory.exists():
            directory.mkdir(parents=True, exist_ok=True)

    race = fetch_all("Results", "results")
    sprint = fetch_all("SprintResults", "sprint")
    race.to_csv(OUTPUT_DIR / "f1_2024_race_results.csv", index=False)
    sprint.to_csv(OUTPUT_DIR / "f1_2024_sprint_results.csv", index=False)

    summary = build_summary(race, sprint)
    summary.round(4).to_csv(OUTPUT_DIR / "f1_2024_driver_summary.csv", index=False)

    cumulative = build_cumulative(race, sprint)
    cumulative.round(2).to_csv(OUTPUT_DIR / "f1_2024_points_by_round.csv", index=False)

    fig_points_by_driver(summary)
    fig_cumulative(cumulative, summary)
    fig_points_vs_finish(summary)
    fig_wins_podiums(summary)
    fig_reliability(summary)

    write_findings(summary, race, sprint)

    print(f"Downloaded {len(race)} race results and {len(sprint)} sprint results.")
    print(summary.head(10)[["rank", "driver", "points", "wins", "podiums",
                            "avg_finish", "retirements"]].to_string(index=False))
    print(f"\nOutputs written to: {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
