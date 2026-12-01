# data-science-project

Two reproducible sports-analytics projects in Python, built for my data science
portfolio (CISC7204, University of Macau).

**Portfolio website:** <https://jiangruoxun.github.io/data-science-portfolio/>

| Project | Question | Data | Status |
| --- | --- | --- | --- |
| [Formula 1 2024 driver performance](f1_2024_driver_performance/) | How did drivers differ in scoring, race pace and reliability? | Jolpica F1 API (24 rounds, 479 race results + 120 sprint results) | Completed |
| [San Jose Sharks 2024-25 season](san_jose_sharks_2024_25/) | How did the Sharks' results and scoring change over the season? | NHL public web API (82 regular-season games) | Completed |

Both projects follow the same structure so that they can be read, run and checked
in the same way: a single `main.py`, pinned dependencies, CSV outputs, a generated
findings report and five vector figures.

---

## Repository structure

```
data-science-project/
├── README.md                      this file
├── requirements.txt               pinned dependencies for both projects
├── run_all.py                     runs both analyses in sequence
├── Makefile                       shortcuts: make all / make f1 / make sharks
├── LICENSE                        MIT (code only; data belongs to its providers)
├── .gitignore
│
├── f1_2024_driver_performance/
│   ├── README.md                  research question, methods, findings, limitations
│   ├── main.py                    the whole pipeline, top to bottom
│   ├── requirements.txt
│   └── outputs/
│       ├── f1_2024_race_results.csv
│       ├── f1_2024_sprint_results.csv
│       ├── f1_2024_driver_summary.csv
│       ├── f1_2024_points_by_round.csv
│       ├── findings.md            generated report (with verification table)
│       └── figures/               5 SVG figures
│
└── san_jose_sharks_2024_25/
    ├── README.md
    ├── main.py
    ├── requirements.txt
    └── outputs/
        ├── sharks_2024_25_games.csv
        ├── sharks_monthly_summary.csv
        ├── sharks_rolling_form.csv
        ├── findings.md
        └── figures/               5 SVG figures
```

---

## Quick start

```bash
git clone https://github.com/JIANGRUOXUN/data-science-project.git
cd data-science-project

python -m venv .venv
source .venv/bin/activate           # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python run_all.py                   # both projects, about 20 seconds
# or run one at a time:
python f1_2024_driver_performance/main.py
python san_jose_sharks_2024_25/main.py
```

An internet connection is required: both scripts download their data from a
public API on every run, and then write their own CSV, Markdown and SVG outputs.

Each project's `README.md` documents its own question, methods, findings,
limitations and verification check in detail.

---

## How reproducibility is handled

| Practice | Where |
| --- | --- |
| Pinned dependency ranges | `requirements.txt` in the root and in each project |
| No credentials in the repository | Both APIs are public and keyless; no `.env` file, no keys, no personal data |
| Deterministic outputs | No random sampling; the same API response always produces the same figures |
| Data provenance | Every README states the endpoint, the access conditions and the permission terms |
| Verification step | Each run regenerates a findings report that is compared with the official standings |
| Vector figures | SVG output stays sharp in the README and on the portfolio site |

---

## Data sources

- **Formula 1:** [Jolpica F1 API](https://github.com/jolpica/jolpica-f1), an
  open-source Ergast-compatible API. Free for non-commercial and educational use
  with attribution.
- **NHL:** the public web API (`api-web.nhle.com`), used here for non-commercial
  educational analysis of publicly published game results.

Neither provider endorses this work. Cached CSV files in `outputs/` exist so the
analysis can be inspected without re-downloading; they are not presented as an
original dataset. See each project README for the full permissions note.

---

## License

The **code** in this repository is released under the MIT License (see
`LICENSE`). The **data** is not covered by that license and remains subject to
the terms of the providers above.

---

## What I would improve next

1. Add a small test file that checks the aggregation logic (points, W/OTL/L
   classification) against a handful of hand-verified rows.
2. Compare team-mates in F1 to separate the driver effect from the car effect.
3. Add expected-goals data to the hockey project, so that performance is
   measured by chance quality rather than goals alone.

---

*Author: Ruoxun Jiang · CISC7204, University of Macau · Last updated December 2026*
