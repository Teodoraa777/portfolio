# Looker Studio Implementation Guide

## Overview

This guide explains how to implement the SQL dashboard templates in Google Looker Studio (formerly Data Studio), using BigQuery or PostgreSQL as the data source.

## Data Source Setup

### Option A: BigQuery (Recommended for Google ecosystem)

1. Open [Looker Studio](https://lookerstudio.google.com/)
2. Create New Report → Add Data → BigQuery
3. Select your project, dataset, and table
4. Or use **Custom Query** to paste the SQL templates directly

### Option B: PostgreSQL via Community Connector

1. Add Data → Partner Connectors → PostgreSQL
2. Enter host, port, database, username, password
3. Select the relevant tables or use custom queries

### Option C: CSV Upload (for demos)

1. Add Data → File Upload → CSV
2. Upload exported query results
3. Useful for presentations without live database access

## Dashboard Templates

### 1. Sales Dashboard

**Data source:** `sales_dashboard.sql` queries

| Metric | Calculated Field | Formula |
|--------|-----------------|---------|
| Total Revenue | `SUM(total_revenue)` | Direct from query |
| Revenue Growth | `Revenue_Growth` | `(Current - Previous) / Previous * 100` |
| Moving Average | `MA_7d` | Use BigQuery window function in query |
| YoY Growth | `YoY_Pct` | `(This Year - Last Year) / Last Year * 100` |

**Visualizations:**
- Scorecard: Total Revenue, Order Count, AOV
- Time Series: Revenue trend with 7-day MA
- Bar Chart: Top 10 products by revenue
- Geo Map: Revenue by region
- Table: Monthly breakdown with YoY comparison

### 2. Marketing Dashboard

**Data source:** `marketing_dashboard.sql` queries

| Metric | Calculated Field | Formula |
|--------|-----------------|---------|
| CAC | `Customer_Acq_Cost` | `SUM(spend) / COUNT(new_customers)` |
| ROAS | `Return_On_Ad_Spend` | `SUM(revenue) / SUM(spend)` |
| Conversion Rate | `Conv_Rate` | `conversions / clicks * 100` |

**Visualizations:**
- Scorecard: CAC, ROAS, Total Spend
- Stacked Bar: Spend by channel
- Funnel: Impressions → Clicks → Leads → Customers
- Line Chart: CAC trend over time
- Pie Chart: Channel attribution

### 3. Operations Dashboard

**Data source:** `operations_dashboard.sql` queries

| Metric | Calculated Field | Formula |
|--------|-----------------|---------|
| Fulfillment Rate | `Fulfill_Rate` | `fulfilled / total_orders * 100` |
| Avg Processing Time | `Avg_Process_hrs` | `AVG(processing_time)` |
| SLA Compliance | `SLA_Pct` | `on_time / total * 100` |

**Visualizations:**
- Gauge: SLA compliance (target: 95%)
- Bar Chart: Processing time by warehouse
- Heatmap: Orders by hour of day / day of week
- Table: Carrier performance comparison

### 4. E-Commerce Dashboard

**Data source:** `ecommerce_dashboard.sql` queries

| Metric | Calculated Field | Formula |
|--------|-----------------|---------|
| Cart Abandonment | `Abandon_Rate` | `1 - (completed / carts_created) * 100` |
| CLV | `Customer_LTV` | From query: `avg_order * frequency * lifespan` |
| Retention Rate | `Retention` | `returning / total_customers * 100` |

**Visualizations:**
- Scorecard: Active Customers, CLV, Abandonment Rate
- Cohort Heatmap: Monthly retention rates
- Bar Chart: RFM segment distribution
- Funnel: Browse → Cart → Checkout → Purchase
- Time Series: CLV trend by acquisition cohort

### 5. Financial Dashboard

**Data source:** `financial_dashboard.sql` queries

| Metric | Calculated Field | Formula |
|--------|-----------------|---------|
| Gross Margin | `Gross_Margin_Pct` | `(revenue - cogs) / revenue * 100` |
| Operating Margin | `Op_Margin_Pct` | `operating_income / revenue * 100` |
| Budget Variance | `Variance_Pct` | `(actual - budget) / budget * 100` |

**Visualizations:**
- Scorecard: Revenue, Gross Margin %, Net Income
- Waterfall Chart: P&L breakdown
- Line Chart: Cash flow trend
- Bar Chart: Budget vs. Actual by department
- Table: Monthly financial summary

## Calculated Fields in Looker Studio

### Common Patterns

```sql
-- Conditional formatting
CASE
  WHEN Revenue_Growth > 0 THEN "Positive"
  WHEN Revenue_Growth < 0 THEN "Negative"
  ELSE "Flat"
END

-- Running total (use in time series)
RUNNING_SUM(SUM(revenue))

-- Percentage of total
SUM(revenue) / RUNNING_SUM(SUM(revenue))

-- Date formatting
FORMAT_DATETIME("%Y-%m", order_date)

-- Null handling
IFNULL(field_name, 0)
```

### Custom Date Ranges

Looker Studio supports:
- Auto date range controls (built-in)
- Comparison periods (previous period, previous year)
- Custom calendar controls bound to date fields

### Blending Data Sources

When queries span multiple tables:

1. Add each query as a separate data source
2. Use **Blend Data** to join on common keys (date, store_id, product_id)
3. Set the join type (Left Outer for most dashboards)
4. Configure the join keys in the blend configuration

## Formatting Best Practices

| Element | Recommendation |
|---------|---------------|
| Fonts | Roboto (default) or Montserrat |
| Colors | Use consistent brand palette; limit to 5–7 colors |
| Layout | 12-column grid; group related metrics |
| Filters | Add date range + key dimension filters at top |
| Mobile | Enable responsive layout; test at 360px width |

## Sharing & Embedding

- **View-only link:** Share → Get report link
- **Scheduled email:** Share → Schedule email delivery (PDF)
- **Embed:** File → Embed report → Copy iframe code
- **Download:** Right-click chart → Download as CSV/PNG

## Performance Tips

1. Use **Extract Data** connector for large datasets (materializes the query)
2. Limit date ranges with default filters
3. Pre-aggregate in SQL rather than using Looker Studio calculations
4. Use BigQuery BI Engine for sub-second dashboards
5. Cache reports for 12 hours (default) or customize in data source settings
