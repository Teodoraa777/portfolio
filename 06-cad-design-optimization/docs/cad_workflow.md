# CAD Design Optimization Workflow

## Overview

This document describes the parametric design optimization workflow used to bridge CAD modeling (SolidWorks / Rhino 7) with data-driven decision-making.

## Workflow Stages

```
┌──────────────┐    ┌──────────────┐    ┌──────────────┐    ┌──────────────┐
│  1. Define   │───▶│  2. Explore  │───▶│  3. Optimize │───▶│  4. Validate │
│  Design      │    │  Design      │    │  Pareto      │    │  DFM &       │
│  Space       │    │  Space       │    │  Front       │    │  Cost        │
└──────────────┘    └──────────────┘    └──────────────┘    └──────────────┘
```

### Stage 1: Define Design Space

Define the parametric bounds for each design variable:

| Parameter | Type | Range | Unit |
|-----------|------|-------|------|
| Length | Continuous | 80–250 | mm |
| Width | Continuous | 60–180 | mm |
| Height | Continuous | 30–120 | mm |
| Wall thickness | Continuous | 1.5–5.0 | mm |
| Material | Categorical | 5 options | — |

**SolidWorks integration:** These parameters map directly to SolidWorks global variables or Rhino Grasshopper sliders, enabling automated model regeneration.

### Stage 2: Explore Design Space

- Generate N random configurations (Latin Hypercube or uniform sampling)
- Compute derived quantities: volume, wall volume, weight
- Apply manufacturing constraints:
  - Positive internal dimensions
  - Aspect ratio ≤ 10:1
  - Minimum wall thickness per material/process

### Stage 3: Pareto Optimization

Multi-objective optimization minimizing:
- **Cost** (material + labor + tooling amortization)
- **Weight** (density × wall volume)

The Pareto front identifies designs where no improvement in one objective is possible without worsening the other.

### Stage 4: Validate

- **DFM Analysis:** Check wall thickness, draft angles, corner radii against process-specific minimums
- **Cost Estimation:** Tooling, per-unit, and amortized costs at target production quantities
- **Material Selection:** Ashby plots for strength-vs-density and strength-vs-cost trade-offs

## Material Database

| Material | Density (g/cm³) | Yield Strength (MPa) | Cost ($/kg) | Thermal Limit (°C) |
|----------|----------------|----------------------|-------------|---------------------|
| ABS | 1.05 | 40 | 2.50 | 90 |
| Polycarbonate | 1.20 | 62 | 4.00 | 130 |
| Aluminum 6061 | 2.70 | 276 | 3.50 | 200 |
| Steel 304 | 8.00 | 215 | 2.80 | 800 |
| Nylon | 1.14 | 75 | 5.00 | 110 |

## Manufacturing Processes

| Process | Setup Cost | Best For | Min Quantity |
|---------|-----------|----------|-------------|
| Injection Molding | $15,000 | High-volume polymer parts | 500+ |
| CNC Milling | $500 | Metal prototypes & low-volume | 1+ |
| 3D Print (FDM) | $50 | Rapid prototyping, complex geometry | 1+ |
| Sheet Metal | $2,000 | Flat/bent metal enclosures | 50+ |

## Software Tools

- **SolidWorks:** Parametric 3D modeling, FEA (Simulation), drawings
- **Rhino 7 + Grasshopper:** Generative design, surface modeling, algorithmic optimization
- **Python (this project):** Design space exploration, Pareto optimization, cost modeling
- **Excel / Power BI:** Cost reporting, vendor comparison dashboards

## Typical Project Timeline

1. **Requirements gathering** — 1–2 days
2. **Parametric CAD model** — 2–5 days (SolidWorks/Rhino)
3. **Design space exploration** — 1 day (Python scripts)
4. **Pareto optimization & selection** — 0.5 days
5. **DFM validation** — 0.5 days
6. **FEA simulation** — 1–3 days (SolidWorks Simulation)
7. **Prototyping** — varies by process
8. **Design refinement** — iterative
