# Data Dictionary

Documentation for all datasets in the Shopify/WooCommerce Store Analytics project. All data is synthetically generated with `seed=999`.

---

## stores.csv

Store-level information for 420 e-commerce businesses.

| Column | Type | Description |
|---|---|---|
| `store_id` | int | Unique store identifier (1-420) |
| `name` | str | Store name (generated) |
| `platform` | str | E-commerce platform: `Shopify` (60%) or `WooCommerce` (40%) |
| `category` | str | Primary product category: Fashion, Electronics, Home, Beauty, Food, Sports, Books, Toys |
| `country` | str | Country of operation (predominantly LATAM: Mexico, Colombia, Argentina, Chile, Peru, Brazil, Ecuador, Uruguay) |
| `monthly_revenue` | float | Average monthly revenue in USD |
| `created_date` | date | Store creation date (2019-01-01 to 2024-12-31) |

---

## products.csv

Product catalog across all stores (~5,000 rows).

| Column | Type | Description |
|---|---|---|
| `product_id` | int | Unique product identifier |
| `store_id` | int | Foreign key to `stores.store_id` |
| `name` | str | Product name (generated) |
| `category` | str | Product sub-category |
| `price` | float | Current selling price in USD (log-normal distribution) |
| `cost` | float | Unit cost / COGS in USD (30-70% of price) |
| `stock_quantity` | int | Current units in stock |

---

## ab_tests.csv

A/B test results for 50 experiments across various stores.

| Column | Type | Description |
|---|---|---|
| `test_id` | int | Unique test identifier (1-50) |
| `store_id` | int | Foreign key to `stores.store_id` |
| `test_name` | str | Type of test: `button_color`, `layout`, `pricing`, `headline` |
| `variant_a_conversions` | int | Number of conversions for control variant (A) |
| `variant_a_visitors` | int | Number of visitors shown variant A |
| `variant_b_conversions` | int | Number of conversions for treatment variant (B) |
| `variant_b_visitors` | int | Number of visitors shown variant B |

**Notes**: Conversion rate = conversions / visitors. Some tests are designed to show statistically significant differences (p < 0.05) while others are not.

---

## price_history.csv

Historical price and sales observations (~10,000 rows) used for elasticity estimation.

| Column | Type | Description |
|---|---|---|
| `product_id` | int | Foreign key to `products.product_id` |
| `date` | date | Observation date |
| `price` | float | Selling price on that date in USD |
| `quantity_sold` | int | Units sold on that date |

**Notes**: Prices vary over time due to promotions, seasonal adjustments, and A/B pricing tests. The relationship between `log(price)` and `log(quantity)` reveals the price elasticity of demand.

---

## inventory.csv

Inventory parameters for replenishment optimization (~5,000 rows).

| Column | Type | Description |
|---|---|---|
| `product_id` | int | Foreign key to `products.product_id` |
| `store_id` | int | Foreign key to `stores.store_id` |
| `daily_demand_mean` | float | Average daily unit demand |
| `daily_demand_std` | float | Standard deviation of daily demand |
| `lead_time_days` | int | Supplier lead time in calendar days |
| `holding_cost_per_unit` | float | Annual holding/carrying cost per unit in USD |
| `order_cost` | float | Fixed cost per replenishment order in USD |

**Notes**: Used for Economic Order Quantity (EOQ), safety stock, and reorder point calculations. Service level default is 95% (z = 1.645).
