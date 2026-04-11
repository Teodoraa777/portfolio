-- ============================================================
-- OPERATIONS DASHBOARD — SQL Query Templates
-- Compatible with: PostgreSQL, BigQuery
-- Author: Laura Prieto
-- ============================================================

-- Q1: Order Fulfillment Time (Order to Delivery)
-- Visualization: Histogram + KPI card for average
SELECT
    DATE_TRUNC('month', order_date) AS month,
    ROUND(AVG(EXTRACT(DAY FROM shipped_date - order_date)), 1) AS avg_processing_days,
    ROUND(AVG(EXTRACT(DAY FROM delivered_date - shipped_date)), 1) AS avg_shipping_days,
    ROUND(AVG(EXTRACT(DAY FROM delivered_date - order_date)), 1) AS avg_total_days,
    PERCENTILE_CONT(0.95) WITHIN GROUP (
        ORDER BY EXTRACT(DAY FROM delivered_date - order_date)
    ) AS p95_total_days
FROM orders
WHERE order_status = 'completed' AND delivered_date IS NOT NULL
GROUP BY DATE_TRUNC('month', order_date)
ORDER BY month;


-- Q2: SLA Compliance Rate
-- Visualization: Gauge chart or KPI card
SELECT
    DATE_TRUNC('month', order_date) AS month,
    COUNT(*) AS total_orders,
    SUM(CASE WHEN EXTRACT(DAY FROM delivered_date - order_date) <= sla_days THEN 1 ELSE 0 END) AS on_time,
    ROUND(
        SUM(CASE WHEN EXTRACT(DAY FROM delivered_date - order_date) <= sla_days THEN 1 ELSE 0 END)
        * 100.0 / COUNT(*),
        1
    ) AS sla_compliance_pct
FROM orders
WHERE order_status = 'completed' AND delivered_date IS NOT NULL
GROUP BY DATE_TRUNC('month', order_date)
ORDER BY month;


-- Q3: Warehouse Throughput (Units Processed per Day)
-- Visualization: Line chart by warehouse
SELECT
    w.warehouse_name,
    DATE_TRUNC('week', s.shipment_date) AS week,
    SUM(s.units_shipped) AS total_units,
    COUNT(DISTINCT s.order_id) AS orders_processed,
    ROUND(SUM(s.units_shipped) * 1.0 / COUNT(DISTINCT DATE(s.shipment_date)), 0) AS avg_daily_units
FROM shipments s
JOIN warehouses w ON s.warehouse_id = w.warehouse_id
GROUP BY w.warehouse_name, DATE_TRUNC('week', s.shipment_date)
ORDER BY week, warehouse_name;


-- Q4: Return Rate by Product Category
-- Visualization: Bar chart with threshold line
SELECT
    p.category,
    COUNT(DISTINCT o.order_id) AS total_orders,
    COUNT(DISTINCT r.return_id) AS returns,
    ROUND(COUNT(DISTINCT r.return_id) * 100.0 / NULLIF(COUNT(DISTINCT o.order_id), 0), 1) AS return_rate_pct,
    SUM(r.refund_amount) AS total_refunds
FROM orders o
JOIN order_items oi ON o.order_id = oi.order_id
JOIN products p ON oi.product_id = p.product_id
LEFT JOIN returns r ON o.order_id = r.order_id
WHERE o.order_date >= CURRENT_DATE - INTERVAL '90 days'
GROUP BY p.category
ORDER BY return_rate_pct DESC;


-- Q5: Inventory Levels vs Reorder Point
-- Visualization: Table with conditional formatting (red if below reorder)
SELECT
    p.product_id,
    p.product_name,
    p.category,
    i.quantity_on_hand,
    i.reorder_point,
    i.quantity_on_hand - i.reorder_point AS stock_buffer,
    CASE
        WHEN i.quantity_on_hand <= 0 THEN 'Out of Stock'
        WHEN i.quantity_on_hand <= i.reorder_point THEN 'Reorder Now'
        WHEN i.quantity_on_hand <= i.reorder_point * 1.5 THEN 'Low Stock'
        ELSE 'Adequate'
    END AS stock_status
FROM inventory i
JOIN products p ON i.product_id = p.product_id
ORDER BY stock_buffer ASC;


-- Q6: Order Backlog (Pending Orders Aging)
-- Visualization: Stacked bar by age bucket
SELECT
    CASE
        WHEN EXTRACT(DAY FROM CURRENT_DATE - order_date) <= 1 THEN '0-1 days'
        WHEN EXTRACT(DAY FROM CURRENT_DATE - order_date) <= 3 THEN '2-3 days'
        WHEN EXTRACT(DAY FROM CURRENT_DATE - order_date) <= 7 THEN '4-7 days'
        ELSE '7+ days'
    END AS age_bucket,
    COUNT(*) AS pending_orders,
    SUM(total_amount) AS pending_value
FROM orders
WHERE order_status = 'pending'
GROUP BY
    CASE
        WHEN EXTRACT(DAY FROM CURRENT_DATE - order_date) <= 1 THEN '0-1 days'
        WHEN EXTRACT(DAY FROM CURRENT_DATE - order_date) <= 3 THEN '2-3 days'
        WHEN EXTRACT(DAY FROM CURRENT_DATE - order_date) <= 7 THEN '4-7 days'
        ELSE '7+ days'
    END
ORDER BY
    CASE age_bucket
        WHEN '0-1 days' THEN 1
        WHEN '2-3 days' THEN 2
        WHEN '4-7 days' THEN 3
        ELSE 4
    END;


-- Q7: Shipping Cost as Percentage of Revenue
-- Visualization: Line chart (trend)
SELECT
    DATE_TRUNC('month', o.order_date) AS month,
    SUM(o.total_amount) AS revenue,
    SUM(s.shipping_cost) AS shipping_costs,
    ROUND(SUM(s.shipping_cost) * 100.0 / NULLIF(SUM(o.total_amount), 0), 1) AS shipping_pct_revenue
FROM orders o
JOIN shipments s ON o.order_id = s.order_id
WHERE o.order_status = 'completed'
GROUP BY DATE_TRUNC('month', o.order_date)
ORDER BY month;
