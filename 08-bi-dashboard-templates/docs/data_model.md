# Data Model Documentation

## Star Schema Overview

The dashboard templates are built on a star schema optimized for analytical queries. The model separates transactional facts from dimensional attributes for optimal query performance.

## Entity Relationship Diagram

```mermaid
erDiagram
    ORDERS ||--o{ ORDER_ITEMS : contains
    ORDERS }o--|| CUSTOMERS : "placed by"
    ORDERS }o--|| STORES : "belongs to"
    ORDER_ITEMS }o--|| PRODUCTS : references
    PRODUCTS }o--|| CATEGORIES : "categorized in"
    CUSTOMERS }o--|| CUSTOMER_SEGMENTS : "assigned to"
    ORDERS ||--o| SHIPMENTS : "fulfilled by"
    ORDERS ||--o| RETURNS : "may have"
    STORES }o--|| WAREHOUSES : "supplied by"

    ORDERS {
        int order_id PK
        int customer_id FK
        int store_id FK
        date order_date
        varchar order_status
        decimal total_amount
        decimal discount_amount
        varchar payment_method
        timestamp created_at
    }

    ORDER_ITEMS {
        int item_id PK
        int order_id FK
        int product_id FK
        int quantity
        decimal unit_price
        decimal total_price
    }

    CUSTOMERS {
        int customer_id PK
        varchar name
        varchar email
        varchar city
        varchar country
        varchar acquisition_channel
        date first_purchase_date
        int segment_id FK
    }

    PRODUCTS {
        int product_id PK
        varchar product_name
        int category_id FK
        decimal cost
        decimal price
        varchar sku
        boolean is_active
    }

    STORES {
        int store_id PK
        varchar store_name
        varchar platform
        varchar category
        varchar country
        date launch_date
    }

    SHIPMENTS {
        int shipment_id PK
        int order_id FK
        int warehouse_id FK
        date shipped_date
        date delivered_date
        decimal shipping_cost
        int units_shipped
    }

    RETURNS {
        int return_id PK
        int order_id FK
        date return_date
        varchar reason
        decimal refund_amount
    }
```

## Fact Tables

| Table | Grain | Typical Volume | Key Measures |
|-------|-------|---------------|--------------|
| `orders` | One row per order | 10K-1M/year | total_amount, discount_amount |
| `order_items` | One row per line item | 30K-3M/year | quantity, unit_price, total_price |
| `sessions` | One row per web session | 100K-10M/year | page_views, duration, converted |
| `financial_transactions` | One row per transaction | 50K-500K/year | amount |

## Dimension Tables

| Table | Rows | Update Frequency |
|-------|------|-----------------|
| `customers` | 10K-100K | Daily (new customers) |
| `products` | 1K-50K | Weekly |
| `stores` | 1-1000 | Rarely |
| `categories` | 10-100 | Rarely |
| `warehouses` | 1-20 | Rarely |

## Indexing Recommendations

```sql
-- Orders (most queried)
CREATE INDEX idx_orders_date ON orders(order_date);
CREATE INDEX idx_orders_customer ON orders(customer_id);
CREATE INDEX idx_orders_status_date ON orders(order_status, order_date);

-- Order Items
CREATE INDEX idx_items_order ON order_items(order_id);
CREATE INDEX idx_items_product ON order_items(product_id);

-- Sessions
CREATE INDEX idx_sessions_date ON sessions(DATE(session_start));
CREATE INDEX idx_sessions_customer ON sessions(customer_id);
```
