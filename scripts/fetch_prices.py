"""Download the German day-ahead electricity price from SMARD.de, 2019 to today.

    python scripts/fetch_prices.py
"""
from concurrent.futures import ThreadPoolExecutor

import pandas as pd
import requests

BASE = "https://www.smard.de/app/chart_data/4169/DE-LU/"  # day-ahead price, Germany/Luxembourg
OUT = "data/day_ahead_prices.csv"


def check(df):
    """Refuse gaps and anything outside the auction's limits (-500 to 4,000 EUR/MWh)."""
    if not df.price_eur_mwh.between(-500, 4000).all():
        raise ValueError("Not a day-ahead price series")
    if not (df.hour_utc.diff().dropna() == pd.Timedelta(hours=1)).all():
        raise ValueError("Hours are missing or repeated")


def main():
    index = requests.get(BASE + "index_hour.json", timeout=30)
    index.raise_for_status()

    def week(start):
        reply = requests.get(f"{BASE}4169_DE-LU_hour_{start}.json", timeout=30)
        reply.raise_for_status()
        return reply.json()["series"]

    with ThreadPoolExecutor(4) as pool:
        rows = [r for rows in pool.map(week, index.json()["timestamps"]) for r in rows if r[1] is not None]
    df = pd.DataFrame(rows, columns=["ms", "price_eur_mwh"]).drop_duplicates("ms")
    df["hour_utc"] = pd.to_datetime(df.pop("ms"), unit="ms", utc=True)
    df = df[df.hour_utc >= pd.Timestamp("2019-01-01", tz="Europe/Berlin")].sort_values("hour_utc")
    check(df)
    df["hour_utc"] = df.hour_utc.dt.strftime("%Y-%m-%dT%H:%MZ")
    df[["hour_utc", "price_eur_mwh"]].to_csv(OUT, index=False)
    print(f"Saved {len(df)} hours, {df.hour_utc.iloc[0]} to {df.hour_utc.iloc[-1]}")


if __name__ == "__main__":
    main()
