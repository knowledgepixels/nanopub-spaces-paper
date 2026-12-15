#!/usr/bin/env python3
"""Draw the growth figure of Section 6.4 as an SVG file.

    python3 analysis/make_growth_figure.py analysis/data/2026-12-15

Three panels with one line each: Spaces by the month of their first definition, role entries by the month of
their earliest recognized grant, and views by the month of their first version.
Each panel has its own scale, as the three counts differ by an order of magnitude.
Reads growth.csv (analyze_snapshot.py) and layers/*.csv (fetch_layers.py), and writes
analysis/figures/growth.svg and growth-views.csv next to the input.
"""
import collections
import csv
import json
import pathlib
import sys

INK, MUTED, GRID, LINE = "#191919", "#666666", "#dddddd", "#257de0"
W, H = 400, 134                      # the paper column is about 12 cm wide
PANEL_W, PANEL_H, TOP, LEFT, GAP = 96, 86, 30, 30, 36


def months_between(first, last):
    y, m = map(int, first.split("-"))
    out = []
    while f"{y:04d}-{m:02d}" <= last:
        out.append(f"{y:04d}-{m:02d}")
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return out


def nice_max(v):
    for step in (100, 200, 250, 500, 1000, 2000, 2500, 5000):
        if v <= 4 * step:
            return step * (-(-v // step)), step
    return v, v


def main():
    folder = pathlib.Path(sys.argv[1])
    growth = {r["month"]: r for r in csv.DictReader(open(folder / "growth.csv", encoding="utf-8"))}
    day = int(json.load(open(folder / "instance.json"))["fetched"][8:10])
    # Views: the first version of every view that has a version in effect.
    dead = {r["target"] for r in csv.DictReader(open(folder / "layers" / "invalidations.csv", encoding="utf-8"))
            if r["key"] == r["target_key"]}
    first, alive = {}, set()
    for r in csv.DictReader(open(folder / "layers" / "views.csv", encoding="utf-8")):
        ident = r["version_of"] or r["view"]
        if r["np"] not in dead:
            alive.add(ident)
        if ident not in first or r["created"] < first[ident]:
            first[ident] = r["created"]
    new_views = collections.Counter(first[i][:7] for i in alive)

    months = months_between(min(min(growth), min(new_views)), max(growth))
    series = {"Spaces": [], "Role entries": [], "Views": []}
    totals = collections.Counter()
    for m in months:
        totals["Spaces"] += int(growth.get(m, {}).get("new_spaces", 0))
        totals["Role entries"] += int(growth.get(m, {}).get("new_role_entries", 0))
        totals["Views"] += new_views.get(m, 0)
        for k in series:
            series[k].append(totals[k])
    with open(folder / "growth-views.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["month", "spaces", "role_entries", "views"])
        for i, m in enumerate(months):
            w.writerow([m] + [series[k][i] for k in series])

    # x: the end of each month; the last month ends on the day of the snapshot.
    n = len(months)
    ends = [i + 1 for i in range(n - 1)] + [n - 1 + day / 31]
    span = n
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
           f'font-family="Helvetica, Arial, sans-serif" font-size="8" role="img" '
           f'aria-label="Cumulative number of Spaces, role entries, and views per month">',
           f'<rect width="{W}" height="{H}" fill="#ffffff"></rect>']
    for p, (name, values) in enumerate(series.items()):
        x0 = LEFT + p * (PANEL_W + GAP)
        top, step = nice_max(values[-1])
        fx = lambda e: x0 + e / span * PANEL_W                 # noqa: E731
        fy = lambda v: TOP + PANEL_H - v / top * PANEL_H       # noqa: E731
        svg.append(f'<text x="{x0}" y="{TOP - 14}" font-size="9" font-weight="bold" fill="{INK}">{name}</text>')
        v = 0
        while v <= top:
            y = fy(v)
            svg.append(f'<line x1="{x0}" y1="{y:.1f}" x2="{x0 + PANEL_W}" y2="{y:.1f}" stroke="{GRID if v else MUTED}" stroke-width="0.6"></line>')
            svg.append(f'<text x="{x0 - 4}" y="{y + 2.8:.1f}" text-anchor="end" fill="{MUTED}">{v:,}</text>')
            v += step
        for i, m in enumerate(months):                          # a tick at the start of each year and mid-year
            if m.endswith("-01") or m.endswith("-07"):
                x = fx(i)
                svg.append(f'<line x1="{x:.1f}" y1="{TOP + PANEL_H}" x2="{x:.1f}" y2="{TOP + PANEL_H + 3}" stroke="{MUTED}" stroke-width="0.6"></line>')
                label = m[:4] if m.endswith("-01") else "Jul"
                svg.append(f'<text x="{x:.1f}" y="{TOP + PANEL_H + 12}" text-anchor="middle" fill="{MUTED}">{label}</text>')
        pts = [(fx(0), fy(0))] + [(fx(e), fy(val)) for e, val in zip(ends, values)]
        svg.append(f'<polyline fill="none" stroke="{LINE}" stroke-width="1.6" stroke-linejoin="round" stroke-linecap="round" points="'
                   + " ".join(f"{x:.1f},{y:.1f}" for x, y in pts) + '"></polyline>')
        ex, ey = pts[-1]
        svg.append(f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="2.4" fill="{LINE}" stroke="#ffffff" stroke-width="1"></circle>')
        svg.append(f'<text x="{ex - 5:.1f}" y="{ey - 5:.1f}" text-anchor="end" font-weight="bold" fill="{INK}">{values[-1]:,}</text>')
    svg.append("</svg>")
    out = pathlib.Path(__file__).parent / "figures" / "growth.svg"
    out.write_text("\n".join(svg) + "\n", encoding="utf-8")
    print("wrote", out, "|", {k: v[-1] for k, v in series.items()}, "| months", months[0], "to", months[-1])


if __name__ == "__main__":
    main()
