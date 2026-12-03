from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.ticker import StrMethodFormatter

ROOT = Path(__file__).resolve().parents[1]
REPORT_DIR = ROOT / "reports" / "tables"
FIGURE_DIR = ROOT / "assets" / "figures"
FIGURE_DIR.mkdir(parents=True, exist_ok=True)

tables = pd.read_csv(REPORT_DIR / "01_table_summary.csv")
columns = pd.read_csv(REPORT_DIR / "01_column_summary.csv")

NAVY = "#19364D"
TEAL = "#158A87"
GOLD = "#D49B48"
MUTED = "#527083"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 11,
    "text.color": NAVY,
    "axes.labelcolor": MUTED,
    "xtick.color": MUTED,
    "ytick.color": NAVY,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.spines.left": False,
    "axes.spines.bottom": False,
})


def horizontal_bars(ax, data, label, value, colors, formatter):
    bars = ax.barh(data[label], data[value], color=colors, height=0.58)
    ax.invert_yaxis()
    ax.set_xlim(0, data[value].max() * 1.24)
    ax.grid(axis="x", color="#E5EDF2", linewidth=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(axis="both", length=0)
    ax.bar_label(
        bars, labels=[formatter(x) for x in data[value]],
        padding=7, fontsize=11, color=NAVY, fontweight="bold"
    )


def save_figure(fig, filename, heading, subtitle, note):
    fig.text(0.06, 0.94, heading, fontsize=23, fontweight="bold", color=NAVY)
    fig.text(0.06, 0.885, subtitle, fontsize=12, color=MUTED)
    fig.text(0.06, 0.035, note, fontsize=9, color=MUTED)
    fig.savefig(FIGURE_DIR / filename, dpi=170, facecolor="white", bbox_inches="tight", pad_inches=0.25)
    plt.close(fig)
    print("Saved:", filename)


# Record counts by fact table.
facts = tables[tables["type"] == "fact"].sort_values("rows", ascending=False)
fig, ax = plt.subplots(figsize=(12, 6.4))
fig.subplots_adjust(left=0.25, right=0.94, top=0.80, bottom=0.15)
horizontal_bars(ax, facts, "table", "rows", [TEAL] + [NAVY] * (len(facts) - 1), lambda x: f"{x:,.0f}")
ax.xaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
ax.set_xlabel("Source records")
save_figure(
    fig, "01_fact_table_coverage.png", "Fact table coverage",
    f"{facts['rows'].sum():,} fact records | {len(facts)} reporting processes",
    "Source: Stage 01 table summary. Record counts represent different fact grains, not unique transactions."
)

# Show where the raw blank fields are concentrated.
missing = tables[tables["empty_fields"] > 0].sort_values("empty_fields", ascending=False)
top = missing[["table", "empty_fields"]].head(5).copy()
other = missing["empty_fields"].iloc[5:].sum()
top = pd.concat([top, pd.DataFrame([{"table": "Other 5 tables", "empty_fields": other}])], ignore_index=True)
share = 100 * top["empty_fields"].iloc[:2].sum() / missing["empty_fields"].sum()
fig, ax = plt.subplots(figsize=(12, 6.4))
fig.subplots_adjust(left=0.25, right=0.94, top=0.80, bottom=0.15)
horizontal_bars(ax, top, "table", "empty_fields", [TEAL, TEAL, NAVY, NAVY, NAVY, "#A9BCC7"], lambda x: f"{x:,.0f}")
ax.xaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
ax.set_xlabel("Empty or whitespace-only fields")
save_figure(
    fig, "01_empty_field_concentration.png", "Where empty fields occur",
    f"{share:.2f}% of all empty fields occur in FactInternetSales and DimCustomer",
    "Source: Stage 01 table summary. Repeated blank cells are counted separately; these are not distinct affected rows."
)

# Product fields selected for reporting relevance.
selected = ["EndDate", "SizeUnitMeasureCode", "Weight", "Size", "StandardCost", "ListPrice", "ProductSubcategoryKey"]
product = columns[(columns["table"] == "DimProduct") & columns["column"].isin(selected)]
product = product.sort_values("empty_pct", ascending=False)
fig, ax = plt.subplots(figsize=(12, 6.8))
fig.subplots_adjust(left=0.30, right=0.94, top=0.80, bottom=0.15)
colors = [GOLD if field in ["StandardCost", "ListPrice", "ProductSubcategoryKey"] else TEAL for field in product["column"]]
horizontal_bars(ax, product, "column", "empty_pct", colors, lambda x: f"{x:.2f}%")
ax.set_xlim(0, 100)
ax.xaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}%"))
ax.set_xlabel("Share of the 606 product-dimension records")
save_figure(
    fig, "01_product_attribute_completeness.png", "Product dimension: selected empty attributes",
    "Classification and price/cost attributes need explicit treatment in the reporting model",
    "Source: Stage 01 column summary. Blank attributes may be optional or inapplicable; no records were imputed."
)
