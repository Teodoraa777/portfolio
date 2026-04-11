-- ============================================================
-- E-COMMERCE DASHBOARD — SQL Query Templates
-- Compatible with: PostgreSQL, BigQuery
-- Author: Laura Prieto
-- ============================================================

-- Q1: Cart Abandonment Rate by Day
-- Visualization: Line chart with target line
SELECT
    DATE(session_start) AS date,
    COUNT(DISTINCT session_id) AS total_sessions,
    SUM(CASE WHEN added_to_cart = TRUE THEN 1 ELSE 0 END) AS cart_sessions,
    SUM(CASE WHEN completed_purchase = TRUE THEN 1 ELSE 0 END) AS purchase_sessions,
    ROUND(
        (SUM(CASE WHEN added_to_cart = TRUE THEN 1 ELSE 0 END)
         - SUM(CASE WHEN completed_purchase = TRUE THEN 1 ELSE 0 END))
        * 100.0
        / NULLIF(SUM(CASE WHEN added_to_cart = TRUE THEN 1 ELSE 0 END), 0),
        1
    ) AS abandonment_rate_pct
FROM sessions
GROUP BY DATE(session_start)
ORDER BY date;


-- Q2: Conversion Rate by Device Type
-- Visualization: Grouped bar chart
SELECT
    device_type,
    COUNT(DISTINCT session_id) AS sessions,
    SUM(CASE WHEN completed_purchase = TRUE THEN 1 ELSE 0 END) AS conversions,
    ROUND(
        SUM(CASE WHEN completed_purchase = TRUE THEN 1 ELSE 0 END) * 100.0
        / NULLIF(COUNT(DISTINCT session_id), 0),
        2
    ) AS conversion_rate_pct,
    ROUND(AVG(CASE WHEN completed_purchase = TRUE THEN order_value END), 2) AS avg_order_value
FROM sessions
GROUP BY device_type
ORDER BY conversion_rate_pct DESC;


-- Q3: Customer Lifetime Value (CLV) by Segment
-- Visualization: Box plot or distribution chart
WITH clv AS (
    SELECT
        customer_id,
        COUNT(DISTINCT order_id) AS total_orders,
        SUM(total_amount) AS lifetime_revenue,
        AVG(total_amount) AS avg_order_value,
        EXTRACT(DAY FROM MAX(order_date) - MIN(order_date)) AS tenure_days
    FROM orders
    WHERE order_status = 'completed'
    GROUP BY customer_id
)
SELECT
    CASE
        WHEN lifetime_revenue >= (SELECT PERCENTILE_CONT(0.9) WITHIN GROUP (ORDER BY lifetime_revenue) FROM clv) THEN 'VIP'
        WHEN lifetime_revenue >= (SELECT PERCENTILE_CONT(0.7) WITHIN GROUP (ORDER BY lifetime_revenue) FROM clv) THEN 'High Value'
        WHEN lifetime_revenue >= (SELECT PERCENTILE_CONT(0.4) WITHIN GROUP (ORDER BY lifetime_revenue) FROM clv) THEN 'Medium Value'
        ELSE 'Low Value'
    END AS segment,
    COUNT(*) AS customers,
    ROUND(AVG(lifetime_revenue), 2) AS avg_clv,
    ROUND(AVG(total_orders), 1) AS avg_orders,
    ROUND(AVG(avg_order_value), 2) AS avg_aov
FROM clv
GROUP BY
    CASE
        WHEN lifetime_revenue >= (SELECT PERCENTILE_CONT(0.9) WITHIN GROUP (ORDER BY lifetime_revenue) FROM clv) THEN 'VIP'
        WHEN lifetime_revenue >= (SELECT PERCENTILE_CONT(0.7) WITHIN GROUP (ORDER BY lifetime_revenue) FROM clv) THEN 'High Value'
        WHEN lifetime_revenue >= (SELECT PERCENTILE_CONT(0.4) WITHIN GROUP (ORDER BY lifetime_revenue) FROM clv) THEN 'Medium Value'
        ELSE 'Low Value'
    END
ORDER BY avg_clv DESC;


-- Q4: Product Performance Matrix (Revenue vs Units)
-- Visualization: Scatter plot or bubble chart
SELECT
    p.product_id,
    p.product_name,
    p.category,
    SUM(oi.quantity) AS total_units,
    SUM(oi.total_price) AS total_revenue,
    ROUND(AVG(oi.unit_price), 2) AS avg_price,
    COUNT(DISTINCT oi.order_id) AS order_count,
    ROUND(SUM(oi.total_price) * 100.0 / SUM(SUM(oi.total_price)) OVER (), 2) AS pct_total_revenue
FROM order_items oi
JOIN products p ON oi.product_id = p.product_id
JOIN orders o ON oi.order_id = o.order_id
WHERE o.order_status = 'completed'
GROUP BY p.product_id, p.product_name, p.category
ORDER BY total_revenue DESC;


-- Q5: Average Order Value Trend with Basket Size
-- Visualization: Dual-axis line chart
SELECT
    DATE_TRUNC('week', o.order_date) AS week,
    ROUND(AVG(o.total_amount), 2) AS avg_order_value,
    ROUND(AVG(items_per_order.item_count), 1) AS avg_basket_size,
    COUNT(DISTINCT o.order_id) AS total_orders
FROM orders o
JOIN (
    SELECT order_id, COUNT(*) AS item_count, SUM(quantity) AS total_units
    FROM order_items
    GROUP BY order_id
) items_per_order ON o.order_id = items_per_order.order_id
WHERE o.order_status = 'completed'
GROUP BY DATE_TRUNC('week', o.order_date)
ORDER BY week;


-- Q6: Payment Method Analysis
-- Visualization: Pie chart + table
SELECT
    payment_method,
    COUNT(DISTINCT order_id) AS orders,
    SUM(total_amount) AS total_revenue,
    ROUND(AVG(total_amount), 2) AS avg_order_value,
    ROUND(COUNT(DISTINCT order_id) * 100.0 / SUM(COUNT(DISTINCT order_id)) OVER (), 1) AS pct_orders
FROM orders
WHERE order_status = 'completed'
GROUP BY payment_method
ORDER BY total_revenue DESC;


-- Q7: Repeat Purchase Rate by Month
-- Visualization: Line chart
WITH monthly_orders AS (
    SELECT
        customer_id,
        DATE_TRUNC('month', order_date) AS month,
        COUNT(*) AS orders_in_month
    FROM orders
    WHERE order_status = 'completed'
    GROUP BY customer_id, DATE_TRUNC('month', order_date)
)
SELECT
    month,
    COUNT(DISTINCT customer_id) AS total_customers,
    SUM(CASE WHEN orders_in_month > 1 THEN 1 ELSE 0 END) AS repeat_customers,
    ROUND(
        SUM(CASE WHEN orders_in_month > 1 THEN 1 ELSE 0 END) * 100.0
        / NULLIF(COUNT(DISTINCT customer_id), 0),
        1
    ) AS repeat_rate_pct
FROM monthly_orders
GROUP BY month
ORDER BY month;


-- Q8: Revenue by Hour of Day (Peak Hours)
-- Visualization: Heatmap by day-of-week x hour
SELECT
    EXTRACT(DOW FROM order_date) AS day_of_week,
    EXTRACT(HOUR FROM order_date) AS hour_of_day,
    COUNT(DISTINCT order_id) AS orders,
    SUM(total_amount) AS revenue
FROM orders
WHERE order_status = 'completed'
GROUP BY EXTRACT(DOW FROM order_date), EXTRACT(HOUR FROM order_date)
ORDER BY day_of_week, hour_of_day;
