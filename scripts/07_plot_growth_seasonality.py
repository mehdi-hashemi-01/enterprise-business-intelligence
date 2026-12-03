"""Plot the validated Stage 07 exports. No SQL connection is needed."""
from pathlib import Path
import calendar

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm
from matplotlib.ticker import FuncFormatter, PercentFormatter, StrMethodFormatter
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
REPORT_DIR = ROOT / "reports" / "tables"
FIGURE_DIR = ROOT / "assets" / "figures"
NAVY, TEAL, GOLD, MUTED, GREY, RED = "#19364D", "#158A87", "#D49B48", "#527083", "#E5EDF2", "#BD5960"
CHANNELS = {"Internet": TEAL, "Reseller": NAVY}
CURRENCY_KEY = 100


def load(name):
    return pd.read_csv(REPORT_DIR / name)


def save(fig, filename, title, subtitle, note):
    fig.text(.055, .94, title, fontsize=22, fontweight="bold", color=NAVY)
    fig.text(.055, .885, subtitle, fontsize=11, color=MUTED)
    fig.text(.055, .035, note, fontsize=9, color=MUTED)
    fig.savefig(FIGURE_DIR / filename, dpi=170, facecolor="white", bbox_inches="tight", pad_inches=.25)
    plt.close(fig)
    print("Saved:", filename)


def month_axis(ax):
    loc = mdates.AutoDateLocator(minticks=4, maxticks=8)
    ax.xaxis.set_major_locator(loc)
    ax.xaxis.set_major_formatter(mdates.ConciseDateFormatter(loc))
    ax.grid(axis="y", color=GREY)
    ax.set_axisbelow(True)
    ax.tick_params(length=0)


def growth_plot(channel):
    fig, axes = plt.subplots(2, 1, figsize=(12.8, 8), sharex=True)
    fig.subplots_adjust(left=.12, right=.95, top=.76, bottom=.13, hspace=.36)
    for ax, (name, color) in zip(axes, CHANNELS.items()):
        rows = channel[channel.sales_channel.eq(name)].sort_values("period_start")
        ax.plot(rows.period_start, rows.mom_units_sold_pct, lw=1.8, marker="o", ms=3, color=color, label="MoM")
        ax.plot(rows.period_start, rows.yoy_units_sold_pct, lw=1.8, marker="o", ms=3, color=GOLD, label="YoY")
        ax.axhline(0, color=MUTED, lw=.8)
        # A symmetric logarithmic axis keeps ordinary and extreme changes visible.
        ax.set_yscale("symlog", linthresh=100)
        ax.yaxis.set_major_formatter(FuncFormatter(lambda x, _: f"{x:,.0f}%"))
        ax.set_title(name, loc="left", fontweight="bold", fontsize=14)
        ax.legend(frameon=False, loc="upper left", ncol=2)
        month_axis(ax)
    save(fig, "07_monthly_unit_growth.png", "Monthly unit growth by channel",
         "Exact calendar lags: one month (MoM) and twelve months (YoY)",
         "Symmetric logarithmic scale. Gaps indicate ineligible endpoints or unavailable growth; reported sales are not complete demand.")


def rolling_plot(channel, structural):
    fig, axes = plt.subplots(2, 1, figsize=(12.8, 8), sharex=True)
    fig.subplots_adjust(left=.12, right=.96, top=.76, bottom=.13, hspace=.34)
    for ax, (name, color) in zip(axes, CHANNELS.items()):
        rows = channel[channel.sales_channel.eq(name)].sort_values("period_start")
        eligible = rows.units_sold.where(rows.eligibility_status.eq("AVAILABLE"))
        ax.plot(rows.period_start, eligible, color="#A8B6BF", marker="o", ms=3, lw=1.2, label="Observed units")
        for window, c, style in [(3,color,"-"),(6,GOLD,"--"),(12,NAVY if name=="Internet" else TEAL,":")]:
            ax.plot(rows.period_start, rows[f"rolling_{window}m_units_sold_mean"], color=c, ls=style, lw=2, label=f"{window}m mean")
        candidates = structural[structural.sales_channel.eq(name) & structural.metric.eq("units_sold") & structural.candidate_status.eq("UPWARD_CANDIDATE")]
        if not candidates.empty:
            peak = candidates.loc[candidates.post_to_pre_ratio.idxmax()]
            d = pd.Timestamp(peak.candidate_month)
            ax.axvline(d, color=RED, linestyle="--", linewidth=1)
            ax.text(d, .96, f" {d:%b %Y} · {peak.post_to_pre_ratio:.1f}×", transform=ax.get_xaxis_transform(), va="top", color=RED, fontsize=10)
        ax.set_title(name, loc="left", fontweight="bold", fontsize=14)
        ax.yaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
        ax.set_ylim(bottom=0)
        ax.legend(frameon=False, ncol=4, loc="upper left", bbox_to_anchor=(0, .88))
        month_axis(ax)
    save(fig, "07_rolling_unit_trends.png", "Observed unit trends and level changes",
         "Trailing 3-, 6- and 12-month means; six-month comparison windows for change screening",
         "Rolling windows require consecutive eligible months. Dashed red line marks the strongest upward candidate, not a proven causal breakpoint.")


def seasonal_plot(profiles, readiness):
    fig, axes = plt.subplots(2, 1, figsize=(12.8, 8), sharex=True)
    fig.subplots_adjust(left=.10, right=.96, top=.76, bottom=.13, hspace=.35)
    for ax, (name, color) in zip(axes, CHANNELS.items()):
        r = readiness[readiness.analysis_scope.eq("CHANNEL_ACTIVITY") & readiness.metric.eq("units_sold") & readiness.sales_channel.eq(name)].iloc[0]
        group = profiles[profiles.analysis_scope.eq("CHANNEL_ACTIVITY") & profiles.metric.eq("units_sold") & profiles.sales_channel.eq(name)]
        detail = group[group.profile_type.eq("YEAR_DETAIL")]
        for (year, rows), c in zip(detail.groupby("year"), ["#7C9CAA", GOLD, TEAL]):
            ax.plot(rows.month_number, rows.normalized_index, marker="o", ms=4, lw=1.7, color=c, label=str(int(year)))
        median = group[group.profile_type.eq("MEDIAN_PROFILE")]
        if not median.empty:
            ax.plot(median.month_number, median.normalized_index, color=NAVY, ls="--", lw=2, label="Exploratory median")
        ax.axhline(100, color=MUTED, linestyle=":", linewidth=1)
        ax.set_title(f"{name} · {r.full_observed_years} eligible years · {'exploratory only' if r.seasonality_status=='EXPLORATORY_ONLY' else 'insufficient years'}", loc="left", fontweight="bold", fontsize=13)
        ax.grid(axis="y", color=GREY); ax.set_axisbelow(True); ax.tick_params(length=0)
        if not detail.empty:
            ax.legend(frameon=False, ncol=4, loc="upper left")
        ax.set_ylabel("Year-normalized index")
    axes[-1].set_xticks(range(1,13), list(calendar.month_abbr)[1:])
    save(fig, "07_seasonal_unit_profiles.png", "Month-of-year unit profiles",
         "Each observed 12-month year is normalized to its own monthly mean = 100",
         "Within-year trend and the 2013 level shift remain in these profiles. A recurring seasonal pattern is not established by this short history.")


def drivers_plot(drivers, monetary):
    if monetary:
        frame = drivers[drivers.analysis_scope.eq("CURRENCY_VALUE") & drivers.currency_key.eq(CURRENCY_KEY) & drivers.comparison_status.eq("AVAILABLE")].copy()
        scale, unit = 1e6, "million recorded amount units"
        heading, subtitle = "Recorded sales value change drivers · USD key", "Net sales = units × recorded average selling price"
        filename = "07_usd_value_drivers.png"
        legends = ["Unit volume effect", "Average selling price effect"]
    else:
        frame = drivers[drivers.analysis_scope.eq("CHANNEL_VOLUME") & drivers.comparison_status.eq("AVAILABLE")].copy()
        scale, unit = 1, "units"
        heading, subtitle = "Drivers of matched-period unit growth", "Units = distinct orders × units per order"
        filename = "07_unit_growth_drivers.png"
        legends = ["Order count effect", "Units per order effect"]
    frame = frame.sort_values(["base_year", "sales_channel"])
    fig, ax = plt.subplots(figsize=(12.8, 6.4))
    fig.subplots_adjust(left=.23, right=.94, top=.73, bottom=.15)
    positions = np.arange(len(frame))
    for i, (field, color, label) in enumerate(zip(["driver_1_effect", "driver_2_effect"], [TEAL, GOLD], legends)):
        values = frame[field] / scale
        bars = ax.barh(positions + (i-.5)*.28, values, height=.26, color=color, label=label)
        ax.bar_label(bars, labels=[f"{v:+,.2f}" if monetary else f"{v:+,.0f}" for v in values], padding=4, fontsize=9, color=NAVY)
    ax.set_yticks(positions, [f"{r.sales_channel} · {r.base_year}–{r.comparison_year}" for r in frame.itertuples()])
    ax.invert_yaxis(); ax.axvline(0,color=MUTED,lw=.8); ax.margins(x=.23)
    ax.xaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
    ax.set_xlabel(unit); ax.grid(axis="x", color=GREY); ax.set_axisbelow(True); ax.tick_params(length=0)
    ax.legend(frameon=False, ncol=2, bbox_to_anchor=(0,1.04), loc="lower left")
    save(fig, filename, heading, subtitle,
         "Midpoint decomposition splits the interaction equally. Signed effects add to the recorded change; effects are accounting contributions, not causes.")


def margin_plot(currency):
    rows = currency[currency.sales_channel.eq("Reseller")].copy()
    rows["label"] = rows.currency_code + " [" + rows.currency_key.astype(str) + "]"
    table = rows.pivot(index="label", columns="period_start", values="gross_margin_pct")
    vals = np.ma.masked_invalid(table.to_numpy(dtype=float))
    fig, ax = plt.subplots(figsize=(13, 5.2))
    fig.subplots_adjust(left=.12, right=.88, top=.72, bottom=.25)
    cmap = LinearSegmentedColormap.from_list("margin", [RED, "#F8F9F9", TEAL])
    cmap.set_bad("#DCE5EB")
    low = min(-1, float(np.nanmin(table.to_numpy())))
    high = max(1, float(np.nanmax(table.to_numpy())))
    im = ax.imshow(vals, aspect="auto", cmap=cmap, norm=TwoSlopeNorm(vmin=low, vcenter=0, vmax=high))
    ax.set_yticks(range(len(table)), table.index)
    ticks = list(range(0,len(table.columns),3)); ax.set_xticks(ticks,[x.strftime("%b %Y") for x in table.columns[ticks]], rotation=35, ha="right")
    ax.tick_params(length=0)
    ax.set_xticks(np.arange(-.5,len(table.columns),1),minor=True); ax.set_yticks(np.arange(-.5,len(table.index),1),minor=True)
    ax.grid(which="minor", color="white", linewidth=.5); ax.tick_params(which="minor",length=0)
    cb = fig.colorbar(im,ax=ax,fraction=.04,pad=.025); cb.ax.yaxis.set_major_formatter(PercentFormatter(100,decimals=0))
    cb.set_label("Gross margin")
    save(fig,"07_reseller_monthly_margin.png","Reseller gross margin by recorded currency key",
         "Negative margin in red; positive margin in teal; unobserved values in gray",
         "All observed currency-month margins are shown, including partial boundaries. Color scaling is centered on zero; no currency conversion applied.")


def main():
    print("Stage 07 - Growth & Seasonality Visualization")
    summary = load("07_growth_summary.csv").iloc[0]
    validation = load("07_growth_validation.csv")
    if summary.validation_status != "PASS" or not validation.status.eq("PASS").all() or len(validation) != summary.validation_checks:
        raise SystemExit("Run Stage 07 successfully before plotting.")
    FIGURE_DIR.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"font.family":"DejaVu Sans", "font.size":11,"text.color":NAVY,"axes.labelcolor":MUTED,
                         "xtick.color":MUTED,"ytick.color":NAVY,**{f"axes.spines.{side}": False for side in ("top","right","left","bottom")}})
    channel = load("07_monthly_channel_growth.csv")
    currency = load("07_monthly_currency_growth.csv")
    for frame in (channel,currency):
        frame["period_start"] = pd.to_datetime(frame.period_start)
    structural = load("07_structural_change_candidates.csv")
    profiles = load("07_seasonality_profile.csv")
    readiness = load("07_seasonality_readiness.csv")
    drivers = load("07_growth_drivers.csv")
    growth_plot(channel)
    rolling_plot(channel,structural)
    seasonal_plot(profiles,readiness)
    drivers_plot(drivers,False)
    drivers_plot(drivers,True)
    margin_plot(currency)


if __name__ == "__main__":
    main()
