"""Design for Manufacturing (DFM) analysis."""


# Minimum wall thickness per material+process (mm)
MIN_WALL = {
    ("ABS", "Injection_Molding"): 1.5,
    ("ABS", "3D_Print_FDM"): 1.0,
    ("Polycarbonate", "Injection_Molding"): 1.5,
    ("Polycarbonate", "CNC_Milling"): 2.0,
    ("Aluminum_6061", "CNC_Milling"): 1.0,
    ("Aluminum_6061", "Sheet_Metal"): 0.8,
    ("Steel_304", "CNC_Milling"): 1.5,
    ("Steel_304", "Sheet_Metal"): 0.5,
    ("Nylon", "3D_Print_FDM"): 0.8,
    ("Nylon", "Injection_Molding"): 1.2,
}

# Draft angle requirements by process (degrees)
MIN_DRAFT = {
    "Injection_Molding": 1.0,
    "CNC_Milling": 0.0,
    "3D_Print_FDM": 0.0,
    "Sheet_Metal": 0.0,
}

# Minimum corner radius by process (mm)
MIN_RADIUS = {
    "Injection_Molding": 0.5,
    "CNC_Milling": 1.0,
    "3D_Print_FDM": 0.0,
    "Sheet_Metal": 1.0,
}


class DFMAnalyzer:
    def check_wall_thickness(self, thickness: float, material: str,
                              process: str) -> dict:
        key = (material, process)
        min_t = MIN_WALL.get(key, 1.5)
        passed = thickness >= min_t
        return {
            "check": "Wall Thickness",
            "value": thickness,
            "minimum": min_t,
            "unit": "mm",
            "passed": passed,
            "recommendation": None if passed else f"Increase to >= {min_t} mm",
        }

    def check_draft_angle(self, angle: float, process: str) -> dict:
        min_a = MIN_DRAFT.get(process, 1.0)
        passed = angle >= min_a
        return {
            "check": "Draft Angle",
            "value": angle,
            "minimum": min_a,
            "unit": "degrees",
            "passed": passed,
            "recommendation": None if passed else f"Add >= {min_a}° draft",
        }

    def check_corner_radius(self, radius: float, process: str) -> dict:
        min_r = MIN_RADIUS.get(process, 0.5)
        passed = radius >= min_r
        return {
            "check": "Corner Radius",
            "value": radius,
            "minimum": min_r,
            "unit": "mm",
            "passed": passed,
            "recommendation": None if passed else f"Add >= {min_r} mm fillet",
        }

    def full_dfm_report(self, design_params: dict) -> dict:
        material = design_params["material"]
        process = design_params["process"]

        checks = [
            self.check_wall_thickness(design_params["wall_thickness"], material, process),
            self.check_draft_angle(design_params.get("draft_angle", 0), process),
            self.check_corner_radius(design_params.get("corner_radius", 0), process),
        ]

        all_passed = all(c["passed"] for c in checks)

        return {
            "material": material,
            "process": process,
            "checks": checks,
            "all_passed": all_passed,
            "summary": "PASS - Design is manufacturing-ready" if all_passed
                       else "FAIL - Review recommendations above",
        }
