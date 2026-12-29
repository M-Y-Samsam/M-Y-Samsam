#!/usr/bin/env python3
"""Profile themes. Uses the data and config of generate.py, which stays unchanged.

  python scripts/space.py                 real data (needs GH_TOKEN)
  python scripts/space.py --placeholder   empty sky
"""
import math, random, shutil, sys, tempfile, textwrap
from pathlib import Path
from xml.sax.saxutils import escape

import generate as g

# Choose one: "dashboard", "space", "terminal", "ide", "game", "blueprint", "music", "synthwave"
THEME = "dashboard"       # theme on GitHub
GITEA_THEME = "space"     # theme for the Gitea profile ("" = none)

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
MUSIC = {"bg": "#17121F", "gold": "#F5B942", "rose": "#F06C8F", "teal": "#4FD1C5", "text": "#F7F0E3",
         "dim": "#A89BB5", "titles": ["Instruments", "Liner Notes", "Equalizer", "Practice Diary"]}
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


def simple_theme(d, prefix, font, frame, heading, c, accents, greens, hero_art, chart):
    """Hero, tools, numbers, one signature chart, calendar and project cards in one visual style."""
    def panel(name, h, body, label, w=840):
        svg(f"{prefix}-{name}", w, h, frame(w, h) + body, label, font)

    txt, dim = c["text"], c["dim"]
    panel("hero", 230, hero_art + t(40, 100, g.USER, 46, txt, 800)
          + t(40, 142, clip(g.CONFIG["tagline"], 60), 14, accents[0])
          + t(40, 170, clip(g.CONFIG["interests"], 56), 12, dim), g.USER)
    body = heading(c["titles"][0])
    for i, (group, v) in enumerate(STACK):
        y = 82 + i * 32
        body += t(40, y, group, 13, accents[i % len(accents)], 700) + t(250, y, v, 15, txt)
    panel("tech", 210, body, "Tech stack")
    body = heading(c["titles"][1])
    for i, (label, k) in enumerate(STATS_LIST):
        x = 130 + i * 193
        body += t(x, 118, value(d, k), 42, accents[i % len(accents)], 800, "middle") + t(x, 144, label, 12, dim, anchor="middle")
    panel("stats", 170, body, "Statistics")
    panel("languages", 290, heading(c["titles"][2]) + chart(d), "Languages")
    panel("calendar", 200, heading(c["titles"][3]) + t(800, 36, f"{value(d, 'total')} this year", 12, dim, anchor="end")
          + heat(d, 34, 66, 14.6, 11.5, greens, 2), "Contributions")

    def card(name, group, p, note):
        body = frame(410, 180) + t(24, 34, group.upper(), 10, accents[1], 700) + t(24, 66, clip(p["title"], 28), 20, txt, 800)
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


def music(d):
    c = MUSIC
    gold, rose, teal = c["gold"], c["rose"], c["teal"]

    def frame(w, h):
        staff = "".join(f'<path d="M0 {h - 30 + i * 5}H{w}" stroke="{c["text"]}" stroke-opacity=".08"/>' for i in range(5))
        return g.rect(0, 0, w, h, c["bg"], 18) + staff

    def heading(s):
        return t(28, 36, "♪ " + s, 17, gold, 700)

    art = circle(700, 115, 92, "#050505") + "".join(
        circle(700, 115, r, "none", 'stroke="#FFFFFF" stroke-opacity=".12"') for r in range(42, 90, 9))
    art += circle(700, 115, 32, rose) + circle(700, 115, 5, c["bg"])

    def chart(d):  # an equalizer: one column of blocks per language
        body = "" if shares(d) else t(420, 160, "no data yet", 13, c["dim"], anchor="middle")
        tones = [gold, rose, teal]
        for i, (name, s) in enumerate(shares(d)):
            x, lit = 80 + i * 150, max(1, round(s * 18))
            body += "".join(g.rect(x, 232 - k * 9.5, 74, 7, tones[i % 3], 3, "" if k < lit else 'opacity=".12"')
                            for k in range(18))
            body += t(x + 37, 258, clip(name, 14), 12, c["text"], 700, "middle")
            body += t(x + 37, 274, f"{s * 100:.1f}%", 11, c["dim"], anchor="middle")
        return body

    greens = ["#2A2233", "#5B3A2E", "#9A6428", "#D99A2B", "#FFD97A"]
    font = "Georgia,'Times New Roman',serif"
    return simple_theme(d, "music", font, frame, heading, c, [gold, rose, teal, gold], greens, art, chart)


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


def draw(theme, data):
    """Write README.md and assets/ for one theme under g.ROOT."""
    global THEME
    THEME = theme  # project card file names use it
    themes = {"terminal": terminal, "ide": ide, "game": game,
              "blueprint": blueprint, "music": music, "synthwave": synthwave}
    if theme == "space":
        render(data)
    elif theme == "dashboard":
        dashboard_readme()
        g.render(data)
    elif theme in themes:
        (g.ROOT / "README.md").write_text("\n\n".join(themes[theme](data)) + "\n", encoding="utf-8")
    else:
        sys.exit(f"unknown theme: {theme}")


def draw_gitea(data):
    """A second theme in assets/gitea/, with a README that loads the pictures from GitHub."""
    root, assets = g.ROOT, g.ASSETS
    with tempfile.TemporaryDirectory() as tmp:
        g.ROOT, g.ASSETS = Path(tmp), Path(tmp) / "assets"
        g.ASSETS.mkdir()
        draw(GITEA_THEME, data)
        readme = (g.ROOT / "README.md").read_text(encoding="utf-8")
        raw = f"https://raw.githubusercontent.com/{g.USER}/{g.USER}/main/assets/gitea/"
        out = assets / "gitea"
        shutil.copytree(g.ASSETS, out, dirs_exist_ok=True)
        (out / "README.md").write_text(readme.replace('src="assets/', f'src="{raw}'), encoding="utf-8")
    g.ROOT, g.ASSETS = root, assets


if __name__ == "__main__":
    data = None if "--placeholder" in sys.argv else g.fetch()
    main_theme = THEME
    draw(main_theme, data)
    if GITEA_THEME:
        draw_gitea(data)
    print("Theme drawn:", main_theme, "| Gitea:", GITEA_THEME or "none")
