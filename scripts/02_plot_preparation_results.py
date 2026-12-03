from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.ticker import StrMethodFormatter

ROOT = Path(__file__).resolve().parents[1]
REPORT_DIR = ROOT / "reports" / "tables"
FIGURE_DIR = ROOT / "assets" / "figures"
FIGURE_DIR.mkdir(parents=True, exist_ok=True)

raw = pd.read_csv(REPORT_DIR / "01_table_summary.csv")
prepared = pd.read_csv(REPORT_DIR / "02_preparation_summary.csv")
profile = pd.read_csv(REPORT_DIR / "02_conversion_profile.csv")
dates = pd.read_csv(REPORT_DIR / "02_date_coverage.csv")

if not prepared["published"].all() or not prepared["table_status"].eq("PASS").all():
    raise SystemExit("Stage 02 must pass before publishing figures.")

NAVY = "#19364D"
TEAL = "#158A87"
GOLD = "#D49B48"
MUTED = "#527083"
PALE = "#E8F4F2"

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


def save_figure(fig, filename, heading, subtitle, note):
    fig.text(0.06, 0.94, heading, fontsize=22, fontweight="bold", color=NAVY)
    fig.text(0.06, 0.885, subtitle, fontsize=12, color=MUTED)
    fig.text(0.06, 0.035, note, fontsize=9, color=MUTED)
    fig.savefig(FIGURE_DIR / filename, dpi=170, facecolor="white", bbox_inches="tight", pad_inches=0.25)
    plt.close(fig)
    print("Saved:", filename)


# Compare the largest original source files with the prepared copies.
sizes = raw.merge(prepared[["table", "candidate_size_mb"]], on="table", validate="one_to_one")
raw_total = sizes["file_size_mb"].sum()
prepared_total = sizes["candidate_size_mb"].sum()
reduction = 100 * (1 - prepared_total / raw_total)

top = sizes.nlargest(7, "file_size_mb")
fig, ax = plt.subplots(figsize=(12, 7.1))
fig.subplots_adjust(left=0.26, right=0.94, top=0.78, bottom=0.16)
y = list(range(len(top)))
a = ax.barh([n - 0.17 for n in y], top["file_size_mb"], height=0.30, color=NAVY, label="Raw CSV")
b = ax.barh([n + 0.17 for n in y], top["candidate_size_mb"], height=0.30, color=TEAL, label="Prepared CSV.GZ")
ax.set_yticks(y, top["table"])
ax.invert_yaxis()
ax.set_xlim(0, top["file_size_mb"].max() * 1.20)
ax.bar_label(a, labels=[f"{v:.2f}" for v in top["file_size_mb"]], padding=4, color=NAVY, fontsize=10)
ax.bar_label(b, labels=[f"{v:.3f}" for v in top["candidate_size_mb"]], padding=4, color=TEAL, fontsize=10, fontweight="bold")
ax.grid(axis="x", color="#E5EDF2", linewidth=0.8)
ax.set_axisbelow(True)
ax.tick_params(axis="both", length=0)
ax.set_xlabel("Reported file size (MB)")
ax.legend(loc="lower right", frameon=False, ncol=2, bbox_to_anchor=(1, 1.01))
save_figure(
    fig, "02_storage_reduction.png", "Prepared warehouse storage",
    f"All 21 tables: {raw_total:.3f} MB to {prepared_total:.3f} MB | {reduction:.2f}% smaller",
    "Seven largest source files shown. Reduction includes image-column exclusion, normalization and gzip compression."
)

# Count logical types from the conversion profile, not inferred CSV dtypes.
types = profile[profile["action"] != "exclude_image"]["prepared_type"].value_counts()
labels = {
    "string": "String", "integer": "Integer", "decimal(19,4)": "Decimal (19,4)",
    "datetime": "Datetime", "float64": "Float64", "date": "Date", "bit (0/1)": "Bit (0/1)",
}
types = types.rename(index=labels)
fig, ax = plt.subplots(figsize=(12, 6.6))
fig.subplots_adjust(left=0.23, right=0.94, top=0.80, bottom=0.15)
colors = [GOLD if name == "Decimal (19,4)" else TEAL if name in ["Date","Datetime"] else NAVY for name in types.index]
bars = ax.barh(types.index, types.values, color=colors, height=0.56)
ax.invert_yaxis()
ax.set_xlim(0, types.max() * 1.20)
ax.bar_label(bars, padding=6, color=NAVY, fontsize=12, fontweight="bold")
ax.grid(axis="x", color="#E5EDF2", linewidth=0.8)
ax.set_axisbelow(True)
ax.tick_params(axis="both", length=0)
ax.xaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
ax.set_xlabel("Retained column definitions")
save_figure(
    fig, "02_prepared_data_types.png", "Prepared logical schema",
    f"{types.sum()} retained columns | {int(profile['invalid_values'].sum())} invalid conversions",
    "Gold highlights exact money values. CSV stores text representations; the profile records intended logical types."
)

# Use one relevant date field for each fact rather than all date attributes.
date_fields = [
    ("FactInternetSales", "OrderDate", "Internet sales"),
    ("FactResellerSales", "OrderDate", "Reseller sales"),
    ("FactFinance", "Date", "Finance"),
    ("FactSalesQuota", "Date", "Sales quota"),
    ("FactProductInventory", "MovementDate", "Inventory"),
    ("FactCurrencyRate", "Date", "Currency rates"),
]
coverage = []
for table, field, label in date_fields:
    record = dates[(dates["table"] == table) & (dates["column"] == field)].iloc[0]
    coverage.append({
        "label": label,
        "first": pd.Timestamp(record["first_date"]),
        "last": pd.Timestamp(record["last_date"]),
    })

ranges = pd.DataFrame(coverage)
shared_start = ranges["first"].max()
shared_end = ranges["last"].min()

fig, ax = plt.subplots(figsize=(12, 7))
fig.subplots_adjust(left=0.20, right=0.95, top=0.76, bottom=0.17)
ax.axvspan(shared_start, shared_end, color=PALE, zorder=0, label="Common date bounds")
for index, record in ranges.iterrows():
    color = GOLD if record["label"] == "Sales quota" else TEAL
    ax.plot([record["first"], record["last"]], [index, index], color=color, linewidth=8, solid_capstyle="round")
    ax.scatter([record["first"], record["last"]], [index, index], color=color, s=30, zorder=3)
    ax.annotate(record["first"].strftime("%Y-%m-%d"), (record["first"], index), xytext=(-7, 0),
                textcoords="offset points", ha="right", va="center", color=MUTED, fontsize=9)
    ax.annotate(record["last"].strftime("%Y-%m-%d"), (record["last"], index), xytext=(8, 0),
                textcoords="offset points", ha="left", va="center", color=NAVY, fontsize=10, fontweight="bold")

ax.set_yticks(range(len(ranges)), ranges["label"])
ax.set_ylim(len(ranges) - 0.4, -0.6)
ax.set_xlim(ranges["first"].min() - pd.Timedelta(days=180), ranges["last"].max() + pd.Timedelta(days=220))
ax.xaxis.set_major_locator(mdates.YearLocator())
ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
ax.xaxis.set_minor_locator(mdates.MonthLocator(bymonth=[4, 7, 10]))
ax.grid(axis="x", which="major", color="#DCE6EB", linewidth=1)
ax.set_axisbelow(True)
ax.tick_params(axis="both", length=0)
ax.legend(loc="lower right", bbox_to_anchor=(1, 1.03), frameon=False)
save_figure(
    fig, "02_fact_date_coverage.png", "Historical coverage by reporting area",
    f"Common min/max bounds: {shared_start:%Y-%m-%d} to {shared_end:%Y-%m-%d}",
    "Ranges are observed minimum and maximum dates, not proof of continuous daily coverage or comparable period grain."
)
