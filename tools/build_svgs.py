"""Build the static profile SVGs (light + dark) from one set of templates.

Usage:  python tools/build_svgs.py
Writes into assets/. Standard library only. GitHub serves README images
through a sanitising proxy, so these SVGs use only inline CSS and SMIL
animation: no scripts, no external fonts, no external images.
"""
from __future__ import annotations

import math
import os
from xml.sax.saxutils import escape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "assets")

PALETTES = {
    "dark": dict(bg="#0d1117", panel="#161b22", panel2="#1c2129", border="#30363d",
                 text="#e6edf3", muted="#8b949e", faint="#3d444d",
                 c1="#58a6ff", c2="#a371f7", c3="#3fb950", c4="#d29922", c5="#f778ba"),
    "light": dict(bg="#ffffff", panel="#f6f8fa", panel2="#eef1f4", border="#d0d7de",
                  text="#1f2328", muted="#59636e", faint="#d8dee4",
                  c1="#0969da", c2="#8250df", c3="#1a7f37", c4="#9a6700", c5="#bf3989"),
}

SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace"


def e(s: str) -> str:
    return escape(s, {'"': "&quot;"})


def svg(w: int, h: int, title: str, body: str, p: dict, css: str = "", frame: bool = True) -> str:
    base_css = f"""
.sans{{font-family:{SANS}}} .mono{{font-family:{MONO}}}
.t{{fill:{p['text']}}} .m{{fill:{p['muted']}}} .b{{font-weight:700}} .sb{{font-weight:600}}
.k1{{fill:{p['c1']}}} .k2{{fill:{p['c2']}}} .k3{{fill:{p['c3']}}} .k4{{fill:{p['c4']}}} .k5{{fill:{p['c5']}}}
@media (prefers-reduced-motion: reduce){{*{{animation:none!important}}}}
"""
    bg = (f'<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="12" fill="{p["bg"]}" '
          f'stroke="{p["border"]}"/>') if frame else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-labelledby="title">\n<title id="title">{e(title)}</title>\n'
            f'<style>{base_css}{css}</style>\n{bg}\n{body}\n</svg>\n')


def text(x, y, s, cls="sans t", size=14, anchor="start", extra=""):
    return (f'<text x="{x}" y="{y}" class="{cls}" font-size="{size}" text-anchor="{anchor}" {extra}>'
            f'{e(s)}</text>')


def pill(x, y, label, p, color, size=13, h=26):
    w = round(len(label) * size * 0.6 + 24)
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{h/2}" fill="{color}" fill-opacity="0.12" '
            f'stroke="{color}" stroke-opacity="0.45"/>'
            + text(x + w / 2, y + h / 2 + size * 0.36, label, "mono", size, "middle", f'fill="{color}"'), w)


def dot_grid(w, h, p, step=24, r=1.1, opacity=0.5):
    return (f'<defs><pattern id="grid" width="{step}" height="{step}" patternUnits="userSpaceOnUse">'
            f'<circle cx="{step/2}" cy="{step/2}" r="{r}" fill="{p["faint"]}"/></pattern></defs>'
            f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="12" fill="url(#grid)" opacity="{opacity}"/>')


# ---------------------------------------------------------------- hand skeleton
# 21 MediaPipe-style keypoints of an open right hand, wrist at origin, fingers up.
HAND = [(0, 0),
        (-18, -12), (-31, -25), (-40, -38), (-47, -49),   # thumb
        (-16, -48), (-18, -70), (-19, -84), (-20, -96),   # index
        (-2, -50), (-2, -75), (-2, -90), (-2, -103),      # middle
        (12, -47), (14, -69), (15, -82), (16, -93),       # ring
        (24, -40), (29, -57), (32, -68), (35, -78)]       # pinky
HAND_EDGES = [(0, 1), (1, 2), (2, 3), (3, 4), (0, 5), (5, 6), (6, 7), (7, 8), (5, 9), (9, 10), (10, 11),
              (11, 12), (9, 13), (13, 14), (14, 15), (15, 16), (13, 17), (0, 17), (17, 18), (18, 19), (19, 20)]


def hand(cx, cy, scale, p, color, dot_color=None, sw=2.0, r=3.2, cls=""):
    ox, oy = cx + 10 * scale, cy + 52 * scale  # centre the hand's bounding box on (cx, cy)
    pts = [(ox + x * scale, oy + y * scale) for x, y in HAND]
    lines = "".join(f'<line x1="{pts[a][0]:.1f}" y1="{pts[a][1]:.1f}" x2="{pts[b][0]:.1f}" y2="{pts[b][1]:.1f}"/>'
                    for a, b in HAND_EDGES)
    dots = "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r if i not in (4, 8, 12, 16, 20) else r*1.35:.1f}"/>'
                   for i, (x, y) in enumerate(pts))
    return (f'<g class="{cls}"><g stroke="{color}" stroke-width="{sw}" stroke-linecap="round" opacity="0.8">{lines}</g>'
            f'<g fill="{dot_color or color}">{dots}</g></g>')


# ---------------------------------------------------------------- hero
def hero(p):
    W, H = 1200, 340
    css = f"""
.halo{{animation:glow 6s ease-in-out infinite;opacity:.15}}
@keyframes glow{{0%,100%{{opacity:.12}}8%{{opacity:.9}}25%{{opacity:.12}}}}
.breathe{{animation:breathe 6s ease-in-out infinite;transform-origin:940px 170px}}
@keyframes breathe{{0%,100%{{opacity:.55;transform:scale(.97)}}50%{{opacity:1;transform:scale(1.02)}}}}
.live{{animation:blink 1.6s steps(2,start) infinite}}
@keyframes blink{{to{{visibility:hidden}}}}
"""
    b = [dot_grid(W, H, p)]
    b.append(f'<circle cx="68" cy="80" r="5" fill="{p["c3"]}" class="live"/>')
    b.append(text(82, 85, "online  ·  ~/0xrichardlu", "mono m", 14))
    b.append(text(56, 160, "Richard Lu", "sans t b", 64))
    b.append(text(58, 202, "LLM agents · automation · real-time interaction · RL & robotics", "sans m", 21))
    x = 58
    for label, col in (("Bonn, DE", p["c1"]), ("HS Koblenz · Technoinformatik", p["c2"]),
                       ("AIx ORIGIN 2026 · 1st place", p["c4"])):
        s, w = pill(x, 232, label, p, col)
        b.append(s)
        x += w + 10
    b.append(text(58, 298, "// let us become better.", "mono m", 15, extra='font-style="italic"'))

    # agent loop on the right
    cx, cy, R = 940, 170, 112
    b.append(f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="{p["border"]}" stroke-width="1.5" '
             f'stroke-dasharray="4 6"/>')
    b.append(f'<circle cx="{cx}" cy="{cy}" r="{R+34}" fill="none" stroke="{p["faint"]}" stroke-width="1" opacity=".7"/>')
    b.append(hand(cx, cy, 1.25, p, p["c1"], p["text"], sw=2.2, r=2.8, cls="breathe"))
    nodes = [("plan", -90, p["c1"]), ("act", 0, p["c2"]), ("observe", 90, p["c3"]), ("reflect", 180, p["c4"])]
    for i, (lab, ang, col) in enumerate(nodes):
        nx, ny = cx + R * math.cos(math.radians(ang)), cy + R * math.sin(math.radians(ang))
        b.append(f'<circle cx="{nx:.1f}" cy="{ny:.1f}" r="38" fill="{col}" class="halo" '
                 f'style="animation-delay:{i*1.5}s"/>')
        b.append(f'<circle cx="{nx:.1f}" cy="{ny:.1f}" r="31" fill="{p["panel"]}" stroke="{col}" stroke-width="2"/>')
        b.append(text(nx, ny + 4, lab, "mono t", 11, "middle"))
    # clockwise path from the top node, so the signal reaches each node as its halo lights
    path = f'M {cx} {cy-R} A {R} {R} 0 1 1 {cx-0.01} {cy-R}'
    for d, col, rr in ((0, p["c1"], 5), (-3, p["c2"], 3.5)):
        b.append(f'<circle r="{rr}" fill="{col}"><animateMotion dur="6s" begin="{d}s" repeatCount="indefinite" '
                 f'path="{path}"/></circle>')
    title = ("Richard Lu. LLM agents, automation, real-time interaction, RL and robotics. Bonn, Germany; "
             "Technoinformatik at HS Koblenz; 1st place at AIx ORIGIN 2026. Artwork: an agent loop "
             "(plan, act, observe, reflect) circling a tracked hand skeleton.")
    return svg(W, H, title, "\n".join(b), p, css)


# ---------------------------------------------------------------- typing ticker
TICKER = ["> building LLM agents that do real work",
          "> n8n pipelines · Claude · ChatGPT · DeepSeek",
          "> real-time WebGL & hand tracking in the browser",
          "> learning RL & robotics, one env at a time"]


def _kt(pairs):
    """Turn (time, value) pairs into keyTimes/values, dropping duplicate times."""
    out = []
    for t, v in pairs:
        t = round(min(max(t, 0), 1), 4)
        if out and out[-1][0] == t:
            out[-1] = (t, v)
        else:
            out.append((t, v))
    return ";".join(str(t) for t, _ in out), ";".join(str(v) for _, v in out)


def typing(p):
    W, H, size, cw = 760, 64, 19, 11.4
    dur, n = 18, len(TICKER)
    slot = 1 / n
    css = ""
    b = [f'<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="10" fill="{p["panel"]}" stroke="{p["border"]}"/>']
    for i, line in enumerate(TICKER):
        tw = len(line) * cw
        x0 = (W - tw) / 2
        s = i * slot
        kt, vals = _kt([(0, 0), (s, 0), (s + slot * .45, tw), (s + slot * .85, tw), (s + slot * .97, 0), (1, 0)])
        b.append(f'<clipPath id="c{i}"><rect x="{x0-2:.1f}" y="10" height="44" width="0">'
                 f'<animate attributeName="width" dur="{dur}s" repeatCount="indefinite" keyTimes="{kt}" '
                 f'values="{vals}"/></rect></clipPath>')
        col = (p["c1"], p["c2"], p["c3"], p["c4"])[i]
        b.append(f'<g clip-path="url(#c{i})"><text x="{x0:.1f}" y="{H/2+size*.36:.1f}" class="mono t" '
                 f'font-size="{size}" textLength="{tw:.1f}" lengthAdjust="spacingAndGlyphs">'
                 f'<tspan fill="{col}">{e(line[:2])}</tspan>{e(line[2:])}</text></g>')
        ktx, vx = _kt([(0, x0), (s, x0), (s + slot * .45, x0 + tw), (s + slot * .85, x0 + tw),
                       (s + slot * .97, x0), (1, x0)])
        ko, vo = _kt([(0, 0), (s, 1), (s + slot, 0), (1, 0)]) if i else _kt([(0, 1), (slot, 0), (1, 0)])
        b.append(f'<rect y="{H/2-11}" width="10" height="22" fill="{col}" opacity="0">'
                 f'<animate attributeName="x" dur="{dur}s" repeatCount="indefinite" keyTimes="{ktx}" values="{vx}"/>'
                 f'<animate attributeName="opacity" dur="{dur}s" repeatCount="indefinite" calcMode="discrete" '
                 f'keyTimes="{ko}" values="{vo}"/></rect>')
    title = "Ticker: " + "; ".join(l[2:] for l in TICKER) + "."
    return svg(W, H, title, "\n".join(b), p, css, frame=False)


# ---------------------------------------------------------------- whoami
def whoami(p):
    W = 1200
    K, S, M, D, N = "k1", "t", "m", "k2", "k4"   # key, string, muted, dash, number/accent
    lines = [
        [("# agent.yaml — a model card for a person", M)],
        [("name", K), (": ", M), ("Richard Lu", S), ("  # Xinbin Lu", M)],
        [("base", K), (": ", M), ("Bonn, Germany", S)],
        [("study", K), (": ", M), ("Technoinformatik @ HS Koblenz", S), ("  # 2023 – 2027", M)],
        [("builds", K), (":", M)],
        [("  - ", D), ("LLM agents & n8n pipelines", S), ("  # 40–130 nodes, in production", M)],
        [("  - ", D), ("real-time WebGL & hand tracking", S), ("  # Three.js, GLSL, MediaPipe", M)],
        [("  - ", D), ("hardware-driven visuals", S), ("  # Web Serial → render loop", M)],
        [("models", K), (": ", M), ("[", M), ("Claude, ChatGPT, DeepSeek", S), ("]", M)],
        [("stack", K), (": ", M), ("[", M), ("Python, TypeScript, JavaScript, React, Solidity", S), ("]", M)],
        [("exploring", K), (": ", M), ("[", M), ("LLM evals, RL, legged robots", S), ("]", M)],
        [("awards", K), (": ", M), ("[", M), ("AIx ORIGIN Summit 2026 — 1st place", N), ("]", M)],
        [("motto", K), (": ", M), ('"let us become better."', "k3")],
        [("status", K), (": ", M), ("online", "k3")],
    ]
    top, lh = 74, 27
    H = top + len(lines) * lh + 34
    css = f"""
.ln{{animation:show .35s ease-out both}}
@keyframes show{{from{{opacity:0;transform:translateX(-6px)}}to{{opacity:1;transform:none}}}}
.cur{{animation:blink 1.1s steps(2,start) infinite}}
@keyframes blink{{to{{visibility:hidden}}}}
.pulse{{animation:pulse 2.4s ease-in-out infinite;transform-box:fill-box;transform-origin:center}}
@keyframes pulse{{0%,100%{{opacity:.35;transform:scale(1)}}50%{{opacity:1;transform:scale(1.25)}}}}
"""
    b = [f'<rect x="1" y="1" width="{W-2}" height="40" rx="12" fill="{p["panel"]}"/>',
         f'<rect x="1" y="28" width="{W-2}" height="14" fill="{p["panel"]}"/>',
         f'<line x1="1" y1="41.5" x2="{W-1}" y2="41.5" stroke="{p["border"]}"/>']
    for i, c in enumerate(("#ff5f57", "#febc2e", "#28c840")):
        b.append(f'<circle cx="{26+i*20}" cy="21" r="6" fill="{c}"/>')
    b.append(text(W / 2, 26, "richard@bonn: ~/profile — agent.yaml", "mono m", 13, "middle"))
    for i, segs in enumerate(lines):
        y = top + i * lh
        spans = "".join(f'<tspan class="{c if c.startswith("k") or c in ("t","m") else "t"}">{e(t)}</tspan>'
                        for t, c in segs)
        b.append(f'<g class="ln" style="animation-delay:{0.15+i*0.11:.2f}s">'
                 f'<text x="34" y="{y}" class="mono m" font-size="13" text-anchor="end" opacity=".6">{i+1}</text>'
                 f'<text x="52" y="{y}" class="mono" font-size="15" xml:space="preserve">{spans}</text></g>')
    last = len(lines) - 1
    b.append(f'<rect x="{52 + len("status: online") * 9 + 6}" y="{top + last*lh - 14}" width="9" height="18" '
             f'fill="{p["c3"]}" class="cur"/>')

    # right column: now.log
    x0, y0, w0 = 760, 64, 410
    b.append(f'<rect x="{x0}" y="{y0}" width="{w0}" height="{H-y0-24}" rx="10" fill="{p["panel"]}" '
             f'stroke="{p["border"]}"/>')
    b.append(text(x0 + 20, y0 + 32, "now.log", "mono t sb", 14))
    b.append(f'<circle cx="{x0+w0-28}" cy="{y0+27}" r="5" fill="{p["c3"]}" class="pulse"/>')
    items = [("BUILD", p["c1"], "gesture-lab", "hand-driven light & water demos"),
             ("SHIP", p["c2"], "LLM agents", "sourcing, scoring, risk alerts"),
             ("READ", p["c3"], "RL & locomotion", "Gymnasium, tianshou, rsl_rl"),
             ("EVAL", p["c4"], "LLM evaluation", "lm-eval-harness, lighteval"),
             ("WRITE", p["c5"], "frontier notes", "fact-checked research repos")]
    for i, (tag, col, a, bb) in enumerate(items):
        y = y0 + 74 + i * 62
        b.append(f'<g class="ln" style="animation-delay:{1.2+i*0.18:.2f}s">'
                 f'<rect x="{x0+20}" y="{y-16}" width="58" height="22" rx="5" fill="{col}" fill-opacity=".14"/>'
                 + text(x0 + 49, y - 1, tag, "mono b", 11, "middle", f'fill="{col}"')
                 + text(x0 + 92, y, a, "sans t sb", 15)
                 + text(x0 + 92, y + 22, bb, "sans m", 13) + '</g>')
    title = ("Model card for Richard Lu in an editor window: based in Bonn, studies Technoinformatik at HS Koblenz "
             "(2023 to 2027). Builds LLM agents and n8n pipelines (40 to 130 nodes, in production), real-time WebGL "
             "and hand tracking, hardware-driven visuals over Web Serial. Models: Claude, ChatGPT, DeepSeek. Stack: "
             "Python, TypeScript, JavaScript, React, Solidity. Exploring LLM evals, RL, legged robots. Award: AIx "
             "ORIGIN Summit 2026, 1st place. Now: building gesture-lab, shipping LLM agents, reading RL and "
             "locomotion, evaluating LLMs, writing fact-checked research notes.")
    return svg(W, H, title, "\n".join(b), p, css)


# ---------------------------------------------------------------- focus cards
def focus(p):
    W, H = 1200, 250
    css = """
.spin{animation:spin 2.4s ease-in-out infinite alternate;transform-box:view-box}
@keyframes spin{from{transform:rotate(-18deg)}to{transform:rotate(22deg)}}
.knee{animation:knee 1.2s ease-in-out infinite alternate;transform-box:view-box}
@keyframes knee{from{transform:rotate(10deg)}to{transform:rotate(55deg)}}
.wave{animation:wave 2.8s ease-in-out infinite;transform-box:fill-box;transform-origin:50% 100%}
@keyframes wave{0%,100%{transform:rotate(-6deg)}50%{transform:rotate(6deg)}}
"""
    cards = [
        ("LLM agents & automation", p["c1"],
         ["n8n pipelines of 40–130 nodes", "LLM scoring, tiering, JSON extraction", "dedupe, retries, config-driven"]),
        ("Real-time interaction", p["c2"],
         ["Three.js / WebGL + custom GLSL", "MediaPipe hand & body tracking", "Web Serial: hardware drives the scene"]),
        ("RL & robotics", p["c3"],
         ["Gymnasium & tianshou experiments", "legged-robot training with rsl_rl", "kinematics in PyTorch"]),
    ]
    cw, gap, x = 392, 12, 0
    b = []
    for i, (title, col, bullets) in enumerate(cards):
        x = i * (cw + gap)
        b.append(f'<rect x="{x+0.5}" y="0.5" width="{cw-1}" height="{H-1}" rx="12" fill="{p["bg"]}" '
                 f'stroke="{p["border"]}"/>')
        b.append(f'<rect x="{x+0.5}" y="0.5" width="{cw-1}" height="4" rx="2" fill="{col}"/>')
        ix, iy = x + 52, 64
        b.append(f'<circle cx="{ix}" cy="{iy}" r="30" fill="{col}" fill-opacity=".1" stroke="{col}" stroke-opacity=".35"/>')
        if i == 0:   # small agent graph with a travelling token
            pts = [(ix - 14, iy - 10), (ix + 14, iy - 10), (ix, iy + 14)]
            b.append(f'<g stroke="{col}" stroke-width="2">' + "".join(
                f'<line x1="{a[0]}" y1="{a[1]}" x2="{c[0]}" y2="{c[1]}"/>' for a, c in
                ((pts[0], pts[1]), (pts[1], pts[2]), (pts[2], pts[0]))) + '</g>')
            b.append("".join(f'<circle cx="{a}" cy="{c}" r="5" fill="{p["bg"]}" stroke="{col}" stroke-width="2"/>'
                             for a, c in pts))
            path = "M{} {} L{} {} L{} {} Z".format(*pts[0], *pts[1], *pts[2])
            b.append(f'<circle r="3" fill="{col}"><animateMotion dur="2.4s" repeatCount="indefinite" path="{path}"/></circle>')
        elif i == 1:
            b.append(hand(ix, iy, 0.42, p, col, col, sw=1.6, r=1.6, cls="wave"))
        else:        # two-link leg swinging from a hip joint
            hx, hy = ix, iy - 16
            b.append(f'<g class="spin" style="transform-origin:{hx}px {hy}px">'
                     f'<line x1="{hx}" y1="{hy}" x2="{hx}" y2="{hy+18}" stroke="{col}" stroke-width="4" stroke-linecap="round"/>'
                     f'<g class="knee" style="transform-origin:{hx}px {hy+18}px">'
                     f'<line x1="{hx}" y1="{hy+18}" x2="{hx}" y2="{hy+34}" stroke="{col}" stroke-width="4" stroke-linecap="round"/>'
                     f'<circle cx="{hx}" cy="{hy+34}" r="3.5" fill="{col}"/></g>'
                     f'<circle cx="{hx}" cy="{hy+18}" r="3.5" fill="{p["bg"]}" stroke="{col}" stroke-width="2"/></g>'
                     f'<circle cx="{hx}" cy="{hy}" r="5" fill="{col}"/>')
        b.append(text(x + 98, 58, title, "sans t b", 19))
        b.append(text(x + 98, 80, ("agents", "interaction", "robotics")[i], "mono", 12, extra=f'fill="{col}"'))
        for j, s in enumerate(bullets):
            y = 138 + j * 32
            b.append(f'<circle cx="{x+32}" cy="{y-5}" r="3" fill="{col}"/>')
            b.append(text(x + 46, y, s, "sans m", 14.5))
    title = ("Focus areas. LLM agents and automation: n8n pipelines of 40 to 130 nodes, LLM scoring, tiering and JSON "
             "extraction, deduplication, retries, config-driven runs. Real-time interaction: Three.js and WebGL with "
             "custom GLSL, MediaPipe hand and body tracking, Web Serial hardware input. RL and robotics: Gymnasium "
             "and tianshou experiments, legged-robot training with rsl_rl, kinematics in PyTorch.")
    return svg(W, H, title, "\n".join(b), p, css, frame=False)


# ---------------------------------------------------------------- agent architecture
def arch(p):
    W, H = 1200, 420
    css = """
.dash{animation:dash 1.2s linear infinite}
@keyframes dash{to{stroke-dashoffset:-20}}
"""
    steps = [("Schedule", "cron · webhook", p["c1"]),
             ("Collect", "search + scrape", p["c1"]),
             ("Normalize", "clean · dedupe", p["c2"]),
             ("LLM judge", "score · tier · JSON", p["c2"]),
             ("Route", "accept / reject", p["c3"]),
             ("Deliver", "Sheets · CRM · Slack", p["c3"])]
    bw, bh, y = 160, 84, 168
    gap = (W - 48 - 6 * bw) / 5
    b = [dot_grid(W, H, p, opacity=.35)]
    b.append(text(28, 40, "one run of an LLM sourcing agent", "mono m", 13))
    xs = [24 + i * (bw + gap) for i in range(6)]
    # config service
    cx0, cw0 = 330, 540
    b.append(f'<rect x="{cx0}" y="58" width="{cw0}" height="50" rx="10" fill="{p["panel"]}" stroke="{p["c4"]}" '
             f'stroke-opacity=".7"/>')
    b.append(text(cx0 + cw0 / 2, 80, "config service", "sans t sb", 15, "middle"))
    b.append(text(cx0 + cw0 / 2, 99, "search terms · scoring thresholds · model choice", "mono m", 12, "middle"))
    for i in (1, 3, 4):
        mx = xs[i] + bw / 2
        b.append(f'<path d="M{mx} {y} L{mx} 130 Q{mx} 118 {mx + (12 if mx < cx0 + cw0/2 else -12)} 118 '
                 f'L{min(max(mx, cx0+30), cx0+cw0-30)} 118 L{min(max(mx, cx0+30), cx0+cw0-30)} 108" fill="none" '
                 f'stroke="{p["c4"]}" stroke-width="1.5" stroke-dasharray="5 5" class="dash" opacity=".8"/>')
    # main row
    for i in range(5):
        x1, x2 = xs[i] + bw, xs[i + 1]
        b.append(f'<line x1="{x1}" y1="{y+bh/2}" x2="{x2-6}" y2="{y+bh/2}" stroke="{p["muted"]}" stroke-width="1.5"/>'
                 f'<path d="M{x2-8} {y+bh/2-5} L{x2-1} {y+bh/2} L{x2-8} {y+bh/2+5}" fill="{p["muted"]}"/>')
    for i, (t1, t2, col) in enumerate(steps):
        x = xs[i]
        b.append(f'<rect x="{x}" y="{y}" width="{bw}" height="{bh}" rx="10" fill="{p["panel"]}" stroke="{col}" '
                 f'stroke-width="1.5"/>')
        b.append(f'<circle cx="{x+20}" cy="{y}" r="11" fill="{col}"/>')
        b.append(text(x + 20, y + 4, str(i + 1), "mono b", 12, "middle", f'fill="{p["bg"]}"'))
        b.append(text(x + bw / 2, y + 40, t1, "sans t sb", 16, "middle"))
        b.append(text(x + bw / 2, y + 63, t2, "mono m", 12, "middle"))
    path = f"M{xs[0]+bw/2} {y+bh/2} L{xs[5]+bw/2} {y+bh/2}"
    for d in (0, -1.75):
        b.append(f'<circle r="5" fill="{p["c1"]}" opacity=".9"><animateMotion dur="3.5s" begin="{d}s" '
                 f'repeatCount="indefinite" path="{path}"/></circle>')
    # failure path
    fy = 312
    b.append(f'<rect x="{xs[1]}" y="{fy}" width="{xs[4]+bw-xs[1]}" height="44" rx="10" fill="none" '
             f'stroke="{p["c5"]}" stroke-opacity=".7" stroke-dasharray="6 5"/>')
    b.append(text((xs[1] + xs[4] + bw) / 2, fy + 27, "on failure: retry → dead-letter → alert   (a failed fetch is never "
             "recorded as a rejected lead)", "mono", 12.5, "middle", f'fill="{p["c5"]}"'))
    for i in (1, 3):
        mx = xs[i] + bw / 2
        b.append(f'<line x1="{mx}" y1="{y+bh}" x2="{mx}" y2="{fy}" stroke="{p["c5"]}" stroke-width="1.2" '
                 f'stroke-dasharray="4 4" opacity=".7"/>')
    b.append(text(W / 2, 392, "models: Claude · ChatGPT · DeepSeek     ·     every LLM answer is parsed and "
             "validated as JSON before it is written", "sans m", 13.5, "middle"))
    title = ("Architecture of an LLM sourcing agent in six steps: 1 schedule (cron or webhook); 2 collect (search and "
             "scrape public profiles); 3 normalize (clean and deduplicate against history); 4 LLM judge (score, tier, "
             "structured JSON); 5 route (accept or reject); 6 deliver (Google Sheets, CRM, Slack). A config service "
             "supplies search terms, thresholds and model choice. On failure: retry, dead-letter, alert; a failed "
             "fetch is never recorded as a rejected lead.")
    return svg(W, H, title, "\n".join(b), p, css)


# ---------------------------------------------------------------- project cards
def chips(x, y, labels, p, color, maxw, size=12):
    out, cx, cy = [], x, y
    for lab in labels:
        w = round(len(lab) * size * 0.6 + 20)
        if cx + w > x + maxw:
            cx, cy = x, cy + 32
        out.append(f'<rect x="{cx}" y="{cy}" width="{w}" height="24" rx="6" fill="{p["panel2"]}" stroke="{p["border"]}"/>'
                   + text(cx + w / 2, cy + 16, lab, "mono", size, "middle", f'fill="{color}"'))
        cx += w + 8
    return "".join(out)


def card_gesture(p):
    W, H = 1200, 320
    css = """
.ring{animation:ring 3.2s ease-out infinite;transform-box:fill-box;transform-origin:center}
@keyframes ring{from{transform:scale(.2);opacity:.9}to{transform:scale(1);opacity:0}}
.fly{animation:fly 2.6s ease-in-out infinite}
@keyframes fly{0%,100%{opacity:.15}45%{opacity:1}}
"""
    b = [dot_grid(W, H, p, opacity=.3)]
    b.append(text(40, 62, "gesture-lab", "sans t b", 34))
    b.append(text(250, 62, "· Living Light", "sans m", 22))
    desc = ["Play with water, fireflies, a living garden, ink, sand, shadow puppets",
            "and a cosmic gravity field using only your hands. Real-time hand and",
            "body tracking plus GPU simulations, entirely in the browser.",
            "The camera image never leaves your device."]
    for i, s in enumerate(desc):
        b.append(text(40, 104 + i * 25, s, "sans m", 16))
    b.append(chips(40, 214, ["7 demos", "MediaPipe hands + body", "Three.js / GLSL", "GPU wave + boids",
                             "TypeScript"], p, p["c2"], 680))
    b.append(text(40, 292, "▶ 0xrichardlu.github.io/gesture-lab", "mono", 14, extra=f'fill="{p["c1"]}"'))
    # illustration: ripples under a hand, fireflies around
    ix, iy = 960, 165
    b.append(f'<rect x="760" y="24" width="416" height="272" rx="12" fill="{p["panel"]}" stroke="{p["border"]}"/>')
    for d in (0, 1.07, 2.13):
        b.append(f'<ellipse cx="{ix}" cy="{iy+62}" rx="150" ry="42" fill="none" stroke="{p["c1"]}" stroke-width="2" '
                 f'class="ring" style="animation-delay:{d}s"/>')
    b.append(hand(ix, iy - 6, 1.05, p, p["c2"], p["text"], sw=2.2, r=2.8))
    flies = [(820, 70), (1120, 90), (850, 250), (1100, 230), (900, 110), (1040, 60), (1150, 170), (800, 160),
             (1010, 270), (870, 190)]
    for i, (fx, fy) in enumerate(flies):
        b.append(f'<circle cx="{fx}" cy="{fy}" r="{2.5 + (i % 3)}" fill="{p["c4"]}" class="fly" '
                 f'style="animation-delay:{(i*0.37)%2.6:.2f}s"/>')
    title = ("gesture-lab, Living Light: play with water, fireflies, a living garden, ink, sand, shadow puppets and a "
             "cosmic gravity field using only your hands. Real-time hand and body tracking (MediaPipe) plus GPU "
             "simulations (Three.js, GLSL) in the browser; the camera image never leaves the device. 7 demos, "
             "TypeScript, MIT licence. Live at 0xrichardlu.github.io/gesture-lab.")
    return svg(W, H, title, "\n".join(b), p, css)


def card_boo(p):
    W, H = 590, 330
    css = """
.bob{animation:bob 3s ease-in-out infinite;transform-box:fill-box;transform-origin:50% 100%}
@keyframes bob{0%,100%{transform:translateY(0) scale(1,1)}40%{transform:translateY(-14px) scale(.94,1.06)}
70%{transform:translateY(2px) scale(1.08,.92)}}
.trail{animation:trail 3s ease-in-out infinite}
@keyframes trail{0%,100%{opacity:.1}40%{opacity:.7}}
"""
    b = []
    s, w = pill(28, 26, "1ST PLACE · AIx ORIGIN 2026", p, p["c4"], 12, 24)
    b.append(s)
    b.append(text(28, 92, "Boo Float", "sans t b", 30))
    for i, line in enumerate(["An interactive motion toy: a floating character",
                              "answers physical input with 18 tuned motions —",
                              "float, stretch, comet rush, squish, ripple.",
                              "Greater Bay Area AI Hackathon, Shenzhen ·",
                              "teams from 30+ universities."]):
        b.append(text(28, 126 + i * 23, line, "sans m", 14.5))
    b.append(chips(28, 252, ["Three.js / WebGL", "custom shaders", "Web Serial", "MediaRecorder"], p, p["c4"], 360, 11.5))
    gx, gy = 480, 150
    for i, r in enumerate((44, 32, 22)):
        b.append(f'<circle cx="{gx - 30 - i*22}" cy="{gy + 40 + i*14}" r="{r/3}" fill="{p["c2"]}" class="trail" '
                 f'style="animation-delay:{i*0.2}s"/>')
    b.append(f'<g class="bob"><path d="M{gx-46} {gy+40} Q{gx-50} {gy-40} {gx} {gy-44} Q{gx+50} {gy-40} {gx+46} {gy+40} '
             f'Q{gx+30} {gy+30} {gx+16} {gy+42} Q{gx} {gy+30} {gx-16} {gy+42} Q{gx-30} {gy+30} {gx-46} {gy+40} Z" '
             f'fill="{p["c2"]}" fill-opacity=".22" stroke="{p["c2"]}" stroke-width="2.5"/>'
             f'<circle cx="{gx-15}" cy="{gy-6}" r="5" fill="{p["text"]}"/><circle cx="{gx+15}" cy="{gy-6}" r="5" '
             f'fill="{p["text"]}"/></g>')
    b.append(f'<ellipse cx="{gx}" cy="{gy+78}" rx="40" ry="6" fill="{p["muted"]}" opacity=".25"/>')
    title = ("Boo Float, 1st place at the AIx ORIGIN Summit 2026 Greater Bay Area AI Hackathon (Shenzhen; teams from "
             "30+ universities): an interactive motion toy where a floating character answers physical input with 18 "
             "tuned motions. Three.js and WebGL with custom shaders, driven live by a controller over Web Serial; "
             "in-browser capture with MediaRecorder.")
    return svg(W, H, title, "\n".join(b), p, css)


def card_hunter(p):
    W, H = 590, 330
    css = """
.grow{animation:grow 1.6s ease-out both;transform-box:fill-box;transform-origin:0 50%}
@keyframes grow{from{transform:scaleX(0)}}
"""
    b = [text(28, 58, "Internship Hunter", "sans t b", 30)]
    b.append(text(28, 88, "Global internship discovery & tracking", "sans m", 15))
    stats = [("822", "positions", p["c1"]), ("600+", "companies", p["c3"]), ("33", "countries", p["c4"])]
    for i, (n, lab, col) in enumerate(stats):
        x = 28 + i * 140
        b.append(text(x, 150, n, "sans b", 36, extra=f'fill="{col}"'))
        b.append(text(x, 174, lab, "mono m", 12.5))
    funnel = [("applied", 1.0, p["c1"]), ("interview", .62, p["c2"]), ("offer", .3, p["c3"])]
    for i, (lab, f, col) in enumerate(funnel):
        y = 206 + i * 26
        b.append(text(28, y + 14, lab, "mono m", 12))
        b.append(f'<rect x="110" y="{y}" width="{f*250:.0f}" height="18" rx="4" fill="{col}" fill-opacity=".75" '
                 f'class="grow" style="animation-delay:{i*0.25}s"/>')
    b.append(chips(28, 290, ["static JSON on Vercel", "zh / en", "CSV export"], p, p["c1"], 540, 11.5))
    b.append(f'<g transform="translate(470 120)" opacity=".9"><circle r="44" fill="none" stroke="{p["c1"]}" '
             f'stroke-width="2" stroke-dasharray="4 6"><animateTransform attributeName="transform" type="rotate" '
             f'from="0" to="360" dur="24s" repeatCount="indefinite"/></circle>'
             f'<circle r="26" fill="none" stroke="{p["c3"]}" stroke-width="2"/><circle r="8" fill="{p["c4"]}"/></g>')
    title = ("Internship Hunter: global internship discovery and tracking platform. 822 positions across 600+ companies "
             "in 33 countries; filter, save, track application stages (applied, interview, offer), Chinese and English "
             "UI, CSV export, served as static JSON on Vercel at zero running cost.")
    return svg(W, H, title, "\n".join(b), p, css)


# ---------------------------------------------------------------- timeline
def timeline(p):
    W, H = 1200, 370
    css = """
.draw{stroke-dasharray:2000;stroke-dashoffset:0;animation:draw 4s ease-out both}
@keyframes draw{from{stroke-dashoffset:2000}}
.fade{animation:fade .6s ease-out both}
@keyframes fade{from{opacity:0}}
"""
    x0, x1, t0, t1 = 70, 1140, 2023.6, 2027.6
    ybase, ytop = 270, 70

    def X(t):
        return x0 + (t - t0) / (t1 - t0) * (x1 - x0)

    def Y(t):  # a descending "loss" curve with a little noise
        u = (t - t0) / (t1 - t0)
        return ytop + 40 + (ybase - ytop - 80) * (1 - math.exp(-2.4 * u)) / (1 - math.exp(-2.4)) \
            + 5 * math.sin(u * 47) * (1 - u)

    b = [text(28, 36, "training run  ·  loss ↓ as epochs go by", "mono m", 13)]
    b.append(f'<line x1="{x0}" y1="{ybase}" x2="{x1}" y2="{ybase}" stroke="{p["border"]}" stroke-width="1.5"/>')
    for yr in (2024, 2025, 2026, 2027):
        b.append(f'<line x1="{X(yr):.1f}" y1="{ybase}" x2="{X(yr):.1f}" y2="{ybase+6}" stroke="{p["muted"]}"/>')
        b.append(text(X(yr), ybase + 24, str(yr), "mono m", 12.5, "middle"))
    now = 2026.96
    pts = [(X(t0 + i * (now - t0) / 160), Y(t0 + i * (now - t0) / 160)) for i in range(161)]
    d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    b.append(f'<path d="{d} L{pts[-1][0]:.1f} {ybase} L{x0} {ybase} Z" fill="{p["c1"]}" fill-opacity=".06"/>')
    b.append(f'<path d="{d}" fill="none" stroke="{p["c1"]}" stroke-width="2.5" class="draw"/>')
    fut = [(X(now + i * (t1 - now) / 30), Y(now + i * (t1 - now) / 30)) for i in range(31)]
    b.append(f'<path d="M' + " L".join(f"{x:.1f} {y:.1f}" for x, y in fut) + f'" fill="none" stroke="{p["muted"]}" '
             f'stroke-width="2" stroke-dasharray="4 5"/>')
    marks = [  # (time, label, sub, colour, label row: 0 = above curve, 1 = lower band)
        (2023.75, "epoch 0", "Technoinformatik @ HS Koblenz", p["c1"], 0),
        (2025.3, "ETH Beijing 2025", "team-matching platform MVP", p["c2"], 0),
        (2026.45, "agents in production", "n8n + LLM pipelines", p["c3"], 1),
        (2026.67, "AIx ORIGIN 2026", "1st place · Boo Float", p["c4"], 0),
        (2026.93, "gesture-lab", "7 hand-driven demos", p["c5"], 1),
        (2027.45, "graduation", "expected", p["muted"], 0),
    ]
    for i, (t, a, s, col, row) in enumerate(marks):
        cx, cy = X(t), Y(min(t, t1))
        ly = cy - 44 if row == 0 else ybase + 72
        if row == 0 and i >= 3:
            ly = cy - 70
        anchor = {0: "start", 2: "end", 4: "start", 5: "end"}.get(i, "middle")
        dash = ' stroke-dasharray="2 3"' if t > now else ""
        b.append(f'<g class="fade" style="animation-delay:{0.6 + i*0.55:.2f}s">'
                 f'<line x1="{cx:.1f}" y1="{cy:.1f}" x2="{cx:.1f}" y2="{(ly+8 if row == 0 else ly-30):.1f}" stroke="{col}" stroke-width="1"{dash} opacity=".6"/>'
                 f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="6" fill="{p["bg"]}" stroke="{col}" stroke-width="2.5"/>'
                 + text(cx, ly - 16, a, "sans t sb", 14, anchor)
                 + text(cx, ly, s, "mono m", 11.5, anchor) + '</g>')
    b.append(f'<circle cx="{X(now):.1f}" cy="{Y(now):.1f}" r="4" fill="{p["c1"]}">'
             f'<animate attributeName="r" values="4;9;4" dur="2s" repeatCount="indefinite"/>'
             f'<animate attributeName="opacity" values="1;.3;1" dur="2s" repeatCount="indefinite"/></circle>')
    title = ("Journey drawn as a training run with a falling loss curve. 2023: epoch 0, Technoinformatik at HS Koblenz. "
             "2025: ETH Beijing hackathon, team-matching platform MVP. Mid 2026: n8n and LLM agent pipelines in "
             "production. Autumn 2026: 1st place at AIx ORIGIN 2026 with Boo Float. Late 2026: gesture-lab with 7 "
             "hand-driven demos. 2027: graduation expected.")
    return svg(W, H, title, "\n".join(b), p, css)


# ---------------------------------------------------------------- footer
def footer(p):
    W, H = 1200, 90
    n, y = 24, 45
    xs = [40 + i * (W - 80) / (n - 1) for i in range(n)]
    ys = [y + 16 * math.sin(i * 0.55) for i in range(n)]
    d = "M" + " L".join(f"{x:.1f} {yy:.1f}" for x, yy in zip(xs, ys))
    cols = [p["c1"], p["c2"], p["c3"], p["c4"]]
    b = [f'<path d="{d}" fill="none" stroke="{p["border"]}" stroke-width="1.5"/>']
    for i, (x, yy) in enumerate(zip(xs, ys)):
        b.append(f'<circle cx="{x:.1f}" cy="{yy:.1f}" r="3.5" fill="{cols[i % 4]}" opacity=".35">'
                 f'<animate attributeName="opacity" values=".35;1;.35" dur="4s" begin="{i*4/n:.2f}s" '
                 f'repeatCount="indefinite"/></circle>')
    b.append(f'<circle r="5" fill="{p["c1"]}"><animateMotion dur="4s" repeatCount="indefinite" path="{d}"/></circle>')
    return svg(W, H, "Decorative divider: a row of nodes with a signal travelling along it.", "\n".join(b), p,
               frame=False)


BUILDERS = {
    "hero": hero, "typing": typing, "whoami": whoami, "focus": focus, "arch-agent": arch,
    "cards/gesture-lab": card_gesture, "cards/boo-float": card_boo, "cards/internship-hunter": card_hunter,
    "timeline": timeline, "footer": footer,
}


def main():
    for name, fn in BUILDERS.items():
        for mode, pal in PALETTES.items():
            path = os.path.join(ASSETS, f"{name}-{mode}.svg")
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write(fn(pal))
    print(f"wrote {len(BUILDERS) * 2} SVGs to {ASSETS}")


if __name__ == "__main__":
    main()
