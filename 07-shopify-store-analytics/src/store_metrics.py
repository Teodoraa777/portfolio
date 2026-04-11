"""
Store Metrics and KPI Module.

Computes key performance indicators, rankings, anomaly detection,
and platform-level comparisons for e-commerce stores.
"""

import numpy as np
import pandas as pd
from scipy import stats
from typing import Dict, Any, Optional, Literal


class StoreMetrics:
    """Compute and compare store-level KPIs."""

    def compute_kpis(
        self,
        stores_df: pd.DataFrame,
        products_df: Optional[pd.DataFrame] = None,
    ) -> pd.DataFrame:
        """
        Compute key performance indicators per store.

        KPIs computed:
        - revenue_rank: rank by monthly revenue
        - aov (Average Order Value): estimated from revenue and product count
        - conversion_rate: simulated based on revenue tier
        - revenue_per_store: monthly_revenue (passthrough)
        - growth_rate: simulated annual growth rate

        Parameters
        ----------
        stores_df : pd.DataFrame
            Must contain: store_id, monthly_revenue, platform, category.
        products_df : pd.DataFrame, optional
            If provided (with store_id, price), used to compute AOV.

        Returns
        -------
        pd.DataFrame
            Stores with additional KPI columns.
        """
        df = stores_df.copy()
        rng = np.random.default_rng(999)

        # Revenue rank
        df["revenue_rank"] = df["monthly_revenue"].rank(ascending=False).astype(int)

        # AOV estimate
        if products_df is not None and "price" in products_df.columns:
            avg_price = (
                products_df.groupby("store_id")["price"]
                .mean()
                .rename("aov")
            )
            df = df.merge(avg_price, on="store_id", how="left")
            df["aov"] = df["aov"].fillna(df["aov"].median())
        else:
            # Simulate AOV from revenue
            df["aov"] = (df["monthly_revenue"] / rng.uniform(30, 200, size=len(df))).round(2)

        # Simulated conversion rate (higher revenue stores tend to convert better)
        revenue_normalized = (
            (df["monthly_revenue"] - df["monthly_revenue"].min())
            / (df["monthly_revenue"].max() - df["monthly_revenue"].min())
        )
        base_rate = 0.01 + revenue_normalized * 0.04
        noise = rng.normal(0, 0.005, size=len(df))
        df["conversion_rate"] = np.clip(base_rate + noise, 0.005, 0.08).round(4)

        # Revenue per store (passthrough for clarity)
        df["revenue_per_store"] = df["monthly_revenue"]

        # Simulated growth rate (annual, %)
        df["growth_rate"] = (rng.normal(0.12, 0.15, size=len(df)) * 100).round(2)

        return df

    def rank_stores(
        self,
        stores_df: pd.DataFrame,
        metric: str = "monthly_revenue",
        top_n: int = 10,
        bottom_n: int = 10,
    ) -> Dict[str, pd.DataFrame]:
        """
        Rank stores by a given metric and return top/bottom performers.

        Parameters
        ----------
        stores_df : pd.DataFrame
            Store data with the ranking metric column.
        metric : str
            Column to rank by (default 'monthly_revenue').
        top_n : int
            Number of top performers to return.
        bottom_n : int
            Number of bottom performers to return.

        Returns
        -------
        dict
            Keys: 'top' and 'bottom', each a pd.DataFrame.
        """
        df = stores_df.sort_values(metric, ascending=False).reset_index(drop=True)

        return {
            "top": df.head(top_n).copy(),
            "bottom": df.tail(bottom_n).copy(),
        }

    def detect_anomalies(
        self,
        series: pd.Series,
        method: Literal["zscore", "iqr"] = "zscore",
        threshold: float = 3.0,
    ) -> pd.Series:
        """
        Detect anomalies in a numeric series.

        Parameters
        ----------
        series : pd.Series
            Numeric values to check.
        method : str
            Detection method: 'zscore' or 'iqr'.
        threshold : float
            For zscore: number of standard deviations (default 3).
            For iqr: multiplier for IQR (default 1.5, but uses threshold).

        Returns
        -------
        pd.Series
            Boolean series where True indicates an anomaly.
        """
        series = pd.to_numeric(series, errors="coerce")

        if method == "zscore":
            z_scores = np.abs(stats.zscore(series.dropna()))
            anomalies = pd.Series(False, index=series.index)
            anomalies.loc[series.dropna().index] = z_scores > threshold
            return anomalies

        elif method == "iqr":
            q1 = series.quantile(0.25)
            q3 = series.quantile(0.75)
            iqr = q3 - q1
            lower = q1 - threshold * iqr
            upper = q3 + threshold * iqr
            return (series < lower) | (series > upper)

        else:
            raise ValueError(f"Unknown method: {method}. Use 'zscore' or 'iqr'.")

    def platform_comparison(
        self,
        stores_df: pd.DataFrame,
    ) -> Dict[str, Any]:
        """
        Compare Shopify vs WooCommerce stores on key metrics.

        Performs:
        - Descriptive statistics per platform
        - Welch's t-test on monthly revenue
        - Mann-Whitney U test (non-parametric alternative)

        Parameters
        ----------
        stores_df : pd.DataFrame
            Must contain columns: platform, monthly_revenue.

        Returns
        -------
        dict
            Keys: summary (DataFrame), t_test, mann_whitney, conclusion.
        """
        shopify = stores_df[stores_df["platform"] == "Shopify"]["monthly_revenue"]
        woo = stores_df[stores_df["platform"] == "WooCommerce"]["monthly_revenue"]

        summary = stores_df.groupby("platform")["monthly_revenue"].agg(
            ["count", "mean", "median", "std", "min", "max"]
        ).round(2)

        # Welch's t-test
        t_stat, t_pval = stats.ttest_ind(shopify, woo, equal_var=False)

        # Mann-Whitney U
        u_stat, u_pval = stats.mannwhitneyu(shopify, woo, alternative="two-sided")

        # Conclusion
        if t_pval < 0.05:
            winner = "Shopify" if shopify.mean() > woo.mean() else "WooCommerce"
            conclusion = (
                f"Statistically significant difference detected (p={t_pval:.4f}). "
                f"{winner} stores have higher average monthly revenue."
            )
        else:
            conclusion = (
                f"No statistically significant difference in revenue between "
                f"platforms (p={t_pval:.4f})."
            )

        return {
            "summary": summary,
            "t_test": {
                "t_stat": round(float(t_stat), 4),
                "p_value": round(float(t_pval), 6),
                "significant": t_pval < 0.05,
            },
            "mann_whitney": {
                "u_stat": round(float(u_stat), 2),
                "p_value": round(float(u_pval), 6),
                "significant": u_pval < 0.05,
            },
            "conclusion": conclusion,
        }
