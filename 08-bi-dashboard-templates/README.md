# BI Dashboard Templates

![SQL](https://img.shields.io/badge/SQL-PostgreSQL%20%7C%20BigQuery-4169E1?logo=postgresql&logoColor=white)
![Power BI](https://img.shields.io/badge/Power_BI-F2C811?logo=powerbi&logoColor=black)
![Looker Studio](https://img.shields.io/badge/Looker_Studio-4285F4?logo=google&logoColor=white)

> Production-ready SQL queries and configuration guides for building executive dashboards in Power BI and Looker Studio.

## Business Context

Executive teams need real-time visibility into sales, marketing, operations, and financial KPIs. These templates provide the SQL foundation and BI tool configuration to build professional dashboards that drive decisions.

Each template includes:
- **SQL queries** compatible with PostgreSQL and BigQuery
- **Business question** each query answers
- **Visualization recommendation** for Power BI / Looker Studio
- **DAX measures** (Power BI) and calculated fields (Looker Studio)

## Templates

| Template | Key Metrics | Queries |
|----------|-------------|---------|
| [Sales Dashboard](sql/sales_dashboard.sql) | Revenue, Growth, Top Products, Moving Averages | 8 |
| [Marketing Dashboard](sql/marketing_dashboard.sql) | CAC, Channel Attribution, Funnel, ROAS | 7 |
| [Operations Dashboard](sql/operations_dashboard.sql) | Fulfillment, SLA, Throughput, Backlog | 7 |
| [E-Commerce Dashboard](sql/ecommerce_dashboard.sql) | Cart Abandonment, CLV, Conversion, AOV | 8 |
| [Financial Dashboard](sql/financial_dashboard.sql) | P&L, Cash Flow, Budget Variance, AR Aging | 7 |

## Data Model

See [Star Schema Documentation](docs/data_model.md) for the underlying data model with Mermaid ERD diagrams.

## Guides

- [Power BI Guide](docs/power_bi_guide.md) — DAX measures, data model setup, refresh configuration
- [Looker Studio Guide](docs/looker_studio_guide.md) — Calculated fields, blending, filter setup

## Tech Stack

- SQL (PostgreSQL / BigQuery compatible)
- Power BI Desktop + Service
- Looker Studio (Google Data Studio)
- DAX (Data Analysis Expressions)

## How to Use

1. Review the [data model](docs/data_model.md) and adapt table/column names to your schema
2. Copy SQL queries into your BI tool's query editor or data source
3. Follow the Power BI or Looker Studio guide for visualization setup
4. Customize DAX measures or calculated fields for your specific KPIs
