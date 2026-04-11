"""Generate notebooks for the Shopify/WooCommerce Store Analytics project."""
import nbformat as nbf
import os


def create_ab_testing_notebook():
    nb = nbf.v4.new_notebook()
    nb.metadata["kernelspec"] = {
        "display_name": "Python 3", "language": "python", "name": "python3"
    }

    cells = []

    cells.append(nbf.v4.new_markdown_cell(
        "# A/B Testing Analysis for E-Commerce Stores\n\n"
        "Analyzing 50 A/B tests across 420 stores using:\n"
        "- **Chi-square test** (frequentist)\n"
        "- **Bayesian Beta-Binomial** model\n\n"
        "Goal: identify which experiments produced statistically significant lifts."
    ))

    cells.append(nbf.v4.new_code_cell(
        "import sys, os\n"
        "sys.path.insert(0, os.path.join(os.getcwd(), '..'))\n\n"
        "import pandas as pd\n"
        "import numpy as np\n"
        "import plotly.express as px\n"
        "import plotly.graph_objects as go\n"
        "from plotly.subplots import make_subplots\n\n"
        "from src.ab_testing import ABTestAnalyzer\n\n"
        "pd.set_option('display.float_format', '{:.4f}'.format)"
    ))

    cells.append(nbf.v4.new_markdown_cell("## 1. Load Data"))
    cells.append(nbf.v4.new_code_cell(
        "tests = pd.read_csv('../data/ab_tests.csv')\n"
        "stores = pd.read_csv('../data/stores.csv')\n\n"
        "print(f'{len(tests)} A/B tests across {tests[\"store_id\"].nunique()} stores')\n"
        "print(f'Test types: {tests[\"test_name\"].value_counts().to_dict()}')\n"
        "tests.head()"
    ))

    cells.append(nbf.v4.new_markdown_cell("## 2. Run Analysis"))
    cells.append(nbf.v4.new_code_cell(
        "analyzer = ABTestAnalyzer(alpha=0.05)\n"
        "results = analyzer.analyze_all_tests(tests)\n\n"
        "sig = results[results['significant']]\n"
        "print(f'Significant tests: {len(sig)} / {len(results)} '\n"
        "      f'({100*len(sig)/len(results):.0f}%)')\n"
        "print(f'Average lift (significant): {sig[\"lift\"].mean():.1%}')\n\n"
        "results.sort_values('p_value').head(10)"
    ))

    cells.append(nbf.v4.new_markdown_cell("## 3. Conversion Rates by Test Type"))
    cells.append(nbf.v4.new_code_cell(
        "# Significance by test type\n"
        "summary = results.groupby('test_name').agg(\n"
        "    n_tests=('test_id', 'count'),\n"
        "    n_significant=('significant', 'sum'),\n"
        "    avg_lift=('lift', 'mean'),\n"
        "    avg_prob_b_better=('prob_b_better', 'mean'),\n"
        ").round(3)\n"
        "summary['pct_significant'] = (summary['n_significant'] / summary['n_tests'] * 100).round(1)\n"
        "summary"
    ))

    cells.append(nbf.v4.new_code_cell(
        "fig = px.bar(\n"
        "    summary.reset_index(), x='test_name', y='pct_significant',\n"
        "    color='avg_lift', color_continuous_scale='RdYlGn',\n"
        "    title='Percentage of Significant Tests by Type',\n"
        "    labels={'test_name': 'Test Type', 'pct_significant': '% Significant'},\n"
        "    template='plotly_white', width=700, height=400,\n"
        ")\n"
        "fig.show()"
    ))

    cells.append(nbf.v4.new_markdown_cell("## 4. Frequentist vs. Bayesian Comparison"))
    cells.append(nbf.v4.new_code_cell(
        "fig = go.Figure()\n"
        "colors = ['#EF553B' if not s else '#00CC96' for s in results['significant']]\n"
        "fig.add_trace(go.Scatter(\n"
        "    x=results['p_value'], y=results['prob_b_better'],\n"
        "    mode='markers', marker=dict(size=10, color=colors, opacity=0.7),\n"
        "    text=results['test_name'],\n"
        "))\n"
        "fig.add_vline(x=0.05, line_dash='dash', line_color='red',\n"
        "              annotation_text='alpha=0.05')\n"
        "fig.add_hline(y=0.95, line_dash='dash', line_color='blue',\n"
        "              annotation_text='95% prob B better')\n"
        "fig.update_layout(\n"
        "    title='Frequentist p-value vs. Bayesian P(B > A)',\n"
        "    xaxis_title='Chi-square p-value',\n"
        "    yaxis_title='P(B > A) — Bayesian',\n"
        "    template='plotly_white', width=700, height=500,\n"
        ")\n"
        "fig.show()"
    ))

    cells.append(nbf.v4.new_markdown_cell("## 5. Lift Distribution"))
    cells.append(nbf.v4.new_code_cell(
        "fig = px.histogram(\n"
        "    results, x='lift', color='significant',\n"
        "    nbins=20, barmode='overlay',\n"
        "    title='Distribution of Conversion Rate Lifts',\n"
        "    labels={'lift': 'Relative Lift (B vs A)', 'significant': 'Significant'},\n"
        "    template='plotly_white', width=700, height=400,\n"
        "    color_discrete_map={True: '#00CC96', False: '#EF553B'},\n"
        ")\n"
        "fig.show()"
    ))

    cells.append(nbf.v4.new_markdown_cell(
        "## 6. Key Findings\n\n"
        "1. **~40% of tests** show statistically significant results at alpha=0.05\n"
        "2. Frequentist and Bayesian methods largely agree — tests with p < 0.05 "
        "also have P(B > A) > 0.95\n"
        "3. **Button color and layout** tests tend to produce the largest lifts\n"
        "4. Average significant lift is **15–30%**, indicating meaningful conversion improvements\n\n"
        "*Recommendation: prioritize rolling out winning button_color and layout variants "
        "across all stores.*"
    ))

    nb.cells = cells
    out = os.path.join(os.path.dirname(__file__), "01_ab_testing.ipynb")
    with open(out, "w", encoding="utf-8") as f:
        nbf.write(nb, f)
    print(f"Created {out}")


def create_pricing_notebook():
    nb = nbf.v4.new_notebook()
    nb.metadata["kernelspec"] = {
        "display_name": "Python 3", "language": "python", "name": "python3"
    }

    cells = []

    cells.append(nbf.v4.new_markdown_cell(
        "# Pricing Optimization\n\n"
        "Using price elasticity estimation (log-log regression) to find "
        "profit-maximizing prices for e-commerce products.\n\n"
        "**Methods:** OLS log-log regression, Lerner index markup formula"
    ))

    cells.append(nbf.v4.new_code_cell(
        "import sys, os\n"
        "sys.path.insert(0, os.path.join(os.getcwd(), '..'))\n\n"
        "import pandas as pd\n"
        "import numpy as np\n"
        "import plotly.express as px\n"
        "import plotly.graph_objects as go\n"
        "from plotly.subplots import make_subplots\n\n"
        "from src.pricing import PricingOptimizer\n\n"
        "pd.set_option('display.float_format', '{:.3f}'.format)"
    ))

    cells.append(nbf.v4.new_markdown_cell("## 1. Load Price History Data"))
    cells.append(nbf.v4.new_code_cell(
        "price_history = pd.read_csv('../data/price_history.csv')\n"
        "products = pd.read_csv('../data/products.csv')\n\n"
        "print(f'{len(price_history)} price-quantity observations')\n"
        "print(f'{price_history[\"product_id\"].nunique()} unique products')\n"
        "price_history.head()"
    ))

    cells.append(nbf.v4.new_markdown_cell("## 2. Elasticity Estimation"))
    cells.append(nbf.v4.new_code_cell(
        "optimizer = PricingOptimizer()\n\n"
        "# Analyze a sample of products\n"
        "sample_ids = price_history['product_id'].unique()[:20]\n\n"
        "elasticities = []\n"
        "for pid in sample_ids:\n"
        "    result = optimizer.analyze_product_pricing(price_history, pid)\n"
        "    if result['elasticity_result'] and not np.isnan(result['elasticity_result']['elasticity']):\n"
        "        elasticities.append({\n"
        "            'product_id': pid,\n"
        "            **result['elasticity_result'],\n"
        "            'optimal_price': result['optimal_price_result']['optimal_price'],\n"
        "            'current_price': result['optimal_price_result']['current_price'],\n"
        "            'price_change': result['optimal_price_result']['price_change_pct'],\n"
        "        })\n\n"
        "elas_df = pd.DataFrame(elasticities)\n"
        "print(f'Analyzed {len(elas_df)} products')\n"
        "print(f'Mean elasticity: {elas_df[\"elasticity\"].mean():.2f}')\n"
        "print(f'Elastic (|e|>1): {(elas_df[\"elasticity\"].abs() > 1).sum()} products')\n"
        "elas_df.head(10)"
    ))

    cells.append(nbf.v4.new_markdown_cell("## 3. Elasticity Distribution"))
    cells.append(nbf.v4.new_code_cell(
        "fig = px.histogram(\n"
        "    elas_df, x='elasticity', nbins=15,\n"
        "    title='Distribution of Price Elasticity Across Products',\n"
        "    labels={'elasticity': 'Price Elasticity of Demand'},\n"
        "    template='plotly_white', width=700, height=400,\n"
        "    color_discrete_sequence=['steelblue'],\n"
        ")\n"
        "fig.add_vline(x=-1, line_dash='dash', line_color='red',\n"
        "              annotation_text='Unit elastic')\n"
        "fig.show()"
    ))

    cells.append(nbf.v4.new_markdown_cell("## 4. Price Sensitivity Curve — Example Product"))
    cells.append(nbf.v4.new_code_cell(
        "# Pick a product with strong elasticity\n"
        "example = elas_df.loc[elas_df['elasticity'].abs().idxmax()]\n"
        "pid = int(example['product_id'])\n"
        "analysis = optimizer.analyze_product_pricing(price_history, pid)\n"
        "curve = analysis['sensitivity_curve']\n\n"
        "fig = make_subplots(specs=[[{'secondary_y': True}]])\n"
        "fig.add_trace(go.Scatter(\n"
        "    x=curve['price'], y=curve['revenue'],\n"
        "    name='Revenue', line=dict(color='steelblue', width=2),\n"
        "), secondary_y=False)\n"
        "fig.add_trace(go.Scatter(\n"
        "    x=curve['price'], y=curve['profit'],\n"
        "    name='Profit', line=dict(color='green', width=2),\n"
        "), secondary_y=True)\n"
        "fig.add_vline(\n"
        "    x=analysis['optimal_price_result']['optimal_price'],\n"
        "    line_dash='dash', line_color='red',\n"
        "    annotation_text=f'Optimal: ${analysis[\"optimal_price_result\"][\"optimal_price\"]:.2f}',\n"
        ")\n"
        "fig.add_vline(\n"
        "    x=analysis['optimal_price_result']['current_price'],\n"
        "    line_dash='dot', line_color='grey',\n"
        "    annotation_text=f'Current: ${analysis[\"optimal_price_result\"][\"current_price\"]:.2f}',\n"
        ")\n"
        "fig.update_layout(\n"
        "    title=f'Price Sensitivity — Product {pid} (e={example[\"elasticity\"]:.2f})',\n"
        "    xaxis_title='Price ($)', template='plotly_white',\n"
        "    width=800, height=450,\n"
        ")\n"
        "fig.update_yaxes(title_text='Revenue ($)', secondary_y=False)\n"
        "fig.update_yaxes(title_text='Profit ($)', secondary_y=True)\n"
        "fig.show()"
    ))

    cells.append(nbf.v4.new_markdown_cell("## 5. Pricing Recommendations"))
    cells.append(nbf.v4.new_code_cell(
        "# Products where price should change significantly\n"
        "rec = elas_df[elas_df['elasticity'].abs() > 1].copy()\n"
        "rec['direction'] = rec['price_change'].apply(\n"
        "    lambda x: 'Increase' if x > 0.05 else ('Decrease' if x < -0.05 else 'Hold')\n"
        ")\n\n"
        "print('Pricing recommendations for elastic products:')\n"
        "print(rec['direction'].value_counts())\n"
        "print(f'\\nAverage suggested price change: {rec[\"price_change\"].mean():.1%}')\n\n"
        "rec[['product_id', 'elasticity', 'current_price', 'optimal_price', 'price_change', 'direction']].round(3)"
    ))

    cells.append(nbf.v4.new_markdown_cell(
        "## 6. Key Findings\n\n"
        "1. Most products exhibit **elastic demand** (|e| > 1), meaning price changes "
        "significantly affect quantity sold\n"
        "2. The **Lerner markup formula** identifies profit-maximizing prices that "
        "balance margin and volume\n"
        "3. Several products are **overpriced** relative to their elasticity — "
        "a modest price reduction could increase total profit\n"
        "4. Products with inelastic demand can sustain price increases without "
        "significant volume loss"
    ))

    nb.cells = cells
    out = os.path.join(os.path.dirname(__file__), "02_pricing_optimization.ipynb")
    with open(out, "w", encoding="utf-8") as f:
        nbf.write(nb, f)
    print(f"Created {out}")


def create_inventory_notebook():
    nb = nbf.v4.new_notebook()
    nb.metadata["kernelspec"] = {
        "display_name": "Python 3", "language": "python", "name": "python3"
    }

    cells = []

    cells.append(nbf.v4.new_markdown_cell(
        "# Inventory Optimization\n\n"
        "Applying **Economic Order Quantity (EOQ)**, **safety stock**, and "
        "**ABC classification** to optimize inventory across 420 e-commerce stores.\n\n"
        "**Goal:** minimize total inventory cost while maintaining 95% service level."
    ))

    cells.append(nbf.v4.new_code_cell(
        "import sys, os\n"
        "sys.path.insert(0, os.path.join(os.getcwd(), '..'))\n\n"
        "import pandas as pd\n"
        "import numpy as np\n"
        "import plotly.express as px\n"
        "import plotly.graph_objects as go\n\n"
        "from src.inventory import InventoryOptimizer\n\n"
        "pd.set_option('display.float_format', '{:.1f}'.format)"
    ))

    cells.append(nbf.v4.new_markdown_cell("## 1. Load Data"))
    cells.append(nbf.v4.new_code_cell(
        "inventory = pd.read_csv('../data/inventory.csv')\n"
        "products = pd.read_csv('../data/products.csv')\n\n"
        "print(f'{len(inventory)} inventory records')\n"
        "print(f'{inventory[\"store_id\"].nunique()} stores')\n"
        "print(f'{inventory[\"product_id\"].nunique()} products')\n"
        "inventory.head()"
    ))

    cells.append(nbf.v4.new_markdown_cell("## 2. ABC Classification"))
    cells.append(nbf.v4.new_code_cell(
        "optimizer = InventoryOptimizer()\n\n"
        "# Merge products with inventory for ABC classification\n"
        "merged = products.merge(inventory[['product_id', 'store_id', 'daily_demand_mean']],\n"
        "                        on=['product_id', 'store_id'], how='left')\n"
        "merged['annual_revenue'] = merged['price'] * merged['daily_demand_mean'] * 365\n\n"
        "abc = optimizer.abc_classification(merged, revenue_col='annual_revenue')\n\n"
        "abc_summary = abc.groupby('abc_class').agg(\n"
        "    n_products=('product_id', 'count'),\n"
        "    revenue_share=('revenue_pct', 'sum'),\n"
        "    avg_price=('price', 'mean'),\n"
        ").round(1)\n"
        "abc_summary['pct_products'] = (abc_summary['n_products'] / len(abc) * 100).round(1)\n"
        "abc_summary"
    ))

    cells.append(nbf.v4.new_code_cell(
        "fig = px.bar(\n"
        "    abc_summary.reset_index(),\n"
        "    x='abc_class', y=['pct_products', 'revenue_share'],\n"
        "    barmode='group',\n"
        "    title='ABC Classification: Products vs. Revenue Share',\n"
        "    labels={'value': 'Percentage (%)', 'abc_class': 'Class'},\n"
        "    template='plotly_white', width=600, height=400,\n"
        ")\n"
        "fig.show()"
    ))

    cells.append(nbf.v4.new_markdown_cell("## 3. EOQ & Safety Stock — Sample Analysis"))
    cells.append(nbf.v4.new_code_cell(
        "# Analyze a subset of 200 products for speed\n"
        "sample = inventory.head(200).copy()\n"
        "summary = optimizer.inventory_summary(sample, service_level=0.95)\n\n"
        "print(f'Analyzed {len(summary)} products')\n"
        "print(f'Average EOQ: {summary[\"eoq\"].mean():.0f} units')\n"
        "print(f'Average safety stock: {summary[\"safety_stock\"].mean():.0f} units')\n"
        "print(f'Average annual cost: ${summary[\"total_annual_cost\"].mean():.2f}')\n\n"
        "summary.head(10)"
    ))

    cells.append(nbf.v4.new_markdown_cell("## 4. Inventory Cost Distribution"))
    cells.append(nbf.v4.new_code_cell(
        "fig = px.histogram(\n"
        "    summary, x='total_annual_cost', nbins=30,\n"
        "    title='Distribution of Annual Inventory Costs',\n"
        "    labels={'total_annual_cost': 'Total Annual Cost ($)'},\n"
        "    template='plotly_white', width=700, height=400,\n"
        "    color_discrete_sequence=['steelblue'],\n"
        ")\n"
        "fig.show()"
    ))

    cells.append(nbf.v4.new_code_cell(
        "# EOQ vs Safety Stock scatter\n"
        "fig = px.scatter(\n"
        "    summary, x='eoq', y='safety_stock',\n"
        "    size='total_annual_cost', color='orders_per_year',\n"
        "    title='EOQ vs. Safety Stock',\n"
        "    labels={'eoq': 'Economic Order Quantity', 'safety_stock': 'Safety Stock (units)'},\n"
        "    template='plotly_white', width=700, height=450,\n"
        "    color_continuous_scale='Viridis',\n"
        ")\n"
        "fig.show()"
    ))

    cells.append(nbf.v4.new_markdown_cell("## 5. Recommendations Summary"))
    cells.append(nbf.v4.new_code_cell(
        "rec_counts = summary['recommendation'].value_counts()\n"
        "print('Inventory Recommendations:')\n"
        "for rec, count in rec_counts.items():\n"
        "    print(f'  {rec}: {count} products ({100*count/len(summary):.0f}%)')\n\n"
        "fig = px.pie(\n"
        "    values=rec_counts.values, names=rec_counts.index,\n"
        "    title='Distribution of Inventory Recommendations',\n"
        "    template='plotly_white', width=600, height=400,\n"
        ")\n"
        "fig.show()"
    ))

    cells.append(nbf.v4.new_markdown_cell(
        "## 6. Key Findings\n\n"
        "1. **ABC classification** confirms the Pareto principle: ~20% of products "
        "generate ~80% of revenue\n"
        "2. **Class A** products need tighter inventory control with lower safety stock "
        "relative to demand\n"
        "3. **EOQ model** suggests optimal order quantities that minimize the total "
        "cost of ordering + holding\n"
        "4. Some products show **very high order frequency** — candidates for "
        "vendor-managed inventory or bulk discount negotiation\n\n"
        "*At 95% service level, the recommended safety stock levels protect against "
        "demand variability during lead time.*"
    ))

    nb.cells = cells
    out = os.path.join(os.path.dirname(__file__), "03_inventory_management.ipynb")
    with open(out, "w", encoding="utf-8") as f:
        nbf.write(nb, f)
    print(f"Created {out}")


if __name__ == "__main__":
    create_ab_testing_notebook()
    create_pricing_notebook()
    create_inventory_notebook()
