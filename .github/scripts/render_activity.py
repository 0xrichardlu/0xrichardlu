"""Render the GitHub telemetry SVGs for the profile README.

    python .github/scripts/render_activity.py                 # live: needs GITHUB_TOKEN or PROFILE_TOKEN
    python .github/scripts/render_activity.py --fixture F.json # offline, from a saved GraphQL response

Writes assets/generated/{activity.json, telemetry-*.svg, pulse-*.svg}.
Private repositories only ever contribute counts and language bytes: no
repository name is read into the summary, so none can reach the images.
Standard library only.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import math
import os
import sys
import urllib.request
from xml.sax.saxutils import escape

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "assets", "generated")
LOGIN = os.environ.get("PROFILE_LOGIN", "0xrichardlu")

QUERY = """
query($login: String!, $from: DateTime!, $to: DateTime!) {
  user(login: $login) {
    contributionsCollection(from: $from, to: $to) {
      contributionCalendar { totalContributions weeks { contributionDays { date contributionCount } } }
      restrictedContributionsCount
      totalCommitContributions totalPullRequestContributions totalIssueContributions
      totalPullRequestReviewContributions
      commitContributionsByRepository(maxRepositories: 100) {
        repository { isPrivate } contributions { totalCount }
      }
    }
    publicRepos: repositories(ownerAffiliations: OWNER, privacy: PUBLIC) { totalCount }
    privateRepos: repositories(ownerAffiliations: OWNER, privacy: PRIVATE) { totalCount }
    repositories(first: 100, ownerAffiliations: OWNER, isFork: false) {
      nodes { isPrivate languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
        edges { size node { name color } } } }
    }
  }
}
"""

PALETTES = {
    "dark": dict(bg="#0d1117", panel="#161b22", border="#30363d", text="#e6edf3", muted="#8b949e",
                 faint="#21262d", c1="#58a6ff", c2="#a371f7", c3="#3fb950", c4="#d29922", c5="#f778ba",
                 heat=["#161b22", "#0e4429", "#006d32", "#26a641", "#39d353"]),
    "light": dict(bg="#ffffff", panel="#f6f8fa", border="#d0d7de", text="#1f2328", muted="#59636e",
                  faint="#eff2f5", c1="#0969da", c2="#8250df", c3="#1a7f37", c4="#9a6700", c5="#bf3989",
                  heat=["#ebedf0", "#9be9a8", "#40c463", "#30a14e", "#216e39"]),
}
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace"


# ------------------------------------------------------------------ data
def fetch(token: str, login: str, today: dt.date) -> dict:
    start = today - dt.timedelta(days=364)
    body = json.dumps({"query": QUERY, "variables": {
        "login": login, "from": f"{start}T00:00:00Z", "to": f"{today}T23:59:59Z"}}).encode()
    req = urllib.request.Request("https://api.github.com/graphql", data=body, headers={
        "Authorization": f"bearer {token}", "Content-Type": "application/json", "User-Agent": "profile-telemetry"})
    with urllib.request.urlopen(req, timeout=60) as r:
        data = json.load(r)
    if data.get("errors"):
        raise RuntimeError(json.dumps(data["errors"])[:500])
    return data


def streaks(days: list[tuple[str, int]], today: dt.date) -> tuple[int, int]:
    """Current and longest run of days with at least one contribution.

    The current streak survives a quiet *today* (the day is not over yet)."""
    counts = dict(days)
    longest = run = 0
    for _, c in sorted(days):
        run = run + 1 if c > 0 else 0
        longest = max(longest, run)
    d = today if counts.get(today.isoformat(), 0) > 0 else today - dt.timedelta(days=1)
    current = 0
    while counts.get(d.isoformat(), 0) > 0:
        current += 1
        d -= dt.timedelta(days=1)
    return current, longest


def summarise(raw: dict, today: dt.date) -> dict:
    u = raw["data"]["user"]
    cc = u["contributionsCollection"]
    days = [(d["date"], d["contributionCount"]) for w in cc["contributionCalendar"]["weeks"]
            for d in w["contributionDays"]]
    total = cc["contributionCalendar"]["totalContributions"]
    private_commits = sum(r["contributions"]["totalCount"] for r in cc["commitContributionsByRepository"]
                          if r["repository"]["isPrivate"])
    private = min(total, cc["restrictedContributionsCount"] + private_commits)
    langs: dict[str, dict] = {}
    for repo in u["repositories"]["nodes"]:
        for edge in repo["languages"]["edges"]:
            n = edge["node"]["name"]
            langs.setdefault(n, {"bytes": 0, "color": edge["node"]["color"] or "#8b949e"})
            langs[n]["bytes"] += edge["size"]
    total_bytes = sum(v["bytes"] for v in langs.values()) or 1
    top = sorted(langs.items(), key=lambda kv: -kv[1]["bytes"])
    mix = [{"name": n, "share": round(v["bytes"] / total_bytes, 4), "color": v["color"]} for n, v in top[:6]]
    rest = 1 - sum(m["share"] for m in mix)
    if rest > 0.001:
        mix.append({"name": "Other", "share": round(rest, 4), "color": "#6e7681"})
    current, longest = streaks(days, today)
    return {
        "login": LOGIN, "generated": today.isoformat(), "window_days": len(days),
        "total": total, "private": private, "public": total - private,
        "commits": cc["totalCommitContributions"], "prs": cc["totalPullRequestContributions"],
        "issues": cc["totalIssueContributions"], "reviews": cc["totalPullRequestReviewContributions"],
        "active_days": sum(1 for _, c in days if c > 0), "current_streak": current, "longest_streak": longest,
        "public_repos": u["publicRepos"]["totalCount"], "private_repos": u["privateRepos"]["totalCount"],
        "languages": mix, "days": days,
    }


# ------------------------------------------------------------------ render
def e(s) -> str:
    return escape(str(s), {'"': "&quot;"})


def frame(w, h, title, body, p, css=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" '
            f'aria-labelledby="title">\n<title id="title">{e(title)}</title>\n<style>'
            f'.sans{{font-family:{SANS}}} .mono{{font-family:{MONO}}} .t{{fill:{p["text"]}}} .m{{fill:{p["muted"]}}}'
            f' .b{{font-weight:700}} .sb{{font-weight:600}}'
            f'@media (prefers-reduced-motion: reduce){{*{{animation:none!important}}}}{css}</style>\n'
            f'<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="12" fill="{p["bg"]}" stroke="{p["border"]}"/>\n'
            f'{body}\n</svg>\n')


def t(x, y, s, cls, size, anchor="start", extra=""):
    return f'<text x="{x}" y="{y}" class="{cls}" font-size="{size}" text-anchor="{anchor}" {extra}>{e(s)}</text>'


def telemetry_svg(s: dict, p: dict) -> str:
    W, H = 1200, 300
    css = ".rise{animation:rise .8s ease-out both}@keyframes rise{from{opacity:0;transform:translateY(6px)}}"
    b = [t(28, 38, f"telemetry · last 12 months · rendered {s['generated']}", "mono m", 13)]
    tiles = [("contributions", f"{s['total']:,}", p["c1"]), ("public", f"{s['public']:,}", p["c3"]),
             ("private", f"{s['private']:,}", p["c2"]), ("active days", f"{s['active_days']}", p["c4"]),
             ("current streak", f"{s['current_streak']}d", p["c5"]), ("longest streak", f"{s['longest_streak']}d",
                                                                     p["c1"])]
    tw, th = 186, 92
    for i, (lab, val, col) in enumerate(tiles):
        x, y = 28 + (i % 3) * (tw + 12), 58 + (i // 3) * (th + 12)
        b.append(f'<g class="rise" style="animation-delay:{i*0.08:.2f}s">'
                 f'<rect x="{x}" y="{y}" width="{tw}" height="{th}" rx="10" fill="{p["panel"]}" stroke="{p["border"]}"/>'
                 f'<rect x="{x}" y="{y+14}" width="3" height="{th-28}" rx="1.5" fill="{col}"/>'
                 + t(x + 18, y + 50, val, "sans t b", 30) + t(x + 18, y + 74, lab, "mono m", 12) + '</g>')
    # right: repositories + language mix
    x0, w0 = 638, 534
    b.append(t(x0, 78, "repositories", "mono m", 12))
    b.append(t(x0, 112, f"{s['public_repos']} public", "sans t sb", 22)
             + t(x0 + 160, 112, f"{s['private_repos']} private", "sans t sb", 22)
             + t(x0 + 330, 112, "(counts only)", "mono m", 12))
    b.append(t(x0, 160, "language mix · owned repos, by bytes", "mono m", 12))
    x = x0
    for lang in s["languages"]:
        w = max(lang["share"] * w0, 2)
        b.append(f'<rect x="{x:.1f}" y="172" width="{w:.1f}" height="14" fill="{e(lang["color"])}"/>')
        x += w
    b.append(f'<rect x="{x0}" y="172" width="{w0}" height="14" rx="3" fill="none" stroke="{p["bg"]}" stroke-width="2"/>')
    for i, lang in enumerate(s["languages"]):
        lx, ly = x0 + (i % 3) * 180, 214 + (i // 3) * 26
        b.append(f'<circle cx="{lx+5}" cy="{ly-4}" r="5" fill="{e(lang["color"])}"/>'
                 + t(lx + 16, ly, f"{lang['name']} {lang['share']*100:.1f}%", "sans t", 13.5))
    b.append(t(28, 282, f"{s['commits']:,} commits · {s['prs']} pull requests · {s['issues']} issues · "
                        f"{s['reviews']} reviews", "mono m", 12))
    title = (f"GitHub telemetry for {s['login']} over the last 12 months: {s['total']} contributions "
             f"({s['public']} public, {s['private']} private), {s['active_days']} active days, current streak "
             f"{s['current_streak']} days, longest {s['longest_streak']} days; {s['public_repos']} public and "
             f"{s['private_repos']} private repositories; top languages: "
             + ", ".join(f"{l['name']} {l['share']*100:.0f}%" for l in s["languages"][:4]) + ".")
    return frame(W, H, title, "\n".join(b), p, css)


def pulse_svg(s: dict, p: dict) -> str:
    """Weekly contributions as a signal trace with a heat strip of every day beneath it."""
    W, H = 1200, 300
    days = s["days"]
    # place each day by its date: column = calendar week (Sunday first), row = weekday
    first = dt.date.fromisoformat(days[0][0])
    sunday = first - dt.timedelta(days=(first.weekday() + 1) % 7)
    cells = [((dt.date.fromisoformat(d) - sunday).days // 7, (dt.date.fromisoformat(d).weekday() + 1) % 7, c)
             for d, c in days]
    n = cells[-1][0] + 1
    weeks = [0] * n
    for col, _, c in cells:
        weeks[col] += c
    peak = max(weeks) or 1
    x0, x1, base, top = 40, 1160, 168, 52
    xs = [x0 + i * (x1 - x0) / max(n - 1, 1) for i in range(n)]
    ys = [base - (base - top) * math.sqrt(w / peak) for w in weeks]
    d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in zip(xs, ys))
    css = (".trace{stroke-dasharray:4000;stroke-dashoffset:0;animation:trace 5s ease-out both}"
           "@keyframes trace{from{stroke-dashoffset:4000}}"
           ".fire{animation:fire 4s ease-in-out infinite;transform-box:fill-box;transform-origin:center}"
           "@keyframes fire{0%,100%{opacity:.35}50%{opacity:1}}")
    b = [t(28, 34, "pulse · weekly contributions as a signal, every day as a cell", "mono m", 13)]
    for frac in (0.25, 0.5, 0.75, 1.0):
        y = base - (base - top) * frac
        b.append(f'<line x1="{x0}" y1="{y:.1f}" x2="{x1}" y2="{y:.1f}" stroke="{p["faint"]}"/>')
    b.append(f'<line x1="{x0}" y1="{base}" x2="{x1}" y2="{base}" stroke="{p["border"]}"/>')
    b.append(f'<path d="{d} L{x1} {base} L{x0} {base} Z" fill="{p["c1"]}" fill-opacity=".07"/>')
    b.append(f'<path d="{d}" fill="none" stroke="{p["c1"]}" stroke-width="2.2" stroke-linejoin="round" class="trace"/>')
    for i, (x, y, w) in enumerate(zip(xs, ys, weeks)):
        if w:
            r = 2 + 4 * math.sqrt(w / peak)
            b.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{p["c2"]}" class="fire" '
                     f'style="animation-delay:{(i*0.11)%4:.2f}s"/>')
    b.append(f'<circle r="5" fill="{p["c1"]}"><animateMotion dur="9s" repeatCount="indefinite" path="{d}"/></circle>')
    # month labels
    seen = set()
    for (date, _), (col, _, _) in zip(days, cells):
        m = date[:7]
        if date[8:10] <= "07" and m not in seen:
            seen.add(m)
            b.append(t(xs[col], base + 18, dt.date.fromisoformat(date).strftime("%b"), "mono m", 11, "middle"))
    # heat strip: 7 rows x weeks
    peak_day = max((c for _, c in days), default=0) or 1
    cw = (x1 - x0) / max(n, 1)
    for col, row, c in cells:
        lvl = 0 if c == 0 else min(4, 1 + int(3 * c / peak_day + 0.0001))
        b.append(f'<rect x="{x0 + col * cw:.1f}" y="{200 + row * 11}" width="{cw-2:.1f}" height="9" rx="2" '
                 f'fill="{p["heat"][lvl]}"/>')
    title = (f"Contribution pulse for {s['login']}: the last 12 months drawn as a weekly signal trace "
             f"(peak week {peak} contributions) above a heat strip of every day; {s['total']} contributions, "
             f"{s['active_days']} active days.")
    return frame(W, H, title, "\n".join(b), p, css)


def write_all(summary: dict, out: str = OUT) -> list[str]:
    os.makedirs(out, exist_ok=True)
    paths = []
    with open(os.path.join(out, "activity.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(summary, f, indent=1)
    paths.append(os.path.join(out, "activity.json"))
    for mode, pal in PALETTES.items():
        for name, fn in (("telemetry", telemetry_svg), ("pulse", pulse_svg)):
            path = os.path.join(out, f"{name}-{mode}.svg")
            with open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write(fn(summary, pal))
            paths.append(path)
    return paths


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--fixture", help="saved GraphQL response to render instead of calling the API")
    ap.add_argument("--today", help="override today's date (YYYY-MM-DD)")
    ap.add_argument("--out", default=OUT)
    a = ap.parse_args(argv)
    today = dt.date.fromisoformat(a.today) if a.today else dt.datetime.now(dt.timezone.utc).date()
    if a.fixture:
        with open(a.fixture, encoding="utf-8") as f:
            raw = json.load(f)
    else:
        token = os.environ.get("PROFILE_TOKEN") or os.environ.get("GITHUB_TOKEN")
        if not token:
            sys.exit("set PROFILE_TOKEN or GITHUB_TOKEN")
        raw = fetch(token, LOGIN, today)
    summary = summarise(raw, today)
    for path in write_all(summary, a.out):
        print("wrote", os.path.relpath(path, ROOT))


if __name__ == "__main__":
    main()
