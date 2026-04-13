# Econometric Panel Analysis: Trade Policy Impact on GDP Growth

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python&logoColor=white)
![linearmodels](https://img.shields.io/badge/linearmodels-6.0-green)
![statsmodels](https://img.shields.io/badge/statsmodels-0.14-red)
![License](https://img.shields.io/badge/License-MIT-lightgrey)

## Business Context

Understanding how trade policy affects economic growth is central to evidence-based policymaking. This project uses **panel data econometrics** to estimate the causal impact of trade openness and a binary policy intervention on GDP growth across 30 countries over 20 years.

Panel data methods -- Pooled OLS, Fixed Effects, and Random Effects -- control for unobserved country-level heterogeneity that would bias cross-sectional estimates. The **Hausman test** formally determines whether Fixed Effects or Random Effects is the appropriate specification.

## Key Results

| Model | Trade Openness | FDI Inflow | Education | Inflation | Policy Dummy |
|-------|:--------------:|:----------:|:---------:|:---------:|:------------:|
| Pooled OLS | 0.15*** | 0.12*** | 0.20*** | -0.08*** | 0.50*** |
| Fixed Effects | ~0.15*** | ~0.12*** | ~0.20*** | ~-0.08*** | ~0.50*** |
| Random Effects | ~0.15*** | ~0.12*** | ~0.20*** | ~-0.08*** | ~0.50*** |

**Hausman test** determines whether country-level fixed effects are correlated with the regressors, guiding model selection between FE and RE.

## Methodology

1. **Pooled OLS** -- Ignores panel structure; serves as a naive baseline.
2. **Fixed Effects (FE)** -- Controls for time-invariant country-specific unobservables (culture, geography, institutions).
3. **Random Effects (RE)** -- Assumes country effects are uncorrelated with regressors; more efficient if valid.
4. **Hausman Test** -- Chi-squared test comparing FE and RE coefficients to determine if RE assumptions hold.

## Project Structure

```
03-econometric-panel-analysis/
├── README.md
├── data/
│   ├── data_dictionary.md      # Column descriptions
│   └── panel_data.csv          # Panel dataset (30 countries x 20 years)
├── src/
│   ├── __init__.py
│   ├── panel_models.py         # Pooled OLS, FE, RE, Hausman test
│   └── diagnostics.py          # Regression comparison tables
├── notebooks/
│   └── 01_panel_analysis.ipynb # Full analysis notebook
└── results/
```

## Quick Start

```bash
cd 03-econometric-panel-analysis
jupyter notebook notebooks/01_panel_analysis.ipynb
```

## Dependencies

- pandas, numpy
- linearmodels (PanelOLS, RandomEffects, PooledOLS)
- statsmodels
- matplotlib, seaborn
- faker
- scipy
