#!/usr/bin/env python3
"""Profile themes. Uses the data and config of generate.py, which stays unchanged.

  python scripts/space.py                 real data (needs GH_TOKEN)
  python scripts/space.py --placeholder   empty sky
"""
import math, random, sys, textwrap
from xml.sax.saxutils import escape

import generate as g

# Choose one: "dashboard", "space", "terminal", "ide", "light"
THEME = "space"

# ===== Colours: one line per part =====
SKY_COLOR = "#070B1A"           # background of every picture
HERO_COLOR = "#8B5CF6"          # top banner nebula and planet
TECH_COLOR = "#22D3EE"          # tech orbits
STATS_COLOR = "#F472B6"         # mission telemetry
GALAXY_COLOR = "#A3E635"        # contribution galaxy
PLANETS_COLOR = "#FBBF24"       # language planets (title)
RADAR_COLOR = "#38BDF8"         # activity radar
SIGNAL_COLOR = "#FB7185"        # repository signals
CURRENT_COLOR = "#34D399"       # current project
COLLAB_COLOR = "#FB923C"        # collaborations
FUTURE_COLOR = "#C084FC"        # future projects
PLANET_COLORS = {"C#": "#A855F7", "TypeScript": "#3B82F6", "JavaScript": "#FACC15", "SCSS": "#EC4899",
                 "CSS": "#06B6D4", "HTML": "#F97316", "Python": "#22C55E"}
OTHER_PLANETS = ["#14B8A6", "#EF4444", "#84CC16", "#94A3B8"]
# ======================================

WHITE, DIM = "#F8FAFC", "#94A3B8"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
t, clip = g.text, g.clip


def circle(x, y, r, fill, extra=""):
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{fill}" {extra}/>'


def save(name, w, h, color, body, label, title="", sub=""):
    rnd = random.Random(name)  # same stars on every run, so commits stay small
    stars = "".join(circle(rnd.uniform(8, w - 8), rnd.uniform(8, h - 8), rnd.choice([.6, .8, 1, 1.4]), WHITE,
                           f'opacity="{rnd.uniform(.12, .55):.2f}"') for _ in range(w * h // 3500))
    head = t(26, 36, "✦ " + title, 17, color, 700) + t(w - 26, 36, sub, 11, DIM, anchor="end") if title else ""
    g.ASSETS.mkdir(exist_ok=True)
    (g.ASSETS / name).write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" '
        f'aria-label="{escape(label)}" font-family="{MONO}"><defs><radialGradient id="n">'
        f'<stop offset="0" stop-color="{color}" stop-opacity=".28"/><stop offset="1" stop-color="{color}" stop-opacity="0"/>'
        f'</radialGradient></defs>{g.rect(0, 0, w, h, SKY_COLOR, 24)}'
        f'<ellipse cx="{w * .78:.0f}" cy="{h * .3:.0f}" rx="{w * .4:.0f}" ry="{h * .6:.0f}" fill="url(#n)"/>'
        f'{stars}{head}{body}</svg>\n', encoding="utf-8")


def hero():
    body = (circle(690, 125, 62, HERO_COLOR) + circle(668, 104, 46, WHITE, 'opacity=".14"')
            + f'<ellipse cx="690" cy="125" rx="112" ry="28" fill="none" stroke="{WHITE}" stroke-opacity=".6" '
              'stroke-width="3" transform="rotate(-18 690 125)"/>'
            + t(44, 76, "> transmission from", 13, HERO_COLOR, 700) + t(44, 130, g.USER, 44, WHITE, 800)
            + t(44, 166, clip(g.CONFIG["tagline"], 62), 13, WHITE)
            + t(44, 192, "interests: " + clip(g.CONFIG["interests"], 50), 12, DIM))
    save("space-hero.svg", 840, 250, HERO_COLOR, body, f"{g.USER} galaxy")


def tech():
    cx, cy = 420, 260
    orbits = [(130, 70, g.TECH[0][1], -90), (245, 130, g.TECH[1][1] + g.TECH[2][1], -54),
              (370, 185, g.TECH[3][1], -20)]
    body = circle(cx, cy, 42, TECH_COLOR, 'opacity=".2"') + circle(cx, cy, 28, TECH_COLOR)
    body += t(cx, cy + 6, "</>", 17, SKY_COLOR, 800, "middle")
    for rx, ry, items, start in orbits:
        body += (f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="none" stroke="{TECH_COLOR}" '
                 'stroke-opacity=".35" stroke-dasharray="3 6"/>')
        for i, (name, label) in enumerate(items):
            a = math.radians(start + i * 360 / len(items))
            x, y, data = cx + rx * math.cos(a), cy + ry * math.sin(a), g.icon(name)
            body += (f'<image href="{data}" x="{x - 20:.1f}" y="{y - 20:.1f}" width="40" height="40"/>' if data
                     else circle(x, y, 20, TECH_COLOR) + t(x, y + 5, label[:2], 13, SKY_COLOR, 700, "middle"))
            body += t(x, y + 34, label, 10, WHITE, anchor="middle")
    save("space-tech.svg", 840, 500, TECH_COLOR, body, "Tech stack in orbit", "Tech Orbits")


def stats(d):
    items = [("commits, all time", "commits_all"), ("commits, year", "commits"), ("contributions", "total"),
             ("public repos", "public_repos"), ("stars", "stars"), ("followers", "followers")]
    body = ""
    for i, (label, key) in enumerate(items):
        x = 85 + i * 134
        body += (circle(x, 118, 52, "none", f'stroke="{STATS_COLOR}" stroke-opacity=".25" stroke-width="7"')
                 + circle(x, 118, 43, "none", f'stroke="{STATS_COLOR}" stroke-width="2" stroke-dasharray="3 6"')
                 + t(x, 126, f"{d[key]:,}" if d else "—", 22, WHITE, 800, "middle")
                 + t(x, 195, label, 10, DIM, anchor="middle"))
    save("space-stats.svg", 840, 220, STATS_COLOR, body, "GitHub statistics", "Mission Telemetry", "public data")


def galaxy(d):
    cx, cy, body = 420, 270, ""
    days = [x for w in d["weeks"] for x in w] if d else []
    peak = max((x["contributionCount"] for x in days), default=0) or 1
    n = len(days) or 365
    for i in range(n):  # oldest day in the centre, today at the tip of an arm
        arm, step = i % 2, i / n
        a = arm * math.pi + step * 3.3 * math.pi
        r = 22 + step * 335
        rnd = random.Random(i)
        x = cx + r * math.cos(a) + rnd.uniform(-7, 7)
        y = cy + r * math.sin(a) * .56 + rnd.uniform(-7, 7)
        count = days[i]["contributionCount"] if days else 0
        if count:
            size = 2.6 + 6 * math.sqrt(count / peak)
            body += circle(x, y, size * 2.2, GALAXY_COLOR, 'opacity=".18"') + circle(x, y, size, GALAXY_COLOR)
        else:
            body += circle(x, y, 1.6, DIM, 'opacity=".45"')
    note = (f'{d["total"]:,} contributions · {sum(1 for x in days if x["contributionCount"])} active days'
            if d else "waiting for the first run")
    body += (circle(cx, cy, 9, WHITE) + t(26, 500, "each dot is one day · bigger star = more work", 11, DIM)
             + t(814, 500, note, 12, GALAXY_COLOR, 700, "end"))
    save("space-galaxy.svg", 840, 520, GALAXY_COLOR, body, "Contribution galaxy", "Contribution Galaxy", "past year")


def planets(d):
    body = ""
    langs = d["langs"] if d else []
    if langs:
        total = sum(v for _, v in langs)
        items = langs[:5]
        spare = iter(OTHER_PLANETS)
        step = 840 / len(items)
        for i, (name, v) in enumerate(items):
            color = PLANET_COLORS.get(name) or next(spare, DIM)
            share, x = v / total, step * (i + .5)
            r = 18 + 46 * math.sqrt(share)
            body += (circle(x, 140, r, color) + circle(x - r * .28, 140 - r * .28, r * .55, WHITE, 'opacity=".18"')
                     + f'<ellipse cx="{x:.1f}" cy="140" rx="{r * 1.5:.1f}" ry="{r * .32:.1f}" fill="none" '
                       f'stroke="{color}" stroke-opacity=".8" stroke-width="2" transform="rotate(-15 {x:.1f} 140)"/>'
                     + t(x, 225, clip(name, 16), 13, WHITE, 700, "middle")
                     + t(x, 244, f"{share * 100:.1f}%", 12, color, anchor="middle"))
    else:
        body = t(420, 145, "no planets discovered yet", 13, DIM, anchor="middle")
    save("space-planets.svg", 840, 265, PLANETS_COLOR, body, "Most used languages", "Language Planets",
         "size = share of code")


def radar(d):
    cx, cy, body = 205, 185, ""
    for r in (35, 70, 105):
        body += circle(cx, cy, r, "none", f'stroke="{RADAR_COLOR}" stroke-opacity=".3"')
    values = [(d or {}).get(k, 0) for k in ("reviews", "issues", "prs", "commits")]
    total = sum(values)
    body += f'<path d="M{cx} {cy}L{cx + 74} {cy - 74}A105 105 0 0 1 {cx + 105} {cy}Z" fill="{RADAR_COLOR}" opacity=".18"/>'
    labels = [("reviews", 0, -1), ("issues", 1, 0), ("PRs", 0, 1), ("commits", -1, 0)]
    for (label, dx, dy), v in zip(labels, values):
        share = v / total if total else 0
        r = 12 + 93 * math.sqrt(share)
        if v:
            body += circle(cx + dx * r, cy + dy * r, 9, RADAR_COLOR, 'opacity=".3"') + circle(cx + dx * r, cy + dy * r, 4, WHITE)
        body += t(cx + dx * 128, cy + dy * 126 + (4 if dy == 0 else 8), v, 14, RADAR_COLOR, 800, "middle")
        body += t(cx + dx * 128, cy + dy * 126 + (19 if dy == 0 else 21), label, 10, DIM, anchor="middle")
    save("space-radar.svg", 410, 340, RADAR_COLOR, body, "Activity radar", "Activity Radar", "past year")


def signals(d):
    repos = d["repos"][:5] if d else []
    body = "" if repos else t(205, 185, "no signals yet", 13, DIM, anchor="middle")
    peak = repos[0][1] if repos else 1
    for i, (name, n) in enumerate(repos):
        y = 76 + i * 52
        body += t(26, y, clip(name.split("/")[-1], 32), 13, WHITE, 700) + t(384, y, n, 13, SIGNAL_COLOR, 800, "end")
        lit = max(1, round(24 * n / peak))
        body += "".join(g.rect(26 + k * 15, y + 9, 10, 12, SIGNAL_COLOR, 3, "" if k < lit else 'opacity=".15"')
                        for k in range(24))
    save("space-signals.svg", 410, 340, SIGNAL_COLOR, body, "Repository contributions", "Repo Signals", "past year")


def projects(d):
    blocks = []
    for key, title, color in [("current", "On the Launch Pad", CURRENT_COLOR),
                              ("collaborations", "Allied Missions", COLLAB_COLOR),
                              ("future", "Uncharted Worlds", FUTURE_COLOR)]:
        items = g.CONFIG.get(key, [])
        if not items:
            continue
        cells = []
        for i, p in enumerate(items, 1):
            repo = p.get("repo", "")
            url = (repo if repo.startswith("https://") else f"https://github.com/{g.USER}/{repo}" if repo
                   else f"https://github.com/{g.USER}?tab=repositories")
            body = circle(48, 74, 22, color) + circle(41, 67, 12, WHITE, 'opacity=".2"')
            body += (f'<ellipse cx="48" cy="74" rx="34" ry="8" fill="none" stroke="{color}" stroke-width="2" '
                     'transform="rotate(-20 48 74)"/>')
            body += t(98, 38, title.upper(), 10, color, 700) + t(98, 62, clip(p["title"], 28), 17, WHITE, 800)
            lines = textwrap.wrap(p.get("description", ""), 40)
            if len(lines) > 3:
                lines = lines[:2] + [clip(" ".join(lines[2:]), 40)]
            body += "".join(t(98, 83 + k * 16, line, 11, DIM) for k, line in enumerate(lines))
            count = (d or {}).get("merged", {}).get(url.removeprefix("https://github.com/").rstrip("/"))
            if key == "collaborations" and count:
                body += t(98, 133, f"{count} merged PR" + ("s" if count > 1 else ""), 11, color, 700)
            body += t(98, 152, clip(p.get("tech", ""), 44), 10, color)
            name = f"space-{key}-{i}.svg"
            save(name, 410, 170, color, body, p["title"])
            alt = escape(p["title"], {'"': "&quot;"})
            cells.append(f'<a href="{escape(url)}"><img src="assets/{name}" width="410" alt="{alt}"></a>')
        blocks.append('<p align="center">\n' + "\n".join(cells) + "\n</p>")
    return blocks


def render(d):
    hero(), tech(), stats(d), galaxy(d), planets(d), radar(d), signals(d)

    def img(name, alt, width=840):
        return f'<img src="assets/{name}.svg" width="{width}" alt="{alt}">'

    def row(*cells):
        return '<p align="center">\n' + "\n".join(cells) + "\n</p>"

    parts = [row(img("space-hero", g.USER)), row(img("space-tech", "Tech stack")),
             row(img("space-stats", "GitHub statistics")), row(img("space-galaxy", "Contribution galaxy")),
             row(img("space-planets", "Languages")),
             row(img("space-radar", "Activity", 410), img("space-signals", "Repositories", 410))]
    (g.ROOT / "README.md").write_text("\n\n".join(parts + projects(d)) + "\n", encoding="utf-8")


def dashboard_readme():
    """A fresh copy of the dashboard layout, so switching back works."""
    def row(*cells):
        return '<p align="center">\n' + "\n".join(cells) + "\n</p>"

    def img(name, width=840):
        return f'<img src="assets/{name}.svg" width="{width}" alt="{name}">'

    parts = [row(img("banner")), row(img("section-tech")), row(img("tech")),
             row(img("stats", 410), img("languages", 410)), row(img("overview", 410), img("repositories", 410)),
             row(img("section-activity")), row(img("calendar")), row(img("calendar-3d")), row(img("activity")),
             "<!-- projects:start -->\n<!-- projects:end -->"]
    (g.ROOT / "README.md").write_text("\n\n".join(parts) + "\n", encoding="utf-8")


# ---------------------------------------------------------------- shared by the themes below
TERMINAL = {"bg": "#0C0F0A", "bar": "#1C2118", "text": "#D7E0D0", "dim": "#6B7564",
            "prompt": "#4ADE80", "key": "#FBBF24", "value": "#67E8F9"}
IDE = {"bg": "#1E1E2E", "bar": "#181825", "text": "#CDD6F4", "dim": "#6C7086",
       "keyword": "#CBA6F7", "string": "#A6E3A1", "number": "#FAB387", "type": "#89B4FA"}
LIGHT = {"bg": "#FFFFFF", "card": "#F6F5F2", "text": "#18181B", "dim": "#71717A", "accent": "#E11D48"}

GROUPS = [("current", "Currently working on"), ("collaborations", "Collaborations"), ("future", "Future projects")]


def img(name, alt, width=840):
    return f'<img src="assets/{name}.svg" width="{width}" alt="{escape(alt, {chr(34): "&quot;"})}">'


def row(*cells):
    return '<p align="center">\n' + "\n".join(cells) + "\n</p>"


def project_url(p):
    repo = p.get("repo", "")
    return (repo if repo.startswith("https://") else f"https://github.com/{g.USER}/{repo}" if repo
            else f"https://github.com/{g.USER}?tab=repositories")


def merged_note(d, p):
    n = (d or {}).get("merged", {}).get(project_url(p).removeprefix("https://github.com/").rstrip("/"))
    return f"{n} merged PR" + ("s" if n > 1 else "") if n else ""


def project_rows(d, draw):
    """One clickable card per project; draw(name, group title, project, note) writes the SVG."""
    parts = []
    for key, title in GROUPS:
        cells = []
        for i, p in enumerate(g.CONFIG.get(key, []), 1):
            name = f"{THEME}-{key}-{i}"
            draw(name, title, p, merged_note(d, p) if key == "collaborations" else "")
            cells.append(f'<a href="{escape(project_url(p))}">{img(name, p["title"], 410)}</a>')
        if cells:
            parts.append(row(*cells))
    return parts


def wrap3(s, width):
    lines = textwrap.wrap(s, width)
    return lines if len(lines) <= 3 else lines[:2] + [clip(" ".join(lines[2:]), width)]


def svg(name, w, h, body, label, font):
    g.ASSETS.mkdir(exist_ok=True)
    (g.ASSETS / f"{name}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" '
        f'aria-label="{escape(label)}" font-family="{font}">{body}</svg>\n', encoding="utf-8")


def heat(d, x0, y0, step, size, colors, rx):
    weeks = d["weeks"] if d else [[{"weekday": i, "contributionLevel": "NONE"} for i in range(7)]] * 53
    order = ["NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"]
    return "".join(g.rect(x0 + i * step, y0 + day["weekday"] * step, size, size,
                          colors[order.index(day["contributionLevel"])], rx)
                   for i, week in enumerate(weeks) for day in week)


def shares(d, n=5):
    langs = d["langs"] if d else []
    total = sum(v for _, v in langs) or 1
    return [(name, v / total) for name, v in langs[:n]]


def value(d, key):
    return f"{d[key]:,}" if d else "-"


STACK = [(group.title(), ", ".join(label for _, label in items)) for group, items in g.TECH]


# ---------------------------------------------------------------- terminal and IDE (line based)
def window(name, title, lines, c, w=840, numbers=False, extra="", extra_h=0, size=13):
    """lines: list of lines, each a list of (text, colour) pieces."""
    step = size + 8
    h = 62 + len(lines) * step + extra_h
    body = (g.rect(0, 0, w, h, c["bg"], 12) + g.rect(0, 0, w, 34, c["bar"], 12) + g.rect(0, 22, w, 12, c["bar"])
            + "".join(circle(18 + i * 18, 17, 5.5, col) for i, col in enumerate(["#FF5F57", "#FEBC2E", "#28C840"]))
            + t(w / 2, 22, title, 12, c["dim"], anchor="middle"))
    for i, pieces in enumerate(lines):
        y, x = 62 + i * step, 20
        if numbers:
            body += t(34, y, i + 1, 11, c["dim"], anchor="end")
            x = 50
        spans = "".join(f'<tspan fill="{col}">{escape(str(s))}</tspan>' for s, col in pieces)
        body += f'<text x="{x}" y="{y}" font-size="{size}" xml:space="preserve">{spans}</text>'
    svg(name, w, h, body + extra, title, MONO)


def terminal(d):
    c = TERMINAL
    txt, dim, key, val = c["text"], c["dim"], c["key"], c["value"]

    def cmd(s):
        return [("samsam@github", c["prompt"]), (":~$ ", dim), (s, txt)]

    window("terminal-about", "bash - whoami", [
        cmd("whoami"), [(g.USER, val)], [(g.CONFIG["tagline"], txt)],
        [("interests: ", key), (g.CONFIG["interests"], txt)], [],
        cmd("cat stack.yml"), *[[(f"{k.lower() + ':':<13}", key), (v, txt)] for k, v in STACK]], c)
    bars = [[(f"{name[:12]:<13}", key), ("█" * round(s * 40), val), ("░" * (40 - round(s * 40)), dim),
             (f" {s * 100:5.1f}%", txt)] for name, s in shares(d)] or [[("no data yet", dim)]]
    window("terminal-stats", "bash - gh stats", [
        cmd("gh stats --me"),
        *[[(f"{label:<22}", key), (value(d, k), val)] for label, k in [
            ("commits (all time)", "commits_all"), ("commits (year)", "commits"), ("pull requests", "prs"),
            ("issues", "issues"), ("code reviews", "reviews"), ("public repos", "public_repos"),
            ("stars", "stars")]],
        [], cmd("cloc --by-language"), *bars], c)
    greens = ["#1A2016", "#14532D", "#15803D", "#22C55E", "#86EFAC"]
    log = [cmd("git log --graph --since=1.year"),
           [(f'{value(d, "total")} contributions', val)]]
    window("terminal-graph", "bash - contributions", log, c, extra=heat(d, 34, 104, 14.6, 11.5, greens, 1),
           extra_h=112)

    def card(name, group, p, note):
        lines = [cmd(f"cd {p['title'].replace(' ', '-').lower()[:20]}"), [("# " + group + (" · " + note if note else ""), key)],
                 *[[(s, txt)] for s in (wrap3(p.get("description", ""), 46) + ["", "", ""])[:3]],
                 [(clip(p.get("tech", ""), 46), val)]]
        window(name, p["title"], lines, c, w=410, size=12)

    return [row(img("terminal-about", "About")), row(img("terminal-stats", "Statistics")),
            row(img("terminal-graph", "Contributions"))] + project_rows(d, card)


def ide(d):
    c = IDE
    txt, dim, kw, st, num, ty = (c[k] for k in ("text", "dim", "keyword", "string", "number", "type"))

    def prop(k, v, colour):
        return [(f"    public {'int' if colour == num else 'string'} ", kw), (k, txt), (" => ", dim), (v, colour), (";", dim)]

    window("ide-about", "Developer.cs", [
        [("namespace ", kw), ("GitHub.Profiles;", ty)], [],
        [("public sealed class ", kw), ("Developer", ty)], [("{", txt)],
        prop("Name", f'"{g.USER}"', st), prop("Building", f'"{clip(g.CONFIG["tagline"], 56)}"', st),
        prop("Interests", f'"{clip(g.CONFIG["interests"], 50)}"', st), [],
        *[[("    public string", kw), ("[] ", txt), (k.replace(" & ", "And"), ty), (" = [", dim),
           (", ".join(f'"{x}"' for x in v.split(", ")), st), ("];", dim)] for k, v in STACK],
        [("}", txt)]], c, numbers=True)
    stats = [("CommitsAllTime", "commits_all"), ("CommitsThisYear", "commits"), ("PullRequests", "prs"),
             ("Issues", "issues"), ("CodeReviews", "reviews"), ("PublicRepos", "public_repos")]
    window("ide-stats", "stats.json", [
        [("{", txt)], *[[(f'    "{label}"', ty), (": ", dim), (str(d[k]) if d else "null", num), (",", dim)]
                        for label, k in stats],
        [('    "Languages"', ty), (": {", dim)],
        *[[(f'        "{name}"', ty), (": ", dim), (f'"{s * 100:.1f}%"', st), (",", dim)] for name, s in shares(d)],
        [("    }", dim)], [("}", txt)]], c, numbers=True)
    greens = ["#313244", "#1F4D3A", "#2F7D55", "#4FB477", "#A6E3A1"]
    window("ide-graph", "contributions.log", [[(f'// {value(d, "total")} contributions in the past year', dim)]], c,
           extra=heat(d, 34, 86, 14.6, 11.5, greens, 2), extra_h=112)

    def card(name, group, p, note):
        ident = "".join(w[:1].upper() + w[1:] for w in p["title"].split())
        lines = [[("// " + group + (" · " + note if note else ""), dim)],
                 [("class ", kw), (clip(ident, 30), ty)],
                 *[[("/// " + s if s else "", st)] for s in (wrap3(p.get("description", ""), 42) + ["", "", ""])[:3]],
                 [(clip(p.get("tech", ""), 46), num)]]
        window(name, f"{ident}.cs", lines, c, w=410, size=12)

    return [row(img("ide-about", "About")), row(img("ide-stats", "Statistics")),
            row(img("ide-graph", "Contributions"))] + project_rows(d, card)


# ---------------------------------------------------------------- light, minimal
def light(d):
    c, font = LIGHT, "Georgia,'Times New Roman',serif"
    txt, dim, acc = c["text"], c["dim"], c["accent"]

    def panel(name, h, body, label):
        svg(name, 840, h, g.rect(0, 0, 840, h, c["bg"], 14) + body, label, font)

    def heading(s):
        return g.rect(40, 30, 28, 4, acc) + t(40, 62, s, 22, txt, 700)

    panel("light-hero", 230, g.rect(40, 36, 56, 6, acc) + t(40, 112, g.USER, 56, txt, 700)
          + t(40, 152, clip(g.CONFIG["tagline"], 70), 18, txt) + t(40, 182, clip(g.CONFIG["interests"], 70), 14, dim), g.USER)
    body = heading("Toolbox")
    for i, (k, v) in enumerate(STACK):
        y = 100 + i * 34
        body += t(40, y, k, 14, dim) + t(220, y, v, 16, txt) + g.rect(40, y + 11, 760, 1, "#E4E4E7")
    panel("light-tech", 230, body, "Tech stack")
    body = heading("In numbers")
    for i, (label, k) in enumerate([("commits, all time", "commits_all"), ("contributions, year", "total"),
                                    ("pull requests", "prs"), ("public repositories", "public_repos")]):
        x = 40 + i * 195
        body += t(x, 138, value(d, k), 48, txt, 700) + t(x, 164, label, 13, dim)
    x, key = 40, ""
    tones = [acc, "#18181B", "#F59E0B", "#0EA5E9", "#A1A1AA"]
    for i, (name, s) in enumerate(shares(d)):
        body += g.rect(x, 198, s * 760, 14, tones[i])
        x += s * 760
        key += g.rect(40 + i * 155, 232, 10, 10, tones[i], 5) + t(56 + i * 155, 242, f"{clip(name, 11)} {s * 100:.0f}%", 13, txt)
    panel("light-stats", 270, body + key, "Statistics")
    panel("light-graph", 210, heading("A year of work") + heat(d, 34, 84, 14.6, 11.5,
          ["#F0EFEC", "#FECDD3", "#FB7185", "#E11D48", "#881337"], 6), "Contributions")

    def card(name, group, p, note):
        body = g.rect(0, 0, 410, 170, c["card"], 14) + t(24, 34, group.upper(), 10, acc, 700)
        body += t(24, 64, clip(p["title"], 30), 22, txt, 700)
        body += "".join(t(24, 90 + k * 18, s, 13, dim) for k, s in enumerate(wrap3(p.get("description", ""), 50)))
        body += t(24, 152, clip(p.get("tech", ""), 36), 11, txt) + t(386, 152, note, 11, acc, 700, "end")
        svg(name, 410, 170, body, p["title"], font)

    return [row(img("light-hero", g.USER)), row(img("light-tech", "Tech stack")),
            row(img("light-stats", "Statistics")), row(img("light-graph", "Contributions"))] + project_rows(d, card)


if __name__ == "__main__":
    themes = {"terminal": terminal, "ide": ide, "light": light}
    if THEME not in ("dashboard", "space", *themes):
        sys.exit(f"unknown THEME: {THEME}")
    data = None if "--placeholder" in sys.argv else g.fetch()
    if THEME == "space":
        render(data)
    elif THEME == "dashboard":
        dashboard_readme()
        g.render(data)
    else:
        (g.ROOT / "README.md").write_text("\n\n".join(themes[THEME](data)) + "\n", encoding="utf-8")
    print("Theme drawn:", THEME)
