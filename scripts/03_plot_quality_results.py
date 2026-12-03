from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

ROOT = Path(__file__).resolve().parents[1]
REPORT_DIR = ROOT / "reports" / "tables"
FIGURE_DIR = ROOT / "assets" / "figures"
FIGURE_DIR.mkdir(parents=True, exist_ok=True)

summary = pd.read_csv(REPORT_DIR / "03_quality_summary.csv").iloc[0]
tables = pd.read_csv(REPORT_DIR / "03_table_quality.csv")
keys = pd.read_csv(REPORT_DIR / "03_key_validation.csv")
relations = pd.read_csv(REPORT_DIR / "03_relationship_validation.csv")
rules = pd.read_csv(REPORT_DIR / "03_business_rule_validation.csv")

NAVY = "#19364D"
TEAL = "#158A87"
GOLD = "#D49B48"
RED = "#BD5960"
MUTED = "#527083"
PALE = "#E8F4F2"
GREY = "#E5EDF2"
COLORS = {"PASS": TEAL, "FAIL": RED, "REVIEW": GOLD, "SKIP": "#9AABB7"}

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


def save(fig, filename, title, subtitle, note):
    fig.text(0.055, 0.94, title, fontsize=22, fontweight="bold", color=NAVY)
    fig.text(0.055, 0.885, subtitle, fontsize=11, color=MUTED)
    fig.text(0.055, 0.045, note, fontsize=9, color=MUTED)
    fig.savefig(FIGURE_DIR / filename, dpi=170, facecolor="white", bbox_inches="tight", pad_inches=0.25)
    plt.close(fig)
    print("Saved:", filename)


# Show the number and result of checks by category, not affected records.
groups = {
    "Table profiles": tables["profile_status"],
    "Duplicate rows": tables["duplicate_status"],
    "Reporting keys": keys.loc[keys["key_type"].eq("REPORTING_KEY"), "status"],
    "Business grains": keys.loc[keys["key_type"].eq("BUSINESS_GRAIN"), "status"],
    "Relationships": relations["status"],
    "Type & business rules": rules["status"],
}
status = pd.DataFrame({
    name: values.value_counts().reindex(COLORS, fill_value=0)
    for name, values in groups.items()
}).T
assert status.sum().sum() == summary["checks_total"]
assert status["PASS"].sum() == summary["checks_passed"]
assert status["FAIL"].sum() == summary["checks_failed"]
assert status["REVIEW"].sum() == summary["checks_for_review"]
assert status["SKIP"].sum() == summary["checks_skipped"]

fig, ax = plt.subplots(figsize=(12.8, 7.3))
fig.subplots_adjust(left=0.23, right=0.82, top=0.72, bottom=0.17)
left = pd.Series(0.0, index=status.index)
totals = status.sum(axis=1)
for label, color in COLORS.items():
    pct = 100 * status[label] / totals
    ax.barh(status.index, pct, left=left, color=color, height=0.50, label=label)
    left += pct
for i, (name, row) in enumerate(status.iterrows()):
    ax.text(103, i, f"{row['PASS']}/{int(totals[name])} pass", va="center", color=NAVY, fontsize=10)
ax.set_xlim(0, 100)
ax.set_xticks([0, 25, 50, 75, 100], ["0%", "25%", "50%", "75%", "100%"])
ax.invert_yaxis()
ax.set_axisbelow(True)
ax.grid(axis="x", color=GREY)
ax.tick_params(axis="both", length=0)
ax.legend(loc="lower left", bbox_to_anchor=(-0.02, 1.01), ncol=4, frameon=False)
save(
    fig, "03_validation_overview.png", "Warehouse validation overview",
    f"{int(summary['checks_passed'])}/{int(summary['checks_total'])} checks passed "
    f"({100 * summary['checks_passed']/summary['checks_total']:.2f}%) | "
    f"{int(summary['checks_failed'])} failed | {int(summary['checks_for_review'])} to review | "
    f"Status: {summary['overall_status']}",
    "Percentages refer to checks within each category, not the percentage of valid source records.",
)

# Relationship coverage: distinguish number of relationships and reference occurrences.
relationship_groups = [
    ("Dimension links", relations["child_table"].str.startswith("Dim")),
    ("Internet sales", relations["child_table"].eq("FactInternetSales")),
    ("Reseller sales", relations["child_table"].eq("FactResellerSales")),
    ("Finance", relations["child_table"].eq("FactFinance")),
    ("Sales quota", relations["child_table"].eq("FactSalesQuota")),
    ("Inventory", relations["child_table"].eq("FactProductInventory")),
    ("Currency rates", relations["child_table"].eq("FactCurrencyRate")),
]
fig, ax = plt.subplots(figsize=(13, 7.3))
fig.subplots_adjust(left=0.21, right=0.73, top=0.76, bottom=0.16)
for i, (label, mask) in enumerate(relationship_groups):
    rows = relations.loc[mask]
    count = len(rows)
    passed = int(rows["status"].eq("PASS").sum())
    ax.barh(i, count, color=GREY, height=0.49)
    ax.barh(i, passed, color=TEAL, height=0.49)
    ax.text(count + 0.14, i, f"{passed}/{count}", va="center", fontsize=10, fontweight="bold")
    ax.text(12.5, i, f"{int(rows['matched_child_rows'].sum()):,}", va="center",
            ha="left", fontsize=11, color=MUTED)
ax.set_yticks(range(len(relationship_groups)), [name for name, _ in relationship_groups])
ax.invert_yaxis()
ax.set_xlim(0, 12)
ax.set_xticks(range(0, 12, 2))
ax.set_xlabel("Relationships checked")
ax.text(12.5, -0.75, "Matched references", fontsize=10, fontweight="bold", color=NAVY)
ax.grid(axis="x", color=GREY)
ax.set_axisbelow(True)
ax.tick_params(axis="both", length=0)
save(
    fig, "03_referential_integrity.png", "Referential integrity by reporting area",
    f"{len(relations)} relationships | {int(relations['matched_child_rows'].sum()):,} matched references | "
    f"{int(relations['orphan_rows'].sum()):,} orphan references",
    f"Reference counts include multiple keys per row. {int(relations['blank_child_keys'].sum()):,} blank references "
    f"({int(relations['required_blank_keys'].sum()):,} required); "
    f"{int(relations['extra_left_join_rows'].sum()):,} projected extra left-join rows.",
)

# Four findings, with different units and denominators shown separately.
product = tables.loc[tables["table"].eq("DimProduct")].iloc[0]
date_issue = rules.loc[rules["table"].eq("DimProduct") & rules["rule"].eq("StartDate <= EndDate")].iloc[0]
quota = keys.loc[keys["table"].eq("FactSalesQuota") & keys["key_type"].eq("BUSINESS_GRAIN")].iloc[0]
inventory = rules.loc[rules["table"].eq("FactProductInventory") & rules["rule"].eq("RANGE:UnitsBalance")].iloc[0]
delta = int(product["actual_empty_fields"] - product["expected_empty_fields"])
cards = [
    ("DimProduct • completeness", f"{delta:+,}",
     f"{int(product['actual_empty_fields']):,} read vs {int(product['expected_empty_fields']):,} expected blank fields",
     f"{int(product['columns_with_empty_count_mismatch'])} column(s) with count mismatch",
     product["profile_status"]),
    ("DimProduct • date intervals", f"{int(date_issue['violations']):,} / {int(date_issue['checked_rows']):,}",
     "Reversed start/end dates among rows with both dates",
     f"{int(date_issue['skipped_rows']):,} open or unevaluated intervals",
     date_issue["status"]),
    ("FactSalesQuota • business grain", f"{int(quota['duplicate_key_rows']):,} / {int(quota['rows']):,}",
     "Rows in repeated employee-quarter groups",
     f"{int(quota['distinct_complete_keys']):,} distinct complete grains; {int(quota['extra_duplicate_key_rows']):,} excess rows",
     quota["status"]),
    ("FactProductInventory • negative balance", f"{int(inventory['violations']):,} / {int(inventory['checked_rows']):,}",
     f"{100 * inventory['violations']/inventory['checked_rows']:.2f}% of evaluated inventory records",
     "Preserve values pending operational interpretation",
     inventory["status"]),
]
fig = plt.figure(figsize=(13.2, 7.6))
for i, (label, value, desc, note, state) in enumerate(cards):
    x = 0.055 + (i % 2) * 0.46
    y = 0.47 - (i // 2) * 0.30
    color = COLORS[state]
    ax = fig.add_axes([x, y, 0.43, 0.265])
    ax.set_axis_off()
    ax.add_patch(FancyBboxPatch((0, 0), 1, 1, boxstyle="round,pad=-0.006,rounding_size=0.035",
                                linewidth=0.9, edgecolor="#DCE6EB", facecolor="#F8FAFC",
                                transform=ax.transAxes))
    ax.text(0.05, 0.84, label, fontsize=11.2, fontweight="bold", transform=ax.transAxes)
    ax.text(0.95, 0.68, state, fontsize=11, fontweight="bold", ha="right", color=color, transform=ax.transAxes)
    ax.text(0.05, 0.49, value, fontsize=25, color=color, fontweight="bold", transform=ax.transAxes)
    ax.text(0.05, 0.27, desc, fontsize=10, color=NAVY, transform=ax.transAxes)
    ax.text(0.05, 0.10, note, fontsize=9, color=MUTED, transform=ax.transAxes)
save(
    fig, "03_quality_findings.png", "Focused quality findings",
    "The main product, quota and inventory diagnostics, shown on their own measurement bases",
    "Counts cannot be combined into a defective-record total. No source records were automatically changed.",
)
