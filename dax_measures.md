# DAX measures — ready to paste

Create each measure in the `_Measures` table (Power BI Desktop → New Measure).
Format revenue as `R$ #,0,,"M"` or currency, and margin/growth as `0.0%`.

## Core

```DAX
Total Revenue = SUM ( sales[revenue] )
```
```DAX
Total Cost = SUM ( sales[cost] )
```
```DAX
Total Profit = SUM ( sales[profit] )
```
```DAX
Gross Margin % = DIVIDE ( [Total Profit], [Total Revenue] )
```
```DAX
Total Orders = DISTINCTCOUNT ( sales[order_id] )
```
```DAX
Avg Order Value = DIVIDE ( [Total Revenue], [Total Orders] )
```

## Time intelligence (needs the marked Calendar table)

```DAX
Revenue PY =
CALCULATE ( [Total Revenue], SAMEPERIODLASTYEAR ( 'Calendar'[Date] ) )
```
```DAX
Revenue YoY % =
VAR py = [Revenue PY]
RETURN DIVIDE ( [Total Revenue] - py, py )
```
```DAX
Revenue YTD =
TOTALYTD ( [Total Revenue], 'Calendar'[Date] )
```
```DAX
Revenue PM =
CALCULATE ( [Total Revenue], DATEADD ( 'Calendar'[Date], -1, MONTH ) )
```
```DAX
Revenue MoM % =
VAR pm = [Revenue PM]
RETURN DIVIDE ( [Total Revenue] - pm, pm )
```

## Ties the public API into the model (USD/BRL from BCB)

```DAX
-- average USD/BRL rate in the current filter context
Avg USD/BRL = AVERAGE ( USD_BRL[USD_BRL] )
```
```DAX
-- revenue converted to USD using the period's average rate
Total Revenue (USD) = DIVIDE ( [Total Revenue], [Avg USD/BRL] )
```

## Handy extras

```DAX
-- % of total revenue, ignoring the row's own filter (great for share bars)
Revenue % of Total =
DIVIDE ( [Total Revenue], CALCULATE ( [Total Revenue], REMOVEFILTERS () ) )
```
```DAX
Running Total Revenue =
CALCULATE (
    [Total Revenue],
    FILTER ( ALLSELECTED ( 'Calendar'[Date] ), 'Calendar'[Date] <= MAX ( 'Calendar'[Date] ) )
)
```
