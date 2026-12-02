import pandas as pd

def clean_agent_data(txns, agents):
    """Return (cleaned transactions, audit log).

    Keeps first txn_id; normalizes txn_type; parses amounts and dates; median-imputes
    invalid amounts with a flag; flags IQR outliers without deleting them; left-joins
    county to retain transactions for unknown agents.
    """
    df = txns.copy()
    log = []

    def record(rule, count, decision):
        log.append({"rule": rule, "rows_affected": int(count), "decision": decision})

    before = len(df)
    duplicate = df.duplicated("txn_id", keep="first")
    df = df.loc[~duplicate].copy()
    record("Duplicate txn_id", duplicate.sum(),
           f"Removed duplicates, kept first occurrence ({before} -> {len(df)} rows).")

    labels = df["txn_type"].astype("string").str.strip().str.lower()
    df["txn_type"] = labels.map({"deposit": "Deposit", "withdrawal": "Withdrawal"})
    record("Transaction type normalization", df["txn_type"].isna().sum(),
           "Trimmed whitespace and normalized case; unexpected labels remain missing for review.")

    amounts = pd.to_numeric(df["amount"], errors="coerce")
    missing = amounts.isna()
    median = amounts.dropna().median()
    df["amount_imputed"] = missing
    df["amount"] = amounts.fillna(median)
    record("Missing/invalid amounts", missing.sum(),
           f"Imputed with valid-amount median {median:.2f}; flagged imputed rows.")

    df["txn_date"] = pd.to_datetime(
        df["txn_date"].astype("string").str.replace("/", "-", regex=False),
        errors="coerce", format="%Y-%m-%d"
    )
    record("Date parsing", df["txn_date"].isna().sum(),
           "Normalized slash separators; unparseable dates remain missing.")

    q1, q3 = df["amount"].quantile([0.25, 0.75])
    iqr = q3 - q1
    low, high = q1 - 1.5 * iqr, q3 + 1.5 * iqr
    df["is_outlier"] = (df["amount"] < low) | (df["amount"] > high)
    record("IQR amount outliers", df["is_outlier"].sum(),
           f"Flagged outside [{low:.2f}, {high:.2f}]; retained for review.")

    merged = df.merge(agents[["agent_id", "county"]], on="agent_id",
                      how="left", validate="many_to_one")
    record("Unknown agent references", merged["county"].isna().sum(),
           "Left join preserves unmatched transactions with county missing.")
    return merged, pd.DataFrame(log)
