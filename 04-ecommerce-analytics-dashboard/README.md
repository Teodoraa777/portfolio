# E-Commerce Analytics Dashboard

Interactive analytics dashboard for **420+ e-commerce stores** across Latin America, featuring RFM customer segmentation, cohort retention analysis, and Customer Lifetime Value (CLV) modeling.

## Overview

This project provides a comprehensive analytics platform for multi-store e-commerce operations. It processes transactional data from Shopify and WooCommerce stores to deliver actionable insights on customer behavior, retention patterns, and revenue optimization.

### Key Features

- **RFM Segmentation** -- Classify 15,000+ customers into actionable segments (Champions, Loyal, At Risk, Lost) using Recency, Frequency, and Monetary scoring
- **Cohort Retention Analysis** -- Track monthly cohort retention rates to identify trends in customer engagement over time
- **CLV Modeling** -- Estimate customer lifetime value and segment customers into revenue tiers for targeted marketing
- **Interactive Dashboard** -- Plotly Dash application with 4 tabs covering KPIs, segmentation, retention, and store comparisons

## Project Structure

```
04-ecommerce-analytics-dashboard/
├── README.md
├── data/
│   ├── generate_data.py        # Synthetic data generation (seed=314)
│   ├── data_dictionary.md      # Field definitions and descriptions
│   ├── stores.csv              # 420 stores
│   ├── customers.csv           # 15,000 customers
│   └── orders.csv              # 60,000 orders
├── src/
│   ├── __init__.py
│   ├── rfm.py                  # RFM analysis engine
│   ├── cohort.py               # Cohort retention analysis
│   ├── clv.py                  # Customer lifetime value modeling
│   └── funnel.py               # Conversion funnel analysis
├── dashboard/
│   └── app.py                  # Plotly Dash interactive dashboard
├── notebooks/
│   ├── create_notebooks.py     # Notebook generator
│   ├── 01_rfm_analysis.ipynb
│   ├── 02_cohort_analysis.ipynb
│   └── 03_clv_analysis.ipynb
└── results/
```

## Dataset

| Table      | Rows   | Description                                      |
|------------|--------|--------------------------------------------------|
| stores     | 420    | Store metadata (platform, category, country)     |
| customers  | 15,000 | Customer profiles with acquisition channels      |
| orders     | 60,000 | Transactions from Jan 2022 -- Dec 2024           |

Data is synthetically generated with realistic distributions:
- Order amounts follow a lognormal distribution (mean ~$50)
- Platform split: Shopify (60%), WooCommerce (40%)
- Countries span 10 LATAM markets
- Order statuses: completed (85%), cancelled (10%), refunded (5%)

## Setup

```bash
# Generate synthetic data
python data/generate_data.py

# Generate analysis notebooks
python notebooks/create_notebooks.py

# Launch dashboard
python dashboard/app.py
```

The dashboard will be available at `http://localhost:8050`.

## Tech Stack

- **Python 3.10+**
- **pandas** / **NumPy** -- Data processing
- **Plotly** / **Dash** -- Interactive visualizations and dashboard
- **Matplotlib** / **Seaborn** -- Static visualizations in notebooks
- **Faker** -- Synthetic data generation
- **SciPy** -- Statistical computations

## Analysis Highlights

### RFM Segmentation
Customers are scored on three dimensions (1--5 scale) and mapped to business segments. This enables targeted marketing strategies: re-engagement campaigns for "At Risk" customers, loyalty rewards for "Champions", and win-back offers for "Lost" customers.

### Cohort Retention
Monthly cohort matrices reveal how retention evolves over time, helping identify the impact of seasonal campaigns and platform changes on customer engagement.

### CLV Modeling
Simple CLV estimation based on historical purchase behavior and margin assumptions, with tier segmentation (Platinum, Gold, Silver, Bronze) for resource allocation.

## License

MIT
