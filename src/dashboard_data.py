
import pandas as pd
import json
from pathlib import Path


# ==========================================
# ECOMPULSE - DASHBOARD DATA GENERATOR
# ==========================================

print("\nGenerating EcomPulse dashboard data...")


# 1. LOAD DATASETS

sales_df = pd.read_csv("data/processed/sales_dataset.csv")
orders_df = pd.read_csv("data/processed/order_analytics_dataset.csv")
payment_df = pd.read_csv("data/processed/payment_summary.csv")

products_df = pd.read_csv("data/raw/olist_products_dataset.csv")
category_df = pd.read_csv(
    "data/raw/product_category_name_translation.csv"
)
reviews_df = pd.read_csv(
    "data/raw/olist_order_reviews_dataset.csv"
)

print("All datasets loaded successfully.")


# 2. OVERVIEW KPIs

total_revenue = sales_df["price"].sum()
total_orders = sales_df["order_id"].nunique()
total_items = len(sales_df)

average_order_value = total_revenue / total_orders

average_rating = reviews_df["review_score"].mean()

positive_reviews = (
    reviews_df["review_score"].isin([4, 5]).mean() * 100
)


# 3. MONTHLY SALES

sales_df["order_purchase_timestamp"] = pd.to_datetime(
    sales_df["order_purchase_timestamp"]
)

sales_df["month"] = (
    sales_df["order_purchase_timestamp"].dt.to_period("M").astype(str)
)

monthly_sales = sales_df.groupby("month").agg(
    revenue=("price", "sum"),
    orders=("order_id", "nunique")
).reset_index()

monthly_sales["revenue"] = monthly_sales["revenue"].round(2)


# 4. PRODUCT CATEGORY ANALYSIS

category_sales = sales_df.merge(
    products_df[["product_id", "product_category_name"]],
    on="product_id",
    how="left"
)

category_sales = category_sales.merge(
    category_df,
    on="product_category_name",
    how="left"
)

category_analysis = category_sales.groupby(
    "product_category_name_english"
).agg(
    revenue=("price", "sum"),
    items_sold=("order_item_id", "count")
).reset_index()

category_analysis = category_analysis.dropna(
    subset=["product_category_name_english"]
)

category_analysis = category_analysis.sort_values(
    "revenue", ascending=False
).head(10)

category_analysis["revenue"] = (
    category_analysis["revenue"].round(2)
)


# 5. GEOGRAPHICAL ANALYSIS

state_analysis = sales_df.groupby("customer_state").agg(
    revenue=("price", "sum"),
    orders=("order_id", "nunique")
).reset_index()

state_analysis = state_analysis.sort_values(
    "revenue", ascending=False
).head(10)

state_analysis["revenue"] = state_analysis["revenue"].round(2)


# 6. DELIVERY ANALYSIS

orders_df["order_delivered_customer_date"] = pd.to_datetime(
    orders_df["order_delivered_customer_date"],
    errors="coerce"
)

orders_df["order_estimated_delivery_date"] = pd.to_datetime(
    orders_df["order_estimated_delivery_date"],
    errors="coerce"
)

delivered_df = orders_df[
    (orders_df["order_status"] == "delivered") &
    (orders_df["order_delivered_customer_date"].notna()) &
    (orders_df["order_estimated_delivery_date"].notna())
].copy()

delivered_df["delivery_status"] = (
    delivered_df["order_delivered_customer_date"] <=
    delivered_df["order_estimated_delivery_date"]
).map({
    True: "On-time",
    False: "Late"
})

delivery_counts = (
    delivered_df["delivery_status"]
    .value_counts()
    .to_dict()
)

delivered_df["delivery_days"] = (
    delivered_df["order_delivered_customer_date"] -
    pd.to_datetime(
        delivered_df["order_purchase_timestamp"],
        errors="coerce"
    )
).dt.total_seconds() / (24 * 60 * 60)

average_delivery_days = delivered_df["delivery_days"].mean()

# 7. CUSTOMER REVIEW ANALYSIS

rating_distribution = (
    reviews_df["review_score"]
    .value_counts()
    .sort_index()
)

rating_data = [
    {
        "rating": int(rating),
        "count": int(count)
    }
    for rating, count in rating_distribution.items()
]


# 8. DELIVERY VS CUSTOMER SATISFACTION

review_delivery = reviews_df.merge(
    delivered_df[["order_id", "delivery_status"]],
    on="order_id",
    how="inner"
)

delivery_ratings = review_delivery.groupby(
    "delivery_status"
)["review_score"].mean().round(2)

delivery_rating_data = [
    {
        "delivery_status": status,
        "average_rating": float(rating)
    }
    for status, rating in delivery_ratings.items()
]


# 9. PREPARE DASHBOARD JSON

dashboard_data = {

    "overview": {
        "total_revenue": round(float(total_revenue), 2),
        "total_orders": int(total_orders),
        "total_items": int(total_items),
        "average_order_value": round(float(average_order_value), 2),
        "average_rating": round(float(average_rating), 2),
        "positive_reviews": round(float(positive_reviews), 2)
    },

    "monthly_sales": monthly_sales.to_dict(orient="records"),

    "categories": category_analysis.to_dict(orient="records"),

    "states": state_analysis.to_dict(orient="records"),

    "delivery": {
        "on_time": int(delivery_counts.get("On-time", 0)),
        "late": int(delivery_counts.get("Late", 0)),
        "average_delivery_days": round(
            float(average_delivery_days), 2
        )
    },

    "rating_distribution": rating_data,

    "delivery_ratings": delivery_rating_data

}


# 10. SAVE JSON FILE

output_directory = Path("frontend/public/data")
output_directory.mkdir(parents=True, exist_ok=True)

output_file = output_directory / "dashboard.json"

with open(output_file, "w", encoding="utf-8") as file:
    json.dump(dashboard_data, file, indent=4, ensure_ascii=False)

print("\nDashboard data generated successfully!")
print(f"Output file: {output_file}")

print("\nOverview KPIs:")
print(json.dumps(dashboard_data["overview"], indent=4))
