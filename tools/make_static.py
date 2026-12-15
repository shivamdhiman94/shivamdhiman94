"""Builds the hand-written (non-daily) panels and the final README.md.

Run AFTER the skill's build.py (which writes hero/about/links/projects/tools panels):
    python tools/make_static.py <path-to-skill-folder>

Panels written: assets/header-*.svg, assets/achievements.svg, assets/private.svg, assets/footer.svg.
README.md is rewritten from profile.json so the daily-generated profile/*.svg are all wired in.
"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, sys.argv[1])
import build  # noqa: E402  (the skill's panel helpers)

P = json.loads((ROOT / "profile.json").read_text(encoding="utf-8"))
A = P["accent"]
CY, VI, BL, PK = "#3de0ff", "#8b6cff", "#4f8cff", "#ff6bd6"
esc = build.esc
MONO = build.MONO


def star(cx, cy, r, c):
    import math
    pts = []
    for i in range(10):
        rad = r if i % 2 == 0 else r * .45
        a = -math.pi / 2 + i * math.pi / 5
        pts.append(f"{cx + rad * math.cos(a):.1f},{cy + rad * math.sin(a):.1f}")
    return f'<polygon points="{" ".join(pts)}" fill="{c}"/>'


def achievements():
    W, H = 1200, 470
    edu = (f'<rect x="28" y="64" width="330" height="378" rx="16" fill="#fff" fill-opacity=".05" stroke="{A}" stroke-opacity=".45"/>'
           f'<text x="52" y="102" {MONO} font-size="14" fill="{A}">education</text>'
           f'<text x="52" y="152" class="sg" font-size="40" fill="#fff">B.Tech</text>'
           f'<text x="52" y="190" class="sg5" font-size="22" fill="#c9cde6">Computer Science</text>'
           f'<text x="52" y="218" class="sg5" font-size="22" fill="#c9cde6">and Engineering</text>'
           f'<rect x="52" y="240" width="60" height="4" rx="2" fill="{A}"><animate attributeName="width" values="60;200;60" dur="4s" repeatCount="indefinite"/></rect>'
           f'<text x="52" y="282" class="sg" font-size="26" fill="#fff">Quantum University</text>'
           f'<text x="52" y="316" class="in" font-size="16" fill="#9aa0c4">Focus: full-stack engineering,</text>'
           f'<text x="52" y="340" class="in" font-size="16" fill="#9aa0c4">applied AI / machine learning</text>'
           f'<g transform="translate(305 400)"><circle r="26" fill="none" stroke="{VI}" stroke-width="2"><animate attributeName="r" values="22;30;22" dur="3s" repeatCount="indefinite"/></circle>'
           f'<text y="8" text-anchor="middle" {MONO} font-size="20" fill="{A}">&lt;/&gt;</text></g>')
    items = [
        ("2nd", "Second Place, DataForge Hackathon", "IIT Roorkee", "#ffd24a"),
        ("AI", "Oracle AI Foundations", "Certification", "#ff5c4d"),
        ("DS", "Oracle Data Science Professional", "Certification", "#ff5c4d"),
        ("SIH", "Smart India Hackathon 2026", "Participant. NetraX prototype for problem statement SIH26106", CY),
        ("ML", "Machine learning research and projects", "Recommenders, sentiment analysis, predictive models, PySpark", VI),
    ]
    rows = ""
    for i, (tag, title, sub, c) in enumerate(items):
        y = 64 + i * 76
        inner = (f'<rect x="384" y="{y}" width="788" height="66" rx="14" fill="#fff" fill-opacity=".05" stroke="{c}" stroke-opacity=".4"/>'
                 f'<circle cx="426" cy="{y + 33}" r="22" fill="{c}" fill-opacity=".16" stroke="{c}"/>'
                 f'<text x="426" y="{y + 39}" text-anchor="middle" {MONO} font-size="{15 if len(tag) < 3 else 13}" fill="{c}">{tag}</text>'
                 f'<text x="468" y="{y + 29}" class="sg" font-size="21" fill="#fff">{esc(title)}</text>'
                 f'<text x="468" y="{y + 53}" class="in" font-size="15" fill="#9aa0c4">{esc(sub)}</text>')
        rows += (f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" begin="{.15 + i * .15:.2f}s" dur=".5s" fill="freeze"/>'
                 f'<animateTransform attributeName="transform" type="translate" from="30 0" to="0 0" begin="{.15 + i * .15:.2f}s" dur=".5s" fill="freeze"/>{inner}</g>')
    return build.panel(W, H, "~/education-and-achievements", edu + rows,
                       "B.Tech CSE at Quantum University. Second place DataForge Hackathon IIT Roorkee, Oracle AI Foundations, Oracle Data Science Professional, Smart India Hackathon 2026, machine learning projects.", A)


def private():
    W, H = 1200, 200
    items = [("NightOwl Rides", "Taxi booking website, admin panel and API.", "JavaScript", "#f1e05a"),
             ("Cloud-Based College ERP", "College ERP with Admin, Faculty and Student dashboards.", "TypeScript", "#3178c6")]
    out = ""
    import textwrap
    for i, (name, desc, lang, lc) in enumerate(items):
        x = 28 + i * 584
        lines = textwrap.wrap(desc, 62)[:2]
        t = "".join(f'<text x="{x + 24}" y="{112 + k * 24}" class="in" font-size="16" fill="#b4b4c0">{esc(s)}</text>' for k, s in enumerate(lines))
        out += (f'<rect x="{x}" y="60" width="560" height="120" rx="14" fill="#fff" fill-opacity=".05" stroke="{[VI, PK][i]}" stroke-opacity=".45"/>'
                f'<text x="{x + 24}" y="92" class="sg" font-size="24" fill="#fff">{esc(name)}</text>{t}'
                f'<circle cx="{x + 30}" cy="162" r="6" fill="{lc}"/><text x="{x + 44}" y="167" class="in" font-size="14" fill="#d0d0da">{lang}</text>'
                f'<text x="{x + 536}" y="167" text-anchor="end" {MONO} font-size="13" fill="#7f86ad">private repository</text>')
    return build.panel(W, H, "~/private-builds", out, "Private projects: NightOwl Rides and Cloud-Based College ERP. Source code is private.", A)


def footer():
    W, H = 1200, 140
    waves = ""
    for k, (c, dur, op, amp) in enumerate([(CY, 9, .30, 14), (BL, 12, .28, 18), (VI, 15, .30, 22)]):
        y = 78 + k * 8
        d = f"M0 {y} " + " ".join(f"Q{x + 150} {y - amp} {x + 300} {y} T{x + 600} {y}" for x in range(0, 2400, 600)) + f" L2400 {H} L0 {H} Z"
        waves += (f'<path d="{d}" fill="{c}" opacity="{op}"><animateTransform attributeName="transform" type="translate" from="0 0" to="-1200 0" dur="{dur}s" repeatCount="indefinite"/></path>')
    body = (waves + f'<text x="600" y="52" text-anchor="middle" class="sg" font-size="26" fill="#fff">Thanks for stopping by</text>'
            f'<text x="600" y="76" text-anchor="middle" class="in" font-size="15" fill="#c9cde6">Open to internships, collaborations and good ideas.</text>')
    return build.panel(W, H, "", body, "Footer: Thanks for stopping by. Open to internships, collaborations and good ideas.", A)


def img(src, alt, width="100%"):
    return f'<img src="{src}" width="{width}" alt="{esc(alt)}">'


def main():
    assets = ROOT / "assets"
    for name, title, sub in [("stats", "~/github-stats", "live data, redrawn daily"), ("city", "~/contribution-city", "one building per day")]:
        (assets / f"header-{name}.svg").write_text(build.header(title, sub, A), encoding="utf-8")
    (assets / "achievements.svg").write_text(achievements(), encoding="utf-8")
    (assets / "private.svg").write_text(private(), encoding="utf-8")
    (assets / "footer.svg").write_text(footer(), encoding="utf-8")

    u, links, projects = P["username"], P["links"], P["projects"]
    def centered(inner):
        return f'<p align="center">\n{inner}\n</p>'
    md = [centered(f'  <img src="assets/hero.svg" width="100%" alt="{esc(P["name"])}. {esc(" / ".join(P["roles"]))}.">'),
          centered(f'  <img src="assets/about.svg" width="100%" alt="About {esc(P["name"])}">'),
          centered("\n".join(f'  <a href="{esc(l["url"])}"><img src="assets/link-{i + 1}.svg" width="{96 // len(links)}%" alt="{esc(l["label"])} {esc(l["handle"])}"></a>' for i, l in enumerate(links))),
          centered('  <img src="assets/header-work.svg" width="100%" alt="Featured work">'),
          centered("\n".join(f'  <a href="{esc(p["url"])}"><img src="assets/project-{i + 1}.svg" width="49%" alt="{esc(p["repo"])}: {esc(p["description"])}"></a>' for i, p in enumerate(projects))),
          centered('  <img src="assets/private.svg" width="100%" alt="Private projects: NightOwl Rides, a taxi booking website with admin panel and API; Cloud-Based College ERP with Admin, Faculty and Student dashboards. Source code is private.">'),
          centered('  <img src="assets/tools.svg" width="100%" alt="Tools: ' + esc(", ".join(P["tools"])) + '">'),
          centered('  <img src="assets/achievements.svg" width="100%" alt="B.Tech CSE at Quantum University. Second place DataForge Hackathon IIT Roorkee, Oracle AI Foundations, Oracle Data Science Professional, Smart India Hackathon 2026, machine learning projects.">'),
          centered('  <img src="assets/header-stats.svg" width="100%" alt="GitHub stats">\n  <img src="profile/stats.svg" width="100%" alt="GitHub statistics for the last 12 months: contributions, commits, pull requests, issues, public repos and stars.">'),
          centered('  <img src="profile/streak.svg" width="49%" alt="Contribution streak">\n  <img src="profile/languages.svg" width="49%" alt="Top programming languages by code size across public repos">'),
          centered('  <img src="profile/activity.svg" width="100%" alt="Contribution activity graph per week for the last 12 months">'),
          centered('  <img src="profile/trophies.svg" width="100%" alt="GitHub trophies earned from real statistics">'),
          centered('  <img src="assets/header-city.svg" width="100%" alt="Contribution city">\n  ' + f'<img src="profile/city-3d.svg" width="100%" alt="{u}\'s last 12 months of contributions as an animated 3D city, one building per day, with commits, pull requests, stars, forks, repos, best streak and top languages. Updated daily.">'),
          centered(f'  <img src="profile/fish.svg" width="100%" alt="Fish tank: a fish swims through the empty days of {u}\'s contribution graph and eats the food in them, while every day with contributions stays. Updated daily.">'),
          centered('  <img src="assets/footer.svg" width="100%" alt="Thanks for stopping by">')]
    (ROOT / "README.md").write_text("\n\n".join(md) + "\n", encoding="utf-8")
    # build.py overwrites the workflow with its default; ours also runs cards.py
    (ROOT / ".github/workflows/profile.yml").write_text((ROOT / "tools/profile.yml").read_text(encoding="utf-8"), encoding="utf-8")
    print("wrote static panels, workflow and README.md")


if __name__ == "__main__":
    main()
