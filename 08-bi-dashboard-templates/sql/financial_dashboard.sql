-- ============================================================
-- FINANCIAL DASHBOARD — SQL Query Templates
-- Compatible with: PostgreSQL, BigQuery
-- Author: Laura Prieto
-- ============================================================

-- Q1: Monthly P&L Summary
-- Visualization: Waterfall chart or table
SELECT
    DATE_TRUNC('month', transaction_date) AS month,
    SUM(CASE WHEN account_type = 'Revenue' THEN amount ELSE 0 END) AS total_revenue,
    SUM(CASE WHEN account_type = 'COGS' THEN amount ELSE 0 END) AS cost_of_goods,
    SUM(CASE WHEN account_type = 'Revenue' THEN amount ELSE 0 END)
    - SUM(CASE WHEN account_type = 'COGS' THEN amount ELSE 0 END) AS gross_profit,
    SUM(CASE WHEN account_type = 'Operating Expense' THEN amount ELSE 0 END) AS operating_expenses,
    SUM(CASE WHEN account_type = 'Revenue' THEN amount ELSE 0 END)
    - SUM(CASE WHEN account_type = 'COGS' THEN amount ELSE 0 END)
    - SUM(CASE WHEN account_type = 'Operating Expense' THEN amount ELSE 0 END) AS net_income,
    ROUND(
        (SUM(CASE WHEN account_type = 'Revenue' THEN amount ELSE 0 END)
         - SUM(CASE WHEN account_type = 'COGS' THEN amount ELSE 0 END))
        * 100.0
        / NULLIF(SUM(CASE WHEN account_type = 'Revenue' THEN amount ELSE 0 END), 0),
        1
    ) AS gross_margin_pct
FROM financial_transactions
GROUP BY DATE_TRUNC('month', transaction_date)
ORDER BY month;


-- Q2: Budget vs Actual Variance
-- Visualization: Grouped bar chart with variance indicators
SELECT
    b.department,
    b.category,
    b.budget_amount,
    COALESCE(a.actual_amount, 0) AS actual_amount,
    b.budget_amount - COALESCE(a.actual_amount, 0) AS variance,
    ROUND(
        (COALESCE(a.actual_amount, 0) - b.budget_amount) * 100.0
        / NULLIF(b.budget_amount, 0),
        1
    ) AS variance_pct
FROM budgets b
LEFT JOIN (
    SELECT department, category, SUM(amount) AS actual_amount
    FROM financial_transactions
    WHERE DATE_TRUNC('month', transaction_date) = DATE_TRUNC('month', CURRENT_DATE)
    GROUP BY department, category
) a ON b.department = a.department AND b.category = a.category
WHERE b.month = DATE_TRUNC('month', CURRENT_DATE)
ORDER BY ABS(b.budget_amount - COALESCE(a.actual_amount, 0)) DESC;


-- Q3: Cash Flow Statement (Simplified)
-- Visualization: Waterfall chart
SELECT
    DATE_TRUNC('month', transaction_date) AS month,
    SUM(CASE WHEN cash_flow_type = 'Operating' AND amount > 0 THEN amount ELSE 0 END) AS operating_inflows,
    SUM(CASE WHEN cash_flow_type = 'Operating' AND amount < 0 THEN amount ELSE 0 END) AS operating_outflows,
    SUM(CASE WHEN cash_flow_type = 'Operating' THEN amount ELSE 0 END) AS net_operating,
    SUM(CASE WHEN cash_flow_type = 'Investing' THEN amount ELSE 0 END) AS net_investing,
    SUM(CASE WHEN cash_flow_type = 'Financing' THEN amount ELSE 0 END) AS net_financing,
    SUM(amount) AS net_cash_flow
FROM cash_flow
GROUP BY DATE_TRUNC('month', transaction_date)
ORDER BY month;


-- Q4: Accounts Receivable Aging
-- Visualization: Stacked bar by age bucket
SELECT
    CASE
        WHEN days_outstanding <= 30 THEN '0-30 days'
        WHEN days_outstanding <= 60 THEN '31-60 days'
        WHEN days_outstanding <= 90 THEN '61-90 days'
        ELSE '90+ days'
    END AS aging_bucket,
    COUNT(*) AS invoice_count,
    SUM(outstanding_amount) AS total_outstanding,
    ROUND(AVG(outstanding_amount), 2) AS avg_invoice_amount
FROM (
    SELECT
        invoice_id,
        outstanding_amount,
        EXTRACT(DAY FROM CURRENT_DATE - due_date) AS days_outstanding
    FROM invoices
    WHERE status = 'outstanding'
) aged
GROUP BY
    CASE
        WHEN days_outstanding <= 30 THEN '0-30 days'
        WHEN days_outstanding <= 60 THEN '31-60 days'
        WHEN days_outstanding <= 90 THEN '61-90 days'
        ELSE '90+ days'
    END
ORDER BY
    CASE aging_bucket
        WHEN '0-30 days' THEN 1
        WHEN '31-60 days' THEN 2
        WHEN '61-90 days' THEN 3
        ELSE 4
    END;


-- Q5: Expense Breakdown by Department
-- Visualization: Treemap or sunburst
SELECT
    department,
    category,
    SUM(amount) AS total_expense,
    ROUND(SUM(amount) * 100.0 / SUM(SUM(amount)) OVER (), 1) AS pct_of_total
FROM financial_transactions
WHERE account_type IN ('Operating Expense', 'COGS')
  AND DATE_TRUNC('quarter', transaction_date) = DATE_TRUNC('quarter', CURRENT_DATE)
GROUP BY department, category
ORDER BY total_expense DESC;


-- Q6: Revenue Forecast vs Actual (Rolling)
-- Visualization: Line chart with confidence bands
SELECT
    DATE_TRUNC('month', d.date) AS month,
    SUM(a.revenue) AS actual_revenue,
    f.forecast_revenue,
    f.forecast_lower,
    f.forecast_upper,
    ROUND(
        ABS(SUM(a.revenue) - f.forecast_revenue) * 100.0
        / NULLIF(SUM(a.revenue), 0),
        1
    ) AS forecast_error_pct
FROM date_dim d
LEFT JOIN daily_revenue a ON d.date = a.date
LEFT JOIN revenue_forecasts f ON DATE_TRUNC('month', d.date) = f.month
GROUP BY DATE_TRUNC('month', d.date), f.forecast_revenue, f.forecast_lower, f.forecast_upper
ORDER BY month;


-- Q7: Key Financial Ratios (Monthly)
-- Visualization: KPI cards with trend sparklines
SELECT
    DATE_TRUNC('month', transaction_date) AS month,
    -- Gross Margin
    ROUND(
        SUM(CASE WHEN account_type = 'Revenue' THEN amount ELSE 0 END
            - CASE WHEN account_type = 'COGS' THEN amount ELSE 0 END)
        * 100.0
        / NULLIF(SUM(CASE WHEN account_type = 'Revenue' THEN amount ELSE 0 END), 0),
        1
    ) AS gross_margin_pct,
    -- Operating Margin
    ROUND(
        (SUM(CASE WHEN account_type = 'Revenue' THEN amount ELSE 0 END)
         - SUM(CASE WHEN account_type IN ('COGS', 'Operating Expense') THEN amount ELSE 0 END))
        * 100.0
        / NULLIF(SUM(CASE WHEN account_type = 'Revenue' THEN amount ELSE 0 END), 0),
        1
    ) AS operating_margin_pct,
    -- Revenue per employee (if headcount available)
    ROUND(
        SUM(CASE WHEN account_type = 'Revenue' THEN amount ELSE 0 END) / NULLIF(MAX(headcount), 0),
        0
    ) AS revenue_per_employee
FROM financial_transactions
LEFT JOIN monthly_headcount ON DATE_TRUNC('month', transaction_date) = monthly_headcount.month
GROUP BY DATE_TRUNC('month', transaction_date)
ORDER BY month;
