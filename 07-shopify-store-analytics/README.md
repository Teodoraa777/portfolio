# Shopify / WooCommerce Store Analytics

![Python](https://img.shields.io/badge/Python-3.9%2B-blue?logo=python&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-2.x-150458?logo=pandas&logoColor=white)
![SciPy](https://img.shields.io/badge/SciPy-Statistics-8CAAE6?logo=scipy&logoColor=white)
![NumPy](https://img.shields.io/badge/NumPy-Scientific-013243?logo=numpy&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)

> Data-driven analytics toolkit for **420 simulated e-commerce stores** across Shopify and WooCommerce, covering A/B testing, pricing optimization, inventory management, and store performance benchmarking.

---

## Overview

This project demonstrates the analytical workflow I apply when consulting for e-commerce businesses. Having worked with **400+ stores** on Shopify and WooCommerce, I built this toolkit to showcase the core analyses that drive real revenue improvements:

| Analysis Module | Business Question |
|---|---|
| **A/B Testing** | Which variant actually converts better, and how confident are we? |
| **Pricing Optimization** | What price maximizes profit given demand elasticity? |
| **Inventory Management** | How much to order, when to reorder, and which SKUs matter most? |
| **Store Metrics** | How do stores compare, and which ones need attention? |

The dataset simulates **420 stores** (60% Shopify, 40% WooCommerce) across 8 product categories, with operations primarily in Latin American markets.

## Key Results

- **A/B Testing**: Identified statistically significant winners in ~40% of tests using both frequentist (chi-square) and Bayesian approaches, with expected conversion lifts of 5-25%.
- **Pricing**: Estimated price elasticities via log-log regression; computed optimal markup prices using the Lerner index, projecting 8-15% profit improvements on repriced SKUs.
- **Inventory**: Applied EOQ and safety-stock models to reduce projected holding costs by 12-20% while maintaining a 95% service level.
- **Platform Comparison**: Quantified revenue and AOV differences between Shopify and WooCommerce stores with anomaly detection for underperforming outliers.

## Project Structure

```
07-shopify-store-analytics/
├── README.md
├── data/
│   ├── generate_data.py          # Synthetic data generation (seed=999)
│   ├── data_dictionary.md        # Schema documentation for all tables
│   ├── stores.csv                # 420 stores
│   ├── products.csv              # ~5,000 products
│   ├── ab_tests.csv              # 50 A/B tests
│   ├── price_history.csv         # ~10,000 price/quantity observations
│   └── inventory.csv             # ~5,000 inventory records
├── src/
│   ├── __init__.py
│   ├── ab_testing.py             # ABTestAnalyzer: chi-square, Bayesian A/B
│   ├── pricing.py                # PricingOptimizer: elasticity, optimal price
│   ├── inventory.py              # InventoryOptimizer: EOQ, safety stock, ABC
│   └── store_metrics.py          # StoreMetrics: KPIs, rankings, anomalies
├── notebooks/
│   ├── create_notebooks.py       # Generates analysis notebooks
│   ├── 01_ab_testing.ipynb
│   ├── 02_pricing_optimization.ipynb
│   └── 03_inventory_management.ipynb
└── results/
    └── .gitkeep
```

## Getting Started

### Prerequisites

```bash
pip install pandas numpy scipy matplotlib seaborn nbformat
```

### Generate Data

```bash
cd data
python generate_data.py
```

### Run Analyses

Open the notebooks in Jupyter:

```bash
cd notebooks
jupyter notebook
```

Or generate the notebook files first:

```bash
cd notebooks
python create_notebooks.py
```

### Use as a Library

```python
from src.ab_testing import ABTestAnalyzer
from src.pricing import PricingOptimizer
from src.inventory import InventoryOptimizer
from src.store_metrics import StoreMetrics

# A/B test analysis
analyzer = ABTestAnalyzer()
result = analyzer.chi_square_test(
    conversions_a=120, visitors_a=1000,
    conversions_b=150, visitors_b=1000
)

# Pricing optimization
optimizer = PricingOptimizer()
elasticity = optimizer.estimate_elasticity(prices, quantities)
best_price = optimizer.optimal_price(cost=10.0, elasticity=-1.8, current_price=25.0)

# Inventory management
inv = InventoryOptimizer()
eoq = inv.economic_order_quantity(demand=1200, order_cost=50, holding_cost=2.5)
rop = inv.reorder_point(demand_mean=100, demand_std=20, lead_time=7)
```

## Methodology

- **A/B Testing**: Chi-square test for proportions, Welch's t-test for revenue, and Bayesian Beta-Binomial model for probabilistic inference.
- **Pricing**: Log-log demand regression to estimate price elasticity; Lerner index markup rule for profit-maximizing price.
- **Inventory**: Classical EOQ model, normal-distribution safety stock at configurable service level, and ABC/Pareto classification.
- **Anomaly Detection**: Z-score method for identifying outlier stores.

## Author

**Laura Prieto** -- Freelance Data Analyst & E-commerce Consultant
- GitHub: [Teodora777](https://github.com/Teodora777)
- Experience: 400+ Shopify/WooCommerce stores analyzed

## License

This project is provided under the MIT License.
