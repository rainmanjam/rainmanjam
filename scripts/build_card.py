#!/usr/bin/env python3
"""Build assets/wrapped-2026.svg.

Text is converted to outlines so the card looks the same everywhere
(an SVG shown through <img> cannot load web fonts).

Usage: build_card.py UNBOUNDED_900 UNBOUNDED_700 MONO_500 MONO_700 OUT.svg
Fonts: Unbounded and JetBrains Mono (both SIL Open Font License).
"""
import sys
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

paths = dict(zip(["black", "bold", "mono", "monob"], sys.argv[1:5]))
OUT = sys.argv[5]
FONTS = {}
for key, p in paths.items():
    f = TTFont(p)
    FONTS[key] = (f, f.getGlyphSet(), f.getBestCmap(), f["head"].unitsPerEm)

INK, PAPER, BG = "#0b0b0b", "#f4f2ea", "#0b0b0b"
LIME, PINK, LILAC, ORANGE, BLUE = "#d4ff3f", "#ff4fb4", "#c9b3ff", "#ff6a1a", "#2f3bff"


def width(text, font, size, ls=0):
    f, gs, cmap, upm = FONTS[font]
    return sum(gs[cmap[ord(c)]].width * size / upm + ls for c in text) - ls


def T(text, x, y, size, font, fill, anchor="start", ls=0, maxw=None):
    if maxw and width(text, font, size, ls) > maxw:
        size *= maxw / width(text, font, size, ls)
    f, gs, cmap, upm = FONTS[font]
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


def tile(x, y, w, h, fill, stroke=None):
    extra = f' stroke="{stroke}" stroke-width="3"' if stroke else ""
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="36" fill="{fill}"{extra}/>'


W, H = 1200, 870
o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
     'aria-label="Shannon Atkinson, @rainmanjam. 2026 on GitHub: 11,537 commits, 81-day streak, 489 stars. '
     'Best month September, best day Monday. Languages: Go 45%, Python 35%, TypeScript 14%, Shell 3%, HTML 3%.">',
     f'<rect width="{W}" height="{H}" rx="32" fill="{BG}"/>']

# header
o.append(T("Shannon Atkinson", 40, 108, 58, "black", PAPER, maxw=800))
o.append(T("@rainmanjam", 42, 158, 26, "mono", PAPER))
px = 42 + width("@rainmanjam", "mono", 26) + 22
pw = width("Top 0.5%", "monob", 20) + 40
o.append(f'<rect x="{px:.0f}" y="130" width="{pw:.0f}" height="40" rx="20" fill="{PAPER}"/>')
o.append(T("Top 0.5%", px + 20, 157, 20, "monob", INK))
o.append(T("My 2026", 1160, 104, 40, "black", LIME, anchor="end"))
o.append(T("ON GITHUB", 1160, 156, 20, "monob", "#8d8b84", anchor="end", ls=3))

# row 1
y = 200
o.append(tile(40, y, 440, 250, LIME))
o.append(T("COMMITS", 74, y + 54, 20, "monob", INK, ls=3))
o.append(T("11,537", 72, y + 178, 92, "black", INK, maxw=380))
o.append(T("this year", 74, y + 218, 22, "bold", INK))

o.append(tile(500, y, 320, 250, PINK))
o.append(T("STREAK", 534, y + 54, 20, "monob", INK, ls=3))
o.append(T("81", 530, y + 170, 104, "black", INK))
o.append(T("days in a row", 534, y + 218, 22, "bold", INK))

o.append(tile(840, y, 320, 250, BLUE))
o.append(T("STARS", 874, y + 54, 20, "monob", PAPER, ls=3))
o.append(f'<path fill="{PAPER}" d="M1104 {y+26}c4 22 10 28 32 32c-22 4-28 10-32 32c-4-22-10-28-32-32c22-4 28-10 32-32z"/>')
o.append(T("489", 870, y + 190, 96, "black", PAPER, maxw=260))

# row 2
y = 470
o.append(tile(40, y, 360, 160, LILAC))
o.append(T("BEST MONTH", 74, y + 50, 20, "monob", INK, ls=3))
o.append(T("September", 72, y + 124, 40, "black", INK, maxw=296))

o.append(tile(420, y, 280, 160, ORANGE))
o.append(T("BEST DAY", 454, y + 50, 20, "monob", INK, ls=3))
o.append(T("Mon", 452, y + 128, 56, "black", INK))

o.append(tile(720, y, 440, 160, "none", stroke=PAPER))
o.append(T("POWER LEVEL", 754, y + 50, 20, "monob", PAPER, ls=3))
o.append(T("God Mode", 752, y + 124, 46, "black", PAPER, maxw=376))

# languages
y = 690
langs = [("Go", 45, LIME), ("Python", 35, PINK), ("TypeScript", 14, LILAC), ("Shell", 3, ORANGE), ("HTML", 3, BLUE)]
o.append(T("LANGUAGES", 42, y, 20, "monob", PAPER, ls=3))
o.append(T("Go", 1160, y + 2, 30, "black", PAPER, anchor="end"))
o.append(f'<clipPath id="bar"><rect x="40" y="{y+20}" width="1120" height="30" rx="15"/></clipPath><g clip-path="url(#bar)">')
x = 40.0
for name, pct, col in langs:
    w = 1120 * pct / 100
    o.append(f'<rect x="{x:.1f}" y="{y+20}" width="{w:.1f}" height="30" fill="{col}"/>')
    x += w
o.append("</g>")
x = 42.0
for name, pct, col in langs:
    label = f"{name} {pct}%"
    o.append(f'<rect x="{x:.1f}" y="{y+72}" width="18" height="18" rx="5" fill="{col}"/>')
    o.append(T(label, x + 28, y + 89, 21, "mono", PAPER))
    x += 28 + width(label, "mono", 21) + 34

# footer
o.append(T("stats: git-wrapped.com", 42, H - 34, 16, "mono", "#8d8b84"))
o.append(T("WRAPPED 2026", 1160, H - 34, 16, "monob", "#8d8b84", anchor="end", ls=3))
o.append("</svg>")
open(OUT, "w").write("\n".join(o) + "\n")
