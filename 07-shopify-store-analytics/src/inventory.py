"""
Inventory Optimization Module.

Implements Economic Order Quantity (EOQ), safety stock, reorder point,
and ABC classification models for inventory management.
"""

import numpy as np
import pandas as pd
from scipy import stats
from typing import Dict, Any, Optional


class InventoryOptimizer:
    """Optimize inventory levels using classical operations research models."""

    def economic_order_quantity(
        self,
        demand: float,
        order_cost: float,
        holding_cost: float,
    ) -> Dict[str, float]:
        """
        Compute the Economic Order Quantity (EOQ).

        EOQ = sqrt(2 * D * S / H)

        Parameters
        ----------
        demand : float
            Annual demand in units.
        order_cost : float
            Fixed cost per order ($).
        holding_cost : float
            Annual holding cost per unit ($).

        Returns
        -------
        dict
            Keys: eoq, annual_order_cost, annual_holding_cost,
            total_annual_cost, orders_per_year.
        """
        if holding_cost <= 0 or demand <= 0 or order_cost <= 0:
            return {
                "eoq": 0.0,
                "annual_order_cost": 0.0,
                "annual_holding_cost": 0.0,
                "total_annual_cost": 0.0,
                "orders_per_year": 0.0,
            }

        eoq = np.sqrt(2 * demand * order_cost / holding_cost)
        orders_per_year = demand / eoq
        annual_order_cost = orders_per_year * order_cost
        annual_holding_cost = (eoq / 2) * holding_cost
        total_cost = annual_order_cost + annual_holding_cost

        return {
            "eoq": round(float(eoq), 1),
            "annual_order_cost": round(float(annual_order_cost), 2),
            "annual_holding_cost": round(float(annual_holding_cost), 2),
            "total_annual_cost": round(float(total_cost), 2),
            "orders_per_year": round(float(orders_per_year), 1),
        }

    def safety_stock(
        self,
        demand_std: float,
        lead_time: float,
        z_score: float = 1.645,
    ) -> float:
        """
        Compute safety stock for a given service level.

        SS = z * sigma_d * sqrt(LT)

        Parameters
        ----------
        demand_std : float
            Standard deviation of daily demand.
        lead_time : float
            Lead time in days.
        z_score : float
            Z-score for desired service level (default 1.645 for 95%).

        Returns
        -------
        float
            Safety stock in units.
        """
        if demand_std <= 0 or lead_time <= 0:
            return 0.0
        return round(float(z_score * demand_std * np.sqrt(lead_time)), 1)

    def reorder_point(
        self,
        demand_mean: float,
        demand_std: float,
        lead_time: float,
        service_level: float = 0.95,
    ) -> Dict[str, float]:
        """
        Compute the reorder point (ROP) with safety stock.

        ROP = d_mean * LT + SS

        Parameters
        ----------
        demand_mean : float
            Average daily demand.
        demand_std : float
            Standard deviation of daily demand.
        lead_time : float
            Lead time in days.
        service_level : float
            Desired service level (default 0.95).

        Returns
        -------
        dict
            Keys: reorder_point, safety_stock, lead_time_demand, z_score.
        """
        z = float(stats.norm.ppf(service_level))
        ss = self.safety_stock(demand_std, lead_time, z)
        lt_demand = demand_mean * lead_time
        rop = lt_demand + ss

        return {
            "reorder_point": round(float(rop), 1),
            "safety_stock": round(float(ss), 1),
            "lead_time_demand": round(float(lt_demand), 1),
            "z_score": round(z, 3),
        }

    def abc_classification(
        self,
        products_df: pd.DataFrame,
        revenue_col: str = "annual_revenue",
    ) -> pd.DataFrame:
        """
        Classify products using ABC / Pareto analysis.

        - A: top items contributing to 80% of revenue
        - B: next items contributing to 15% of revenue
        - C: remaining items contributing to 5% of revenue

        Parameters
        ----------
        products_df : pd.DataFrame
            Must include a revenue column.
        revenue_col : str
            Column name for revenue values. If not present, it will be
            computed as price * (stock_quantity or 1).

        Returns
        -------
        pd.DataFrame
            Original dataframe with added columns: revenue_pct,
            cumulative_pct, abc_class.
        """
        df = products_df.copy()

        if revenue_col not in df.columns:
            if "price" in df.columns and "stock_quantity" in df.columns:
                df[revenue_col] = df["price"] * df["stock_quantity"]
            elif "price" in df.columns:
                df[revenue_col] = df["price"]
            else:
                raise ValueError(
                    f"Column '{revenue_col}' not found and cannot be computed."
                )

        # Sort by revenue descending
        df = df.sort_values(revenue_col, ascending=False).reset_index(drop=True)

        total_revenue = df[revenue_col].sum()
        df["revenue_pct"] = (df[revenue_col] / total_revenue * 100).round(2)
        df["cumulative_pct"] = df["revenue_pct"].cumsum().round(2)

        def classify(cum_pct):
            if cum_pct <= 80:
                return "A"
            elif cum_pct <= 95:
                return "B"
            else:
                return "C"

        df["abc_class"] = df["cumulative_pct"].apply(classify)

        return df

    def inventory_summary(
        self,
        inventory_df: pd.DataFrame,
        service_level: float = 0.95,
    ) -> pd.DataFrame:
        """
        Compute full inventory optimization summary for all products.

        Parameters
        ----------
        inventory_df : pd.DataFrame
            Must contain columns: product_id, store_id, daily_demand_mean,
            daily_demand_std, lead_time_days, holding_cost_per_unit,
            order_cost.
        service_level : float
            Desired service level (default 0.95).

        Returns
        -------
        pd.DataFrame
            Columns: product_id, store_id, annual_demand, eoq,
            safety_stock, reorder_point, total_annual_cost, recommendation.
        """
        rows = []
        for _, row in inventory_df.iterrows():
            annual_demand = row["daily_demand_mean"] * 365

            eoq_result = self.economic_order_quantity(
                demand=annual_demand,
                order_cost=row["order_cost"],
                holding_cost=row["holding_cost_per_unit"],
            )

            rop_result = self.reorder_point(
                demand_mean=row["daily_demand_mean"],
                demand_std=row["daily_demand_std"],
                lead_time=row["lead_time_days"],
                service_level=service_level,
            )

            # Generate recommendation
            if eoq_result["eoq"] > annual_demand * 0.5:
                recommendation = "Reduce order frequency; consider consolidated shipments."
            elif eoq_result["orders_per_year"] > 52:
                recommendation = "Very high order frequency; negotiate bulk discounts."
            elif rop_result["safety_stock"] > annual_demand * 0.1:
                recommendation = "High safety stock; evaluate supplier reliability."
            else:
                recommendation = "Inventory parameters within normal range."

            rows.append({
                "product_id": row["product_id"],
                "store_id": row["store_id"],
                "annual_demand": round(float(annual_demand), 0),
                "eoq": eoq_result["eoq"],
                "safety_stock": rop_result["safety_stock"],
                "reorder_point": rop_result["reorder_point"],
                "total_annual_cost": eoq_result["total_annual_cost"],
                "orders_per_year": eoq_result["orders_per_year"],
                "recommendation": recommendation,
            })

        return pd.DataFrame(rows)
