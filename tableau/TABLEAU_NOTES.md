# Tableau build notes

Currency in every sheet is already prepared in USD. Source money was Vietnamese dong, converted at **23,400 VND = 1 USD** (the rate used on the portfolio site).

- KOL headline totals (booked spend $5,900 and rejected quote value $8,200) are rounded to the nearest $100. Use the `headline_metrics.csv` values for those two KPI cards, not a fresh SUM of `quote_usd` (which sums to $5,911 at nearest-dollar rounding).
- Platform totals on the unfiltered platform chart also use nearest-$100 headlines so they match those cards: TikTok booked $5,900, TikTok rejected $1,400, and Facebook rejected $6,800 (the two rejected bars sum to $8,200). These values are in `quote_usd_headline` on `kol_platform_status.csv`. `quote_usd` on that file is the nearest-dollar figure ($5,910 / $1,432 / $6,752) and should not be used for the unfiltered platform bars.
- The source platform value is `Tiktok`; display it as TikTok.
- Event line items in `events.csv` (`budget_usd`, `actual_usd`) are rounded to the nearest $1 and match the live events page. For total event actual, use SUM(`actual_usd`) = $4,189. Do not re-round the 98,000,000 VND total (that would be $4,188).
- Brand and creator names are already anonymized. Do not add real names.

## Files

| File | Grain | Use |
| --- | --- | --- |
| `kol_partnerships.csv` | One row per partnership (`kol_id`) | KOL dashboard, filters, tables, cost per 1,000 followers |
| `kol_booked_by_vendor.csv` | One row per vendor | Booked spend by vendor |
| `kol_platform_status.csv` | One row per platform × status | Quote value by platform and status |
| `events.csv` | One row per event | Events dashboard, unit costs |
| `headline_metrics.csv` | One row per published headline | KPI cards that must match confirmed figures |

`quote_usd` on the partnership file is VND / 23,400 rounded to the nearest dollar. `quote_usd_exact` is the unrounded conversion. `usd_per_1000_followers` is filled only for the three original-tracker follower counts (KOL_02, KOL_03, KOL_04); the other 19 rows are null because those follower counts are a uniform owner-provided fill of 4,000.

## Data source

Connect Tableau to this folder. Set all `*_usd` and unit-cost fields to Number (decimal or whole, as below) and default format Currency (USD).

Suggested default formats:

- `quote_usd`, `budget_usd`, `actual_usd`, `variance_usd`: Currency, 0 decimals
- `quote_usd_exact`, `cost_per_b2c_lead`, `cost_per_b2b_connection`, `usd_per_1000_followers`: Currency, 2 decimals
- `variance_pct_vnd`: Percentage, 1 decimal (values are already 0–100, so use a custom format `0.0"%"` or divide by 100 first)

## Workbook structure

Create two dashboards, one per tab of the HTML dashboard.

### Dashboard 1 — KOL/KOC spend

**Filters** (apply to every KOL sheet on this dashboard):

- `status` (Confirmed / Reject), single-select with All
- `platform` (Tiktok / Facebook; display Tiktok as TikTok), single-select with All

**KPI cards** (use `headline_metrics.csv` when no filter is applied; when a filter is on, compute from `kol_partnerships.csv`):

- Partnerships: COUNTD(`kol_id`)
- Booked spend: if unfiltered, $5,900; otherwise SUM(`quote_vnd`) for Confirmed rows / 23,400, rounded to the nearest $100
- Rejected quote value: if unfiltered, $8,200; otherwise SUM(`quote_vnd`) for Reject rows / 23,400, rounded to the nearest $100
- Average quote: SUM(`quote_usd_exact`) / COUNTD(`kol_id`) for the filtered set, 2 decimals

**Sheets / charts:**

1. **Booked vs rejected** — bar chart. Two categories: Booked spend and Rejected quote value. Unfiltered labels are $5,900 and $8,200. Caption: rejected quotes are declined bookings, not spent money.
2. **Booked spend by vendor** — horizontal bars. SUM(`quote_usd_exact`) for Confirmed rows, or use `kol_booked_by_vendor.csv`. Show USD and share of booked spend. Annotate that Direct (not recorded) is KOL_01 (one creator booked directly, vendor not recorded) and that this quote is an owner-provided fill (8 Nov 2026).
3. **Quote value by platform and status** — grouped bar. Columns: TikTok, Facebook. Series: Confirmed, Reject. For the unfiltered view, label the bars with `quote_usd_headline` ($5,900 / $1,400 / $6,800). Caption: headlines are rounded to the nearest $100. All 14 confirmed partnerships are on TikTok.
4. **Cost per 1,000 followers** — bar chart of `usd_per_1000_followers` for `followers_original` = True only (n = 3). Title must say original tracker counts only. Do not include the 4,000 fills.
5. **Partnership table** — `kol_id`, vendor, platform, content type, status, quote (USD). Sort by `kol_id`.

Palette: sage `#5a7556` and `#9aaf96` on a cream `#f7f5ef` background. No pink. No asterisk or sparkle shapes in titles.

### Dashboard 2 — Events

**Filter:**

- Event selector: All, or one of the three `event_id` / `event_name` values. When one event is selected, KPI cards and charts should show that event only.

**KPI cards:**

- Budget: SUM(`budget_usd`) — $4,701 for All
- Actual spend: SUM(`actual_usd`) — $4,189 for All
- Under budget: SUM(`variance_usd`) — $512 for All
- B2C leads: SUM(`b2c_leads`) — 230 for All
- B2B connections: SUM(`b2b_connections`) — 150 for All
- Cost per B2C lead: SUM(`actual_usd`) / SUM(`b2c_leads`) — $18.21 for All
- Cost per B2B connection: SUM(`actual_usd`) / SUM(`b2b_connections`) — $27.93 for All

When one event is selected, do not use the total unit costs. Use that row’s `cost_per_b2c_lead` and `cost_per_b2b_connection` (or actual / leads on that row):

- Event 1: $1,795 / 100 = $17.95 per B2C lead; $1,795 / 80 = $22.44 per B2B connection
- Event 2: $1,197 / 30 = $39.90 per B2C lead; $1,197 / 20 = $59.85 per B2B connection
- Event 3: $1,197 / 100 = $11.97 per B2C lead; $1,197 / 50 = $23.94 per B2B connection

**Sheets / charts:**

1. **Budget vs actual** — grouped bar by event.
2. **Amount under budget** — bar by event. Label the dollar variance and the percent under budget from `variance_pct_vnd` (Event 1 is 16%; Events 2 and 3 are 6.7%).
3. **Cost per lead and per connection, by event** — grouped bar: cost per B2C lead and cost per B2B connection.
4. **Event table** — event name, date, budget, actual, variance, B2C leads, B2B connections, both unit costs.

## Calculated fields worth adding

```
// Booked VND (Confirmed only)
IF [status] = "Confirmed" THEN [quote_vnd] END

// Rejected VND (Reject only)
IF [status] = "Reject" THEN [quote_vnd] END

// USD exact
[quote_vnd] / 23400

// Headline booked (use only when the view is unfiltered)
5900

// Headline rejected
8200
```

## What not to chart

- Do not invent a creator-tier breakdown (no tier column).
- Do not compute cost per deliverable (no deliverable-count column).
- Do not compute ROI, CAC, or revenue impact (no results fields).
- Do not treat the owner-provided follower fill of 4,000 as measured reach.
- Do not show View A (88.3M VND booked) as the confirmed headline. Confirmed headlines are View B after owner-provided fills.
