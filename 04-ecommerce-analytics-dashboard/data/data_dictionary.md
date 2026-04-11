# Data Dictionary

## stores.csv

| Column      | Type    | Description                                                    |
|-------------|---------|----------------------------------------------------------------|
| store_id    | int     | Unique store identifier (1--420)                               |
| store_name  | string  | Business name (generated with Faker)                           |
| platform    | string  | E-commerce platform: Shopify (60%) or WooCommerce (40%)        |
| category    | string  | Product category (Fashion, Electronics, Beauty, etc.)          |
| launch_date | date    | Store launch date (2018--2022)                                 |
| country     | string  | Country of operation (10 LATAM countries)                      |

## customers.csv

| Column              | Type    | Description                                               |
|---------------------|---------|-----------------------------------------------------------|
| customer_id         | int     | Unique customer identifier (1--15,000)                    |
| store_id            | int     | Foreign key to stores table                               |
| first_purchase_date | date    | Date of first purchase (2022--2024)                       |
| acquisition_channel | string  | Channel: Organic Search, Paid Search, Social Media, Email, Referral, Direct |

## orders.csv

| Column         | Type    | Description                                                |
|----------------|---------|-------------------------------------------------------------|
| order_id       | int     | Unique order identifier (1--60,000)                        |
| customer_id    | int     | Foreign key to customers table                             |
| store_id       | int     | Foreign key to stores table                                |
| order_date     | date    | Date the order was placed (2022-01-01 to 2024-12-31)       |
| total_amount   | float   | Order total in USD, lognormal distribution (mean ~$50)     |
| order_status   | string  | Status: completed (85%), cancelled (10%), refunded (5%)    |
| payment_method | string  | Payment method: Credit Card, Debit Card, PayPal, Bank Transfer, Cash on Delivery |

## Notes

- All monetary values are in USD.
- Data is synthetically generated with seed=314 for reproducibility.
- Customer-store relationships are many-to-one (each customer belongs to one store).
- Orders reference both customer and store for denormalized querying.
