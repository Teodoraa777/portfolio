"""
Pricing Optimization Module.

Estimates price elasticity of demand via log-log regression and computes
profit-maximizing prices using the Lerner index / markup formula.
"""

import numpy as np
import pandas as pd
from scipy import stats
from typing import Dict, Any, Tuple, Optional


class PricingOptimizer:
    """Estimate demand elasticity and compute optimal prices."""

    def estimate_elasticity(
        self,
        prices: np.ndarray,
        quantities: np.ndarray,
    ) -> Dict[str, Any]:
        """
        Estimate price elasticity of demand using log-log OLS regression.

        Model: log(Q) = a + e * log(P) + noise
        where e is the elasticity coefficient.

        Parameters
        ----------
        prices : array-like
            Observed prices (must be > 0).
        quantities : array-like
            Observed quantities sold (must be > 0).

        Returns
        -------
        dict
            Keys: elasticity, intercept, r_squared, p_value, std_err.
        """
        prices = np.asarray(prices, dtype=float)
        quantities = np.asarray(quantities, dtype=float)

        # Filter out non-positive values
        mask = (prices > 0) & (quantities > 0)
        prices = prices[mask]
        quantities = quantities[mask]

        if len(prices) < 3:
            return {
                "elasticity": np.nan,
                "intercept": np.nan,
                "r_squared": np.nan,
                "p_value": np.nan,
                "std_err": np.nan,
            }

        log_p = np.log(prices)
        log_q = np.log(quantities)

        slope, intercept, r_value, p_value, std_err = stats.linregress(log_p, log_q)

        return {
            "elasticity": round(float(slope), 4),
            "intercept": round(float(intercept), 4),
            "r_squared": round(float(r_value ** 2), 4),
            "p_value": round(float(p_value), 6),
            "std_err": round(float(std_err), 4),
        }

    def optimal_price(
        self,
        cost: float,
        elasticity: float,
        current_price: float,
    ) -> Dict[str, Any]:
        """
        Compute the profit-maximizing price using the Lerner index.

        Markup rule: P* = C * e / (e + 1)   [for e < -1]
        If demand is inelastic (|e| <= 1), the optimal price is unbounded;
        we return the current price with a warning.

        Parameters
        ----------
        cost : float
            Unit cost (COGS).
        elasticity : float
            Price elasticity of demand (should be negative).
        current_price : float
            Current selling price.

        Returns
        -------
        dict
            Keys: optimal_price, current_price, cost, elasticity,
            current_margin, optimal_margin, price_change_pct, warning.
        """
        warning = None

        if elasticity >= 0:
            warning = "Positive elasticity is unexpected; check data quality."
            opt_price = current_price
        elif abs(elasticity) <= 1:
            warning = (
                "Demand is inelastic (|e| <= 1). Raising price always "
                "increases revenue. Consider non-price strategies or "
                "check data for bias."
            )
            opt_price = current_price
        else:
            opt_price = cost * elasticity / (elasticity + 1)
            opt_price = max(opt_price, cost * 1.05)  # ensure minimum 5% margin

        current_margin = (current_price - cost) / current_price if current_price > 0 else 0
        optimal_margin = (opt_price - cost) / opt_price if opt_price > 0 else 0
        change_pct = (opt_price - current_price) / current_price if current_price > 0 else 0

        return {
            "optimal_price": round(float(opt_price), 2),
            "current_price": round(float(current_price), 2),
            "cost": round(float(cost), 2),
            "elasticity": round(float(elasticity), 4),
            "current_margin": round(float(current_margin), 4),
            "optimal_margin": round(float(optimal_margin), 4),
            "price_change_pct": round(float(change_pct), 4),
            "warning": warning,
        }

    def price_sensitivity_curve(
        self,
        cost: float,
        elasticity: float,
        price_range: Optional[np.ndarray] = None,
        current_price: float = None,
        n_points: int = 50,
    ) -> pd.DataFrame:
        """
        Compute revenue and profit across a range of prices.

        Uses the constant-elasticity demand model:
            Q(P) = Q0 * (P / P0)^e

        Parameters
        ----------
        cost : float
            Unit cost.
        elasticity : float
            Price elasticity of demand.
        price_range : array-like, optional
            Price points to evaluate. If None, auto-generated around
            current_price +/- 50%.
        current_price : float, optional
            Current price used as reference for Q0.
        n_points : int
            Number of points if auto-generating price_range.

        Returns
        -------
        pd.DataFrame
            Columns: price, quantity, revenue, profit, margin.
        """
        if current_price is None:
            current_price = cost * 2.0

        if price_range is None:
            low = max(cost * 1.01, current_price * 0.5)
            high = current_price * 1.5
            price_range = np.linspace(low, high, n_points)
        else:
            price_range = np.asarray(price_range, dtype=float)

        # Reference quantity at current price
        q0 = 100.0  # normalized base demand

        rows = []
        for p in price_range:
            q = q0 * (p / current_price) ** elasticity
            revenue = p * q
            profit = (p - cost) * q
            margin = (p - cost) / p if p > 0 else 0
            rows.append({
                "price": round(float(p), 2),
                "quantity": round(float(q), 2),
                "revenue": round(float(revenue), 2),
                "profit": round(float(profit), 2),
                "margin": round(float(margin), 4),
            })

        return pd.DataFrame(rows)

    def analyze_product_pricing(
        self,
        price_history_df: pd.DataFrame,
        product_id: int,
    ) -> Dict[str, Any]:
        """
        Full pricing analysis for a single product.

        Parameters
        ----------
        price_history_df : pd.DataFrame
            Must contain columns: product_id, price, quantity_sold.
        product_id : int
            Product to analyze.

        Returns
        -------
        dict
            Keys: product_id, elasticity_result, optimal_price_result,
            sensitivity_curve (DataFrame).
        """
        subset = price_history_df[price_history_df["product_id"] == product_id].copy()

        if subset.empty:
            return {
                "product_id": product_id,
                "elasticity_result": None,
                "optimal_price_result": None,
                "sensitivity_curve": pd.DataFrame(),
            }

        prices = subset["price"].values
        quantities = subset["quantity_sold"].values
        current_price = float(np.median(prices))
        # Estimate cost as 45% of median price (approximation)
        cost = current_price * 0.45

        elas_result = self.estimate_elasticity(prices, quantities)

        opt_result = self.optimal_price(
            cost=cost,
            elasticity=elas_result["elasticity"],
            current_price=current_price,
        )

        curve = self.price_sensitivity_curve(
            cost=cost,
            elasticity=elas_result["elasticity"],
            current_price=current_price,
        )

        return {
            "product_id": product_id,
            "elasticity_result": elas_result,
            "optimal_price_result": opt_result,
            "sensitivity_curve": curve,
        }
