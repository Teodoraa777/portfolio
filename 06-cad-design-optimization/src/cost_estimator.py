"""Manufacturing cost estimation model."""

import numpy as np
import pandas as pd
from .parametric_optimizer import MATERIALS_DB

PROCESS_DB = {
    "Injection_Molding": {"setup_cost": 15000, "per_unit_base": 0.5, "min_quantity": 500, "complexity_factor": 1.0},
    "CNC_Milling": {"setup_cost": 500, "per_unit_base": 15.0, "min_quantity": 1, "complexity_factor": 1.5},
    "3D_Print_FDM": {"setup_cost": 50, "per_unit_base": 8.0, "min_quantity": 1, "complexity_factor": 0.8},
    "Sheet_Metal": {"setup_cost": 2000, "per_unit_base": 3.0, "min_quantity": 50, "complexity_factor": 1.2},
}


class ManufacturingCostEstimator:
    def __init__(self):
        self.materials = MATERIALS_DB
        self.processes = PROCESS_DB

    def material_cost(self, volume_cm3: float, material: str) -> float:
        props = self.materials[material]
        weight_kg = volume_cm3 * props["density"] / 1000
        return round(weight_kg * props["cost_per_kg"], 2)

    def tooling_cost(self, process: str, complexity: int = 1) -> float:
        proc = self.processes[process]
        return round(proc["setup_cost"] * (1 + 0.3 * (complexity - 1)), 2)

    def per_unit_cost(self, volume_cm3: float, material: str,
                      process: str, quantity: int) -> float:
        mat_cost = self.material_cost(volume_cm3, material)
        proc = self.processes[process]
        labor = proc["per_unit_base"] * proc["complexity_factor"]
        # Volume discount
        discount = 1.0
        if quantity >= 1000:
            discount = 0.75
        elif quantity >= 500:
            discount = 0.85
        elif quantity >= 100:
            discount = 0.92
        return round((mat_cost + labor) * discount, 2)

    def total_cost(self, params: dict, quantity: int) -> dict:
        vol = params.get("wall_volume_cm3", params.get("volume_cm3", 100))
        material = params["material"]
        process = params["process"]
        complexity = params.get("complexity", 1)

        tooling = self.tooling_cost(process, complexity)
        unit = self.per_unit_cost(vol, material, process, quantity)
        total_production = unit * quantity

        return {
            "tooling_cost": tooling,
            "per_unit_cost": unit,
            "total_production_cost": round(total_production, 2),
            "total_cost": round(tooling + total_production, 2),
            "cost_per_unit_amortized": round((tooling + total_production) / quantity, 2),
        }

    def cost_vs_quantity_curve(self, params: dict,
                               quantities: list = None) -> pd.DataFrame:
        if quantities is None:
            quantities = [1, 10, 50, 100, 250, 500, 1000, 2500, 5000, 10000]

        rows = []
        for q in quantities:
            costs = self.total_cost(params, q)
            rows.append({
                "quantity": q,
                "tooling": costs["tooling_cost"],
                "per_unit": costs["per_unit_cost"],
                "total": costs["total_cost"],
                "amortized_per_unit": costs["cost_per_unit_amortized"],
            })
        return pd.DataFrame(rows)
