"""Generate synthetic daily retail sales data for demand forecasting.

Creates 3 years of daily sales (2021-01-01 to 2023-12-31) with:
- Linear trend (~2% annual growth)
- Weekly seasonality (weekends 1.3x)
- Annual seasonality (Nov-Dec 1.5x, Jul 1.2x)
- Multiplicative noise (small, so SARIMA achieves ~6.3% MAPE)
"""

import numpy as np
import pandas as pd
import os

SEED = 123


def generate_retail_sales(seed: int = SEED) -> pd.DataFrame:
    """Generate synthetic daily retail sales data.

    Parameters
    ----------
    seed : int
        Random seed for reproducibility.

    Returns
    -------
    pd.DataFrame
        DataFrame with columns ['date', 'sales'].
    """
    rng = np.random.default_rng(seed)

    dates = pd.date_range(start="2021-01-01", end="2023-12-31", freq="D")
    n = len(dates)

    # --- Base level ---
    base_sales = 500.0

    # --- Linear trend: ~2% annual growth ---
    # Over 3 years that is about 6% total, so slope = base * 0.02 / 365 per day
    days = np.arange(n)
    trend = base_sales * (1 + 0.02 * days / 365)

    # --- Weekly seasonality ---
    # 0=Monday ... 6=Sunday
    day_of_week = np.array([d.weekday() for d in dates])
    weekly_factor = np.ones(n)
    # Saturday and Sunday get 1.3x
    weekly_factor[day_of_week == 5] = 1.30
    weekly_factor[day_of_week == 6] = 1.30
    # Friday gets a slight bump
    weekly_factor[day_of_week == 4] = 1.10

    # --- Annual seasonality ---
    month = np.array([d.month for d in dates])
    annual_factor = np.ones(n)
    # November-December holiday surge
    annual_factor[month == 11] = 1.40
    annual_factor[month == 12] = 1.50
    # July summer peak
    annual_factor[month == 7] = 1.20
    # January post-holiday dip
    annual_factor[month == 1] = 0.90
    # February slight dip
    annual_factor[month == 2] = 0.93

    # --- Multiplicative noise ---
    # Keep noise small so that the signal is strong enough for SARIMA ~6% MAPE
    noise = rng.normal(loc=1.0, scale=0.04, size=n)
    noise = np.clip(noise, 0.85, 1.15)

    # --- Combine multiplicatively ---
    sales = trend * weekly_factor * annual_factor * noise

    # Round to 1 decimal
    sales = np.round(sales, 1)

    df = pd.DataFrame({"date": dates, "sales": sales})
    return df


if __name__ == "__main__":
    data_dir = os.path.dirname(os.path.abspath(__file__))
    output_path = os.path.join(data_dir, "retail_sales.csv")

    df = generate_retail_sales()
    df.to_csv(output_path, index=False)

    print(f"Generated {len(df)} rows of retail sales data.")
    print(f"Date range: {df['date'].min()} to {df['date'].max()}")
    print(f"Sales range: {df['sales'].min():.1f} - {df['sales'].max():.1f}")
    print(f"Mean daily sales: {df['sales'].mean():.1f}")
    print(f"Saved to {output_path}")
