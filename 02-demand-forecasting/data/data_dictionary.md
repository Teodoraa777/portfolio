# Data Dictionary -- Retail Sales

## retail_sales.csv

| Column | Type | Description |
|--------|------|-------------|
| `date` | date (YYYY-MM-DD) | Calendar date of the observation |
| `sales` | float | Daily aggregate units sold across the store. Includes trend, weekly seasonality, annual seasonality, and random noise components. |

### Data Details

- **Rows**: 1,095 (3 full years: 2021-01-01 to 2023-12-31)
- **Granularity**: Daily, single-store aggregate
- **Source**: Synthetically generated with seed=123
- **Missing values**: None
