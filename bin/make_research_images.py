#!/usr/bin/env python3
"""Draw the four research-pillar illustrations on the home page as SVGs.

    python3 bin/make_research_images.py

Writes assets/img/research/{internals,steering,trust,open-llms}.svg. The pillar
titles and paper lists live in _data/research.yml.
"""

import math
import pathlib
import random

OUT = pathlib.Path(__file__).resolve().parent.parent / "assets" / "img" / "research"
W, H = 480, 360
INK, MID, LIGHT, PALE, PERI, GOLD = "#4f6580", "#7f95b0", "#b9c7d8", "#dde5ee", "#8d97c8", "#c99a45"
GOLDL = "#ecd3a3"

def svg(body):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
<defs>
<filter id="paper" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="3"/><feColorMatrix values="0 0 0 0 0.45  0 0 0 0 0.47  0 0 0 0 0.5  0 0 0 0.05 0"/><feComposite in2="SourceGraphic" operator="in"/></filter>
<radialGradient id="glow"><stop offset="0" stop-color="#f6e7d6"/><stop offset="1" stop-color="#f6e7d6" stop-opacity="0"/></radialGradient>
<marker id="ah" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse"><path d="M0,1 L9,5 L0,9 z" fill="{INK}"/></marker>
<marker id="ahg" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="4" markerHeight="4" orient="auto-start-reverse"><path d="M0,1 L9,5 L0,9 z" fill="{GOLD}"/></marker>
</defs>
<rect width="{W}" height="{H}" fill="#f3f3f0"/><rect width="{W}" height="{H}" fill="#fff" filter="url(#paper)"/>
{body}
</svg>'''

def contours(cx, cy, n, r0, dr, wob, seed, stroke=MID, sw=0.6, op=0.5, sx=1.0):
    rnd = random.Random(seed); out = []; ph = [rnd.uniform(0, 6.28) for _ in range(3)]
    for k in range(n):
        r = r0 + k * dr; pts = []
        for i in range(73):
            t = i / 72 * 2 * math.pi
            rr = r * (1 + wob * (0.5 * math.sin(3 * t + ph[0]) + 0.3 * math.sin(5 * t + ph[1]) + 0.2 * math.sin(2 * t + ph[2])))
            pts.append(f"{cx + sx * rr * math.cos(t):.1f},{cy + rr * math.sin(t):.1f}")
        out.append(f'<polygon points="{" ".join(pts)}" fill="none" stroke="{stroke}" stroke-width="{sw}" opacity="{op}"/>')
    return "\n".join(out)

def bar(x, y, w, h, fill, op=0.85):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{h/2.6:.1f}" fill="{fill}" fill-opacity="{op}" stroke="{INK}" stroke-width="0.8"/>'

def tok(x, y, s, fill=INK, op=1):
    return f'<rect x="{x-s/2}" y="{y-s/2}" width="{s}" height="{s}" rx="2.5" fill="{fill}" fill-opacity="{op}"/>'

def plus(x, y, r, fill=PALE, stroke=INK):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="0.8"/><path d="M{x-r*.5},{y} h{r} M{x},{y-r*.5} v{r}" stroke="{stroke}" stroke-width="0.9"/>'

def transformer(x0, x1, ytop, ybot, ntok, nblocks, steer=False, out_gold=False, tok_s=14):
    """Vertical transformer: input tokens at bottom, LM head + output tokens at top."""
    xs = [x0 + 22 + (x1 - x0 - 44) * i / (ntok - 1) for i in range(ntok)]
    b = ""
    y_in, y_emb, y_head, y_out = ybot - tok_s / 2, ybot - tok_s - 22, ytop + tok_s + 18, ytop + tok_s / 2
    for x in xs:  # residual streams
        b += f'<line x1="{x}" y1="{y_in}" x2="{x}" y2="{y_out}" stroke="{INK}" stroke-width="0.9" opacity="0.7"/>'
    b += bar(x0, y_emb, x1 - x0, 11, PERI)
    span = (y_emb - 14) - (y_head + 22)
    bh = span / nblocks
    plus_ys = []
    for k in range(nblocks):
        yb = y_emb - 14 - (k + 1) * bh
        b += f'<rect x="{x0-8}" y="{yb+3}" width="{x1-x0+16}" height="{bh-6}" rx="8" fill="{GOLDL}" fill-opacity="0.28" stroke="{MID}" stroke-width="0.8"/>'
        b += bar(x0, yb + bh * 0.62, x1 - x0, 9, LIGHT)   # attention
        b += bar(x0, yb + bh * 0.22, x1 - x0, 9, MID, 0.7)  # ffn
        plus_ys.append(yb + bh * 0.5)
    b += bar(x0, y_head, x1 - x0, 11, PERI)
    for x in xs:
        b += tok(x, y_in, tok_s)
        b += tok(x, y_out, tok_s, GOLD if out_gold else INK)
    return b, xs, plus_ys, (y_emb, y_head)


# ---------- Shared: a clean language-model tower (used by internals and trust) ----------
def tower(sc=1.0, ox=0, oy=0, neurons=False):
    T = lambda x, y: (ox + x * sc, oy + y * sc)
    s = ""
    x0, x1, n = 150, 330, 6
    top, bot = 78, 282
    xa, ya = T(x0 - 12, top - 10)
    s += f'<rect x="{xa:.1f}" y="{ya:.1f}" width="{(x1-x0+24)*sc:.1f}" height="{(bot-top+20)*sc:.1f}" rx="{16*sc:.1f}" fill="{PERI}" fill-opacity="0.10" stroke="{MID}" stroke-width="{0.9*sc:.2f}"/>'
    gap = (bot - top) / n
    for i in range(n):
        y = bot - (i + 1) * gap + gap * 0.18
        xa, ya = T(x0, y)
        s += f'<rect x="{xa:.1f}" y="{ya:.1f}" width="{(x1-x0)*sc:.1f}" height="{gap*0.64*sc:.1f}" rx="{6*sc:.1f}" fill="{[PALE, LIGHT][i % 2]}" stroke="{INK}" stroke-width="{0.8*sc:.2f}"/>'
        if neurons:
            for j in range(9):
                cx, cy = T(x0 + 14 + j * (x1 - x0 - 28) / 8, y + gap * 0.32)
                lit = (i, j) in {(2, 5), (3, 7), (4, 5)}
                s += f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{4.2*sc:.1f}" fill="{GOLD if lit else "#fff"}" stroke="{INK}" stroke-width="{0.6*sc:.2f}"/>'
    if neurons:  # a gold feature path across layers
        pts = [(2, 5), (3, 7), (4, 5)]
        coords = [T(x0 + 14 + j * (x1 - x0 - 28) / 8, bot - (i + 1) * gap + gap * 0.18 + gap * 0.32) for i, j in pts]
        d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in coords)
        s = s + f'<path d="{d}" fill="none" stroke="{GOLD}" stroke-width="{1.6*sc:.2f}" stroke-linecap="round"/>'
        for (x, y), (i, j) in zip(coords, pts):
            s += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{4.6*sc:.1f}" fill="{GOLD}" stroke="{INK}" stroke-width="{0.6*sc:.2f}"/>'
    # tokens in (bottom) and next-token out (top)
    for k in range(5):
        xa, ya = T(x0 + 12 + k * (x1 - x0 - 24) / 4 - 8, bot + 22)
        s += f'<rect x="{xa:.1f}" y="{ya:.1f}" width="{16*sc:.1f}" height="{16*sc:.1f}" rx="{3*sc:.1f}" fill="{INK}"/>'
        a, b_ = T(x0 + 12 + k * (x1 - x0 - 24) / 4, bot + 21); c, d = T(x0 + 12 + k * (x1 - x0 - 24) / 4, bot + 11)
        s += f'<line x1="{a:.1f}" y1="{b_:.1f}" x2="{c:.1f}" y2="{d:.1f}" stroke="{INK}" stroke-width="{0.9*sc:.2f}"/>'
    xa, ya = T((x0 + x1) / 2 - 9, top - 46)
    s += f'<rect x="{xa:.1f}" y="{ya:.1f}" width="{18*sc:.1f}" height="{18*sc:.1f}" rx="{3*sc:.1f}" fill="{GOLD}"/>'
    a, b_ = T((x0 + x1) / 2, top - 11); c, d = T((x0 + x1) / 2, top - 26)
    s += f'<line x1="{a:.1f}" y1="{b_:.1f}" x2="{c:.1f}" y2="{d:.1f}" stroke="{INK}" stroke-width="{0.9*sc:.2f}"/>'
    return s


imgs = {}

# ---------- Understanding internals: a lens over the language model ----------
b = contours(240, 180, 12, 150, 9, 0.04, 71, op=0.22, sx=1.4)
b += tower()
lx, ly, lr, z = 282, 166, 76, 1.6
b += f'<clipPath id="lens2"><circle cx="{lx}" cy="{ly}" r="{lr}"/></clipPath>'
b += f'<g clip-path="url(#lens2)"><circle cx="{lx}" cy="{ly}" r="{lr}" fill="#f8f6f1"/><circle cx="{lx}" cy="{ly}" r="{lr}" fill="url(#glow)"/>{tower(z, lx - z*lx, ly - z*ly, neurons=True)}</g>'
b += f'<circle cx="{lx}" cy="{ly}" r="{lr}" fill="none" stroke="{INK}" stroke-width="2.4"/><circle cx="{lx}" cy="{ly}" r="{lr+5}" fill="none" stroke="{MID}" stroke-width="1" opacity="0.6"/>'
b += f'<path d="M{lx+55},{ly+55} L{lx+100},{ly+104}" stroke="{INK}" stroke-width="10" stroke-linecap="round"/>'
imgs["internals"] = svg(b)


# ---------- Trust from internals: reliability diagram; internals-based confidence closes the gap to y = x ----------
b = tower(0.55, -62, 86, neurons=True)
tapx, tapy = 330 * 0.55 - 62, (282 - 34 * 4 + 17) * 0.55 + 86
b += f'<circle cx="{tapx:.1f}" cy="{tapy:.1f}" r="3.5" fill="{GOLD}"/>'
b += f'<path d="M{tapx:.1f},{tapy:.1f} C{tapx+40:.1f},{tapy:.1f} {tapx+30:.1f},{tapy-60:.1f} 192,{tapy-60:.1f}" fill="none" stroke="{GOLD}" stroke-width="1.8" stroke-dasharray="2 5" stroke-linecap="round"/>'
ox, oy, aw, ah = 192, 312, 262, 262
b += f'<rect x="{ox}" y="{oy-ah}" width="{aw}" height="{ah}" rx="4" fill="#fff" fill-opacity="0.6"/>'
for k in range(1, 5):
    b += f'<line x1="{ox}" y1="{oy-ah*k/5:.1f}" x2="{ox+aw}" y2="{oy-ah*k/5:.1f}" stroke="{LIGHT}" stroke-width="0.6"/>'
nb = 10; bw = aw / nb
base = [0.04, 0.10, 0.17, 0.22, 0.30, 0.36, 0.45, 0.50, 0.61, 0.72]   # overconfident baseline accuracy per bin
ours = [0.06, 0.16, 0.24, 0.36, 0.44, 0.56, 0.63, 0.76, 0.84, 0.93]   # internals-based estimator, near y = x
for i in range(nb):
    x = ox + i * bw + 2.5
    b += f'<rect x="{x:.1f}" y="{oy-ah*base[i]:.1f}" width="{bw-5:.1f}" height="{ah*base[i]:.1f}" fill="{LIGHT}" stroke="{INK}" stroke-width="0.7"/>'
    b += f'<rect x="{x:.1f}" y="{oy-ah*ours[i]:.1f}" width="{bw-5:.1f}" height="{ah*(ours[i]-base[i]):.1f}" fill="{GOLDL}" stroke="{GOLD}" stroke-width="0.9"/>'
b += f'<line x1="{ox}" y1="{oy}" x2="{ox+aw}" y2="{oy-ah}" stroke="{INK}" stroke-width="1.4" stroke-dasharray="5 4"/>'
b += f'<path d="M{ox},{oy-ah} V{oy} H{ox+aw}" fill="none" stroke="{INK}" stroke-width="1.2"/>'
for k in range(6):
    b += f'<line x1="{ox+aw*k/5:.1f}" y1="{oy}" x2="{ox+aw*k/5:.1f}" y2="{oy+4}" stroke="{INK}" stroke-width="0.8"/><line x1="{ox-4}" y1="{oy-ah*k/5:.1f}" x2="{ox}" y2="{oy-ah*k/5:.1f}" stroke="{INK}" stroke-width="0.8"/>'
imgs["trust"] = svg(b)

# ---------- Steering & control: a difference-of-means vector in activation space ----------
b = contours(240, 180, 14, 30, 13, 0.08, 51, op=0.3, sx=1.6)
rnd = random.Random(5)
def cloud(cx, cy, n, sd, fill):
    s = ""
    for _ in range(n):
        s += f'<circle cx="{cx+rnd.gauss(0,sd):.1f}" cy="{cy+rnd.gauss(0,sd*0.8):.1f}" r="3.6" fill="{fill}" fill-opacity="0.85" stroke="{INK}" stroke-width="0.5"/>'
    return s
b += f'<ellipse cx="135" cy="225" rx="62" ry="46" fill="{LIGHT}" fill-opacity="0.45"/>' + cloud(135, 225, 26, 24, MID)
b += f'<ellipse cx="345" cy="115" rx="62" ry="46" fill="{PERI}" fill-opacity="0.3"/>' + cloud(345, 115, 26, 24, PERI)
b += f'<line x1="135" y1="225" x2="334" y2="121" stroke="{GOLD}" stroke-width="3.2" stroke-linecap="round" marker-end="url(#ahg)"/>'
b += f'<circle cx="135" cy="225" r="5" fill="{GOLD}"/>'
# a new hidden state h pushed along the same vector
b += f'<circle cx="190" cy="300" r="5.5" fill="{INK}"/><circle cx="330" cy="227" r="5.5" fill="{GOLD}" stroke="{INK}" stroke-width="0.8"/>'
b += f'<line x1="196" y1="297" x2="320" y2="232" stroke="{GOLD}" stroke-width="2" stroke-dasharray="4 4" marker-end="url(#ahg)"/>'
imgs["steering"] = svg(b)

# ---------- Open LLM initiatives: an open model at the center of a community ----------
cx, cy = 240, 190
b = contours(cx, cy, 10, 120, 9, 0.04, 61, op=0.25, sx=1.5)
rnd = random.Random(9); ring = []
for i in range(18):
    a = i / 18 * 2 * math.pi + math.radians(10)
    r = 140 + rnd.uniform(-6, 6)
    ring.append((cx + r * 1.32 * math.cos(a), cy + r * 0.86 * math.sin(a)))
for i, (x, y) in enumerate(ring):
    b += f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{cx}" y2="{cy}" stroke="{LIGHT}" stroke-width="0.8"/>'
    x2, y2 = ring[(i + 1) % len(ring)]
    b += f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{LIGHT}" stroke-width="0.6"/>'
for i, (x, y) in enumerate(ring):  # contributors: head + shoulders
    f = [MID, PERI, LIGHT][i % 3]
    b += f'<circle cx="{x:.1f}" cy="{y-5:.1f}" r="5" fill="{f}" stroke="{INK}" stroke-width="0.6"/><path d="M{x-8:.1f},{y+9:.1f} a8,7 0 0 1 16,0 z" fill="{f}" stroke="{INK}" stroke-width="0.6"/>'
# open artifacts orbiting: data, code, weights
def doc(x, y):
    s = f'<rect x="{x-16}" y="{y-20}" width="32" height="40" rx="3" fill="{PALE}" stroke="{INK}" stroke-width="0.8"/>'
    return s + "".join(f'<line x1="{x-10}" y1="{y-11+k*7}" x2="{x+10-(k%2)*6}" y2="{y-11+k*7}" stroke="{INK}" stroke-width="0.7" opacity="0.6"/>' for k in range(4))
b += doc(160, 142)
b += f'<rect x="300" y="125" width="40" height="34" rx="4" fill="{PALE}" stroke="{INK}" stroke-width="0.8"/><path d="M314,135 l-7,7 l7,7 M326,135 l7,7 l-7,7" stroke="{INK}" stroke-width="1.4" fill="none" stroke-linecap="round"/>'
for r in range(3):
    for c in range(3):
        b += f'<rect x="{224+c*11}" y="{254+r*11}" width="9" height="9" rx="1.5" fill="{[LIGHT,MID,PERI][(r*3+c)%3]}" stroke="{INK}" stroke-width="0.4"/>'
# central open model: layered slabs + open padlock
b += f'<circle cx="{cx}" cy="{cy-20}" r="62" fill="url(#glow)"/>'
for i in range(4):
    y = cy + 34 - i * 17
    b += f'<path d="M{cx-52},{y} L{cx},{y+22} L{cx+52},{y} L{cx},{y-22} Z" fill="{[MID, LIGHT, PALE, PERI][i]}" fill-opacity="0.9" stroke="{INK}" stroke-width="0.9"/>'
b += f'<rect x="{cx-15}" y="{cy-62}" width="30" height="24" rx="4" fill="{GOLD}" stroke="{INK}" stroke-width="0.8"/>'
b += f'<path d="M{cx-9},{cy-62} v-10 a9,9 0 0 1 18,0 v-2" fill="none" stroke="{GOLD}" stroke-width="3.2" stroke-linecap="round" transform="rotate(-28 {cx+9} {cy-70})"/>'
b += f'<circle cx="{cx}" cy="{cy-50}" r="3" fill="{INK}"/>'
imgs["open-llms"] = svg(b)

OUT.mkdir(parents=True, exist_ok=True)
for name, content in imgs.items():
    (OUT / f"{name}.svg").write_text(content)
print(f"Wrote {len(imgs)} images to {OUT}")
