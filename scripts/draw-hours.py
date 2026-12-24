#!/usr/bin/env python3
"""draw-hours.py: draws this home's placeholder mark and every banner from one figure, the open ring. Standard library only.

    python3 -I scripts/draw-hours.py mark OUT.svg [light|dark|auto]      the mark, square, on a clear ground
    python3 -I scripts/draw-hours.py tile OUT.svg                        the mark on a deep tile (a tab icon, a footer)
    python3 -I scripts/draw-hours.py banner OUT.svg TITLE SUBTITLE ALT [--lit N] [--light] [--kicker WORDS]

The figure: sixteen places round a circle, like the hours of a day. Twelve hold a stroke, one for each repository of the
home, short beside the opening and long at the back. Four, at the right, are left open. --lit N makes stroke N (1 to 12) the bright one: the repository a banner is for.
Rules: motion only inside @media (prefers-reduced-motion: no-preference), everything outside it finished; no script, no
filter, no outside request; system fonts. It is a placeholder: nothing in it is taken from any mark of Courtney Rose's.
"""
import math, sys
from html import escape

PRIMARY, DEEP, MID, TINT, ON, SOFT = "#a3218e", "#330a2c", "#6f1761", "#fcedf9", "#ee9fe0", "#f8d2f1"
PLACES = 16
OPEN = (14, 15, 0, 1)          # the places at the right that stay empty, two above the middle line and two below
# clockwise from the lower lip of the opening
DRAWN = [i for i in range(2, 14)]


def stroke(i, cx, cy, r0, r1):
    a = math.radians((i + .5) * 360 / PLACES)
    c, s = math.cos(a), math.sin(a)
    return f"M{cx + r0 * c:.2f} {cy + r0 * s:.2f}L{cx + r1 * c:.2f} {cy + r1 * s:.2f}"


def ring(cx, cy, r0, r1, w, colour, lit=0, bright="", dim="1"):
    out = []
    for n, i in enumerate(DRAWN, 1):
        on = n == lit
        far = r0 + (r1 - r0) * (.42 + .58 * math.sin(math.pi * (n - .5) / 12))   # short at the opening, long at the back
        out.append(f'<path class="h{n}" d="{stroke(i, cx, cy, r0, far + (r1 - r0) * .2 * on)}" stroke="{bright if on else colour}"'
                   + ("" if on or dim == "1" else f' stroke-opacity="{dim}"') + "/>")
    return f'<g fill="none" stroke-width="{w}" stroke-linecap="round">{"".join(out)}</g>'


TITLE = "The open ring: a placeholder mark for this home, to be replaced or refused"


def mark(mode="light"):
    colour = {"light": PRIMARY, "dark": ON}.get(mode, "currentColor")
    style = f"<style>svg{{color:{PRIMARY}}}@media (prefers-color-scheme: dark){{svg{{color:{ON}}}}}</style>" if mode == "auto" else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 120" width="120" height="120"><title>{TITLE}</title>{style}'
            + ring(64, 60, 25, 57, 6, colour) + "</svg>\n")


def tile():
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 120" width="120" height="120"><title>{TITLE}</title>'
            f'<rect width="120" height="120" rx="26" fill="{DEEP}"/>' + ring(66, 60, 21, 51, 6.5, ON) + "</svg>\n")


def banner(title, sub, alt, lit=0, light=False, kicker="Courtney-McClure"):
    g0, g1 = (TINT, "#ffffff") if light else (DEEP, "#12030f")
    ink, soft, line = (DEEP, MID, PRIMARY) if light else (TINT, SOFT, ON)
    size = 46 if len(title) <= 24 else 38 if len(title) <= 32 else 30
    cx, cy = 1010, 130
    T = 2.4
    plays = "".join(f".h{n}{{stroke-dasharray:60;animation:h{n} {T}s linear both}}" for n in range(1, 13))
    keys = "".join(f"@keyframes h{n}{{0%,{(n - 1) * 6.5:.1f}%{{stroke-dashoffset:60}}{(n - 1) * 6.5 + 24:.1f}%,to{{stroke-dashoffset:0}}}}"
                   for n in range(1, 13))
    words = sub.split("|")
    lines = "".join(f'<text x="64" y="{186 + 27 * k}" font-size="20" fill="{soft}">{escape(t)}</text>' for k, t in enumerate(words))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="260" viewBox="0 0 1200 260" role="img" aria-labelledby="t d">
<title id="t">{escape(title)}</title>
<desc id="d">{escape(alt)} With reduced motion, the finished picture shows at once.</desc>
<style>
text{{font-family:"Helvetica Neue",Helvetica,Arial,sans-serif}}
/* Motion only for readers who have not asked for less. Outside this block everything is in its finished state. */
@media (prefers-reduced-motion: no-preference) {{
{plays} .glow{{animation:glow 9s steps(54) infinite}}
}}
{keys}@keyframes glow{{0%,to{{opacity:.10}}50%{{opacity:.34}}}}
</style>
<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{g0}"/><stop offset="1" stop-color="{g1}"/></linearGradient>
<radialGradient id="k"><stop offset="0" stop-color="{line}"/><stop offset="1" stop-color="{line}" stop-opacity="0"/></radialGradient></defs>
<rect width="1200" height="260" fill="url(#g)"/>
<circle class="glow" cx="{cx + 74}" cy="{cy}" r="84" fill="url(#k)" opacity=".16"/>
{ring(cx, cy, 46, 108, 9, line, lit, ink, ".62" if lit else "1")}
<text x="64" y="84" font-size="16" fill="{line}">{escape(kicker)}</text>
<text x="62" y="{138}" font-size="{size}" font-weight="700" fill="{ink}">{escape(title)}</text>
{lines}
</svg>
'''


if __name__ == "__main__":
    a = sys.argv[1:]
    def opt(name, default=None):
        if name in a:
            i = a.index(name); v = a[i + 1]; del a[i:i + 2]; return v
        return default
    lit, kick = int(opt("--lit", 0)), opt("--kicker", "Courtney-McClure")
    light = "--light" in a
    a = [x for x in a if x != "--light"]
    if len(a) < 2 or a[0] not in ("mark", "tile", "banner"):
        sys.exit(__doc__)
    text = tile() if a[0] == "tile" else mark(*a[2:3]) if a[0] == "mark" else banner(*a[2:5], lit=lit, light=light, kicker=kick)
    open(a[1], "w", encoding="utf-8").write(text)
    print(a[1])
