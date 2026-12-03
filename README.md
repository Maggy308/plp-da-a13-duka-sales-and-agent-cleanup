# Duka Sales & Agent Data Cleanup

Two reproducible analytics engagements: Duka Electronics sales analysis and mobile-money agent transaction quality remediation.

## Engagement 1 — Duka Electronics
The analysis covers 1,000 orders from January–June 2026 and derives revenue, month, weekday, weekend status and Premium/Value price bands.

**Executive Summary**
- Duka Electronics recorded **1,000 orders** worth **KES 71,792,500** during January–June 2026.
- **Nairobi** led branch revenue at **KES 26,106,100**, while **Eldoret** ranked last at **KES 8,844,200**.
- The top three products by revenue were **Laptop, Tablet, Phone**, while the top three by units were **Tablet, Laptop, Phone**.
- Weekend orders contributed **277 orders** and **KES 19,936,300**, compared with **723 weekday orders**.
- Monthly revenue peaked in **April** at **KES 13,518,300** and was lowest in **June** at **KES 10,903,400**, a **24.0%** difference relative to the worst month.

## Engagement 2 — Mobile-money agent network
The pipeline audits transaction uniqueness, consistency, validity, completeness, accuracy and agent-register referential integrity. It standardises transaction types and dates, median-imputes missing amounts with a flag, retains IQR outliers for review and left-joins the agent register.

- Raw transaction rows: **612**
- Duplicate transaction rows removed: **12**
- Clean transaction rows returned: **600**
- Transactions referencing unknown agents after deduplication: **7** (8 in the raw extract before duplicate removal)

## Files
- `generate_data.py`: both deterministic source generators (Duka seed 2026; agent seed 44).
- `duka_sales_exploration.ipynb`: sales inspection, derived columns, Tasks 3–8 and executive summary.
- `excel/duka_branch_summary.xlsx`: SUMIFS branch revenue, XLOOKUP region mapping and branch-by-channel revenue cross-tab.
- `outputs/premium_online_coast_capital.csv`: Premium Online Nairobi/Mombasa extract.
- `cleaning_pipeline.py`: reusable `clean_agent_data(txns, agents)` function returning the cleaned data and cleaning log.
- `agent_cleanup.ipynb`: audit table, cleaning, merge validation, county and weekly summaries, and one-page Data Quality Report.
- `outputs/agent_transactions_clean.csv`: cleaned transaction output.

## Regenerate the raw data
From the repository root:

```bash
python -m pip install -r requirements.txt
python generate_data.py
```

This creates `duka_sales.csv`, `agents.csv` and `agent_transactions.csv`. These raw generated files are intentionally excluded from version control.

## Run the notebooks
Open Jupyter from the repository root and run `duka_sales_exploration.ipynb` and `agent_cleanup.ipynb` from top to bottom. The second notebook imports the cleaning function from `cleaning_pipeline.py`.

## Spreadsheet reconciliation
The workbook's Branch Summary uses `SUMIFS` for revenue and `XLOOKUP` for the region. Its PivotTable worksheet contains the branch-by-channel revenue cross-tab. Formula totals are designed to reconcile to the pandas grand total of **KES 71,792,500**.

## Data governance decisions
Amounts missing or unparseable after numeric conversion are imputed using the median for their transaction type and marked `amount_imputed`. IQR outliers, including KES 250,000 values requiring investigation, are retained and flagged rather than deleted or capped. Unknown agent IDs are preserved by a left join, marked `unknown_agent`, and left without a county until the register is corrected. If customer phone numbers were present, they would be treated as personal data under the Kenya Data Protection Act 2019 and masked/tokenised, access-controlled, encrypted, retained only as necessary and excluded from public outputs.
