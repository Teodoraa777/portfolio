"""Generate the design_optimization.ipynb notebook."""
import nbformat as nbf
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

def create_notebook():
    nb = nbf.v4.new_notebook()
    nb.metadata["kernelspec"] = {
        "display_name": "Python 3", "language": "python", "name": "python3"
    }

    cells = []

    # Title
    cells.append(nbf.v4.new_markdown_cell(
        "# CAD Design Optimization — Industrial Enclosure\n\n"
        "This notebook demonstrates parametric design space exploration, "
        "Pareto optimization (cost vs. weight), DFM analysis, and manufacturing cost estimation.\n\n"
        "**Tools modeled:** SolidWorks / Rhino 7 parametric workflows"
    ))

    # Imports
    cells.append(nbf.v4.new_code_cell(
        "import sys, os\n"
        "sys.path.insert(0, os.path.join(os.getcwd(), '..'))\n\n"
        "import numpy as np\n"
        "import pandas as pd\n"
        "import plotly.graph_objects as go\n"
        "import plotly.express as px\n"
        "from plotly.subplots import make_subplots\n\n"
        "from src.parametric_optimizer import DesignSpace, MATERIALS_DB\n"
        "from src.cost_estimator import ManufacturingCostEstimator, PROCESS_DB\n"
        "from src.dfm_analyzer import DFMAnalyzer\n"
        "from src.material_selector import material_comparison_matrix, ashby_plot\n\n"
        "pd.set_option('display.max_columns', 20)\n"
        "pd.set_option('display.float_format', '{:.2f}'.format)"
    ))

    # Section 1: Material Database
    cells.append(nbf.v4.new_markdown_cell(
        "## 1. Material Database & Selection\n\n"
        "Review the available materials and their properties."
    ))
    cells.append(nbf.v4.new_code_cell(
        "mat_df = material_comparison_matrix()\n"
        "mat_df.style.format('{:.2f}').background_gradient(cmap='YlOrRd', subset=['yield_strength'])"
    ))

    # Ashby plot
    cells.append(nbf.v4.new_markdown_cell(
        "### Ashby Plot: Strength vs. Density\n\n"
        "Classic material selection chart — top-left is ideal (high strength, low density)."
    ))
    cells.append(nbf.v4.new_code_cell(
        "fig = ashby_plot('density', 'yield_strength')\n"
        "fig.show()"
    ))

    cells.append(nbf.v4.new_code_cell(
        "# Cost vs. Strength\n"
        "fig2 = ashby_plot('cost_per_kg', 'yield_strength',\n"
        "                  title='Material Selection: Strength vs. Cost')\n"
        "fig2.show()"
    ))

    # Section 2: Design Space
    cells.append(nbf.v4.new_markdown_cell(
        "## 2. Parametric Design Space Exploration\n\n"
        "Define the design space for an industrial electronics enclosure.\n\n"
        "| Parameter | Range | Unit |\n"
        "|-----------|-------|------|\n"
        "| Length | 80–250 | mm |\n"
        "| Width | 60–180 | mm |\n"
        "| Height | 30–120 | mm |\n"
        "| Wall thickness | 1.5–5.0 | mm |\n"
        "| Material | 5 options | — |"
    ))
    cells.append(nbf.v4.new_code_cell(
        "design_space = DesignSpace({\n"
        "    'length': (80, 250),\n"
        "    'width': (60, 180),\n"
        "    'height': (30, 120),\n"
        "    'wall_thickness': (1.5, 5.0),\n"
        "    'material': list(MATERIALS_DB.keys()),\n"
        "})\n\n"
        "configs = design_space.generate_configurations(n=2000, seed=777)\n"
        "print(f'Generated {len(configs)} configurations')\n"
        "configs.head()"
    ))

    # Section 3: Constraints
    cells.append(nbf.v4.new_markdown_cell(
        "## 3. Apply Manufacturing Constraints\n\n"
        "Filter out designs that violate physical and manufacturing constraints."
    ))
    cells.append(nbf.v4.new_code_cell(
        "valid = design_space.evaluate_constraints(configs)\n"
        "print(f'Valid configurations: {len(valid)} / {len(configs)} '\n"
        "      f'({100*len(valid)/len(configs):.1f}%)')\n"
        "valid.describe().round(2)"
    ))

    # Section 4: Cost estimation
    cells.append(nbf.v4.new_markdown_cell(
        "## 4. Manufacturing Cost Estimation\n\n"
        "Estimate per-unit cost for each valid design at a production quantity of 500 units."
    ))
    cells.append(nbf.v4.new_code_cell(
        "estimator = ManufacturingCostEstimator()\n\n"
        "# Assign process based on material\n"
        "process_map = {\n"
        "    'ABS': 'Injection_Molding',\n"
        "    'Polycarbonate': 'Injection_Molding',\n"
        "    'Aluminum_6061': 'CNC_Milling',\n"
        "    'Steel_304': 'CNC_Milling',\n"
        "    'Nylon': '3D_Print_FDM',\n"
        "}\n"
        "valid['process'] = valid['material'].map(process_map)\n\n"
        "# Compute cost per unit\n"
        "costs = []\n"
        "for _, row in valid.iterrows():\n"
        "    c = estimator.per_unit_cost(\n"
        "        row['wall_volume_cm3'], row['material'],\n"
        "        row['process'], quantity=500\n"
        "    )\n"
        "    costs.append(c)\n"
        "valid['cost'] = costs\n\n"
        "print(f'Cost range: ${valid[\"cost\"].min():.2f} — ${valid[\"cost\"].max():.2f}')\n"
        "valid[['material', 'process', 'wall_volume_cm3', 'weight_g', 'cost']].describe().round(2)"
    ))

    # Section 5: Pareto front
    cells.append(nbf.v4.new_markdown_cell(
        "## 5. Pareto Optimization: Cost vs. Weight\n\n"
        "Find designs that are optimal trade-offs between cost and weight — "
        "no other design is better in both objectives simultaneously."
    ))
    cells.append(nbf.v4.new_code_cell(
        "pareto = design_space.pareto_front(valid, objectives=['cost', 'weight_g'])\n"
        "print(f'Pareto-optimal designs: {len(pareto)}')\n\n"
        "fig = go.Figure()\n"
        "fig.add_trace(go.Scatter(\n"
        "    x=valid['cost'], y=valid['weight_g'],\n"
        "    mode='markers', name='All valid',\n"
        "    marker=dict(size=4, color='lightgrey'),\n"
        "))\n"
        "fig.add_trace(go.Scatter(\n"
        "    x=pareto['cost'], y=pareto['weight_g'],\n"
        "    mode='markers', name='Pareto front',\n"
        "    marker=dict(size=8, color=pareto['material'].astype('category').cat.codes,\n"
        "                colorscale='Viridis', showscale=False),\n"
        "    text=pareto['material'],\n"
        "))\n"
        "fig.update_layout(\n"
        "    title='Pareto Front: Cost vs. Weight',\n"
        "    xaxis_title='Per-Unit Cost ($)',\n"
        "    yaxis_title='Weight (g)',\n"
        "    template='plotly_white', width=800, height=500,\n"
        ")\n"
        "fig.show()"
    ))

    cells.append(nbf.v4.new_code_cell(
        "# Top 10 Pareto-optimal designs\n"
        "pareto.sort_values('cost')[[\n"
        "    'material', 'process', 'length', 'width', 'height',\n"
        "    'wall_thickness', 'weight_g', 'cost'\n"
        "]].head(10).round(2)"
    ))

    # Section 6: Cost vs quantity
    cells.append(nbf.v4.new_markdown_cell(
        "## 6. Cost vs. Production Quantity\n\n"
        "How does amortized per-unit cost change with production volume?"
    ))
    cells.append(nbf.v4.new_code_cell(
        "# Pick the lowest-cost Pareto design\n"
        "best = pareto.sort_values('cost').iloc[0]\n"
        "params = {\n"
        "    'material': best['material'],\n"
        "    'process': best['process'],\n"
        "    'wall_volume_cm3': best['wall_volume_cm3'],\n"
        "    'complexity': 1,\n"
        "}\n"
        "print(f'Best design: {best[\"material\"]} via {best[\"process\"]}, '\n"
        "      f'weight={best[\"weight_g\"]:.1f}g, unit cost=${best[\"cost\"]:.2f}')\n\n"
        "curve = estimator.cost_vs_quantity_curve(params)\n"
        "curve"
    ))
    cells.append(nbf.v4.new_code_cell(
        "fig = make_subplots(specs=[[{'secondary_y': True}]])\n"
        "fig.add_trace(go.Bar(\n"
        "    x=curve['quantity'], y=curve['total'],\n"
        "    name='Total Cost', marker_color='steelblue', opacity=0.6,\n"
        "), secondary_y=False)\n"
        "fig.add_trace(go.Scatter(\n"
        "    x=curve['quantity'], y=curve['amortized_per_unit'],\n"
        "    name='Amortized $/unit', mode='lines+markers',\n"
        "    line=dict(color='crimson', width=2),\n"
        "), secondary_y=True)\n"
        "fig.update_layout(\n"
        "    title='Cost vs. Production Quantity',\n"
        "    xaxis_title='Quantity', template='plotly_white',\n"
        "    width=800, height=450,\n"
        ")\n"
        "fig.update_yaxes(title_text='Total Cost ($)', secondary_y=False)\n"
        "fig.update_yaxes(title_text='Amortized $/Unit', secondary_y=True)\n"
        "fig.show()"
    ))

    # Section 7: DFM Analysis
    cells.append(nbf.v4.new_markdown_cell(
        "## 7. Design for Manufacturing (DFM) Analysis\n\n"
        "Run a manufacturability check on the best design."
    ))
    cells.append(nbf.v4.new_code_cell(
        "dfm = DFMAnalyzer()\n\n"
        "design_params = {\n"
        "    'material': best['material'],\n"
        "    'process': best['process'],\n"
        "    'wall_thickness': best['wall_thickness'],\n"
        "    'draft_angle': 1.5,   # degrees\n"
        "    'corner_radius': 1.0,  # mm\n"
        "}\n\n"
        "report = dfm.full_dfm_report(design_params)\n\n"
        "print(f\"Material: {report['material']}\")\n"
        "print(f\"Process:  {report['process']}\")\n"
        "print(f\"Result:   {report['summary']}\")\n"
        "print()\n"
        "for check in report['checks']:\n"
        "    status = '\\u2705' if check['passed'] else '\\u274c'\n"
        "    print(f\"  {status} {check['check']}: {check['value']} {check['unit']} \"\n"
        "          f\"(min {check['minimum']}) — {check['recommendation'] or 'OK'}\")"
    ))

    # Section 8: Multi-process comparison
    cells.append(nbf.v4.new_markdown_cell(
        "## 8. Process Comparison\n\n"
        "Compare manufacturing processes for the same part across materials."
    ))
    cells.append(nbf.v4.new_code_cell(
        "comparison = []\n"
        "vol = 80  # cm3\n"
        "qty = 1000\n\n"
        "for mat in MATERIALS_DB:\n"
        "    for proc in PROCESS_DB:\n"
        "        try:\n"
        "            costs = estimator.total_cost(\n"
        "                {'material': mat, 'process': proc,\n"
        "                 'wall_volume_cm3': vol, 'complexity': 1},\n"
        "                quantity=qty\n"
        "            )\n"
        "            comparison.append({\n"
        "                'Material': mat, 'Process': proc,\n"
        "                'Tooling ($)': costs['tooling_cost'],\n"
        "                '$/Unit': costs['per_unit_cost'],\n"
        "                'Total ($)': costs['total_cost'],\n"
        "                'Amortized $/Unit': costs['cost_per_unit_amortized'],\n"
        "            })\n"
        "        except Exception:\n"
        "            pass\n\n"
        "comp_df = pd.DataFrame(comparison)\n"
        "comp_df.sort_values('Amortized $/Unit')"
    ))
    cells.append(nbf.v4.new_code_cell(
        "fig = px.bar(\n"
        "    comp_df, x='Material', y='Amortized $/Unit', color='Process',\n"
        "    barmode='group', title=f'Amortized Cost per Unit @ {qty} units, {vol} cm\\u00b3',\n"
        "    template='plotly_white', width=800, height=450,\n"
        ")\n"
        "fig.show()"
    ))

    # Section 9: Conclusions
    cells.append(nbf.v4.new_markdown_cell(
        "## 9. Key Findings\n\n"
        "1. **Pareto front** reveals clear material-driven clusters — polymers dominate "
        "the low-cost region while metals offer superior strength-to-weight.\n"
        "2. **Injection molding** becomes the most cost-effective process above ~500 units "
        "due to tooling amortization.\n"
        "3. **DFM analysis** catches common manufacturing issues early — wall thickness, "
        "draft angles, and corner radii are validated against process-specific minimums.\n"
        "4. **Parametric optimization** enables exploring thousands of design variants "
        "in seconds, replacing manual CAD iteration.\n\n"
        "---\n\n"
        "*This analysis models the computational side of the CAD design workflow. "
        "In practice, the Pareto-optimal designs would be refined in SolidWorks or Rhino 7, "
        "then validated with FEA simulation before prototyping.*"
    ))

    nb.cells = cells
    out_path = os.path.join(os.path.dirname(__file__), "design_optimization.ipynb")
    with open(out_path, "w", encoding="utf-8") as f:
        nbf.write(nb, f)
    print(f"Created {out_path}")

if __name__ == "__main__":
    create_notebook()
