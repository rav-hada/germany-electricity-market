# When to run flexible equipment

Made by `scripts/cheapest_hours.py`. 1 MW, 4 hours in a row, every day, 2025-12-18 to 2026-12-17.
Energy price only: grid fees, taxes and supplier margin depend on the contract and are not included.

| Run it | Average price, EUR/MWh | Cost per year, 1 MW | Saved against the night habit |
|---|---:|---:|---:|
| Every night, 00:00 | 125.52 | EUR 183,252 |  |
| Every morning, 08:00 | 119.27 | EUR 174,138 | EUR 9,114 |
| Last year's cheapest hours | 77.72 | EUR 113,477 | EUR 69,776 |
| Tomorrow's cheapest hours | 63.71 | EUR 93,023 | EUR 90,229 |

The simple rule gets 77% of the full saving. On weekdays only, the cheapest hours cost EUR 73.42 against EUR 127.05 at night (42% less).

The cheapest block started between 09:00 and 14:00 on 70% of days. 462 hours had a price below zero; the highest was EUR 936.87/MWh.

## Year by year

| Year | Night | Last year's cheapest hours (start) | Tomorrow's cheapest hours | Saved, 1 MW |
|---|---:|---:|---:|---:|
| 2020 | 23.41 | 22.34 (01:00) | 17.78 | EUR 8,217 |
| 2021 | 75.73 | 73.43 (01:00) | 64.61 | EUR 16,239 |
| 2022 | 201.07 | 194.80 (01:00) | 161.25 | EUR 58,138 |
| 2023 | 81.49 | 78.75 (01:00) | 57.25 | EUR 35,395 |
| 2024 | 68.24 | 51.60 (12:00) | 38.06 | EUR 44,060 |
| 2025 | 83.18 | 51.41 (11:00) | 40.69 | EUR 62,035 |
| 2026 | 127.69 | 77.47 (11:00) | 63.63 | EUR 93,524 |

2026 runs to 2026-12-17; its saving is scaled to a full year.

## If the job is shorter or longer

| Hours in a row | Night | Tomorrow's cheapest hours | Less per MWh | Rule gets |
|---:|---:|---:|---:|---:|
| 2 | 129.50 | 58.26 | 55% | 79% |
| 4 | 125.52 | 63.71 | 49% | 77% |
| 6 | 124.98 | 70.99 | 43% | 74% |
| 8 | 131.23 | 81.89 | 38% | 74% |
