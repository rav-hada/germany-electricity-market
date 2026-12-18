# The cheapest hours: when should flexible equipment run?

**The problem.** Cold stores, electric heating, pumps and vehicle charging often run at night, because night used to be the cheap time. In Germany solar power has moved it.

**The result.** Over the last twelve months, running in tomorrow's cheapest four hours cost **49% less** than running every night: EUR 63.71 instead of EUR 125.52 per MWh. For equipment drawing 1 MW, that is **EUR 90,229 a year**.

**The cheap first step.** Moving the timer once a year, to the hours that were cheapest last year, already gets **77% of that saving**. It needs no software.

![Average German day-ahead price by hour, 2019 and the last twelve months](reports/figures/price_by_hour.svg)

## Results

1 MW, four hours in a row, every day, 18 December 2025 to 17 December 2026, at real German day-ahead prices:

| Run it | Average price, EUR/MWh | Saved per year against the night habit |
|---|---:|---:|
| Every night, from 00:00 | 125.52 | |
| Every morning, from 08:00 | 119.27 | EUR 9,114 |
| Last year's cheapest hours, from 11:00 | 77.72 | EUR 69,776 |
| **Tomorrow's cheapest hours** | **63.71** | **EUR 90,229** |

What an operations manager can take from this:

- **Check the timers first.** The saving from night to midday costs nothing but a setting.
- **Automate where the load is large.** Choosing the hours daily adds about EUR 20,000 per MW and year on top of the timer.
- **It holds on working days.** The cheapest hours cost 42% less on weekdays alone.
- **Shorter jobs gain more.** Two hours in a row save 55% per MWh, eight hours 38%.

[All years and job lengths](reports/cheapest_hours.md)

## Why it is not hindsight

- Prices for the next day are published around midday, before any of its hours begin. The daily choice only uses that list.
- The timer rule takes its start hour from the **previous** calendar year. A test fails if it looks at the current one.
- Every job runs in one piece, so no machine has to stop and start to follow the price.

## What the figure covers

The energy price on the day-ahead market. Grid fees, taxes and supplier margin depend on the contract, and a fixed-price contract has to be changed before the hours matter. Prices are hourly averages; the market has traded in quarter hours since October 2025.

## Run it

Python 3.11 or newer. The prices are in the repo, so this takes a few seconds:

```bash
git clone https://github.com/rav-hada/germany-electricity-market.git
cd germany-electricity-market
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

python scripts/cheapest_hours.py   # the table above, written to reports/
python scripts/make_chart.py       # the chart
pytest                             # 9 tests
```

`python scripts/fetch_prices.py` downloads the latest prices first. It refuses a series with gaps or with values the auction cannot produce.

## Project map

```text
scripts/fetch_prices.py     download and check the prices
scripts/cheapest_hours.py   night, morning, last year's hours, tomorrow's cheapest
scripts/make_chart.py       the chart above
data/                       hourly prices since 2019
reports/                    generated results
tests/                      prices, clock changes, no hindsight, README figures
```

The first version of this project, a 2019 to 2024 market study in notebooks and Tableau, is in the Git history.

## Data and licence

Prices: Bundesnetzagentur | SMARD.de (CC BY 4.0). Code: [MIT](LICENSE). Built by [Gaurav Hada](https://github.com/rav-hada).
