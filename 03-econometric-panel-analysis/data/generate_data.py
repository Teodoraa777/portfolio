"""
Simulated Panel Data Generator for Econometric Analysis
========================================================
Generates a balanced panel dataset: 30 countries x 20 years = 600 observations.
DGP embeds country fixed effects and time trends so that Fixed Effects
estimation correctly identifies the treatment effect of trade policy reform.
"""

import numpy as np
import pandas as pd
import os

SEED = 2024
N_COUNTRIES = 30
YEARS = list(range(2004, 2024))
OUTPUT_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_PATH = os.path.join(OUTPUT_DIR, "panel_data.csv")

COUNTRY_NAMES = [
    "Argentina", "Bolivia", "Brazil", "Chile", "Colombia", "Costa Rica",
    "Cuba", "Dominican Rep.", "Ecuador", "El Salvador", "Guatemala",
    "Honduras", "Mexico", "Nicaragua", "Panama", "Paraguay", "Peru",
    "Uruguay", "Venezuela", "Jamaica", "Trinidad", "Guyana", "Suriname",
    "Belize", "Bahamas", "Barbados", "Haiti", "Ghana", "Kenya", "Nigeria"
]


def generate_panel_data() -> pd.DataFrame:
    rng = np.random.default_rng(SEED)
    n = N_COUNTRIES * len(YEARS)

    country_ids = np.repeat(range(1, N_COUNTRIES + 1), len(YEARS))
    country_names = np.repeat(COUNTRY_NAMES[:N_COUNTRIES], len(YEARS))
    years = np.tile(YEARS, N_COUNTRIES)

    # Country fixed effects (unobserved heterogeneity)
    alpha_i = rng.normal(3.0, 1.5, size=N_COUNTRIES)
    alpha = np.repeat(alpha_i, len(YEARS))

    # Time trend (small global growth trend)
    gamma_t = np.tile(np.linspace(0, 0.8, len(YEARS)), N_COUNTRIES)

    # Independent variables
    trade_openness = 30 + rng.normal(0, 15, size=n) + np.repeat(
        rng.uniform(-10, 10, N_COUNTRIES), len(YEARS)
    )
    trade_openness = np.clip(trade_openness, 5, 80)

    fdi_inflow = 2 + rng.exponential(2, size=n)
    fdi_inflow = np.clip(fdi_inflow, 0.1, 15).round(2)

    education_index = 0.5 + rng.normal(0, 0.15, size=n) + np.repeat(
        rng.uniform(-0.2, 0.2, N_COUNTRIES), len(YEARS)
    )
    education_index = np.clip(education_index, 0.1, 0.95).round(3)

    inflation_rate = 5 + rng.exponential(4, size=n)
    inflation_rate = np.clip(inflation_rate, 0.5, 50).round(1)

    govt_expenditure = 15 + rng.normal(0, 5, size=n) + np.repeat(
        rng.uniform(-5, 5, N_COUNTRIES), len(YEARS)
    )
    govt_expenditure = np.clip(govt_expenditure, 5, 35).round(1)

    # Policy dummy: trade reform introduced at different years per country
    reform_years = rng.integers(2008, 2018, size=N_COUNTRIES)
    policy_dummy = np.zeros(n, dtype=int)
    for c in range(N_COUNTRIES):
        start = c * len(YEARS)
        for t, year in enumerate(YEARS):
            if year >= reform_years[c]:
                policy_dummy[start + t] = 1

    # DGP: GDP growth
    epsilon = rng.normal(0, 0.8, size=n)
    gdp_growth = (
        alpha
        + gamma_t
        + 0.04 * trade_openness
        + 0.12 * fdi_inflow
        + 3.0 * education_index
        - 0.06 * inflation_rate
        + 0.02 * govt_expenditure
        + 0.8 * policy_dummy
        + epsilon
    )
    gdp_growth = gdp_growth.round(2)

    df = pd.DataFrame({
        "country_id": country_ids,
        "country_name": country_names,
        "year": years,
        "gdp_growth": gdp_growth,
        "trade_openness": trade_openness.round(1),
        "fdi_inflow": fdi_inflow,
        "education_index": education_index,
        "inflation_rate": inflation_rate,
        "govt_expenditure": govt_expenditure,
        "policy_dummy": policy_dummy,
    })

    return df


def main():
    print("Generating panel data...")
    df = generate_panel_data()
    print(f"  Rows: {len(df)}")
    print(f"  Countries: {df['country_id'].nunique()}")
    print(f"  Years: {df['year'].min()}-{df['year'].max()}")
    print(f"  Avg GDP growth: {df['gdp_growth'].mean():.2f}")
    print(f"  Policy adoption: {df['policy_dummy'].mean():.1%}")
    df.to_csv(OUTPUT_PATH, index=False)
    print(f"\nSaved to {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
