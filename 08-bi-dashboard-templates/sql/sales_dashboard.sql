-- ============================================================
-- SALES DASHBOARD — SQL Query Templates
-- Compatible with: PostgreSQL, BigQuery
-- Author: Laura Prieto
-- ============================================================

-- Q1: Daily Revenue with 7-Day and 30-Day Moving Averages
-- Visualization: Line chart with trend overlays
-- Power BI: Use as dataset, add MA as DAX measure for flexibility
SELECT
    order_date,
    SUM(total_amount) AS daily_revenue,
    COUNT(DISTINCT order_id) AS daily_orders,
    AVG(SUM(total_amount)) OVER (
        ORDER BY order_date
        ROWS BETWEEN 6 PRECEDING AND CURRENT ROW
    ) AS revenue_7d_ma,
    AVG(SUM(total_amount)) OVER (
        ORDER BY order_date
        ROWS BETWEEN 29 PRECEDING AND CURRENT ROW
    ) AS revenue_30d_ma
FROM orders
WHERE order_status = 'completed'
GROUP BY order_date
ORDER BY order_date;


-- Q2: Monthly Revenue with Year-over-Year Growth
-- Visualization: Bar chart with YoY % change line
SELECT
    DATE_TRUNC('month', order_date) AS month,
    SUM(total_amount) AS monthly_revenue,
    LAG(SUM(total_amount), 12) OVER (ORDER BY DATE_TRUNC('month', order_date)) AS revenue_prev_year,
    ROUND(
        (SUM(total_amount) - LAG(SUM(total_amount), 12) OVER (ORDER BY DATE_TRUNC('month', order_date)))
        / NULLIF(LAG(SUM(total_amount), 12) OVER (ORDER BY DATE_TRUNC('month', order_date)), 0) * 100,
        1
    ) AS yoy_growth_pct
FROM orders
WHERE order_status = 'completed'
GROUP BY DATE_TRUNC('month', order_date)
ORDER BY month;


-- Q3: Top 10 Products by Revenue (Current Month)
-- Visualization: Horizontal bar chart
SELECT
    p.product_name,
    p.category,
    SUM(oi.quantity) AS units_sold,
    SUM(oi.total_price) AS total_revenue,
    ROUND(AVG(oi.unit_price), 2) AS avg_selling_price
FROM order_items oi
JOIN products p ON oi.product_id = p.product_id
JOIN orders o ON oi.order_id = o.order_id
WHERE o.order_status = 'completed'
  AND o.order_date >= DATE_TRUNC('month', CURRENT_DATE)
GROUP BY p.product_name, p.category
ORDER BY total_revenue DESC
LIMIT 10;


-- Q4: Revenue by Category with Percentage of Total
-- Visualization: Donut chart or treemap
SELECT
    p.category,
    SUM(oi.total_price) AS category_revenue,
    ROUND(
        SUM(oi.total_price) * 100.0 / SUM(SUM(oi.total_price)) OVER (),
        1
    ) AS pct_of_total
FROM order_items oi
JOIN products p ON oi.product_id = p.product_id
JOIN orders o ON oi.order_id = o.order_id
WHERE o.order_status = 'completed'
GROUP BY p.category
ORDER BY category_revenue DESC;


-- Q5: Average Order Value (AOV) by Month
-- Visualization: Line chart with target line
SELECT
    DATE_TRUNC('month', order_date) AS month,
    ROUND(AVG(total_amount), 2) AS avg_order_value,
    COUNT(DISTINCT order_id) AS total_orders,
    COUNT(DISTINCT customer_id) AS unique_customers
FROM orders
WHERE order_status = 'completed'
GROUP BY DATE_TRUNC('month', order_date)
ORDER BY month;


-- Q6: Sales by Day of Week (Heatmap Pattern)
-- Visualization: Heatmap or bar chart
SELECT
    EXTRACT(DOW FROM order_date) AS day_of_week,
    TO_CHAR(order_date, 'Day') AS day_name,
    COUNT(DISTINCT order_id) AS total_orders,
    SUM(total_amount) AS total_revenue,
    ROUND(AVG(total_amount), 2) AS avg_order_value
FROM orders
WHERE order_status = 'completed'
GROUP BY EXTRACT(DOW FROM order_date), TO_CHAR(order_date, 'Day')
ORDER BY day_of_week;


-- Q7: Revenue by Region / Country
-- Visualization: Map chart or filled map
SELECT
    c.country,
    c.city,
    COUNT(DISTINCT o.order_id) AS total_orders,
    SUM(o.total_amount) AS total_revenue,
    COUNT(DISTINCT o.customer_id) AS unique_customers,
    ROUND(AVG(o.total_amount), 2) AS avg_order_value
FROM orders o
JOIN customers c ON o.customer_id = c.customer_id
WHERE o.order_status = 'completed'
GROUP BY c.country, c.city
ORDER BY total_revenue DESC;


-- Q8: Order Status Distribution (Current Month)
-- Visualization: Stacked bar or KPI cards
SELECT
    order_status,
    COUNT(*) AS order_count,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 1) AS pct_of_total,
    SUM(total_amount) AS total_value
FROM orders
WHERE order_date >= DATE_TRUNC('month', CURRENT_DATE)
GROUP BY order_status
ORDER BY order_count DESC;
