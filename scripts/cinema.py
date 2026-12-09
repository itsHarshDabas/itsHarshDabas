"""Shared toolkit for the profile's SVG artwork.

Every SVG here is shown on GitHub through an <img> tag, which means: no
scripts, no external fonts or images, no interactivity. So each file is fully
self-contained: fonts are subset to the glyphs that file uses and embedded as
base64 WOFF2, and motion is plain CSS keyframes / SMIL.

Design rules
  * Every panel is its own dark "screen", so it reads the same on GitHub's
    light and dark themes.
  * Final state is the base style; keyframes only animate *from* it. With
    prefers-reduced-motion everything simply appears, nothing goes missing.
"""

from __future__ import annotations

import base64
import html
import io
import random
import re
from functools import lru_cache
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "fonts"

# ── palette ──────────────────────────────────────────────────────────────
INK = "#03050a"       # deepest black
BG = "#060a13"        # panel
BG2 = "#0a1120"       # raised panel
LINE = "#18233b"      # hairlines
STEEL = "#5c667c"     # muted text
GREY = "#8d97ad"      # secondary text
SILVER = "#c9d3e6"    # primary text on dark
WHITE = "#f1f5fc"
BLUE = "#4c8dff"      # brand blue
DEEP = "#2152b8"
ICE = "#a9cdff"
AMBER = "#ffb547"     # projector warmth, used sparingly
RED = "#ff4d5e"       # REC dot

FONT_FILES = {
    "Bebas": "BebasNeue.woff2",
    "Inter": "Inter-Regular.woff2",
    "InterSB": "Inter-SemiBold.woff2",
    "JBM": "JetBrainsMono-Medium.woff2",
}
FALLBACK = {
    "Bebas": "'Bebas Neue','Oswald',Impact,sans-serif",
    "Inter": "Inter,'Segoe UI',system-ui,sans-serif",
    "InterSB": "Inter,'Segoe UI',system-ui,sans-serif",
    "JBM": "'JetBrains Mono',ui-monospace,Consolas,monospace",
}


@lru_cache(None)
def _font(name: str) -> TTFont:
    return TTFont(FONTS / FONT_FILES[name])


def text_width(text: str, font: str, size: float, spacing: float = 0.0) -> float:
    """Advance width of `text` in px, close enough for layout and wrapping."""
    f = _font(font)
    cmap = f.getBestCmap()
    hmtx = f["hmtx"]
    upm = f["head"].unitsPerEm
    total = 0
    for ch in text:
        g = cmap.get(ord(ch)) or cmap.get(ord("?"))
        total += hmtx[g][0]
    return total * size / upm + spacing * max(len(text) - 1, 0)


def wrap(text: str, font: str, size: float, max_w: float) -> list[str]:
    lines, cur = [], ""
    for word in text.split():
        trial = f"{cur} {word}".strip()
        if cur and text_width(trial, font, size) > max_w:
            lines.append(cur)
            cur = word
        else:
            cur = trial
    if cur:
        lines.append(cur)
    return lines


def esc(s: str) -> str:
    return html.escape(s, quote=True)


def _font_face(name: str, chars: str) -> str:
    opts = subset.Options()
    opts.flavor = "woff2"
    opts.layout_features = ["kern", "tnum"]
    opts.name_IDs = []
    opts.notdef_outline = True
    opts.hinting = False
    f = TTFont(FONTS / FONT_FILES[name])
    sub = subset.Subsetter(opts)
    sub.populate(text=chars + " ")
    sub.subset(f)
    buf = io.BytesIO()
    f.flavor = "woff2"
    f.save(buf)
    b64 = base64.b64encode(buf.getvalue()).decode()
    return f"@font-face{{font-family:'{name}';src:url(data:font/woff2;base64,{b64}) format('woff2');font-display:swap;}}"


_TEXT_RE = re.compile(r"<(text|tspan)\b([^>]*)>([^<]*)", re.S)
_CLS_RE = re.compile(r'class="([^"]*)"')
CLASS_FONT = {"d": "Bebas", "b": "Inter", "s": "InterSB", "m": "JBM"}


def _collect_chars(body: str) -> dict[str, str]:
    """Which characters each font has to carry, from the text nodes' classes."""
    used: dict[str, set] = {k: set() for k in FONT_FILES}
    for _tag, attrs, content in _TEXT_RE.findall(body):
        content = html.unescape(content)
        if not content.strip():
            continue
        cls = _CLS_RE.search(attrs)
        fonts = set()
        if cls:
            for c in cls.group(1).split():
                if c in CLASS_FONT:
                    fonts.add(CLASS_FONT[c])
        for name in fonts or {"Inter"}:
            used[name].update(content)
    return {k: "".join(sorted(v)) for k, v in used.items() if v}


BASE_CSS = """
.d{font-family:'Bebas',%(Bebas)s;}
.b{font-family:'Inter',%(Inter)s;}
.s{font-family:'InterSB',%(InterSB)s;font-weight:600;}
.m{font-family:'JBM',%(JBM)s;}
@media (prefers-reduced-motion: reduce){*{animation:none!important;}}
""" % FALLBACK


def svg(w: int, h: int, body: str, css: str = "", defs: str = "", title: str = "") -> str:
    """Wrap `body` into a complete SVG with fonts subset to what it uses."""
    faces = "".join(_font_face(n, c) for n, c in _collect_chars(body).items())
    t = f"<title>{esc(title)}</title>" if title else ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" fill="none">{t}'
        f"<defs><style>{faces}{BASE_CSS}{css}</style>{defs}</defs>{body}</svg>"
    )


# ── reusable pieces ──────────────────────────────────────────────────────

def T(x, y, s, cls="b", size=16, fill=SILVER, anchor="start", ls=0, extra="", style=""):
    """A text node. `cls` picks the font: d=Bebas, b=Inter, s=Inter SemiBold, m=mono."""
    a = f' text-anchor="{anchor}"' if anchor != "start" else ""
    l = f' letter-spacing="{ls}"' if ls else ""
    st = f' style="{style}"' if style else ""
    return f'<text x="{x}" y="{y}" class="{cls}" font-size="{size}" fill="{fill}"{a}{l}{st} {extra}>{esc(s)}</text>'


def grain_defs(uid: str, freq: float = 0.85) -> str:
    return (
        f'<filter id="grain{uid}" x="0" y="0" width="100%" height="100%">'
        f'<feTurbulence type="fractalNoise" baseFrequency="{freq}" numOctaves="2" stitchTiles="stitch" seed="7"/>'
        f'<feColorMatrix type="saturate" values="0"/></filter>'
    )


def vignette_defs(uid: str, strength: float = 0.85) -> str:
    return (
        f'<radialGradient id="vig{uid}" cx="50%" cy="50%" r="75%">'
        f'<stop offset="55%" stop-color="#000" stop-opacity="0"/>'
        f'<stop offset="100%" stop-color="#000" stop-opacity="{strength}"/></radialGradient>'
    )


def frame(w, h, uid, rx=20, top="#050811", bottom="#03050a", glow=None, grain=0.05, vignette=True, border=True):
    """Background, glow, grain and vignette for a panel. Returns (defs, body_start, body_end)."""
    defs = (
        f'<clipPath id="clip{uid}"><rect width="{w}" height="{h}" rx="{rx}"/></clipPath>'
        f'<linearGradient id="bg{uid}" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="{top}"/><stop offset="1" stop-color="{bottom}"/></linearGradient>'
        + grain_defs(uid)
        + vignette_defs(uid)
    )
    start = f'<g clip-path="url(#clip{uid})"><rect width="{w}" height="{h}" fill="url(#bg{uid})"/>'
    if glow:
        cx, cy, r, color, op = glow
        defs += (
            f'<radialGradient id="glow{uid}" cx="{cx}" cy="{cy}" r="{r}" gradientUnits="userSpaceOnUse">'
            f'<stop offset="0" stop-color="{color}" stop-opacity="{op}"/>'
            f'<stop offset="1" stop-color="{color}" stop-opacity="0"/></radialGradient>'
        )
        start += f'<rect class="breathe" width="{w}" height="{h}" fill="url(#glow{uid})"/>'
    end = ""
    if grain:
        end += f'<rect width="{w}" height="{h}" filter="url(#grain{uid})" opacity="{grain}"/>'
    if vignette:
        end += f'<rect width="{w}" height="{h}" fill="url(#vig{uid})"/>'
    end += "</g>"
    if border:
        end += f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="{rx}" stroke="{LINE}"/>'
    return defs, start, end


COMMON_CSS = """
.breathe{animation:breathe 9s ease-in-out infinite;}
@keyframes breathe{0%,100%{opacity:1}50%{opacity:.7}}
.rec{animation:rec 1.6s steps(1) infinite;}
@keyframes rec{0%{opacity:1}50%{opacity:.15}}
.rise{animation:rise 1.1s cubic-bezier(.2,.7,.2,1) both;}
@keyframes rise{from{opacity:0;transform:translateY(14px)}}
.fade{animation:fade 1.4s ease both;}
@keyframes fade{from{opacity:0}}
"""


def sprockets(w, y, uid, h=8, pitch=26, color="#0d1424", speed=7):
    """A strip of film perforations that slowly crawls sideways."""
    holes = "".join(
        f'<rect x="{x}" y="{y}" width="12" height="{h}" rx="2" fill="{color}"/>'
        for x in range(-pitch, w + pitch, pitch)
    )
    css = (
        f".crawl{uid}{{animation:crawl{uid} {speed}s linear infinite;}}"
        f"@keyframes crawl{uid}{{to{{transform:translateX({pitch}px)}}}}"
    )
    return f'<g class="crawl{uid}">{holes}</g>', css


def viewfinder(x, y, w, h, arm=26, color=ICE, op=0.45):
    """Camera viewfinder corner brackets."""
    s = f'stroke="{color}" stroke-opacity="{op}" stroke-width="2" fill="none"'
    return (
        f'<path d="M{x} {y+arm}V{y}H{x+arm}" {s}/>'
        f'<path d="M{x+w-arm} {y}H{x+w}V{y+arm}" {s}/>'
        f'<path d="M{x} {y+h-arm}V{y+h}H{x+arm}" {s}/>'
        f'<path d="M{x+w-arm} {y+h}H{x+w}V{y+h-arm}" {s}/>'
    )


def dust(n, box, seed, color=WHITE):
    """Specks drifting through the projector light."""
    rnd = random.Random(seed)
    x0, y0, x1, y1 = box
    parts, css = [], []
    for i in range(n):
        x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
        r = rnd.choice([0.8, 1, 1.2, 1.6, 2.2])
        dx, dy = rnd.uniform(-40, 40), rnd.uniform(-60, -10)
        dur, delay = rnd.uniform(9, 20), rnd.uniform(-20, 0)
        op = rnd.uniform(0.15, 0.6)
        name = f"dz{seed}_{i}"
        parts.append(f'<circle class="{name}" cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{color}" opacity="{op:.2f}"/>')
        css.append(
            f".{name}{{animation:{name} {dur:.1f}s ease-in-out {delay:.1f}s infinite alternate;}}"
            f"@keyframes {name}{{to{{transform:translate({dx:.0f}px,{dy:.0f}px);opacity:{op*0.3:.2f}}}}}"
        )
    return "".join(parts), "".join(css)


def shine_defs(uid, w, period=7, delay=2, band=160, op=0.55):
    """A soft light band that sweeps left to right every `period` seconds."""
    return (
        f'<linearGradient id="shine{uid}" gradientUnits="userSpaceOnUse" x1="{-band}" y1="0" x2="0" y2="0">'
        f'<stop offset="0" stop-color="#fff" stop-opacity="0"/>'
        f'<stop offset=".5" stop-color="#fff" stop-opacity="{op}"/>'
        f'<stop offset="1" stop-color="#fff" stop-opacity="0"/>'
        f'<animateTransform attributeName="gradientTransform" type="translate" '
        f'values="0 0;{w + band*2} 0;{w + band*2} 0" keyTimes="0;.35;1" dur="{period}s" begin="{delay}s" repeatCount="indefinite"/>'
        f"</linearGradient>"
    )


def icon(path_d, x, y, size, fill=SILVER, extra=""):
    """Place a 24×24 simple-icons glyph at (x, y) scaled to `size`."""
    k = size / 24
    return f'<path d="{path_d}" fill="{fill}" transform="translate({x} {y}) scale({k:.4f})" {extra}/>'


def chip(x, y, label, size=14, fill=ICE, stroke="#22355e", bg="#0b1426", pad=12, h=None):
    w = text_width(label, "JBM", size, 1) + pad * 2
    h = h or size + 14
    return (
        f'<rect x="{x}" y="{y}" width="{w:.0f}" height="{h}" rx="{h/2}" fill="{bg}" stroke="{stroke}"/>'
        + T(x + pad, y + h / 2 + size * 0.36, label, "m", size, fill, ls=1)
    ), w


def write(path: Path, content: str) -> int:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return len(content.encode())
