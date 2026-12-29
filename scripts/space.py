#!/usr/bin/env python3
"""Profile themes. Uses the data and config of generate.py, which stays unchanged.

  python scripts/space.py                 real data (needs GH_TOKEN)
  python scripts/space.py --placeholder   empty sky
"""
import math, random, re, shutil, sys, tempfile, textwrap
from pathlib import Path
from xml.sax.saxutils import escape

import generate as g

# Choose one: "dashboard"1, "space"1, "terminal"1, "ide"0, "game"1, "blueprint"1, "synthwave"1,
# "forest"1, "city", "ocean", "heartbeat", "construction", "fireworks"
THEME = "heartbeat"       # theme on GitHub
GITEA_THEME = "construction"     # theme for the Gitea profile ("" = none)
# Activity picture: "theme" (the theme's own), "forest", "city", "ocean",
# "heartbeat", "construction", "fireworks"
ACTIVITY_STYLE = "theme"        # on GitHub
GITEA_ACTIVITY_STYLE = "theme"  # on Gitea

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
GAME = {"bg": "#12061F", "off": "#2A1745", "text": "#FFF7ED", "dim": "#A78BBF",
        "pink": "#FF4D9D", "cyan": "#22D3EE", "yellow": "#FFD60A", "green": "#39FF88"}

BLUEPRINT = {"bg": "#0B2A4A", "line": "#BFE3FF", "accent": "#FFD166", "text": "#FFFFFF", "dim": "#9FC2E0",
             "titles": ["MATERIALS", "MEASUREMENTS", "LANGUAGE ELEVATION", "SITE LOG"]}
SYNTH = {"bg": "#1A0B2E", "pink": "#FF4FA3", "cyan": "#2DE2E6", "sun": "#FFC857", "text": "#FDF4FF",
         "dim": "#B79BD6", "titles": ["GEAR", "THE NUMBERS", "LANGUAGES", "NIGHT SHIFTS"]}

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


# ---------------------------------------------------------------- retro arcade
def game(d):
    c = GAME
    txt, dim = c["text"], c["dim"]

    def box(name, w, h, color, body, title):
        frame = (g.rect(0, 0, w, h, c["bg"]) + g.rect(6, 6, w - 12, h - 12, "none", 0, f'stroke="{color}" stroke-width="4"')
                 + "".join(g.rect(x, y, 10, 10, c["bg"]) + g.rect(x + 2, y + 2, 6, 6, color)
                           for x in (1, w - 11) for y in (1, h - 11)))
        head = g.rect(22, 0, len(title) * 10.5 + 24, 24, color) + t(34, 17, title, 15, c["bg"], 800)
        svg(name, w, h, frame + head + body, title, MONO)

    def blocks(x, y, share, color, n=30):
        lit = max(1, round(n * share)) if share else 0
        return "".join(g.rect(x + i * 14, y, 11, 14, color if i < lit else c["off"]) for i in range(n))

    hero = (t(40, 80, "PLAYER 1", 15, c["yellow"], 800) + t(40, 132, g.USER, 46, txt, 800)
            + t(40, 166, clip(g.CONFIG["tagline"], 62), 14, c["cyan"])
            + t(40, 192, "interests: " + clip(g.CONFIG["interests"], 50), 12, dim)
            + t(800, 192, "PRESS START ▶", 14, c["pink"], 800, "end"))
    # an original little invader drawn from pixels
    art = ["..#.....#..", "...#...#...", "..#######..", ".##.###.##.", "###########", "#.#######.#", "#.#.....#.#", "...##.##..."]
    hero += "".join(g.rect(660 + x * 12, 50 + y * 12, 12, 12, c["green"])
                    for y, line in enumerate(art) for x, p in enumerate(line) if p == "#")
    box("game-hero", 840, 220, c["pink"], hero, "START SCREEN")

    body, colors = "", [c["yellow"], c["cyan"], c["green"], c["pink"]]
    for i, (group, items) in enumerate(g.TECH):
        y = 52 + i * 48
        body += t(34, y + 22, group, 13, colors[i], 800)
        for k, (_, label) in enumerate(items):
            x = 220 + k * 190
            body += (g.rect(x, y, 176, 36, c["off"], 0, f'stroke="{colors[i]}" stroke-width="2"')
                     + t(x + 88, y + 23, label, 14, txt, 700, "middle"))
    box("game-inventory", 840, 260, c["yellow"], body, "INVENTORY")

    body = ""
    for i, (label, k) in enumerate([("COMMITS (ALL)", "commits_all"), ("COMMITS (YEAR)", "commits"),
                                    ("PULL REQUESTS", "prs"), ("ISSUES", "issues"), ("REVIEWS", "reviews"),
                                    ("REPOS", "public_repos"), ("STARS", "stars")]):
        y = 58 + i * 30
        body += (t(34, y, f"{i + 1}.", 14, dim) + t(72, y, label, 14, txt, 700)
                 + t(376, y, value(d, k).rjust(6, "0"), 16, c["yellow"], 800, "end"))
    box("game-scores", 410, 280, c["cyan"], body, "HIGH SCORES")
    body = "" if shares(d) else t(205, 150, "no data yet", 13, dim, anchor="middle")
    for i, (name, s) in enumerate(shares(d)):
        y = 50 + i * 44
        body += (t(30, y, clip(name, 20), 13, txt, 700) + t(380, y, f"{s * 100:.1f}%", 13, c["green"], 800, "end")
                 + blocks(30, y + 8, s, colors[i % 4], 25))
    box("game-power", 410, 280, c["green"], body, "SKILL POWER")

    greens = [c["off"], "#14532D", "#15803D", "#22C55E", "#86EFAC"]
    body = heat(d, 34, 72, 14.6, 12, greens, 0) + t(34, 52, f"{value(d, 'total')} contributions this year", 13, c["green"], 800)
    box("game-map", 840, 200, c["green"], body, "WORLD MAP")

    def card(name, group, p, note):
        key = name.split("-")[1]
        color, label = {"current": (c["green"], "MAIN QUEST"), "collaborations": (c["cyan"], "CO-OP MODE"),
                        "future": (c["pink"], "LOCKED QUEST")}[key]
        body = t(30, 62, clip(p["title"], 28), 19, txt, 800)
        body += "".join(t(30, 86 + k * 17, s, 11, dim) for k, s in enumerate(wrap3(p.get("description", ""), 50)))
        body += t(30, 142, note, 12, c["yellow"], 800) + t(30, 162, clip(p.get("tech", ""), 46), 11, color, 700)
        box(name, 410, 180, color, body, label)

    return [row(img("game-hero", g.USER)), row(img("game-inventory", "Tech stack")),
            row(img("game-scores", "Statistics", 410), img("game-power", "Languages", 410)),
            row(img("game-map", "Contributions"))] + project_rows(d, card)


# ---------------------------------------------------------------- blueprint
STATS_LIST = [("commits, all time", "commits_all"), ("commits, year", "commits"), ("pull requests", "prs"),
              ("public repos", "public_repos")]


# ---------------------------------------------------------------- one small symbol per theme
def motif(kind, x, y, s, color, i=0):
    """Theme symbol centred on (x, y), about 2*s wide."""
    if kind == "forest":
        return g.rect(x - s * .12, y + s * .45, s * .24, s * .5, FOREST["trunk"]) + "".join(
            f'<path d="M{x - s * w:.1f} {y + s * b:.1f}L{x:.1f} {y + s * a:.1f}L{x + s * w:.1f} {y + s * b:.1f}Z" fill="{color}"/>'
            for a, b, w in ((-.35, .55, .8), (-.7, .1, .65), (-1, -.35, .5)))
    if kind == "city":
        return g.rect(x - s * .55, y - s, s * 1.1, s * 2, color, 2, 'opacity=".35"') + "".join(
            g.rect(x - s * .35 + a * s * .45, y - s * .75 + b * s * .45, s * .25, s * .28, color)
            for a in range(2) for b in range(4) if (a + b + i) % 4)
    if kind == "ocean":
        return (f'<ellipse cx="{x + s * .15:.1f}" cy="{y}" rx="{s * .75:.1f}" ry="{s * .48:.1f}" fill="{color}"/>'
                f'<path d="M{x - s * .45:.1f} {y}l{-s * .55:.1f} {-s * .45:.1f}v{s * .9:.1f}z" fill="{color}"/>'
                + circle(x + s * .5, y - s * .12, max(1, s * .1), OCEAN["sea"]))
    if kind == "heartbeat":
        return (f'<path d="M{x - s} {y}h{s * .55:.1f}l{s * .2:.1f} {-s * .8:.1f}l{s * .3:.1f} {s * 1.5:.1f}l{s * .25:.1f} '
                f'{-s * .7:.1f}h{s * .7:.1f}" fill="none" stroke="{color}" stroke-width="{max(1.5, s * .13):.1f}" stroke-linejoin="round"/>')
    if kind == "construction":
        w, h = s * .95, s * .55
        return "".join(g.rect(bx, by, w, h, color, 2) for bx, by in (
            (x - s, y + s * .1), (x + s * .05, y + s * .1), (x - w / 2, y - h)))
    if kind == "fireworks":
        return circle(x, y, s * .12, color) + "".join(
            f'<path d="M{x + s * .35 * math.cos(a):.1f} {y + s * .35 * math.sin(a):.1f}L{x + s * math.cos(a):.1f} '
            f'{y + s * math.sin(a):.1f}" stroke="{color}" stroke-width="{max(1.5, s * .11):.1f}" stroke-linecap="round"/>'
            for a in (k * math.pi / 5 for k in range(10)))
    if kind == "blueprint":  # a drafting target with dimension ticks
        return (circle(x, y, s * .7, "none", f'stroke="{color}" stroke-width="1.5"')
                + f'<path d="M{x - s} {y}h{s * 2}M{x} {y - s}v{s * 2}" stroke="{color}" stroke-width="1"/>')
    if kind == "synthwave":  # a striped sunset
        return circle(x, y, s * .85, color) + "".join(
            g.rect(x - s, y + s * k, s * 2, s * .09 + k * s * .1, SYNTH["bg"]) for k in (.05, .35, .65))
    return ""


def simple_theme(d, prefix, font, frame, heading, c, accents, greens, hero_art, chart, activity=None):
    """Hero, tools, numbers, one signature chart, calendar and project cards in one visual style."""
    def panel(name, h, body, label, w=840):
        svg(f"{prefix}-{name}", w, h, frame(w, h) + body, label, font)

    txt, dim = c["text"], c["dim"]
    panel("hero", 230, hero_art + t(40, 100, g.USER, 46, txt, 800)
          + t(40, 142, clip(g.CONFIG["tagline"], 60), 14, accents[0])
          + t(40, 170, clip(g.CONFIG["interests"], 56), 12, dim), g.USER)
    body = heading(c["titles"][0])
    for col, (group, items) in enumerate(g.TECH):
        x, color = 135 + col * 190, accents[col % len(accents)]
        body += t(x, 76, group.title(), 13, color, 800, "middle")
        for i, (_, label) in enumerate(items):
            y = 112 + i * 40
            body += motif(prefix, x - 58, y - 5, 13, color, i) + t(x - 34, y, label, 14, txt)
    panel("tech", 225, body, "Tech stack")
    body = heading(c["titles"][1])
    for i, (label, k) in enumerate(STATS_LIST):
        x = 130 + i * 193
        color = accents[i % len(accents)]
        body += motif(prefix, x, 92, 30, color, i)
        body += t(x, 166, value(d, k), 38, color, 800, "middle") + t(x, 190, label, 12, dim, anchor="middle")
    panel("stats", 212, body, "Statistics")
    panel("languages", 290, heading(c["titles"][2]) + chart(d), "Languages")
    if activity:
        activity(d, f"{prefix}-calendar")
    else:
        panel("calendar", 200, heading(c["titles"][3]) + t(800, 36, f"{value(d, 'total')} this year", 12, dim, anchor="end")
              + heat(d, 34, 66, 14.6, 11.5, greens, 2), "Contributions")

    def card(name, group, p, note):
        body = frame(410, 180) + motif(prefix, 366, 48, 24, accents[0], len(name)) + t(24, 34, group.upper(), 10, accents[1], 700) + t(24, 66, clip(p["title"], 28), 20, txt, 800)
        body += "".join(t(24, 92 + k * 17, s, 11, dim) for k, s in enumerate(wrap3(p.get("description", ""), 50)))
        body += t(24, 160, clip(p.get("tech", ""), 36), 11, accents[0]) + t(386, 160, note, 11, accents[2], 700, "end")
        svg(name, 410, 180, body, p["title"], font)

    parts = [row(img(f"{prefix}-{n}", n)) for n in ("hero", "tech", "stats", "languages", "calendar")]
    return parts + project_rows(d, card)


def blueprint(d):
    c = BLUEPRINT
    line, accent = c["line"], c["accent"]

    def frame(w, h):
        grid = "".join(f'<path d="M{x} 0V{h}" stroke="{line}" stroke-opacity=".12"/>' for x in range(20, w, 20))
        grid += "".join(f'<path d="M0 {y}H{w}" stroke="{line}" stroke-opacity=".12"/>' for y in range(20, h, 20))
        return (g.rect(0, 0, w, h, c["bg"]) + grid + g.rect(8, 8, w - 16, h - 16, "none", 0, f'stroke="{line}" stroke-width="1.5"'))

    def heading(s):
        return t(28, 36, s, 15, accent, 800) + f'<path d="M28 46H260" stroke="{accent}" stroke-dasharray="8 4"/>'

    # a building drawn like a plan, with dimension lines
    art = f'<g fill="none" stroke="{line}" stroke-width="1.5"><path d="M620 190V70L700 36L780 70V190Z"/><path d="M684 190V150H716V190"/>'
    art += "".join(f'<path d="M{x} {y}h24v22h-24z"/>' for x in (640, 688, 736) for y in (82, 116))
    art += f'<path d="M620 206H780M620 200v12M780 200v12" stroke="{accent}"/></g>'

    def chart(d):
        body = "" if shares(d) else t(420, 160, "no data yet", 13, c["dim"], anchor="middle")
        for i, (name, s) in enumerate(shares(d)):
            x, h = 90 + i * 150, max(4, s * 170)
            body += (g.rect(x, 250 - h, 60, h, line, 0, f'fill-opacity=".18" stroke="{line}" stroke-width="1.5"')
                     + t(x + 30, 242 - h, f"{s * 100:.1f}%", 12, accent, 700, "middle")
                     + t(x + 30, 270, clip(name, 14), 12, c["text"], anchor="middle"))
        return body + f'<path d="M50 250H790" stroke="{line}" stroke-width="1.5"/>'

    greens = ["#14406B", "#2C6A9E", "#4E97C9", "#8CC4EA", "#FFFFFF"]
    return simple_theme(d, "blueprint", MONO, frame, heading, c, [accent, line, accent, line], greens, art, chart)


def synthwave(d):
    c = SYNTH
    pink, cyan, sun = c["pink"], c["cyan"], c["sun"]

    def frame(w, h):
        return (g.rect(0, 0, w, h, c["bg"], 16)
                + g.rect(3, 3, w - 6, h - 6, "none", 14, f'stroke="{pink}" stroke-opacity=".7" stroke-width="2"'))

    def heading(s):
        return t(28, 36, s, 16, cyan, 800) + g.rect(28, 46, 120, 3, pink)

    art = circle(690, 118, 78, sun) + "".join(g.rect(600, y, 180, h, c["bg"]) for y, h in ((122, 3), (137, 5), (153, 7), (171, 9)))
    art += f'<path d="M560 190H820" stroke="{pink}" stroke-width="2"/>'
    art += "".join(f'<path d="M690 190L{x} 224" stroke="{pink}" stroke-opacity=".7"/>' for x in range(560, 821, 40))
    art += "".join(f'<path d="M560 {y}H820" stroke="{pink}" stroke-opacity=".5"/>' for y in (198, 210))

    def chart(d):
        body = "" if shares(d) else t(420, 160, "no data yet", 13, c["dim"], anchor="middle")
        for i, (name, s) in enumerate(shares(d)):
            y, color = 66 + i * 43, [pink, cyan, sun][i % 3]
            body += (t(40, y + 14, clip(name, 16), 13, c["text"], 700) + g.rect(200, y, 520, 18, "#2D1657", 9)
                     + g.rect(200, y, max(18, 520 * s), 18, color, 9) + t(800, y + 14, f"{s * 100:.1f}%", 13, color, 800, "end"))
        return body

    greens = ["#2D1657", "#6D2A8F", "#B5339A", "#FF4FA3", "#FFC857"]
    return simple_theme(d, "synthwave", MONO, frame, heading, c, [pink, cyan, sun, pink], greens, art, chart)


# ---------------------------------------------------------------- animated activity styles
FOREST = {"sky": "#08131F", "ground": "#14301F", "trunk": "#7C4A2D", "leaf": ["#166534", "#16A34A", "#4ADE80"], "moon": "#FEF3C7"}
CITY = {"sky": "#0B1026", "building": "#1C2448", "dark": "#2A335C", "light": "#FFD166", "moon": "#E2E8F0"}
MOTION = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"


def animated(name, h, bg, css, body, title, note, color):
    svg(name, 840, h, f"<style>{css}{MOTION}</style>" + g.rect(0, 0, 840, h, bg, 16) + body
        + t(26, 34, title, 16, color, 800) + t(814, 34, note, 12, color, anchor="end"), title, MONO)


def weekly(d):
    return [sum(x["contributionCount"] for x in w) for w in d["weeks"]] if d else [0] * 53


def total_note(d):
    return f"{value(d, 'total')} contributions this year" if d else "waiting for the first run"


def forest(d, name):
    c, weeks = FOREST, weekly(d)
    peak = max(weeks) or 1
    css = (".s{animation:s 4s ease-in-out infinite alternate;transform-box:fill-box;transform-origin:50% 100%}"
           "@keyframes s{from{transform:rotate(-2.5deg)}to{transform:rotate(2.5deg)}}")
    body = circle(720, 80, 26, c["moon"]) + circle(709, 72, 22, c["sky"])
    half = (len(weeks) + 1) // 2
    for r, ground in enumerate((205, 350)):
        body += g.rect(20, ground, 800, 8, c["ground"], 4)
        for i, n in enumerate(weeks[r * half:(r + 1) * half]):
            x = 36 + i * 29.5
            if not n:  # quiet week: a tuft of grass
                body += f'<path d="M{x - 4} {ground}l2 -7l2 5l2 -8l2 10z" fill="{c["leaf"][0]}"/>'
                continue
            k = math.sqrt(n / peak)
            h, w = 30 + 80 * k, 8 + 8 * k
            tree = g.rect(x - 2, ground - h * .35, 4, h * .35, c["trunk"])
            for level, shade_ in enumerate(c["leaf"]):
                base, top, wide = ground - h * (.22 + .2 * level), ground - h * (.62 + .19 * level), w * (1.35 - .25 * level)
                tree += f'<path d="M{x - wide:.1f} {base:.1f}L{x:.1f} {top:.1f}L{x + wide:.1f} {base:.1f}Z" fill="{shade_}"/>'
            body += f'<g class="s" style="animation-delay:-{i % 7 * .6:.1f}s">{tree}</g>'
    body += t(26, 378, "one tree per week · taller = more work · grass = quiet week", 11, c["leaf"][2])
    animated(name, 395, c["sky"], css, body, "Contribution Forest", total_note(d), c["leaf"][2])


def night_city(d, name):
    c, weeks = CITY, weekly(d)
    css = (".w{animation:w 3s steps(1) infinite}@keyframes w{0%,86%{opacity:1}87%,100%{opacity:.25}}"
           ".m{animation:m 9s ease-in infinite;opacity:0}@keyframes m{0%,85%{opacity:0;transform:translate(0,0)}"
           "87%{opacity:1}100%{opacity:0;transform:translate(-220px,90px)}}")
    rnd = random.Random("city")
    body = "".join(circle(rnd.uniform(10, 830), rnd.uniform(48, 190), rnd.choice([.7, 1, 1.5]), c["moon"], 'opacity=".5"')
                   for _ in range(70))
    body += circle(100, 92, 24, c["moon"]) + f'<g class="m">{g.rect(700, 60, 34, 2, c["moon"], 1)}</g>'
    ground = 345
    for i, n in enumerate(weeks):
        x = 22 + i * 15.05
        rows = min(30, max(2, math.ceil(n / 2) + 1))
        h = rows * 8 + 8
        body += g.rect(x, ground - h, 13, h, c["building"], 1)
        lit = min(n, rows * 2)
        for k in range(rows * 2):  # windows light up from the street upwards, one per contribution
            wx, wy = x + 2 + (k % 2) * 5, ground - 10 - (k // 2) * 8
            extra = f'class="w" style="animation-delay:-{(i * 7 + k) % 30 * .1:.1f}s"' if k < lit and (i + k) % 9 == 0 else ""
            body += g.rect(wx, wy, 4, 5, c["light"] if k < lit else c["dark"], 0, extra)
    body += g.rect(20, ground, 800, 4, c["dark"]) + t(26, 372, "one building per week · one lit window per contribution (max 60)", 11, c["moon"])
    animated(name, 390, c["sky"], css, body, "Night City", total_note(d), c["light"])


# ---------------------------------------------------------------- more animated activity styles
OCEAN = {"sea": "#03263A", "bg": "#03263A", "text": "#ECFEFF", "dim": "#7FB7C9", "sand": "#C9A86A", "weed": "#10B981",
         "foam": "#67E8F9", "fish": ["#FBBF24", "#FB7185", "#67E8F9", "#A78BFA"],
         "titles": ["GEAR ON BOARD", "DEPTH GAUGE", "WHAT'S IN THE NET"]}
PULSE = {"bg": "#04110C", "grid": "#0F3D2B", "line": "#34F5A0", "alert": "#FF5C7A", "text": "#E8FFF4", "dim": "#6FA88C",
         "amber": "#FFD166", "titles": ["EQUIPMENT", "VITAL SIGNS", "BLOOD TEST"]}
BUILD = {"bg": "#1C1917", "brick": ["#C2410C", "#EA580C", "#9A3412"], "steel": "#A8A29E", "yellow": "#FACC15",
         "text": "#FAFAF9", "dim": "#A8A29E", "titles": ["TOOLBOX", "SITE REPORT", "MATERIALS USED"]}
FIRE = {"bg": "#0D0716", "text": "#FFF8F0", "dim": "#9D8CB8",
        "sparks": ["#FF4D6D", "#FFD60A", "#4CC9F0", "#80ED99", "#C77DFF"],
        "titles": ["THE LINEUP", "COUNTDOWN", "COLOURS IN THE SKY"]}


def ocean_style(d, name):
    c, weeks = OCEAN, weekly(d)
    peak = max(weeks) or 1
    css = (".f{animation:f 7s ease-in-out infinite alternate}@keyframes f{from{transform:translateX(-14px)}to{transform:translateX(14px)}}"
           ".b{animation:b 6s linear infinite}@keyframes b{from{transform:translateY(0);opacity:.7}to{transform:translateY(-230px);opacity:0}}")
    rnd = random.Random("sea")
    body = "".join(f'<circle class="b" style="animation-delay:-{rnd.uniform(0, 6):.1f}s" cx="{rnd.uniform(20, 820):.0f}" '
                   f'cy="330" r="{rnd.uniform(2, 5):.1f}" fill="none" stroke="{c["foam"]}"/>' for _ in range(16))
    body += "".join(f'<path d="M{x} 352q-12 -22 0 -40t0 -40" fill="none" stroke="{c["weed"]}" stroke-width="5" '
                    'stroke-linecap="round" opacity=".7"/>' for x in (40, 66, 300, 560, 780, 804))
    body += g.rect(0, 348, 840, 20, c["sand"], 0)
    active = [(i, n) for i, n in enumerate(weeks) if n]
    for k, (i, n) in enumerate(active):  # later weeks swim further right
        x, y = 50 + i * 14, 80 + (i * 67) % 230
        s, color, way = 7 + 15 * math.sqrt(n / peak), c["fish"][k % 4], 1 if k % 2 else -1
        body += (f'<g class="f" style="animation-delay:-{k % 9 * .8:.1f}s">'
                 f'<ellipse cx="{x}" cy="{y}" rx="{s:.1f}" ry="{s * .6:.1f}" fill="{color}"/>'
                 f'<path d="M{x - way * s * .8:.1f} {y}l{-way * s * .8:.1f} {-s * .55:.1f}v{s * 1.1:.1f}z" fill="{color}"/>'
                 + circle(x + way * s * .5, y - s * .12, max(1.2, s * .11), c["sea"]) + "</g>")
    body += t(26, 385, "one fish per active week · bigger = more work · left is older", 11, c["foam"])
    animated(name, 398, c["sea"], css, body, "Commit Ocean", total_note(d), c["foam"])


def heartbeat_style(d, name):
    c, weeks = PULSE, weekly(d)
    peak = max(weeks) or 1
    css = (".h{stroke-dasharray:1000;animation:h 6s linear infinite}@keyframes h{from{stroke-dashoffset:1000}to{stroke-dashoffset:0}}"
           ".o{animation:o 1s ease-in-out infinite}@keyframes o{50%{opacity:.25}}")
    body = "".join(f'<path d="M{x} 52V300" stroke="{c["grid"]}"/>' for x in range(30, 831, 25))
    body += "".join(f'<path d="M30 {y}H830" stroke="{c["grid"]}"/>' for y in range(52, 301, 31))
    base, path = 230, "M30 230"
    for i, n in enumerate(weeks):  # one beat per week
        x, k = 30 + i * 15.09, math.sqrt(n / peak)
        path += (f"L{x + 4:.1f} {base}L{x + 6:.1f} {base + 26 * k:.1f}L{x + 8:.1f} {base - 165 * k:.1f}"
                 f"L{x + 11:.1f} {base + 34 * k:.1f}L{x + 13:.1f} {base}" if n else f"L{x + 15:.1f} {base}")
    path += "L830 230"
    body += (f'<path d="{path}" fill="none" stroke="{c["line"]}" stroke-opacity=".5" stroke-width="2"/>'
             f'<path class="h" pathLength="1000" d="{path}" fill="none" stroke="{c["line"]}" stroke-width="2.5"/>')
    active = sum(1 for n in weeks if n)
    body += (f'<g class="o">{circle(40, 328, 7, c["alert"])}</g>' + t(56, 333, f"{active} active weeks · best week: {max(weeks)}", 13, c["alert"], 700)
             + t(814, 333, "one beat per active week · taller = more work", 11, c["dim"], anchor="end"))
    animated(name, 350, c["bg"], css, body, "Heartbeat Monitor", total_note(d), c["line"])


def construction_style(d, name):
    c, weeks = BUILD, weekly(d)
    peak = max(weeks) or 1
    css = (".d{animation:d .7s ease-out backwards}@keyframes d{from{transform:translateY(-40px)}}"
           ".c{animation:c 6s ease-in-out infinite alternate}@keyframes c{from{transform:translateX(0)}to{transform:translateX(-260px)}}")
    ground, body = 330, ""
    for i, n in enumerate(weeks):  # a column of bricks per week, dropped in week order
        x = 24 + i * 14.95
        for k in range(math.ceil(22 * n / peak)):
            body += (f'<g class="d" style="animation-delay:{i * .05 + k * .02:.2f}s">'
                     + g.rect(x, ground - (k + 1) * 9, 13, 8, c["brick"][(i + k) % 3], 1) + "</g>")
    body += g.rect(20, ground, 800, 5, c["steel"])
    body += (f'<path d="M20 62H820" stroke="{c["yellow"]}" stroke-width="6"/>'
             f'<path d="M20 62l20 14 20 -14" fill="none" stroke="{c["yellow"]}"/>'
             f'<g class="c"><path d="M660 62V104" stroke="{c["steel"]}" stroke-width="2"/>'
             + g.rect(645, 104, 30, 14, c["brick"][1], 2) + g.rect(650, 56, 20, 10, c["steel"], 2) + "</g>")
    body += t(26, 358, "one column per week · taller = more work" if d else "waiting for the first delivery", 11, c["yellow"])
    animated(name, 372, c["bg"], css, body, "Under Construction", total_note(d), c["yellow"])


def fireworks_style(d, name):
    c, weeks = FIRE, weekly(d)
    peak = max(weeks) or 1
    css = (".k{animation:k 3.2s ease-out infinite;transform-box:fill-box;transform-origin:center}"
           "@keyframes k{0%{transform:scale(.15);opacity:0}15%{opacity:1}55%{transform:scale(1);opacity:1}100%{transform:scale(1.12);opacity:.35}}")
    body = ""
    for i, n in enumerate(weeks):
        if not n:
            continue
        x, y = 46 + i * 14.4, 90 + (i * 83) % 170
        r, color, rays = 9 + 30 * math.sqrt(n / peak), c["sparks"][i % 5], min(16, 6 + n // 2)
        burst = circle(x, y, 2.5, color)
        for k in range(rays):
            a = 2 * math.pi * k / rays
            burst += (f'<path d="M{x + r * .35 * math.cos(a):.1f} {y + r * .35 * math.sin(a):.1f}L{x + r * math.cos(a):.1f} '
                      f'{y + r * math.sin(a):.1f}" stroke="{color}" stroke-width="2" stroke-linecap="round"/>'
                      + circle(x + r * 1.2 * math.cos(a), y + r * 1.2 * math.sin(a), 1.4, color))
        body += f'<g class="k" style="animation-delay:-{(i * 7) % 32 * .1:.1f}s">{burst}</g>'
    body += g.rect(0, 318, 840, 2, c["dim"], 0, 'opacity=".4"')
    body += t(26, 345, "one firework per active week · bigger = more work · left is older", 11, c["dim"])
    animated(name, 360, c["bg"], css, body, "Commit Fireworks", total_note(d), c["sparks"][1])


# ---------------------------------------------------------------- matching themes (a full set each)
def lang_columns(d, c, draw_one):
    body = "" if shares(d) else t(420, 160, "no data yet", 13, c["dim"], anchor="middle")
    for i, (name, s) in enumerate(shares(d)):
        x = 100 + i * 160
        body += draw_one(i, x, s) + t(x, 262, clip(name, 14), 12, c["text"], 700, "middle")
        body += t(x, 278, f"{s * 100:.1f}%", 11, c["dim"], anchor="middle")
    return body


def themed(d, prefix, c, accents, edge, art, column, activity):
    def frame(w, h):
        return g.rect(0, 0, w, h, c["bg"], 16) + g.rect(2, 2, w - 4, h - 4, "none", 15, f'stroke="{edge}" stroke-opacity=".6" stroke-width="2"')

    def heading(s):
        return t(28, 36, s, 16, accents[0], 800) + g.rect(28, 46, 60, 3, accents[1], 1)

    return simple_theme(d, prefix, MONO, frame, heading, c, accents, None, art,
                        lambda data: lang_columns(data, c, column), activity)


def forest_theme(d):
    f = FOREST
    c = {"bg": f["sky"], "text": "#F0FDF4", "dim": "#86A894", "titles": ["RANGER KIT", "FIELD NOTES", "SPECIES"]}
    leaf = f["leaf"]

    def tree(x, base, h, w):
        return g.rect(x - 4, base - h * .3, 8, h * .3, f["trunk"]) + "".join(
            f'<path d="M{x - w * (1 - .2 * k):.1f} {base - h * (.2 + .22 * k):.1f}L{x} {base - h * (.62 + .19 * k):.1f}'
            f'L{x + w * (1 - .2 * k):.1f} {base - h * (.2 + .22 * k):.1f}Z" fill="{leaf[k]}"/>' for k in range(3))

    art = circle(770, 58, 24, f["moon"]) + tree(620, 205, 100, 30) + tree(690, 205, 150, 40) + tree(760, 205, 115, 33)
    art += g.rect(580, 205, 220, 6, f["ground"], 3)
    return themed(d, "forest", c, [leaf[2], f["moon"], leaf[1], leaf[2]], leaf[0], art,
                  lambda i, x, s: tree(x, 240, 40 + 140 * s, 16 + 22 * s), forest)


def city_theme(d):
    n = CITY
    c = {"bg": n["sky"], "text": "#F8FAFC", "dim": "#94A3B8", "titles": ["CITY SERVICES", "CENSUS", "DISTRICTS"]}

    def tower(x, base, w, h):
        return g.rect(x - w / 2, base - h, w, h, n["building"], 2) + "".join(
            g.rect(x - w / 2 + 6 + a * 12, base - h + 8 + b * 12, 6, 7, n["light"] if (a + b) % 3 else n["dark"])
            for a in range(int((w - 8) // 12)) for b in range(int((h - 8) // 12)))

    art = circle(590, 62, 20, n["moon"]) + tower(640, 208, 46, 100) + tower(700, 208, 54, 156) + tower(766, 208, 46, 120)
    return themed(d, "city", c, [n["light"], n["moon"], "#60A5FA", n["light"]], n["dark"], art,
                  lambda i, x, s: tower(x, 240, 54, max(20, 180 * s)), night_city)


def ocean_theme(d):
    c = OCEAN
    fish = c["fish"]
    art = "".join(circle(x, y, r, "none", f'stroke="{c["foam"]}" stroke-width="2"') for x, y, r in
                  ((760, 60, 12), (738, 100, 7), (772, 128, 5)))
    art += (f'<ellipse cx="660" cy="125" rx="62" ry="38" fill="{fish[0]}"/><path d="M604 125l-38 -30v60z" fill="{fish[0]}"/>'
            + circle(694, 114, 6, c["bg"]))
    return themed(d, "ocean", c, [c["foam"], fish[0], fish[1], fish[3]], c["foam"], art,
                  lambda i, x, s: circle(x, 150, 16 + 60 * math.sqrt(s), fish[i % 4], 'fill-opacity=".8"')
                  + circle(x - 8, 138, 5, "#FFFFFF", 'opacity=".5"'), ocean_style)


def heartbeat_theme(d):
    c = PULSE
    art = f'<path d="M560 125h60l12 -20 14 20h16l16 -78 20 130 16 -52h20l14 -22 12 22h20" fill="none" stroke="{c["line"]}" stroke-width="4" stroke-linejoin="round"/>'
    tones = [c["line"], c["alert"], c["amber"]]

    def column(i, x, s):
        return (g.rect(x - 18, 70, 36, 170, "none", 18, f'stroke="{c["grid"]}" stroke-width="3"')
                + g.rect(x - 13, 235 - max(26, 160 * s), 26, max(26, 160 * s), tones[i % 3], 13))

    return themed(d, "heartbeat", c, [c["line"], c["alert"], c["amber"], c["line"]], c["line"], art, column, heartbeat_style)


def construction_theme(d):
    c = BUILD
    brick = c["brick"]
    art = "".join(g.rect(580 + col * 44 + (row_ % 2) * 22, 186 - row_ * 22, 40, 18, brick[(row_ + col) % 3], 2)
                  for row_ in range(6) for col in range(5 - row_ // 2))
    art += f'<path d="M560 36H800M780 36V70" stroke="{c["yellow"]}" stroke-width="6"/>'

    def column(i, x, s):
        return "".join(g.rect(x - 30, 232 - k * 12, 60, 10, brick[(i + k) % 3], 2) for k in range(max(1, round(s * 15))))

    return themed(d, "construction", c, [c["yellow"], brick[1], c["steel"], c["yellow"]], c["yellow"], art, column, construction_style)


def fireworks_theme(d):
    c = FIRE
    sparks = c["sparks"]

    def burst(x, y, r, color):
        return circle(x, y, 4, color) + "".join(
            f'<path d="M{x + r * .35 * math.cos(a):.1f} {y + r * .35 * math.sin(a):.1f}L{x + r * math.cos(a):.1f} '
            f'{y + r * math.sin(a):.1f}" stroke="{color}" stroke-width="3" stroke-linecap="round"/>'
            for a in (k * math.pi / 7 for k in range(14)))

    art = burst(690, 100, 66, sparks[0]) + burst(600, 62, 34, sparks[2]) + burst(770, 170, 38, sparks[1])
    return themed(d, "fireworks", c, [sparks[1], sparks[0], sparks[2], sparks[4]], sparks[4], art,
                  lambda i, x, s: burst(x, 150, 22 + 55 * math.sqrt(s), sparks[i % 5]), fireworks_style)


STYLES = {"forest": forest, "city": night_city, "ocean": ocean_style, "heartbeat": heartbeat_style,
          "construction": construction_style, "fireworks": fireworks_style}
THEME_ACTIVITY = r'<img src="assets/(?:space-galaxy|terminal-graph|ide-graph|game-map|blueprint-calendar|synthwave-calendar|forest-calendar|city-calendar|ocean-calendar|heartbeat-calendar|construction-calendar|fireworks-calendar|calendar-3d)\.svg"[^>]*>'


def apply_style(style, data):
    """Swap the theme's own activity picture for the chosen animated one."""
    if style == "theme":
        return
    if style not in STYLES:
        sys.exit(f"unknown activity style: {style}")
    name = f"activity-{style}"
    STYLES[style](data, name)
    readme = g.ROOT / "README.md"
    tag = img(name, f"{style} activity")
    readme.write_text(re.sub(THEME_ACTIVITY, lambda _: tag, readme.read_text(encoding="utf-8"), count=1), encoding="utf-8")


def draw(theme, data, style="theme"):
    """Write README.md and assets/ for one theme under g.ROOT."""
    global THEME
    THEME = theme  # project card file names use it
    themes = {"terminal": terminal, "ide": ide, "game": game,
              "blueprint": blueprint, "synthwave": synthwave,
              "forest": forest_theme, "city": city_theme, "ocean": ocean_theme, "heartbeat": heartbeat_theme,
              "construction": construction_theme, "fireworks": fireworks_theme}
    if theme == "space":
        render(data)
    elif theme == "dashboard":
        dashboard_readme()
        g.render(data)
    elif theme in themes:
        (g.ROOT / "README.md").write_text("\n\n".join(themes[theme](data)) + "\n", encoding="utf-8")
    else:
        sys.exit(f"unknown theme: {theme}")
    apply_style(style, data)


def draw_gitea(data):
    """A second theme in assets/gitea/, with a README that loads the pictures from GitHub."""
    root, assets = g.ROOT, g.ASSETS
    with tempfile.TemporaryDirectory() as tmp:
        g.ROOT, g.ASSETS = Path(tmp), Path(tmp) / "assets"
        g.ASSETS.mkdir()
        draw(GITEA_THEME, data, GITEA_ACTIVITY_STYLE)
        readme = (g.ROOT / "README.md").read_text(encoding="utf-8")
        raw = f"https://raw.githubusercontent.com/{g.USER}/{g.USER}/main/assets/gitea/"
        out = assets / "gitea"
        shutil.copytree(g.ASSETS, out, dirs_exist_ok=True)
        (out / "README.md").write_text(readme.replace('src="assets/', f'src="{raw}'), encoding="utf-8")
    g.ROOT, g.ASSETS = root, assets


if __name__ == "__main__":
    data = None if "--placeholder" in sys.argv else g.fetch()
    main_theme = THEME
    draw(main_theme, data, ACTIVITY_STYLE)
    if GITEA_THEME:
        draw_gitea(data)
    print("Theme drawn:", main_theme, "| Gitea:", GITEA_THEME or "none")
