# Power BI Implementation Guide

## Data Model Setup

### 1. Import Data Sources

Connect to your database via **Get Data > PostgreSQL/SQL Server/BigQuery**. Import the following tables:
- `orders`, `order_items`, `customers`, `products`, `stores`

### 2. Relationships

Configure relationships in the Model view:
- `orders[customer_id]` → `customers[customer_id]` (Many-to-One)
- `order_items[order_id]` → `orders[order_id]` (Many-to-One)
- `order_items[product_id]` → `products[product_id]` (Many-to-One)
- `orders[store_id]` → `stores[store_id]` (Many-to-One)

### 3. Date Table

Create a dedicated Date dimension for time intelligence:

```dax
DateTable =
ADDCOLUMNS(
    CALENDARAUTO(),
    "Year", YEAR([Date]),
    "Quarter", "Q" & FORMAT([Date], "Q"),
    "Month", FORMAT([Date], "MMMM"),
    "MonthNum", MONTH([Date]),
    "Week", WEEKNUM([Date]),
    "DayOfWeek", FORMAT([Date], "dddd"),
    "IsWeekend", IF(WEEKDAY([Date], 2) >= 6, TRUE, FALSE)
)
```

## Essential DAX Measures

### Revenue & Orders

```dax
// Total Revenue
Total Revenue =
CALCULATE(
    SUM(orders[total_amount]),
    orders[order_status] = "completed"
)

// Revenue YoY Growth
Revenue YoY% =
VAR CurrentRevenue = [Total Revenue]
VAR PriorYearRevenue = CALCULATE([Total Revenue], SAMEPERIODLASTYEAR(DateTable[Date]))
RETURN
DIVIDE(CurrentRevenue - PriorYearRevenue, PriorYearRevenue, 0)

// Revenue MoM Growth
Revenue MoM% =
VAR CurrentRevenue = [Total Revenue]
VAR PriorMonthRevenue = CALCULATE([Total Revenue], DATEADD(DateTable[Date], -1, MONTH))
RETURN
DIVIDE(CurrentRevenue - PriorMonthRevenue, PriorMonthRevenue, 0)

// Running Total Revenue (YTD)
Revenue YTD =
TOTALYTD([Total Revenue], DateTable[Date])

// Average Order Value
AOV = DIVIDE([Total Revenue], [Total Orders], 0)

// Total Orders
Total Orders =
CALCULATE(
    DISTINCTCOUNT(orders[order_id]),
    orders[order_status] = "completed"
)
```

### Customer Metrics

```dax
// Unique Customers
Unique Customers =
CALCULATE(
    DISTINCTCOUNT(orders[customer_id]),
    orders[order_status] = "completed"
)

// New Customers (first purchase in period)
New Customers =
VAR CurrentPeriodStart = MIN(DateTable[Date])
VAR CurrentPeriodEnd = MAX(DateTable[Date])
RETURN
CALCULATE(
    DISTINCTCOUNT(customers[customer_id]),
    FILTER(
        customers,
        customers[first_purchase_date] >= CurrentPeriodStart &&
        customers[first_purchase_date] <= CurrentPeriodEnd
    )
)

// Repeat Purchase Rate
Repeat Rate% =
VAR TotalCustomers = [Unique Customers]
VAR RepeatCustomers =
    CALCULATE(
        DISTINCTCOUNT(orders[customer_id]),
        FILTER(
            SUMMARIZE(orders, orders[customer_id], "OrderCount", COUNT(orders[order_id])),
            [OrderCount] > 1
        )
    )
RETURN
DIVIDE(RepeatCustomers, TotalCustomers, 0)
```

### Moving Averages

```dax
// 7-Day Moving Average Revenue
Revenue 7d MA =
AVERAGEX(
    DATESINPERIOD(DateTable[Date], MAX(DateTable[Date]), -7, DAY),
    [Total Revenue]
)

// 30-Day Moving Average Revenue
Revenue 30d MA =
AVERAGEX(
    DATESINPERIOD(DateTable[Date], MAX(DateTable[Date]), -30, DAY),
    [Total Revenue]
)
```

## Refresh Configuration

| Data Source | Refresh Schedule | Method |
|-------------|-----------------|--------|
| Orders | Every 2 hours | Incremental (by order_date) |
| Customers | Daily (6 AM) | Full refresh |
| Products | Daily (6 AM) | Full refresh |
| Sessions | Every 4 hours | Incremental |

### Incremental Refresh Setup

1. Create `RangeStart` and `RangeEnd` parameters (DateTime type)
2. Filter `orders` table: `order_date >= RangeStart AND order_date < RangeEnd`
3. Configure incremental refresh: Store 2 years, refresh last 7 days

## Best Practices

1. **Use star schema** — avoid snowflake complexity for dashboards
2. **Limit visuals per page** to 6-8 for performance
3. **Use bookmarks** for guided navigation instead of many pages
4. **Implement RLS** (Row-Level Security) for multi-tenant access
5. **Use measures, not calculated columns** for aggregations
6. **Format numbers consistently** — currency with 2 decimals, percentages with 1
