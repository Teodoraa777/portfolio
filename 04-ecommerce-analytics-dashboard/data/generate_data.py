"""
Generate synthetic multi-store e-commerce data for analytics dashboard.

Creates three CSV files:
- stores.csv (420 rows): Store metadata
- customers.csv (15,000 rows): Customer profiles
- orders.csv (60,000 rows): Transaction records

All data uses seed=314 for reproducibility.
"""

import os
import numpy as np
import pandas as pd
from faker import Faker

SEED = 314
OUTPUT_DIR = os.path.dirname(os.path.abspath(__file__))

fake = Faker()
Faker.seed(SEED)
rng = np.random.default_rng(SEED)


def generate_stores(n: int = 420) -> pd.DataFrame:
    """Generate store metadata."""
    platforms = rng.choice(
        ["Shopify", "WooCommerce"], size=n, p=[0.6, 0.4]
    )
    categories = rng.choice(
        ["Fashion", "Electronics", "Home & Garden", "Beauty", "Food & Beverage",
         "Sports", "Toys", "Books", "Health", "Pet Supplies"],
        size=n,
    )
    countries = rng.choice(
        ["Mexico", "Brazil", "Colombia", "Argentina", "Chile",
         "Peru", "Ecuador", "Uruguay", "Costa Rica", "Panama"],
        size=n,
    )
    launch_dates = pd.to_datetime(
        rng.integers(
            pd.Timestamp("2018-01-01").value // 10**9,
            pd.Timestamp("2022-06-01").value // 10**9,
            size=n,
        ),
        unit="s",
    ).date

    stores = pd.DataFrame({
        "store_id": range(1, n + 1),
        "store_name": [fake.company() for _ in range(n)],
        "platform": platforms,
        "category": categories,
        "launch_date": launch_dates,
        "country": countries,
    })
    return stores


def generate_customers(n: int = 15_000, stores: pd.DataFrame = None) -> pd.DataFrame:
    """Generate customer profiles linked to stores."""
    store_ids = rng.choice(stores["store_id"].values, size=n)
    channels = rng.choice(
        ["Organic Search", "Paid Search", "Social Media", "Email", "Referral", "Direct"],
        size=n,
        p=[0.25, 0.20, 0.20, 0.15, 0.10, 0.10],
    )
    first_purchase_dates = pd.to_datetime(
        rng.integers(
            pd.Timestamp("2022-01-01").value // 10**9,
            pd.Timestamp("2024-06-01").value // 10**9,
            size=n,
        ),
        unit="s",
    ).date

    customers = pd.DataFrame({
        "customer_id": range(1, n + 1),
        "store_id": store_ids,
        "first_purchase_date": first_purchase_dates,
        "acquisition_channel": channels,
    })
    return customers


def generate_orders(n: int = 60_000, customers: pd.DataFrame = None) -> pd.DataFrame:
    """Generate order transactions."""
    customer_sample = customers.sample(n=n, replace=True, random_state=SEED)
    customer_ids = customer_sample["customer_id"].values
    store_ids = customer_sample["store_id"].values

    # Order dates between 2022-01-01 and 2024-12-31
    order_dates = pd.to_datetime(
        rng.integers(
            pd.Timestamp("2022-01-01").value // 10**9,
            pd.Timestamp("2024-12-31").value // 10**9,
            size=n,
        ),
        unit="s",
    ).date

    # Lognormal distribution for order amounts, mean ~50
    # lognormal params: if we want mean=50, sigma=0.8 => mu = ln(50) - sigma^2/2
    sigma = 0.8
    mu = np.log(50) - sigma**2 / 2
    amounts = np.round(rng.lognormal(mean=mu, sigma=sigma, size=n), 2)

    statuses = rng.choice(
        ["completed", "cancelled", "refunded"],
        size=n,
        p=[0.85, 0.10, 0.05],
    )
    payment_methods = rng.choice(
        ["Credit Card", "Debit Card", "PayPal", "Bank Transfer", "Cash on Delivery"],
        size=n,
        p=[0.40, 0.25, 0.20, 0.10, 0.05],
    )

    orders = pd.DataFrame({
        "order_id": range(1, n + 1),
        "customer_id": customer_ids,
        "store_id": store_ids,
        "order_date": order_dates,
        "total_amount": amounts,
        "order_status": statuses,
        "payment_method": payment_methods,
    })
    return orders


def main():
    """Generate all datasets and save to CSV."""
    print("Generating stores...")
    stores = generate_stores()
    print(f"  Created {len(stores)} stores")

    print("Generating customers...")
    customers = generate_customers(stores=stores)
    print(f"  Created {len(customers)} customers")

    print("Generating orders...")
    orders = generate_orders(customers=customers)
    print(f"  Created {len(orders)} orders")

    # Save to CSV
    stores.to_csv(os.path.join(OUTPUT_DIR, "stores.csv"), index=False)
    customers.to_csv(os.path.join(OUTPUT_DIR, "customers.csv"), index=False)
    orders.to_csv(os.path.join(OUTPUT_DIR, "orders.csv"), index=False)

    print(f"\nFiles saved to {OUTPUT_DIR}/")
    print(f"  stores.csv:    {len(stores):,} rows")
    print(f"  customers.csv: {len(customers):,} rows")
    print(f"  orders.csv:    {len(orders):,} rows")


if __name__ == "__main__":
    main()
