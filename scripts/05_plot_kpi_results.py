from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.ticker import StrMethodFormatter

ROOT = Path(__file__).resolve().parents[1]
REPORT_DIR = ROOT / "reports" / "tables"
FIGURE_DIR = ROOT / "assets" / "figures"
FIGURE_DIR.mkdir(parents=True, exist_ok=True)

summary = pd.read_csv(REPORT_DIR / "05_kpi_summary.csv").iloc[0]
validation = pd.read_csv(REPORT_DIR / "05_kpi_validation.csv")
if (summary["validation_status"] != "PASS" or not validation["status"].eq("PASS").all()
        or len(validation) != int(summary["validation_checks"])):
    raise SystemExit("Run Stage 05 successfully before generating KPI figures.")

orders = pd.read_csv(REPORT_DIR / "05_sales_order_quality.csv")
common = pd.read_csv(REPORT_DIR / "05_sales_kpis_common_period.csv")
coverage = pd.read_csv(REPORT_DIR / "05_currency_rate_coverage.csv")

NAVY = "#19364D"
TEAL = "#158A87"
GOLD = "#D49B48"
RED = "#BD5960"
MUTED = "#527083"
PALE = "#E8F4F2"
GREY = "#E5EDF2"
CHANNELS = {"Internet": TEAL, "Reseller": NAVY}

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 11,
    "text.color": NAVY, "axes.labelcolor": MUTED,
    "xtick.color": MUTED, "ytick.color": NAVY,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.spines.left": False, "axes.spines.bottom": False,
})


def save(fig, filename, heading, subtitle, note):
    fig.text(0.055, 0.94, heading, fontsize=22, fontweight="bold", color=NAVY)
    fig.text(0.055, 0.885, subtitle, fontsize=11, color=MUTED)
    fig.text(0.055, 0.035, note, fontsize=9, color=MUTED)
    fig.savefig(FIGURE_DIR / filename, dpi=170, facecolor="white", bbox_inches="tight", pad_inches=0.25)
    plt.close(fig)
    print("Saved:", filename)


def group_label(frame):
    codes = frame["currency_code"].fillna("Unknown").astype(str).str.strip()
    return frame["sales_channel"] + " · " + codes + " [" + frame["currency_key"].astype(str) + "]"


# Nonmonetary activity is comparable without combining recorded currency amounts.
fig, axes = plt.subplots(1, 2, figsize=(12.8, 6.8))
fig.subplots_adjust(left=0.14, right=0.95, bottom=0.16, top=0.74, wspace=0.35)
for ax, field, title in zip(axes, ["sales_lines", "order_count"], ["Order lines", "Distinct orders"]):
    values = orders[field]
    bars = ax.barh(orders["sales_channel"], values, color=orders["sales_channel"].map(CHANNELS),
                   height=0.43)
    ax.invert_yaxis()
    ax.set_xlim(0, max(values) * 1.24)
    ax.bar_label(bars, labels=[f"{v:,}" for v in values], padding=5, fontweight="bold", color=NAVY)
    ax.xaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
    ax.set_title(title, fontsize=14, fontweight="bold", loc="left", pad=18)
    ax.set_axisbelow(True)
    ax.grid(axis="x", color=GREY)
    ax.tick_params(length=0)
save(
    fig, "05_sales_activity.png", "Recorded sales activity by channel",
    f"{int(summary['sales_lines']):,} lines | {int(summary['sales_orders_channel_grain']):,} distinct channel-orders",
    "Full observed history for each channel. Different historical coverage limits unrestricted comparisons.",
)

# Date bounds show comparable time windows without implying complete daily coverage.
period = orders.copy()
for col in ["first_order_date", "last_order_date"]:
    period[col] = pd.to_datetime(period[col])
common_start = pd.Timestamp(summary["common_period_start"])
common_end = pd.Timestamp(summary["common_period_end"])
fig, ax = plt.subplots(figsize=(12.8, 5.7))
fig.subplots_adjust(left=0.19, right=0.91, top=0.70, bottom=0.20)
ax.axvspan(common_start, common_end, color=PALE, zorder=0, label="Shared date bounds")
for i, row in period.iterrows():
    color = CHANNELS[row["sales_channel"]]
    ax.plot([row["first_order_date"], row["last_order_date"]], [i, i], color=color,
            linewidth=8, solid_capstyle="round")
    for value, alignment, offset in [(row["first_order_date"], "right", -9), (row["last_order_date"], "left", 9)]:
        ax.annotate(value.strftime("%Y-%m-%d"), (value, i), xytext=(offset, 0), textcoords="offset points",
                    va="center", ha=alignment, color=NAVY, fontsize=10)
ax.set_yticks(range(len(period)), period["sales_channel"])
ax.set_ylim(len(period) - 0.55, -0.45)
padding = max(2, (period["last_order_date"].max() - period["first_order_date"].min()).days * 0.18)
ax.set_xlim(period["first_order_date"].min() - pd.Timedelta(days=padding),
            period["last_order_date"].max() + pd.Timedelta(days=padding))
locator = mdates.AutoDateLocator(minticks=3, maxticks=7)
ax.xaxis.set_major_locator(locator)
ax.xaxis.set_major_formatter(mdates.ConciseDateFormatter(locator))
ax.grid(axis="x", color=GREY)
ax.set_axisbelow(True)
ax.tick_params(length=0)
ax.legend(frameon=False, loc="lower right", bbox_to_anchor=(1, 1.03))
save(
    fig, "05_common_period_coverage.png", "Comparable sales date bounds",
    f"Shared window: {common_start:%Y-%m-%d} to {common_end:%Y-%m-%d} | "
    f"{int(summary['common_period_sales_lines']):,} observed sales lines",
    "Shading marks the intersection of observed minimum and maximum dates, not proof of complete periods.",
)

# Margin is a ratio of totals, calculated separately for each recorded currency group.
common = common.copy()
common["label"] = group_label(common)
common = common.sort_values(["currency_key", "sales_channel"])
height = max(6.6, len(common) * 0.38 + 2.8)
fig, ax = plt.subplots(figsize=(13, height))
fig.subplots_adjust(left=0.30, right=0.87, top=0.78, bottom=0.15)
for i, row in enumerate(common.itertuples(index=False)):
    value = row.gross_margin_pct
    if pd.isna(value):
        ax.text(0, i, "Undefined", color=MUTED, va="center", ha="left")
    else:
        color = RED if value < 0 else CHANNELS[row.sales_channel]
        ax.barh(i, value, color=color, height=0.46)
        ax.annotate(f"{value:.2f}%", (value, i), xytext=(5 if value >= 0 else -5, 0),
                    textcoords="offset points", va="center", ha="left" if value >= 0 else "right",
                    color=NAVY, fontweight="bold")
values = common["gross_margin_pct"].dropna()
minimum = min(0, float(values.min())) if len(values) else 0
maximum = max(0, float(values.max())) if len(values) else 0
pad = max(5, (maximum - minimum) * 0.16)
ax.set_xlim(minimum - pad, maximum + pad)
ax.axvline(0, color=GREY, linewidth=1)
ax.set_yticks(range(len(common)), common["label"])
ax.set_ylim(len(common) - 0.5, -0.5)
ax.xaxis.set_major_formatter(StrMethodFormatter("{x:.0f}%"))
ax.grid(axis="x", color=GREY)
ax.set_axisbelow(True)
ax.tick_params(length=0)
save(
    fig, "05_sales_margin_common_period.png", "Gross margin by recorded currency group",
    f"Common sales period: {common_start:%Y-%m-%d} to {common_end:%Y-%m-%d}",
    "Margin = sum of line gross profit / sum of recorded net sales. Currency conversion is not applied.",
)

# Missing exchange-rate matches remain explicit.
coverage = coverage.copy()
coverage["label"] = group_label(coverage)
coverage = coverage.sort_values(["currency_key", "sales_channel"])
height = max(6.7, len(coverage) * 0.38 + 2.9)
fig, ax = plt.subplots(figsize=(13.2, height))
fig.subplots_adjust(left=0.30, right=0.80, top=0.74, bottom=0.15)
matched = 100 * coverage["matched_rate_lines"] / coverage["sales_lines"]
missing = 100 - matched
ax.barh(coverage["label"], matched, color=TEAL, height=0.48, label="Rate key matched")
ax.barh(coverage["label"], missing, left=matched, color=GOLD, height=0.48, label="No rate key")
for i, row in enumerate(coverage.itertuples(index=False)):
    ax.text(103, i, f"{row.matched_rate_lines:,} / {row.sales_lines:,}", va="center", color=NAVY, fontsize=10)
ax.invert_yaxis()
ax.set_xlim(0, 100)
ax.set_xticks([0, 25, 50, 75, 100], ["0%", "25%", "50%", "75%", "100%"])
ax.set_axisbelow(True)
ax.grid(axis="x", color=GREY)
ax.tick_params(length=0)
ax.legend(loc="lower left", bbox_to_anchor=(-0.02, 1.01), ncol=2, frameon=False)
save(
    fig, "05_currency_rate_coverage.png", "Exchange-rate key coverage",
    f"{int(summary['matched_currency_rate_lines']):,} matched lines | "
    f"{int(summary['missing_currency_rate_lines']):,} missing rate lines",
    "Matched key coverage is not currency-conversion readiness; rate direction and monetary basis are unresolved.",
)
