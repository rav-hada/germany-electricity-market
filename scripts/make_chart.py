"""Draw reports/figures/price_by_hour.svg from reports/cheapest_hours.json.

    python scripts/make_chart.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports" / "figures" / "price_by_hour.svg"
FONT = "-apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"


def main():
    profile = json.loads((ROOT / "reports" / "cheapest_hours.json").read_text(encoding="utf-8"))["profile"]
    left, right, top, bottom, high = 60, 640, 90, 330, 200

    def xy(hour, price):
        return left + hour * (right - left) / 23, bottom - price * (bottom - top) / high

    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 370" role="img" font-family="{FONT}" '
             'aria-label="Average German day-ahead price by hour, 2019 and the last twelve months">',
             '<rect width="760" height="370" rx="12" fill="#ffffff"/>',
             '<text x="24" y="36" font-size="20" font-weight="600" fill="#111">Midday is now the cheap time, not the night</text>',
             '<text x="24" y="59" font-size="15" fill="#666">Average German day-ahead price by hour, EUR per MWh</text>']
    for price in (0, 50, 100, 150, 200):
        y = xy(0, price)[1]
        parts += [f'<line x1="{left}" x2="{right}" y1="{y:.1f}" y2="{y:.1f}" stroke="#e6e6ea"/>',
                  f'<text x="{left - 10}" y="{y + 5:.1f}" font-size="13" text-anchor="end" fill="#666">{price}</text>']
    for hour in (0, 6, 12, 18, 23):
        parts.append(f'<text x="{xy(hour, 0)[0]:.1f}" y="352" font-size="13" text-anchor="middle" fill="#666">{hour:02d}:00</text>')
    for key, colour, width, label in (("2019", "#a5a5ad", 2, "2019"), ("last", "#111", 3, "Last 12 months")):
        points = " ".join(f"{x:.1f},{y:.1f}" for x, y in (xy(h, p) for h, p in enumerate(profile[key])))
        x, y = xy(23, profile[key][23])
        parts += [f'<polyline points="{points}" fill="none" stroke="{colour}" stroke-width="{width}" stroke-linejoin="round"/>',
                  f'<text x="{x + 8:.1f}" y="{y + 5:.1f}" font-size="14" font-weight="600" fill="{colour if key == "last" else "#666"}">{label}</text>']
    OUT.write_text("\n".join(parts + ["</svg>"]) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
