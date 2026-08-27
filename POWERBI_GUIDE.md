# Power BI build guide — Revenue & Profitability Dashboard

This guide rebuilds the dashboard in **Power BI Desktop** and shows the **complete path**:
public-API integration → data model (star schema) → DAX measures → dashboard.

Estimated time: ~1–2 hours. You'll produce `revenue-bi-dashboard.pbix`.

---

## 1. Load the sales data

1. Open Power BI Desktop → **Get Data → Text/CSV** → select `data/sales.csv` → **Transform Data**.
2. In Power Query, confirm column types (dates as Date, revenue/cost/profit as Decimal).
3. **Close & Apply**.

## 2. Public-API integration (the highlight) — USD/BRL from the Banco Central do Brasil

This is done **natively in Power BI** with the Web connector — no key, no Python needed.

1. **Get Data → Web**.
2. Paste this public API URL (BCB SGS, series 1 = USD/BRL sell rate):
   ```
   https://api.bcb.gov.br/dados/serie/bcdata.sgs.1/dados?formato=json&dataInicial=01/01/2024&dataFinal=31/12/2025
   ```
3. Power BI detects JSON → **To Table** → expand the two columns (`data`, `valor`).
4. In Power Query:
   - Rename `data → Date`, `valor → USD_BRL`.
   - Change `Date` type to **Date** (locale: Portuguese (Brazil) so `dd/mm/yyyy` parses).
   - Change `USD_BRL` type to **Decimal Number**.
5. **Close & Apply**. You now have a live `USD_BRL` table that refreshes from the API.

> Talking point for interviews: this demonstrates consuming a REST/JSON public API directly
> in Power BI via the Web connector and shaping it in Power Query (M) — the same result the
> included `fetch_public_api.py` produces in Python.

## 3. Build the date dimension (star schema)

1. **Modeling → New Table**:
   ```DAX
   Calendar =
   ADDCOLUMNS (
       CALENDAR ( DATE ( 2024, 1, 1 ), DATE ( 2025, 12, 31 ) ),
       "Year", YEAR ( [Date] ),
       "Month", MONTH ( [Date] ),
       "MonthName", FORMAT ( [Date], "MMM" ),
       "Quarter", "Q" & FORMAT ( [Date], "Q" ),
       "YearMonth", FORMAT ( [Date], "YYYY-MM" )
   )
   ```
2. Sort `MonthName` by `Month` (Column Tools → Sort by Column).
3. **Mark as Date Table** (Table Tools → Mark as date table → `Date`).

## 4. Model relationships

- `Calendar[Date]` → `sales[order_date]`  (one-to-many, single direction)
- `Calendar[Date]` → `USD_BRL[Date]`      (one-to-many, single direction)

Keep the schema as a **star**: `Calendar` (dimension) filters both fact/support tables.
(Optional: split a `Product` dimension from `sales` for a cleaner model.)

## 5. Add the DAX measures

Create a measures table (**Enter Data** → empty table named `_Measures`) and add every
measure from [`dax_measures.md`](dax_measures.md).

## 6. Build the report page

Recreate the layout in `figures/revenue_dashboard.png`:

- **KPI cards** (top row): Total Revenue, Gross Margin %, Revenue YoY %, Avg Order Value.
- **Line chart**: `Calendar[MonthName]` axis, `[Total Revenue]` split by `Calendar[Year]` (2024 vs 2025).
- **Bar chart**: Revenue by `region`.
- **Column chart**: Revenue by `category`.
- **Column chart**: `[Gross Margin %]` by `segment`.
- **Slicers**: `region`, `segment`, `Calendar[Year]`.

Design tips (UX/DataViz): one accent color, generous white space, titles that state the takeaway,
consistent number formats (R$ M, %), and remove chart junk (gridlines light, no 3D).

## 7. Publish to the Power BI Service (optional but recommended)

1. **Home → Publish** → choose a workspace.
2. Set up **scheduled refresh** so the USD/BRL API data stays current.
3. Copy the report link into your README / portfolio.

---

**Deliverable:** commit `revenue-bi-dashboard.pbix` + a screenshot (`figures/revenue_dashboard.png`)
to the repo so recruiters see the result without opening Power BI.
