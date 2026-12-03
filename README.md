# Duka Sales & Agent Data Cleanup

This repository contains two reproducible analytics engagements: Duka Electronics sales analysis and mobile-money agent transaction data-quality remediation.

## Engagement 1 — Duka Electronics
The analysis covers 1,000 generated orders for January–June 2026. The notebook derives revenue, month, weekday, weekend status and Premium/Value price bands; ranks branches and products; compares weekday/weekend performance; identifies best/worst months; and exports Premium Online orders from Nairobi and Mombasa.

The notebook's **Executive Summary** section contains the five numerical findings for the sales review.

## Engagement 2 — Mobile-money agent network
The supplied generator creates 600 original transaction rows, injects 12 duplicate rows, and adds deliberate quality problems. The cleaning pipeline removes duplicate transaction IDs, standardises transaction types, parses amount/date fields, imputes missing or invalid amounts with a flag, flags IQR outliers without deleting them, and left-joins the agent register so unknown agents remain visible.

Expected row-count checkpoints before any additional invalid-type/date exclusions:
- Original generated transaction extract including injected duplicates: 612 rows.
- Unique transaction IDs after keeping the first duplicate: 600 rows.
- Unknown-agent counts should be read from the executed notebook because they are measured after deduplication.

## Files
- `generate_data.py`: both deterministic dataset generators (Duka seed 2026; agent seed 44).
- `duka_sales_exploration.ipynb`: Duka sales inspection, derived columns, analysis and executive summary.
- `excel/duka_branch_summary.xlsx`: branch revenue worksheet using SUMIFS, XLOOKUP region mapping and branch/channel revenue cross-tab.
- `outputs/premium_online_coast_capital.csv`: filtered Duka orders.
- `cleaning_pipeline.py`: reusable `clean_agent_data(txns, agents)` function returning the clean DataFrame and cleaning log.
- `agent_cleanup.ipynb`: audit table, cleaning, merge validation, county and weekly summaries, and Data Quality Report.
- `outputs/agent_transactions_clean.csv`: cleaned agent transactions.

## Regenerate raw data
Run from the repository root:

```bash
python -m pip install -r requirements.txt
python generate_data.py
```

This creates `duka_sales.csv`, `agents.csv` and `agent_transactions.csv`. These raw generated files are intentionally excluded from version control.

## Run notebooks
Open Jupyter from the repository root and run both notebooks from top to bottom. The agent notebook imports `clean_agent_data` from `cleaning_pipeline.py`.

## Data governance decisions
Missing and unparseable amounts are imputed using the median within transaction type and identified by `amount_imputed`; this preserves otherwise useful transaction records while making substitutions traceable. IQR outliers are flagged, not automatically deleted or capped. KES 250,000 transactions should be checked against source receipts, limits and agent records before any business adjustment. Unknown agent IDs are retained by a left join with a missing county and an `unknown_agent` flag pending register reconciliation.

If customer phone numbers were included, they would be personal data under the Kenya Data Protection Act 2019. They should be minimised, masked or tokenised in analytical outputs, encrypted in storage and transit, access-controlled, retained only as long as necessary, and never committed in public raw-data files.
