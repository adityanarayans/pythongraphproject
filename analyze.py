import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).parent
RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"


def load_csv(path):
    try:
        return pd.read_csv(path)
    except FileNotFoundError:
        print(f"File not found: {path}")
        raise


def main():
    print("Loading cleaned datasets...")

    customers = load_csv(PROCESSED_DIR / "customers_clean.csv")
    orders = load_csv(PROCESSED_DIR / "orders_clean.csv")
    products = load_csv(RAW_DIR / "products.csv")

    # ----------------------------
    # MERGING
    # ----------------------------

    orders_with_customers = pd.merge(
        orders,
        customers,
        on="customer_id",
        how="left"
    )

    full_data = pd.merge(
        orders_with_customers,
        products,
        left_on="product",
        right_on="product_name",
        how="left"
    )

    missing_customers = full_data["name"].isna().sum()
    missing_products = full_data["product_name"].isna().sum()

    print(f"Orders with no matching customer: {missing_customers}")
    print(f"Orders with no matching product: {missing_products}")

    # ----------------------------
    # MONTHLY REVENUE
    # ----------------------------

    monthly_revenue = (
        full_data[full_data["status"] == "completed"]
        .groupby("order_year_month")["amount"]
        .sum()
        .reset_index()
    )

    monthly_revenue.to_csv(PROCESSED_DIR / "monthly_revenue.csv", index=False)

    # ----------------------------
    # TOP CUSTOMERS
    # ----------------------------

    top_customers = (
        full_data[full_data["status"] == "completed"]
        .groupby(["customer_id", "name", "region"])["amount"]
        .sum()
        .reset_index()
        .rename(columns={"amount": "total_spend"})
        .sort_values("total_spend", ascending=False)
        .head(10)
    )

    # ----------------------------
    # CHURN FLAG (90 days rule)
    # ----------------------------

    full_data["order_date"] = pd.to_datetime(full_data["order_date"])
    latest_date = full_data["order_date"].max()

    last_completed = (
        full_data[full_data["status"] == "completed"]
        .groupby("customer_id")["order_date"]
        .max()
        .reset_index()
    )

    last_completed["churned"] = (
        (latest_date - last_completed["order_date"]).dt.days > 90
    )

    top_customers = pd.merge(
        top_customers,
        last_completed[["customer_id", "churned"]],
        on="customer_id",
        how="left"
    )

    top_customers.to_csv(PROCESSED_DIR / "top_customers.csv", index=False)

    # ----------------------------
    # CATEGORY PERFORMANCE
    # ----------------------------

    category_perf = (
        full_data[full_data["status"] == "completed"]
        .groupby("category")
        .agg(
            total_revenue=("amount", "sum"),
            average_order_value=("amount", "mean"),
            number_of_orders=("order_id", "count")
        )
        .reset_index()
    )

    category_perf.to_csv(PROCESSED_DIR / "category_performance.csv", index=False)

    # ----------------------------
    # REGIONAL ANALYSIS
    # ----------------------------

    regional_analysis = (
        full_data[full_data["status"] == "completed"]
        .groupby("region")
        .agg(
            number_of_customers=("customer_id", "nunique"),
            number_of_orders=("order_id", "count"),
            total_revenue=("amount", "sum")
        )
        .reset_index()
    )

    regional_analysis["average_revenue_per_customer"] = (
        regional_analysis["total_revenue"] /
        regional_analysis["number_of_customers"]
    )

    regional_analysis.to_csv(PROCESSED_DIR / "regional_analysis.csv", index=False)

    print("\nAnalysis completed successfully.")


if __name__ == "__main__":
    main()