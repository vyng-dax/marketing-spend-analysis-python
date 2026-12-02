# Marketing spend analysis: KOL/KOC partnerships and event budgets

An anonymized cost audit of 22 KOL/KOC partnership quotes for Brand V, a skincare brand, and booth budgets for three Classic Fine Foods events in 2022. All figures are in USD. This is a cost audit, not an ROI study.

**Headline result:** $5,900 in booked KOL spend (all on TikTok) versus $8,200 in rejected quotes. Classic Fine Foods spent $4,189 of a $4,701 budget, 10.9% under.

The Python analysis, interactive dashboard, Tableau-ready tables, and case study all use the same confirmed figures.

## Key findings

- Booked KOL spend was **$5,900** (14 of 14 confirmed quotes). Rejected quote value was **$8,200** (8 of 8 declined rows).
- The average confirmed quote was **$422.16**; the average rejected quote was **$1,022.97**, or 2.4 times the accepted price.
- All booked spend went to TikTok. All four Facebook partnerships were rejected. On the platform chart, those headlines are TikTok booked **$5,900**, TikTok rejected **$1,400**, and Facebook rejected **$6,800**.
- The largest booked amount was **$2,137** for one creator booked directly (vendor not recorded; KOL_01), then Agency B at $1,402, Agency A at $1,346, and Freelance at $1,026.
- The three Classic Fine Foods events totaled **$4,701** in budget and **$4,189** in actual spend, **$512 (10.9%)** under budget.
- Overall cost was **$18.21** per B2C lead and **$27.93** per B2B connection. Event 3 had the lowest cost per B2C lead (**$11.97**) on the same $1,197 spend as Event 2 (**$39.90**).

KOL/KOC spend tab (above-the-fold preview). Full desktop and mobile screenshots are in [`dashboard/screens/`](dashboard/screens/).

![KOL/KOC spend dashboard preview](dashboard/screens/preview-kol.svg)

Events tab (above-the-fold preview):

![Events dashboard preview](dashboard/screens/preview-events.svg)

The written case study is in [CASE_STUDY.md](CASE_STUDY.md). Resume-style bullets are in [RESUME_BULLETS.md](RESUME_BULLETS.md).

## How to run

From this folder:

```bash
python3 -m venv venv
./venv/bin/pip install -r requirements.txt
./venv/bin/python analysis.py
./venv/bin/jupyter nbconvert --to notebook --execute analysis.ipynb --inplace
```

`analysis.py` is the source of truth. It checks confirmed totals, prints the report, writes the charts in `charts/`, and refreshes the tidy CSVs in `tableau/`. The notebook imports the same functions and links to those chart files (it does not re-embed the images).

Images in this repository (`charts/` and `dashboard/screens/`) are committed as `.svg` files that wrap a compressed WebP, so they render on GitHub and stay small. Running `analysis.py` writes fresh `.png` versions of the charts into `charts/`; those are git-ignored.

To view the dashboard locally:

```bash
python3 -m http.server 8000 --directory dashboard
```

Then open `http://127.0.0.1:8000`. The page reads `data.js` and draws its charts as inline SVG with no JavaScript libraries. It loads DM Sans and Playfair Display from Google Fonts and falls back to system fonts when offline.

`pandas` and `matplotlib` are enough to run `analysis.py`. The remaining packages in `requirements.txt` are for the notebook.

## Folder map

```
README.md                 This file
CASE_STUDY.md             English case study
RESUME_BULLETS.md         Resume bullets for this project
analysis.py               Analysis, assertions, charts, and Tableau CSV export
analysis.ipynb            Executed notebook using the same functions
requirements.txt          Pinned Python dependencies
data/                     Source CSVs used by the analysis
  kol_partnerships.csv
  events.csv
charts/                   Figures from analysis.py (committed as SVG-wrapped WebP)
dashboard/                Interactive single-page dashboard
  index.html
  data.js
  screens/                Desktop (1440) and mobile (390) screenshots, plus README previews (SVG-wrapped WebP)
tableau/                  Tidy CSVs and Tableau Public build notes
  TABLEAU_NOTES.md
```

## Data notes

**Anonymization.** Creator names, handles, and profile URLs are omitted. The skincare brand is shown as Brand V. Classic Fine Foods is named as it appears on the published events page. KOL_01 had no vendor recorded in the source tracker (a direct booking). In this package that row is labeled **Direct (not recorded)** in charts, tables, and tidy CSVs. The quote amount is unchanged.

**Currency.** Source money is Vietnamese dong. Outputs are USD only, converted at **23,400 VND = 1 USD**.

**Rounding.**

- KOL headline totals, including the unfiltered platform bars, are rounded to the nearest $100: booked spend $5,900 (138,300,000 VND) and rejected quote value $8,200 (191,500,000 VND), split as TikTok rejected $1,400 and Facebook rejected $6,800.
- Event line items are rounded to the nearest $1, matching the published events page. Combined actual spend is $4,189, the sum of the published line items (rounding the combined 98,000,000 VND once would be $4,188; unit costs use $4,189).

**Leads.** Confirmed 3-event totals are 230 B2C leads and 150 B2B connections. Per-event figures from the published events page: Event 1, 100 B2C and 80 B2B; Event 2, 30 B2C and 20 B2B; Event 3, 100 B2C and 50 B2B. Cost per lead is published actual spend divided by leads.

**Owner-provided fills.** Some KOL quotes, content types, and follower counts were filled by the owner on 8 November 2026 and are labeled as such. 19 of 22 follower counts are a uniform fill of 4,000 and are not used in cost-per-follower figures.

**What this audit does not claim.** The KOL table has no engagement, sales, or conversion fields, so ROI and CAC are not computed. There is no creator-tier or deliverable-count column. Rejected quotes are declined bookings, not money that was spent.
