"""Parametric design space exploration and Pareto optimization."""

import numpy as np
import pandas as pd

MATERIALS_DB = {
    "ABS": {"density": 1.05, "cost_per_kg": 2.5, "yield_strength": 40, "thermal_limit": 90, "recyclable": True},
    "Polycarbonate": {"density": 1.20, "cost_per_kg": 4.0, "yield_strength": 62, "thermal_limit": 130, "recyclable": True},
    "Aluminum_6061": {"density": 2.70, "cost_per_kg": 3.5, "yield_strength": 276, "thermal_limit": 200, "recyclable": True},
    "Steel_304": {"density": 8.00, "cost_per_kg": 2.8, "yield_strength": 215, "thermal_limit": 800, "recyclable": True},
    "Nylon": {"density": 1.14, "cost_per_kg": 5.0, "yield_strength": 75, "thermal_limit": 110, "recyclable": False},
}


class DesignSpace:
    def __init__(self, parameters: dict):
        """
        Parameters
        ----------
        parameters : dict of {name: (min, max)} for continuous,
                     or {name: [options]} for categorical.
        """
        self.parameters = parameters

    def generate_configurations(self, n: int = 1000, seed: int = 777) -> pd.DataFrame:
        rng = np.random.default_rng(seed)
        configs = {}

        for name, spec in self.parameters.items():
            if isinstance(spec, tuple) and len(spec) == 2:
                configs[name] = rng.uniform(spec[0], spec[1], size=n)
            elif isinstance(spec, list):
                configs[name] = rng.choice(spec, size=n)

        df = pd.DataFrame(configs)

        # Compute derived quantities
        df["volume_cm3"] = df["length"] * df["width"] * df["height"] / 1000
        df["wall_volume_cm3"] = (
            df["volume_cm3"]
            - (df["length"] - 2 * df["wall_thickness"])
            * (df["width"] - 2 * df["wall_thickness"])
            * (df["height"] - 2 * df["wall_thickness"]) / 1000
        )
        df["wall_volume_cm3"] = df["wall_volume_cm3"].clip(lower=0.1)

        # Weight
        df["density"] = df["material"].map(lambda m: MATERIALS_DB[m]["density"])
        df["weight_g"] = (df["wall_volume_cm3"] * df["density"]).round(1)

        return df

    def evaluate_constraints(self, configs: pd.DataFrame) -> pd.DataFrame:
        """Filter configurations that meet all manufacturing constraints."""
        valid = configs.copy()

        # Inner dimensions must be positive
        inner_l = valid["length"] - 2 * valid["wall_thickness"]
        inner_w = valid["width"] - 2 * valid["wall_thickness"]
        inner_h = valid["height"] - 2 * valid["wall_thickness"]
        valid = valid[(inner_l > 0) & (inner_w > 0) & (inner_h > 0)]

        # Aspect ratio check (no dimension > 10x another)
        max_dim = valid[["length", "width", "height"]].max(axis=1)
        min_dim = valid[["length", "width", "height"]].min(axis=1)
        valid = valid[max_dim / min_dim <= 10]

        return valid.reset_index(drop=True)

    def pareto_front(self, configs: pd.DataFrame,
                     objectives: list = ["cost", "weight_g"]) -> pd.DataFrame:
        """Extract Pareto-optimal designs (minimizing all objectives)."""
        data = configs[objectives].values
        n = len(data)
        is_pareto = np.ones(n, dtype=bool)

        for i in range(n):
            for j in range(n):
                if i != j:
                    if all(data[j] <= data[i]) and any(data[j] < data[i]):
                        is_pareto[i] = False
                        break

        return configs[is_pareto].reset_index(drop=True)
