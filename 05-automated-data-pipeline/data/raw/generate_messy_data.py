"""
Generate intentionally messy retail data for ETL pipeline testing.

Creates three CSV files with realistic data quality issues:
- sales_raw.csv: 20,000 rows with mixed date formats, currency strings, missing values
- customers_raw.csv: 5,000 rows with whitespace, mixed case, invalid emails
- inventory_raw.csv: 2,000 rows with inconsistent codes, future dates, negatives
"""

import os
import random
import string
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd
from faker import Faker

SEED = 555
OUTPUT_DIR = Path(__file__).resolve().parent


def generate_sales_data(n: int = 20_000) -> pd.DataFrame:
    """Generate sales data with mixed date formats, currency issues, and missing values."""
    fake = Faker()
    Faker.seed(SEED)
    np.random.seed(SEED)
    random.seed(SEED)

    categories = ["Electronics", "Clothing", "Home & Garden", "Sports", "Books",
                  "Toys", "Grocery", "Beauty", "Automotive", "Office Supplies"]
    products = {
        "Electronics": ["Wireless Mouse", "USB-C Hub", "Bluetooth Speaker", "Webcam", "Keyboard",
                        "Monitor Stand", "HDMI Cable", "Power Bank", "Earbuds", "Laptop Stand"],
        "Clothing": ["T-Shirt", "Jeans", "Sneakers", "Jacket", "Hoodie",
                     "Dress Shirt", "Shorts", "Socks Pack", "Belt", "Scarf"],
        "Home & Garden": ["Plant Pot", "LED Bulb", "Door Mat", "Cushion", "Wall Clock",
                          "Candle Set", "Vase", "Picture Frame", "Throw Blanket", "Shelf"],
        "Sports": ["Yoga Mat", "Dumbbell Set", "Water Bottle", "Resistance Band", "Jump Rope",
                   "Tennis Ball", "Swim Goggles", "Running Shoes", "Gym Bag", "Fitness Tracker"],
        "Books": ["Python Cookbook", "Data Science Handbook", "ML in Action", "Statistics 101",
                  "Clean Code", "Design Patterns", "SQL Guide", "AI Ethics", "Deep Learning", "R Programming"],
        "Toys": ["Building Blocks", "Puzzle Set", "Board Game", "Action Figure", "Stuffed Animal",
                 "Art Kit", "Remote Car", "Card Game", "Doll House", "Science Kit"],
        "Grocery": ["Olive Oil", "Pasta Pack", "Coffee Beans", "Tea Box", "Granola",
                    "Honey Jar", "Dried Fruit", "Nut Mix", "Cereal Box", "Spice Set"],
        "Beauty": ["Face Cream", "Shampoo", "Lip Balm", "Sunscreen", "Body Lotion",
                   "Nail Polish", "Eye Liner", "Hair Oil", "Perfume", "Face Mask"],
        "Automotive": ["Phone Mount", "Car Charger", "Air Freshener", "Seat Cover", "Wiper Blades",
                       "Dash Cam", "Tool Kit", "Floor Mat", "Tire Gauge", "Jump Starter"],
        "Office Supplies": ["Notebook", "Pen Set", "Stapler", "Desk Organizer", "Paper Clips",
                            "Sticky Notes", "Binder", "Tape Dispenser", "Calculator", "Whiteboard"],
    }

    base_date = datetime(2023, 1, 1)
    records = []

    for i in range(n):
        category = random.choice(categories)
        product = random.choice(products[category])
        order_date = base_date + timedelta(days=random.randint(0, 730))

        # Mixed date formats
        fmt = random.choice(["%m/%d/%Y", "%Y-%m-%d", "%d-%m-%Y", "%m/%d/%Y"])
        date_str = order_date.strftime(fmt)

        # Price with currency symbols and commas
        raw_price = round(random.uniform(2.99, 1500.00), 2)
        price_formats = [
            f"${raw_price:,.2f}",          # $1,234.56
            f"${raw_price:.2f}",            # $1234.56
            f"{raw_price}",                 # plain number
            f"$ {raw_price:,.2f}",          # $ 1,234.56
        ]
        price_str = random.choice(price_formats)

        quantity = random.randint(1, 20)
        # ~2% negative quantities
        if random.random() < 0.02:
            quantity = -quantity

        records.append({
            "order_id": f"ORD-{100000 + i}",
            "date": date_str,
            "product_name": product,
            "quantity": quantity,
            "price": price_str,
            "category": category,
            "customer_id": f"CUST-{random.randint(1000, 5999)}",
        })

    df = pd.DataFrame(records)

    # Inject ~5% missing values across columns
    miss_cols = ["date", "product_name", "quantity", "price", "category", "customer_id"]
    n_missing = int(n * 0.05)
    for _ in range(n_missing):
        row_idx = random.randint(0, n - 1)
        col = random.choice(miss_cols)
        df.at[row_idx, col] = np.nan

    # Inject ~3% duplicates
    n_dupes = int(n * 0.03)
    dupe_indices = random.sample(range(n), n_dupes)
    dupes = df.iloc[dupe_indices].copy()
    df = pd.concat([df, dupes], ignore_index=True)

    return df


def generate_customers_data(n: int = 5_000) -> pd.DataFrame:
    """Generate customer data with whitespace, mixed case, and invalid emails."""
    fake = Faker()
    Faker.seed(SEED + 1)
    np.random.seed(SEED + 1)
    random.seed(SEED + 1)

    cities = ["New York", "Los Angeles", "Chicago", "Houston", "Phoenix",
              "Philadelphia", "San Antonio", "San Diego", "Dallas", "San Jose",
              "Austin", "Jacksonville", "Fort Worth", "Columbus", "Charlotte"]
    countries = ["US", "USA", "United States", "us", "U.S.", "U.S.A."]

    records = []
    for i in range(n):
        first = fake.first_name()
        last = fake.last_name()
        name = f"{first} {last}"

        # Whitespace padding on names
        if random.random() < 0.10:
            name = f"  {name}  "
        if random.random() < 0.08:
            name = f" {name} "

        # Mixed case
        case_choice = random.random()
        if case_choice < 0.05:
            name = name.upper()
        elif case_choice < 0.10:
            name = name.lower()

        # Email: some invalid
        domain = random.choice(["gmail.com", "yahoo.com", "outlook.com", "hotmail.com", "company.io"])
        email = f"{first.lower()}.{last.lower()}@{domain}"
        if random.random() < 0.05:
            # Invalid emails
            invalid_type = random.choice(["no_at", "no_domain", "spaces", "double_at"])
            if invalid_type == "no_at":
                email = f"{first.lower()}.{last.lower()}{domain}"
            elif invalid_type == "no_domain":
                email = f"{first.lower()}.{last.lower()}@"
            elif invalid_type == "spaces":
                email = f"{first.lower()} .{last.lower()}@{domain}"
            elif invalid_type == "double_at":
                email = f"{first.lower()}@@{domain}"

        # Phone: mixed formats
        area = random.randint(200, 999)
        mid = random.randint(200, 999)
        last4 = random.randint(1000, 9999)
        phone_fmts = [
            f"({area}) {mid}-{last4}",
            f"{area}-{mid}-{last4}",
            f"{area}{mid}{last4}",
            f"+1-{area}-{mid}-{last4}",
            f"+1 ({area}) {mid} {last4}",
            f"{area}.{mid}.{last4}",
        ]
        phone = random.choice(phone_fmts)

        city = random.choice(cities)
        country = random.choice(countries)

        records.append({
            "customer_id": f"CUST-{1000 + i}",
            "name": name,
            "email": email,
            "phone": phone,
            "city": city,
            "country": country,
        })

    df = pd.DataFrame(records)

    # Inject ~3% missing values
    miss_cols = ["name", "email", "phone", "city", "country"]
    n_missing = int(n * 0.03)
    for _ in range(n_missing):
        row_idx = random.randint(0, n - 1)
        col = random.choice(miss_cols)
        df.at[row_idx, col] = np.nan

    return df


def generate_inventory_data(n: int = 2_000) -> pd.DataFrame:
    """Generate inventory data with inconsistent codes, future dates, and negatives."""
    np.random.seed(SEED + 2)
    random.seed(SEED + 2)

    warehouses = ["Warehouse-A", "Warehouse-B", "Warehouse-C", "warehouse-d", "WH_E"]
    product_names = [
        "Wireless Mouse", "USB-C Hub", "Bluetooth Speaker", "Webcam", "Keyboard",
        "Yoga Mat", "Dumbbell Set", "Water Bottle", "Plant Pot", "LED Bulb",
        "T-Shirt", "Jeans", "Sneakers", "Python Cookbook", "Notebook",
        "Face Cream", "Phone Mount", "Building Blocks", "Olive Oil", "Pen Set",
    ]

    records = []
    now = datetime(2025, 1, 15)

    for i in range(n):
        product_name = random.choice(product_names)

        # Inconsistent product IDs
        id_formats = [
            f"PROD-{i:04d}",
            f"prod-{i:04d}",
            f"PROD{i:04d}",
            f"P-{i:04d}",
            f"PROD-{i}",
        ]
        product_id = random.choice(id_formats)

        qty = random.randint(0, 500)
        # ~5% negative quantities
        if random.random() < 0.05:
            qty = -random.randint(1, 50)

        # Dates: some in the future
        days_offset = random.randint(-365, 60)
        last_updated = now + timedelta(days=days_offset)
        date_str = last_updated.strftime("%Y-%m-%d")

        records.append({
            "product_id": product_id,
            "product_name": product_name,
            "quantity_on_hand": qty,
            "warehouse": random.choice(warehouses),
            "last_updated": date_str,
        })

    df = pd.DataFrame(records)

    # Inject ~4% missing
    miss_cols = ["product_name", "quantity_on_hand", "warehouse", "last_updated"]
    n_missing = int(n * 0.04)
    for _ in range(n_missing):
        row_idx = random.randint(0, n - 1)
        col = random.choice(miss_cols)
        df.at[row_idx, col] = np.nan

    return df


if __name__ == "__main__":
    print("Generating messy retail data (seed=555)...")

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    sales = generate_sales_data()
    sales.to_csv(OUTPUT_DIR / "sales_raw.csv", index=False)
    print(f"  sales_raw.csv: {len(sales)} rows, {sales.isnull().sum().sum()} missing values")

    customers = generate_customers_data()
    customers.to_csv(OUTPUT_DIR / "customers_raw.csv", index=False)
    print(f"  customers_raw.csv: {len(customers)} rows, {customers.isnull().sum().sum()} missing values")

    inventory = generate_inventory_data()
    inventory.to_csv(OUTPUT_DIR / "inventory_raw.csv", index=False)
    print(f"  inventory_raw.csv: {len(inventory)} rows, {inventory.isnull().sum().sum()} missing values")

    print("Done. Files saved to:", OUTPUT_DIR)
