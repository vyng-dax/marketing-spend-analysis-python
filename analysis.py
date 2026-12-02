"""Marketing spend analysis: KOL/KOC partnerships + event budgets.

Uses only real, anonymized source data. Currency outputs are USD.
Conversion: 23,400 VND = 1 USD (the rate already used on the portfolio site).

Run from this folder:

    ./venv/bin/python analysis.py
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import pandas as pd


# ---------------------------------------------------------------------------
# Paths and constants
# ---------------------------------------------------------------------------

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
CHART_DIR = ROOT / "charts"
TABLEAU_DIR = ROOT / "tableau"

VND_PER_USD = 23_400

# Confirmed headline totals that this script must reproduce.
CONFIRMED_PARTNERSHIPS = 22
CONFIRMED_BOOKED_COUNT = 14
CONFIRMED_REJECTED_COUNT = 8
CONFIRMED_BOOKED_VND = 138_300_000
CONFIRMED_BOOKED_USD = 5_900  # 138,300,000 / 23,400, rounded to nearest $100
CONFIRMED_REJECTED_USD = 8_200  # 191,500,000 / 23,400, rounded to nearest $100
CONFIRMED_REJECTED_VND = 191_500_000

# Site-published event USD (VND / 23,400, rounded to nearest $1).
SITE_EVENT_USD = {
    "E1": {"budget": 2_137, "actual": 1_795},
    "E2": {"budget": 1_282, "actual": 1_197},
    "E3": {"budget": 1_282, "actual": 1_197},
}

# Confirmed lead totals and the per-event figures on the live events page
# (Event 1, Event 2, Event 3).
TOTAL_B2C_LEADS = 230
TOTAL_B2B_CONNECTIONS = 150
SITE_EVENT_LEADS = {
    "E1": {"b2c": 100, "b2b": 80},
    "E2": {"b2c": 30, "b2b": 20},
    "E3": {"b2c": 100, "b2b": 50},
}

# Sage green + cream palette from the portfolio site. No pink.
INK = "#2c322e"
MUTED = "#545c56"
SAGE = "#9aaf96"
SAGE_ACCENT = "#5a7556"
SAGE_TEXT = "#31543a"
CREAM = "#f7f5ef"
LINE = "#d5ddd0"
WHITE = "#ffffff"


# ---------------------------------------------------------------------------
# Currency helpers
# ---------------------------------------------------------------------------

def vnd_to_usd(vnd) -> float:
    return vnd / VND_PER_USD


def usd_nearest_dollar(vnd) -> int:
    return int(round(vnd_to_usd(vnd)))


def usd_nearest_hundred(vnd) -> int:
    return int(round(vnd_to_usd(vnd) / 100.0) * 100)


def money(value: float, decimals: int = 0) -> str:
    if decimals == 0:
        return f"${value:,.0f}"
    return f"${value:,.{decimals}f}"


def pct_label(value: float) -> str:
    """Format a percentage: 16.0 -> '16%', 6.666... -> '6.7%'."""
    if abs(value - round(value)) < 0.05:
        return f"{value:.0f}%"
    return f"{value:.1f}%"


# ---------------------------------------------------------------------------
# Load and prepare
# ---------------------------------------------------------------------------

# Display label for KOL_01: the source tracker did not record a vendor
# (a direct booking). Amounts are unchanged.
VENDOR_DISPLAY = {"Unknown": "Direct (not recorded)"}
# Source files use "Tiktok"; charts and prose display "TikTok".
PLATFORM_DISPLAY = {"Tiktok": "TikTok"}


def load_kol() -> pd.DataFrame:
    df = pd.read_csv(DATA_DIR / "kol_partnerships.csv")
    df["vendor"] = df["vendor"].replace(VENDOR_DISPLAY)
    df["quote_usd"] = df["quote_vnd"].map(vnd_to_usd)
    df["is_confirmed"] = df["status"] == "Confirmed"
    df["followers_original"] = df["followers_source"] == "original"
    return df


def load_events() -> pd.DataFrame:
    df = pd.read_csv(DATA_DIR / "events.csv")
    df["budget_usd_exact"] = df["budget_vnd"].map(vnd_to_usd)
    df["actual_usd_exact"] = df["actual_vnd"].map(vnd_to_usd)
    df["budget_usd"] = df["budget_vnd"].map(usd_nearest_dollar)
    df["actual_usd"] = df["actual_vnd"].map(usd_nearest_dollar)
    df["variance_usd"] = df["budget_usd"] - df["actual_usd"]  # positive = under budget
    df["variance_pct_vnd"] = (
        (df["budget_vnd"] - df["actual_vnd"]) / df["budget_vnd"] * 100
    )
    df["variance_pct_usd"] = df["variance_usd"] / df["budget_usd"] * 100
    df["cost_per_b2c_lead"] = df["actual_usd"] / df["b2c_leads"]
    df["cost_per_b2b_connection"] = df["actual_usd"] / df["b2b_connections"]
    df["short_name"] = df["event_name"].replace(
        {
            "Vietnam Food & Beverage Conference 2022": "Event 1\nF&B Conference",
            "Poppin' Corks Wine Fest": "Event 2\nPoppin' Corks",
            "The Perfect Mix by Monin": "Event 3\nPerfect Mix",
        }
    )
    return df


# ---------------------------------------------------------------------------
# Assertions against confirmed facts
# ---------------------------------------------------------------------------

def assert_confirmed_totals(kol: pd.DataFrame, events: pd.DataFrame) -> dict:
    booked = kol[kol["is_confirmed"]]
    rejected = kol[~kol["is_confirmed"]]

    booked_vnd = int(booked["quote_vnd"].sum())
    rejected_vnd = int(rejected["quote_vnd"].sum())
    booked_usd_headline = usd_nearest_hundred(booked_vnd)
    rejected_usd_headline = usd_nearest_hundred(rejected_vnd)

    checks = {
        "partnerships": (len(kol), CONFIRMED_PARTNERSHIPS),
        "confirmed_rows": (len(booked), CONFIRMED_BOOKED_COUNT),
        "rejected_rows": (len(rejected), CONFIRMED_REJECTED_COUNT),
        "booked_vnd": (booked_vnd, CONFIRMED_BOOKED_VND),
        "rejected_vnd": (rejected_vnd, CONFIRMED_REJECTED_VND),
        "booked_usd_headline": (booked_usd_headline, CONFIRMED_BOOKED_USD),
        "rejected_usd_headline": (rejected_usd_headline, CONFIRMED_REJECTED_USD),
    }
    for event_id, expected in SITE_EVENT_USD.items():
        row = events.loc[events["event_id"] == event_id].iloc[0]
        checks[f"{event_id}_budget_usd"] = (int(row["budget_usd"]), expected["budget"])
        checks[f"{event_id}_actual_usd"] = (int(row["actual_usd"]), expected["actual"])
    for event_id, expected in SITE_EVENT_LEADS.items():
        row = events.loc[events["event_id"] == event_id].iloc[0]
        checks[f"{event_id}_b2c"] = (int(row["b2c_leads"]), expected["b2c"])
        checks[f"{event_id}_b2b"] = (int(row["b2b_connections"]), expected["b2b"])
    checks["b2c_leads_total"] = (int(events["b2c_leads"].sum()), TOTAL_B2C_LEADS)
    checks["b2b_connections_total"] = (int(events["b2b_connections"].sum()), TOTAL_B2B_CONNECTIONS)

    failures = {name: vals for name, vals in checks.items() if vals[0] != vals[1]}
    if failures:
        raise AssertionError(f"Confirmed-total mismatches: {failures}")
    return checks


# ---------------------------------------------------------------------------
# Analyses
# ---------------------------------------------------------------------------

def kol_summary(kol: pd.DataFrame) -> dict:
    booked = kol[kol["is_confirmed"]]
    rejected = kol[~kol["is_confirmed"]]
    booked_vnd = int(booked["quote_vnd"].sum())
    rejected_vnd = int(rejected["quote_vnd"].sum())
    return {
        "partnerships": len(kol),
        "confirmed_n": len(booked),
        "rejected_n": len(rejected),
        "booked_vnd": booked_vnd,
        "rejected_vnd": rejected_vnd,
        "booked_usd_exact": vnd_to_usd(booked_vnd),
        "rejected_usd_exact": vnd_to_usd(rejected_vnd),
        "booked_usd_headline": usd_nearest_hundred(booked_vnd),
        "rejected_usd_headline": usd_nearest_hundred(rejected_vnd),
        "avg_confirmed_usd": vnd_to_usd(booked_vnd) / len(booked),
        "avg_rejected_usd": vnd_to_usd(rejected_vnd) / len(rejected),
    }


def booked_by_vendor(kol: pd.DataFrame) -> pd.DataFrame:
    booked = kol[kol["is_confirmed"]]
    out = (
        booked.groupby("vendor", as_index=False)
        .agg(partnerships=("kol_id", "count"), quote_vnd=("quote_vnd", "sum"))
        .sort_values("quote_vnd", ascending=False)
    )
    total = out["quote_vnd"].sum()
    out["quote_usd_exact"] = out["quote_vnd"].map(vnd_to_usd)
    out["quote_usd"] = out["quote_vnd"].map(usd_nearest_dollar)
    out["share_pct"] = out["quote_vnd"] / total * 100
    return out.reset_index(drop=True)


def spend_by_platform_status(kol: pd.DataFrame) -> pd.DataFrame:
    out = (
        kol.groupby(["platform", "status"], as_index=False)
        .agg(partnerships=("kol_id", "count"), quote_vnd=("quote_vnd", "sum"))
    )
    out["quote_usd_exact"] = out["quote_vnd"].map(vnd_to_usd)
    out["quote_usd"] = out["quote_vnd"].map(usd_nearest_dollar)
    out["quote_usd_headline"] = out["quote_vnd"].map(usd_nearest_hundred)
    return out.sort_values(["platform", "status"]).reset_index(drop=True)


def spend_by_content_type(kol: pd.DataFrame) -> pd.DataFrame:
    out = (
        kol.groupby(["content_type", "status", "content_type_source"], as_index=False)
        .agg(partnerships=("kol_id", "count"), quote_vnd=("quote_vnd", "sum"))
    )
    out["quote_usd"] = out["quote_vnd"].map(usd_nearest_dollar)
    return out.reset_index(drop=True)


def cost_per_follower_original(kol: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Unit cost only for the three original-tracker follower counts."""
    rows = kol[kol["followers_original"]].copy()
    rows["usd_per_follower"] = rows["quote_usd"] / rows["followers_parsed"]
    rows["usd_per_1000_followers"] = rows["usd_per_follower"] * 1000
    total_vnd = int(rows["quote_vnd"].sum())
    total_followers = int(rows["followers_parsed"].sum())
    return rows, {
        "n": len(rows),
        "quote_usd_exact": vnd_to_usd(total_vnd),
        "followers": total_followers,
        "usd_per_follower": vnd_to_usd(total_vnd) / total_followers,
        "usd_per_1000": vnd_to_usd(total_vnd) / total_followers * 1000,
    }


def event_summary(events: pd.DataFrame) -> dict:
    budget_vnd = int(events["budget_vnd"].sum())
    actual_vnd = int(events["actual_vnd"].sum())
    budget_usd_sum = int(events["budget_usd"].sum())  # matches site line items
    actual_usd_sum = int(events["actual_usd"].sum())
    return {
        "events_n": len(events),
        "budget_vnd": budget_vnd,
        "actual_vnd": actual_vnd,
        "budget_usd_sum_line_items": budget_usd_sum,
        "actual_usd_sum_line_items": actual_usd_sum,
        "budget_usd_rounded_total": usd_nearest_dollar(budget_vnd),
        "actual_usd_rounded_total": usd_nearest_dollar(actual_vnd),
        "variance_usd": budget_usd_sum - actual_usd_sum,
        "variance_pct": (budget_usd_sum - actual_usd_sum) / budget_usd_sum * 100,
        "b2c_leads": int(events["b2c_leads"].sum()),
        "b2b_connections": int(events["b2b_connections"].sum()),
        "cost_per_b2c_lead": actual_usd_sum / int(events["b2c_leads"].sum()),
        "cost_per_b2b_connection": actual_usd_sum / int(events["b2b_connections"].sum()),
    }


# ---------------------------------------------------------------------------
# Charts
# ---------------------------------------------------------------------------

def _style_axes(ax, ylabel: str | None = None) -> None:
    ax.set_facecolor(WHITE)
    ax.figure.set_facecolor(CREAM)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color(LINE)
    ax.spines["bottom"].set_color(LINE)
    ax.tick_params(colors=INK)
    ax.yaxis.grid(True, color=LINE, linewidth=0.8)
    ax.set_axisbelow(True)
    if ylabel:
        ax.set_ylabel(ylabel, color=MUTED, fontsize=10)
    ax.xaxis.label.set_color(MUTED)
    ax.yaxis.label.set_color(MUTED)


def _caption(fig, text: str) -> None:
    # Escape $ so matplotlib does not treat captions as mathtext.
    fig.tight_layout(rect=(0.02, 0.12, 0.98, 0.98))
    fig.text(0.5, 0.02, text.replace("$", r"\$"), ha="center", va="bottom", color=MUTED, fontsize=8)


def _save(fig, name: str) -> Path:
    CHART_DIR.mkdir(parents=True, exist_ok=True)
    path = CHART_DIR / name
    fig.savefig(path, dpi=160, bbox_inches="tight", pad_inches=0.25, facecolor=fig.get_facecolor())
    plt.close(fig)
    return path


def _bar_labels(ax, bars, values, decimals: int = 0) -> None:
    for bar, value in zip(bars, values):
        if value == 0:
            continue
        ax.annotate(
            money(value, decimals),
            xy=(bar.get_x() + bar.get_width() / 2, bar.get_height()),
            xytext=(0, 5),
            textcoords="offset points",
            ha="center",
            va="bottom",
            color=SAGE_TEXT,
            fontsize=9,
            fontweight="bold",
        )


def chart_booked_vs_rejected(summary: dict) -> Path:
    fig, ax = plt.subplots(figsize=(7.2, 4.4))
    labels = [
        f"Booked spend\n({summary['confirmed_n']} confirmed)",
        f"Rejected quote value\n({summary['rejected_n']} declined)",
    ]
    values = [summary["booked_usd_headline"], summary["rejected_usd_headline"]]
    bars = ax.bar(labels, values, color=[SAGE_ACCENT, SAGE], width=0.55, edgecolor="none")
    _style_axes(ax, "USD")
    ax.set_title("KOL/KOC booked spend vs rejected quote value", color=INK, loc="left", fontsize=12, pad=12)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _p: money(x)))
    _bar_labels(ax, bars, values)
    ax.set_ylim(0, max(values) * 1.18)
    _caption(
        fig,
        "Headline USD rounded to the nearest $100 after converting VND at 23,400. "
        "Rejected quotes are declined bookings, not spent money.",
    )
    return _save(fig, "01_booked_vs_rejected.png")


def chart_booked_by_vendor(vendor: pd.DataFrame) -> Path:
    fig, ax = plt.subplots(figsize=(7.6, 4.6))
    order = vendor.sort_values("quote_usd_exact", ascending=True)
    ylabels = [
        "Direct\n(not recorded)" if v == "Direct (not recorded)" else v
        for v in order["vendor"]
    ]
    bars = ax.barh(ylabels, order["quote_usd_exact"], color=SAGE_ACCENT, height=0.55, edgecolor="none")
    _style_axes(ax, None)
    ax.tick_params(axis="y", length=0)
    ax.set_xlabel("Booked spend (USD)")
    ax.set_title("Booked spend by vendor", color=INK, loc="left", fontsize=12, pad=12)
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _p: money(x)))
    for bar, usd, share in zip(bars, order["quote_usd_exact"], order["share_pct"]):
        ax.annotate(
            f"{money(usd)}  ({share:.1f}%)",
            xy=(bar.get_width(), bar.get_y() + bar.get_height() / 2),
            xytext=(6, 0),
            textcoords="offset points",
            ha="left",
            va="center",
            color=SAGE_TEXT,
            fontsize=9,
            fontweight="bold",
        )
    ax.set_xlim(0, order["quote_usd_exact"].max() * 1.32)
    _caption(
        fig,
        "Direct (not recorded) is KOL_01: one creator booked directly, vendor not recorded. "
        "That 50,000,000 VND quote is an owner-provided fill (8 Nov 2026), not an original-tracker value.",
    )
    return _save(fig, "02_booked_spend_by_vendor.png")


def chart_platform_status(platform: pd.DataFrame) -> Path:
    fig, ax = plt.subplots(figsize=(7.4, 4.6))
    platforms = ["Tiktok", "Facebook"]
    labels = [PLATFORM_DISPLAY.get(p, p) for p in platforms]
    confirmed = [
        int(platform.loc[(platform["platform"] == p) & (platform["status"] == "Confirmed"), "quote_usd_headline"].sum())
        for p in platforms
    ]
    rejected = [
        int(platform.loc[(platform["platform"] == p) & (platform["status"] == "Reject"), "quote_usd_headline"].sum())
        for p in platforms
    ]
    x = range(len(platforms))
    width = 0.34
    bars_c = ax.bar([i - width / 2 for i in x], confirmed, width, label="Booked (Confirmed)", color=SAGE_ACCENT, edgecolor="none")
    bars_r = ax.bar([i + width / 2 for i in x], rejected, width, label="Rejected quote value", color=SAGE, edgecolor="none")
    _style_axes(ax, "USD")
    ax.set_xticks(list(x), labels)
    ax.set_title("Quote value by platform and booking status", color=INK, loc="left", fontsize=12, pad=12)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _p: money(v)))
    ax.legend(frameon=False, loc="upper left")
    _bar_labels(ax, bars_c, confirmed)
    _bar_labels(ax, bars_r, rejected)
    ax.set_ylim(0, max(confirmed + rejected) * 1.18)
    _caption(
        fig,
        "All 14 confirmed partnerships are on TikTok. Headlines are rounded to the nearest $100. "
        "TikTok booked $5,900; TikTok rejected $1,400; Facebook rejected $6,800.",
    )
    return _save(fig, "03_platform_by_status.png")


def chart_events_budget_actual(events: pd.DataFrame) -> Path:
    fig, ax = plt.subplots(figsize=(7.6, 4.6))
    x = range(len(events))
    width = 0.34
    bars_b = ax.bar([i - width / 2 for i in x], events["budget_usd"], width, label="Budget", color=SAGE, edgecolor="none")
    bars_a = ax.bar([i + width / 2 for i in x], events["actual_usd"], width, label="Actual spend", color=SAGE_ACCENT, edgecolor="none")
    _style_axes(ax, "USD")
    ax.set_xticks(list(x), events["short_name"])
    ax.set_title("Event budget vs actual spend", color=INK, loc="left", fontsize=12, pad=12)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _p: money(v)))
    ax.legend(frameon=False)
    _bar_labels(ax, bars_b, events["budget_usd"])
    _bar_labels(ax, bars_a, events["actual_usd"])
    ax.set_ylim(0, max(events["budget_usd"].max(), events["actual_usd"].max()) * 1.22)
    _caption(
        fig,
        "USD is VND / 23,400, rounded to the nearest dollar, matching the published event page.",
    )
    return _save(fig, "04_events_budget_vs_actual.png")


def chart_event_variance(events: pd.DataFrame) -> Path:
    fig, ax = plt.subplots(figsize=(7.6, 4.6))
    colors = [SAGE_ACCENT] * len(events)
    bars = ax.bar(events["short_name"], events["variance_usd"], color=colors, width=0.5, edgecolor="none")
    _style_axes(ax, "USD under budget")
    ax.set_title("Amount under budget, by event", color=INK, loc="left", fontsize=12, pad=12)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _p: money(v)))
    for bar, usd, pct in zip(bars, events["variance_usd"], events["variance_pct_vnd"]):
        ax.annotate(
            f"{money(usd)}\n({pct_label(pct)} under)",
            xy=(bar.get_x() + bar.get_width() / 2, bar.get_height()),
            xytext=(0, 6),
            textcoords="offset points",
            ha="center",
            va="bottom",
            color=SAGE_TEXT,
            fontsize=9,
            fontweight="bold",
        )
    ax.set_ylim(0, events["variance_usd"].max() * 1.28)
    _caption(
        fig,
        "Percent under budget is computed from source VND (Event 1: 8,000,000 / 50,000,000 = 16%). Dollar variance uses published USD.",
    )
    return _save(fig, "05_event_variance.png")


def chart_cost_per_follower(rows: pd.DataFrame) -> Path:
    fig, ax = plt.subplots(figsize=(7.2, 4.4))
    labels = [f"{i}\n{v}" for i, v in zip(rows["kol_id"], rows["vendor"])]
    values = rows["usd_per_1000_followers"]
    bars = ax.bar(labels, values, color=SAGE_ACCENT, width=0.5, edgecolor="none")
    _style_axes(ax, "USD per 1,000 followers")
    ax.set_title("Cost per 1,000 followers — original tracker counts only (n = 3)", color=INK, loc="left", fontsize=11, pad=12)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _p: money(v, 2)))
    for bar, value in zip(bars, values):
        ax.annotate(
            money(value, 2),
            xy=(bar.get_x() + bar.get_width() / 2, bar.get_height()),
            xytext=(0, 5),
            textcoords="offset points",
            ha="center",
            va="bottom",
            color=SAGE_TEXT,
            fontsize=9,
            fontweight="bold",
        )
    ax.set_ylim(0, max(values) * 1.22)
    _caption(
        fig,
        "The other 19 rows have an owner-provided follower fill of 4,000 and are excluded. These unit costs are not campaign performance.",
    )
    return _save(fig, "06_cost_per_1000_followers_original.png")


def chart_event_unit_costs(summary: dict) -> Path:
    fig, ax = plt.subplots(figsize=(7.2, 4.4))
    labels = [
        f"Cost per B2C lead\n({summary['b2c_leads']} leads)",
        f"Cost per B2B connection\n({summary['b2b_connections']} connections)",
    ]
    values = [summary["cost_per_b2c_lead"], summary["cost_per_b2b_connection"]]
    bars = ax.bar(labels, values, color=[SAGE_ACCENT, SAGE], width=0.5, edgecolor="none")
    _style_axes(ax, "USD")
    ax.set_title("Event unit costs from total actual spend", color=INK, loc="left", fontsize=12, pad=12)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _p: money(v, 2)))
    for bar, value in zip(bars, values):
        ax.annotate(
            money(value, 2),
            xy=(bar.get_x() + bar.get_width() / 2, bar.get_height()),
            xytext=(0, 5),
            textcoords="offset points",
            ha="center",
            va="bottom",
            color=SAGE_TEXT,
            fontsize=9,
            fontweight="bold",
        )
    ax.set_ylim(0, max(values) * 1.22)
    _caption(
        fig,
        f"Both figures use total actual spend {money(summary['actual_usd_sum_line_items'])} "
        "divided by the confirmed totals (230 B2C leads and 150 B2B connections).",
    )
    return _save(fig, "07_event_unit_costs.png")


def chart_event_unit_costs_by_event(events: pd.DataFrame) -> Path:
    fig, ax = plt.subplots(figsize=(7.8, 4.8))
    x = range(len(events))
    width = 0.34
    b2c = events["cost_per_b2c_lead"]
    b2b = events["cost_per_b2b_connection"]
    bars_c = ax.bar([i - width / 2 for i in x], b2c, width, label="Cost per B2C lead", color=SAGE_ACCENT, edgecolor="none")
    bars_b = ax.bar([i + width / 2 for i in x], b2b, width, label="Cost per B2B connection", color=SAGE, edgecolor="none")
    _style_axes(ax, "USD")
    ax.set_xticks(list(x), events["short_name"])
    ax.set_title("Cost per lead and per connection, by event", color=INK, loc="left", fontsize=12, pad=12)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _p: money(v, 2)))
    ax.legend(frameon=False)
    _bar_labels(ax, bars_c, b2c, decimals=2)
    _bar_labels(ax, bars_b, b2b, decimals=2)
    ax.set_ylim(0, max(b2c.max(), b2b.max()) * 1.28)
    _caption(
        fig,
        "Each unit cost is that event's published actual spend divided by its leads or connections from the live events page.",
    )
    return _save(fig, "08_event_unit_costs_by_event.png")


# ---------------------------------------------------------------------------
# Report
# ---------------------------------------------------------------------------

def print_report(
    kol: pd.DataFrame,
    events: pd.DataFrame,
    summary: dict,
    vendor: pd.DataFrame,
    platform: pd.DataFrame,
    content: pd.DataFrame,
    cpf_rows: pd.DataFrame,
    cpf_total: dict,
    ev: dict,
    charts: list[Path],
) -> None:
    print("=" * 72)
    print("MARKETING SPEND ANALYSIS — KEY RESULTS (USD)")
    print("=" * 72)
    print("Conversion: 23,400 VND = 1 USD (rate already used on the portfolio site).")
    print("KOL headlines: rounded to the nearest $100, matching confirmed published figures.")
    print("Event line items: rounded to the nearest $1, matching the live events page.")
    print()

    print("KOL / KOC partnerships")
    print(f"  Partnerships: {summary['partnerships']}  (confirmed {summary['confirmed_n']}, declined {summary['rejected_n']})")
    print(f"  Booked spend: {money(summary['booked_usd_headline'])}  "
          f"(exact {money(summary['booked_usd_exact'], 2)} = 138,300,000 VND / 23,400; "
          f"14 of 14 confirmed quotes)")
    print(f"  Rejected quote value: {money(summary['rejected_usd_headline'])}  "
          f"(exact {money(summary['rejected_usd_exact'], 2)} = 191,500,000 VND / 23,400; "
          f"8 of 8 declined rows)")
    print(f"  Average confirmed quote: {money(summary['avg_confirmed_usd'], 2)}  "
          f"(exact booked USD / 14)")
    print(f"  Average rejected quote: {money(summary['avg_rejected_usd'], 2)}  "
          f"(exact rejected USD / 8)")
    print()

    print("  Booked spend by vendor")
    for _, row in vendor.iterrows():
        print(
            f"    {row['vendor']}: {money(row['quote_usd'])}  "
            f"({int(row['partnerships'])} "
            f"{'partnership' if int(row['partnerships']) == 1 else 'partnerships'}, "
            f"{row['share_pct']:.2f}% of booked spend; "
            f"exact {money(row['quote_usd_exact'], 2)})"
        )
    print(f"    Sum of vendor USD rounded to $1: {money(vendor['quote_usd'].sum())}  "
          f"(exact sum {money(vendor['quote_usd_exact'].sum(), 2)}; headline {money(summary['booked_usd_headline'])})")
    print()

    print("  Quote value by platform x status")
    for _, row in platform.iterrows():
        label = PLATFORM_DISPLAY.get(row["platform"], row["platform"])
        print(
            f"    {label} / {row['status']}: headline {money(row['quote_usd_headline'])}  "
            f"({int(row['partnerships'])} rows; exact {money(row['quote_usd_exact'], 2)}; "
            f"nearest $1 {money(row['quote_usd'])})"
        )
    print()

    print("  Content type")
    for _, row in content.iterrows():
        print(
            f"    {row['content_type']} / {row['status']} "
            f"(source={row['content_type_source']}): {int(row['partnerships'])} rows, {money(row['quote_usd'])}"
        )
    print("    All 22 rows are labeled video. 8 Reject content types are owner-provided fills.")
    print("    No deliverable-count column exists, so cost per deliverable is not computed.")
    print("    No tier column exists, so spend is not grouped by creator tier.")
    print()

    print("  Cost per follower — original tracker counts only")
    for _, row in cpf_rows.iterrows():
        print(
            f"    {row['kol_id']} ({row['vendor']}): quote {money(usd_nearest_dollar(row['quote_vnd']))}, "
            f"{int(row['followers_parsed']):,} followers, "
            f"{money(row['usd_per_1000_followers'], 2)} per 1,000 followers"
        )
    print(
        f"    Spend-weighted (these 3 rows): {money(cpf_total['quote_usd_exact'], 2)} / "
        f"{cpf_total['followers']:,} followers = {money(cpf_total['usd_per_1000'], 2)} per 1,000"
    )
    print("    The other 19 follower counts are a uniform owner-provided fill of 4,000 and are excluded.")
    print()

    print("Events (Classic Fine Foods, 2022)")
    for _, row in events.iterrows():
        print(
            f"  {row['event_id']} {row['event_name']} ({row['event_date']}): "
            f"budget {money(row['budget_usd'])}, actual {money(row['actual_usd'])}, "
            f"{money(row['variance_usd'])} under ({pct_label(row['variance_pct_vnd'])} under from VND); "
            f"{int(row['b2c_leads'])} B2C leads, {int(row['b2b_connections'])} B2B connections"
        )
    print(
        f"  Totals: budget {money(ev['budget_usd_sum_line_items'])}, "
        f"actual {money(ev['actual_usd_sum_line_items'])}, "
        f"{money(ev['variance_usd'])} under ({ev['variance_pct']:.1f}% under)"
    )
    print(
        f"  Note: summing published USD actuals gives {money(ev['actual_usd_sum_line_items'])}; "
        f"rounding the 98,000,000 VND total once gives {money(ev['actual_usd_rounded_total'])}. "
        f"Unit costs use the sum of published line items ({money(ev['actual_usd_sum_line_items'])})."
    )
    print(f"  B2C leads (3-event total): {ev['b2c_leads']}")
    print(f"  B2B connections (3-event total): {ev['b2b_connections']}")
    print(
        f"  Cost per B2C lead: {money(ev['cost_per_b2c_lead'], 2)}  "
        f"({money(ev['actual_usd_sum_line_items'])} / {ev['b2c_leads']})"
    )
    print(
        f"  Cost per B2B connection: {money(ev['cost_per_b2b_connection'], 2)}  "
        f"({money(ev['actual_usd_sum_line_items'])} / {ev['b2b_connections']})"
    )
    print("  Per-event unit costs (published actual USD / leads on the live events page)")
    for _, row in events.iterrows():
        print(
            f"    {row['event_id']}: {int(row['b2c_leads'])} B2C leads, "
            f"{int(row['b2b_connections'])} B2B connections; "
            f"cost per B2C lead {money(row['cost_per_b2c_lead'], 2)} "
            f"({money(row['actual_usd'])} / {int(row['b2c_leads'])}); "
            f"cost per B2B connection {money(row['cost_per_b2b_connection'], 2)} "
            f"({money(row['actual_usd'])} / {int(row['b2b_connections'])})"
        )
    print()

    print("Charts written:")
    for path in charts:
        print(f"  {path}")
    print()
    print("All confirmed-total assertions passed.")



def write_tableau(
    kol: pd.DataFrame,
    events: pd.DataFrame,
    summary: dict,
    vendor: pd.DataFrame,
    platform: pd.DataFrame,
    ev: dict,
) -> list[Path]:
    """Write tidy CSVs for Tableau Public. Notes in TABLEAU_NOTES.md are not overwritten."""
    TABLEAU_DIR.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []

    partnerships = kol.copy()
    partnerships["quote_usd_exact"] = partnerships["quote_vnd"].map(vnd_to_usd)
    partnerships["quote_usd"] = partnerships["quote_vnd"].map(usd_nearest_dollar)
    partnerships["usd_per_1000_followers"] = pd.NA
    original = partnerships["followers_original"]
    partnerships.loc[original, "usd_per_1000_followers"] = (
        partnerships.loc[original, "quote_usd_exact"]
        / partnerships.loc[original, "followers_parsed"]
        * 1000
    )
    cols = [
        "kol_id", "vendor", "platform", "content_type", "status",
        "quote_vnd", "quote_usd", "quote_usd_exact",
        "followers_raw", "followers_parsed", "followers_source",
        "quote_source", "content_type_source", "followers_original",
        "usd_per_1000_followers",
    ]
    path = TABLEAU_DIR / "kol_partnerships.csv"
    partnerships[cols].to_csv(path, index=False)
    written.append(path)

    path = TABLEAU_DIR / "kol_booked_by_vendor.csv"
    vendor.to_csv(path, index=False)
    written.append(path)

    path = TABLEAU_DIR / "kol_platform_status.csv"
    platform.to_csv(path, index=False)
    written.append(path)

    ev_out = events[[
        "event_id", "event_name", "event_date", "venue", "role",
        "budget_vnd", "actual_vnd", "budget_usd", "actual_usd",
        "variance_usd", "variance_pct_vnd", "b2c_leads", "b2b_connections",
        "cost_per_b2c_lead", "cost_per_b2b_connection",
    ]].copy()
    ev_out["cost_per_b2c_lead"] = ev_out["cost_per_b2c_lead"].round(2)
    ev_out["cost_per_b2b_connection"] = ev_out["cost_per_b2b_connection"].round(2)
    path = TABLEAU_DIR / "events.csv"
    ev_out.to_csv(path, index=False)
    written.append(path)

    headlines = pd.DataFrame([
        {"metric": "Partnerships", "value": summary["partnerships"], "unit": "count",
         "note": "14 confirmed, 8 declined"},
        {"metric": "Booked spend", "value": summary["booked_usd_headline"], "unit": "USD",
         "note": "138,300,000 VND / 23,400, rounded to nearest $100; 14 of 14 confirmed quotes"},
        {"metric": "Rejected quote value", "value": summary["rejected_usd_headline"], "unit": "USD",
         "note": "191,500,000 VND / 23,400, rounded to nearest $100; 8 of 8 declined rows"},
        {"metric": "Event budget total", "value": ev["budget_usd_sum_line_items"], "unit": "USD",
         "note": "Sum of published line items"},
        {"metric": "Event actual total", "value": ev["actual_usd_sum_line_items"], "unit": "USD",
         "note": "Sum of published line items"},
        {"metric": "Event variance under budget", "value": ev["variance_usd"], "unit": "USD",
         "note": "$4,701 − $4,189"},
        {"metric": "B2C leads total", "value": ev["b2c_leads"], "unit": "count",
         "note": "100 + 30 + 100"},
        {"metric": "B2B connections total", "value": ev["b2b_connections"], "unit": "count",
         "note": "80 + 20 + 50"},
        {"metric": "Cost per B2C lead (total)", "value": round(ev["cost_per_b2c_lead"], 2), "unit": "USD",
         "note": "$4,189 / 230"},
        {"metric": "Cost per B2B connection (total)", "value": round(ev["cost_per_b2b_connection"], 2), "unit": "USD",
         "note": "$4,189 / 150"},
    ])
    # Write whole numbers without a trailing .0 (mixed int/float would become float).
    def _metric_value(v):
        fv = float(v)
        return str(int(fv)) if fv.is_integer() else f"{fv:.2f}"
    headlines["value"] = headlines["value"].map(_metric_value)
    path = TABLEAU_DIR / "headline_metrics.csv"
    headlines.to_csv(path, index=False)
    written.append(path)
    return written


def main() -> None:
    kol = load_kol()
    events = load_events()
    assert_confirmed_totals(kol, events)

    summary = kol_summary(kol)
    vendor = booked_by_vendor(kol)
    platform = spend_by_platform_status(kol)
    content = spend_by_content_type(kol)
    cpf_rows, cpf_total = cost_per_follower_original(kol)
    ev = event_summary(events)

    charts = [
        chart_booked_vs_rejected(summary),
        chart_booked_by_vendor(vendor),
        chart_platform_status(platform),
        chart_events_budget_actual(events),
        chart_event_variance(events),
        chart_cost_per_follower(cpf_rows),
        chart_event_unit_costs(ev),
        chart_event_unit_costs_by_event(events),
    ]
    tableau_files = write_tableau(kol, events, summary, vendor, platform, ev)
    print_report(kol, events, summary, vendor, platform, content, cpf_rows, cpf_total, ev, charts)
    print("Tableau CSVs written:")
    for path in tableau_files:
        print(f"  {path}")


if __name__ == "__main__":
    main()
