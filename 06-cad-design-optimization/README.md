# CAD Design Optimization

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white)
![SolidWorks](https://img.shields.io/badge/SolidWorks-FF0000?logo=dassaultsystemes&logoColor=white)
![Rhino](https://img.shields.io/badge/Rhino_7-801010?logoColor=white)

> Parametric design optimization with DFM analysis and manufacturing cost modeling for industrial enclosures.

## Business Context

Industrial product design requires balancing competing objectives: minimize cost, minimize weight, meet structural requirements, and ensure manufacturability. This project demonstrates how Python-driven parametric optimization complements CAD workflows in SolidWorks and Rhino 7.

## Methodology

1. **Define design space** — parameterize geometry (dimensions, wall thickness, corner radius, draft angle)
2. **Generate configurations** — sample 1,000+ design variants
3. **Evaluate constraints** — DFM rules per manufacturing process
4. **Cost modeling** — material + tooling + per-unit costs
5. **Pareto optimization** — find cost vs. weight trade-offs
6. **Material selection** — Ashby plots for material comparison

## Key Outputs

- Pareto front visualization (cost vs. weight)
- DFM compliance checklist with pass/fail indicators
- Manufacturing cost breakdown (waterfall chart)
- Cost vs. quantity curves per process
- Material comparison radar charts

## Tech Stack

- Python (NumPy, SciPy, Plotly, Pandas)
- SolidWorks (Simulation, Sheet Metal, Drawing)
- Rhino 7 + Grasshopper (parametric geometry)

## How to Run

```bash
cd 06-cad-design-optimization
python notebooks/create_notebooks.py
jupyter notebook notebooks/design_optimization.ipynb
```
