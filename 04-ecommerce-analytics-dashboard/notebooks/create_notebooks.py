"""
Generate Jupyter notebooks for e-commerce analytics.

Creates:
- 01_rfm_analysis.ipynb
- 02_cohort_analysis.ipynb
- 03_clv_analysis.ipynb
"""

import os
import nbformat as nbf

OUTPUT_DIR = os.path.dirname(os.path.abspath(__file__))


def make_cell(source: str, cell_type: str = "code") -> nbf.NotebookNode:
    """Create a notebook cell."""
    if cell_type == "markdown":
        return nbf.v4.new_markdown_cell(source)
    return nbf.v4.new_code_cell(source)


def create_rfm_notebook():
    """Create 01_rfm_analysis.ipynb."""
    nb = nbf.v4.new_notebook()
    nb.metadata.kernelspec = {
        "display_name": "Python 3",
        "language": "python",
        "name": "python3",
    }

    nb.cells = [
        make_cell("# RFM Customer Segmentation Analysis\n\n"
                   "This notebook performs RFM (Recency, Frequency, Monetary) analysis on "
                   "e-commerce transaction data to segment customers into actionable groups.", "markdown"),

        make_cell("import sys\nimport os\n\nimport pandas as pd\nimport numpy as np\n"
                   "import matplotlib.pyplot as plt\nimport seaborn as sns\nimport plotly.express as px\n\n"
                   "# Add project root to path\n"
                   "sys.path.insert(0, os.path.abspath('..'))\n"
                   "from src.rfm import RFMAnalyzer\n\n"
                   "sns.set_theme(style='whitegrid')\n"
                   "%matplotlib inline"),

        make_cell("## 1. Load Data", "markdown"),

        make_cell("orders = pd.read_csv('../data/orders.csv')\n"
                   "customers = pd.read_csv('../data/customers.csv')\n"
                   "stores = pd.read_csv('../data/stores.csv')\n\n"
                   "print(f'Orders: {len(orders):,} rows')\n"
                   "print(f'Customers: {len(customers):,} rows')\n"
                   "print(f'Stores: {len(stores):,} rows')\n"
                   "orders.head()"),

        make_cell("## 2. Compute RFM Metrics", "markdown"),

        make_cell("analyzer = RFMAnalyzer()\n\n"
                   "rfm = analyzer.compute_rfm(orders)\n"
                   "print(f'Customers analyzed: {len(rfm):,}')\n"
                   "rfm.describe().round(2)"),

        make_cell("## 3. RFM Distributions", "markdown"),

        make_cell("fig, axes = plt.subplots(1, 3, figsize=(16, 5))\n\n"
                   "for i, col in enumerate(['recency', 'frequency', 'monetary']):\n"
                   "    axes[i].hist(rfm[col], bins=50, edgecolor='white', alpha=0.8)\n"
                   "    axes[i].set_title(f'{col.title()} Distribution')\n"
                   "    axes[i].set_xlabel(col.title())\n"
                   "    axes[i].set_ylabel('Count')\n\n"
                   "plt.tight_layout()\n"
                   "plt.savefig('../results/rfm_distributions.png', dpi=150, bbox_inches='tight')\n"
                   "plt.show()"),

        make_cell("## 4. Score and Segment Customers", "markdown"),

        make_cell("rfm_scored = analyzer.score_rfm(rfm)\n"
                   "rfm_segmented = analyzer.segment_customers(rfm_scored)\n\n"
                   "segment_counts = rfm_segmented['segment'].value_counts()\n"
                   "print('Segment Distribution:')\n"
                   "print(segment_counts)"),

        make_cell("## 5. Segment Visualization", "markdown"),

        make_cell("# Treemap of customer segments\n"
                   "segment_summary = rfm_segmented.groupby('segment').agg(\n"
                   "    count=('customer_id', 'count'),\n"
                   "    avg_monetary=('monetary', 'mean'),\n"
                   "    avg_recency=('recency', 'mean'),\n"
                   ").reset_index()\n\n"
                   "fig = px.treemap(\n"
                   "    segment_summary,\n"
                   "    path=['segment'],\n"
                   "    values='count',\n"
                   "    color='avg_monetary',\n"
                   "    color_continuous_scale='RdYlGn',\n"
                   "    title='Customer Segments (size=count, color=avg monetary)',\n"
                   ")\n"
                   "fig.show()"),

        make_cell("# Segment bar chart\n"
                   "fig, ax = plt.subplots(figsize=(12, 6))\n"
                   "segment_summary_sorted = segment_summary.sort_values('count', ascending=True)\n"
                   "colors = plt.cm.viridis(np.linspace(0.2, 0.9, len(segment_summary_sorted)))\n"
                   "ax.barh(segment_summary_sorted['segment'], segment_summary_sorted['count'], color=colors)\n"
                   "ax.set_xlabel('Number of Customers')\n"
                   "ax.set_title('Customer Count by RFM Segment')\n"
                   "plt.tight_layout()\n"
                   "plt.savefig('../results/rfm_segments.png', dpi=150, bbox_inches='tight')\n"
                   "plt.show()"),

        make_cell("## 6. Segment Summary Statistics", "markdown"),

        make_cell("summary = rfm_segmented.groupby('segment').agg(\n"
                   "    customers=('customer_id', 'count'),\n"
                   "    avg_recency=('recency', 'mean'),\n"
                   "    avg_frequency=('frequency', 'mean'),\n"
                   "    avg_monetary=('monetary', 'mean'),\n"
                   "    total_monetary=('monetary', 'sum'),\n"
                   ").round(2)\n\n"
                   "summary['pct_customers'] = (summary['customers'] / summary['customers'].sum() * 100).round(1)\n"
                   "summary['pct_revenue'] = (summary['total_monetary'] / summary['total_monetary'].sum() * 100).round(1)\n"
                   "summary.sort_values('total_monetary', ascending=False)"),
    ]

    path = os.path.join(OUTPUT_DIR, "01_rfm_analysis.ipynb")
    with open(path, "w", encoding="utf-8") as f:
        nbf.write(nb, f)
    print(f"Created {path}")


def create_cohort_notebook():
    """Create 02_cohort_analysis.ipynb."""
    nb = nbf.v4.new_notebook()
    nb.metadata.kernelspec = {
        "display_name": "Python 3",
        "language": "python",
        "name": "python3",
    }

    nb.cells = [
        make_cell("# Cohort Retention Analysis\n\n"
                   "This notebook analyzes customer retention through monthly cohort analysis, "
                   "tracking how well different customer cohorts are retained over time.", "markdown"),

        make_cell("import sys\nimport os\n\nimport pandas as pd\nimport numpy as np\n"
                   "import matplotlib.pyplot as plt\nimport seaborn as sns\nimport plotly.graph_objects as go\n\n"
                   "sys.path.insert(0, os.path.abspath('..'))\n"
                   "from src.cohort import CohortAnalyzer\n\n"
                   "sns.set_theme(style='whitegrid')\n"
                   "%matplotlib inline"),

        make_cell("## 1. Load Data", "markdown"),

        make_cell("orders = pd.read_csv('../data/orders.csv')\n"
                   "print(f'Total orders: {len(orders):,}')\n"
                   "orders['order_date'] = pd.to_datetime(orders['order_date'])\n"
                   "print(f'Date range: {orders[\"order_date\"].min()} to {orders[\"order_date\"].max()}')\n"
                   "orders.head()"),

        make_cell("## 2. Build Cohort Matrix", "markdown"),

        make_cell("analyzer = CohortAnalyzer()\n\n"
                   "cohort_matrix = analyzer.build_cohort_matrix(orders, period='M')\n"
                   "print(f'Cohorts: {len(cohort_matrix)}')\n"
                   "print(f'Periods tracked: {len(cohort_matrix.columns)}')\n"
                   "cohort_matrix.head(10)"),

        make_cell("## 3. Compute Retention Rates", "markdown"),

        make_cell("retention = analyzer.compute_retention(cohort_matrix)\n"
                   "retention.head(10)"),

        make_cell("## 4. Retention Heatmap (Seaborn)", "markdown"),

        make_cell("# Select recent cohorts and first 12 months\n"
                   "ret_display = retention.iloc[:, :13].tail(18)\n\n"
                   "fig, ax = plt.subplots(figsize=(16, 10))\n"
                   "sns.heatmap(\n"
                   "    ret_display,\n"
                   "    annot=True,\n"
                   "    fmt='.0%',\n"
                   "    cmap='YlOrRd_r',\n"
                   "    vmin=0,\n"
                   "    vmax=1,\n"
                   "    linewidths=0.5,\n"
                   "    ax=ax,\n"
                   ")\n"
                   "ax.set_title('Monthly Cohort Retention Rates', fontsize=16)\n"
                   "ax.set_xlabel('Months Since First Purchase', fontsize=12)\n"
                   "ax.set_ylabel('Cohort', fontsize=12)\n"
                   "plt.tight_layout()\n"
                   "plt.savefig('../results/cohort_retention_heatmap.png', dpi=150, bbox_inches='tight')\n"
                   "plt.show()"),

        make_cell("## 5. Interactive Retention Heatmap (Plotly)", "markdown"),

        make_cell("fig = go.Figure(\n"
                   "    data=go.Heatmap(\n"
                   "        z=ret_display.values,\n"
                   "        x=[f'Month {i}' for i in ret_display.columns],\n"
                   "        y=ret_display.index.tolist(),\n"
                   "        colorscale='YlOrRd',\n"
                   "        reversescale=True,\n"
                   "        text=[[f'{v:.0%}' for v in row] for row in ret_display.values],\n"
                   "        texttemplate='%{text}',\n"
                   "    )\n"
                   ")\n"
                   "fig.update_layout(\n"
                   "    title='Monthly Cohort Retention Rates (Interactive)',\n"
                   "    xaxis_title='Months Since First Purchase',\n"
                   "    yaxis_title='Cohort',\n"
                   "    height=600,\n"
                   "    yaxis=dict(autorange='reversed'),\n"
                   ")\n"
                   "fig.show()"),

        make_cell("## 6. Cohort Size Over Time", "markdown"),

        make_cell("cohort_sizes = cohort_matrix.iloc[:, 0]\n"
                   "fig, ax = plt.subplots(figsize=(14, 5))\n"
                   "ax.bar(range(len(cohort_sizes)), cohort_sizes.values, color='steelblue', alpha=0.8)\n"
                   "ax.set_xticks(range(0, len(cohort_sizes), 3))\n"
                   "ax.set_xticklabels(cohort_sizes.index[::3], rotation=45, ha='right')\n"
                   "ax.set_xlabel('Cohort')\n"
                   "ax.set_ylabel('New Customers')\n"
                   "ax.set_title('New Customers per Cohort')\n"
                   "plt.tight_layout()\n"
                   "plt.savefig('../results/cohort_sizes.png', dpi=150, bbox_inches='tight')\n"
                   "plt.show()"),

        make_cell("## 7. Average Retention Curve", "markdown"),

        make_cell("avg_retention = retention.iloc[:, :13].mean()\n\n"
                   "fig, ax = plt.subplots(figsize=(10, 5))\n"
                   "ax.plot(avg_retention.index, avg_retention.values, marker='o', linewidth=2, color='#e74c3c')\n"
                   "ax.fill_between(avg_retention.index, avg_retention.values, alpha=0.1, color='#e74c3c')\n"
                   "ax.set_xlabel('Months Since First Purchase')\n"
                   "ax.set_ylabel('Average Retention Rate')\n"
                   "ax.set_title('Average Retention Curve Across All Cohorts')\n"
                   "ax.set_ylim(0, 1.05)\n"
                   "ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda y, _: f'{y:.0%}'))\n"
                   "plt.tight_layout()\n"
                   "plt.savefig('../results/avg_retention_curve.png', dpi=150, bbox_inches='tight')\n"
                   "plt.show()"),
    ]

    path = os.path.join(OUTPUT_DIR, "02_cohort_analysis.ipynb")
    with open(path, "w", encoding="utf-8") as f:
        nbf.write(nb, f)
    print(f"Created {path}")


def create_clv_notebook():
    """Create 03_clv_analysis.ipynb."""
    nb = nbf.v4.new_notebook()
    nb.metadata.kernelspec = {
        "display_name": "Python 3",
        "language": "python",
        "name": "python3",
    }

    nb.cells = [
        make_cell("# Customer Lifetime Value (CLV) Analysis\n\n"
                   "This notebook estimates customer lifetime value using historical purchase data "
                   "and segments customers into value tiers for targeted strategies.", "markdown"),

        make_cell("import sys\nimport os\n\nimport pandas as pd\nimport numpy as np\n"
                   "import matplotlib.pyplot as plt\nimport seaborn as sns\nimport plotly.express as px\n\n"
                   "sys.path.insert(0, os.path.abspath('..'))\n"
                   "from src.clv import compute_clv_simple, segment_by_clv\n\n"
                   "sns.set_theme(style='whitegrid')\n"
                   "%matplotlib inline"),

        make_cell("## 1. Load Data", "markdown"),

        make_cell("orders = pd.read_csv('../data/orders.csv')\n"
                   "customers = pd.read_csv('../data/customers.csv')\n"
                   "stores = pd.read_csv('../data/stores.csv')\n\n"
                   "print(f'Orders: {len(orders):,}')\n"
                   "orders.head()"),

        make_cell("## 2. Compute CLV", "markdown"),

        make_cell("clv_df = compute_clv_simple(orders, margin=0.3)\n"
                   "print(f'Customers with CLV: {len(clv_df):,}')\n"
                   "clv_df.describe().round(2)"),

        make_cell("## 3. CLV Distribution", "markdown"),

        make_cell("fig, axes = plt.subplots(1, 2, figsize=(14, 5))\n\n"
                   "# Histogram\n"
                   "axes[0].hist(clv_df['clv'], bins=60, edgecolor='white', alpha=0.8, color='steelblue')\n"
                   "axes[0].set_xlabel('CLV ($)')\n"
                   "axes[0].set_ylabel('Count')\n"
                   "axes[0].set_title('CLV Distribution')\n"
                   "axes[0].axvline(clv_df['clv'].median(), color='red', linestyle='--', label=f'Median: ${clv_df[\"clv\"].median():.2f}')\n"
                   "axes[0].legend()\n\n"
                   "# Log-scale histogram\n"
                   "axes[1].hist(np.log1p(clv_df['clv']), bins=60, edgecolor='white', alpha=0.8, color='coral')\n"
                   "axes[1].set_xlabel('log(CLV + 1)')\n"
                   "axes[1].set_ylabel('Count')\n"
                   "axes[1].set_title('CLV Distribution (Log Scale)')\n\n"
                   "plt.tight_layout()\n"
                   "plt.savefig('../results/clv_distribution.png', dpi=150, bbox_inches='tight')\n"
                   "plt.show()"),

        make_cell("## 4. Segment by CLV Tiers", "markdown"),

        make_cell("clv_tiered = segment_by_clv(clv_df, n_tiers=4)\n"
                   "tier_summary = clv_tiered.groupby('clv_tier').agg(\n"
                   "    customers=('customer_id', 'count'),\n"
                   "    avg_clv=('clv', 'mean'),\n"
                   "    total_clv=('clv', 'sum'),\n"
                   "    avg_orders=('n_orders', 'mean'),\n"
                   ").round(2)\n\n"
                   "tier_summary['pct_value'] = (tier_summary['total_clv'] / tier_summary['total_clv'].sum() * 100).round(1)\n"
                   "print(tier_summary)"),

        make_cell("## 5. Tier Visualization", "markdown"),

        make_cell("fig = px.pie(\n"
                   "    tier_summary.reset_index(),\n"
                   "    names='clv_tier',\n"
                   "    values='total_clv',\n"
                   "    title='Revenue Share by CLV Tier',\n"
                   "    color_discrete_sequence=['#cd7f32', '#c0c0c0', '#ffd700', '#e5e4e2'],\n"
                   "    hole=0.3,\n"
                   ")\n"
                   "fig.show()"),

        make_cell("# CLV by tier - box plot\n"
                   "fig, ax = plt.subplots(figsize=(10, 6))\n"
                   "tier_order = ['Bronze', 'Silver', 'Gold', 'Platinum']\n"
                   "palette = {'Bronze': '#cd7f32', 'Silver': '#c0c0c0', 'Gold': '#ffd700', 'Platinum': '#e5e4e2'}\n"
                   "sns.boxplot(\n"
                   "    data=clv_tiered,\n"
                   "    x='clv_tier',\n"
                   "    y='clv',\n"
                   "    order=tier_order,\n"
                   "    palette=palette,\n"
                   "    ax=ax,\n"
                   ")\n"
                   "ax.set_xlabel('CLV Tier')\n"
                   "ax.set_ylabel('Customer Lifetime Value ($)')\n"
                   "ax.set_title('CLV Distribution by Tier')\n"
                   "plt.tight_layout()\n"
                   "plt.savefig('../results/clv_by_tier.png', dpi=150, bbox_inches='tight')\n"
                   "plt.show()"),

        make_cell("## 6. CLV vs Purchase Frequency", "markdown"),

        make_cell("fig = px.scatter(\n"
                   "    clv_tiered,\n"
                   "    x='n_orders',\n"
                   "    y='clv',\n"
                   "    color='clv_tier',\n"
                   "    title='CLV vs Number of Orders',\n"
                   "    labels={'n_orders': 'Number of Orders', 'clv': 'CLV ($)'},\n"
                   "    category_orders={'clv_tier': ['Bronze', 'Silver', 'Gold', 'Platinum']},\n"
                   "    opacity=0.5,\n"
                   ")\n"
                   "fig.show()"),

        make_cell("## 7. Top 20 Most Valuable Customers", "markdown"),

        make_cell("top_20 = clv_tiered.nlargest(20, 'clv')\n"
                   "top_20[['customer_id', 'total_revenue', 'n_orders', 'avg_order_value', 'clv', 'clv_tier']]"),
    ]

    path = os.path.join(OUTPUT_DIR, "03_clv_analysis.ipynb")
    with open(path, "w", encoding="utf-8") as f:
        nbf.write(nb, f)
    print(f"Created {path}")


def main():
    create_rfm_notebook()
    create_cohort_notebook()
    create_clv_notebook()
    print("\nAll notebooks created successfully.")


if __name__ == "__main__":
    main()
