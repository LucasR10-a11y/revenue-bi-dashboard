# Revenue & Profitability BI Dashboard

A management dashboard that turns B2B sales data into the revenue, margin, and growth
metrics leadership uses to plan — built end to end: **public-API integration → data model
(star schema) → DAX → dashboard.**

> **Note.** Data is **100% synthetic and reproducible** (`generate_data.py`, fixed seed).
> The market indicator (USD/BRL) comes from a **real public API** (Banco Central do Brasil).

![Dashboard](figures/revenue_dashboard.png)

---

## TL;DR

| | |
|---|---|
| **Scope** | 6,500+ orders · FY2024–FY2025 · R$ 48.8M revenue |
| **Headline** | **+18.5% YoY** revenue growth · **59.7%** gross margin |
| **The path** | Public API (BCB) → star-schema model → DAX time intelligence → dashboard |
| **Stack** | Power BI (DAX, Power Query) · SQL/Python for prep · public REST API |

## The question

A revenue-focused business needs a single, reliable view of **how revenue and margin are
trending, where they come from (region, category, segment), and how the current year compares
to last** — refreshed automatically, not rebuilt by hand each month.

## The data

Synthetic but realistic: two years of B2B orders across five product categories, four regions,
and three customer segments, with YoY growth and quarterly seasonality baked in. Enriched with a
**live USD/BRL series** pulled from the Banco Central do Brasil open API.

## The complete path

1. **Public-API integration** — USD/BRL is consumed **natively in Power BI** via the Web
   connector (JSON → Power Query), mirrored in code by [`fetch_public_api.py`](fetch_public_api.py).
2. **Data model** — a **star schema**: a marked `Calendar` dimension filters the `sales` fact and
   the `USD_BRL` support table (see [`POWERBI_GUIDE.md`](POWERBI_GUIDE.md)).
3. **DAX** — time intelligence (YoY, YTD, MoM), margin, AOV, and USD conversion
   (see [`dax_measures.md`](dax_measures.md)).
4. **Dashboard** — KPI cards + trend + region/category/segment breakdowns, designed for clarity
   (one accent color, takeaway titles, consistent formats).

## Recommended actions (example insights)

- Growth is **seasonal and Q4-heavy** — plan capacity and campaigns around the H2 ramp.
- **North America** drives ~43% of revenue; APAC is the smallest — a coverage/expansion question.
- **Professional Services** leads revenue but carries the **lowest margin** — a pricing/mix lever.

---

## How to build it

```bash
pip install -r requirements.txt
python generate_data.py       # -> data/sales.csv
python fetch_public_api.py    # -> data/usd_brl.csv (needs internet)
python build_dashboard.py     # -> figures/revenue_dashboard.png (preview)
```
Then follow [`POWERBI_GUIDE.md`](POWERBI_GUIDE.md) to build `revenue-bi-dashboard.pbix` in Power BI Desktop.

## Repo structure

```
revenue-bi-dashboard/
├── POWERBI_GUIDE.md      # step-by-step Power BI build (incl. public-API Web connector)
├── dax_measures.md       # all DAX measures, ready to paste
├── generate_data.py      # reproducible synthetic sales data
├── fetch_public_api.py   # pulls USD/BRL from the BCB public API
├── build_dashboard.py    # renders the dashboard preview image
├── data/ · figures/ · requirements.txt
```

## Stack

`Power BI` · `DAX` · `Power Query (M)` · `Python (pandas, matplotlib)` · `public REST API`

---

*Built by Lucas Resende — BI & Data Analyst in financial services.*
