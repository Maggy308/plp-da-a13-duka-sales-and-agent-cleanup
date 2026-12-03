import pandas as pd
import numpy as np


def clean_agent_data(txns, agents):
    """Return (clean_df, log) after auditing, cleaning and joining agent data.

    Keeps the first transaction for each txn_id; normalises txn_type to Deposit
    or Withdrawal; converts amount and txn_date to numeric/ISO forms; median
    imputes missing or invalid amounts within transaction type and flags them;
    flags IQR outliers without deleting them; and left-joins the agent register
    so transactions for unknown agents are retained for investigation.
    """
    data = txns.copy()
    register = agents.copy()
    log = []

    def record(step, rows, detail):
        log.append({"step": step, "rows_affected": int(rows), "detail": detail})

    before = len(data)
    duplicate_mask = data.duplicated(subset="txn_id", keep="first")
    data = data.loc[~duplicate_mask].copy()
    record("Remove duplicate transaction IDs", duplicate_mask.sum(),
           f"Kept first occurrence; {before} -> {len(data)} rows")

    original_type = data["txn_type"].copy()
    normalised_type = original_type.astype("string").str.strip().str.lower()
    data["txn_type"] = normalised_type.map({
        "deposit": "Deposit",
        "withdrawal": "Withdrawal"
    })
    invalid_type = data["txn_type"].isna()
    changed_type = original_type.astype("string").ne(data["txn_type"].astype("string"))
    record("Standardise transaction type", changed_type.sum(),
           "Trimmed spaces and normalised case to exactly Deposit/Withdrawal")
    if invalid_type.any():
        data = data.loc[~invalid_type].copy()
        record("Remove unrecognised transaction types", invalid_type.sum(),
               "Removed rows with no recognised transaction type")

    numeric_amount = pd.to_numeric(data["amount"], errors="coerce")
    data["amount_imputed"] = numeric_amount.isna()
    data["amount"] = numeric_amount
    type_medians = data.groupby("txn_type")["amount"].transform("median")
    overall_median = data["amount"].median()
    data["amount"] = data["amount"].fillna(type_medians).fillna(overall_median)
    record("Impute missing or invalid amounts", data["amount_imputed"].sum(),
           "Median by txn_type; amount_imputed identifies every substituted value")

    raw_date = data["txn_date"].astype("string")
    standard_date = raw_date.str.replace("/", "-", regex=False)
    parsed_date = pd.to_datetime(standard_date, format="%Y-%m-%d", errors="coerce")
    bad_date = parsed_date.isna()
    record("Standardise and parse transaction dates",
           (raw_date.ne(standard_date).sum() + bad_date.sum()),
           "Converted slash separators to hyphens and parsed YYYY-MM-DD")
    data["txn_date"] = parsed_date
    data = data.loc[~bad_date].copy()

    q1 = data["amount"].quantile(0.25)
    q3 = data["amount"].quantile(0.75)
    iqr = q3 - q1
    lower_fence = q1 - 1.5 * iqr
    upper_fence = q3 + 1.5 * iqr
    data["is_outlier"] = data["amount"].lt(lower_fence) | data["amount"].gt(upper_fence)
    record("Flag IQR outliers", data["is_outlier"].sum(),
           f"Retained values outside {lower_fence:.2f} to {upper_fence:.2f}")

    register = register.drop_duplicates(subset="agent_id", keep="first")
    merged = data.merge(
        register[["agent_id", "county", "onboarded"]],
        on="agent_id",
        how="left",
        validate="many_to_one",
        indicator=True
    )
    unknown = merged["_merge"].eq("left_only")
    merged["unknown_agent"] = unknown
    record("Left-join agent register", unknown.sum(),
           "Unknown agent IDs retained with missing county/onboarded values")
    clean_df = merged.drop(columns="_merge")
    clean_df["txn_date"] = clean_df["txn_date"].dt.strftime("%Y-%m-%d")
    clean_df = clean_df.sort_values("txn_id").reset_index(drop=True)
    record("Final row count", 0, f"Returned {len(clean_df)} rows")
    return clean_df, pd.DataFrame(log)
