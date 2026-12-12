#!/usr/bin/env python3
"""
BlueZeroDay // asset forge
Generates every animated SVG used by the profile README into ./assets.

    python3 scripts/generate_assets.py

Pure standard library. All animation is CSS / SMIL inside the SVG, so it
plays when GitHub renders the image (no JavaScript involved).
"""
import math
import random
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parent.parent / "assets"
OUT.mkdir(exist_ok=True)

GREEN = "#00ff41"
GREEN_2 = "#39ff14"
DIM = "#0b3d12"
MINT = "#9ad9a4"
BG = "#030603"
FONT = "'JetBrains Mono','Fira Code','Cascadia Code',Consolas,'Courier New',monospace"

random.seed(0xB1E0)  # deterministic output => clean git diffs


def write(name, svg):
    (OUT / name).write_text(svg.strip() + "\n", encoding="utf-8")
    print(f"[+] assets/{name:<22} {len(svg) / 1024:6.1f} KiB")


# ---------------------------------------------------------------- header
def header():
    W, H = 1200, 360
    glyphs = "ｱｲｳｴｵｶｷｸｹｺｻｼｽｾｿﾀﾁﾂﾃﾄﾅﾆﾇﾈﾊﾋﾌﾍﾎﾏﾐﾑﾒﾓﾔﾕﾖﾗﾘﾙﾚﾛﾜ0123456789ABCDEF<>/\\$#*+="
    col_w, rows = 20, 22
    cols = []
    for i in range(W // col_w + 1):
        x = i * col_w + 4
        dur = random.uniform(4.5, 11)
        delay = -random.uniform(0, dur)
        chars = "".join(
            f'<tspan x="{x}" dy="18">{escape(random.choice(glyphs))}</tspan>' for _ in range(rows)
        )
        # the "tail" gradient fades the stream out; the head glyph is bright
        cols.append(
            f'<text class="rain" fill="url(#tail)" style="animation-duration:{dur:.2f}s;animation-delay:{delay:.2f}s">'
            f'{chars}<tspan x="{x}" dy="18" fill="#d7ffd9">{escape(random.choice(glyphs))}</tspan></text>'
        )

    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="BlueZeroDay">
<defs>
  <linearGradient id="tail" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="{GREEN}" stop-opacity=".02"/>
    <stop offset=".6" stop-color="{GREEN}" stop-opacity=".3"/>
    <stop offset="1" stop-color="{GREEN}" stop-opacity=".9"/>
  </linearGradient>
  <radialGradient id="vig" cx="50%" cy="50%" r="70%">
    <stop offset="0%" stop-color="{BG}" stop-opacity=".92"/>
    <stop offset="55%" stop-color="{BG}" stop-opacity=".55"/>
    <stop offset="100%" stop-color="#000" stop-opacity=".95"/>
  </radialGradient>
  <pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse">
    <rect width="4" height="2" fill="#000" opacity=".35"/>
  </pattern>
  <linearGradient id="bar" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="{GREEN}" stop-opacity="0"/>
    <stop offset=".5" stop-color="{GREEN}" stop-opacity=".12"/>
    <stop offset="1" stop-color="{GREEN}" stop-opacity="0"/>
  </linearGradient>
  <filter id="glow" x="-20%" y="-50%" width="140%" height="200%">
    <feGaussianBlur stdDeviation="6" result="b"/>
    <feMerge><feMergeNode in="b"/><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
  <clipPath id="frame"><rect width="{W}" height="{H}" rx="14"/></clipPath>
  <clipPath id="sub"><rect x="0" y="0" width="0" height="{H}">
    <animate attributeName="width" values="0;{W};{W};0" keyTimes="0;.45;.9;1" dur="9s" repeatCount="indefinite" calcMode="spline" keySplines=".4 0 .2 1;0 0 1 1;.4 0 .2 1"/>
  </rect></clipPath>
</defs>
<style>
  text {{ font-family: {FONT}; }}
  .rain {{ font-size: 16px; animation-name: fall; animation-timing-function: linear; animation-iteration-count: infinite; }}
  @keyframes fall {{ from {{ transform: translateY(-470px); }} to {{ transform: translateY({H + 10}px); }} }}
  .title {{ font-size: 92px; font-weight: 800; letter-spacing: 10px; }}
  .g1 {{ animation: g1 3.2s infinite steps(1); }}
  .g2 {{ animation: g2 3.2s infinite steps(1); }}
  .main {{ animation: jit 3.2s infinite steps(1); }}
  @keyframes g1 {{ 0%,88%,100% {{ transform: translate(0,0); opacity:0; }} 89% {{ transform: translate(-7px,2px); opacity:.85; }} 92% {{ transform: translate(5px,-3px); opacity:.85; }} 95% {{ transform: translate(-3px,0); opacity:.6; }} }}
  @keyframes g2 {{ 0%,88%,100% {{ transform: translate(0,0); opacity:0; }} 89% {{ transform: translate(7px,-2px); opacity:.85; }} 92% {{ transform: translate(-5px,3px); opacity:.85; }} 95% {{ transform: translate(3px,1px); opacity:.6; }} }}
  @keyframes jit {{ 0%,88%,100% {{ transform: translate(0,0); }} 90% {{ transform: translate(2px,0) skewX(-6deg); }} 93% {{ transform: translate(-2px,0); }} }}
  .sweep {{ animation: sweep 6s linear infinite; }}
  @keyframes sweep {{ from {{ transform: translateY(-120px); }} to {{ transform: translateY({H}px); }} }}
  .blink {{ animation: blink 1s steps(1) infinite; }}
  @keyframes blink {{ 50% {{ opacity: 0; }} }}
  .pulse {{ animation: pulse 2s ease-in-out infinite; }}
  @keyframes pulse {{ 50% {{ opacity: .25; }} }}
  .hud {{ font-size: 12px; fill: {GREEN}; letter-spacing: 2px; }}
</style>
<g clip-path="url(#frame)">
  <rect width="{W}" height="{H}" fill="{BG}"/>
  <g>{''.join(cols)}</g>
  <rect width="{W}" height="{H}" fill="url(#vig)"/>

  <!-- glitch title -->
  <g text-anchor="middle">
    <text class="title g1" x="{W/2}" y="190" fill="#00e5ff">BLUEZERODAY</text>
    <text class="title g2" x="{W/2}" y="190" fill="#ff0055">BLUEZERODAY</text>
    <text class="title main" x="{W/2}" y="190" fill="{GREEN}" filter="url(#glow)">BLUEZERODAY</text>
  </g>

  <!-- typed subtitle -->
  <g clip-path="url(#sub)">
    <text x="{W/2}" y="245" text-anchor="middle" font-size="19" fill="{GREEN_2}" letter-spacing="3">&gt; THE QUIETEST PERSON IN THE ROOM IS ALREADY INSIDE<tspan class="blink">_</tspan></text>
  </g>
  <text x="{W/2}" y="285" text-anchor="middle" font-size="13" fill="{GREEN}" fill-opacity=".55" letter-spacing="6">OFFENSIVE SECURITY  ·  WEB PENTESTING  ·  REVERSE ENGINEERING  ·  OSINT</text>

  <!-- HUD corners -->
  <g stroke="{GREEN}" stroke-width="2" fill="none" opacity=".8">
    <path d="M24 64V24h40"/><path d="M{W-24} 64V24h-40"/>
    <path d="M24 {H-64}v40h40"/><path d="M{W-24} {H-64}v40h-40"/>
  </g>
  <text class="hud" x="80" y="36">SYS://BLUEZERODAY</text>
  <text class="hud" x="{W-80}" y="36" text-anchor="end"><tspan class="pulse">●</tspan> LINK ESTABLISHED</text>
  <text class="hud" x="80" y="{H-26}" fill-opacity=".6">KERNEL v3.0 // UPTIME ∞</text>
  <text class="hud" x="{W-80}" y="{H-26}" text-anchor="end" fill-opacity=".6">0xB1E0DAY // ENC AES-256</text>

  <!-- CRT -->
  <rect class="sweep" width="{W}" height="120" fill="url(#bar)"/>
  <rect width="{W}" height="{H}" fill="url(#scan)"/>
</g>
<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="14" fill="none" stroke="{GREEN}" stroke-opacity=".35"/>
</svg>
"""
    write("header.svg", svg)


# --------------------------------------------------------------- terminal
def terminal():
    W = 920
    lh = 24
    top = 70
    P = "root@bluezeroday:~#"
    # (kind, text)  kind: cmd = typed command, out = printed output
    script = [
        ("cmd", "whoami"),
        ("out", "bluezeroday  ::  offensive security engineer"),
        ("cmd", "cat operator.conf"),
        ("out", "focus   = web pentesting · reverse engineering · osint"),
        ("out", "arena   = bug bounty · CTF · red team labs"),
        ("out", "doctrine= scope first. exploit second. report always."),
        ("cmd", "nmap -sV --script vuln lab.internal"),
        ("ok", "22/tcp   open  ssh     OpenSSH 9.6"),
        ("ok", "80/tcp   open  http    nginx 1.25.3"),
        ("warn", "8443/tcp open  https   [!] CVE candidate — dig deeper"),
        ("cmd", "./exploit.py --poc --target lab.internal"),
        ("ok", "[+] foothold acquired → report drafted → disclosure sent"),
        ("cmd", "status"),
        ("bar", "[██████████████████████] ONLINE // WATCHING // UNSEEN"),
    ]
    H = top + lh * (len(script) + 1) + 30

    total = 0.0
    timeline = []
    for kind, text in script:
        if kind == "cmd":
            total += 0.6
            typing = 0.045 * len(text) + 0.2
            timeline.append((kind, text, total, typing))
            total += typing
        else:
            total += 0.22
            timeline.append((kind, text, total, 0))
    total += 0.5
    timeline.append(("cursor", "", total, 0))
    T = total + 4.5  # hold the full screen, then loop
    pct = lambda t: f"{100 * t / T:.3f}%"

    css, body = [], []
    char_w = 8.4  # monospace advance at 14px
    for i, (kind, text, start, typing) in enumerate(timeline):
        y = top + i * lh
        css.append(
            f"@keyframes s{i}{{0%,{pct(start)}{{opacity:0}}{pct(start + .01)},96%{{opacity:1}}100%{{opacity:0}}}}"
            f".s{i}{{animation:s{i} {T:.2f}s linear infinite}}"
        )
        if kind == "cmd":
            px = 24 + len(P) * char_w + char_w
            tw = len(text) * char_w + 12
            body.append(
                f'<g class="s{i}"><text x="24" y="{y}"><tspan fill="#ff3b6b">root</tspan>'
                f'<tspan fill="#8b949e">@</tspan><tspan fill="{GREEN}">bluezeroday</tspan>'
                f'<tspan fill="#8b949e">:</tspan><tspan fill="#58a6ff">~</tspan><tspan fill="#c9d1d9"># </tspan></text>'
                f'<text x="{px:.1f}" y="{y}" fill="#f0f6fc">{escape(text)}</text>'
                f'<rect class="t{i}" x="{px - 2:.1f}" y="{y - 16}" width="{tw:.1f}" height="22" fill="{BG}"/></g>'
            )
            css.append(
                f"@keyframes t{i}{{0%,{pct(start)}{{transform:translateX(0)}}{pct(start + typing)},100%{{transform:translateX({tw:.1f}px)}}}}"
                f".t{i}{{animation:t{i} {T:.2f}s steps({max(len(text), 1)}) infinite}}"
            )
        elif kind == "cursor":
            body.append(
                f'<g class="s{i}"><text x="24" y="{y}"><tspan fill="#ff3b6b">root</tspan>'
                f'<tspan fill="#8b949e">@</tspan><tspan fill="{GREEN}">bluezeroday</tspan>'
                f'<tspan fill="#8b949e">:</tspan><tspan fill="#58a6ff">~</tspan><tspan fill="#c9d1d9"># </tspan>'
                f'<tspan class="blink" fill="{GREEN}">█</tspan></text></g>'
            )
        else:
            color = {"out": "#9ad9a4", "ok": GREEN, "warn": "#ffb000", "bar": GREEN}[kind]
            weight = ' font-weight="700"' if kind == "bar" else ""
            body.append(f'<text class="s{i}" x="24" y="{y}" fill="{color}"{weight}>{escape(text)}</text>')

    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="terminal session">
<defs>
  <pattern id="scan" width="3" height="3" patternUnits="userSpaceOnUse"><rect width="3" height="1" fill="#000" opacity=".25"/></pattern>
  <linearGradient id="chrome" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#161b16"/><stop offset="1" stop-color="#0c100c"/></linearGradient>
</defs>
<style>
  text {{ font-family: {FONT}; font-size: 14px; white-space: pre; }}
  .blink {{ animation: blink 1s steps(1) infinite; }}
  @keyframes blink {{ 50% {{ opacity: 0; }} }}
  {''.join(css)}
</style>
<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="12" fill="{BG}" stroke="{GREEN}" stroke-opacity=".45"/>
<path d="M1 13a12 12 0 0 1 12-12h{W-26}a12 12 0 0 1 12 12v27H1z" fill="url(#chrome)"/>
<circle cx="24" cy="21" r="6" fill="#ff5f57"/><circle cx="44" cy="21" r="6" fill="#febc2e"/><circle cx="64" cy="21" r="6" fill="#28c840"/>
<text x="{W/2}" y="26" text-anchor="middle" fill="#8b949e" font-size="12">root@bluezeroday: ~ — zsh — {W // 10}×{len(script) + 1}</text>
<line x1="1" y1="40" x2="{W-1}" y2="40" stroke="{GREEN}" stroke-opacity=".25"/>
{''.join(body)}
<rect x="1" y="41" width="{W-2}" height="{H-42}" fill="url(#scan)"/>
</svg>
"""
    write("terminal.svg", svg)


# ------------------------------------------------------------------ radar
def radar():
    S, SW = 520, 640
    cx, cy = SW / 2, S / 2
    R = 165
    skills = [
        ("WEB PENTEST", 94), ("OSINT / RECON", 90), ("PYTHON", 87),
        ("BASH", 80), ("REVERSING", 70), ("CTF / PWN", 75), ("CRYPTO", 55),
    ]
    n = len(skills)

    def pt(i, r):
        a = -math.pi / 2 + 2 * math.pi * i / n
        return cx + r * math.cos(a), cy + r * math.sin(a)

    rings = "".join(
        f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in (pt(i, R * k / 4) for i in range(n)))}" '
        f'fill="none" stroke="{GREEN}" stroke-opacity="{.12 + .06 * k:.2f}"/>'
        for k in range(1, 5)
    )
    axes = "".join(
        f'<line x1="{cx}" y1="{cy}" x2="{pt(i, R)[0]:.1f}" y2="{pt(i, R)[1]:.1f}" stroke="{GREEN}" stroke-opacity=".2"/>'
        for i in range(n)
    )
    data = " ".join(f"{x:.1f},{y:.1f}" for x, y in (pt(i, R * v / 100) for i, (_, v) in enumerate(skills)))
    zero = " ".join(f"{cx},{cy}" for _ in range(n))
    dots, labels = [], []
    for i, (name, v) in enumerate(skills):
        x, y = pt(i, R * v / 100)
        dots.append(
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="{GREEN}" class="dot" style="animation-delay:{i * .25:.2f}s"/>'
        )
        lx, ly = pt(i, R + 36)
        anchor = "middle" if abs(lx - cx) < 10 else ("start" if lx > cx else "end")
        labels.append(
            f'<text x="{lx:.1f}" y="{ly:.1f}" text-anchor="{anchor}" class="lbl">{name}'
            f'<tspan x="{lx:.1f}" dy="15" class="val">{v}%</tspan></text>'
        )

    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{SW}" height="{S}" viewBox="0 0 {SW} {S}" role="img" aria-label="skill radar">
<defs>
  <radialGradient id="bg" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#062a0c"/><stop offset="1" stop-color="{BG}"/></radialGradient>
  <linearGradient id="beam" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{GREEN}" stop-opacity="0"/><stop offset="1" stop-color="{GREEN}" stop-opacity=".45"/></linearGradient>
  <filter id="glow"><feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
</defs>
<style>
  text {{ font-family: {FONT}; }}
  .lbl {{ font-size: 12px; fill: {GREEN}; letter-spacing: 1.5px; font-weight: 700; }}
  .val {{ font-size: 11px; fill: #9ad9a4; font-weight: 400; }}
  .dot {{ animation: ping 2s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }}
  @keyframes ping {{ 50% {{ transform: scale(1.8); opacity: .4; }} }}
</style>
<rect x="1" y="1" width="{SW-2}" height="{S-2}" rx="16" fill="url(#bg)" stroke="{GREEN}" stroke-opacity=".35"/>
{rings}{axes}
<g>
  <path d="M{cx} {cy} L{cx + R} {cy} A{R} {R} 0 0 0 {cx + R * math.cos(-0.5):.1f} {cy + R * math.sin(-0.5):.1f} Z" fill="url(#beam)" opacity=".7"/>
  <animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" dur="4s" repeatCount="indefinite"/>
</g>
<polygon points="{zero}" fill="{GREEN}" fill-opacity=".18" stroke="{GREEN}" stroke-width="2" filter="url(#glow)">
  <animate attributeName="points" values="{zero};{data};{data}" keyTimes="0;.25;1" dur="8s" repeatCount="indefinite" calcMode="spline" keySplines=".2 .8 .2 1;0 0 1 1"/>
</polygon>
{''.join(dots)}
{''.join(labels)}
<text x="20" y="28" font-size="11" fill="{GREEN}" fill-opacity=".6" letter-spacing="2">// THREAT SURFACE ANALYSIS</text>
<text x="{SW-20}" y="{S-16}" font-size="11" fill="{GREEN}" fill-opacity=".6" letter-spacing="2" text-anchor="end">SCAN ●</text>
</svg>
"""
    write("radar.svg", svg)


# ---------------------------------------------------------------- chapters
CHAPTERS = [
    ("0x01", "THE BOOT", "identity verified"),
    ("0x02", "THE DOCTRINE", "rules of engagement"),
    ("0x03", "THE ARSENAL", "capabilities loaded"),
    ("0x04", "THE LAB", "active operations"),
    ("0x05", "THE FOOTPRINT", "telemetry stream"),
    ("0x06", "THE SIGNAL", "open channel"),
]


def chapters():
    W, H = 1000, 90
    for idx, (hexid, title, tag) in enumerate(CHAPTERS, 1):
        svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{hexid} {title}">
<defs>
  <linearGradient id="ln" x1="0" x2="1"><stop offset="0" stop-color="{GREEN}" stop-opacity="0"/><stop offset=".5" stop-color="{GREEN}"/><stop offset="1" stop-color="{GREEN}" stop-opacity="0"/></linearGradient>
  <filter id="glow"><feGaussianBlur stdDeviation="4" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
</defs>
<style>
  text {{ font-family: {FONT}; }}
  .run {{ animation: run 3.5s linear infinite; }}
  @keyframes run {{ from {{ transform: translateX(-300px); }} to {{ transform: translateX({W}px); }} }}
  .blink {{ animation: blink 1.1s steps(1) infinite; }}
  @keyframes blink {{ 50% {{ opacity: 0; }} }}
</style>
<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="10" fill="{BG}" stroke="{GREEN}" stroke-opacity=".3"/>
<rect x="1" y="1" width="6" height="{H-2}" fill="{GREEN}"/>
<text x="34" y="54" font-size="15" fill="{GREEN}" fill-opacity=".55" letter-spacing="2">[ {hexid} ]</text>
<text x="140" y="57" font-size="30" font-weight="800" fill="{GREEN}" letter-spacing="7" filter="url(#glow)">{title}</text>
<text x="{W-30}" y="54" text-anchor="end" font-size="12" fill="#9ad9a4" letter-spacing="3"><tspan class="blink" fill="{GREEN}">■ </tspan>{tag.upper()}</text>
<rect x="0" y="{H-4}" width="{W}" height="1" fill="{GREEN}" opacity=".15"/>
<rect class="run" x="0" y="{H-5}" width="300" height="3" fill="url(#ln)"/>
</svg>
"""
        write(f"chapter-{idx}.svg", svg)


# ---------------------------------------------------------------- divider
def divider():
    W, H = 1000, 24
    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="divider">
<defs><linearGradient id="g" x1="0" x2="1"><stop offset="0" stop-color="{GREEN}" stop-opacity="0"/><stop offset=".5" stop-color="{GREEN}"/><stop offset="1" stop-color="{GREEN}" stop-opacity="0"/></linearGradient></defs>
<style>.r{{animation:r 2.8s ease-in-out infinite alternate}}@keyframes r{{from{{transform:translateX(-200px)}}to{{transform:translateX({W - 200}px)}}}}</style>
<line x1="0" y1="12" x2="{W}" y2="12" stroke="{GREEN}" stroke-opacity=".18" stroke-dasharray="2 6"/>
<rect class="r" x="0" y="11" width="400" height="2" fill="url(#g)"/>
<circle cx="{W/2}" cy="12" r="3" fill="{GREEN}"><animate attributeName="r" values="2;5;2" dur="1.6s" repeatCount="indefinite"/></circle>
</svg>
"""
    write("divider.svg", svg)


# ----------------------------------------------------------------- footer
def footer():
    W, H = 1200, 170
    # heartbeat / EKG path, two periods so we can slide seamlessly
    seg = "l60 0 l10 -8 l10 8 l20 0 l8 -50 l10 90 l10 -55 l7 15 l25 0 l15 -10 l15 10 l70 0"
    seg_w = 260
    reps = W // seg_w + 3
    path = f"M0 70 " + " ".join([seg] * reps)
    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="end of transmission">
<defs>
  <linearGradient id="fade" x1="0" x2="1"><stop offset="0" stop-color="{BG}"/><stop offset=".15" stop-color="{BG}" stop-opacity="0"/><stop offset=".85" stop-color="{BG}" stop-opacity="0"/><stop offset="1" stop-color="{BG}"/></linearGradient>
  <filter id="glow"><feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  <clipPath id="c"><rect width="{W}" height="{H}" rx="14"/></clipPath>
</defs>
<style>
  text {{ font-family: {FONT}; }}
  .ekg {{ animation: slide 3s linear infinite; }}
  @keyframes slide {{ from {{ transform: translateX(0); }} to {{ transform: translateX(-{seg_w}px); }} }}
  .blink {{ animation: blink 1s steps(1) infinite; }}
  @keyframes blink {{ 50% {{ opacity: 0; }} }}
</style>
<g clip-path="url(#c)">
  <rect width="{W}" height="{H}" fill="{BG}"/>
  <path class="ekg" d="{path}" fill="none" stroke="{GREEN}" stroke-width="2.5" filter="url(#glow)"/>
  <rect width="{W}" height="{H}" fill="url(#fade)"/>
  <text x="{W/2}" y="135" text-anchor="middle" font-size="16" fill="{GREEN}" letter-spacing="8">END OF TRANSMISSION<tspan class="blink"> _</tspan></text>
  <text x="{W/2}" y="156" text-anchor="middle" font-size="11" fill="{GREEN}" fill-opacity=".45" letter-spacing="4">CONNECTION CLOSED · NO TRACES LEFT · exit 0</text>
</g>
<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="14" fill="none" stroke="{GREEN}" stroke-opacity=".3"/>
</svg>
"""
    write("footer.svg", svg)


# ------------------------------------------------------------ brand icons
import json

ICONS = json.loads((Path(__file__).with_name("icons.json")).read_text())["icons"]


def logo(name, x, y, s, fill=GREEN):
    # simple-icons paths live in a 24x24 box
    return f'<path d="{ICONS[name]}" transform="translate({x},{y}) scale({s / 24})" fill="{fill}"/>'


def stack():
    rows = [
        [("python", "Python"), ("gnubash", "Bash"), ("c", "C"), ("linux", "Linux"),
         ("kalilinux", "Kali"), ("archlinux", "Arch"), ("docker", "Docker"), ("git", "Git")],
        [("burpsuite", "Burp Suite"), ("metasploit", "Metasploit"), ("wireshark", "Wireshark"),
         ("hackthebox", "HackTheBox"), ("tryhackme", "TryHackMe"), ("owasp", "OWASP"),
         ("github", "GitHub"), ("vim", "Vim")],
    ]
    W, tw, th, gap = 1000, 112, 96, 10
    H = 64 + len(rows) * (th + gap) + 14
    n = len(rows[0])
    x0 = (W - (n * tw + (n - 1) * gap)) / 2
    tiles, k = [], 0
    for r, row in enumerate(rows):
        for c, (ic, label) in enumerate(row):
            x, y = x0 + c * (tw + gap), 62 + r * (th + gap)
            tiles.append(
                f'<g class="tile" style="animation-delay:{k * .09:.2f}s,{k * .25:.2f}s">'
                f'<rect x="{x:.1f}" y="{y}" width="{tw}" height="{th}" rx="10" fill="#061409" stroke="{GREEN}" stroke-opacity=".25"/>'
                f'{logo(ic, x + tw / 2 - 17, y + 16, 34)}'
                f'<text x="{x + tw / 2:.1f}" y="{y + th - 16}" text-anchor="middle" font-size="12" fill="{MINT}">{label}</text></g>'
            )
            k += 1
    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="tech stack">
<style>
  text {{ font-family: {FONT}; }}
  .tile {{ animation: in .6s cubic-bezier(.2,.8,.2,1) both, lit 4s ease-in-out infinite; }}
  @keyframes in {{ from {{ opacity: 0; transform: translateY(10px); }} }}
  @keyframes lit {{ 0%,100% {{ opacity: 1; }} 8% {{ opacity: .55; }} 16% {{ opacity: 1; }} }}
</style>
<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="12" fill="{BG}" stroke="{GREEN}" stroke-opacity=".35"/>
<text x="26" y="36" font-size="13" letter-spacing="3" font-weight="700" fill="{GREEN}">▌ LOADOUT</text>
<text x="{W-26}" y="36" font-size="11" letter-spacing="2" fill="#4a7a52" text-anchor="end">{sum(map(len, rows))} modules armed</text>
{''.join(tiles)}
</svg>
"""
    write("stack.svg", svg)


def buttons():
    items = [
        ("btn-email", "gmail", "ENCRYPTED MAIL"),
        ("btn-telegram", "telegram", "TELEGRAM"),
        ("btn-github", "github", "GITHUB"),
    ]
    for fname, ic, label in items:
        W, H = 30 + 24 + 12 + len(label) * 10.2 + 26, 50
        svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{W:.0f}" height="{H}" viewBox="0 0 {W:.0f} {H}" role="img" aria-label="{label}">
<defs><linearGradient id="b" x1="0" x2="1"><stop offset="0" stop-color="{GREEN}" stop-opacity="0"/><stop offset=".5" stop-color="{GREEN}" stop-opacity=".5"/><stop offset="1" stop-color="{GREEN}" stop-opacity="0"/></linearGradient>
<clipPath id="c"><rect width="{W:.0f}" height="{H}" rx="8"/></clipPath></defs>
<style>text {{ font-family: {FONT}; }} .sh {{ animation: sh 3.5s ease-in-out infinite; }} @keyframes sh {{ from {{ transform: translateX(-120px); }} to {{ transform: translateX({W + 40:.0f}px); }} }}</style>
<g clip-path="url(#c)">
<rect width="{W:.0f}" height="{H}" fill="{BG}"/>
<rect class="sh" x="0" y="0" width="80" height="{H}" fill="url(#b)" opacity=".35"/>
</g>
<rect x=".75" y=".75" width="{W - 1.5:.0f}" height="{H - 1.5}" rx="8" fill="none" stroke="{GREEN}" stroke-opacity=".6" stroke-width="1.5"/>
{logo(ic, 22, 13, 24)}
<text x="58" y="31" font-size="15" font-weight="700" letter-spacing="2" fill="{GREEN}">{label}</text>
</svg>
"""
        write(f"{fname}.svg", svg)


def badges():
    for fname, key, val, pulse in [("badge-channel", "SECURE CHANNEL", "OPEN", False),
                                   ("badge-status", "STATUS", "HUNTING", True)]:
        kw, vw = len(key) * 8.4 + 44, len(val) * 8.4 + 28
        W, H = kw + vw, 32
        dot = (f'<circle cx="16" cy="16" r="4" fill="{GREEN}"><animate attributeName="opacity" values="1;.2;1" dur="1.4s" repeatCount="indefinite"/></circle>'
               if pulse else f'<circle cx="16" cy="16" r="4" fill="none" stroke="{GREEN}" stroke-width="1.5"/>')
        svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{W:.0f}" height="{H}" viewBox="0 0 {W:.0f} {H}" role="img" aria-label="{key}: {val}">
<style>text {{ font-family: {FONT}; font-size: 12px; font-weight: 700; letter-spacing: 1.5px; }}</style>
<rect width="{W:.0f}" height="{H}" rx="6" fill="{BG}" stroke="{GREEN}" stroke-opacity=".5"/>
<path d="M{kw:.1f} 0H{W - 6:.1f}a6 6 0 0 1 6 6v20a6 6 0 0 1-6 6H{kw:.1f}z" fill="{GREEN}"/>
{dot}
<text x="30" y="20.5" fill="{GREEN}">{key}</text>
<text x="{kw + vw / 2:.1f}" y="20.5" fill="{BG}" text-anchor="middle">{val}</text>
</svg>
"""
        write(f"{fname}.svg", svg)


if __name__ == "__main__":
    print("BlueZeroDay // forging assets")
    stack()
    buttons()
    badges()
    header()
    terminal()
    radar()
    chapters()
    divider()
    footer()
    print("[✓] done")
