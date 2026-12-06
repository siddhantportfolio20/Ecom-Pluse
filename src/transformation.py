
import pandas as pd
from pathlib import Path

from src.extraction import load_datasets


# Get the main EcomPulse project directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Location for processed datasets
PROCESSED_DATA_DIR = BASE_DIR / "data" / "processed"


def build_sales_dataset(dataframes):
    """
    Build a sales analytical dataset at order-item level.

    Grain: One row per order item.
    """

    orders = dataframes["orders"]
    order_items = dataframes["order_items"]
    customers = dataframes["customers"]

    # Join order items with order details
    sales_data = order_items.merge(
        orders,
        on="order_id",
        how="left",
        validate="many_to_one"
    )

    # Join customer information
    sales_data = sales_data.merge(
        customers[
            ["customer_id", "customer_unique_id", "customer_city", "customer_state"]
        ],
        on="customer_id",
        how="left",
        validate="many_to_one"
    )

    # Select relevant analytical columns
    sales_data = sales_data[
        [
            "order_id",
            "order_item_id",
            "customer_id",
            "customer_unique_id",
            "product_id",
            "seller_id",
            "order_status",
            "order_purchase_timestamp",
            "order_approved_at",
            "order_delivered_customer_date",
            "order_estimated_delivery_date",
            "price",
            "freight_value",
            "customer_city",
            "customer_state"
        ]
    ]

    # Validate row count
    if len(sales_data) != len(order_items):
        raise ValueError(
            "Row count mismatch: Sales dataset has unexpected row multiplication."
        )

    # Validate order-item uniqueness
    if sales_data.duplicated(
        subset=["order_id", "order_item_id"]
    ).any():
        raise ValueError(
            "Duplicate order-item records found in sales dataset."
        )

    return sales_data


def save_sales_dataset(sales_data):
    """
    Save the sales analytical dataset to processed data directory.
    """

    PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)

    output_file = PROCESSED_DATA_DIR / "sales_dataset.csv"

    sales_data.to_csv(output_file, index=False)

    print(f"Sales dataset saved to: {output_file}")
    print(f"Total records: {len(sales_data)}")
    print(f"Total columns: {len(sales_data.columns)}")


    
def build_payment_summary(dataframes):
    """
    Build a payment summary dataset at order level.

    Grain: One row per order.
    """

    payments = dataframes["order_payments"].copy()

    # Aggregate payment records at order level
    payment_summary = payments.groupby("order_id").agg(
        total_payment_value=("payment_value", "sum"),
        payment_record_count=("payment_value", "count"),
        payment_types=("payment_type", lambda x: ", ".join(sorted(x.dropna().unique()))),
        max_installments=("payment_installments", "max")
    ).reset_index()

    # Validate order-level uniqueness
    if payment_summary["order_id"].duplicated().any():
        raise ValueError("Duplicate order IDs found in payment summary.")

    return payment_summary


def save_payment_summary(payment_summary):
    """
    Save the payment summary dataset.
    """

    PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)

    output_file = PROCESSED_DATA_DIR / "payment_summary.csv"

    payment_summary.to_csv(output_file, index=False)

    print(f"\nPayment summary saved to: {output_file}")
    print(f"Total records: {len(payment_summary)}")
    print(f"Total columns: {len(payment_summary.columns)}")



def validate_payment_coverage(dataframes, payment_summary):
    """
    Identify orders that have no corresponding payment summary record.
    """

    orders = dataframes["orders"]

    missing_payment_orders = orders[
        ~orders["order_id"].isin(payment_summary["order_id"])
    ]

    print("\nPayment Coverage Validation")
    print("-------------------------")
    print(f"Total orders: {len(orders)}")
    print(f"Orders with payment records: {len(payment_summary)}")
    print(f"Orders without payment records: {len(missing_payment_orders)}")

    if len(missing_payment_orders) > 0:
        print("\nOrders without payment records:")
        print(
            missing_payment_orders[
                ["order_id", "order_status"]
            ].to_string(index=False)
        )

    return missing_payment_orders


def build_order_analytics_dataset(dataframes, payment_summary):
    """
    Build an order-level analytical dataset.

    Grain: One row per order.
    """

    orders = dataframes["orders"]
    order_items = dataframes["order_items"]
    customers = dataframes["customers"]

    # Aggregate order items at order level
    item_summary = order_items.groupby("order_id").agg(
        total_item_price=("price", "sum"),
        total_freight_value=("freight_value", "sum"),
        total_items=("order_item_id", "count")
    ).reset_index()

    # Merge item summary with orders
    order_analytics = orders.merge(
        item_summary,
        on="order_id",
        how="left",
        validate="one_to_one"
    )

    # Add customer information
    order_analytics = order_analytics.merge(
        customers[
            ["customer_id", "customer_unique_id", "customer_city", "customer_state"]
        ],
        on="customer_id",
        how="left",
        validate="many_to_one"
    )

    # Add payment summary
    order_analytics = order_analytics.merge(
        payment_summary,
        on="order_id",
        how="left",
        validate="one_to_one"
    )

    # Payment coverage indicator
    order_analytics["has_payment_record"] = (
        order_analytics["payment_record_count"].notna()
    )

    # Validate order-level uniqueness
    if order_analytics["order_id"].duplicated().any():
        raise ValueError(
            "Duplicate order IDs found in order analytics dataset."
        )

    # Validate row count
    if len(order_analytics) != len(orders):
        raise ValueError(
            "Row count mismatch in order analytics dataset."
        )

    return order_analytics


def save_order_analytics_dataset(order_analytics):
    """
    Save the order analytics dataset.
    """

    PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)

    output_file = PROCESSED_DATA_DIR / "order_analytics_dataset.csv"

    order_analytics.to_csv(output_file, index=False)

    print(f"\nOrder analytics dataset saved to: {output_file}")
    print(f"Total records: {len(order_analytics)}")
    print(f"Total columns: {len(order_analytics.columns)}")



if __name__ == "__main__":

    # Extract original datasets
    dataframes = load_datasets()

    # Build and save sales dataset
    sales_data = build_sales_dataset(dataframes)
    save_sales_dataset(sales_data)

    # Build and save payment summary
    payment_summary = build_payment_summary(dataframes)
    save_payment_summary(payment_summary)

    # Validate payment coverage
    missing_payment_orders = validate_payment_coverage(
        dataframes, payment_summary
    )

    # Build and save order analytics dataset
    order_analytics = build_order_analytics_dataset(
        dataframes, payment_summary
    )
    save_order_analytics_dataset(order_analytics)

    # Display sample order analytics records
    print("\nSample order analytics records:")
    print(order_analytics.head())

