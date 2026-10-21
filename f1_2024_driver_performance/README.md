# F1 2024 Driver Performance Analysis

## Research question
Which drivers scored the most championship points in the 2024 Formula 1 season, and how does average classified finishing position compare with total points?

## Data source and permissions
- Source: [Jolpica F1 API](https://github.com/jolpica/jolpica-f1), an open-source, Ergast-compatible Formula 1 data API.
- API endpoint used by the script: `https://api.jolpi.ca/ergast/f1/2024/results.json`
- Review the provider's [repository and terms](https://github.com/jolpica/jolpica-f1) before redistribution. The project should cite the source and should not imply that Formula 1 endorses this analysis.
- The script retrieves data when it runs; an internet connection is required.

## Methods and tools
Python, pandas, requests, and Matplotlib. The script downloads paginated race-result records, cleans numeric fields, groups results by driver, and creates two charts.

## Visualizations
After running the script:
- `outputs/figures/top10_driver_points.png`
- `outputs/figures/top10_average_finish.png`

## How to run
1. Install Python 3.10 or newer.
2. Open a terminal in this folder.
3. Run `pip install -r requirements.txt`.
4. Run `python main.py`.
5. Open the generated CSV files, `outputs/findings.txt`, and PNG files in `outputs/figures/`.

## Key findings
The script calculates the highest points scorer and the driver with the most wins from the downloaded API data. In the 2024 season, Max Verstappen won the Drivers' Championship with 437 points. The generated report is the reproducible result to use in the portfolio; confirm its values after running the script.

## Limitation
Championship points and average finishing position do not isolate driver skill from car performance, qualifying, strategy, reliability, or race incidents. Average finish excludes results without a numeric classified position.

## Reproducibility
The script saves the retrieved dataset and driver-level summary as CSV files, plus a text report and two visualizations. API availability or response format may change over time.
