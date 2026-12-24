# Blinkit Grocery Sales Analysis

**Sapphire IQ AI/ML Internship — Project 2** · Kishore V R

Analysis of Blinkit grocery sales performance across products, categories, outlets and
locations, using **Python, Pandas, NumPy, Matplotlib, Seaborn and Jupyter Notebook**.

> Dataset: `data/BlinkIT_Grocery_Data.xlsx` provided on the Sapphire IQ portal —
> a study dataset of **8,523 records** (1,559 unique items, 16 item types, 10 outlets),
> not live Blinkit business data. Sales are shown in the dataset's sales units ($).

## Key metrics

| Metric | Value |
|---|---|
| Total sales | $1,201,681.49 |
| Average sales | $140.99 |
| Median sales | $143.01 |
| Records | 8,523 |
| Average rating | 3.97 / 5 |

## Data cleaning

- Standardised `Item Fat Content` labels (`LF` / `low fat` → Low Fat, `reg` → Regular).
- `Item Weight`: 1,463 missing values filled with the median.
- `Item Visibility`: 526 zero values treated as missing and median-filled.
- Duplicates removed; cleaned data in `data/blinkit_cleaned.csv`.

## Key insights

1. **Fruits and Vegetables** is the top category ($178,124 · 14.82% of sales),
   closely followed by **Snack Foods** ($175,434 · 14.60%). Fresh + snacking drive the basket.
2. **Supermarket Type1** outlets contribute **65.54%** of sales — mainly listing breadth
   (5,577 of 8,523 records); average sales per record is ~$140–142 across all outlet types.
3. **Tier 3** locations lead total sales (**39.29%**), then Tier 2 (32.72%) and Tier 1 (27.99%);
   per-record sales are nearly identical across tiers.
4. **Low Fat** items account for **64.6%** of sales.
5. **Household** has the highest average sales per record; **Meat** the highest average rating.
6. Sales correlations with visibility (−0.005), weight (0.025) and rating (0.011) are near zero —
   category/outlet assortment drives sales in this dataset, not item-level visibility.

![Sales by item type](images/sales_by_item_type.png)
![Sales by outlet type](images/sales_by_outlet_type.png)
![Sales by tier](images/sales_by_tier.png)
![Sales by fat content](images/sales_by_fat.png)

## Recommendations

- Protect availability in Fruits & Vegetables and Snack Foods (~29% of sales combined).
- Expand Low Fat assortment and labelling.
- Grow listing breadth in Tier 1 locations (headroom at similar per-record sales).
- Test price/promo/assortment changes rather than visibility alone; validate on real order data.
- Fix weight/visibility capture at source.

## Files

- `Blinkit_Sales_Analysis.ipynb` — notebook walkthrough
- `analysis.py` — full reproducible analysis (charts + tables + insights)
- `build_deliverables.py` — builds the notebook and PDF report
- `data/` — raw portal dataset + cleaned CSV
- `images/` — charts · `reports/` — summary tables, `insights.json`, PDF report

## Run

```bash
pip install -r requirements.txt
python analysis.py
python build_deliverables.py
```
