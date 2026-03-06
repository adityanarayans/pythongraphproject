import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).parent
RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"



# DATE PARSER (3 formats)

def parse_date(val):
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%m-%d-%Y"):
        try:
            return pd.to_datetime(val, format=fmt)
        except:
            continue
    return pd.NaT



# CLEAN CUSTOMERS

def clean_customers(df):
    print("\nCleaning customers...")

    rows_before = len(df)

    # Parse signup_date
    df["signup_date"] = df["signup_date"].apply(parse_date)

    # Remove duplicates (keep latest signup_date)
    df = df.sort_values("signup_date").drop_duplicates(
        subset="customer_id", keep="last"
    )

    # Lowercase email
    df["email"] = df["email"].str.lower()

    # Email validation
    df["is_valid_email"] = df["email"].apply(
        lambda x: isinstance(x, str) and "@" in x and "." in x
    )

    # Strip whitespace
    df["name"] = df["name"].str.strip()
    df["region"] = df["region"].str.strip()

    # Fill missing region
    df["region"] = df["region"].fillna("Unknown")

    rows_after = len(df)

    print(f"Rows before: {rows_before}")
    print(f"Rows after: {rows_after}")
    print(f"Duplicates removed: {rows_before - rows_after}")

    return df


# ----------------------------
# CLEAN ORDERS

def clean_orders(df):
    print("\nCleaning orders...")

    rows_before = len(df)

    # Parse order_date
    df["order_date"] = df["order_date"].apply(parse_date)

    # Drop rows where BOTH customer_id and order_id are null
    df = df.dropna(subset=["customer_id", "order_id"], how="all")

    # Fill missing amount with median grouped by product
    df["amount"] = df.groupby("product")["amount"].transform(
        lambda x: x.fillna(x.median())
    )

    # Normalize status
    status_map = {
        "done": "completed",
        "canceled": "cancelled",
        "complete": "completed",
        "refund": "refunded",
    }

    df["status"] = df["status"].str.lower().replace(status_map)

    # Add derived column
    df["order_year_month"] = df["order_date"].dt.strftime("%Y-%m")

    rows_after = len(df)

    print(f"Rows before: {rows_before}")
    print(f"Rows after: {rows_after}")

    return df



# MAIN
# ----------------------------
def main():
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    customers = pd.read_csv(RAW_DIR / "customers.csv")
    orders = pd.read_csv(RAW_DIR / "orders.csv")

    customers_clean = clean_customers(customers)
    orders_clean = clean_orders(orders)

    customers_clean.to_csv(PROCESSED_DIR / "customers_clean.csv", index=False)
    orders_clean.to_csv(PROCESSED_DIR / "orders_clean.csv", index=False)

    print("\nCleaning completed successfully.")


if __name__ == "__main__":
    main()