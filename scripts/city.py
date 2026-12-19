"""Draws profile/city-3d.svg: the last 12 months of contributions as an animated 3D city,
with stars, forks, repos, top languages, commits, PRs and streaks. Real data from the GitHub
GraphQL API. Standard library only.

Usage: GITHUB_TOKEN=... python3 scripts/city.py <github-user> <output.svg> [--accent "#d7ff3c"]
"""
import datetime as dt
import json
import math
import os
import sys
import urllib.request

ACCENT = "#4fdbc8"  # portfolio theme teal; set with --accent

QUERY = """
query($login: String!, $after: String) {
  user(login: $login) {
    name
    login
    repositories(ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC, first: 100, after: $after) {
      totalCount
      pageInfo { hasNextPage endCursor }
      nodes {
        stargazerCount
        forkCount
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) { edges { size node { name color } } }
      }
    }
    contributionsCollection {
      totalCommitContributions
      totalPullRequestContributions
      totalIssueContributions
      contributionCalendar {
        totalContributions
        weeks { contributionDays { contributionCount weekday date } }
      }
    }
  }
}
"""


def fetch(login, token):
    repos, after, user = [], None, None
    while True:
        body = json.dumps({"query": QUERY, "variables": {"login": login, "after": after}}).encode()
        req = urllib.request.Request("https://api.github.com/graphql", data=body, headers={
            "Authorization": f"bearer {token}", "Content-Type": "application/json", "User-Agent": "profile-city"})
        data = json.load(urllib.request.urlopen(req, timeout=60))
        if data.get("errors"):
            raise SystemExit(f"GitHub API error: {data['errors']}")
        user = data["data"]["user"]
        page = user["repositories"]
        repos += page["nodes"]
        if not page["pageInfo"]["hasNextPage"]:
            break
        after = page["pageInfo"]["endCursor"]
    cc = user["contributionsCollection"]
    weeks = cc["contributionCalendar"]["weeks"]
    langs = {}
    for r in repos:
        for e in r["languages"]["edges"]:
            n = e["node"]["name"]
            size, color = langs.get(n, (0, e["node"]["color"] or "#8b949e"))
            langs[n] = (size + e["size"], color)
    days = [d for w in weeks for d in w["contributionDays"]]
    best, run = 0, 0
    for d in days:
        run = run + 1 if d["contributionCount"] else 0
        best = max(best, run)
    peak = max(days, key=lambda d: d["contributionCount"])
    return {
        "name": user["name"] or user["login"],
        "weeks": weeks,
        "total": cc["contributionCalendar"]["totalContributions"],
        "commits": cc["totalCommitContributions"],
        "prs": cc["totalPullRequestContributions"],
        "issues": cc["totalIssueContributions"],
        "stars": sum(r["stargazerCount"] for r in repos),
        "forks": sum(r["forkCount"] for r in repos),
        "repos": user["repositories"]["totalCount"],
        "streak": best,
        "active": sum(1 for d in days if d["contributionCount"]),
        "peak": peak,
        "langs": sorted(langs.items(), key=lambda kv: -kv[1][0]),
    }


def level(cnt):
    return 0 if cnt == 0 else 1 if cnt < 3 else 2 if cnt < 6 else 3 if cnt < 10 else 4


FONT = 'font-family="Segoe UI,Helvetica,Arial,sans-serif"'
MONO = 'font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"'


def countup(x, y, value, begin, size, fill, anchor="start", weight=800, suffix=""):
    """Number that counts up from 0 to value. SMIL <set> swaps a few text frames."""
    steps = max(2, min(16, value + 1))
    out = []
    for k in range(steps):
        frac = 1 - (1 - k / (steps - 1)) ** 3  # ease out
        v = round(value * frac)
        t = begin + k * .07
        nxt = f'<set attributeName="opacity" to="0" begin="{t + .07:.2f}s"/>' if k < steps - 1 else ""
        out.append(f'<text x="{x}" y="{y}" {FONT} font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}" opacity="0">'
                   f'{v:,}{suffix}<set attributeName="opacity" to="1" begin="{t:.2f}s"/>{nxt}</text>')
    return "".join(out)


def appear(inner, begin, dy=14):
    return (f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" begin="{begin:.2f}s" dur=".5s" fill="freeze"/>'
            f'<animateTransform attributeName="transform" type="translate" from="0 {dy}" to="0 0" begin="{begin:.2f}s" dur=".5s" fill="freeze"/>{inner}</g>')


DESKTOP = dict(W=1200, H=720, s=1.0, ox=236, oy=238, stars=70, star_h=330, star_mul=(211, 97), shoot=(200, 300, 620),
               hx=44, hy=(56, 108, 136), hsize=(15, 46, 17),
               tiles=dict(x0=870, y0=92, tw=142, th=84, gap=12, cols=2, label=13, value=28, sub=10.5, vy=57, sy=74),
               langs=dict(x=870, right=1166, title_y=472, cx=930, cy=560, R=56, lx=1002, ly0=498),
               foot=(28,))
# Phones and tablets: a portrait card that keeps every element readable when scaled to ~340-720px wide.
COMPACT = dict(W=420, H=912, s=0.56, ox=64, oy=232, stars=40, star_h=200, star_mul=(137, 59), shoot=(60, 120, 260),
               hx=24, hy=(44, 92, 118), hsize=(14, 42, 14),
               tiles=dict(x0=24, y0=486, tw=118, th=80, gap=9, cols=3, label=13, value=26, sub=11, vy=55, sy=71),
               langs=dict(x=24, right=396, title_y=694, cx=84, cy=782, R=50, lx=166, ly0=720),
               foot=(42, 22))
# Tablets: city on the left, stat tiles and languages stacked on the right.
MEDIUM = dict(W=860, H=690, s=0.78, ox=93, oy=262, stars=55, star_h=260, star_mul=(173, 71), shoot=(120, 220, 480),
              hx=32, hy=(52, 104, 132), hsize=(15, 44, 16),
              tiles=dict(x0=590, y0=40, tw=114, th=78, gap=10, cols=2, label=13, value=26, sub=11, vy=55, sy=69),
              langs=dict(x=590, right=828, title_y=322, cx=709, cy=392, R=44, lx=600, ly0=486),
              foot=(24,))


def render(d, compact=False, layout=None):
    layout = layout or ("compact" if compact else "desktop")
    L = {"desktop": DESKTOP, "medium": MEDIUM, "compact": COMPACT}[layout]
    compact = layout != "desktop"  # medium + compact share the label/tile styling
    W, H, s = L["W"], L["H"], L["s"]
    weeks = d["weeks"]
    n = len(weeks)
    wx, wy, dx, dy = 11.2, 6.5, -11.2, 6.5  # one week step, one weekday step (isometric)
    ox, oy, HMAX = L["ox"], L["oy"], 118
    mx = max(c["contributionCount"] for w in weeks for c in w["contributionDays"]) or 1
    cells = [(c, day["weekday"], day["contributionCount"], day["date"]) for c, w in enumerate(weeks) for day in w["contributionDays"]]
    cells.sort(key=lambda e: (e[0] + e[1], e[0]))

    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
         '<defs><radialGradient id="sky" cx="35%" cy="25%" r="95%"><stop offset="0" stop-color="#17292d"/><stop offset=".55" stop-color="#0d1518"/><stop offset="1" stop-color="#070f12"/></radialGradient>'
         '<linearGradient id="shoot" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff"/></linearGradient>'
         f'<radialGradient id="halo"><stop offset="0" stop-color="{ACCENT}" stop-opacity=".55"/><stop offset="1" stop-color="{ACCENT}" stop-opacity="0"/></radialGradient></defs>',
         f'<rect width="{W}" height="{H}" rx="18" fill="url(#sky)"/>']

    # sky: twinkling stars and two shooting stars
    for i in range(L["stars"]):
        mxs, mys = L["star_mul"]
        sx, sy, r = (i * mxs + 37) % W, (i * mys + 11) % L["star_h"], .7 + (i % 3) * .45
        o.append(f'<circle cx="{sx}" cy="{sy}" r="{r}" fill="#fff" opacity=".4"><animate attributeName="opacity" values=".1;.9;.1" dur="{2.5 + i % 6 * .7:.1f}s" begin="{i % 7 * .4:.1f}s" repeatCount="indefinite"/></circle>')
    sx0, sstep, sx1 = L["shoot"]
    for k, (y0, dur, beg) in enumerate([(70, 9, 2.5), (150, 13, 7)]):
        o.append(f'<g opacity="0"><rect x="0" y="0" width="120" height="2" rx="1" fill="url(#shoot)" transform="rotate(20)"/>'
                 f'<animateTransform attributeName="transform" type="translate" values="{sx0 + k * sstep} {y0 - 60};{sx1 + k * sstep} {y0 + 90}" keyTimes="0;1" dur="1.1s" begin="{beg}s;shoot{k}.end+{dur}s" id="shoot{k}" fill="freeze"/>'
                 f'<animate attributeName="opacity" values="0;1;0" dur="1.1s" begin="{beg}s;shoot{k}.end+{dur}s"/></g>')

    def P(c, r, h=0.0):
        return (ox + c * wx * s + r * dx * s, oy + c * wy * s + r * dy * s - h * s)

    def pts(ps):
        return " ".join(f"{round(a)},{round(b)}" for a, b in ps)

    # the city: rises as a wave, then a ripple runs along it forever
    LOOP, RIPPLE_START = 5.0, 4.2
    peak_xy = None
    for c, r, cnt, date in cells:
        h = 2.0 if cnt == 0 else 7 + (HMAX - 7) * (cnt / mx) ** .6
        lift = 9 if cnt == 0 else 26
        hue = (172 + c / max(n - 1, 1) * 179) % 360  # theme: teal -> blue -> violet -> coral
        lt = 16 if cnt == 0 else 40 + 6 * level(cnt)

        def faces(hh):
            A, B, C, D = P(c, r, hh), P(c + 1, r, hh), P(c + 1, r + 1, hh), P(c, r + 1, hh)
            b, cc_, dd = P(c + 1, r), P(c + 1, r + 1), P(c, r + 1)
            return [pts([A, B, C, D]), pts([B, C, cc_, b]), pts([D, C, cc_, dd])]

        flat, full, up = faces(0), faces(h), faces(h + lift)
        begin = .5 + c * .04
        p = .03 + c / max(n - 1, 1) * .8
        kt = f"0;{p:.3f};{p + .06:.3f};{p + .13:.3f};1"
        g = []
        for i, (shift, f0, f1, f2) in enumerate(zip((0, -12, -21), flat, full, up)):
            col = f"hsl({hue:.0f},72%,{max(lt + shift, 6)}%)"
            flash = (f'<animate attributeName="fill" values="{col};{col};hsl({hue:.0f},100%,{min(lt + 38, 92)}%);{col};{col}" keyTimes="{kt}" dur="{LOOP}s" begin="{RIPPLE_START}s" repeatCount="indefinite"/>' if i == 0 else "")
            g.append(f'<polygon points="{f0}" fill="{col}">'
                     f'<animate attributeName="points" from="{f0}" to="{f1}" begin="{begin:.2f}s" dur=".7s" fill="freeze"/>'
                     f'<animate attributeName="points" values="{f1};{f1};{f2};{f1};{f1}" keyTimes="{kt}" dur="{LOOP}s" begin="{RIPPLE_START}s" repeatCount="indefinite"/>{flash}</polygon>')
        o.append("".join(g))
        if date == d["peak"]["date"]:
            peak_xy = (P(c + .5, r + .5, h), begin)

    # best day marker
    if peak_xy and d["peak"]["contributionCount"]:
        (px, py), b = peak_xy
        day = dt.date.fromisoformat(d["peak"]["date"]).strftime("%d %b %Y").lstrip("0")
        if compact:  # label above the tower, kept inside the card
            lx = min(max(px - 80, 16), W - 176)
            ly = max(py - 92, L["hy"][2] + 14)
            ex, ey = lx + 80, ly + 48
        else:
            left = px > 600
            lx = px - 190 if left else px + 30
            ly = py - 62
            ex, ey = lx + (160 if left else 0), ly + 24
        inner = (f'<circle cx="{px:.1f}" cy="{py:.1f}" r="26" fill="url(#halo)"><animate attributeName="r" values="18;34;18" dur="2s" repeatCount="indefinite"/></circle>'
                 f'<circle cx="{px:.1f}" cy="{py:.1f}" r="4" fill="{ACCENT}"/>'
                 f'<path d="M{px:.1f} {py:.1f} L{ex:.1f} {ey:.1f}" stroke="{ACCENT}" stroke-width="1.5" stroke-dasharray="3 3"/>'
                 f'<rect x="{lx:.1f}" y="{ly:.1f}" width="160" height="48" rx="10" fill="#070f12" stroke="{ACCENT}" stroke-opacity=".6"/>'
                 f'<text x="{lx + 12:.1f}" y="{ly + 20:.1f}" {MONO} font-size="12" fill="{ACCENT}">best day · {day}</text>'
                 f'<text x="{lx + 12:.1f}" y="{ly + 39:.1f}" {FONT} font-size="15" font-weight="700" fill="#fff">{d["peak"]["contributionCount"]} contributions</text>')
        o.append(appear(inner, b + 1.4, 8))

    # headline
    hx, (y1, y2, y3), (f1, f2, f3) = L["hx"], L["hy"], L["hsize"]
    o.append(f'<text x="{hx}" y="{y1}" {MONO} font-size="{f1}" fill="{ACCENT}">~/year-in-code</text>')
    o.append(countup(hx, y2, d["total"], .4, f2, "#ffffff"))
    o.append(appear(f'<text x="{hx}" y="{y3}" {FONT} font-size="{f3}" fill="#bbcac6">contributions in the last 12 months · {d["active"]} active days</text>', 1.2, 6))

    # stat tiles
    T = L["tiles"]
    tiles = [("commits", d["commits"], "12 months"), ("pull requests", d["prs"], "12 months"),
             ("stars earned", d["stars"], "all repos"), ("forks", d["forks"], "all repos"),
             ("public repos", d["repos"], "owned"), ("best streak", d["streak"], "days in a row")]
    x0, y0, tw, th, gap, cols = T["x0"], T["y0"], T["tw"], T["th"], T["gap"], T["cols"]
    for i, (label, val, sub) in enumerate(tiles):
        x, y = x0 + (i % cols) * (tw + gap), y0 + (i // cols) * (th + gap)
        b = 1.0 + i * .15
        pad = 14 if not compact else 12
        inner = (f'<rect x="{x}" y="{y}" width="{tw}" height="{th}" rx="14" fill="#ffffff" fill-opacity=".06" stroke="#ffffff" stroke-opacity=".12"/>'
                 f'<text x="{x + pad}" y="{y + 24}" {FONT} font-size="{T["label"]}" fill="#bbcac6">{label}</text>'
                 f'<text x="{x + pad}" y="{y + T["sy"]}" {MONO} font-size="{T["sub"]}" fill="#859490">{sub}</text>')
        o.append(appear(inner, b))
        o.append(countup(x + pad, y + T["vy"], val, b + .3, T["value"], ACCENT if i < 2 else "#ffffff"))

    # languages: donut that draws itself, then turns slowly
    G = L["langs"]
    total = sum(v[0] for _, v in d["langs"]) or 1
    top = d["langs"][:5]
    rest = total - sum(v[0] for _, v in top)
    parts = [(nm, v[0], v[1]) for nm, v in top] + ([("Other", rest, "#859490")] if rest > 0 else [])
    cx, cy, R = G["cx"], G["cy"], G["R"]
    circ = 2 * math.pi * R
    o.append(appear(f'<text x="{G["x"]}" y="{G["title_y"]}" {FONT} font-size="15" font-weight="700" fill="#ffffff">Top languages</text>'
                    f'<text x="{G["right"]}" y="{G["title_y"]}" {MONO} font-size="10.5" fill="#859490" text-anchor="end">by code size</text>', 2.0, 6))
    seg, acc = [], 0.0
    for i, (nm, size, color) in enumerate(parts):
        ln = size / total * circ
        b = 2.2 + i * .18
        seg.append(f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="{color}" stroke-width="18" stroke-dasharray="0 {circ:.1f}" stroke-dashoffset="{-acc:.1f}">'
                   f'<animate attributeName="stroke-dasharray" from="0 {circ:.1f}" to="{max(ln - 2, .5):.1f} {circ:.1f}" begin="{b:.2f}s" dur=".6s" fill="freeze"/></circle>')
        acc += ln
        ly = G["ly0"] + i * 24
        o.append(appear(f'<circle cx="{G["lx"]}" cy="{ly - 4}" r="5" fill="{color}"/>'
                        f'<text x="{G["lx"] + 12}" y="{ly}" {FONT} font-size="13.5" fill="#dbe4e8">{nm}</text>'
                        f'<text x="{G["right"]}" y="{ly}" {MONO} font-size="12.5" fill="#bbcac6" text-anchor="end">{size / total * 100:.1f}%</text>', b, 4))
    o.append(f'<g transform="rotate(-90 {cx} {cy})"><g>{"".join(seg)}'
             f'<animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" dur="40s" begin="3.5s" repeatCount="indefinite"/></g></g>')
    o.append(f'<text x="{cx}" y="{cy + 6}" {FONT} font-size="17" font-weight="800" fill="#fff" text-anchor="middle">{len(d["langs"])}</text>'
             f'<text x="{cx}" y="{cy + 22}" {FONT} font-size="10" fill="#bbcac6" text-anchor="middle">languages</text>')

    today = f"{dt.date.today():%d %b %Y}"
    if layout == "compact":
        o.append(f'<text x="{hx}" y="{H - L["foot"][0]}" {MONO} font-size="11" fill="#859490">one building per day · taller = more contributions</text>'
                 f'<text x="{hx}" y="{H - L["foot"][1]}" {MONO} font-size="11" fill="#859490">updated {today}</text>')
    else:
        o.append(f'<text x="{hx}" y="{H - L["foot"][0]}" {MONO} font-size="11" fill="#859490">one building per day · taller = more contributions · updated {today}</text>')
    o.append("</svg>")
    return "".join(o)


if __name__ == "__main__":
    args = sys.argv[1:]
    if "--accent" in args:
        i = args.index("--accent")
        ACCENT = args[i + 1]
        del args[i:i + 2]
    login, out = args[0], args[1]
    compact_out = args[2] if len(args) > 2 else None  # optional: portrait card for phones
    medium_out = args[3] if len(args) > 3 else None   # optional: card for tablets
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        raise SystemExit("Set GITHUB_TOKEN")
    data = fetch(login, token)
    for path, layout in ((out, "desktop"), (compact_out, "compact"), (medium_out, "medium")):
        if not path:
            continue
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(render(data, layout=layout))
        print(f"wrote {path}")
