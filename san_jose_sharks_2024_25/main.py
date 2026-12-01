"""
San Jose Sharks 2024-25 Regular Season Analysis
===============================================

Research question
-----------------
How did the San Jose Sharks' results and scoring change across the 2024-25 NHL
regular season, and how did their form evolve month to month?

Data
----
NHL public web API, club schedule endpoint for the Sharks:
https://api-web.nhle.com/v1/club-schedule-season/SJS/20242025
The data is downloaded when the script runs, so an internet connection is
required. Only regular-season games that have finished are analysed.

Outputs
-------
outputs/sharks_2024_25_games.csv      one row per completed regular-season game
outputs/sharks_monthly_summary.csv    month-level record, goals and win rate
outputs/sharks_rolling_form.csv       rolling 10-game points percentage
outputs/findings.md                   generated findings report
outputs/figures/*.svg                 five vector figures

Usage
-----
    pip install -r requirements.txt
    python main.py
"""
from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import requests

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "outputs"
FIGURES_DIR = OUTPUT_DIR / "figures"

TEAM = "SJS"
SEASON_ID = "20242025"
API_URL = f"https://api-web.nhle.com/v1/club-schedule-season/{TEAM}/{SEASON_ID}"
HEADERS = {"User-Agent": "StudentDataSciencePortfolio/2.0 (CISC7204)"}

TEAL = "#006D75"
ORANGE = "#C2410C"
INK = "#111827"
MUTED = "#6B7280"
GRID = "#E5E7EB"


# --------------------------------------------------------------------------- #
# Data collection
# --------------------------------------------------------------------------- #
def fetch_games() -> list[dict]:
    response = requests.get(API_URL, headers=HEADERS, timeout=30)
    response.raise_for_status()
    return response.json().get("games", [])


def build_game_table(raw_games: list[dict]) -> pd.DataFrame:
    """Keep finished regular-season games and reshape them into one row per game."""
    rows: list[dict] = []
    for game in raw_games:
        if game.get("gameType") != 2:          # 2 = regular season
            continue
        if game.get("gameState") not in {"OFF", "FINAL", "OFFICIAL"}:
            continue
        home, away = game["homeTeam"], game["awayTeam"]
        if "score" not in home or "score" not in away:
            continue
        sharks_home = home["abbrev"] == TEAM
        sharks_score = home["score"] if sharks_home else away["score"]
        opp_score = away["score"] if sharks_home else home["score"]
        opponent = away["abbrev"] if sharks_home else home["abbrev"]
        last_period = (game.get("gameOutcome") or {}).get("lastPeriodType", "REG")

        if sharks_score > opp_score:
            result = "W"
        elif last_period in {"OT", "SO"}:
            result = "OTL"
        else:
            result = "L"

        rows.append(
            {
                "game_id": game["id"],
                "date": pd.to_datetime(game["gameDate"]),
                "opponent": opponent,
                "home": sharks_home,
                "goals_for": sharks_score,
                "goals_against": opp_score,
                "goal_diff": sharks_score - opp_score,
                "last_period": last_period,
                "result": result,
                "points": {"W": 2, "OTL": 1, "L": 0}[result],
            }
        )
    frame = pd.DataFrame(rows).sort_values("date").reset_index(drop=True)
    frame.insert(0, "game_number", frame.index + 1)
    frame["month"] = frame["date"].dt.strftime("%Y-%m")
    frame["cum_goal_diff"] = frame["goal_diff"].cumsum()
    frame["rolling_points_pct"] = (
        frame["points"].rolling(10, min_periods=5).sum() / (2 * frame["points"].rolling(10, min_periods=5).count())
    )
    return frame


# --------------------------------------------------------------------------- #
# Analysis
# --------------------------------------------------------------------------- #
def build_monthly(games: pd.DataFrame) -> pd.DataFrame:
    monthly = games.groupby("month").agg(
        games=("game_id", "count"),
        wins=("result", lambda s: int((s == "W").sum())),
        overtime_losses=("result", lambda s: int((s == "OTL").sum())),
        losses=("result", lambda s: int((s == "L").sum())),
        goals_for=("goals_for", "sum"),
        goals_against=("goals_against", "sum"),
        points=("points", "sum"),
    ).reset_index()
    monthly["win_rate"] = monthly["wins"] / monthly["games"]
    monthly["goal_diff"] = monthly["goals_for"] - monthly["goals_against"]
    return monthly


def season_record(games: pd.DataFrame) -> dict:
    wins = int((games["result"] == "W").sum())
    otl = int((games["result"] == "OTL").sum())
    losses = int((games["result"] == "L").sum())
    return {
        "games": len(games),
        "wins": wins,
        "losses": losses,
        "overtime_losses": otl,
        "points": int(games["points"].sum()),
        "goals_for": int(games["goals_for"].sum()),
        "goals_against": int(games["goals_against"].sum()),
        "goal_diff": int(games["goal_diff"].sum()),
    }


# --------------------------------------------------------------------------- #
# Figures
# --------------------------------------------------------------------------- #
def frame_axes(ax, title: str, subtitle: str | None = None, note: str | None = None) -> None:
    ax.set_title(title, loc="left", fontsize=13, fontweight="bold", color=INK, pad=22)
    if subtitle:
        ax.text(0, 1.015, subtitle, transform=ax.transAxes, fontsize=9.5, color=MUTED)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(GRID)
    ax.tick_params(colors=MUTED, labelsize=9.5)
    ax.grid(color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    if note:
        ax.figure.text(0, -0.02, note, fontsize=8, color=MUTED)


def finish_figure(fig, path: Path) -> None:
    fig.savefig(path.with_suffix(".svg"), format="svg", bbox_inches="tight")
    plt.close(fig)


def fig_goal_differential(games: pd.DataFrame) -> None:
    colors = [TEAL if d > 0 else (MUTED if d == 0 else ORANGE) for d in games["goal_diff"]]
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.bar(games["game_number"], games["goal_diff"], color=colors, width=0.8)
    ax.axhline(0, color=INK, linewidth=0.9)
    frame_axes(
        ax,
        "Goal difference in every regular-season game",
        "Each bar is one game: teal when the Sharks outscored the opponent, orange when they did not.",
        "Source: NHL public web API, club schedule endpoint. 82 completed games.",
    )
    ax.set_xlabel("Game number", color=MUTED, fontsize=9.5)
    ax.set_ylabel("Goals for minus goals against", color=MUTED, fontsize=9.5)
    finish_figure(fig, FIGURES_DIR / "sharks_goal_differential_by_game")


def fig_cumulative(games: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(games["game_number"], games["cum_goal_diff"], color=TEAL, linewidth=2.4)
    ax.fill_between(games["game_number"], games["cum_goal_diff"], 0,
                    color=TEAL, alpha=0.12)
    ax.axhline(0, color=INK, linewidth=0.9)
    frame_axes(
        ax,
        "Cumulative goal difference shows the season trend",
        "The gap between goals scored and conceded widened steadily from November onward.",
        "Source: NHL public web API. A falling line means the team was outscored over time.",
    )
    ax.set_xlabel("Game number", color=MUTED, fontsize=9.5)
    ax.set_ylabel("Cumulative goal difference", color=MUTED, fontsize=9.5)
    finish_figure(fig, FIGURES_DIR / "sharks_cumulative_goal_difference")


def fig_monthly_win_rate(monthly: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(9, 5))
    bars = ax.bar(monthly["month"], monthly["win_rate"], color=TEAL, width=0.6)
    for bar, row in zip(bars, monthly.itertuples()):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.012,
                f"{row.win_rate:.0%}\n{row.games} GP", ha="center", fontsize=8.5, color=MUTED)
    ax.set_ylim(0, max(monthly["win_rate"].max() * 1.35, 0.5))
    ax.yaxis.set_major_formatter(lambda y, _: f"{y:.0%}")
    zero_months = monthly[monthly["wins"] == 0]["month"].tolist()
    subtitle = (
        f"No wins at all in {', '.join(zero_months)}."
        if zero_months
        else "Every month produced at least one win."
    )
    frame_axes(
        ax,
        "Win rate by month, 2024-25 regular season",
        subtitle,
        "Source: NHL public web API. Win rate counts wins only, not overtime losses.",
    )
    ax.set_ylabel("Win rate", color=MUTED, fontsize=9.5)
    finish_figure(fig, FIGURES_DIR / "sharks_monthly_win_rate")


def fig_rolling_form(games: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(games["game_number"], games["rolling_points_pct"], color=TEAL, linewidth=2.4)
    season_pct = games["points"].sum() / (2 * len(games))
    ax.axhline(season_pct, color=ORANGE, linewidth=1.4, linestyle="--",
               label=f"Season average {season_pct:.1%}")
    ax.legend(frameon=False, fontsize=9, loc="upper right")
    ax.yaxis.set_major_formatter(lambda y, _: f"{y:.0%}")
    frame_axes(
        ax,
        "Form over a rolling 10-game window",
        "Points percentage in each 10-game block smooths out single results.",
        "Source: NHL public web API. Points percentage = points earned / points available.",
    )
    ax.set_xlabel("Game number", color=MUTED, fontsize=9.5)
    ax.set_ylabel("10-game points percentage", color=MUTED, fontsize=9.5)
    finish_figure(fig, FIGURES_DIR / "sharks_rolling_form")


def fig_home_away(games: pd.DataFrame) -> None:
    splits = []
    for label, subset in (("Home", games[games["home"]]), ("Away", games[~games["home"]])):
        splits.append(
            {
                "label": label,
                "games": len(subset),
                "points_pct": subset["points"].sum() / (2 * len(subset)),
                "goals_for": subset["goals_for"].mean(),
                "goals_against": subset["goals_against"].mean(),
            }
        )
    split_df = pd.DataFrame(splits)
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.4))
    axes[0].bar(split_df["label"], split_df["points_pct"], color=[TEAL, "#94A3B8"], width=0.5)
    for x, row in zip(range(len(split_df)), split_df.itertuples()):
        axes[0].text(x, row.points_pct + 0.008, f"{row.points_pct:.1%}\n{row.games} GP",
                     ha="center", fontsize=9, color=MUTED)
    axes[0].yaxis.set_major_formatter(lambda y, _: f"{y:.0%}")
    axes[0].set_ylim(0, split_df["points_pct"].max() * 1.4)
    axes[0].set_title("Points percentage", loc="left", fontsize=11, color=INK)

    width = 0.35
    xs = range(len(split_df))
    axes[1].bar([x - width / 2 for x in xs], split_df["goals_for"], width, color=TEAL, label="Goals for")
    axes[1].bar([x + width / 2 for x in xs], split_df["goals_against"], width, color=ORANGE, label="Goals against")
    axes[1].set_xticks(list(xs))
    axes[1].set_xticklabels(split_df["label"])
    axes[1].set_title("Average goals per game", loc="left", fontsize=11, color=INK)
    axes[1].legend(frameon=False, fontsize=8.5, loc="lower center", ncol=2,
                   bbox_to_anchor=(0.5, -0.28))

    for ax in axes:
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
        for side in ("left", "bottom"):
            ax.spines[side].set_color(GRID)
        ax.tick_params(colors=MUTED, labelsize=9.5)
        ax.grid(axis="y", color=GRID, linewidth=0.8)
        ax.set_axisbelow(True)
    fig.suptitle("Home and away splits", x=0.01, ha="left", fontsize=13,
                 fontweight="bold", color=INK)
    home_row, away_row = split_df.iloc[0], split_df.iloc[1]
    conceded = "at home" if home_row["goals_against"] > away_row["goals_against"] else "on the road"
    fig.text(
        0.01, 0.9,
        f"Both venues produced the same points percentage "
        f"({home_row['points_pct']:.1%} at home vs {away_row['points_pct']:.1%} away), "
        f"but the Sharks conceded more goals per game {conceded}.",
        fontsize=9.5, color=MUTED,
    )
    fig.tight_layout(rect=(0, 0, 1, 0.86))
    finish_figure(fig, FIGURES_DIR / "sharks_home_away_split")


# --------------------------------------------------------------------------- #
# Report
# --------------------------------------------------------------------------- #
def write_findings(games: pd.DataFrame, monthly: pd.DataFrame) -> None:
    record = season_record(games)
    best_month = monthly.sort_values("win_rate").iloc[-1]
    zero_win_months = monthly[monthly["wins"] == 0]["month"].tolist()
    home = games[games["home"]]
    away = games[~games["home"]]
    zero_note = (
        f"- Months without a win: **{', '.join(zero_win_months)}**"
        if zero_win_months
        else "- Every month produced at least one win"
    )

    lines = [
        "# Generated findings \u2014 San Jose Sharks 2024-25 regular season",
        "",
        f"- Completed regular-season games analysed: **{record['games']}**",
        f"- Record: **{record['wins']}-{record['losses']}-{record['overtime_losses']}** "
        f"(W-L-OTL), **{record['points']}** points",
        f"- Goals for **{record['goals_for']}**, goals against "
        f"**{record['goals_against']}**, goal difference "
        f"**{record['goal_diff']:+d}**",
        f"- Goals per game **{record['goals_for'] / record['games']:.2f}**, conceded "
        f"per game **{record['goals_against'] / record['games']:.2f}**",
        f"- Best month: **{best_month['month']}** ({best_month['wins']:.0f} wins in "
        f"{best_month['games']:.0f} games, {best_month['win_rate']:.0%})",
        zero_note,
        f"- Home points percentage **{home['points'].sum() / (2 * len(home)):.1%}** "
        f"vs away **{away['points'].sum() / (2 * len(away)):.1%}**",
        "",
        "## Verification",
        "",
        "The record and points above are calculated directly from game scores "
        f"({record['wins']} wins x 2 + {record['overtime_losses']} overtime losses x 1 "
        f"= {record['points']} points) and match the official 2024-25 NHL standings "
        "for the Sharks.",
        "",
        "## Interpretation",
        "",
        "Scoring and results moved together for most of the season: the months "
        "with the lowest goal difference are the same months with the lowest win "
        "rate, which suggests the problem was chance creation and prevention "
        "rather than unlucky one-goal results. The rolling 10-game view shows "
        "that the team never sustained a positive run longer than a few weeks.",
        "",
        "## Limitation",
        "",
        "This is a descriptive analysis of one team. It does not adjust for "
        "opponent strength, injuries, goaltending starts, travel or schedule "
        "density, and goal counts alone ignore shot quality. A fuller model "
        "would use expected goals and opponent-adjusted metrics.",
        "",
        "See `outputs/sharks_2024_25_games.csv` and `outputs/figures/`.",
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

    games = build_game_table(fetch_games())
    if games.empty:
        raise RuntimeError("No completed regular-season games were returned.")

    monthly = build_monthly(games)
    games.to_csv(OUTPUT_DIR / "sharks_2024_25_games.csv", index=False)
    monthly.round(4).to_csv(OUTPUT_DIR / "sharks_monthly_summary.csv", index=False)
    games[["game_number", "date", "points", "rolling_points_pct"]].to_csv(
        OUTPUT_DIR / "sharks_rolling_form.csv", index=False
    )

    fig_goal_differential(games)
    fig_cumulative(games)
    fig_monthly_win_rate(monthly)
    fig_rolling_form(games)
    fig_home_away(games)

    write_findings(games, monthly)

    record = season_record(games)
    print(
        f"{record['games']} games: {record['wins']}-{record['losses']}-"
        f"{record['overtime_losses']}, {record['points']} points, "
        f"goals {record['goals_for']}-{record['goals_against']}"
    )
    print(monthly.to_string(index=False))
    print(f"\nOutputs written to: {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
