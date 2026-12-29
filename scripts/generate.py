#!/usr/bin/env python3
"""Generate every SVG card of the profile dashboard (standard library only).

  python scripts/generate.py                 fetch real data (needs GH_TOKEN)
  python scripts/generate.py --placeholder   draw "waiting for data" cards
"""
import base64, json, math, os, re, sys, textwrap, urllib.request
from datetime import datetime, timezone
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
CONFIG = json.loads((ROOT / "profile.config.json").read_text(encoding="utf-8"))
USER = CONFIG["username"]

BG, BORDER, TEXT, MUTED, TRACK = "#0D1117", "#30363D", "#E6EDF3", "#8B949E", "#161B22"
# ===== Section colours: each section has its own line =====
TECH_STACK_COLOR = "#EAB308"
STATISTICS_COLOR = "#9333EA"
LANGUAGES_COLOR = "#EC4899"
ACTIVITY_OVERVIEW_COLOR = "#2563EB"
REPOSITORIES_COLOR = "#DC2626"
ACTIVITY_TITLE_COLOR = "#16A34A"
CALENDAR_COLOR = "#16A34A"
CALENDAR_3D_COLOR = "#16A34A"
ACTIVITY_GRAPH_COLOR = "#16A34A"
CURRENT_PROJECTS_COLOR = "#06B6D4"
FUTURE_PROJECTS_COLOR = "#EAB308"
COLLABORATIONS_COLOR = "#F97316"

# Colour of each language in the ring. Add a line for any language you want to control.
LANGUAGE_COLORS = {
    "C#": "#9333EA",
    "TypeScript": "#2563EB",
    "JavaScript": "#EAB308",
    "SCSS": "#EC4899",
    "CSS": "#06B6D4",
    "HTML": "#F97316",
    "Python": "#16A34A",
    "Other": "#8B949E",
}
EXTRA_LANGUAGE_COLORS = ["#14B8A6", "#DC2626", "#84CC16", "#A78BFA", "#F43F5E"]  # for unlisted languages
# ==========================================================


def shade(color, k):
    """Darker version of a colour (k < 1)."""
    return "#" + "".join(f"{int(int(color[i:i+2], 16) * k):02x}" for i in (1, 3, 5))


def tint(color, k):
    """Lighter version of a colour (k = share of white)."""
    return "#" + "".join(f"{int(int(color[i:i+2], 16) * (1 - k) + 255 * k):02x}" for i in (1, 3, 5))


FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"


def levels_for(color):
    return {"NONE": "#1B222C", "FIRST_QUARTILE": shade(color, .5), "SECOND_QUARTILE": shade(color, .72),
            "THIRD_QUARTILE": color, "FOURTH_QUARTILE": tint(color, .3)}




def text(x, y, s, size=13, fill=TEXT, weight=400, anchor="start"):
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" '
            f'font-weight="{weight}" text-anchor="{anchor}">{escape(str(s))}</text>')


def rect(x, y, w, h, fill, rx=0, extra=""):
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{fill}" {extra}/>'


def clip(s, n):
    return s if len(s) <= n else s[: n - 1] + "…"


def save(name, w, h, body, label):
    ASSETS.mkdir(exist_ok=True)
    (ASSETS / name).write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        f'role="img" aria-label="{escape(label)}" font-family="{FONT}">'
        f'{rect(0.5, 0.5, w - 1, h - 1, BG, 12, f"stroke=\"{BORDER}\"")}{body}</svg>\n', encoding="utf-8")


def card(name, w, h, color, title, sub, body):
    head = (rect(0.5, 0.5, w - 1, h - 1, "none", 12, f'stroke="{color}" stroke-opacity="0.55"')
            + rect(20, 20, 4, 18, color, 2) + text(32, 35, title, 16, color, 700)
            + text(w - 20, 35, sub, 11, MUTED, anchor="end"))
    save(name, w, h, head + body, title)


def pending(w, h, color, msg="Waiting for the first workflow run"):
    return (f'<circle cx="{w/2}" cy="{h/2}" r="14" fill="none" stroke="{color}" stroke-width="3" stroke-dasharray="5 4"/>'
            + text(w / 2, h / 2 + 40, msg, 13, MUTED, anchor="middle"))


# ---------------------------------------------------------------- data
def gql(query, **variables):
    token = os.environ.get("GH_TOKEN")
    if not token:
        sys.exit("GH_TOKEN is not set")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": variables}).encode(),
        headers={"Authorization": f"bearer {token}", "User-Agent": "profile-dashboard"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        out = json.load(resp)
    if out.get("errors") or not out.get("data", {}).get("user"):
        # Fail loudly so the previous, correct cards stay in place.
        sys.exit(f"GitHub API error: {out.get('errors') or 'user not found'}")
    return out["data"]["user"]


def merged_prs(repo):
    """Number of the user's merged pull requests in one public repository (None if unavailable)."""
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": "query($q:String!){search(query:$q,type:ISSUE){issueCount}}",
                         "variables": {"q": f"repo:{repo} is:pr is:merged author:{USER}"}}).encode(),
        headers={"Authorization": f"bearer {os.environ['GH_TOKEN']}", "User-Agent": "profile-dashboard"})
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            return json.load(resp)["data"]["search"]["issueCount"]
    except (OSError, KeyError, TypeError) as err:
        print(f"could not count pull requests for {repo}: {err}")
        return None


def fetch():
    repos, cursor = [], None
    while True:
        u = gql("""query($login:String!,$cursor:String){user(login:$login){
          followers{totalCount}
          repositories(ownerAffiliations:OWNER,privacy:PUBLIC,first:100,after:$cursor){
            totalCount pageInfo{hasNextPage endCursor}
            nodes{name isFork stargazerCount forkCount
              languages(first:20,orderBy:{field:SIZE,direction:DESC}){edges{size node{name}}}}}
          contributionsCollection{contributionYears}}}""", login=USER, cursor=cursor)
        page = u["repositories"]
        repos += page["nodes"]
        if not page["pageInfo"]["hasNextPage"]:
            break
        cursor = page["pageInfo"]["endCursor"]

    years = u["contributionsCollection"]["contributionYears"]
    all_commits = 0
    if years:
        aliases = " ".join(
            f'y{y}:contributionsCollection(from:"{y}-01-01T00:00:00Z",to:"{y}-12-31T23:59:59Z")'
            "{totalCommitContributions}" for y in years)
        res = gql("query($login:String!){user(login:$login){%s}}" % aliases, login=USER)
        all_commits = sum(v["totalCommitContributions"] for v in res.values())

    merged = {}
    for p in CONFIG.get("collaborations", []):
        m = re.match(r"https://github\.com/([\w.-]+/[\w.-]+?)/?$", p.get("repo", ""))
        if m:
            merged[m.group(1)] = merged_prs(m.group(1))

    by_repo = "{repository{nameWithOwner isPrivate} contributions{totalCount}}"
    year = gql("""query($login:String!){user(login:$login){contributionsCollection{
      totalCommitContributions totalIssueContributions totalPullRequestContributions
      totalPullRequestReviewContributions
      contributionCalendar{totalContributions weeks{contributionDays{date weekday contributionCount contributionLevel}}}
      commitContributionsByRepository(maxRepositories:100)%s
      issueContributionsByRepository(maxRepositories:100)%s
      pullRequestContributionsByRepository(maxRepositories:100)%s
      pullRequestReviewContributionsByRepository(maxRepositories:100)%s}}}""" % ((by_repo,) * 4),
               login=USER)["contributionsCollection"]

    per_repo = {}
    for key, entries in year.items():
        if key.endswith("ByRepository"):
            for e in entries:
                repo = e["repository"]
                # never publish private names; skip the profile repository itself
                if not repo["isPrivate"] and repo["nameWithOwner"].lower() != f"{USER}/{USER}".lower():
                    n = e["repository"]["nameWithOwner"]
                    per_repo[n] = per_repo.get(n, 0) + e["contributions"]["totalCount"]

    langs = {}
    for r in repos:
        if not r["isFork"] and r["name"].lower() != USER.lower():
            for e in r["languages"]["edges"]:
                langs[e["node"]["name"]] = langs.get(e["node"]["name"], 0) + e["size"]

    return {
        "merged": merged,
        "commits_all": all_commits,
        "public_repos": u["repositories"]["totalCount"],
        "stars": sum(r["stargazerCount"] for r in repos if not r["isFork"]),
        "forks": sum(r["forkCount"] for r in repos if not r["isFork"]),
        "followers": u["followers"]["totalCount"],
        "commits": year["totalCommitContributions"],
        "issues": year["totalIssueContributions"],
        "prs": year["totalPullRequestContributions"],
        "reviews": year["totalPullRequestReviewContributions"],
        "total": year["contributionCalendar"]["totalContributions"],
        "weeks": [w["contributionDays"] for w in year["contributionCalendar"]["weeks"]],
        "repos": sorted(per_repo.items(), key=lambda kv: (-kv[1], kv[0])),
        "langs": sorted(langs.items(), key=lambda kv: -kv[1]),
    }


# ---------------------------------------------------------------- cards
def banner():
    grid = "".join(f'<path d="M{x} 1V199" stroke="#161B22"/>' for x in range(40, 840, 40))
    strip = "".join(rect(40 + i * 46, 162, 40, 5, c, 2)
                    for i, c in enumerate([CALENDAR_COLOR, ACTIVITY_OVERVIEW_COLOR, REPOSITORIES_COLOR,
                              STATISTICS_COLOR, LANGUAGES_COLOR]))
    body = (grid + text(40, 54, "DEVELOPER DASHBOARD", 12, MUTED, 600)
            + text(40, 100, USER, 40, TEXT, 800)
            + text(40, 128, CONFIG["tagline"], 16, TEXT)
            + text(40, 149, "Interests: " + CONFIG["interests"], 13, MUTED) + strip
            + text(800, 54, f"github.com/{USER}", 13, MUTED, anchor="end"))
    save("banner.svg", 840, 200, body, f"{USER} developer dashboard")


def section(name, color, title, sub):
    save(name, 840, 52, rect(18, 16, 5, 20, color, 2) + text(34, 32, title, 18, color, 700)
         + text(820, 31, sub, 12, MUTED, anchor="end")
         + rect(18, 47, 804, 2, color, 1, 'opacity="0.6"'), title)


def stats(d):
    body = ""
    if not d:
        body = pending(410, 300, STATISTICS_COLOR)
    else:
        body = (text(20, 90, f'{d["commits_all"]:,}', 38, TEXT, 800)
                + text(20, 110, "total commit contributions, all years", 12, MUTED))
        items = [("Public repositories", d["public_repos"]), ("Stars earned", d["stars"]),
                 ("Forks of my repos", d["forks"]), ("Followers", d["followers"]),
                 ("Commits, past year", d["commits"]), ("Contributions, past year", d["total"])]
        for i, (label, value) in enumerate(items):
            x, y = 20 + (i % 2) * 190, 128 + (i // 2) * 54
            body += (rect(x, y, 180, 46, TRACK, 8) + rect(x, y + 8, 3, 30, STATISTICS_COLOR, 1)
                     + text(x + 14, y + 21, f"{value:,}", 17, tint(STATISTICS_COLOR, .35), 700)
                     + text(x + 14, y + 37, label, 11, MUTED))
    card("stats.svg", 410, 300, STATISTICS_COLOR, "GitHub Statistics", "public data", body)


def languages(d):
    if not d or not d["langs"]:
        body = pending(410, 300, LANGUAGES_COLOR, "Waiting for the first workflow run" if not d
                       else "No language data in public repositories")
    else:
        total = sum(v for _, v in d["langs"])
        items = d["langs"][:5]
        if len(d["langs"]) > 5:
            items = items + [("Other", total - sum(v for _, v in items))]
        r, cx, cy = 68, 105, 165
        angle, body, spare = -math.pi / 2, "", iter(EXTRA_LANGUAGE_COLORS)
        for i, (lang, v) in enumerate(items):
            color = LANGUAGE_COLORS.get(lang) or next(spare, "#8B949E")
            sweep = min(2 * math.pi * v / total, 2 * math.pi - 0.001)  # a full circle cannot be one arc
            end = angle + sweep
            body += (f'<path d="M{cx + r * math.cos(angle):.2f} {cy + r * math.sin(angle):.2f}'
                     f'A{r} {r} 0 {int(sweep > math.pi)} 1 {cx + r * math.cos(end):.2f} {cy + r * math.sin(end):.2f}" '
                     f'fill="none" stroke="{color}" stroke-width="26"/>'
                     f'<path d="M{cx + (r - 13) * math.cos(angle):.2f} {cy + (r - 13) * math.sin(angle):.2f}'
                     f'L{cx + (r + 13) * math.cos(angle):.2f} {cy + (r + 13) * math.sin(angle):.2f}" stroke="{BG}" stroke-width="2"/>')
            angle = end
            y = 93 + i * 29
            body += (rect(205, y - 10, 11, 11, color, 3) + text(224, y, clip(lang, 16), 13)
                     + text(390, y, f"{100 * v / total:.1f}%", 13, MUTED, anchor="end"))
        body += (text(cx, cy + 2, len(d["langs"]), 24, TEXT, 800, "middle")
                 + text(cx, cy + 20, "languages", 11, MUTED, anchor="middle")
                 + text(20, 282, "Share of code bytes in public, non-fork repositories", 11, MUTED))
    card("languages.svg", 410, 300, LANGUAGES_COLOR, "Most Used Languages", "", body)


def overview(d):
    if not d:
        body = pending(410, 300, ACTIVITY_OVERVIEW_COLOR)
    else:
        total = d["commits"] + d["issues"] + d["prs"] + d["reviews"]
        cx, cy, r = 205, 165, 70
        axes = [("Code review", d["reviews"], 0, -1), ("Issues", d["issues"], 1, 0),
                ("Pull requests", d["prs"], 0, 1), ("Commits", d["commits"], -1, 0)]
        body = "".join(f'<path d="M{cx} {cy-s}L{cx+s} {cy}L{cx} {cy+s}L{cx-s} {cy}Z" fill="none" stroke="{BORDER}"/>'
                       for s in (r / 2, r))
        body += f'<path d="M{cx-r} {cy}H{cx+r}M{cx} {cy-r}V{cy+r}" stroke="{ACTIVITY_OVERVIEW_COLOR}" stroke-width="2"/>'
        peak = max((a[1] for a in axes), default=0) or 1
        pts = [(cx + dx * r * v / peak, cy + dy * r * v / peak) for _, v, dx, dy in axes]
        if total:
            body += (f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}" fill="{ACTIVITY_OVERVIEW_COLOR}" '
                     f'fill-opacity="0.45" stroke="{tint(ACTIVITY_OVERVIEW_COLOR, .3)}" stroke-width="2"/>')
            body += "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="{TEXT}"/>' for x, y in pts)
        pos = [(cx, 66, "middle"), (cx + r + 12, cy - 2, "start"),
               (cx, cy + r + 20, "middle"), (cx - r - 12, cy - 2, "end")]
        for (label, v, _, _), (x, y, anchor) in zip(axes, pos):
            pct = f"{round(100 * v / total)}%" if total else "0%"
            body += text(x, y, f"{pct} · {v:,}", 13, tint(ACTIVITY_OVERVIEW_COLOR, .3), 700, anchor) + text(x, y + 15, label, 11, MUTED, anchor=anchor)
        body += text(20, 289, "Axis length is relative to the largest category", 10, MUTED)
    card("overview.svg", 410, 300, ACTIVITY_OVERVIEW_COLOR, "Activity Overview", "past year", body)


def repositories(d):
    if not d or not d["repos"]:
        body = pending(410, 300, REPOSITORIES_COLOR, "Waiting for the first workflow run" if not d
                       else "No public contributions in the past year")
    else:
        top, peak = d["repos"][:5], d["repos"][0][1]
        body = text(20, 62, f'Contributed to {len(d["repos"])} public repositories', 12, MUTED)
        for i, (name, n) in enumerate(top):
            y = 87 + i * 39
            body += (text(20, y, clip(name, 42), 12) + text(390, y, f"{n:,}", 12, tint(REPOSITORIES_COLOR, .3), 700, "end")
                     + rect(20, y + 7, 370, 7, TRACK, 3) + rect(20, y + 7, max(7, 370 * n / peak), 7, REPOSITORIES_COLOR, 3))
        if len(d["repos"]) > 5:
            body += text(20, 287, f'and {len(d["repos"]) - 5} more', 11, MUTED)
    card("repositories.svg", 410, 300, REPOSITORIES_COLOR, "Repository Contributions", "past year", body)


def calendar(d):
    levels = levels_for(CALENDAR_COLOR)
    if not d:
        card("calendar.svg", 840, 180, CALENDAR_COLOR, "Contribution Calendar", "", pending(840, 180, CALENDAR_COLOR))
        return
    body, last_month, last_x = "", None, -99
    for i, week in enumerate(d["weeks"]):
        x = 48 + i * 14.6
        month = datetime.strptime(week[0]["date"], "%Y-%m-%d")
        if month.month != last_month and x - last_x > 30 and i < len(d["weeks"]) - 1:
            body += text(x, 61, month.strftime("%b"), 10, MUTED)
            last_x = x
        last_month = month.month
        for day in week:
            body += rect(x, 68 + day["weekday"] * 14, 11.5, 11.5, levels[day["contributionLevel"]], 2.5)
    body += "".join(text(20, 77 + n * 14, s, 10, MUTED) for n, s in ((1, "Mon"), (3, "Wed"), (5, "Fri")))
    body += text(690, 182, "Less", 10, MUTED) + "".join(
        rect(718 + i * 15, 173, 11, 11, c, 2) for i, c in enumerate(levels.values())) + text(796, 182, "More", 10, MUTED)
    card("calendar.svg", 840, 195, CALENDAR_COLOR, "Contribution Calendar",
         f'{d["total"]:,} contributions in the past year', body)


def calendar_3d(d):
    levels = levels_for(CALENDAR_3D_COLOR)
    if not d:
        card("calendar-3d.svg", 840, 480, CALENDAR_3D_COLOR, "3D Contribution Calendar", "", pending(840, 480, CALENDAR_3D_COLOR))
        return
    days = [(i, day) for i, week in enumerate(d["weeks"]) for day in week]
    peak = max((x["contributionCount"] for _, x in days), default=0) or 1
    hw, hh, body = 11.0, 5.6, ""
    for w, day in sorted(days, key=lambda t: t[0] + t[1]["weekday"]):  # back to front
        wd, n = day["weekday"], day["contributionCount"]
        x = 30 + (w - wd) * hw + 7 * hw
        y = 125 + (w + wd) * hh
        h = 3 + (math.sqrt(n / peak) * 70 if n else 0)
        c = levels[day["contributionLevel"]]
        a, b = hw * 0.92, hh * 0.92
        body += (f'<path fill="{shade(c, .55)}" d="M{x-a:.1f} {y-h:.1f}L{x:.1f} {y+b-h:.1f}V{y+b:.1f}L{x-a:.1f} {y:.1f}Z"/>'
                 f'<path fill="{shade(c, .75)}" d="M{x+a:.1f} {y-h:.1f}L{x:.1f} {y+b-h:.1f}V{y+b:.1f}L{x+a:.1f} {y:.1f}Z"/>'
                 f'<path fill="{c}" d="M{x:.1f} {y-b-h:.1f}L{x+a:.1f} {y-h:.1f}L{x:.1f} {y+b-h:.1f}L{x-a:.1f} {y-h:.1f}Z"/>')
    flat = [x for _, x in days]
    best = max(flat, key=lambda x: x["contributionCount"])
    longest = run = 0
    for x in flat:
        run = run + 1 if x["contributionCount"] else 0
        longest = max(longest, run)
    facts = [("Busiest day", f'{best["contributionCount"]:,}' if best["contributionCount"] else "0",
              best["date"] if best["contributionCount"] else ""),
             ("Longest streak", f"{longest}", "days, past year"),
             ("Active days", f'{sum(1 for x in flat if x["contributionCount"])}', f"of {len(flat)}")]
    for i, (label, value, note) in enumerate(facts):
        y = 62 + i * 58
        body += (text(815, y + 8, label, 11, MUTED, anchor="end")
                 + text(815, y + 33, value, 22, tint(CALENDAR_3D_COLOR, .3), 800, "end")
                 + text(815, y + 47, note, 10, MUTED, anchor="end"))
    card("calendar-3d.svg", 840, 480, CALENDAR_3D_COLOR, "3D Contribution Calendar", "past year", body)


def graph(d):
    if not d:
        card("activity.svg", 840, 240, ACTIVITY_GRAPH_COLOR, "Contribution Activity", "", pending(840, 240, ACTIVITY_GRAPH_COLOR))
        return
    weekly = [sum(x["contributionCount"] for x in w) for w in d["weeks"]]
    peak = max(weekly) or 1
    pts = [(50 + i * 500 / max(1, len(weekly) - 1), 200 - 125 * v / peak) for i, v in enumerate(weekly)]
    line = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    body = text(20, 60, "Weekly", 12, MUTED)
    for f in (0, .5, 1):
        y = 200 - 125 * f
        body += f'<path d="M50 {y}H550" stroke="{BORDER}" stroke-dasharray="3 4"/>' + text(42, y + 4, round(peak * f), 10, MUTED, anchor="end")
    body += (f'<polygon points="50,200 {line} 550,200" fill="{ACTIVITY_GRAPH_COLOR}" fill-opacity="0.25"/>'
             f'<polyline points="{line}" fill="none" stroke="{tint(ACTIVITY_GRAPH_COLOR, .3)}" stroke-width="2" stroke-linejoin="round"/>'
             + text(50, 220, d["weeks"][0][0]["date"], 10, MUTED)
             + text(550, 220, d["weeks"][-1][-1]["date"], 10, MUTED, anchor="end"))
    by_day = [0] * 7
    for w in d["weeks"]:
        for x in w:
            by_day[x["weekday"]] += x["contributionCount"]
    top = max(by_day) or 1
    body += text(590, 60, "By weekday", 12, MUTED)
    for i, (name, v) in enumerate(zip("Sun Mon Tue Wed Thu Fri Sat".split(), by_day)):
        y = 74 + i * 21
        body += (text(590, y + 9, name, 11, MUTED) + rect(622, y, 160, 11, TRACK, 3)
                 + (rect(622, y, max(4, 160 * v / top), 11, ACTIVITY_GRAPH_COLOR, 3) if v else "")
                 + text(820, y + 9, f"{v:,}", 11, TEXT, anchor="end"))
    card("activity.svg", 840, 240, ACTIVITY_GRAPH_COLOR, "Contribution Activity", "past year", body)


TECH = [  # (group, [(skillicons id, label), ...])
    ("LANGUAGES", [("cs", "C#"), ("ts", "TypeScript"), ("js", "JavaScript")]),
    ("FRAMEWORKS", [("dotnet", ".NET 10"), ("angular", "Angular")]),
    ("WEB & DATA", [("html", "HTML"), ("css", "CSS"), ("mongodb", "MongoDB")]),
    ("TOOLS", [("git", "Git"), ("github", "GitHub"), ("linux", "Linux")]),
]


def icon(name):
    """Download an icon so it can be embedded (an SVG image cannot load external files)."""
    theme = "light" if name == "github" else "dark"  # the dark GitHub tile is invisible on this background
    try:
        req = urllib.request.Request(f"https://skillicons.dev/icons?i={name}&theme={theme}",
                                     headers={"User-Agent": "profile-dashboard"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            raw = resp.read()
        if b"<svg" in raw[:500]:
            return "data:image/svg+xml;base64," + base64.b64encode(raw).decode()
    except OSError as err:
        print(f"icon {name} not downloaded: {err}")
    return None


def tech():
    body, x = "", 6
    for group, items in TECH:
        w = len(items) * 68 + 16
        body += (rect(x, 10, w, 130, TRACK, 10, f'stroke="{TECH_STACK_COLOR}" stroke-opacity="0.35"')
                 + rect(x + w / 2 - 18, 10, 36, 3, TECH_STACK_COLOR, 1)
                 + text(x + w / 2, 34, group, 11, TECH_STACK_COLOR, 700, "middle"))
        for i, (name, label) in enumerate(items):
            left, data = x + 8 + i * 68 + 10, icon(name)
            if data:
                body += f'<image href="{data}" x="{left}" y="52" width="48" height="48"/>'
            else:
                body += rect(left, 52, 48, 48, BG, 11) + text(left + 24, 82, label[:2], 16, TEXT, 700, "middle")
            body += text(left + 24, 122, label, 11, TEXT, anchor="middle")
        x += w + 6
    save("tech.svg", 840, 150, body, "Tech stack: " + ", ".join(l for _, g in TECH for _, l in g))
    readme = ROOT / "README.md"
    if readme.exists():  # swap the old icon table for the card
        new = '<p align="center">\n<img src="assets/tech.svg" width="840" alt="Tech stack">\n</p>'
        old = readme.read_text(encoding="utf-8")
        readme.write_text(re.sub(r'<div align="center">\s*<table>.*?</table>\s*</div>', lambda _: new, old,
                                 flags=re.S), encoding="utf-8")


def project_card(name, p, color, note=""):
    lines = textwrap.wrap(p.get("description", ""), 54)
    if len(lines) > 2:
        lines = [lines[0], clip(" ".join(lines[1:]), 54)]
    body = text(20, 32, clip(p["title"], 40), 16, TEXT, 700)
    body += "".join(text(20, 55 + n * 17, s, 12, MUTED) for n, s in enumerate(lines))
    if note:
        body += text(20, 93, clip(note, 60), 11, color, 700)
    body += rect(20, 106, 8, 8, color, 4) + text(34, 114, clip(p.get("tech", ""), 52), 11, MUTED)
    body += rect(0.5, 0.5, 409, 127, "none", 12, f'stroke="{color}" stroke-opacity="0.55"')
    save(name, 410, 128, body, p["title"])


def projects(d):
    groups = [("current", "Currently Working On", CURRENT_PROJECTS_COLOR),
              ("collaborations", "Collaborations", COLLABORATIONS_COLOR),
              ("future", "Future Projects", FUTURE_PROJECTS_COLOR)]
    blocks = []
    for key, title, color in groups:
        items = CONFIG.get(key, [])
        if not items:  # an empty list hides the whole section
            continue
        section(f"section-{key}.svg", color, title, "")
        cells = []
        for i, p in enumerate(items, 1):
            repo, note = p.get("repo", ""), ""
            url = (repo if repo.startswith("https://") else f"https://github.com/{USER}/{repo}" if repo
                   else f"https://github.com/{USER}?tab=repositories")
            if key == "collaborations":
                full = url.removeprefix("https://github.com/").rstrip("/")
                count = (d or {}).get("merged", {}).get(full)
                note = full if repo else ""
                if repo and count:
                    note += f" · {count} merged pull request" + ("s" if count > 1 else "")
            project_card(f"{key}-{i}.svg", p, color, note)
            alt = escape(p["title"], {chr(34): "&quot;"})
            cells.append(f'<a href="{escape(url)}"><img src="assets/{key}-{i}.svg" width="410" alt="{alt}"></a>')
        blocks.append(f'<p align="center">\n<img src="assets/section-{key}.svg" width="840" alt="{title}">\n</p>\n'
                      '<p align="center">\n' + "\n".join(cells) + "\n</p>")
    readme = ROOT / "README.md"
    if readme.exists():
        block = "<!-- projects:start -->\n" + "\n\n".join(blocks) + "\n<!-- projects:end -->"
        old = readme.read_text(encoding="utf-8")
        old = re.sub(r'<p align="center">\s*<img src="assets/section-projects\.svg"[^>]*>\s*</p>\s*', "", old)
        readme.write_text(re.sub(r"<!-- projects:start -->.*?<!-- projects:end -->", lambda _: block, old,
                                 flags=re.S), encoding="utf-8")


def render(data):
    banner()
    section("section-tech.svg", TECH_STACK_COLOR, "Tech Stack", "Programming languages and skills")
    section("section-activity.svg", ACTIVITY_TITLE_COLOR, "Contribution Activity", "Refreshed daily by GitHub Actions")
    for fn in (stats, languages, overview, repositories, calendar, calendar_3d, graph):
        fn(data)
    projects(data)
    tech()


if __name__ == "__main__":
    render(None if "--placeholder" in sys.argv else fetch())
    print("Cards written to", ASSETS)
