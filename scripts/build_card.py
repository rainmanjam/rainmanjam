#!/usr/bin/env python3
"""Build the animated profile card from data/stats.json.

Text is converted to outlines so the card looks the same everywhere
(an SVG shown through <img> cannot load web fonts).

Usage: build_card.py STATS.json UNBOUNDED_900 UNBOUNDED_700 MONO_500 MONO_700 OUT.svg
Fonts: Unbounded and JetBrains Mono (both SIL Open Font License).
"""
import json
import sys
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

NAME, HANDLE = "Shannon Atkinson", "@rainmanjam"
# These two come from git-wrapped.com (2026) and cannot be computed from the API.
RANK, POWER_LEVEL = "Top 0.5%", "God Mode"

stats = json.load(open(sys.argv[1]))
paths = dict(zip(["black", "bold", "mono", "monob"], sys.argv[2:6]))
OUT = sys.argv[6]
FONTS = {}
for key, p in paths.items():
    f = TTFont(p)
    FONTS[key] = (f.getGlyphSet(), f.getBestCmap(), f["head"].unitsPerEm)

INK, PAPER, BG, MUTED = "#0b0b0b", "#f4f2ea", "#0b0b0b", "#8d8b84"
LIME, PINK, LILAC, ORANGE, BLUE = "#d4ff3f", "#ff4fb4", "#c9b3ff", "#ff6a1a", "#2f3bff"
HEAT = ["#16241a", "#1f5a2c", "#2c8a3d", "#3fbf52", "#5cf070"]
HEAT_PEAK = ["#27472f", "#3fbf52", "#5cf070", "#8dffa0", "#e0ffe5"]


def width(text, font, size, ls=0):
    gs, cmap, upm = FONTS[font]
    return sum(gs[cmap[ord(c)]].width * size / upm + ls for c in text) - ls


def T(text, x, y, size, font, fill, anchor="start", ls=0, maxw=None):
    text = "".join(c for c in text if ord(c) in FONTS[font][1])
    if maxw and width(text, font, size, ls) > maxw:
        size *= maxw / width(text, font, size, ls)
    gs, cmap, upm = FONTS[font]
    s = size / upm
    w = width(text, font, size, ls)
    cx = x - (w if anchor == "end" else w / 2 if anchor == "middle" else 0)
    d = []
    for c in text:
        g = gs[cmap[ord(c)]]
        pen = SVGPathPen(gs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
        g.draw(TransformPen(pen, (s, 0, 0, -s, cx, y)))
        d.append(pen.getCommands())
        cx += g.width * s + ls
    return f'<path fill="{fill}" d="{"".join(d)}"/>'


def rect(x, y, w, h, fill, rx=36, stroke=None):
    extra = f' stroke="{stroke}" stroke-width="3"' if stroke else ""
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"{extra}/>'


def G(delay, *parts, cls="t"):
    return f'<g class="{cls}" style="animation-delay:{delay:.2f}s">' + "".join(parts) + "</g>"


WAVES = "".join("@keyframes wave%d{0%%,24%%,100%%{fill:%s}12%%{fill:%s}}" % (n, HEAT[n], HEAT_PEAK[n]) for n in range(5))
weeks = stats.get("weeks") or []
months = stats.get("months") or []
langs = stats["languages"]
W, H = 1200, (1040 if weeks else 870)

CSS = """
.t{transform-box:fill-box;transform-origin:center;animation:pop .7s cubic-bezier(.2,.9,.2,1) both}
.bar{transform-box:fill-box;transform-origin:left;animation:grow 1.1s cubic-bezier(.2,.9,.2,1) both}
.m{transform-box:fill-box;transform-origin:bottom;animation:rise .7s cubic-bezier(.2,.9,.2,1) both}
.c{transform-box:fill-box;transform-origin:center;animation:cell .5s cubic-bezier(.2,.9,.2,1) both,wave0 5s ease-in-out infinite}
.l1{animation-name:cell,wave1}
.l2{animation-name:cell,wave2}
.l3{animation-name:cell,wave3}
.l4{animation-name:cell,wave4}
.star{transform-box:fill-box;transform-origin:center;animation:twinkle 3.2s ease-in-out infinite}
@keyframes pop{from{opacity:0;transform:translateY(22px) scale(.94)}to{opacity:1;transform:none}}
@keyframes grow{from{transform:scaleX(0)}to{transform:scaleX(1)}}
@keyframes rise{from{transform:scaleY(0)}to{transform:scaleY(1)}}
@keyframes twinkle{0%,100%{transform:scale(1) rotate(0)}50%{transform:scale(.72) rotate(45deg)}}
@keyframes cell{from{opacity:0;transform:scale(.2)}to{opacity:1;transform:none}}
{WAVES}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
""".replace("{WAVES}", WAVES)

label = (f"{NAME}, {HANDLE}. Past year on GitHub: {stats['contributions']:,} contributions, "
         f"longest streak {stats['streak']} days, {stats['stars']:,} stars. "
         f"Best month {stats['best_month']}, best day {stats['best_day']}. Languages: "
         + ", ".join(f"{n} {p}%" for n, p in langs) + ".")
o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{label}">',
     f"<style>{CSS}</style>", f'<rect width="{W}" height="{H}" rx="32" fill="{BG}"/>']

# header
px = 42 + width(HANDLE, "mono", 26) + 22
pw = width(RANK, "monob", 20) + 40
o.append(G(0, T(NAME, 40, 108, 58, "black", PAPER, maxw=800),
           T(HANDLE, 42, 158, 26, "mono", PAPER),
           rect(round(px), 130, round(pw), 40, PAPER, rx=20), T(RANK, px + 20, 157, 20, "monob", INK),
           T("Past year", 1160, 104, 40, "black", LIME, anchor="end"),
           T("ON GITHUB", 1160, 156, 20, "monob", MUTED, anchor="end", ls=3)))

# row 1
y = 200
parts = [rect(40, y, 440, 250, LIME), T("CONTRIBUTIONS", 74, y + 54, 20, "monob", INK, ls=3)]
if months:
    parts.append(T(f"{stats['contributions']:,}", 72, y + 148, 84, "black", INK, maxw=376))
    top = max(c for _, c in months) or 1
    bw = (372 - 6 * (len(months) - 1)) / len(months)
    for i, (name, count) in enumerate(months):
        h = max(6, 58 * count / top)
        fill = INK if count == top else "#93b52c"
        parts.append(f'<rect class="m" style="animation-delay:{0.5 + i * 0.05:.2f}s" x="{74 + i * (bw + 6):.1f}" '
                     f'y="{y + 222 - h:.1f}" width="{bw:.1f}" height="{h:.1f}" rx="5" fill="{fill}"/>')
else:
    parts.append(T(f"{stats['contributions']:,}", 72, y + 178, 92, "black", INK, maxw=380))
o.append(G(0.10, *parts))

o.append(G(0.18, rect(500, y, 320, 250, PINK), T("STREAK", 534, y + 54, 20, "monob", INK, ls=3),
           T(str(stats["streak"]), 530, y + 170, 104, "black", INK, maxw=260),
           T("days in a row", 534, y + 218, 22, "bold", INK)))

star = (f'<path class="star" fill="{PAPER}" d="M1104 {y+26}c4 22 10 28 32 32c-22 4-28 10-32 32'
        f'c-4-22-10-28-32-32c22-4 28-10 32-32z"/>')
o.append(G(0.26, rect(840, y, 320, 250, BLUE), T("STARS", 874, y + 54, 20, "monob", PAPER, ls=3), star,
           T(f"{stats['stars']:,}", 870, y + 190, 96, "black", PAPER, maxw=260)))

# row 2
y = 470
o.append(G(0.34, rect(40, y, 360, 160, LILAC), T("BEST MONTH", 74, y + 50, 20, "monob", INK, ls=3),
           T(stats["best_month"], 72, y + 124, 40, "black", INK, maxw=296)))
o.append(G(0.42, rect(420, y, 280, 160, ORANGE), T("BEST DAY", 454, y + 50, 20, "monob", INK, ls=3),
           T(stats["best_day"], 452, y + 128, 56, "black", INK)))
o.append(G(0.50, rect(720, y, 440, 160, "none", stroke=PAPER), T("POWER LEVEL", 754, y + 50, 20, "monob", PAPER, ls=3),
           T(POWER_LEVEL, 752, y + 124, 46, "black", PAPER, maxw=376)))

# languages
y = 690
colors = [LIME, PINK, LILAC, ORANGE, BLUE]
total = sum(p for _, p in langs) or 1
parts = [T("LANGUAGES", 42, y, 20, "monob", PAPER, ls=3),
         T(langs[0][0], 1160, y + 2, 30, "black", PAPER, anchor="end", maxw=400),
         f'<clipPath id="bar"><rect x="40" y="{y+20}" width="1120" height="30" rx="15"/></clipPath>',
         '<g clip-path="url(#bar)"><g class="bar" style="animation-delay:.7s">']
x = 40.0
for (name, pct), col in zip(langs, colors):
    w = 1120 * pct / total
    parts.append(f'<rect x="{x:.1f}" y="{y+20}" width="{w + 0.5:.1f}" height="30" fill="{col}"/>')
    x += w
parts.append("</g></g>")
x = 42.0
for (name, pct), col in zip(langs, colors):
    text = f"{name} {pct}%"
    parts.append(f'<rect x="{x:.1f}" y="{y+72}" width="18" height="18" rx="5" fill="{col}"/>')
    parts.append(T(text, x + 28, y + 89, 21, "mono", PAPER))
    x += 28 + width(text, "mono", 21) + 34
o.append(G(0.58, *parts))

# contribution grid: cells pop in along the diagonal, then a bright wave sweeps left to right forever
if weeks:
    y = 820
    step = 1120 / len(weeks)
    cell = step - 4
    for i, week in enumerate(weeks):
        for j, level in enumerate(week):
            o.append(f'<rect class="c l{level}" style="animation-delay:{0.9 + (i + j) * 0.02:.2f}s,{2.6 + i * 0.06 + j * 0.04:.2f}s" '
                     f'x="{40 + i * step:.1f}" y="{y + j * step:.1f}" width="{cell:.1f}" height="{cell:.1f}" '
                     f'rx="4" fill="{HEAT[level]}"/>')

# footer
o.append(T("updated daily from the GitHub API", 42, H - 34, 16, "mono", MUTED))
o.append(T("rank + power level: git-wrapped.com", 1160, H - 34, 16, "mono", MUTED, anchor="end"))
o.append("</svg>")
open(OUT, "w").write("\n".join(o) + "\n")
