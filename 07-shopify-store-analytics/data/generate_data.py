"""
Generate synthetic e-commerce data for 420 Shopify/WooCommerce stores.

Produces five CSV files:
    - stores.csv        (420 stores)
    - products.csv      (~5,000 products)
    - ab_tests.csv      (50 A/B tests)
    - price_history.csv (~10,000 rows)
    - inventory.csv     (~5,000 rows)

Usage:
    python generate_data.py
"""

import os
import numpy as np
import pandas as pd
from datetime import datetime, timedelta

SEED = 999
rng = np.random.default_rng(SEED)

OUTPUT_DIR = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
PLATFORMS = ["Shopify", "WooCommerce"]
PLATFORM_WEIGHTS = [0.60, 0.40]

CATEGORIES = [
    "Fashion", "Electronics", "Home", "Beauty",
    "Food", "Sports", "Books", "Toys",
]

COUNTRIES = [
    "Mexico", "Colombia", "Argentina", "Chile",
    "Peru", "Brazil", "Ecuador", "Uruguay",
]
COUNTRY_WEIGHTS = [0.20, 0.18, 0.15, 0.12, 0.10, 0.10, 0.08, 0.07]

ADJECTIVES = [
    "Premium", "Global", "Smart", "Elite", "Prime", "Nova", "Bright",
    "Trendy", "Urban", "Fresh", "Royal", "Eco", "Digital", "Swift",
    "Golden", "Crystal", "Spark", "Vivid", "Peak", "Bold",
]
NOUNS = [
    "Shop", "Store", "Market", "Hub", "Bazaar", "Outlet", "Corner",
    "Gallery", "Studio", "Depot", "Boutique", "Emporium", "Place",
    "Central", "World", "Zone", "Point", "Nest", "Box", "Lab",
]

PRODUCT_PREFIXES = {
    "Fashion": ["Silk", "Cotton", "Linen", "Denim", "Wool", "Leather"],
    "Electronics": ["Smart", "Pro", "Ultra", "Mini", "Max", "Nano"],
    "Home": ["Cozy", "Modern", "Rustic", "Classic", "Nordic", "Zen"],
    "Beauty": ["Glow", "Pure", "Radiant", "Velvet", "Luxe", "Fresh"],
    "Food": ["Organic", "Artisan", "Gourmet", "Natural", "Farm", "Wild"],
    "Sports": ["Flex", "Power", "Turbo", "Active", "Core", "Apex"],
    "Books": ["Classic", "Modern", "Epic", "Rare", "Golden", "Lost"],
    "Toys": ["Fun", "Magic", "Super", "Happy", "Wonder", "Bright"],
}
PRODUCT_ITEMS = {
    "Fashion": ["Dress", "Jacket", "Sneakers", "T-Shirt", "Bag", "Scarf", "Jeans", "Hat"],
    "Electronics": ["Speaker", "Charger", "Headphones", "Tablet", "Camera", "Watch", "Keyboard", "Mouse"],
    "Home": ["Lamp", "Pillow", "Vase", "Rug", "Clock", "Frame", "Candle", "Shelf"],
    "Beauty": ["Serum", "Cream", "Mask", "Oil", "Perfume", "Lipstick", "Palette", "Brush"],
    "Food": ["Coffee", "Chocolate", "Honey", "Spice Set", "Olive Oil", "Tea", "Sauce", "Snack Box"],
    "Sports": ["Yoga Mat", "Dumbbells", "Bottle", "Gloves", "Band", "Shoes", "Jersey", "Backpack"],
    "Books": ["Novel", "Anthology", "Guide", "Memoir", "Atlas", "Cookbook", "Journal", "Manual"],
    "Toys": ["Puzzle", "Robot", "Plush", "Board Game", "Blocks", "Car Set", "Doll", "Craft Kit"],
}

TEST_NAMES = ["button_color", "layout", "pricing", "headline"]


def generate_stores(n: int = 420) -> pd.DataFrame:
    """Generate store-level data."""
    # 20 adj × 20 nouns = 400, add numbered suffix for the rest
    all_combos = [f"{a} {b}" for a in ADJECTIVES for b in NOUNS]
    rng.shuffle(all_combos)
    names = list(all_combos[:n])
    # If we need more than 400, add numbered variants
    i = 1
    while len(names) < n:
        names.append(f"{rng.choice(ADJECTIVES)} {rng.choice(NOUNS)} {i}")
        i += 1

    platforms = rng.choice(PLATFORMS, size=n, p=PLATFORM_WEIGHTS)
    categories = rng.choice(CATEGORIES, size=n)
    countries = rng.choice(COUNTRIES, size=n, p=COUNTRY_WEIGHTS)

    # Monthly revenue: log-normal, median ~$15k
    monthly_revenue = rng.lognormal(mean=9.6, sigma=0.8, size=n).round(2)

    # Created dates between 2019-01-01 and 2024-12-31
    start = datetime(2019, 1, 1)
    end = datetime(2024, 12, 31)
    days_range = (end - start).days
    random_days = rng.integers(0, days_range, size=n)
    created_dates = [start + timedelta(days=int(d)) for d in random_days]

    df = pd.DataFrame({
        "store_id": range(1, n + 1),
        "name": names,
        "platform": platforms,
        "category": categories,
        "country": countries,
        "monthly_revenue": monthly_revenue,
        "created_date": created_dates,
    })
    df["created_date"] = pd.to_datetime(df["created_date"]).dt.date
    return df


def generate_products(stores_df: pd.DataFrame, target_rows: int = 5000) -> pd.DataFrame:
    """Generate product catalog (~5,000 products across all stores)."""
    n_stores = len(stores_df)
    products_per_store = np.clip(rng.poisson(lam=target_rows / n_stores, size=n_stores), 3, 30)
    total = int(products_per_store.sum())

    store_ids = np.repeat(stores_df["store_id"].values, products_per_store)
    categories = np.repeat(stores_df["category"].values, products_per_store)

    names = []
    for cat in categories:
        names.append(f"{rng.choice(PRODUCT_PREFIXES[cat])} {rng.choice(PRODUCT_ITEMS[cat])}")

    prices = np.round(rng.lognormal(mean=3.0, sigma=0.7, size=total), 2)
    costs = np.round(prices * rng.uniform(0.30, 0.70, size=total), 2)
    stocks = rng.integers(0, 500, size=total)

    return pd.DataFrame({
        "product_id": np.arange(1, total + 1),
        "store_id": store_ids,
        "name": names,
        "category": categories,
        "price": prices,
        "cost": costs,
        "stock_quantity": stocks,
    })


def generate_ab_tests(stores_df: pd.DataFrame, n_tests: int = 50) -> pd.DataFrame:
    """Generate A/B test results. Roughly 40% are designed to be significant."""
    store_ids = rng.choice(stores_df["store_id"].values, size=n_tests, replace=False)
    rows = []

    for i in range(n_tests):
        test_name = rng.choice(TEST_NAMES)
        visitors_a = int(rng.integers(500, 5000))
        visitors_b = int(rng.integers(500, 5000))

        base_rate = rng.uniform(0.02, 0.12)

        # Make ~40% of tests have a real effect
        if i < 20:
            # Significant: variant B is better by 15-40%
            lift = rng.uniform(0.15, 0.40)
            rate_a = base_rate
            rate_b = base_rate * (1 + lift)
        else:
            # Non-significant: both variants are similar
            rate_a = base_rate
            rate_b = base_rate * rng.uniform(0.95, 1.05)

        conversions_a = int(rng.binomial(visitors_a, min(rate_a, 0.99)))
        conversions_b = int(rng.binomial(visitors_b, min(rate_b, 0.99)))

        rows.append({
            "test_id": i + 1,
            "store_id": int(store_ids[i]),
            "test_name": test_name,
            "variant_a_conversions": conversions_a,
            "variant_a_visitors": visitors_a,
            "variant_b_conversions": conversions_b,
            "variant_b_visitors": visitors_b,
        })

    return pd.DataFrame(rows)


def generate_price_history(
    products_df: pd.DataFrame, target_rows: int = 10000
) -> pd.DataFrame:
    """Generate price history with realistic price-elasticity patterns."""
    n_products = len(products_df)
    n_selected = min(500, n_products)
    selected = rng.choice(products_df["product_id"].values, size=n_selected, replace=False)
    rows_per_product = target_rows // n_selected

    # Vectorized generation
    base_date = datetime(2023, 1, 1)
    price_lookup = products_df.set_index("product_id")["price"]

    total = n_selected * rows_per_product
    product_ids = np.repeat(selected, rows_per_product)
    base_prices = price_lookup.loc[product_ids].values
    elasticities = np.repeat(rng.uniform(-3.0, -0.5, size=n_selected), rows_per_product)
    price_mults = rng.uniform(0.70, 1.30, size=total)
    prices = np.round(base_prices * price_mults, 2)
    log_base_q = np.log(np.clip(rng.uniform(5, 50, size=total), 1, None))
    log_q = log_base_q + elasticities * np.log(price_mults) + rng.normal(0, 0.3, size=total)
    quantities = np.clip(np.exp(log_q).astype(int), 1, None)

    day_offsets = np.tile(np.arange(rows_per_product) * (365 // rows_per_product), n_selected)
    dates = [base_date + timedelta(days=int(d)) for d in day_offsets]

    return pd.DataFrame({
        "product_id": product_ids.astype(int),
        "date": [d.date() for d in dates],
        "price": prices,
        "quantity_sold": quantities,
    })


def generate_inventory(products_df: pd.DataFrame) -> pd.DataFrame:
    """Generate inventory parameters for all products (vectorized)."""
    n = len(products_df)
    daily_demand_mean = np.round(rng.lognormal(mean=1.5, sigma=0.8, size=n), 2)
    daily_demand_std = np.round(daily_demand_mean * rng.uniform(0.2, 0.6, size=n), 2)

    return pd.DataFrame({
        "product_id": products_df["product_id"].values,
        "store_id": products_df["store_id"].values,
        "daily_demand_mean": daily_demand_mean,
        "daily_demand_std": daily_demand_std,
        "lead_time_days": rng.integers(3, 21, size=n),
        "holding_cost_per_unit": np.round(products_df["cost"].values * rng.uniform(0.15, 0.35, size=n), 2),
        "order_cost": np.round(rng.uniform(15, 80, size=n), 2),
    })


def main():
    import sys
    p = lambda *a: (print(*a, flush=True),)

    p("Generating synthetic e-commerce data (seed=999)...")

    p("  -> stores.csv")
    stores = generate_stores()
    stores.to_csv(os.path.join(OUTPUT_DIR, "stores.csv"), index=False)
    p(f"     {len(stores)} stores")

    p("  -> products.csv")
    products = generate_products(stores)
    products.to_csv(os.path.join(OUTPUT_DIR, "products.csv"), index=False)
    p(f"     {len(products)} products")

    p("  -> ab_tests.csv")
    ab_tests = generate_ab_tests(stores)
    ab_tests.to_csv(os.path.join(OUTPUT_DIR, "ab_tests.csv"), index=False)
    p(f"     {len(ab_tests)} tests")

    p("  -> price_history.csv")
    price_history = generate_price_history(products)
    price_history.to_csv(os.path.join(OUTPUT_DIR, "price_history.csv"), index=False)
    p(f"     {len(price_history)} rows")

    p("  -> inventory.csv")
    inventory = generate_inventory(products)
    inventory.to_csv(os.path.join(OUTPUT_DIR, "inventory.csv"), index=False)
    p(f"     {len(inventory)} rows")

    p("Done! All files saved to:", OUTPUT_DIR)


if __name__ == "__main__":
    main()
