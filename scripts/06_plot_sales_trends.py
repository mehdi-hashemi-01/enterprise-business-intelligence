"""Stage 06: visualize validated sales trends without filling missing periods."""
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.ticker import StrMethodFormatter, PercentFormatter
from matplotlib.colors import ListedColormap, BoundaryNorm
from matplotlib.patches import Patch

ROOT = Path(__file__).resolve().parents[1]
REPORT_DIR = ROOT / "reports" / "tables"
FIGURE_DIR = ROOT / "assets" / "figures"
NAVY, TEAL, GOLD, MUTED, GREY = "#19364D", "#158A87", "#D49B48", "#527083", "#E5EDF2"
CHANNELS = {"Internet": TEAL, "Reseller": NAVY}
CURRENCY_KEY = 100  # USD key in AdventureWorksDW; change to inspect another shared group.


def load(name):
    return pd.read_csv(REPORT_DIR / name)


def save(fig, filename, title, subtitle, note):
    fig.text(0.06, 0.94, title, fontsize=22, fontweight="bold", color=NAVY)
    fig.text(0.06, 0.885, subtitle, fontsize=11, color=MUTED)
    fig.text(0.06, 0.035, note, fontsize=9, color=MUTED)
    fig.savefig(FIGURE_DIR / filename, dpi=170, facecolor="white", bbox_inches="tight", pad_inches=0.25)
    plt.close(fig)
    print("Saved:", filename)


def date_axis(ax):
    locator = mdates.AutoDateLocator(minticks=4, maxticks=8)
    ax.xaxis.set_major_locator(locator)
    ax.xaxis.set_major_formatter(mdates.ConciseDateFormatter(locator))
    ax.grid(axis="y", color=GREY)
    ax.set_axisbelow(True)
    ax.tick_params(length=0)


def plot_lines(ax, frame, field):
    for channel, color in CHANNELS.items():
        rows = frame[frame.sales_channel == channel].sort_values("period_start")
        # NaN values break the line; no observed activity is not a recorded zero.
        ax.plot(rows.period_start, rows[field], label=channel, color=color, lw=2, marker="o", ms=3)
        partial = rows[rows.channel_bounds_status.eq("PARTIAL_BOUNDARY") | rows.group_bounds_status.eq("PARTIAL_BOUNDARY")]
        ax.scatter(partial.period_start, partial[field], facecolors="white", edgecolors=color, zorder=5, s=35)
    date_axis(ax)


def main():
    print("Stage 06 - Sales Trend Visualization")
    summary = load("06_trend_summary.csv").iloc[0]
    validation = load("06_trend_validation.csv")
    if (summary.validation_status != "PASS" or not validation.status.eq("PASS").all()
            or len(validation) != int(summary.validation_checks)):
        raise SystemExit("Run Stage 06 successfully before plotting.")
    FIGURE_DIR.mkdir(parents=True, exist_ok=True)
    monthly = load("06_monthly_channel_activity.csv")
    monetary = load("06_monthly_sales.csv")
    yearly = load("06_yearly_channel_activity.csv")
    comparison = load("06_comparable_channel_years.csv")
    for df in (monthly, monetary, yearly):
        df["period_start"] = pd.to_datetime(df.period_start)
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "text.color": NAVY,
                         "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": NAVY,
                         **{f"axes.spines.{side}": False for side in ("top", "right", "left", "bottom")}})
    shared = f"Shared date bounds: {summary.common_period_start} to {summary.common_period_end}"

    fig, axes = plt.subplots(2, 1, figsize=(12.8, 8), sharex=True)
    fig.subplots_adjust(left=.10, right=.95, top=.77, bottom=.13, hspace=.36)
    for ax, field, title in zip(axes, ("order_count", "units_sold"), ("Distinct orders", "Units sold")):
        plot_lines(ax, monthly, field)
        ax.set_title(title, loc="left", fontweight="bold")
        ax.yaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
        ax.set_ylim(bottom=0)
    axes[0].legend(frameon=False, loc="upper left", ncol=2)
    save(fig, "06_monthly_channel_activity.png", "Monthly sales activity", shared,
         "Blank months are unobserved, not zero. Open markers indicate partial boundaries; observation does not prove complete reporting.")

    # Calendar coverage image: show observed/unobserved and boundary/outside distinctly.
    start_months = sorted(monthly.period_start.unique())
    states = []
    for channel in CHANNELS:
        subset = monthly[monthly.sales_channel.eq(channel)].set_index("period_start").reindex(start_months)
        states.append([0 if b == "OUTSIDE_BOUNDS" else 1 if o != "OBSERVED" else 2 if b == "PARTIAL_BOUNDARY" else 3
                       for b, o in zip(subset.channel_bounds_status, subset.observation_status)])
    fig, ax = plt.subplots(figsize=(13, 4.5))
    fig.subplots_adjust(left=.16, right=.97, top=.67, bottom=.29)
    colors = ["#F3F4F5", "#B6C7D1", GOLD, TEAL]
    ax.imshow(states, aspect="auto", cmap=ListedColormap(colors), norm=BoundaryNorm([-.5,.5,1.5,2.5,3.5],4))
    ax.set_yticks(range(len(CHANNELS)), list(CHANNELS))
    ticks = list(range(0, len(start_months), 3))
    ax.set_xticks(ticks, [pd.Timestamp(start_months[i]).strftime("%b %Y") for i in ticks], rotation=35, ha="right")
    ax.tick_params(length=0)
    ax.legend(handles=[Patch(color=c, label=l) for c,l in zip(colors,["Outside bounds","Unobserved","Partial boundary","Observed within bounds"])],
              ncol=4, loc="lower center", bbox_to_anchor=(.5,1.12), frameon=False, fontsize=9)
    save(fig, "06_monthly_coverage.png", "Calendar coverage by sales channel", shared,
         "Observed months contain one or more order dates; the reseller channel may have only a single observed ordering day.")

    selected = monetary[monetary.currency_key.eq(CURRENCY_KEY)]
    if selected.sales_channel.nunique() != 2 or selected.currency_code.nunique() != 1:
        raise ValueError("Set CURRENCY_KEY to a recorded currency group shared by both channels.")
    code = selected.currency_code.iloc[0]
    fig, axes = plt.subplots(2, 1, figsize=(12.8, 8), sharex=True)
    fig.subplots_adjust(left=.12, right=.95, top=.77, bottom=.13, hspace=.37)
    for ax, field, title in zip(axes, ("net_sales", "gross_margin_pct"), ("Recorded net sales", "Product gross margin")):
        plot_lines(ax, selected, field)
        ax.set_title(title, loc="left", fontweight="bold")
        ax.axhline(0, color=GREY, lw=1)
    axes[0].yaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
    axes[1].yaxis.set_major_formatter(PercentFormatter(100, decimals=0))
    axes[0].legend(frameon=False, ncol=2)
    save(fig, "06_monthly_recorded_currency.png", f"Sales and margin trends · {code} [{CURRENCY_KEY}]",
         "One recorded currency key; no exchange-rate conversion or cross-currency monetary aggregation",
         "Margin = period gross profit / recorded net sales. Open markers identify partial channel or currency-group boundaries.")

    fig, ax = plt.subplots(figsize=(12.8, 6.4))
    fig.subplots_adjust(left=.10, right=.96, top=.75, bottom=.16)
    years = sorted(yearly.period_start.dt.year.unique())
    for i, (channel, color) in enumerate(CHANNELS.items()):
        subset = yearly[yearly.sales_channel.eq(channel)].set_index(yearly[yearly.sales_channel.eq(channel)].period_start.dt.year).reindex(years)
        positions = [j + (i-.5)*.34 for j in range(len(years))]
        for pos, (_, r) in zip(positions, subset.iterrows()):
            if pd.notna(r.units_sold):
                ax.bar(pos, r.units_sold, width=.31, color=color,
                       hatch="///" if r.channel_bounds_status != "WITHIN_BOUNDS" else None,
                       alpha=.65 if r.channel_bounds_status != "WITHIN_BOUNDS" else 1)
                ax.annotate(f"{int(r.observed_months)}/12 mo", (pos, r.units_sold), xytext=(0,5), textcoords="offset points", ha="center", fontsize=8)
    ax.set_xticks(range(len(years)), years)
    ax.yaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
    ax.grid(axis="y", color=GREY); ax.set_axisbelow(True); ax.margins(y=.18)
    ax.legend(handles=[Patch(color=c,label=k) for k,c in CHANNELS.items()] + [Patch(facecolor="white",edgecolor=MUTED,hatch="///",label="Partial boundary")], frameon=False, ncol=3)
    save(fig, "06_yearly_channel_activity.png", "Recorded annual sales volume", "Units sold across recorded currency keys; all observed history",
         "Labels show months with recorded sales. Hatched bars are partial boundary years; annual totals are not like-for-like growth measures.")

    available = comparison[comparison.comparison_status.eq("AVAILABLE")]
    fig, ax = plt.subplots(figsize=(12.8, 6.5))
    fig.subplots_adjust(left=.11, right=.96, top=.76, bottom=.20)
    pairs = available[["base_year", "comparison_year", "matched_month_count"]].drop_duplicates().values.tolist()
    if pairs:
        for i, (channel,color) in enumerate(CHANNELS.items()):
            rows = available[available.sales_channel.eq(channel)]
            for j,(base,new,mo) in enumerate(pairs):
                item = rows[(rows.base_year.eq(base)) & rows.comparison_year.eq(new)]
                if not item.empty and pd.notna(item.iloc[0].units_sold_change_pct):
                    value = item.iloc[0].units_sold_change_pct
                    ax.bar(j + (i-.5)*.34, value, width=.31, color=color)
                    ax.annotate(f"{value:+.1f}%", (j+(i-.5)*.34,value), xytext=(0,5 if value>=0 else -6), textcoords="offset points", ha="center", va="bottom" if value>=0 else "top", fontsize=10)
        ax.set_xticks(range(len(pairs)), [f"{a} → {b}\n{c} matched months" for a,b,c in pairs])
        ax.legend(handles=[Patch(color=c,label=k) for k,c in CHANNELS.items()], frameon=False, ncol=2)
        ax.yaxis.set_major_formatter(PercentFormatter(100, decimals=0))
        ax.axhline(0,color=MUTED,lw=.8); ax.margins(y=.22); ax.grid(axis="y",color=GREY); ax.set_axisbelow(True)
        if available.units_sold_change_pct.fillna(0).abs().max() < 1:
            ax.set_ylim(-1.5, 1.5)
            ax.yaxis.set_major_formatter(PercentFormatter(100, decimals=1))
    else:
        ax.text(.5,.5,"No matched year pairs available",transform=ax.transAxes,ha="center"); ax.set_axis_off()
    save(fig,"06_matched_year_unit_change.png","Comparable year-to-year unit change",
         "Identical observed calendar-month numbers, within the shared channel date bounds",
         "Pairs may use different month sets. This is observed activity change, not proof of complete periods or underlying demand growth.")


if __name__ == "__main__":
    main()
