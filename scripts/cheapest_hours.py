"""What does it cost to run flexible equipment at night, at midday, or in tomorrow's cheapest hours?

A job needs LENGTH hours in a row, once a day. Tomorrow's prices are published around 13:00 today,
so the cheapest block is known before it starts. The midday rule never looks ahead either: its start
hour is the one that was cheapest on average over the previous calendar year.

    python scripts/cheapest_hours.py
"""
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "day_ahead_prices.csv"
REPORT = ROOT / "reports" / "cheapest_hours.md"
NUMBERS = ROOT / "reports" / "cheapest_hours.json"
LENGTH = 4                    # hours in a row
LENGTHS = (2, 4, 6, 8)
NIGHT, MORNING = 0, 8         # start hours of the two habits
YEAR_END = "2026-12-17"       # last full day in the data
NAMES = {"night": "Every night, 00:00", "morning": "Every morning, 08:00",
         "rule": "Last year's cheapest hours", "cheapest": "Tomorrow's cheapest hours"}


def load():
    df = pd.read_csv(DATA)
    time = pd.to_datetime(df.hour_utc, utc=True).dt.tz_convert("Europe/Berlin")
    return pd.DataFrame({"day": time.dt.date, "hour": time.dt.hour, "price": df.price_eur_mwh})


def day_blocks(prices, length):
    """Average price of every block of `length` hours in a row, by day and start hour."""
    rows = []
    for day, g in prices.groupby("day"):
        p, h = g.price.to_numpy(), g.hour.to_numpy()
        seen = set()
        for i in range(len(p) - length + 1):
            if h[i] not in seen:  # the repeated hour in October counts once
                seen.add(h[i])
                rows.append((day, h[i], p[i:i + length].mean()))
    out = pd.DataFrame(rows, columns=["day", "start", "price"]).pivot(index="day", columns="start", values="price")
    out.index = pd.to_datetime(out.index)
    return out


def compare(blocks):
    """One row per day with the price paid under each way of choosing the hours."""
    best_start = blocks.groupby(blocks.index.year).mean().idxmin(axis=1)
    rule = {year: best_start.get(year - 1) for year in blocks.index.year.unique()}
    out = pd.DataFrame({"night": blocks[NIGHT], "morning": blocks[MORNING],
                        "cheapest": blocks.min(axis=1), "cheapest_start": blocks.idxmin(axis=1)})
    out["rule"] = [blocks.at[d, rule[d.year]] if rule[d.year] is not None else None for d in blocks.index]
    return out, rule


def summary(days, length):
    """Average price per MWh, yearly cost for 1 MW, and how much of the saving the simple rule gets."""
    price = days[list(NAMES)].mean()
    saved = (price.night - price) * length * 365
    return {"days": len(days), "price": price.round(2).to_dict(),
            "cost": (price * length * 365).round().astype(int).to_dict(), "saved": saved.round().astype(int).to_dict(),
            "cut": round(1 - price.cheapest / price.night, 4),
            "rule_share": round((price.night - price.rule) / (price.night - price.cheapest), 4)}


def analyse():
    prices = load()
    end = pd.Timestamp(YEAR_END)
    start = end - pd.Timedelta(days=364)
    by_length = {}
    for length in LENGTHS:
        days, rule = compare(day_blocks(prices, length))
        last = days.loc[start:end]
        by_length[str(length)] = summary(last, length)
        if length == LENGTH:
            years = {str(y): summary(g, length) for y, g in days.loc[:end].groupby(days.loc[:end].index.year) if y > 2019}
            weekdays = summary(last[last.index.dayofweek < 5], length)
            starts = last.cheapest_start.value_counts(normalize=True)
            rules = {str(y): int(s) for y, s in rule.items() if s is not None and s == s}
            first = days.loc["2019"]
            habit = {"night_2019": round(first.night.mean(), 2),
                     "midday_2019": round(day_blocks(prices[pd.to_datetime(prices.day).dt.year == 2019], length)[11].mean(), 2)}
    hours = prices.assign(d=pd.to_datetime(prices.day))
    last_hours = hours[hours.d.between(start, end)]
    profile = {"2019": hours[hours.d.dt.year == 2019].groupby("hour").price.mean().round(1).tolist(),
               "last": last_hours.groupby("hour").price.mean().round(1).tolist()}
    return {"window": [str(start.date()), str(end.date())], "length": LENGTH, "last_year": by_length[str(LENGTH)],
            "weekdays": weekdays, "by_length": by_length, "years": years, "rule_start": rules, "habit": habit,
            "negative_hours": int((last_hours.price < 0).sum()), "top_price": float(last_hours.price.max()),
            "midday_share": round(float(starts[[s for s in starts.index if 9 <= s <= 14]].sum()), 4), "profile": profile}


def render(r):
    y, w = r["last_year"], r["weekdays"]
    lines = ["# When to run flexible equipment", "",
             f"Made by `scripts/cheapest_hours.py`. 1 MW, {r['length']} hours in a row, every day, {r['window'][0]} to {r['window'][1]}.",
             "Energy price only: grid fees, taxes and supplier margin depend on the contract and are not included.", "",
             "| Run it | Average price, EUR/MWh | Cost per year, 1 MW | Saved against the night habit |", "|---|---:|---:|---:|"]
    for key, name in NAMES.items():
        saved = "" if key == "night" else f"EUR {y['saved'][key]:,}"
        lines.append(f"| {name} | {y['price'][key]:.2f} | EUR {y['cost'][key]:,} | {saved} |")
    lines += ["", f"The simple rule gets {y['rule_share']:.0%} of the full saving. "
              f"On weekdays only, the cheapest hours cost EUR {w['price']['cheapest']:.2f} against EUR {w['price']['night']:.2f} at night ({w['cut']:.0%} less).", "",
              f"The cheapest block started between 09:00 and 14:00 on {r['midday_share']:.0%} of days. "
              f"{r['negative_hours']} hours had a price below zero; the highest was EUR {r['top_price']:.2f}/MWh.", "",
              "## Year by year", "", "| Year | Night | Last year's cheapest hours (start) | Tomorrow's cheapest hours | Saved, 1 MW |", "|---|---:|---:|---:|---:|"]
    for year, s in r["years"].items():
        lines.append(f"| {year} | {s['price']['night']:.2f} | {s['price']['rule']:.2f} ({r['rule_start'][year]:02d}:00) | {s['price']['cheapest']:.2f} | EUR {s['saved']['cheapest']:,} |")
    lines += ["", f"2026 runs to {r['window'][1]}; its saving is scaled to a full year.", "",
              "## If the job is shorter or longer", "", "| Hours in a row | Night | Tomorrow's cheapest hours | Less per MWh | Rule gets |", "|---:|---:|---:|---:|---:|"]
    for length, s in r["by_length"].items():
        lines.append(f"| {length} | {s['price']['night']:.2f} | {s['price']['cheapest']:.2f} | {s['cut']:.0%} | {s['rule_share']:.0%} |")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    result = analyse()
    REPORT.write_text(render(result), encoding="utf-8")
    NUMBERS.write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
    print(render(result))
