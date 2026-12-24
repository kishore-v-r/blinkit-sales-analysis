"""Build notebook + PDF report from analysis outputs."""
import json
from pathlib import Path
import nbformat as nbf
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
import matplotlib.image as mpimg

BASE = Path(__file__).resolve().parent
ins = json.loads((BASE / "reports" / "insights.json").read_text())
k = ins["kpis"]

nb = nbf.v4.new_notebook()
md, code = nbf.v4.new_markdown_cell, nbf.v4.new_code_cell
nb.cells = [
 md("# Blinkit Grocery Sales Analysis\n**Sapphire IQ AI/ML Internship — Project 2** | Kishore V R\n\n"
    "Tools: Python, Pandas, NumPy, Matplotlib, Seaborn, Jupyter Notebook.\n\n"
    "Dataset: `data/BlinkIT_Grocery_Data.xlsx` provided on the Sapphire IQ portal "
    f"({k['records']:,} records, {k['unique_items']:,} unique items, {k['item_types']} item types, "
    f"{k['outlets']} outlets). This is a study dataset, not live Blinkit business data."),
 code("import pandas as pd, numpy as np\n"
      "import matplotlib.pyplot as plt, seaborn as sns\n"
      "sns.set_theme(style='whitegrid')\n"
      "df = pd.read_excel('data/BlinkIT_Grocery_Data.xlsx')\n"
      "df.shape, df.head()"),
 md("## 1. Data cleaning\n"
    "- Standardised `Item Fat Content` labels (`LF`/`low fat` → Low Fat, `reg` → Regular).\n"
    f"- `Item Weight`: {k['missing_weight_imputed']:,} missing values filled with the median.\n"
    f"- `Item Visibility`: {k['zero_visibility_fixed']} zero values (not physically meaningful) treated as missing and median-filled.\n"
    "- Duplicates removed; cleaned data saved to `data/blinkit_cleaned.csv`."),
 code("df['Item Fat Content'] = df['Item Fat Content'].replace(\n"
      "    {'LF':'Low Fat','low fat':'Low Fat','reg':'Regular'})\n"
      "df['Item Weight'] = df['Item Weight'].fillna(df['Item Weight'].median())\n"
      "df.loc[df['Item Visibility']==0,'Item Visibility'] = np.nan\n"
      "df['Item Visibility'] = df['Item Visibility'].fillna(df['Item Visibility'].median())\n"
      "df = df.drop_duplicates()\n"
      "df.isna().sum()"),
 md(f"## 2. Key metrics\n| Metric | Value |\n|---|---|\n"
    f"| Total sales | ${k['total_sales']:,.2f} |\n| Average sales | ${k['avg_sales']} |\n"
    f"| Median sales | ${k['median_sales']} |\n| Records | {k['records']:,} |\n"
    f"| Average rating | {k['avg_rating']} / 5 |"),
 code("print('Total sales :', round(df['Sales'].sum(),2))\n"
      "print('Avg sales   :', round(df['Sales'].mean(),2))\n"
      "print('Avg rating  :', round(df['Rating'].mean(),2))"),
 md("## 3. Sales by item type"),
 code("by_type = df.groupby('Item Type')['Sales'].agg(['count','sum','mean']).sort_values('sum',ascending=False)\nby_type"),
 md("![Sales by item type](images/sales_by_item_type.png)"),
 md("## 4. Sales by outlet type, location tier and fat content"),
 code("for col in ['Outlet Type','Outlet Location Type','Item Fat Content','Outlet Size']:\n"
      "    print(col)\n    print(df.groupby(col)['Sales'].agg(['count','sum','mean']), '\\n')"),
 md("![Outlet type](images/sales_by_outlet_type.png)\n\n![Tier](images/sales_by_tier.png)\n\n![Fat content](images/sales_by_fat.png)"),
 md("## 5. Distributions and correlations"),
 code("df[['Item Weight','Item Visibility','Sales','Rating']].corr().round(3)"),
 md("![Distributions](images/distributions.png)\n\n![Correlation](images/correlation_heatmap.png)"),
 md("## 6. Key insights\n"
    f"1. **Fruits and Vegetables** is the top category (${ins['top_item_type']['total_sales']:,.0f}, "
    f"{ins['top_item_type']['share_pct']}% of sales), closely followed by Snack Foods (14.60%) — fresh + snacking drive the basket.\n"
    f"2. **Supermarket Type1** outlets contribute {ins['top_outlet_type']['share_pct']}% of total sales, "
    "mainly because they hold most listings (5,577 of 8,523); average sales per record is similar across outlet types (~$140–142), so the gap is assortment breadth, not per-item performance.\n"
    f"3. **Tier 3 locations** lead total sales ({ins['top_tier']['share_pct']}%), ahead of Tier 2 (32.72%) and Tier 1 (27.99%), again driven by listing count; per-record sales are nearly identical across tiers.\n"
    f"4. **Low Fat** items account for {ins['low_fat_share_pct']}% of sales — health-positioned assortment is the bigger revenue pool.\n"
    f"5. Household has the highest average sales per record; Meat has the highest average rating.\n"
    f"6. Correlations of Sales with visibility ({ins['corr_visibility_sales']}), weight ({ins['corr_weight_sales']}) "
    f"and rating ({ins['corr_rating_sales']}) are near zero — in this dataset, sales are driven by category/outlet assortment rather than item-level visibility or rating.\n\n"
    "## 7. Recommendations\n"
    "- Protect availability in Fruits & Vegetables and Snack Foods; they are ~29% of sales combined.\n"
    "- Expand Low Fat assortment and labelling, since it already carries ~65% of sales.\n"
    "- In Tier 1 locations, grow listing breadth (fewer records, similar per-record sales = headroom).\n"
    "- Don't over-invest in visibility placement alone; test price/promo and assortment changes instead, and measure with real order data.\n"
    "- Improve data quality at source: weight and visibility fields had the most gaps."),
]
nb.metadata = {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
               "language_info": {"name": "python"}}
nbf.write(nb, BASE / "Blinkit_Sales_Analysis.ipynb")

# PDF report
lines = [
 "Blinkit Grocery Sales Analysis", "Sapphire IQ AI/ML Internship — Project 2 | Kishore V R", "",
 f"Dataset: BlinkIT Grocery Data (portal study dataset), {k['records']:,} records, "
 f"{k['unique_items']:,} unique items, {k['item_types']} item types, {k['outlets']} outlets.", "",
 "KEY METRICS",
 f"Total sales: ${k['total_sales']:,.2f}   Average sales: ${k['avg_sales']}   "
 f"Median sales: ${k['median_sales']}   Average rating: {k['avg_rating']}/5", "",
 "CLEANING",
 f"Fat-content labels standardised; {k['missing_weight_imputed']:,} missing weights median-imputed; "
 f"{k['zero_visibility_fixed']} zero-visibility values median-filled; duplicates removed.", "",
 "INSIGHTS",
 f"1. Fruits and Vegetables top category: ${ins['top_item_type']['total_sales']:,.0f} "
 f"({ins['top_item_type']['share_pct']}%), Snack Foods next at 14.60%.",
 f"2. Supermarket Type1 = {ins['top_outlet_type']['share_pct']}% of sales (listing breadth; "
 "per-record sales ~$140-142 across outlet types).",
 f"3. Tier 3 locations lead ({ins['top_tier']['share_pct']}%), then Tier 2 (32.72%), Tier 1 (27.99%).",
 f"4. Low Fat items = {ins['low_fat_share_pct']}% of sales.",
 "5. Household highest avg sales/record; Meat highest avg rating.",
 f"6. Sales correlations near zero: visibility {ins['corr_visibility_sales']}, "
 f"weight {ins['corr_weight_sales']}, rating {ins['corr_rating_sales']}.", "",
 "RECOMMENDATIONS",
 "- Protect availability in Fruits & Vegetables + Snack Foods (~29% of sales).",
 "- Expand Low Fat assortment/labelling.",
 "- Grow listing breadth in Tier 1 (headroom at similar per-record sales).",
 "- Test price/promo/assortment rather than visibility alone; validate on real order data.",
 "- Fix weight/visibility capture at source.",
]
with PdfPages(BASE / "reports" / "Blinkit_Sales_Analysis_Report.pdf") as pdf:
    fig = plt.figure(figsize=(8.27, 11.69)); fig.patch.set_facecolor("white")
    fig.text(0.07, 0.95, "\n".join(lines), va="top", ha="left", fontsize=10.5,
             family="DejaVu Sans", wrap=True)
    pdf.savefig(fig); plt.close(fig)
    for img in ["sales_by_item_type.png", "sales_by_outlet_type.png", "sales_by_tier.png",
                "sales_by_fat.png", "sales_by_year.png", "distributions.png",
                "correlation_heatmap.png"]:
        fig = plt.figure(figsize=(11.69, 8.27))
        plt.imshow(mpimg.imread(BASE / "images" / img)); plt.axis("off")
        plt.tight_layout(); pdf.savefig(fig); plt.close(fig)
print("notebook + pdf done")
