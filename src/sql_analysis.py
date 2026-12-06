"""

What this code does
Code	Purpose
Path(__file__)	Finds the location of our Python file
BASE_DIR	Identifies the root EcomPulse project folder
DATA_PATH	Locates our transformed sales CSV
sqlite3.connect()	Creates/connects to our SQL database
pd.read_csv()	Reads our transformed dataset
df.to_sql()	Transfers our dataset into a SQL table called sales

Why are we doing this?

So far, we have processed our data using Python and Pandas. Now we are moving 
a portion of our analysis into SQL, which is an important skill for Data Analyst and Data Engineer roles.

We will create a database named ecompulse.db and a table named sales inside it. 
This will allow us to run business queries directly on our processed data.
"""

import pandas as pd
import sqlite3
from pathlib import Path

# Define project paths
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "data" / "processed" / "sales_dataset.csv"
DB_PATH = BASE_DIR / "data" / "ecompulse.db"

# Load transformed dataset
df = pd.read_csv(DATA_PATH)

# Create SQLite database connection
conn = sqlite3.connect(DB_PATH)

# Load dataset into SQL table
df.to_sql("sales", conn, if_exists="replace", index=False)

print("Sales data loaded into SQL database successfully!")
print(f"Total records loaded: {len(df)}")


# First SQL Business Analysis

query = """
SELECT
    SUM(price + freight_value) AS total_revenue,
    COUNT(DISTINCT order_id) AS total_orders,
    COUNT(order_id) AS total_products_sold,
    AVG(price + freight_value) AS average_item_value
FROM sales;
"""

result = pd.read_sql_query(query, conn)

print("\n--- SALES PERFORMANCE ANALYSIS ---")
print(result)

# Monthly Sales Trend Analysis

monthly_query = """
SELECT
    strftime('%Y-%m', order_purchase_timestamp) AS month,
    COUNT(DISTINCT order_id) AS total_orders,
    SUM(price) AS total_sales,
    SUM(freight_value) AS total_freight
FROM sales
GROUP BY month
ORDER BY month;
"""

monthly_result = pd.read_sql_query(monthly_query, conn)

print("\n--- MONTHLY SALES TREND ---")
print(monthly_result)






df.to_sql("sales", conn, if_exists="replace", index=False)

# Load product and category datasets into SQL

products_df = pd.read_csv(
    BASE_DIR / "data" / "raw" / "olist_products_dataset.csv"
)

category_translation_df = pd.read_csv(
    BASE_DIR / "data" / "raw" / "product_category_name_translation.csv"
)

products_df.to_sql("products", conn, if_exists="replace", index=False)

category_translation_df.to_sql(
    "category_translation", conn, if_exists="replace", index=False
)

print("Products and category translation tables loaded successfully!")

# Load Payment Dataset into SQL

payments_df = pd.read_csv(
    BASE_DIR / "data" / "raw" / "olist_order_payments_dataset.csv"
)

payments_df.to_sql("payments", conn, if_exists="replace", index=False)

print("Payment dataset loaded successfully!")

# Load Review Dataset into SQL

reviews_df = pd.read_csv(
    BASE_DIR / "data" / "raw" / "olist_order_reviews_dataset.csv"
)

reviews_df.to_sql("reviews", conn, if_exists="replace", index=False)

print("Review dataset loaded successfully!")

# Product Category Sales Analysis

category_query = """
SELECT
    ct.product_category_name_english AS category,
    SUM(s.price) AS total_sales,
    COUNT(s.order_id) AS total_items_sold,
    COUNT(DISTINCT s.order_id) AS total_orders
FROM sales s
JOIN products p
    ON s.product_id = p.product_id
LEFT JOIN category_translation ct
    ON p.product_category_name = ct.product_category_name
GROUP BY ct.product_category_name_english
ORDER BY total_sales DESC
LIMIT 10;
"""

category_result = pd.read_sql_query(category_query, conn)

print("\n--- TOP 10 PRODUCT CATEGORIES ---")
print(category_result)


# State-wise Sales Analysis

state_query = """
SELECT
    customer_state AS state,
    SUM(price) AS total_sales,
    COUNT(DISTINCT order_id) AS total_orders,
    COUNT(order_id) AS total_items_sold
FROM sales
GROUP BY customer_state
ORDER BY total_sales DESC
LIMIT 10;
"""

state_result = pd.read_sql_query(state_query, conn)

print("\n--- TOP 10 STATES BY SALES ---")
print(state_result)


# Delivery Performance Analysis

delivery_query = """
SELECT
    customer_state AS state,
    COUNT(DISTINCT order_id) AS delivered_orders,
    ROUND(AVG(
        julianday(order_delivered_customer_date) -
        julianday(order_purchase_timestamp)
    ), 2) AS avg_delivery_days
FROM sales
WHERE order_delivered_customer_date IS NOT NULL
GROUP BY customer_state
ORDER BY avg_delivery_days ASC
LIMIT 10;
"""

delivery_result = pd.read_sql_query(delivery_query, conn)

print("\n--- DELIVERY PERFORMANCE BY STATE ---")
print(delivery_result)




# Seller Performance Analysis

seller_query = """
SELECT
    seller_id,
    SUM(price) AS total_sales,
    COUNT(order_id) AS total_items_sold,
    COUNT(DISTINCT order_id) AS total_orders
FROM sales
GROUP BY seller_id
ORDER BY total_sales DESC
LIMIT 10;
"""

seller_result = pd.read_sql_query(seller_query, conn)

print("\n--- TOP 10 SELLERS BY SALES ---")
print(seller_result)


# Customer Performance Analysis

customer_query = """
SELECT
    customer_id,
    SUM(price) AS total_sales,
    COUNT(DISTINCT order_id) AS total_orders,
    COUNT(order_id) AS total_items_purchased
FROM sales
GROUP BY customer_id
ORDER BY total_sales DESC
LIMIT 10;
"""

customer_result = pd.read_sql_query(customer_query, conn)

print("\n--- TOP 10 CUSTOMERS BY SALES ---")
print(customer_result)


# Payment Method Analysis

payment_query = """
SELECT
    payment_type,
    COUNT(*) AS total_transactions,
    SUM(payment_value) AS total_payment,
    AVG(payment_value) AS average_payment
FROM payments
GROUP BY payment_type
ORDER BY total_payment DESC;
"""

payment_result = pd.read_sql_query(payment_query, conn)

print("\n--- PAYMENT METHOD ANALYSIS ---")
print(payment_result)


# Order Status Analysis

status_query = """
SELECT
    order_status,
    COUNT(DISTINCT order_id) AS total_orders
FROM sales
GROUP BY order_status
ORDER BY total_orders DESC;
"""

status_result = pd.read_sql_query(status_query, conn)

print("\n--- ORDER STATUS ANALYSIS ---")
print(status_result)

# Customer Review Analysis

review_query = """
SELECT
    review_score,
    COUNT(*) AS total_reviews
FROM reviews
GROUP BY review_score
ORDER BY review_score DESC;
"""

review_result = pd.read_sql_query(review_query, conn)

print("\n--- CUSTOMER REVIEW ANALYSIS ---")
print(review_result)


# Delivery Delay vs Customer Review Scores

delay_review_query = """
WITH order_delivery AS (
    SELECT
        order_id,
        MAX(order_delivered_customer_date) AS delivered_date,
        MAX(order_estimated_delivery_date) AS estimated_date
    FROM sales
    GROUP BY order_id
)

SELECT
    CASE
        WHEN delivered_date > estimated_date THEN 'Late Delivery'
        ELSE 'On-time Delivery'
    END AS delivery_status,
    r.review_score,
    COUNT(*) AS total_reviews

FROM order_delivery d
JOIN reviews r ON d.order_id = r.order_id

WHERE delivered_date IS NOT NULL
  AND estimated_date IS NOT NULL

GROUP BY delivery_status, r.review_score
ORDER BY delivery_status, r.review_score DESC;
"""

delay_review_result = pd.read_sql_query(delay_review_query, conn)

print("\n--- DELIVERY DELAY VS REVIEW SCORES ---")
print(delay_review_result)

# Product Category vs Customer Satisfaction

category_review_query = """
SELECT
    COALESCE(ct.product_category_name_english, 'Unknown') AS category,
    ROUND(AVG(r.review_score), 2) AS average_review_score,
    COUNT(*) AS total_items
FROM sales s
JOIN products p
    ON s.product_id = p.product_id
JOIN reviews r
    ON s.order_id = r.order_id
LEFT JOIN category_translation ct
    ON p.product_category_name = ct.product_category_name
GROUP BY category
HAVING COUNT(*) >= 50
ORDER BY average_review_score ASC
LIMIT 10;
"""

category_review_result = pd.read_sql_query(category_review_query, conn)

print("\n--- LOWEST RATED PRODUCT CATEGORIES ---")
print(category_review_result)


# Seller Performance vs Customer Satisfaction

seller_review_query = """
SELECT
    seller_id,
    ROUND(AVG(review_score), 2) AS average_review_score,
    COUNT(*) AS total_items
FROM sales s
JOIN reviews r
    ON s.order_id = r.order_id
GROUP BY seller_id
HAVING COUNT(*) >= 100
ORDER BY average_review_score ASC
LIMIT 10;
"""

seller_review_result = pd.read_sql_query(seller_review_query, conn)

print("\n--- LOWEST RATED SELLERS ---")
print(seller_review_result)



# Order Cancellation Analysis by State

cancellation_query = """
WITH order_data AS (
    SELECT
        order_id,
        customer_state,
        MAX(order_status) AS order_status
    FROM sales
    GROUP BY order_id, customer_state
)

SELECT
    customer_state AS state,
    COUNT(*) AS total_orders,
    SUM(CASE WHEN order_status = 'canceled' THEN 1 ELSE 0 END)
        AS canceled_orders,
    ROUND(
        100.0 * SUM(CASE WHEN order_status = 'canceled' THEN 1 ELSE 0 END)
        / COUNT(*), 2
    ) AS cancellation_rate
FROM order_data
GROUP BY customer_state
HAVING COUNT(*) >= 100
ORDER BY cancellation_rate DESC
LIMIT 10;
"""

cancellation_result = pd.read_sql_query(cancellation_query, conn)

print("\n--- ORDER CANCELLATION BY STATE ---")
print(cancellation_result)


# Customer Repeat Purchase Analysis

repeat_purchase_query = """
WITH customer_orders AS (
    SELECT
        customer_id,
        COUNT(DISTINCT order_id) AS total_orders
    FROM sales
    GROUP BY customer_id
)

SELECT
    COUNT(*) AS total_customers,
    SUM(CASE WHEN total_orders > 1 THEN 1 ELSE 0 END)
        AS repeat_customers,
    SUM(CASE WHEN total_orders = 1 THEN 1 ELSE 0 END)
        AS one_time_customers,
    ROUND(
        100.0 * SUM(CASE WHEN total_orders > 1 THEN 1 ELSE 0 END)
        / COUNT(*), 2
    ) AS repeat_customer_percentage
FROM customer_orders;
"""

repeat_purchase_result = pd.read_sql_query(repeat_purchase_query, conn)

print("\n--- CUSTOMER REPEAT PURCHASE ANALYSIS ---")
print(repeat_purchase_result)

# Average Order Value (AOV) Analysis

aov_query = """
WITH order_totals AS (
    SELECT
        order_id,
        SUM(price) AS order_value
    FROM sales
    GROUP BY order_id
)

SELECT
    COUNT(*) AS total_orders,
    ROUND(SUM(order_value), 2) AS total_revenue,
    ROUND(AVG(order_value), 2) AS average_order_value
FROM order_totals;
"""

aov_result = pd.read_sql_query(aov_query, conn)

print("\\n--- AVERAGE ORDER VALUE ANALYSIS ---")
print(aov_result)


# Revenue Contribution by Category

category_contribution_query = """
WITH category_sales AS (
    SELECT
        COALESCE(ct.product_category_name_english, 'Unknown') AS category,
        SUM(s.price) AS category_revenue
    FROM sales s
    LEFT JOIN products p
        ON s.product_id = p.product_id
    LEFT JOIN category_translation ct
        ON p.product_category_name = ct.product_category_name
    GROUP BY category
)

SELECT
    category,
    ROUND(category_revenue, 2) AS category_revenue,
    ROUND(
        100.0 * category_revenue / SUM(category_revenue) OVER(),
        2
    ) AS revenue_percentage
FROM category_sales
ORDER BY category_revenue DESC
LIMIT 10;
"""

category_contribution_result = pd.read_sql_query(
    category_contribution_query, conn
)

print("\\n--- REVENUE CONTRIBUTION BY CATEGORY ---")
print(category_contribution_result)

conn.close()
