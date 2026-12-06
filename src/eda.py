# EcomPulse - Exploratory Data Analysis

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# Load processed datasets

sales_df = pd.read_csv("data/processed/sales_dataset.csv")
payment_df = pd.read_csv("data/processed/payment_summary.csv")
orders_df = pd.read_csv("data/processed/order_analytics_dataset.csv")

# Display dataset information

print("\n--- EDA DATASET OVERVIEW ---")

print("Sales Dataset:", sales_df.shape)
print("Payment Dataset:", payment_df.shape)
print("Orders Dataset:", orders_df.shape)

print("\n--- SALES DATASET PREVIEW ---")
print(sales_df.head())

print("\n--- EDA SETUP COMPLETED ---")


# ==========================================
# STEP 3: SALES DISTRIBUTION ANALYSIS
# ==========================================

print("\n--- SALES DISTRIBUTION ANALYSIS ---")

# Revenue statistics
total_revenue = sales_df["price"].sum()

print("\nTotal Revenue:", round(total_revenue, 2))

# Price statistics
print("\n--- PRODUCT PRICE STATISTICS ---")

print(sales_df["price"].describe())

# Freight statistics
print("\n--- FREIGHT VALUE STATISTICS ---")

print(sales_df["freight_value"].describe())

# Price distribution visualization
plt.figure(figsize=(10, 5))

sns.histplot(sales_df["price"], bins=50, kde=True)

plt.title("Product Price Distribution")
plt.xlabel("Product Price")
plt.ylabel("Frequency")

plt.tight_layout()
plt.show()


# ==========================================
# OUTLIER DETECTION USING IQR
# ==========================================

print("\n--- PRICE OUTLIER ANALYSIS ---")

Q1 = sales_df["price"].quantile(0.25)
Q3 = sales_df["price"].quantile(0.75)

IQR = Q3 - Q1

lower_bound = Q1 - 1.5 * IQR
upper_bound = Q3 + 1.5 * IQR

print("Q1:", Q1)
print("Q3:", Q3)
print("IQR:", IQR)

print("Lower Bound:", lower_bound)
print("Upper Bound:", upper_bound)

# Identify outliers
outliers = sales_df[
    (sales_df["price"] < lower_bound) |
    (sales_df["price"] > upper_bound)
]

print("\nTotal Price Outliers:", len(outliers))

print("\nOutlier Percentage:",
      round((len(outliers) / len(sales_df)) * 100, 2), "%")

# Visualize using boxplot
plt.figure(figsize=(10, 4))

sns.boxplot(x=sales_df["price"])

plt.title("Product Price Outlier Detection")
plt.xlabel("Product Price")

plt.tight_layout()
plt.show()

plt.figure(figsize=(10, 4))

sns.boxplot(x=sales_df["price"])

plt.title("Product Price Outlier Detection")
plt.xlabel("Product Price")

plt.tight_layout()
plt.show()

# ==========================================
# TOP 10 MOST EXPENSIVE ITEMS
# ==========================================

print("\n--- TOP 10 MOST EXPENSIVE ITEMS ---")

top_expensive = sales_df.sort_values(
    by="price",
    ascending=False
).head(10)

print(
    top_expensive[
        ["product_id", "price", "freight_value"]
    ].to_string(index=False)
)


# ==========================================
# INVESTIGATE EXPENSIVE PRODUCT CATEGORIES
# ==========================================

products_df = pd.read_csv("data/raw/olist_products_dataset.csv")

top_product_details = top_expensive.merge(
    products_df,
    on="product_id",
    how="left"
)

print("\n--- EXPENSIVE PRODUCT DETAILS ---")

print(
    top_product_details[
        ["product_id", "price", "product_category_name",
         "product_weight_g"]
    ].to_string(index=False)
)

# ==========================================
# MONTHLY SALES TREND ANALYSIS
# ==========================================

print("\n--- MONTHLY SALES TREND ---")

sales_df["order_purchase_timestamp"] = pd.to_datetime(
    sales_df["order_purchase_timestamp"]
)

sales_df["month"] = (
    sales_df["order_purchase_timestamp"].dt.to_period("M")
)

monthly_sales = sales_df.groupby("month").agg(
    total_revenue=("price", "sum"),
    total_orders=("order_id", "nunique")
).reset_index()

monthly_sales["month"] = monthly_sales["month"].astype(str)

print(monthly_sales.to_string(index=False))

# Monthly revenue visualization

plt.figure(figsize=(14, 6))

sns.lineplot(
    data=monthly_sales,
    x="month",
    y="total_revenue",
    marker="o"
)

plt.title("Monthly Revenue Trend")
plt.xlabel("Month")
plt.ylabel("Revenue (BRL)")
plt.xticks(rotation=45)

plt.tight_layout()
plt.show()


# ==========================================
# MONTHLY ORDER VOLUME ANALYSIS
# ==========================================

print("\n--- MONTHLY ORDER VOLUME ---")

plt.figure(figsize=(14, 6))

sns.barplot(
    data=monthly_sales,
    x="month",
    y="total_orders"
)

plt.title("Monthly Order Volume")
plt.xlabel("Month")
plt.ylabel("Number of Orders")

plt.xticks(rotation=45)
plt.tight_layout()
plt.show()

print(monthly_sales[["month", "total_orders"]].to_string(index=False))

# ==========================================
# PRODUCT CATEGORY ANALYSIS
# ==========================================

print("\n--- PRODUCT CATEGORY ANALYSIS ---")

products_df = pd.read_csv("data/raw/olist_products_dataset.csv")
category_df = pd.read_csv("data/raw/product_category_name_translation.csv")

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
    total_revenue=("price", "sum"),
    total_items_sold=("order_item_id", "count")
).reset_index()

category_analysis = category_analysis.sort_values(
    by="total_revenue",
    ascending=False
)

print("\nTop 10 Categories by Revenue:")
print(category_analysis.head(10).to_string(index=False))


# ==========================================
# TOP 10 CATEGORIES BY ITEMS SOLD
# ==========================================

print("\n--- TOP 10 CATEGORIES BY ITEMS SOLD ---")

top_selling_categories = category_analysis.sort_values(
    by="total_items_sold",
    ascending=False
).head(10)

print(
    top_selling_categories[
        ["product_category_name_english", "total_items_sold"]
    ].to_string(index=False)
)

plt.figure(figsize=(12, 6))

sns.barplot(
    data=top_selling_categories,
    x="total_items_sold",
    y="product_category_name_english"
)

plt.title("Top 10 Product Categories by Items Sold")
plt.xlabel("Total Items Sold")
plt.ylabel("Product Category")

plt.tight_layout()
plt.show()

print(top_selling_categories[["product_category_name_english", "total_items_sold"]].to_string(index=False))


# ==========================================
# GEOGRAPHICAL ANALYSIS
# ==========================================

print("\n--- REVENUE BY STATE ---")

state_revenue = sales_df.groupby("customer_state").agg(
    total_revenue=("price", "sum"),
    total_orders=("order_id", "nunique")
).reset_index()

state_revenue = state_revenue.sort_values(
    by="total_revenue",
    ascending=False
)

print(state_revenue.head(10).to_string(index=False))

# ==========================================
# TOP 10 STATES BY ORDER VOLUME
# ==========================================

print("\n--- TOP 10 STATES BY ORDER VOLUME ---")

state_orders = state_revenue.sort_values(
    by="total_orders",
    ascending=False
).head(10)

print(
    state_orders[
        ["customer_state", "total_orders"]
    ].to_string(index=False)
)

plt.figure(figsize=(12, 6))

sns.barplot(
    data=state_orders,
    x="total_orders",
    y="customer_state"
)

plt.title("Top 10 Brazilian States by Order Volume")
plt.xlabel("Total Orders")
plt.ylabel("State")

plt.tight_layout()
plt.show()

# ==========================================
# AVERAGE REVENUE PER ORDER BY STATE
# ==========================================

print("\n--- AVERAGE REVENUE PER ORDER BY STATE ---")

state_revenue["avg_revenue_per_order"] = (
    state_revenue["total_revenue"] /
    state_revenue["total_orders"]
)

state_avg_order = state_revenue.sort_values(
    by="avg_revenue_per_order",
    ascending=False
).head(10)

print(
    state_avg_order[
        ["customer_state", "total_orders",
         "total_revenue", "avg_revenue_per_order"]
    ].to_string(index=False)
)

# ==========================================
# AVERAGE REVENUE PER ORDER BY STATE
# ==========================================

print("\n--- AVERAGE REVENUE PER ORDER BY STATE ---")

state_revenue["avg_revenue_per_order"] = (
    state_revenue["total_revenue"] /
    state_revenue["total_orders"]
)

state_avg_order = state_revenue.sort_values(
    by="avg_revenue_per_order",
    ascending=False
).head(10)

print(
    state_avg_order[
        ["customer_state", "total_orders",
         "total_revenue", "avg_revenue_per_order"]
    ].to_string(index=False)
)
# ==========================================
# DELIVERY PERFORMANCE ANALYSIS
# ==========================================

print("\n--- DELIVERY PERFORMANCE ANALYSIS ---")

orders_df["order_purchase_timestamp"] = pd.to_datetime(
    orders_df["order_purchase_timestamp"]
)

orders_df["order_delivered_customer_date"] = pd.to_datetime(
    orders_df["order_delivered_customer_date"]
)

orders_df["delivery_days"] = (
    orders_df["order_delivered_customer_date"] -
    orders_df["order_purchase_timestamp"]
).dt.days

print("\nDelivery Time Statistics:")
print(orders_df["delivery_days"].describe())

# ==========================================
# DELIVERY TIME DISTRIBUTION
# ==========================================

plt.figure(figsize=(10, 5))

sns.histplot(
    data=orders_df,
    x="delivery_days",
    bins=50,
    kde=True
)

plt.title("Distribution of Delivery Time")
plt.xlabel("Delivery Time (Days)")
plt.ylabel("Number of Orders")

plt.tight_layout()
plt.show()

# ==========================================
# CHECK DELIVERY STATUS COLUMNS
# ==========================================

print("\n--- DELIVERY STATUS COLUMNS ---")

print(orders_df.columns.tolist())


# ==========================================
# ON-TIME VS LATE DELIVERY ANALYSIS
# ==========================================

print("\n--- ON-TIME VS LATE DELIVERY ANALYSIS ---")

# Keep only delivered orders with both dates available
delivered_df = orders_df[
    (orders_df["order_status"] == "delivered") &
    (orders_df["order_delivered_customer_date"].notna()) &
    (orders_df["order_estimated_delivery_date"].notna())
].copy()

# Convert estimated delivery date
delivered_df["order_estimated_delivery_date"] = pd.to_datetime(
    delivered_df["order_estimated_delivery_date"]
)

# Classify delivery performance
delivered_df["delivery_status"] = np.where(
    delivered_df["order_delivered_customer_date"] <=
    delivered_df["order_estimated_delivery_date"],
    "On-time",
    "Late"
)

# Count orders in each category
delivery_counts = delivered_df["delivery_status"].value_counts()

print("\nDelivery Status Counts:")
print(delivery_counts)

# Calculate percentages
delivery_percentage = (
    delivery_counts / len(delivered_df) * 100
)

print("\nDelivery Status Percentage:")
print(delivery_percentage.round(2))

# ==========================================
# DELIVERY PERFORMANCE CHART
# ==========================================

plt.figure(figsize=(8, 5))

sns.countplot(
    data=delivered_df,
    x="delivery_status",
    order=["On-time", "Late"]
)

plt.title("On-time vs Late Deliveries")
plt.xlabel("Delivery Status")
plt.ylabel("Number of Orders")

plt.tight_layout()
plt.show()

# ==========================================
# DELIVERY PERFORMANCE BY STATE
# ==========================================

print("\n--- AVERAGE DELIVERY TIME BY STATE ---")

state_delivery = delivered_df.groupby("customer_state").agg(
    total_orders=("order_id", "nunique"),
    avg_delivery_days=("delivery_days", "mean")
).reset_index()

state_delivery = state_delivery.sort_values(
    by="avg_delivery_days",
    ascending=False
)

print(state_delivery.head(10).to_string(index=False))



# ==========================================
# 10 FASTEST STATES BY DELIVERY TIME
# ==========================================

print("\n--- 10 FASTEST STATES BY DELIVERY TIME ---")

fastest_states = state_delivery.sort_values(
    by="avg_delivery_days",
    ascending=True
).head(10)

print(fastest_states.to_string(index=False))


# ==========================================
# CUSTOMER REVIEW ANALYSIS
# ==========================================

print("\n--- CUSTOMER REVIEW ANALYSIS ---")

reviews_df = pd.read_csv("data/raw/olist_order_reviews_dataset.csv")

print("\nReview Dataset Shape:")
print(reviews_df.shape)

print("\nReview Dataset Columns:")
print(reviews_df.columns.tolist())

print("\nFirst 5 Review Records:")
print(reviews_df.head())

# ==========================================
# REVIEW SCORE DISTRIBUTION
# ==========================================

print("\n--- REVIEW SCORE DISTRIBUTION ---")

# Count each review score
review_counts = reviews_df["review_score"].value_counts().sort_index()

print("\nReview Score Counts:")
print(review_counts)

# Calculate percentages
review_percentage = (
    review_counts / len(reviews_df) * 100
)

print("\nReview Score Percentages:")
print(review_percentage.round(2))

# Calculate average review score
average_rating = reviews_df["review_score"].mean()

print("\nAverage Customer Rating:", round(average_rating, 2))

# Visualize review scores
plt.figure(figsize=(9, 5))

sns.countplot(
    data=reviews_df,
    x="review_score",
    order=[1, 2, 3, 4, 5]
)

plt.title("Customer Review Score Distribution")
plt.xlabel("Review Score")
plt.ylabel("Number of Reviews")

plt.tight_layout()
plt.show()


# ==========================================
# DELIVERY STATUS VS CUSTOMER REVIEWS
# ==========================================

print("\n--- DELIVERY STATUS VS CUSTOMER REVIEWS ---")

review_delivery = reviews_df.merge(
    delivered_df[["order_id", "delivery_status"]],
    on="order_id",
    how="inner"
)

delivery_review_analysis = review_delivery.groupby(
    "delivery_status"
).agg(
    total_reviews=("review_score", "count"),
    average_rating=("review_score", "mean")
).reset_index()

print(
    delivery_review_analysis.to_string(index=False)
)

# Review score distribution by delivery status
delivery_score_analysis = review_delivery.groupby(
    ["delivery_status", "review_score"]
).size().reset_index(name="total_reviews")

print("\nReview Scores by Delivery Status:")
print(delivery_score_analysis.to_string(index=False))

# ==========================================
# CUSTOMER RATINGS BY PRODUCT CATEGORY
# ==========================================

print("\n--- CUSTOMER RATINGS BY PRODUCT CATEGORY ---")

category_reviews = reviews_df.merge(
    sales_df[["order_id", "product_id"]].drop_duplicates(),
    on="order_id",
    how="inner"
)

category_reviews = category_reviews.merge(
    products_df[["product_id", "product_category_name"]],
    on="product_id",
    how="left"
)

category_rating = category_reviews.groupby(
    "product_category_name"
).agg(
    total_reviews=("review_score", "count"),
    average_rating=("review_score", "mean")
).reset_index()

category_rating = category_rating.sort_values(
    by="average_rating",
    ascending=True
)

print("\n10 Lowest Rated Product Categories:")

print(
    category_rating.head(10).to_string(index=False)
)


# ==========================================
# PHASE 6 - STEP 8: EDA SUMMARY
# ==========================================

print("\n" + "=" * 60)
print("          ECOM PULSE - EDA SUMMARY")
print("=" * 60)

# 1. Overall sales performance
insights_total_revenue = sales_df["price"].sum()
insights_total_orders = sales_df["order_id"].nunique()
insights_total_items = len(sales_df)
insights_avg_item_price = sales_df["price"].mean()

print("\n1. OVERALL SALES PERFORMANCE")
print(f"Total Item Revenue: R$ {insights_total_revenue:,.2f}")
print(f"Total Orders: {insights_total_orders:,}")
print(f"Total Items Sold: {insights_total_items:,}")
print(f"Average Item Price: R$ {insights_avg_item_price:,.2f}")


# 2. Monthly sales performance
insights_monthly = sales_df.copy()

insights_monthly["order_purchase_timestamp"] = pd.to_datetime(
    insights_monthly["order_purchase_timestamp"]
)

insights_monthly["month"] = (
    insights_monthly["order_purchase_timestamp"].dt.to_period("M")
)

insights_monthly_sales = insights_monthly.groupby("month").agg(
    revenue=("price", "sum"),
    orders=("order_id", "nunique")
).reset_index()

insights_best_month = insights_monthly_sales.loc[
    insights_monthly_sales["revenue"].idxmax()
]

print("\n2. MONTHLY SALES PERFORMANCE")
print(f"Highest Revenue Month: {insights_best_month['month']}")
print(f"Revenue: R$ {insights_best_month['revenue']:,.2f}")


# 3. Product category performance
insights_category = sales_df.merge(
    products_df[["product_id", "product_category_name"]],
    on="product_id",
    how="left"
)

insights_category = insights_category.merge(
    category_df,
    on="product_category_name",
    how="left"
)

insights_category_sales = insights_category.groupby(
    "product_category_name_english"
).agg(
    revenue=("price", "sum"),
    items_sold=("order_item_id", "count")
).reset_index()

insights_category_sales = insights_category_sales.sort_values(
    by="revenue",
    ascending=False
)

print("\n3. PRODUCT CATEGORY PERFORMANCE")
print("Top 5 Categories by Revenue:")

print(
    insights_category_sales.head(5).to_string(index=False)
)


# 4. Geographical performance
insights_state = sales_df.groupby("customer_state").agg(
    revenue=("price", "sum"),
    orders=("order_id", "nunique")
).reset_index()

insights_state = insights_state.sort_values(
    by="revenue",
    ascending=False
)

print("\n4. GEOGRAPHICAL PERFORMANCE")
print("Top 5 States by Revenue:")

print(insights_state.head(5).to_string(index=False))


# 5. Delivery performance
insights_delivery_counts = delivered_df["delivery_status"].value_counts()

insights_on_time_percentage = (
    insights_delivery_counts.get("On-time", 0)
    / insights_delivery_counts.sum()
) * 100

insights_late_percentage = (
    insights_delivery_counts.get("Late", 0)
    / insights_delivery_counts.sum()
) * 100

print("\n5. DELIVERY PERFORMANCE")
print(f"On-time Deliveries: {insights_on_time_percentage:.2f}%")
print(f"Late Deliveries: {insights_late_percentage:.2f}%")
print(
    f"Average Delivery Time: "
    f"{delivered_df['delivery_days'].mean():.2f} days"
)


# 6. Customer review performance
insights_average_rating = reviews_df["review_score"].mean()

insights_positive_percentage = (
    reviews_df["review_score"].isin([4, 5]).mean()
) * 100

print("\n6. CUSTOMER REVIEW PERFORMANCE")
print(f"Average Customer Rating: {insights_average_rating:.2f}/5")
print(f"Positive Reviews (4-5): {insights_positive_percentage:.2f}%")


# 7. Delivery vs customer satisfaction
insights_delivery_rating = review_delivery.groupby(
    "delivery_status"
)["review_score"].mean()

print("\n7. DELIVERY VS CUSTOMER SATISFACTION")
print(insights_delivery_rating)


print("\n" + "=" * 60)
print("             EDA SUMMARY COMPLETED")
print("=" * 60)
print(insights_delivery_rating)



# ==========================================
# PHASE 6 - STEP 8.2: BUSINESS INSIGHTS
# ==========================================

print("\n" + "=" * 65)
print("             ECOM PULSE - BUSINESS INSIGHTS")
print("=" * 65)

# 1. Sales insights
total_revenue = sales_df["price"].sum()
total_orders = sales_df["order_id"].nunique()
total_items = len(sales_df)

print("\n1. SALES PERFORMANCE")
print(f"Total Revenue: R$ {total_revenue:,.2f}")
print(f"Total Orders: {total_orders:,}")
print(f"Total Items Sold: {total_items:,}")

print(
    "INSIGHT: The business generated significant revenue "
    "through its e-commerce operations."
)


# 2. Monthly sales insights
monthly_data = sales_df.copy()

monthly_data["order_purchase_timestamp"] = pd.to_datetime(
    monthly_data["order_purchase_timestamp"]
)

monthly_data["month"] = (
    monthly_data["order_purchase_timestamp"].dt.to_period("M")
)

monthly_revenue = monthly_data.groupby("month")["price"].sum()

best_month = monthly_revenue.idxmax()
best_month_revenue = monthly_revenue.max()

print("\n2. MONTHLY SALES TRENDS")
print(f"Best Sales Month: {best_month}")
print(f"Revenue: R$ {best_month_revenue:,.2f}")

print(
    "INSIGHT: November 2017 recorded the highest monthly "
    "item revenue in the dataset."
)


# 3. Product category insights
category_data = sales_df.merge(
    products_df[["product_id", "product_category_name"]],
    on="product_id",
    how="left"
)

category_data = category_data.merge(
    category_df,
    on="product_category_name",
    how="left"
)

category_revenue = category_data.groupby(
    "product_category_name_english"
)["price"].sum().sort_values(ascending=False)

category_quantity = category_data.groupby(
    "product_category_name_english"
)["order_item_id"].count().sort_values(ascending=False)

print("\n3. PRODUCT CATEGORY INSIGHTS")
print(f"Highest Revenue Category: {category_revenue.idxmax()}")
print(f"Highest Quantity Category: {category_quantity.idxmax()}")

print(
    "INSIGHT: Health & Beauty leads in revenue, while "
    "Bed Bath Table leads in quantity sold."
)


# 4. Geographical insights
state_revenue = sales_df.groupby("customer_state")["price"].sum()

best_state = state_revenue.idxmax()
best_state_revenue = state_revenue.max()

print("\n4. GEOGRAPHICAL INSIGHTS")
print(f"Highest Revenue State: {best_state}")
print(f"State Revenue: R$ {best_state_revenue:,.2f}")

print(
    "INSIGHT: São Paulo is the largest sales market "
    "in the dataset."
)


# 5. Delivery insights
delivery_counts = delivered_df["delivery_status"].value_counts()

on_time_percentage = (
    delivery_counts.get("On-time", 0) / delivery_counts.sum()
) * 100

late_percentage = (
    delivery_counts.get("Late", 0) / delivery_counts.sum()
) * 100

average_delivery_days = delivered_df["delivery_days"].mean()

print("\n5. DELIVERY PERFORMANCE")
print(f"On-time Delivery: {on_time_percentage:.2f}%")
print(f"Late Delivery: {late_percentage:.2f}%")
print(f"Average Delivery Time: {average_delivery_days:.2f} days")

print(
    "INSIGHT: Most delivered orders arrived on time, "
    "but late deliveries remain an area for improvement."
)


# 6. Customer satisfaction insights
average_rating = reviews_df["review_score"].mean()

positive_reviews = (
    reviews_df["review_score"].isin([4, 5]).mean()
) * 100

negative_reviews = (
    reviews_df["review_score"].isin([1, 2]).mean()
) * 100

print("\n6. CUSTOMER SATISFACTION")
print(f"Average Rating: {average_rating:.2f}/5")
print(f"Positive Reviews: {positive_reviews:.2f}%")
print(f"Negative Reviews: {negative_reviews:.2f}%")

print(
    "INSIGHT: Overall customer satisfaction is positive, "
    "but negative reviews indicate opportunities for improvement."
)


# 7. Delivery vs customer satisfaction
delivery_ratings = review_delivery.groupby(
    "delivery_status"
)["review_score"].mean()

print("\n7. DELIVERY VS CUSTOMER SATISFACTION")
print(delivery_ratings.to_string())

print(
    "INSIGHT: Late deliveries are associated with "
    "significantly lower customer ratings."
)


# 8. Final business recommendations
print("\n8. BUSINESS RECOMMENDATIONS")

recommendations = [
    "Improve logistics to reduce late deliveries.",
    "Focus on high-revenue product categories.",
    "Investigate low-rated product categories.",
    "Strengthen operations in high-revenue states.",
    "Monitor monthly sales trends for business planning.",
    "Improve customer experience to increase satisfaction."
]

for number, recommendation in enumerate(recommendations, start=1):
    print(f"{number}. {recommendation}")


print("\n" + "=" * 65)
print("       BUSINESS INSIGHTS REPORT COMPLETED")
print("=" * 65)
