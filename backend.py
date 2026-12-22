import pandas as pd

SALES_PATH = "sample_data/sales_data.csv"
REQUIRED_COLUMNS = ["sale_id", "date", "product", "category",
                    "region", "quantity", "unit_price", "revenue"]


def load_sales(path):
    """Load a sales CSV or Excel file and validate it."""
    try:
        if str(path).lower().endswith((".xlsx", ".xls")):
            df = pd.read_excel(path)
        else:
            df = pd.read_csv(path)
    except Exception as e:
        raise ValueError(f"Could not read the sales file: {e}")

    if df.empty:
        raise ValueError("The sales file is empty.")

    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {', '.join(missing)}")

    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    for col in ["quantity", "unit_price", "revenue"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    bad = df[REQUIRED_COLUMNS].isna().any(axis=1)
    if bad.any():
        raise ValueError(f"{int(bad.sum())} row(s) have missing or invalid values.")
    return df


def check_revenue(df):
    """Revenue must equal quantity x unit_price on every row."""
    wrong = df[(df["quantity"] * df["unit_price"] - df["revenue"]).abs() > 0.01]
    return len(wrong) == 0, wrong


def analyse(df):
    """Mandatory metrics plus a monthly and category analysis."""
    by_product = df.groupby("product")["revenue"].sum().sort_values(ascending=False)
    by_region = df.groupby("region")["revenue"].sum().sort_values(ascending=False)
    monthly = df.groupby(df["date"].dt.to_period("M"))["revenue"].sum()
    by_category = df.groupby("category")["revenue"].sum().sort_values(ascending=False)
    return {
        "total_revenue": float(df["revenue"].sum()),
        "top_product": (by_product.index[0], float(by_product.iloc[0])),
        "top_region": (by_region.index[0], float(by_region.iloc[0])),
        "avg_revenue_per_record": float(df["revenue"].sum() / len(df)),
        "record_count": int(len(df)),
        "monthly": {str(k): float(v) for k, v in monthly.items()},
        "by_category": {k: float(v) for k, v in by_category.items()},
        "by_product": {k: float(v) for k, v in by_product.items()},
        "by_region": {k: float(v) for k, v in by_region.items()},
    }


if __name__ == "__main__":
    data = load_sales(SALES_PATH)
    ok, wrong = check_revenue(data)
    print("Revenue check passed:", ok)
    for key, value in analyse(data).items():
        print(key, "=", value)