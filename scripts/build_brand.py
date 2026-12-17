#!/usr/bin/env python3
"""Generate the Ladybug Beta brand kit into static/brand/.

    pip install fonttools            # dev-only dependency
    python scripts/build_brand.py [--fonts DIR]

Needs two variable fonts in DIR (default ./fonts): SpaceGrotesk[wght].ttf saved as sg.ttf
and JetBrainsMono[wght].ttf saved as jb.ttf (both OFL, from github.com/google/fonts).
All text is converted to outlines, so the SVGs render the same everywhere.
PNG exports are done afterwards with `npx sharp-cli` (see the bottom of this file).
"""
import argparse
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

OUT = Path(__file__).resolve().parent.parent / "static" / "brand"

# ---- palette -------------------------------------------------------------
EMBER_HI, EMBER, EMBER_LO = "#FF7A5C", "#F23B2A", "#A81F16"
AMBER = "#FFB547"
INK, INK_SOFT = "#14100D", "#2A211B"
PAPER = "#FAF6EF"


def load(path: Path, wght: int) -> TTFont:
    return instantiateVariableFont(TTFont(path), {"wght": wght})


def text_path(font: TTFont, text: str, size: float, x: float, y: float, tracking: float = 0.0):
    """Outline `text` at baseline (x, y). Returns (path data, advance width)."""
    gs, cmap, upm = font.getGlyphSet(), font.getBestCmap(), font["head"].unitsPerEm
    k, cx, parts = size / upm, x, []
    for ch in text:
        name = cmap[ord(ch)]
        pen = SVGPathPen(gs)
        gs[name].draw(TransformPen(pen, (k, 0, 0, -k, cx, y)))
        parts.append(pen.getCommands())
        cx += gs[name].width * k + tracking
    return " ".join(p for p in parts if p), cx - x - tracking


# ---- the bug -------------------------------------------------------------
def bug(uid: str, ink: str = INK, head: str = INK, eye: str = PAPER, spot: str = INK) -> str:
    """64x64 ladybug: two-tone ember shell with a split, gloss, four spots, head, eyes, antennae."""
    return f'''<defs>
<linearGradient id="sh{uid}" x1="18%" y1="8%" x2="82%" y2="96%"><stop offset="0" stop-color="{EMBER_HI}"/><stop offset=".5" stop-color="{EMBER}"/><stop offset="1" stop-color="{EMBER_LO}"/></linearGradient>
<clipPath id="cl{uid}"><path d="M32 17C20 17 9.5 26 9.5 38.6 9.5 51 19.6 60 32 60S54.5 51 54.5 38.6C54.5 26 44 17 32 17Z"/></clipPath>
</defs>
<path d="M24.2 14.4C21.6 8.6 17.4 6.4 12.4 7.4M39.8 14.4C42.4 8.6 46.6 6.4 51.6 7.4" fill="none" stroke="{ink}" stroke-width="2.8" stroke-linecap="round"/>
<circle cx="12" cy="7.6" r="2.3" fill="{ink}"/><circle cx="52" cy="7.6" r="2.3" fill="{ink}"/>
<path d="M32 17C20 17 9.5 26 9.5 38.6 9.5 51 19.6 60 32 60S54.5 51 54.5 38.6C54.5 26 44 17 32 17Z" fill="url(#sh{uid})"/>
<g clip-path="url(#cl{uid})">
<path d="M32 19V62" stroke="{spot}" stroke-width="3" stroke-linecap="round"/>
<g fill="{spot}"><circle cx="20.6" cy="36" r="5"/><circle cx="23" cy="50" r="3.6"/><circle cx="43.4" cy="35" r="4.2"/><circle cx="41.2" cy="49.4" r="4.4"/></g>
<path d="M13.5 41C12 32 16.6 25 23.4 22.4" fill="none" stroke="#fff" stroke-opacity=".34" stroke-width="2.6" stroke-linecap="round"/>
</g>
<path d="M17.4 25.4C17.4 15.6 24 11 32 11s14.6 4.6 14.6 14.4C42.6 23 37.6 22 32 22S21.6 23 17.4 25.4Z" fill="{head}"/>
<circle cx="25.8" cy="17.2" r="2" fill="{eye}"/><circle cx="38.2" cy="17.2" r="2" fill="{eye}"/>'''


def symbol_inner() -> str:
    """Same bug, themeable through CSS custom properties (used inline in index.html)."""
    v = lambda n, d: f"var(--{n},{d})"  # noqa: E731
    svg = bug("S", "@ANT", "@HEAD", "@EYE", "@SPOT")
    for tok, name, dflt in (("@ANT", "mark-ant", INK), ("@HEAD", "mark-head", INK), ("@EYE", "mark-eye", PAPER), ("@SPOT", "mark-ink", INK)):
        for attr, css in (("stroke", "stroke"), ("fill", "fill")):
            svg = svg.replace(f'{attr}="{tok}"', f'style="{css}:{v(name, dflt)}"')
    return svg


def tile(size: int, uid: str, radius: float = 0.225) -> str:
    """App-icon: dark ember tile with the bug and a soft glow."""
    s = size / 64
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 64 64" role="img" aria-label="Ladybug Beta"><defs>
<linearGradient id="bg{uid}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#2B1F19"/><stop offset="1" stop-color="#0E0B09"/></linearGradient>
<radialGradient id="gl{uid}" cx="50%" cy="58%" r="50%"><stop offset="0" stop-color="{EMBER}" stop-opacity=".42"/><stop offset="1" stop-color="{EMBER}" stop-opacity="0"/></radialGradient></defs>
<rect width="64" height="64" rx="{64 * radius:.1f}" fill="url(#bg{uid})"/><rect width="64" height="64" rx="{64 * radius:.1f}" fill="url(#gl{uid})"/>
<g transform="translate(5.76 6.4) scale(.82)">{bug(uid, "#F4EDE2", "#F4EDE2", "#14100D", INK)}</g>
<circle cx="53" cy="11" r="3.4" fill="{AMBER}"/></svg>'''


def beta_pill(mono: TTFont, x: float, y: float, h: float, dark: bool) -> tuple[str, float]:
    """Gradient BETA pill, text outlined. (x, y) = top-left corner."""
    size = h * 0.5
    d, w = text_path(mono, "BETA", size, 0, 0, tracking=size * 0.16)
    pad = h * 0.42
    width = w + pad * 2
    ty = y + h / 2 + size * 0.36
    svg = (f'<rect x="{x:.1f}" y="{y:.1f}" width="{width:.1f}" height="{h:.1f}" rx="{h / 2:.1f}" fill="url(#pill)"/>'
           f'<path transform="translate({x + pad:.1f} {ty:.1f})" d="{d}" fill="{INK}"/>')
    return svg, width


def wordmark_svg(sg: TTFont, jb: TTFont, dark: bool) -> str:
    fg = PAPER if dark else INK
    d, tw = text_path(sg, "ladybug", 40, 0, 0, tracking=-1.2)
    pill, pw = beta_pill(jb, 0, 0, 19, dark)
    ox = 72
    width = ox + tw + 4 + pw + 6
    mark_ink = ("#F4EDE2", "#F4EDE2", INK, INK) if dark else (INK, INK, PAPER, INK)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width:.0f}" height="64" viewBox="0 0 {width:.1f} 64" role="img" aria-label="Ladybug Beta"><defs>
<linearGradient id="pill" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{AMBER}"/><stop offset="1" stop-color="{EMBER_HI}"/></linearGradient></defs>
<g transform="translate(2 0)">{bug("L" + ("d" if dark else "l"), *mark_ink)}</g>
<path transform="translate({ox} 47)" d="{d}" fill="{fg}"/>
<g transform="translate({ox + tw + 4:.1f} 14)">{pill}</g></svg>'''


def og_svg(sg: TTFont, sgm: TTFont, jb: TTFont) -> str:
    h1, _ = text_path(sg, "One key.", 118, 0, 0, tracking=-4)
    h2, _ = text_path(sg, "Every tool.", 118, 0, 0, tracking=-4)
    sub, _ = text_path(sgm, "Media, music, images, AI, scraping and business tools.", 31, 0, 0)
    sub2, _ = text_path(sgm, "170+ endpoints behind one API key.", 31, 0, 0)
    word, ww = text_path(sg, "ladybug", 60, 0, 0, tracking=-1.8)
    pill, pw = beta_pill(jb, 0, 0, 30, True)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630" viewBox="0 0 1200 630" role="img" aria-label="Ladybug Beta"><defs>
<linearGradient id="pill" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{AMBER}"/><stop offset="1" stop-color="{EMBER_HI}"/></linearGradient>
<linearGradient id="bgo" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#1D1511"/><stop offset="1" stop-color="#0B0908"/></linearGradient>
<radialGradient id="glo" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="{EMBER}" stop-opacity=".55"/><stop offset="1" stop-color="{EMBER}" stop-opacity="0"/></radialGradient>
<pattern id="grid" width="48" height="48" patternUnits="userSpaceOnUse"><path d="M48 0H0V48" fill="none" stroke="#fff" stroke-opacity=".045"/></pattern></defs>
<rect width="1200" height="630" fill="url(#bgo)"/><rect width="1200" height="630" fill="url(#grid)"/>
<circle cx="930" cy="330" r="360" fill="url(#glo)"/>
<g transform="translate(700 70) scale(7.2)">{bug("O", "#F4EDE2", "#F4EDE2", "#14100D", INK)}</g>
<g transform="translate(84 112)"><g transform="scale(1.05)">{bug("P", "#F4EDE2", "#F4EDE2", "#14100D", INK)}</g>
<path transform="translate(84 48)" d="{word}" fill="{PAPER}"/><g transform="translate({84 + ww + 18:.1f} 14)">{pill}</g></g>
<path transform="translate(80 360)" d="{h1}" fill="{PAPER}"/>
<path transform="translate(80 486)" d="{h2}" fill="{EMBER_HI}"/>
<path transform="translate(84 548)" d="{sub2}" fill="#B9AB99"/>
</svg>'''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fonts", default="fonts")
    a = ap.parse_args()
    fd = Path(a.fonts)
    sg, sgm, jb = load(fd / "sg.ttf", 600), load(fd / "sg.ttf", 500), load(fd / "jb.ttf", 700)

    def w(name: str, text: str):
        (OUT / name).write_text(text + "\n")

    inner = bug("M")
    w("mark.svg", f'<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64" role="img" aria-label="Ladybug">{inner}</svg>')
    w("icon.svg", tile(512, "i"))
    w("favicon.svg", tile(64, "f", 0.28))
    w("logo.svg", wordmark_svg(sg, jb, dark=False))
    w("logo-dark.svg", wordmark_svg(sg, jb, dark=True))
    w("og.svg", og_svg(sg, sgm, jb))
    # symbol for index.html (printed, pasted by hand once)
    (Path(a.fonts) / "_symbol.txt").write_text(symbol_inner())
    print("brand svgs written to", OUT)


if __name__ == "__main__":
    main()

# PNG exports (run from the repo root after the SVGs are built):
#   npx sharp-cli -i static/brand/logo.svg -o static/brand/logo-1200.png resize 1200
#   npx sharp-cli -i static/brand/logo-dark.svg -o static/brand/logo-dark-1200.png resize 1200
#   npx sharp-cli -i static/brand/mark.svg -o static/brand/mark-512.png resize 512
#   npx sharp-cli -i static/brand/icon.svg -o static/brand/icon-512.png resize 512
#   npx sharp-cli -i static/brand/icon.svg -o static/brand/icon-192.png resize 192
#   npx sharp-cli -i static/brand/icon.svg -o static/brand/apple-touch-icon.png resize 180
#   npx sharp-cli -i static/brand/og.svg -o static/brand/og-image.png resize 1200
