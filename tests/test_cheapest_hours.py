"""Checks on the prices, the block search, the no-hindsight rule and the published figures."""
import re
import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import cheapest_hours as ch  # noqa: E402
import fetch_prices  # noqa: E402


@pytest.fixture(scope="module")
def result():
    return ch.analyse()


def flat_days(start, days, price=100.0):
    hours = pd.date_range(start, periods=24 * days, freq="h")
    return pd.DataFrame({"day": hours.date, "hour": hours.hour, "price": price})


def test_committed_prices_are_complete_day_ahead_prices():
    df = pd.read_csv(ch.DATA)
    df["hour_utc"] = pd.to_datetime(df.hour_utc, utc=True)
    fetch_prices.check(df)
    # Known marks of the German auction: the 2023 floor and the December 2024 spike.
    assert df[df.hour_utc.dt.year == 2023].price_eur_mwh.min() == -500.0
    assert df[df.hour_utc.dt.year == 2024].price_eur_mwh.max() == pytest.approx(936.28)


def test_fetch_refuses_a_gap_and_impossible_prices():
    hours = pd.date_range("2026-01-01", periods=5, freq="h", tz="UTC")
    with pytest.raises(ValueError):
        fetch_prices.check(pd.DataFrame({"hour_utc": hours[[0, 1, 3]], "price_eur_mwh": 50.0}))
    with pytest.raises(ValueError):
        fetch_prices.check(pd.DataFrame({"hour_utc": hours, "price_eur_mwh": 12273.4}))


def test_finds_the_cheapest_hours_in_a_row():
    prices = flat_days("2026-06-01", 1)
    prices.loc[prices.hour.isin([3, 11, 12, 13, 14]), "price"] = [0, 10, 10, 10, 10]
    blocks = ch.day_blocks(prices, 4)
    assert blocks.iloc[0].idxmin() == 11 and blocks.iloc[0].min() == 10


@pytest.mark.parametrize("day, hours", [("2026-03-29", 23), ("2026-10-25", 25)])
def test_clock_change_days_stay_in(day, hours):
    prices = ch.load()
    assert (prices.day == pd.Timestamp(day).date()).sum() == hours
    assert pd.Timestamp(day) in ch.day_blocks(prices, 4).dropna(subset=[0, 8]).index


def test_the_rule_only_uses_the_year_before():
    """Changing this year's prices must not move this year's start hour."""
    prices = pd.concat([flat_days("2025-01-01", 365), flat_days("2026-01-01", 365)], ignore_index=True)
    year = pd.to_datetime(prices.day).dt.year
    prices.loc[(year == 2025) & prices.hour.between(2, 5), "price"] = 10
    prices.loc[(year == 2026) & prices.hour.between(12, 15), "price"] = 10
    _, rule = ch.compare(ch.day_blocks(prices, 4))
    assert rule[2026] == 2


def test_negative_prices_count_as_income():
    prices = flat_days("2026-06-01", 1, price=-20.0)
    assert ch.day_blocks(prices, 4).iloc[0].min() == -20.0


def test_reports_match_a_fresh_run(result):
    assert ch.REPORT.read_text(encoding="utf-8") == ch.render(result)


def test_readme_figures_match_the_report(result):
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    y = result["last_year"]
    for key in ch.NAMES:
        assert f"{y['price'][key]:.2f}" in readme, key
        assert key == "night" or f"EUR {y['saved'][key]:,}" in readme, key
    assert f"{y['cut']:.0%} less" in readme
    assert f"{y['rule_share']:.0%} of that saving" in readme
    assert re.search(rf"{result['weekdays']['cut']:.0%} less on weekdays", readme)
