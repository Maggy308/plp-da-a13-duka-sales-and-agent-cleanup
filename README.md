# Duka Sales and Agent Cleanup

## Reproducible data generation
Run `python generate_data.py` from the repository root. It creates three raw CSVs using the fixed seeds from the assignment: Duka sales (seed 2026), agents and transactions (seed 44). Do not edit the generator's seeds or injected issues.

## Work products
- `duka_sales_exploration.ipynb`: sales inspection, derived fields, branch and product rankings, weekday/weekend comparison, monthly performance, and required filtered export.
- `agent_cleanup.ipynb`: raw-data audit, cleaning, validation, county/type and weekly summaries, and Data Quality Report.
- `cleaning_pipeline.py`: reusable cleaning function returning cleaned data and an audit log.
- `excel/duka_branch_summary.xlsx`: branch revenue using SUMIFS, region lookup using XLOOKUP, and branch/channel revenue cross-tab.
- `outputs/`: filtered Duka orders and cleaned agent transactions.

## Run
Install dependencies with `pip install -r requirements.txt`, then run `python generate_data.py`. Open the notebooks in Jupyter and run from top to bottom. The notebooks should be run from the repository root so relative file paths resolve.
