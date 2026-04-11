-- ============================================================
-- MARKETING DASHBOARD — SQL Query Templates
-- Compatible with: PostgreSQL, BigQuery
-- Author: Laura Prieto
-- ============================================================

-- Q1: Customer Acquisition Cost (CAC) by Channel
-- Visualization: Bar chart with benchmark line
SELECT
    c.acquisition_channel,
    COUNT(DISTINCT c.customer_id) AS customers_acquired,
    SUM(mc.spend) AS total_spend,
    ROUND(SUM(mc.spend) / NULLIF(COUNT(DISTINCT c.customer_id), 0), 2) AS cac
FROM customers c
LEFT JOIN marketing_campaigns mc ON c.acquisition_channel = mc.channel
    AND DATE_TRUNC('month', c.first_purchase_date) = mc.month
GROUP BY c.acquisition_channel
ORDER BY cac;


-- Q2: Channel Attribution — Revenue by Acquisition Source
-- Visualization: Stacked bar chart
SELECT
    c.acquisition_channel,
    COUNT(DISTINCT o.order_id) AS total_orders,
    SUM(o.total_amount) AS total_revenue,
    ROUND(AVG(o.total_amount), 2) AS avg_order_value,
    ROUND(
        SUM(o.total_amount) * 100.0 / SUM(SUM(o.total_amount)) OVER (),
        1
    ) AS pct_revenue
FROM orders o
JOIN customers c ON o.customer_id = c.customer_id
WHERE o.order_status = 'completed'
GROUP BY c.acquisition_channel
ORDER BY total_revenue DESC;


-- Q3: Marketing Funnel — Visitors to Customers
-- Visualization: Funnel chart
SELECT
    'Visitors' AS stage,
    SUM(sessions) AS count,
    100.0 AS conversion_pct
FROM web_traffic
WHERE date >= DATE_TRUNC('month', CURRENT_DATE)

UNION ALL

SELECT
    'Add to Cart' AS stage,
    SUM(add_to_cart_events) AS count,
    ROUND(SUM(add_to_cart_events) * 100.0 / NULLIF(SUM(sessions), 0), 1)
FROM web_traffic
WHERE date >= DATE_TRUNC('month', CURRENT_DATE)

UNION ALL

SELECT
    'Checkout Started' AS stage,
    SUM(checkout_starts) AS count,
    ROUND(SUM(checkout_starts) * 100.0 / NULLIF(SUM(sessions), 0), 1)
FROM web_traffic
WHERE date >= DATE_TRUNC('month', CURRENT_DATE)

UNION ALL

SELECT
    'Purchase' AS stage,
    COUNT(DISTINCT order_id) AS count,
    ROUND(
        COUNT(DISTINCT order_id) * 100.0
        / NULLIF((SELECT SUM(sessions) FROM web_traffic WHERE date >= DATE_TRUNC('month', CURRENT_DATE)), 0),
        1
    )
FROM orders
WHERE order_date >= DATE_TRUNC('month', CURRENT_DATE)
  AND order_status = 'completed';


-- Q4: Customer Retention Rate by Cohort Month
-- Visualization: Heatmap
WITH cohort AS (
    SELECT
        customer_id,
        DATE_TRUNC('month', MIN(order_date)) AS cohort_month
    FROM orders
    WHERE order_status = 'completed'
    GROUP BY customer_id
),
activity AS (
    SELECT
        o.customer_id,
        c.cohort_month,
        DATE_TRUNC('month', o.order_date) AS activity_month,
        EXTRACT(YEAR FROM AGE(DATE_TRUNC('month', o.order_date), c.cohort_month)) * 12
        + EXTRACT(MONTH FROM AGE(DATE_TRUNC('month', o.order_date), c.cohort_month)) AS month_number
    FROM orders o
    JOIN cohort c ON o.customer_id = c.customer_id
    WHERE o.order_status = 'completed'
)
SELECT
    cohort_month,
    month_number,
    COUNT(DISTINCT customer_id) AS active_customers,
    ROUND(
        COUNT(DISTINCT customer_id) * 100.0
        / FIRST_VALUE(COUNT(DISTINCT customer_id)) OVER (PARTITION BY cohort_month ORDER BY month_number),
        1
    ) AS retention_pct
FROM activity
GROUP BY cohort_month, month_number
ORDER BY cohort_month, month_number;


-- Q5: New vs Returning Customers by Month
-- Visualization: Stacked area chart
WITH first_orders AS (
    SELECT customer_id, MIN(order_date) AS first_order_date
    FROM orders WHERE order_status = 'completed'
    GROUP BY customer_id
)
SELECT
    DATE_TRUNC('month', o.order_date) AS month,
    COUNT(DISTINCT CASE
        WHEN DATE_TRUNC('month', o.order_date) = DATE_TRUNC('month', f.first_order_date)
        THEN o.customer_id
    END) AS new_customers,
    COUNT(DISTINCT CASE
        WHEN DATE_TRUNC('month', o.order_date) > DATE_TRUNC('month', f.first_order_date)
        THEN o.customer_id
    END) AS returning_customers
FROM orders o
JOIN first_orders f ON o.customer_id = f.customer_id
WHERE o.order_status = 'completed'
GROUP BY DATE_TRUNC('month', o.order_date)
ORDER BY month;


-- Q6: Campaign Performance (ROAS)
-- Visualization: Table with conditional formatting
SELECT
    campaign_name,
    channel,
    spend,
    impressions,
    clicks,
    ROUND(clicks * 100.0 / NULLIF(impressions, 0), 2) AS ctr_pct,
    conversions,
    revenue_attributed,
    ROUND(revenue_attributed / NULLIF(spend, 0), 2) AS roas
FROM marketing_campaigns
WHERE month >= DATE_TRUNC('month', CURRENT_DATE - INTERVAL '3 months')
ORDER BY roas DESC;


-- Q7: Customer Lifetime Value Distribution
-- Visualization: Histogram or box plot
SELECT
    customer_id,
    COUNT(DISTINCT order_id) AS total_orders,
    SUM(total_amount) AS lifetime_revenue,
    MIN(order_date) AS first_order,
    MAX(order_date) AS last_order,
    EXTRACT(DAY FROM MAX(order_date) - MIN(order_date)) AS customer_tenure_days
FROM orders
WHERE order_status = 'completed'
GROUP BY customer_id
ORDER BY lifetime_revenue DESC;
