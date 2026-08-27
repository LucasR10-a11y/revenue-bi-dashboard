"""
Generate a synthetic B2B revenue & profitability dataset for a BI dashboard.

100% fictional, reproducible from a fixed seed. Models two years of orders with
YoY growth, quarterly seasonality, regional mix, and category-level margins so a
Power BI model (time intelligence, margin analysis, segmentation) has real signal.

Output: data/sales.csv  (one row per order line)
"""
from __future__ import annotations

import numpy as np
import pandas as pd

SEED = 7
rng = np.random.default_rng(SEED)

START = pd.Timestamp("2024-01-01")
END = pd.Timestamp("2025-12-31")

REGIONS = ["North America", "LATAM", "Europe", "APAC"]
REGION_W = [0.42, 0.20, 0.26, 0.12]

SEGMENTS = ["Enterprise", "Mid-Market", "SMB"]
SEGMENT_W = [0.30, 0.40, 0.30]

CHANNELS = ["Direct", "Partner", "Online"]
CHANNEL_W = [0.45, 0.32, 0.23]

# category -> (avg unit price, gross margin %)
CATALOG = {
    "Software Licenses":     (2400, 0.82),
    "Cloud Services":        (1800, 0.64),
    "Professional Services": (3200, 0.38),
    "Support & Maintenance": (1200, 0.71),
    "Training":              (900,  0.55),
}
PRODUCTS = {
    "Software Licenses":     ["Analytics Suite", "Core Platform", "Security Add-on"],
    "Cloud Services":        ["Compute Plan", "Storage Plan", "Data Pipeline"],
    "Professional Services": ["Implementation", "Custom Dev", "Migration"],
    "Support & Maintenance": ["Standard SLA", "Premium SLA"],
    "Training":              ["Onboarding", "Certification"],
}


def seasonality(ts: pd.Timestamp) -> float:
    # Q4 heavy, small Q1 dip; mild growth into year-end
    month_factor = {1: .82, 2: .86, 3: .95, 4: 1.0, 5: 1.03, 6: 1.05,
                    7: .98, 8: .97, 9: 1.08, 10: 1.12, 11: 1.18, 12: 1.25}[ts.month]
    weekday_factor = 0.6 if ts.weekday() >= 5 else 1.0   # fewer B2B orders on weekends
    yoy = 1.18 if ts.year == 2025 else 1.0               # ~18% YoY growth
    return month_factor * weekday_factor * yoy


def main() -> None:
    days = pd.date_range(START, END, freq="D")
    rows = []
    order_id = 100000
    for d in days:
        base = 9 * seasonality(d)
        n_orders = rng.poisson(max(base, 0.5))
        for _ in range(n_orders):
            category = rng.choice(list(CATALOG))
            product = rng.choice(PRODUCTS[category])
            region = rng.choice(REGIONS, p=REGION_W)
            segment = rng.choice(SEGMENTS, p=SEGMENT_W)
            channel = rng.choice(CHANNELS, p=CHANNEL_W)

            avg_price, margin = CATALOG[category]
            seg_mult = {"Enterprise": 1.8, "Mid-Market": 1.0, "SMB": 0.55}[segment]
            unit_price = round(avg_price * seg_mult * rng.uniform(0.85, 1.2), 2)
            unit_cost = round(unit_price * (1 - margin) * rng.uniform(0.9, 1.1), 2)
            units = int(np.clip(rng.poisson(3 if segment == "Enterprise" else 2) + 1, 1, 20))

            revenue = round(unit_price * units, 2)
            cost = round(unit_cost * units, 2)
            rows.append((order_id, d.date(), region, category, product, segment,
                         channel, units, unit_price, unit_cost, revenue, cost,
                         round(revenue - cost, 2)))
            order_id += 1

    df = pd.DataFrame(rows, columns=[
        "order_id", "order_date", "region", "category", "product", "segment",
        "channel", "units", "unit_price", "unit_cost", "revenue", "cost", "profit"])

    # validation
    assert df["order_id"].is_unique
    assert (df["revenue"] >= df["cost"]).mean() > 0.98
    assert df.isna().sum().sum() == 0

    df.to_csv("data/sales.csv", index=False)
    print(f"rows: {len(df):,}")
    print(f"date range: {df['order_date'].min()} -> {df['order_date'].max()}")
    print(f"total revenue: R$ {df['revenue'].sum()/1e6:,.1f}M | "
          f"gross margin: {df['profit'].sum()/df['revenue'].sum():.1%}")
    print("saved -> data/sales.csv")


if __name__ == "__main__":
    main()
