"""Draws the stats panels of the profile from real GitHub data (GraphQL API):
profile/stats.svg, streak.svg, languages.svg, activity.svg, trophies.svg.
Pure SMIL-animated SVG, standard library only, no third-party card services.

Usage: GITHUB_TOKEN=... python3 scripts/cards.py <github-user> <output-dir> [--accent "#3de0ff"]
"""
import datetime as dt
import math
import os
import sys

from city import fetch, countup, appear

CYAN, BLUE, VIOLET, PINK = "#3de0ff", "#4f8cff", "#8b6cff", "#ff6bd6"
FONT = 'font-family="Segoe UI,Helvetica,Arial,sans-serif"'
MONO = 'font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"'
BG = ('<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#121744"/>'
      '<stop offset=".55" stop-color="#0a0f2c"/><stop offset="1" stop-color="#05081a"/></linearGradient>'
      '<filter id="blur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="50"/></filter>')


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def panel(W, H, title, body, label, accent):
    head = f'<text x="28" y="40" {MONO} font-size="15" font-weight="600" fill="{accent}">{esc(title)}</text>' if title else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{esc(label)}">'
            f'<defs>{BG}<clipPath id="pc"><rect width="{W}" height="{H}" rx="18"/></clipPath></defs>'
            f'<g clip-path="url(#pc)"><rect width="{W}" height="{H}" fill="url(#bg)"/>'
            f'<circle cx="{W - 40}" cy="0" r="130" fill="{VIOLET}" opacity=".35" filter="url(#blur)"/>'
            f'<circle cx="40" cy="{H}" r="120" fill="{accent}" opacity=".22" filter="url(#blur)"/>{head}{body}</g>'
            f'<rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="18" fill="none" stroke="#ffffff" stroke-opacity=".12" stroke-width="1.5"/></svg>')


def streaks(weeks):
    days = [d for w in weeks for d in w["contributionDays"]]
    best = run = 0
    for d in days:
        run = run + 1 if d["contributionCount"] else 0
        best = max(best, run)
    cur = 0
    for d in reversed(days):
        if d["contributionCount"]:
            cur += 1
        elif d is days[-1]:
            continue  # today may still be empty
        else:
            break
    return cur, best


def stats(d, A):
    W, H = 1200, 200
    tiles = [("Contributions", d["total"], A), ("Commits", d["commits"], BLUE), ("Pull requests", d["prs"], VIOLET),
             ("Issues", d["issues"], PINK), ("Public repos", d["repos"], A), ("Stars earned", d["stars"], BLUE)]
    tw = (W - 56 - 5 * 14) / 6
    out = ""
    for i, (label, v, c) in enumerate(tiles):
        x = 28 + i * (tw + 14)
        t = .15 + i * .12
        inner = (f'<rect x="{x:.1f}" y="62" width="{tw:.1f}" height="110" rx="14" fill="#ffffff" fill-opacity=".05" stroke="{c}" stroke-opacity=".45"/>'
                 f'<rect x="{x + 16:.1f}" y="62" width="44" height="3" rx="1.5" fill="{c}"/>'
                 f'<text x="{x + 16:.1f}" y="152" {FONT} font-size="14" fill="#9aa0c4">{label}</text>')
        out += appear(inner, t) + countup(round(x + 16, 1), 124, v, t + .2, 40, "#ffffff")
    return panel(W, H, "~/stats  (last 12 months)", out, "GitHub statistics for the last 12 months", A)


def streak(d, A):
    W, H = 590, 260
    cur, best = streaks(d["weeks"])
    r = 54
    circ = 2 * math.pi * r
    frac = min(1, cur / max(best, 1))
    ring = (f'<g transform="translate(295 140)"><circle r="{r}" fill="none" stroke="#ffffff" stroke-opacity=".1" stroke-width="10"/>'
            f'<circle r="{r}" fill="none" stroke="{A}" stroke-width="10" stroke-linecap="round" transform="rotate(-90)" '
            f'stroke-dasharray="{circ:.1f}" stroke-dashoffset="{circ:.1f}">'
            f'<animate attributeName="stroke-dashoffset" from="{circ:.1f}" to="{circ * (1 - frac):.1f}" dur="1.6s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines=".2 .8 .2 1"/></circle>'
            f'<text y="12" text-anchor="middle" {FONT} font-size="38" font-weight="800" fill="#ffffff">{cur}</text>'
            f'<text y="78" text-anchor="middle" {FONT} font-size="14" fill="#9aa0c4">current streak (days)</text></g>')
    side = (f'<text x="80" y="140" text-anchor="middle" {FONT} font-size="34" font-weight="800" fill="#ffffff">{d["total"]:,}</text>'
            f'<text x="80" y="166" text-anchor="middle" {FONT} font-size="14" fill="#9aa0c4">contributions</text>'
            f'<text x="510" y="140" text-anchor="middle" {FONT} font-size="34" font-weight="800" fill="#ffffff">{best}</text>'
            f'<text x="510" y="166" text-anchor="middle" {FONT} font-size="14" fill="#9aa0c4">longest streak (days)</text>'
            f'<text x="295" y="236" text-anchor="middle" {FONT} font-size="13" fill="#7f86ad">{d["active"]} active days in the last 12 months</text>')
    return panel(W, H, "~/streak", ring + side, f"Contribution streak: current {cur} days, longest {best} days", A)


def languages(d, A):
    W, H = 590, 260
    langs = [kv for kv in d["langs"] if kv[0] != "Jupyter Notebook"][:6]  # notebooks would dwarf real code
    total = sum(s for _, (s, _) in langs) or 1
    out = ""
    for i, (name, (size, color)) in enumerate(langs):
        pct = 100 * size / total
        y = 64 + i * 31
        bw = 300 * pct / 100
        out += (f'<circle cx="38" cy="{y + 8}" r="6" fill="{color}"/><text x="54" y="{y + 13}" {FONT} font-size="15" fill="#e8e8ef">{esc(name)}</text>'
                f'<rect x="200" y="{y + 2}" width="300" height="12" rx="6" fill="#ffffff" fill-opacity=".08"/>'
                f'<rect x="200" y="{y + 2}" width="0" height="12" rx="6" fill="{color}"><animate attributeName="width" from="0" to="{max(bw, 4):.1f}" begin="{i * .15:.2f}s" dur="1s" fill="freeze"/></rect>'
                f'<text x="552" y="{y + 13}" text-anchor="end" {MONO} font-size="14" fill="#9aa0c4">{pct:.1f}%</text>')
    label = "Top languages across public repos: " + ", ".join(f"{n} {100 * s / total:.0f}%" for n, (s, _) in langs)
    return panel(W, H, "~/languages  (public repos, excluding notebooks)", out, label, A)


def activity(d, A):
    W, H = 1200, 300
    weeks = d["weeks"]
    totals = [sum(c["contributionCount"] for c in w["contributionDays"]) for w in weeks]
    mx = max(totals) or 1
    x0, x1, y0, y1 = 60, W - 40, 70, 250
    n = len(totals)
    pts = [(x0 + (x1 - x0) * i / (n - 1), y1 - (y1 - y0) * v / mx) for i, v in enumerate(totals)]
    line = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    area = line + f" L{x1} {y1} L{x0} {y1} Z"
    grid = "".join(f'<line x1="{x0}" x2="{x1}" y1="{y1 - (y1 - y0) * k / 4:.1f}" y2="{y1 - (y1 - y0) * k / 4:.1f}" stroke="#ffffff" stroke-opacity=".07"/>'
                   f'<text x="{x0 - 10}" y="{y1 - (y1 - y0) * k / 4 + 5:.1f}" text-anchor="end" {MONO} font-size="12" fill="#7f86ad">{round(mx * k / 4)}</text>' for k in range(5))
    months, last = "", None
    for i, w in enumerate(weeks):
        m = dt.date.fromisoformat(w["contributionDays"][0]["date"]).strftime("%b")
        if m != last and i % 1 == 0 and 0 < i < n - 2:
            months += f'<text x="{pts[i][0]:.1f}" y="{y1 + 24}" text-anchor="middle" {MONO} font-size="12" fill="#9aa0c4">{m}</text>'
        last = m
    pk = max(range(n), key=lambda i: totals[i])
    px, py = pts[pk]
    body = (f'<defs><linearGradient id="ar" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{A}" stop-opacity=".45"/><stop offset="1" stop-color="{VIOLET}" stop-opacity="0"/></linearGradient>'
            f'<linearGradient id="ln" x1="0" x2="1"><stop offset="0" stop-color="{A}"/><stop offset=".5" stop-color="{BLUE}"/><stop offset="1" stop-color="{VIOLET}"/></linearGradient></defs>'
            f'{grid}{months}<path d="{area}" fill="url(#ar)" opacity="0"><animate attributeName="opacity" from="0" to="1" begin="1s" dur="1.2s" fill="freeze"/></path>'
            f'<path d="{line}" pathLength="1" fill="none" stroke="url(#ln)" stroke-width="3" stroke-linejoin="round" stroke-linecap="round" stroke-dasharray="1" stroke-dashoffset="1">'
            f'<animate attributeName="stroke-dashoffset" from="1" to="0" dur="2.2s" fill="freeze"/></path>'
            f'<circle cx="{px:.1f}" cy="{py:.1f}" r="6" fill="{A}" opacity="0"><animate attributeName="opacity" from="0" to="1" begin="2.2s" dur=".3s" fill="freeze"/>'
            f'<animate attributeName="r" values="6;10;6" dur="2s" begin="2.5s" repeatCount="indefinite"/></circle>'
            f'<text x="{px:.1f}" y="{py - 16:.1f}" text-anchor="middle" {FONT} font-size="13" font-weight="700" fill="#ffffff">peak week: {totals[pk]}</text>')
    return panel(W, H, "~/activity  (contributions per week)", body, f"Contribution activity graph for the last 12 months, {sum(totals)} contributions", A)


TIERS = [("Bronze", "#cd8b5a"), ("Silver", "#c9d1e6"), ("Gold", "#ffd24a")]


def trophies(d, A):
    cur, best = streaks(d["weeks"])
    defs = [("Commits", d["commits"], (50, 250, 1000)), ("Pull requests", d["prs"], (1, 10, 50)), ("Repositories", d["repos"], (5, 15, 30)),
            ("Stars", d["stars"], (1, 10, 50)), ("Best streak", best, (3, 7, 30)), ("Active days", d["active"], (20, 75, 200))]
    W, H = 1200, 250
    tw = (W - 56 - 5 * 14) / 6
    out = ""
    for i, (label, v, th) in enumerate(defs):
        tier = sum(1 for t in th if v >= t)
        name, col = TIERS[tier - 1] if tier else ("Locked", "#5b628c")
        nxt = th[tier] if tier < 3 else None
        x = 28 + i * (tw + 14)
        cx = x + tw / 2
        cup = (f'<g transform="translate({cx:.1f} 112)" opacity="{1 if tier else .55}"><path d="M-22 -30 h44 v20 q0 26 -22 30 q-22 -4 -22 -30 Z" fill="{col}"/>'
               f'<path d="M-22 -24 h-12 q0 22 16 24 M22 -24 h12 q0 22 -16 24" fill="none" stroke="{col}" stroke-width="5" stroke-linecap="round"/>'
               f'<rect x="-6" y="20" width="12" height="14" fill="{col}"/><rect x="-18" y="32" width="36" height="8" rx="3" fill="{col}"/>'
               + (f'<animate attributeName="opacity" values="1;.7;1" dur="3s" begin="{i * .3}s" repeatCount="indefinite"/>' if tier else "") + '</g>')
        prog = (f"{v:,} / {nxt:,} to next" if nxt else f"{v:,} (max tier)")
        inner = (f'<rect x="{x:.1f}" y="58" width="{tw:.1f}" height="170" rx="14" fill="#ffffff" fill-opacity=".05" stroke="{col}" stroke-opacity=".5"/>'
                 f'{cup}<text x="{cx:.1f}" y="170" text-anchor="middle" {FONT} font-size="16" font-weight="700" fill="#ffffff">{label}</text>'
                 f'<text x="{cx:.1f}" y="192" text-anchor="middle" {FONT} font-size="14" font-weight="700" fill="{col}">{name}</text>'
                 f'<text x="{cx:.1f}" y="212" text-anchor="middle" {FONT} font-size="12" fill="#9aa0c4">{prog}</text>')
        out += appear(inner, .1 + i * .12)
    return panel(W, H, "~/trophies  (earned from real stats, tiers are fixed thresholds)", out, "GitHub trophies earned from real statistics", A)


def main():
    args = sys.argv[1:]
    accent = CYAN
    if "--accent" in args:
        i = args.index("--accent")
        accent = args[i + 1]
        del args[i:i + 2]
    login, outdir = args[0], args[1]
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        raise SystemExit("GITHUB_TOKEN is required")
    d = fetch(login, token)
    os.makedirs(outdir, exist_ok=True)
    for name, fn in (("stats", stats), ("streak", streak), ("languages", languages), ("activity", activity), ("trophies", trophies)):
        with open(os.path.join(outdir, f"{name}.svg"), "w", encoding="utf-8") as f:
            f.write(fn(d, accent))
    print(f"wrote 5 panels to {outdir}")


if __name__ == "__main__":
    main()
