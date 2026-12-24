"""Blinkit Grocery Sales Analysis — Sapphire IQ Project 2.
Tools: Python, Pandas, NumPy, Matplotlib, Seaborn.
Dataset: BlinkIT Grocery Data.xlsx provided on the Sapphire IQ portal
(study dataset, 8,523 records). Sales figures are in the dataset's
sales units (shown as $ as in the source project material).
"""
import json
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

BASE = Path(__file__).resolve().parent
DATA = BASE / "data" / "BlinkIT_Grocery_Data.xlsx"
IMG = BASE / "images"; REP = BASE / "reports"
IMG.mkdir(exist_ok=True); REP.mkdir(exist_ok=True)
sns.set_theme(style="whitegrid")
GREEN, DARK, YELLOW = "#0c831f", "#1a1a1a", "#f8cb46"

def clean(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    # Standardise inconsistent fat-content labels: LF/low fat -> Low Fat, reg -> Regular
    df["Item Fat Content"] = (df["Item Fat Content"].astype(str).str.strip()
        .replace({"LF": "Low Fat", "low fat": "Low Fat", "reg": "Regular"}))
    # Item Weight: 1,463 missing -> median imputation (documented, keeps all rows)
    df["Item Weight"] = df["Item Weight"].fillna(df["Item Weight"].median())
    # Item Visibility 0 is not physically meaningful -> treat as missing, median fill
    df.loc[df["Item Visibility"] == 0, "Item Visibility"] = np.nan
    df["Item Visibility"] = df["Item Visibility"].fillna(df["Item Visibility"].median())
    df = df.drop_duplicates()
    return df

def bar(series, title, xlabel, fname, color=GREEN, fmt="{:,.0f}"):
    fig, ax = plt.subplots(figsize=(10, 5.2))
    s = series.sort_values()
    ax.barh(s.index.astype(str), s.values, color=color)
    for i, v in enumerate(s.values):
        ax.text(v, i, " " + fmt.format(v), va="center", fontsize=9)
    ax.set_title(title, fontsize=13, fontweight="bold"); ax.set_xlabel(xlabel)
    ax.set_xlim(0, s.max() * 1.18); fig.tight_layout()
    fig.savefig(IMG / fname, dpi=160); plt.close(fig)

def main():
    raw = pd.read_excel(DATA)
    df = clean(raw)
    df.to_csv(BASE / "data" / "blinkit_cleaned.csv", index=False)

    kpis = {
        "records": int(len(df)),
        "total_sales": round(float(df["Sales"].sum()), 2),
        "avg_sales": round(float(df["Sales"].mean()), 2),
        "median_sales": round(float(df["Sales"].median()), 2),
        "avg_rating": round(float(df["Rating"].mean()), 2),
        "unique_items": int(df["Item Identifier"].nunique()),
        "item_types": int(df["Item Type"].nunique()),
        "outlets": int(df["Outlet Identifier"].nunique()),
        "missing_weight_imputed": int(raw["Item Weight"].isna().sum()),
        "zero_visibility_fixed": int((raw["Item Visibility"] == 0).sum()),
    }

    tables = {}
    def agg(group, name):
        t = (df.groupby(group)
               .agg(records=("Sales", "size"), total_sales=("Sales", "sum"),
                    avg_sales=("Sales", "mean"), avg_rating=("Rating", "mean"))
               .sort_values("total_sales", ascending=False).round(2))
        t["sales_share_pct"] = (t["total_sales"] / t["total_sales"].sum() * 100).round(2)
        t.to_csv(REP / f"{name}.csv"); tables[name] = t; return t

    by_type   = agg("Item Type", "sales_by_item_type")
    by_fat    = agg("Item Fat Content", "sales_by_fat_content")
    by_outlet = agg("Outlet Type", "sales_by_outlet_type")
    by_tier   = agg("Outlet Location Type", "sales_by_location_tier")
    by_size   = agg("Outlet Size", "sales_by_outlet_size")
    by_year   = agg("Outlet Establishment Year", "sales_by_establishment_year")
    by_oid    = agg("Outlet Identifier", "sales_by_outlet")

    # Charts
    bar(by_type["total_sales"], "Total Sales by Item Type", "Total sales ($)", "sales_by_item_type.png")
    bar(by_outlet["total_sales"], "Total Sales by Outlet Type", "Total sales ($)", "sales_by_outlet_type.png")
    bar(by_tier["total_sales"], "Total Sales by Outlet Location Tier", "Total sales ($)", "sales_by_tier.png", color="#2563eb")
    bar(by_fat["total_sales"], "Total Sales by Item Fat Content", "Total sales ($)", "sales_by_fat.png", color="#d97706")

    fig, ax = plt.subplots(figsize=(10, 5.2))
    y = by_year.sort_index()
    ax.plot(y.index, y["total_sales"], marker="o", color=GREEN, linewidth=2.5)
    ax.fill_between(y.index, y["total_sales"], alpha=0.15, color=GREEN)
    ax.set_title("Total Sales by Outlet Establishment Year", fontweight="bold")
    ax.set_xlabel("Outlet establishment year"); ax.set_ylabel("Total sales ($)")
    fig.tight_layout(); fig.savefig(IMG / "sales_by_year.png", dpi=160); plt.close(fig)

    fig, axes = plt.subplots(1, 2, figsize=(11, 4.8))
    sns.histplot(df["Sales"], bins=40, color=GREEN, ax=axes[0])
    axes[0].set_title("Sales Distribution"); axes[0].set_xlabel("Sales ($)")
    sns.histplot(df["Rating"], bins=20, color="#2563eb", ax=axes[1])
    axes[1].set_title("Rating Distribution"); axes[1].set_xlabel("Rating")
    fig.tight_layout(); fig.savefig(IMG / "distributions.png", dpi=160); plt.close(fig)

    fig, ax = plt.subplots(figsize=(8, 6))
    corr = df[["Item Weight", "Item Visibility", "Sales", "Rating",
               "Outlet Establishment Year"]].corr()
    sns.heatmap(corr, annot=True, cmap="YlGn", fmt=".2f", ax=ax)
    ax.set_title("Correlation Heatmap", fontweight="bold")
    fig.tight_layout(); fig.savefig(IMG / "correlation_heatmap.png", dpi=160); plt.close(fig)
    corr.round(3).to_csv(REP / "correlation.csv")

    top_type = by_type.index[0]; top_outlet = by_outlet.index[0]; top_tier = by_tier.index[0]
    insights = {
        "kpis": kpis,
        "top_item_type": {"name": top_type, "total_sales": float(by_type.loc[top_type, "total_sales"]),
                          "share_pct": float(by_type.loc[top_type, "sales_share_pct"])},
        "top_outlet_type": {"name": top_outlet, "total_sales": float(by_outlet.loc[top_outlet, "total_sales"]),
                            "share_pct": float(by_outlet.loc[top_outlet, "sales_share_pct"])},
        "top_tier": {"name": top_tier, "total_sales": float(by_tier.loc[top_tier, "total_sales"]),
                     "share_pct": float(by_tier.loc[top_tier, "sales_share_pct"])},
        "low_fat_share_pct": float(by_fat.loc["Low Fat", "sales_share_pct"]),
        "corr_visibility_sales": round(float(corr.loc["Item Visibility", "Sales"]), 3),
        "corr_weight_sales": round(float(corr.loc["Item Weight", "Sales"]), 3),
        "corr_rating_sales": round(float(corr.loc["Rating", "Sales"]), 3),
        "best_avg_rating_type": str(df.groupby("Item Type")["Rating"].mean().idxmax()),
        "best_avg_sales_type": str(by_type["avg_sales"].idxmax()),
    }
    (REP / "insights.json").write_text(json.dumps(insights, indent=2))
    print(json.dumps(insights, indent=2))
    for n, t in tables.items():
        print(f"\n== {n} ==\n{t.to_string()}")

if __name__ == "__main__":
    main()
