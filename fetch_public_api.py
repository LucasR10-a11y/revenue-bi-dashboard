"""
Pull a real public API (no key) to enrich the model with a market indicator.

Uses the Banco Central do Brasil (BCB) SGS open API — series 1 = USD/BRL (PTAX sell).
Docs: https://dadosabertos.bcb.gov.br/  |  No API key required.

Run locally (needs internet):  python fetch_public_api.py
Output: data/usd_brl.csv  (date, usd_brl)  — used as a supporting table in Power BI.

NOTE: In the Power BI project itself, this same API is consumed natively via the
Web connector (see POWERBI_GUIDE.md) — this script just mirrors that path in Python.
"""
from __future__ import annotations
import io
import pandas as pd
import requests

# series 1 = Dólar (venda) ; date range matches the sales data
URL = ("https://api.bcb.gov.br/dados/serie/bcdata.sgs.1/dados"
       "?formato=json&dataInicial=01/01/2024&dataFinal=31/12/2025")


def main() -> None:
    resp = requests.get(URL, timeout=30)
    resp.raise_for_status()
    df = pd.DataFrame(resp.json())
    df["data"] = pd.to_datetime(df["data"], format="%d/%m/%Y")
    df["valor"] = pd.to_numeric(df["valor"])
    df = df.rename(columns={"data": "date", "valor": "usd_brl"}).sort_values("date")
    df.to_csv("data/usd_brl.csv", index=False)
    print(f"saved data/usd_brl.csv ({len(df)} rows, "
          f"{df['date'].min().date()} -> {df['date'].max().date()})")


if __name__ == "__main__":
    main()
