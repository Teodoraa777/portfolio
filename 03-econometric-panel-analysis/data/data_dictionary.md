# Data Dictionary -- Panel Data

## panel_data.csv

| Column | Type | Description |
|--------|------|-------------|
| `country_id` | int | Unique numeric identifier for each country (1-30) |
| `country_name` | str | Country name (generated with Faker) |
| `year` | int | Calendar year of the observation (2004-2023) |
| `gdp_growth` | float | Annual GDP growth rate (%, dependent variable). Generated from the DGP with country fixed effects, time trend, and covariates. |
| `trade_openness` | float | Trade openness index: (exports + imports) / GDP, scaled 0-100. Higher values indicate more open economies. |
| `fdi_inflow` | float | Foreign direct investment inflow as a percentage of GDP. |
| `education_index` | float | Composite education quality index (0-10 scale). |
| `inflation_rate` | float | Annual consumer price inflation rate (%). |
| `govt_expenditure` | float | Government expenditure as a percentage of GDP. |
| `policy_dummy` | int (0/1) | Binary indicator for trade liberalization policy adoption. Turns on at a random year for each country and stays on. |

### Data Details

- **Rows**: 600 (30 countries x 20 years)
- **Panel structure**: Balanced panel (every country observed every year)
- **Source**: Synthetically generated with seed=2024
- **Missing values**: None
