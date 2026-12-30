"""Builds every static SVG used by the profile README into assets/.

    python scripts/build_assets.py

Needs: pip install fonttools brotli pillow
The live stats card is drawn separately in CI by scripts/box_office.py.
"""

from __future__ import annotations

import base64
import io
import json
import math
import random
from pathlib import Path

from cinema import (
    AMBER, BG, BG2, BLUE, COMMON_CSS, DEEP, GREY, ICE, INK, LINE, RED, ROOT,
    SILVER, STEEL, WHITE, T, chip, dust, esc, frame, icon, shine_defs,
    sprockets, svg, text_width, viewfinder, wrap, write,
)

ASSETS = ROOT / "assets"
ICONS = json.loads((ROOT / "scripts" / "icons.json").read_text())


# ═════════════════════════════════════════════════════════════════════════
# HERO: a title sequence. Letterbox opens, the projector warms up, the name
# lands, and the HUD keeps rolling.
# ═════════════════════════════════════════════════════════════════════════

def timecode_strip(x, y, count, dur, uid, size=14, lh=20, fill=SILVER):
    """Two-digit counter (00..count-1) that ticks in place."""
    w = text_width("00", "JBM", size)
    lines = "".join(T(x, y + i * lh, f"{i:02d}", "m", size, fill) for i in range(count))
    values = ";".join(f"0 {-i * lh}" for i in range(count))
    return (
        f'<clipPath id="tc{uid}"><rect x="{x - 1}" y="{y - size}" width="{w + 2}" height="{size + 6}"/></clipPath>'
        f'<g clip-path="url(#tc{uid})"><g>{lines}'
        f'<animateTransform attributeName="transform" type="translate" calcMode="discrete" '
        f'values="{values}" dur="{dur}s" repeatCount="indefinite"/></g></g>'
    )


def hero():
    W, H, uid = 1280, 600, "h"
    defs, start, end = frame(W, H, uid, top="#040812", bottom="#02040a",
                             glow=(640, 270, 560, DEEP, 0.5), grain=0.06)
    css = COMMON_CSS + """
    .lbt{animation:lbt 1.7s cubic-bezier(.75,0,.2,1) .25s both;}
    .lbb{animation:lbb 1.7s cubic-bezier(.75,0,.2,1) .25s both;}
    @keyframes lbt{from{transform:translateY(236px)}}
    @keyframes lbb{from{transform:translateY(-236px)}}
    .beam{animation:fade 1.6s ease 1.1s both;}
    .flick{animation:flick 5.5s linear 2.8s infinite;}
    @keyframes flick{0%,100%{opacity:1}6%{opacity:.78}8%{opacity:1}41%{opacity:.92}43%{opacity:.7}45%{opacity:1}71%{opacity:.96}}
    .d1{animation-delay:1.5s}.d2{animation-delay:2.1s}.d3{animation-delay:2.9s}.d4{animation-delay:3.4s}
    .bloom{animation:bloom 6s ease-in-out 3s infinite;}
    @keyframes bloom{0%,100%{opacity:.55}50%{opacity:.85}}
    .flare{transform-box:fill-box;transform-origin:center;animation:flare 7s ease-in-out 3.2s infinite;}
    @keyframes flare{0%,100%{transform:scaleX(1);opacity:1}50%{transform:scaleX(.8);opacity:.55}}
    """
    defs += (
        '<linearGradient id="beam" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset="0" stop-color="#d6e6ff" stop-opacity=".2"/>'
        '<stop offset=".7" stop-color="#d6e6ff" stop-opacity=".03"/>'
        '<stop offset="1" stop-color="#d6e6ff" stop-opacity="0"/></linearGradient>'
        '<linearGradient id="title" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="{WHITE}"/><stop offset="1" stop-color="#b4d0ff"/></linearGradient>'
        '<filter id="blur18" x="-20%" y="-50%" width="140%" height="200%"><feGaussianBlur stdDeviation="18"/></filter>'
        '<filter id="blur3" x="-10%" y="-400%" width="120%" height="900%"><feGaussianBlur stdDeviation="3"/></filter>'
        + shine_defs("h", W, period=8, delay=3.6, band=220, op=0.7)
    )

    beams = (
        '<g class="beam"><g class="flick">'
        '<path d="M575 -20H705L1090 600H190Z" fill="url(#beam)"/>'
        '<path d="M615 -20H665L800 600H480Z" fill="url(#beam)" opacity=".7"/>'
        "</g></g>"
    )
    flare = (
        '<g class="fade d2"><g class="flare">'
        f'<ellipse cx="640" cy="310" rx="600" ry="3" fill="{ICE}" opacity=".5" filter="url(#blur3)"/>'
        f'<ellipse cx="640" cy="310" rx="320" ry="1.1" fill="#fff" opacity=".75"/>'
        f'<ellipse cx="640" cy="310" rx="120" ry="30" fill="{BLUE}" opacity=".22" filter="url(#blur18)"/>'
        "</g></g>"
    )
    specks, dcss = dust(46, (260, 80, 1020, 540), 11)
    css += dcss

    # title block
    name = "HARSH DABAS"
    tsize, tls = 196, 12
    title_y = 378
    title = (
        f'<g class="rise d2">'
        f'<text x="640" y="{title_y}" class="d bloom" font-size="{tsize}" letter-spacing="{tls}" '
        f'text-anchor="middle" fill="{BLUE}" filter="url(#blur18)">{name}</text>'
        f'<text x="640" y="{title_y}" class="d" font-size="{tsize}" letter-spacing="{tls}" '
        f'text-anchor="middle" fill="url(#title)">{name}</text>'
        f'<text x="640" y="{title_y}" class="d" font-size="{tsize}" letter-spacing="{tls}" '
        f'text-anchor="middle" fill="url(#shineh)">{name}</text>'
        "</g>"
    )
    kicker = T(640, 196, "THE FREE-TIER ALCHEMIST PRESENTS", "m rise d1", 15, GREY, "middle", 6)
    sub = "AI ENGINEER  ·  SYSTEMS BUILDER  ·  DISTRO TINKERER"
    sub_w = text_width(sub, "InterSB", 21, 5)
    sub_x0, sub_x1 = 640 - sub_w / 2, 640 + sub_w / 2
    subtitle = (
        f'<g class="rise d3">'
        + T(640, 440, sub, "s", 21, ICE, "middle", 5)
        + f'<path d="M{sub_x0 - 110:.0f} 433H{sub_x0 - 26:.0f}M{sub_x1 + 26:.0f} 433H{sub_x1 + 110:.0f}" stroke="{ICE}" stroke-opacity=".35"/>'
        + "</g>"
    )
    info = T(640, 484, "B.TECH CSE (AI & ML) @ KRMU   ·   FORMER GOOGLE STUDENT AMBASSADOR   ·   OPEN TO INTERNSHIPS",
             "m rise d4", 13.5, GREY, "middle", 2)

    # letterbox bars carry the HUD
    tc_label = "TC 00:"
    tcx = W - 44 - text_width("TC 00:00:00:00", "JBM", 14)
    step = text_width("00:", "JBM", 14)
    tc = (
        T(tcx, 571, tc_label, "m", 14, SILVER)
        + timecode_strip(tcx + text_width(tc_label, "JBM", 14), 571, 60, 3600, "mm")
        + T(tcx + text_width(tc_label, "JBM", 14) + text_width("00", "JBM", 14), 571, ":", "m", 14, SILVER)
        + timecode_strip(tcx + text_width(tc_label, "JBM", 14) + step, 571, 60, 60, "ss")
        + T(tcx + text_width(tc_label, "JBM", 14) + step + text_width("00", "JBM", 14), 571, ":", "m", 14, SILVER)
        + timecode_strip(tcx + text_width(tc_label, "JBM", 14) + step * 2, 571, 24, 1, "ff", fill=ICE)
    )
    top_bar = (
        '<g class="lbt">'
        f'<rect y="-240" width="{W}" height="304" fill="#000" opacity=".94"/>'
        f'<circle class="rec" cx="46" cy="34" r="5" fill="{RED}"/>'
        + T(60, 39, "REC", "m", 14, WHITE, ls=2)
        + T(104, 39, "SCENE 01  ·  TAKE 37", "m", 14, GREY, ls=1)
        + T(W - 44, 39, "2.39:1  ·  24 FPS  ·  REEL 01/04", "m", 14, GREY, "end", 1)
        + "</g>"
    )
    bottom_bar = (
        '<g class="lbb">'
        f'<rect y="{H - 64}" width="{W}" height="304" fill="#000" opacity=".94"/>'
        + T(44, 571, "LOCATION: [CLASSIFIED]", "m", 14, GREY, ls=1)
        + tc
        + "</g>"
    )
    vf = f'<g class="fade d3">{viewfinder(56, 92, W - 112, H - 184)}</g>'

    body = start + beams + specks + flare + vf + kicker + title + subtitle + info + end
    # bars sit above the vignette so they stay crisp
    body = body.replace("</g><rect x=\".5\"", top_bar + bottom_bar + "</g><rect x=\".5\"", 1)
    return svg(W, H, body, css, defs, "Harsh Dabas — AI engineer, systems builder, distro tinkerer")


# ═════════════════════════════════════════════════════════════════════════
# REEL DIVIDERS
# ═════════════════════════════════════════════════════════════════════════

def divider(num, title, caption):
    W, H, uid = 1280, 140, f"r{num}"
    defs, start, end = frame(W, H, uid, rx=16, top=BG2, bottom=BG, grain=0.04, vignette=False)
    top, c1 = sprockets(W, 9, uid + "a")
    bot, c2 = sprockets(W, H - 17, uid + "b")
    css = COMMON_CSS + c1 + c2.replace(f"translateX(26px)", "translateX(-26px)")
    tw = text_width(title, "Bebas", 56, 2)
    cw = text_width(caption, "JBM", 13, 2)
    lx0, lx1 = 48 + tw + 30, W - 48 - cw - 30
    ly = 89
    defs += (
        f'<linearGradient id="glint{uid}" x1="0" x2="1"><stop offset="0" stop-color="{ICE}" stop-opacity="0"/>'
        f'<stop offset=".5" stop-color="{ICE}"/><stop offset="1" stop-color="{ICE}" stop-opacity="0"/></linearGradient>'
    )
    span = max(lx1 - lx0 - 90, 10)
    css += (
        f".glint{uid}{{animation:glint{uid} 5.5s cubic-bezier(.6,0,.4,1) infinite;}}"
        f"@keyframes glint{uid}{{0%{{transform:translateX(0);opacity:0}}10%{{opacity:1}}60%{{transform:translateX({span:.0f}px);opacity:1}}70%,100%{{transform:translateX({span:.0f}px);opacity:0}}}}"
    )
    body = (
        start + top + bot
        + T(48, 58, f"REEL {num:02d}", "m", 14, BLUE, ls=5)
        + T(48, 109, title, "d", 56, WHITE, ls=2)
        + (f'<path d="M{lx0:.0f} {ly}H{lx1:.0f}" stroke="{LINE}" stroke-width="2"/>'
           f'<rect class="glint{uid}" x="{lx0:.0f}" y="{ly - 1}" width="90" height="2" fill="url(#glint{uid})"/>'
           if lx1 - lx0 > 60 else "")
        + T(W - 48, 94, caption, "m", 13, GREY, "end", 2)
        + end
    )
    return svg(W, H, body, css, defs, f"Reel {num:02d}: {title.title()}")


# ═════════════════════════════════════════════════════════════════════════
# TICKETS (link buttons)
# ═════════════════════════════════════════════════════════════════════════

def glyph_globe(cx, cy, s, c):
    r = s / 2
    return (
        f'<g stroke="{c}" stroke-width="1.8" fill="none">'
        f'<circle cx="{cx}" cy="{cy}" r="{r}"/><ellipse cx="{cx}" cy="{cy}" rx="{r * .45}" ry="{r}"/>'
        f'<path d="M{cx - r} {cy}H{cx + r}M{cx - r * .86} {cy - r * .5}H{cx + r * .86}M{cx - r * .86} {cy + r * .5}H{cx + r * .86}"/></g>'
    )


def glyph_mail(cx, cy, s, c):
    w, h = s, s * 0.72
    x, y = cx - w / 2, cy - h / 2
    return (
        f'<g stroke="{c}" stroke-width="1.8" fill="none" stroke-linejoin="round">'
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3"/>'
        f'<path d="M{x + 1} {y + 2}L{cx} {cy + 2}L{x + w - 1} {y + 2}"/></g>'
    )


def glyph_in(cx, cy, s, c):
    x, y = cx - s / 2, cy - s / 2
    return (
        f'<rect x="{x}" y="{y}" width="{s}" height="{s}" rx="5" fill="{c}"/>'
        + T(cx, cy + s * 0.3, "in", "s", s * 0.72, BG, "middle")
    )


def ticket(label, sub, glyph):
    W, H, uid = 250, 78, "t"
    r, n = 14, 9
    c = H / 2
    path = (
        f"M{r} 0H{W - r}A{r} {r} 0 0 1 {W} {r}V{c - n}A{n} {n} 0 0 0 {W} {c + n}V{H - r}"
        f"A{r} {r} 0 0 1 {W - r} {H}H{r}A{r} {r} 0 0 1 0 {H - r}V{c + n}A{n} {n} 0 0 0 0 {c - n}V{r}A{r} {r} 0 0 1 {r} 0Z"
    )
    defs = (
        f'<clipPath id="tk"><path d="{path}"/></clipPath>'
        f'<linearGradient id="tkbg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0d1730"/>'
        f'<stop offset="1" stop-color="{BG}"/></linearGradient>'
        + shine_defs("t", W, period=6, delay=1 + random.Random(label).random() * 3, band=90, op=0.16)
    )
    if glyph in ICONS:
        g = icon(ICONS[glyph], 34 - 13, c - 13, 26, ICE)
    else:
        g = {"globe": glyph_globe, "mail": glyph_mail, "in": glyph_in}[glyph](34, c, 25, ICE)
    body = (
        f'<path d="{path}" fill="url(#tkbg)"/>'
        f'<g clip-path="url(#tk)"><rect width="{W}" height="{H}" fill="url(#shinet)"/></g>'
        f'<path d="M68 12V{H - 12}" stroke="#2a3c66" stroke-dasharray="3 4"/>'
        + g
        + T(86, 43, label, "d", 31, WHITE, ls=2)
        + T(86, 61, sub, "m", min(10, 10 * (W - 100) / text_width(sub, "JBM", 10, 0.5)), GREY, ls=0.5)
        + f'<path d="{path}" stroke="#25395f" stroke-width="1.2" fill="none" transform="translate(.6 .6) scale({(W - 1.2) / W:.4f} {(H - 1.2) / H:.4f})"/>'
    )
    return svg(W, H, body, COMMON_CSS, defs, f"{label.title()}: {sub}")


# ═════════════════════════════════════════════════════════════════════════
# REEL 01: GRACEOS PREMIERE
# ═════════════════════════════════════════════════════════════════════════

def screenshot_b64(path: Path, width: int) -> str:
    from PIL import Image
    im = Image.open(path).convert("RGB")
    h = round(im.height * width / im.width)
    im = im.resize((width, h), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=80, optimize=True, progressive=True)
    return base64.b64encode(buf.getvalue()).decode()


def premiere(shot: Path):
    W, H, uid = 1280, 1046, "p"
    defs, start, end = frame(W, H, uid, top="#050913", bottom="#02040a",
                             glow=(640, 640, 720, DEEP, 0.42), grain=0.05)
    css = COMMON_CSS + """
    .d1{animation-delay:.2s}.d2{animation-delay:.5s}.d3{animation-delay:.8s}.d4{animation-delay:1.1s}
    .glowp{animation:breathe 7s ease-in-out infinite;}
    """
    sx, sy, sw = 56, 314, 1168
    sh = round(sw * 1350 / 2400)
    b64 = screenshot_b64(shot, 1500)
    defs += (
        '<filter id="soft" x="-10%" y="-10%" width="120%" height="120%"><feGaussianBlur stdDeviation="28"/></filter>'
        '<filter id="bl16" x="-20%" y="-60%" width="140%" height="220%"><feGaussianBlur stdDeviation="16"/></filter>'
        f'<clipPath id="scr"><rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" rx="12"/></clipPath>'
        '<linearGradient id="refl" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".07"/>'
        '<stop offset=".35" stop-color="#fff" stop-opacity="0"/></linearGradient>'
        '<linearGradient id="fadeL" x1="0" x2="1"><stop offset="0" stop-color="#000" stop-opacity=".35"/>'
        '<stop offset=".25" stop-color="#000" stop-opacity="0"/><stop offset=".75" stop-color="#000" stop-opacity="0"/>'
        '<stop offset="1" stop-color="#000" stop-opacity=".35"/></linearGradient>'
        + shine_defs("p", W, period=9, delay=2.5, band=260, op=0.08)
    )
    head = (
        f'<circle class="rec" cx="62" cy="58" r="5" fill="{RED}"/>'
        + T(76, 63, "WORLD PREMIERE", "m", 14, WHITE, ls=4)
        + T(W - 56, 63, "REEL 01  ·  NOW SHOWING ON ARCH LINUX", "m", 13, GREY, "end", 2)
        + "<g>"
        + f'<text x="50" y="206" class="d" font-size="156" letter-spacing="6" fill="{BLUE}" opacity=".55" filter="url(#bl16)">GRACEOS</text>'
        + T(50, 206, "GRACEOS", "d", 156, WHITE, ls=6)
        + "</g>"
    )
    logline = wrap("An Arch-based, AI-native OS for AI/ML developers. It boots into Grace Candyland, "
                   "with a local AI one shortcut away.", "Inter", 22, 640)
    head += "<g>" + "".join(T(56, 248 + i * 31, l, "b", 22, SILVER) for i, l in enumerate(logline)) + "</g>"

    cast = [("CHERRYCOLALLM", "local LLM runtime"), ("COTTONCANDY", "Chromium-based browser"),
            ("TOFFEETWIRL", "IDE with Grace Agents"), ("CANDYSOLE", "terminal")]
    cx0 = 846
    col = "<g>" + T(cx0, 122, "STARRING", "m", 13, BLUE, ls=5)
    for i, (n, role) in enumerate(cast):
        y = 162 + i * 38
        col += T(cx0, y, n, "d", 31, WHITE, ls=1.5)
        col += T(cx0 + text_width(n, "Bebas", 31, 1.5) + 12, y - 2, role, "b", 15, GREY)
    col += "</g>"

    screen = (
        f'<rect class="glowp" x="{sx + 40}" y="{sy + 30}" width="{sw - 80}" height="{sh - 20}" rx="30" fill="{BLUE}" opacity=".32" filter="url(#soft)"/>'
        f'<g><g clip-path="url(#scr)">'
        f'<image x="{sx}" y="{sy}" width="{sw}" height="{sh}" preserveAspectRatio="xMidYMid slice" '
        f'href="data:image/jpeg;base64,{b64}"/>'
        f'<rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" fill="url(#fadeL)"/>'
        f'<rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" fill="url(#refl)"/>'
        f'<rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" fill="url(#shinep)"/>'
        f"</g>"
        f'<rect x="{sx + .5}" y="{sy + .5}" width="{sw - 1}" height="{sh - 1}" rx="12" stroke="#2b4170"/>'
        f"</g>"
    )
    foot = T(640, sy + sh + 44, "GRACE CANDYLAND DESKTOP  ·  HYPRLAND + QUICKSHELL  ·  CLOUDSPIN RUNNING IN CANDYSOLE",
             "m", 12.5, STEEL, "middle", 2)
    body = start + head + col + screen + foot + end
    return svg(W, H, body, css, defs, "GraceOS world premiere: an Arch-based, AI-native OS")


# ═════════════════════════════════════════════════════════════════════════
# REEL 02: POSTERS. One per film, each with its own moving art.
# Art box: x 0–540, y 64–356.
# ═════════════════════════════════════════════════════════════════════════

def art_council(rnd):
    cx, cy = 270, 326
    parts, css = [], []
    seats = []
    for ring, r in enumerate([74, 112, 150, 188, 226]):
        n = int(r / 10.5)
        for k in range(n + 1):
            a = math.radians(12 + 156 * k / n)
            x, y = cx + r * math.cos(a), cy - r * math.sin(a)
            seats.append((x, y))
            c = rnd.choices([STEEL, GREY, BLUE, ICE], [5, 3, 3, 1])[0]
            cls = ""
            if rnd.random() < 0.38:
                name = f"st{len(seats)}"
                cls = f' class="{name}"'
                css.append(f".{name}{{animation:seat {rnd.uniform(2.4, 4.8):.1f}s ease-in-out {rnd.uniform(-5, 0):.1f}s infinite;}}")
            parts.append(f'<circle{cls} cx="{x:.1f}" cy="{y:.1f}" r="5.2" fill="{c}"/>')
    css.append("@keyframes seat{0%,100%{opacity:1}50%{opacity:.25}}")
    links = []
    for i, (x, y) in enumerate(rnd.sample(seats, 8)):
        links.append(
            f'<path class="lk" d="M{x:.1f} {y:.1f}L{cx} {cy - 6}" stroke="{ICE}" stroke-opacity=".38" '
            f'stroke-dasharray="3 7" style="animation-delay:{-i * .4:.1f}s"/>'
        )
    css.append(".lk{animation:lk 1.6s linear infinite;}@keyframes lk{to{stroke-dashoffset:-20}}")
    css.append(".ring{transform-box:fill-box;transform-origin:center;animation:ring 3s ease-out infinite;}"
               "@keyframes ring{from{transform:scale(.4);opacity:.8}to{transform:scale(2.6);opacity:0}}")
    core = (
        f'<circle class="ring" cx="{cx}" cy="{cy - 6}" r="14" stroke="{ICE}" fill="none"/>'
        f'<rect x="{cx - 9}" y="{cy - 15}" width="18" height="18" fill="{WHITE}" transform="rotate(45 {cx} {cy - 6})"/>'
        f'<path d="M40 {cy + 8}H500" stroke="{LINE}"/>'
        + T(cx, cy + 26, "THE ARCHITECT", "m", 11, STEEL, "middle", 3)
    )
    return "".join(links) + "".join(parts) + core, "".join(css)


def art_quanta(rnd):
    lanes = ["CLAUDE", "CODEX", "GEMINI", "OPENCODE", "KILO"]
    gate = 352
    parts, css = [], []
    for i, name in enumerate(lanes):
        y = 112 + i * 46
        parts.append(T(32, y + 4, name, "m", 11, STEEL, ls=1))
        parts.append(f'<path d="M112 {y}H512" stroke="{LINE}" stroke-dasharray="2 5"/>')
        for j in range(2):
            dur = rnd.uniform(6.5, 9.5)
            delay = -rnd.uniform(0, dur)
            cls = f"jb{i}{j}"
            hold = rnd.uniform(0.08, 0.18)
            a = 0.46
            css.append(
                f".{cls}{{animation:{cls} {dur:.1f}s cubic-bezier(.4,0,.3,1) {delay:.1f}s infinite;}}"
                f"@keyframes {cls}{{0%{{transform:translateX(0);opacity:0}}6%{{opacity:1}}"
                f"{a * 100:.0f}%{{transform:translateX({gate - 150}px)}}{(a + hold) * 100:.0f}%{{transform:translateX({gate - 150}px)}}"
                f"94%{{opacity:1}}100%{{transform:translateX(370px);opacity:0}}}}"
            )
            fill = ICE if (i + j) % 3 == 0 else BLUE
            parts.append(f'<rect class="{cls}" x="112" y="{y - 7}" width="34" height="14" rx="7" fill="{fill}"/>')
    css.append(".gt{animation:gt 2.2s ease-in-out infinite;}@keyframes gt{0%,100%{opacity:.95}50%{opacity:.35}}")
    gate_el = (
        f'<rect class="gt" x="{gate - 3}" y="92" width="6" height="210" rx="3" fill="{AMBER}"/>'
        + T(gate, 84, "APPROVE?", "m", 11, AMBER, "middle", 2)
        + T(470, 330, "ONE WORKTREE PER JOB", "m", 10.5, STEEL, "end", 2)
    )
    return "".join(parts) + gate_el, "".join(css)


def art_voice(rnd):
    cy = 222
    parts, css = [], []
    css.append(".br{transform-box:fill-box;transform-origin:center;}")
    css.append(".rp{transform-box:fill-box;transform-origin:center;animation:rp 3.6s ease-out infinite;}"
               "@keyframes rp{from{transform:scale(.3);opacity:.7}to{transform:scale(1.9);opacity:0}}")
    for k in range(3):
        parts.append(f'<circle class="rp" cx="270" cy="{cy}" r="70" stroke="{BLUE}" fill="none" style="animation-delay:{-k * 1.2}s"/>')
    n = 44
    for i in range(n):
        x = 50 + i * 10
        env = math.exp(-((i - n / 2) / (n / 4.2)) ** 2)
        h = 18 + 120 * env * rnd.uniform(0.55, 1)
        name = f"bv{i}"
        css.append(f".{name}{{animation:{name} {rnd.uniform(.5, 1.2):.2f}s ease-in-out {rnd.uniform(-1, 0):.2f}s infinite alternate;}}"
                   f"@keyframes {name}{{to{{transform:scaleY({rnd.uniform(.15, .45):.2f})}}}}")
        parts.append(f'<rect class="br {name}" x="{x}" y="{cy - h / 2:.1f}" width="5" height="{h:.1f}" rx="2.5" fill="url(#vg)"/>')
    defs = (f'<linearGradient id="vg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{ICE}"/>'
            f'<stop offset=".5" stop-color="{BLUE}"/><stop offset="1" stop-color="{ICE}"/></linearGradient>')
    css.append(".cur{animation:rec 1s steps(1) infinite;}")
    words = "“HEY CLAUDE, WHY IS THE BUILD FAILING?”"
    top = T(270, 100, words, "m", 14, ICE, "middle", 1)
    cw = text_width(words, "JBM", 14, 1)
    top += f'<rect class="cur" x="{270 + cw / 2 + 4:.0f}" y="88" width="8" height="15" fill="{ICE}"/>'
    bottom = T(270, 334, "WAKE WORD  ·  WHISPER  ·  KOKORO VOICES", "m", 10.5, STEEL, "middle", 2)
    return defs + top + "".join(parts) + bottom, "".join(css)


def art_cherry(rnd):
    parts, css = [], []
    gx = [(196, 104), (344, 104), (322, 326), (218, 326)]
    glass = "M" + "L".join(f"{x} {y}" for x, y in gx) + "Z"
    defs = (
        f'<clipPath id="gl"><path d="{glass}"/></clipPath>'
        '<linearGradient id="cola" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#28579f"/>'
        '<stop offset="1" stop-color="#0a1426"/></linearGradient>'
    )
    wave = "M120 150 " + " ".join(f"Q{140 + 40 * k} {144 if k % 2 == 0 else 156} {160 + 40 * k} 150" for k in range(0, 10, 1))
    css.append(".wv{animation:wv 3.5s linear infinite;}@keyframes wv{to{transform:translateX(-80px)}}")
    liquid = (
        f'<g clip-path="url(#gl)"><rect x="180" y="150" width="190" height="190" fill="url(#cola)"/>'
        f'<path class="wv" d="{wave} V340H120Z" fill="#2c62b0" opacity=".55"/>'
    )
    for i in range(16):
        x = rnd.uniform(226, 316)
        r = rnd.choice([2, 2.5, 3, 4])
        dur = rnd.uniform(2.4, 4.4)
        name = f"bb{i}"
        css.append(f".{name}{{animation:{name} {dur:.1f}s ease-in {-rnd.uniform(0, dur):.1f}s infinite;}}"
                   f"@keyframes {name}{{0%{{transform:translate(0,0);opacity:0}}15%{{opacity:.9}}"
                   f"100%{{transform:translate({rnd.uniform(-8, 8):.0f}px,-160px);opacity:0}}}}")
        liquid += f'<circle class="{name}" cx="{x:.0f}" cy="318" r="{r}" stroke="{ICE}" stroke-opacity=".8" fill="{ICE}" fill-opacity=".15"/>'
    liquid += "</g>"
    parts.append(liquid)
    parts.append(f'<path d="{glass}" stroke="{ICE}" stroke-opacity=".55" stroke-width="2" stroke-linejoin="round"/>')
    parts.append(f'<path d="M306 330L338 82" stroke="{STEEL}" stroke-width="7" stroke-linecap="round"/>')
    # the cherry: the one splash of red on the wall
    parts.append(
        '<path d="M224 98C228 84 236 74 252 68" stroke="#7d879c" stroke-width="2.5" fill="none" stroke-linecap="round"/>'
        '<circle cx="222" cy="104" r="13" fill="#d8324f"/><circle cx="217" cy="99" r="3.5" fill="#fff" opacity=".55"/>'
    )
    css.append(".fl{animation:fl 4s ease-in-out infinite alternate;}@keyframes fl{to{transform:translateY(-7px)}}")
    for i, (x, y, lab) in enumerate([(40, 152, "OLLAMA"), (382, 196, "LLAMA.CPP"), (48, 262, "LM STUDIO")]):
        c, _w = chip(x, y, lab, 12.5)
        parts.append(f'<g class="fl" style="animation-delay:{-i * 1.3}s">{c}</g>')
    return defs + "".join(parts), "".join(css)


def art_sky(rnd):
    parts, css = [], []
    defs = (
        '<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0b1b40" stop-opacity="0"/>'
        '<stop offset=".3" stop-color="#0b1b40"/><stop offset="1" stop-color="#0b1b40" stop-opacity=".2"/></linearGradient>'
        '<linearGradient id="mfade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff"/>'
        '<stop offset=".74" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>'
        '<mask id="fadeart" maskUnits="userSpaceOnUse" x="0" y="0" width="540" height="356">'
        '<rect width="540" height="356" fill="url(#mfade)"/></mask>'
        '<mask id="moon"><rect width="540" height="400" fill="#fff"/><circle cx="436" cy="112" r="24" fill="#000"/></mask>'
        '<clipPath id="art"><rect x="0" y="0" width="540" height="356"/></clipPath>'
    )
    parts.append('<rect x="0" y="0" width="540" height="356" fill="url(#sky)" opacity=".9"/>')
    for i in range(46):
        x, y = rnd.uniform(16, 524), rnd.uniform(72, 250)
        name = f"tw{i}"
        css.append(f".{name}{{animation:tw {rnd.uniform(1.8, 4.5):.1f}s ease-in-out {-rnd.uniform(0, 4):.1f}s infinite;}}")
        parts.append(f'<circle class="{name}" cx="{x:.0f}" cy="{y:.0f}" r="{rnd.choice([.8, 1, 1.3, 1.8])}" fill="{WHITE}"/>')
    css.append("@keyframes tw{0%,100%{opacity:.9}50%{opacity:.15}}")
    parts.append(f'<circle cx="424" cy="120" r="26" fill="#e3eeff" mask="url(#moon)"/>')
    css.append(".cl{animation:cl 30s linear infinite alternate;}@keyframes cl{to{transform:translateX(60px)}}")
    parts.append('<g class="cl" opacity=".55"><ellipse cx="120" cy="170" rx="90" ry="16" fill="#1c2d55"/>'
                 '<ellipse cx="160" cy="160" rx="50" ry="14" fill="#22366a"/></g>')
    css.append(".cl2{animation:cl 24s linear infinite alternate-reverse;}")
    parts.append('<g class="cl2" opacity=".45"><ellipse cx="370" cy="210" rx="80" ry="12" fill="#1c2d55"/></g>')
    # the disc, rising like a sun
    cx, cy, R = 270, 330, 124
    grooves = "".join(f'<circle cx="{cx}" cy="{cy}" r="{r}" stroke="#121c33" fill="none"/>' for r in range(48, R - 4, 7))
    css.append(f".spin{{transform-box:view-box;transform-origin:{cx}px {cy}px;animation:spin 5s linear infinite;}}"
               "@keyframes spin{to{transform:rotate(360deg)}}")
    wedge = (f'<path d="M{cx} {cy}L{cx + R * math.cos(-1.1):.1f} {cy + R * math.sin(-1.1):.1f}'
             f'A{R} {R} 0 0 1 {cx + R * math.cos(-.55):.1f} {cy + R * math.sin(-.55):.1f}Z" fill="#fff" opacity=".07"/>')
    disc = (
        f'<g clip-path="url(#art)"><circle cx="{cx}" cy="{cy}" r="{R + 30}" fill="{BLUE}" opacity=".12"/>'
        f'<g class="spin"><circle cx="{cx}" cy="{cy}" r="{R}" fill="#05070d" stroke="#1d2a47"/>{grooves}{wedge}'
        f'<circle cx="{cx}" cy="{cy}" r="38" fill="{DEEP}"/><circle cx="{cx}" cy="{cy}" r="38" fill="none" stroke="{ICE}" stroke-opacity=".4"/>'
        f'<path d="M{cx - 20} {cy}A20 20 0 0 1 {cx + 20} {cy}" stroke="{ICE}" stroke-opacity=".6" fill="none"/>'
        f'<circle cx="{cx}" cy="{cy}" r="4" fill="{BG}"/></g>'
        "</g>"
    )
    return defs + '<g mask="url(#fadeart)">' + "".join(parts) + disc + "</g>", "".join(css)


def art_grid(rnd):
    cols, rows, cw, ch = 22, 10, 20, 26
    ox, oy = 50, 102
    m = [["." for _ in range(cols)] for _ in range(rows)]
    for x in range(cols):
        m[0][x] = m[rows - 1][x] = "#"
    for y in range(rows):
        m[y][0] = m[y][cols - 1] = "#"
    for y in range(1, 6):
        m[y][9] = "#"
    m[3][9] = "+"
    for x, y in [(14, 6), (15, 6), (15, 7), (16, 7), (16, 6), (17, 7)]:
        m[y][x] = "~"
    for x, y in [(4, 2), (18, 2), (6, 7), (12, 3)]:
        m[y][x] = "^"
    for x, y in [(3, 6), (19, 4), (11, 7)]:
        m[y][x] = "*"
    parts, css = [], []
    ls = cw - text_width("M", "JBM", 16)
    color = {"#": GREY, ".": "#2a3550", "~": BLUE, "^": "#5d8a73", "*": AMBER, "+": ICE}
    for y in range(rows):
        row = "".join(m[y])
        # one text node per row, recoloured per glyph via tspans
        spans = "".join(f'<tspan class="m" fill="{color[c]}">{esc(c)}</tspan>' for c in row)
        parts.append(f'<text x="{ox}" y="{oy + y * ch}" class="m" font-size="16" letter-spacing="{ls:.2f}">{spans}</text>')
    path = [(2, 2), (3, 2), (4, 3), (5, 3), (6, 3), (7, 3), (8, 3), (9, 3), (10, 3), (11, 4), (12, 5), (13, 5),
            (13, 4), (14, 3), (15, 3), (16, 3), (17, 4), (18, 4), (19, 4), (18, 5), (17, 5), (16, 5), (15, 4),
            (14, 4), (13, 3), (12, 2), (11, 2), (10, 3), (9, 3), (8, 3), (7, 4), (6, 4), (5, 4), (4, 4), (3, 3)]
    vals = ";".join(f"{(x - 2) * cw} {(y - 2) * ch}" for x, y in path)
    px, py = ox + 2 * cw, oy + 2 * ch
    player = (
        f'<g><rect x="{px - 3}" y="{py - 18}" width="{cw}" height="{ch - 2}" fill="{BG}"/>'
        f'<rect x="{px - 3}" y="{py - 18}" width="{cw}" height="{ch - 2}" fill="{BLUE}" opacity=".18"/>'
        + T(px, py, "@", "m", 16, WHITE)
        + f'<animateTransform attributeName="transform" type="translate" calcMode="discrete" values="{vals}" '
          f'dur="{len(path) * .32:.2f}s" repeatCount="indefinite"/></g>'
    )
    css.append(".sel{animation:sel 1.2s steps(1) infinite;}@keyframes sel{50%{opacity:.2}}")
    sel = (f'<rect class="sel" x="{ox + 13 * cw - 5}" y="{oy + 5 * ch - 21}" width="{5 * cw + 4}" height="{3 * ch}" '
           f'stroke="{ICE}" stroke-dasharray="4 3" fill="none"/>'
           + T(ox + 13 * cw - 5, oy + 5 * ch - 26, "WATER · 6 CELLS", "m", 10, ICE, ls=1))
    return "".join(parts) + player + sel, "".join(css)


def art_home(rnd):
    parts, css = [], []
    # house with a living hearth
    parts.append(f'<path d="M70 196L134 140L198 196V300H70Z" stroke="{ICE}" stroke-opacity=".6" stroke-width="2" stroke-linejoin="round"/>')
    css.append(".fire{animation:fire 1.3s ease-in-out infinite alternate;}"
               "@keyframes fire{0%{opacity:.95}40%{opacity:.6}70%{opacity:.85}100%{opacity:.5}}")
    parts.append(f'<g opacity=".14"><circle class="fire" cx="134" cy="250" r="44" fill="{AMBER}"/></g>')
    parts.append(f'<g opacity=".7"><path class="fire" d="M124 270C116 258 126 250 128 240C134 248 132 252 138 256C140 250 144 248 144 244C152 254 150 266 142 270Z" fill="{AMBER}"/></g>')
    parts.append(f'<rect x="108" y="232" width="52" height="40" rx="3" stroke="{AMBER}" stroke-opacity=".7"/>')
    parts.append(T(134, 326, "LM STUDIO · COMFYUI", "m", 10.5, STEEL, "middle", 1.5))
    # phone
    parts.append(f'<rect x="376" y="132" width="94" height="176" rx="14" stroke="{ICE}" stroke-opacity=".6" stroke-width="2"/>')
    css.append(".msg{animation:msg 6s ease infinite both;}"
               "@keyframes msg{0%{opacity:0;transform:translateY(6px)}10%,85%{opacity:1;transform:none}100%{opacity:0}}")
    for i, (x, w, c) in enumerate([(388, 52, STEEL), (410, 48, BLUE), (388, 64, STEEL), (406, 52, BLUE)]):
        parts.append(f'<rect class="msg" x="{x}" y="{156 + i * 30}" width="{w}" height="18" rx="9" fill="{c}" '
                     f'style="animation-delay:{i * .9}s"/>')
    parts.append(T(423, 326, "ANDROID APP", "m", 10.5, STEEL, "middle", 1.5))
    # the link
    out = "M200 186Q288 70 372 186"
    back = "M372 214Q288 300 200 214"
    parts.append(f'<path d="{out}" stroke="#263a66" stroke-width="2" stroke-dasharray="3 6"/>')
    parts.append(f'<path d="{back}" stroke="#263a66" stroke-width="2" stroke-dasharray="3 6"/>')
    for k in range(3):
        parts.append(f'<circle r="4" fill="{ICE}"><animateMotion path="{out}" dur="2.4s" begin="{k * .8}s" repeatCount="indefinite"/></circle>')
        parts.append(f'<circle r="3" fill="{BLUE}"><animateMotion path="{back}" dur="2.4s" begin="{k * .8 + .4}s" repeatCount="indefinite"/></circle>')
    parts.append(T(286, 112, "ONE OPENAI-COMPATIBLE API", "m", 10.5, GREY, "middle", 1.5))
    return "".join(parts), "".join(css)


def art_sing(rnd):
    parts, css = [], []
    for k in range(5):
        y = 118 + k * 30
        parts.append(f'<path d="M32 {y}H508" stroke="{LINE}"/>')
    pts = [(32, 220), (80, 200), (120, 168), (170, 176), (210, 140), (260, 150), (300, 196),
           (350, 186), (390, 150), (440, 134), (508, 160)]

    def smooth(p, jitter=0.0):
        d = f"M{p[0][0]} {p[0][1] + rnd.uniform(-jitter, jitter):.0f}"
        for (x0, y0), (x1, y1) in zip(p, p[1:]):
            mx = (x0 + x1) / 2
            d += f"C{mx} {y0 + rnd.uniform(-jitter, jitter):.0f} {mx} {y1 + rnd.uniform(-jitter, jitter):.0f} {x1} {y1 + rnd.uniform(-jitter, jitter):.0f}"
        return d

    parts.append(f'<path d="{smooth(pts)}" stroke="{STEEL}" stroke-width="2" stroke-dasharray="2 6"/>')
    sung = smooth([(x, y + rnd.uniform(-6, 6)) for x, y in pts], 4)
    css.append(".tr{stroke-dasharray:900;animation:tr 7s linear infinite;}"
               "@keyframes tr{0%{stroke-dashoffset:900}85%{stroke-dashoffset:0}100%{stroke-dashoffset:0;opacity:0}}")
    parts.append(f'<path class="tr" d="{sung}" stroke="{ICE}" stroke-width="3" stroke-linecap="round"/>')
    css.append(".ph{animation:ph 7s linear infinite;}"
               "@keyframes ph{0%{transform:translateX(0)}85%{transform:translateX(476px)}100%{transform:translateX(476px);opacity:0}}")
    parts.append(f'<g class="ph"><path d="M32 100V272" stroke="{BLUE}" stroke-width="2"/><circle cx="32" cy="100" r="4" fill="{BLUE}"/></g>')
    words = ["the", "music", "follows", "you"]
    sizes = [text_width(w, "InterSB", 26) for w in words]
    gap = 16
    x = 270 - (sum(sizes) + gap * (len(words) - 1)) / 2
    for i, (w, s) in enumerate(zip(words, sizes)):
        name = f"wd{i}"
        a, b = 8 + i * 19, 8 + (i + 1) * 19
        css.append(f".{name}{{animation:{name} 7s linear infinite;}}"
                   f"@keyframes {name}{{0%,{a}%{{fill:{STEEL}}}{a + 1}%,{b}%{{fill:{WHITE}}}{b + 1}%,100%{{fill:#9fb3d8}}}}")
        parts.append(f'<text x="{x:.0f}" y="322" class="s {name}" font-size="26" fill="#9fb3d8">{esc(w)}</text>')
        x += s + gap
    return "".join(parts), "".join(css)


def art_voxel(rnd):
    parts, css = [], []
    tw, th, bh = 26, 13, 26
    ox, oy = 270, 178
    heights = [[3, 2, 1, 1, 1], [2, 1, 1, 0, 0], [1, 1, 0, 0, 0], [1, 0, 0, 0, 1], [1, 0, 0, 1, 2]]

    def cube(x, y, top, left, right, extra=""):
        return (f'<g{extra}><path d="M{x} {y}l{tw} {th}l{-tw} {th}l{-tw} {-th}Z" fill="{top}"/>'
                f'<path d="M{x - tw} {y + th}l{tw} {th}v{bh}l{-tw} {-th}Z" fill="{left}"/>'
                f'<path d="M{x + tw} {y + th}l{-tw} {th}v{bh}l{tw} {-th}Z" fill="{right}"/></g>')

    for i in range(5):
        for j in range(5):
            for k in range(heights[i][j] + 1):
                x, y = ox + (j - i) * tw, oy + (i + j) * th - k * bh
                parts.append(cube(x, y, "#2b4a86" if k else "#1b2d52", "#14213f", "#0d1730"))
    css.append(".lamp{animation:lamp 2.6s ease-in-out infinite alternate;}@keyframes lamp{to{opacity:.45}}")
    lx, ly = ox, oy + 3 * th
    parts.append(f'<circle class="lamp" cx="{lx}" cy="{ly + th}" r="62" fill="{AMBER}" opacity=".16"/>')
    parts.append(cube(lx, ly, "#ffd99a", AMBER, "#b9782a", ' class="lamp"'))
    # a ray bouncing from the camera to the lantern and off the wall
    ray = f"M56 110L{lx} {ly + th}L{ox - 4 * tw + 14} {oy + 20}"
    css.append(".ray{animation:ray 1.4s linear infinite;}@keyframes ray{to{stroke-dashoffset:-20}}")
    parts.append(f'<path class="ray" d="{ray}" stroke="{ICE}" stroke-opacity=".55" stroke-width="1.6" stroke-dasharray="4 6"/>')
    parts.append(f'<rect x="34" y="98" width="24" height="18" rx="3" stroke="{ICE}" stroke-width="1.6"/>'
                 f'<path d="M58 103l12 -6v20l-12 -6" stroke="{ICE}" stroke-width="1.6" stroke-linejoin="round"/>')
    parts.append(T(508, 108, "24 FPS · PATH TRACED", "m", 10.5, STEEL, "end", 2))
    return "".join(parts), "".join(css)


def art_remote(rnd):
    parts, css = [], []
    # phone with the big approve button
    parts.append(f'<rect x="56" y="112" width="118" height="214" rx="18" stroke="{ICE}" stroke-opacity=".6" stroke-width="2"/>')
    parts.append(T(115, 146, "RUN THIS?", "m", 11, SILVER, "middle", 1.5))
    css.append(".ok{transform-box:fill-box;transform-origin:center;animation:ok 2.4s ease-out infinite;}"
               "@keyframes ok{from{transform:scale(1);opacity:.7}to{transform:scale(1.7);opacity:0}}")
    parts.append(f'<circle class="ok" cx="115" cy="240" r="34" stroke="{ICE}" fill="none"/>')
    parts.append(f'<circle cx="115" cy="240" r="34" fill="{BLUE}"/>'
                 f'<path d="M100 240l10 11l20 -23" stroke="{WHITE}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>')
    # the PC and its allowlist
    parts.append(f'<rect x="318" y="146" width="190" height="132" rx="10" stroke="{ICE}" stroke-opacity=".6" stroke-width="2"/>')
    parts.append(f'<path d="M393 278v22M433 278v22M370 300h86" stroke="{ICE}" stroke-opacity=".6" stroke-width="2"/>')
    css.append(".ln{animation:ln 4.8s ease-in-out infinite;}@keyframes ln{0%,100%{opacity:.35}20%{opacity:1}45%{opacity:.35}}")
    for i, lab in enumerate(["backup.sh", "build.ps1", "lock_pc", "agent: ask"]):
        parts.append(f'<g class="ln" style="animation-delay:{i * 1.2}s">'
                     + T(336, 176 + i * 27, "> " + lab, "m", 12.5, ICE) + "</g>")
    link = "M184 204Q246 128 310 204"
    parts.append(f'<path d="{link}" stroke="#263a66" stroke-width="2" stroke-dasharray="3 6"/>')
    for k in range(3):
        parts.append(f'<circle r="4" fill="{ICE}"><animateMotion path="{link}" dur="2.4s" begin="{k * .8}s" repeatCount="indefinite"/></circle>')
    parts.append(f'<rect x="232" y="158" width="30" height="24" rx="5" fill="{BG}" stroke="{ICE}"/>'
                 f'<path d="M238 158v-7a9 9 0 0 1 18 0v7" stroke="{ICE}" stroke-width="2"/>')
    parts.append(T(247, 112, "END-TO-END ENCRYPTED", "m", 10.5, GREY, "middle", 1.5))
    return "".join(parts), "".join(css)


def art_floss(rnd):
    parts, css = [], []
    parts.append(f'<rect x="40" y="94" width="460" height="244" rx="12" fill="{BG}" stroke="#2b4170"/>')
    parts.append(f'<path d="M40 126H500" stroke="{LINE}"/>')
    for i in range(3):
        parts.append(f'<circle cx="{60 + i * 15}" cy="110" r="4" fill="{STEEL}"/>')
    parts.append(T(116, 114, "$ candyfloss wikipedia.org", "m", 11.5, ICE))
    css.append(".bl{animation:bl 5s ease-in-out infinite both;}"
               "@keyframes bl{0%{opacity:0}12%,88%{opacity:1}100%{opacity:0}}")
    blocks = [(56, 140, 428, 22, DEEP), (56, 174, 112, 148, "#14213f"), (182, 174, 180, 10, STEEL),
              (182, 194, 164, 10, STEEL), (182, 214, 172, 10, STEEL), (376, 174, 108, 66, BLUE),
              (182, 244, 146, 34, "#1b2d52"), (182, 292, 302, 10, STEEL), (182, 312, 240, 10, STEEL)]
    for i, (x, y, w, h, c) in enumerate(blocks):
        parts.append(f'<rect class="bl" x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="{c}" '
                     f'style="animation-delay:{i * .18:.2f}s"/>')
    for i in range(6):
        parts.append(f'<rect x="68" y="{190 + i * 21}" width="{rnd.randint(52, 88)}" height="7" rx="3" fill="{ICE}" opacity=".45"/>')
    parts.append(f'<path d="M418 192l26 15l-26 15Z" fill="{WHITE}"/>')
    css.append(".cur{animation:rec 1s steps(1) infinite;}")
    parts.append(f'<rect class="cur" x="306" y="103" width="7" height="14" fill="{ICE}"/>')
    return "".join(parts), "".join(css)


POSTERS = [
    dict(slug="cortex-council", starring="CHATGPT · GEMINI · CLAUDE · LOCAL MODELS", repo="Cortex-Council", title="CORTEX COUNCIL", genre="MULTI-AGENT · TS",
         tagline="An AI parliament. Models debate, an Architect approves, every step gets audited.",
         cta="tamper-evident log", art=art_council, glow=DEEP),
    dict(slug="quantaflow", starring="CLAUDE CODE · CODEX · OPENCODE · GEMINI", repo="QuantaFlow", title="QUANTAFLOW", genre="ORCHESTRATION · TS",
         tagline="A control room for AI agents. Many jobs, many harnesses, one approval gate.",
         cta='qf run demo "…"', art=art_quanta, glow="#2546b8"),
    dict(slug="heyagent", starring="CLAUDE · CODEX · GEMINI · OPENCODE · CLINE", repo="HeyAgent", title="HEYAGENT", genre="VOICE · PYTHON",
         tagline="Say “Hey Claude” and talk to your coding agents out loud. Local voices, no AI bill.",
         cta="pip install hey-agent", art=art_voice, glow="#1f5fd0"),
    dict(slug="cherrycolallm", starring="OLLAMA · LLAMA.CPP · LM STUDIO · AIRLLM", repo="CherryColaLLM", title="CHERRYCOLALLM", genre="LOCAL LLM · PYTHON",
         tagline="The model runtime under GraceOS, with Ollama, llama.cpp or LM Studio underneath.",
         cta="cherrycolallm chat", art=art_cherry, glow="#3a3fb8"),
    dict(slug="cloudspin", starring="TEXTUAL · MPV · YT-DLP · YOUR CITY'S SKY", repo="Cloudspin", title="CLOUDSPIN", genre="TUI · PYTHON",
         tagline="A terminal music player under a living sky that changes with the song.",
         cta="pipx install cloudspin", art=art_sky, glow="#1d4fae"),
    dict(slug="aci-engine", starring="SCENE VIEW · SPRITE PAINTER · AI AGENTS", repo="aci-engine", title="ACI ENGINE", genre="GAME ENGINE · JS",
         tagline="A game engine where everything on screen is a character in a grid.",
         cta="npx aci-engine", art=art_grid, glow=DEEP),
    dict(slug="hearthlight", starring="LM STUDIO · COMFYUI · WHISPER · TAILSCALE", repo="HearthLight", title="HEARTHLIGHT", genre="SELF-HOSTED AI · KOTLIN",
         tagline="Your own AI, running at home. One private API for your PC's models, plus an Android app.",
         cta="FastAPI · Compose", art=art_home, glow="#2a4fb0"),
    dict(slug="followsing", starring="DEMUCS · WHISPERX · WEB AUDIO · YOUR VOICE", repo="followsing", title="FOLLOWSING", genre="AUDIO DSP · REACT",
         tagline="Karaoke where the music follows the singer, not the other way round.",
         cta="Demucs · WhisperX", art=art_sing, glow="#2152b8"),
    dict(slug="voxfilm", starring="EMBREE · OPEN IMAGE DENOISE · FFMPEG", repo="voxfilm", title="VOXFILM", genre="RENDERER · C++",
         tagline="A path-traced renderer for voxel films. Write the shots in C++, get frames or an MP4.",
         cta="shots in C++", art=art_voxel, glow="#2546b8"),
    dict(slug="heyremote", starring="YOUR PHONE · YOUR PC · HEYAGENT", repo="HeyRemote", title="HEYREMOTE", genre="REMOTE · PYTHON",
         tagline="Run your PC's allowed scripts and AI agents from your phone. No cloud between.",
         cta="pip install heyremote", art=art_remote, glow="#1f5fd0"),
    dict(slug="candyfloss", starring="BLITZ · STYLO · TAFFY · PARLEY", repo="CandyFloss", title="CANDYFLOSS", genre="BROWSER · RUST",
         tagline="A memory-light terminal web browser with real page layout and no JavaScript.",
         cta="Windows · Linux", art=art_floss, glow="#3a3fb8"),
]


def poster(no, p):
    W, H, uid = 540, 720, "q"
    rnd = random.Random(p["slug"])
    defs, start, end = frame(W, H, uid, rx=18, top="#060b16", bottom="#02040a",
                             glow=(270, 190, 330, p["glow"], 0.55), grain=0.06)
    art, acss = p["art"](rnd)
    css = COMMON_CSS + acss

    # title: one line if it fits, else shrink, else two lines
    title, lines, size = p["title"], None, 94
    for s in (94, 86, 78):
        if text_width(title, "Bebas", s, 2) <= 476:
            lines, size = [title], s
            break
    if lines is None:
        lines, size = title.split(" ", 1), 84
    y = 372 + size * 0.7
    tnodes = ""
    for i, line in enumerate(lines):
        tnodes += T(32, round(y + i * size * 0.9), line, "d", size, WHITE, ls=2)
    last = y + (len(lines) - 1) * size * 0.9
    tsize = 27
    while True:
        tl = wrap(p["tagline"], "Inter", tsize, 476)
        lh = tsize * 1.36
        top = last + 50
        if top + (len(tl) - 1) * lh <= H - 128 or tsize <= 21:
            break
        tsize -= 1
    tag = "".join(T(32, round(top + i * lh), l, "b", tsize, SILVER) for i, l in enumerate(tl))

    star = p["starring"]
    sw0 = text_width("STARRING  ", "JBM", 11.5, 1.5)
    bill = T(32, H - 100, "STARRING", "m", 11.5, BLUE, ls=1.5) + T(32 + sw0, H - 100, star, "m", 11.5, GREY, ls=1.5)
    assert sw0 + text_width(star, "JBM", 11.5, 1.5) <= 476, star
    assert top + (len(tl) - 1) * lh <= H - 128, (p["slug"], len(tl))
    rated = (
        f'<rect x="32" y="{H - 60}" width="70" height="38" fill="none" stroke="{GREY}" stroke-width="1.4"/>'
        + T(67, H - 47, "RATED", "m", 8.5, GREY, "middle", 2)
        + T(67, H - 27, "OSS", "d", 21, WHITE, "middle", 2)
    )
    body = (
        start + art
        + T(32, 44, f"No. {no:02d}", "m", 14, GREY, ls=1)
        + T(W - 32, 44, p["genre"], "m", 12.5, BLUE, "end", 2.5)
        + tnodes + tag + bill
        + f'<path d="M32 {H - 78}H{W - 32}" stroke="{LINE}"/>'
        + rated
        + T(W - 32, H - 34, p["cta"], "m", 15.5, ICE, "end")
        + end
    )
    return svg(W, H, body, css, defs, f"{p['title'].title()}: {p['tagline']}")


# ═════════════════════════════════════════════════════════════════════════
# CAST & CREW (the stack)
# ═════════════════════════════════════════════════════════════════════════

CAST = [
    ("THE LEADS", "languages", [("python", "Python"), ("typescript", "TypeScript"), ("javascript", "JavaScript"),
                                 ("cplusplus", "C++"), ("openjdk", "Java"), ("kotlin", "Kotlin"), ("dart", "Dart"),
                                 ("gnubash", "Bash")]),
    ("THE BRAINS", "ai · ml", [("pytorch", "PyTorch"), ("tensorflow", "TensorFlow"), ("scikitlearn", "scikit-learn"),
                                ("opencv", "OpenCV"), ("keras", "Keras"), ("pandas", "pandas"), ("numpy", "NumPy"),
                                ("huggingface", "Hugging Face"), ("ollama", "Ollama")]),
    ("THE SET", "backend · apps", [("fastapi", "FastAPI"), ("django", "Django"), ("flask", "Flask"),
                                   ("nodedotjs", "Node.js"), ("react", "React"), ("vite", "Vite"),
                                   ("tailwindcss", "Tailwind"), ("threedotjs", "Three.js"), ("flutter", "Flutter")]),
    ("THE VAULT", "data · infra", [("postgresql", "PostgreSQL"), ("supabase", "Supabase"), ("mongodb", "MongoDB"),
                                   ("mysql", "MySQL"), ("qdrant", "Qdrant"), ("docker", "Docker"),
                                   ("vercel", "Vercel"), ("netlify", "Netlify"), ("cloudflare", "Cloudflare")]),
    ("THE LOT", "os · tooling", [("archlinux", "Arch"), ("linux", "Linux"), ("hyprland", "Hyprland"), ("qt", "Qt / QML"),
                                 ("git", "Git"), ("githubactions", "Actions"), ("jetpackcompose", "Compose"),
                                 ("android", "Android"), ("figma", "Figma")]),
]


def cast():
    W, uid = 1280, "c"
    row_h, top = 128, 118
    H = top + row_h * len(CAST) + 26
    defs, start, end = frame(W, H, uid, top="#060a14", bottom="#03050a",
                             glow=(640, 0, 700, DEEP, 0.35), grain=0.05)
    css = COMMON_CSS + ".ic{animation:fade 1s ease both;}"
    body = start
    body += f'<circle class="rec" cx="56" cy="60" r="5" fill="{RED}"/>'
    body += T(70, 65, "CAST & CREW", "m", 14, WHITE, ls=5)
    body += T(W - 56, 65, "IN ORDER OF APPEARANCE IN MY COMMITS", "m", 12.5, GREY, "end", 2)
    body += f'<path d="M56 88H{W - 56}" stroke="{LINE}"/>'
    pitch, x0 = 104, 300
    k = 0
    for r, (role, sub, items) in enumerate(CAST):
        y = top + r * row_h
        body += T(56, y + 46, role, "d", 40, WHITE, ls=2)
        body += T(56, y + 70, sub.upper(), "m", 11.5, BLUE, ls=3)
        for i, (slug, label) in enumerate(items):
            cx = x0 + i * pitch + pitch / 2
            g = (f'<rect x="{cx - 34}" y="{y + 4}" width="68" height="68" rx="16" fill="#0b1323" stroke="#18243e"/>'
                 + icon(ICONS[slug], cx - 19, y + 19, 38, SILVER))
            body += g
            body += T(cx, y + 98, label, "b", 13.5, GREY, "middle")
            k += 1
        if r < len(CAST) - 1:
            body += f'<path d="M56 {y + row_h - 8}H{W - 56}" stroke="#0f1729"/>'
    body += end
    return svg(W, H, body, css, defs, "Cast and crew: the languages, frameworks and tools I build with")


# ═════════════════════════════════════════════════════════════════════════
# END CREDITS
# ═════════════════════════════════════════════════════════════════════════

CREDITS = [
    ("WRITTEN, DIRECTED & DEBUGGED BY", "HARSH DABAS"),
    ("FILMED ON LOCATION IN", "[CLASSIFIED]"),
    ("CAMERAS", "MSI CROSSHAIR 16 HX  ·  ASUS TUF"),
    ("OPERATING SYSTEM", "GRACEOS (OBVIOUSLY)"),
    ("SOUNDTRACK", "PLAYING IN CLOUDSPIN"),
    ("CATERING", "CAFFEINE  ·  FREE TIERS  ·  LOCAL MODELS"),
    ("STUNT DOUBLES", "CLAUDE  ·  CODEX  ·  GEMINI"),
    ("CONTINUITY", "GIT REBASE"),
    ("SPECIAL THANKS", "EVERYONE WHO STARS A REPO"),
]


def footer():
    W, H, uid = 1280, 470, "f"
    defs, start, end = frame(W, H, uid, top="#03050a", bottom="#060b16",
                             glow=(640, 470, 620, DEEP, 0.45), grain=0.06)
    lh = 40
    roll_h = len(CREDITS) * lh
    win_top, win_bot = 170, 372
    css = COMMON_CSS + (
        f".roll{{animation:roll 26s linear infinite;}}"
        f"@keyframes roll{{0%{{transform:translateY(0)}}72%{{transform:translateY({-roll_h}px)}}"
        f"72.01%{{transform:translateY({win_bot - win_top}px)}}100%{{transform:translateY(0)}}}}"
        ".dot{animation:dot 1.6s ease-in-out infinite;}@keyframes dot{0%,100%{opacity:.15}40%{opacity:1}}"
    )
    defs += (
        f'<linearGradient id="fadeY" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000"/>'
        f'<stop offset=".22" stop-color="#fff"/><stop offset=".78" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>'
        f'<mask id="win"><rect x="0" y="{win_top}" width="{W}" height="{win_bot - win_top}" fill="url(#fadeY)"/></mask>'
    )
    tbc = "TO BE CONTINUED"
    tw = text_width(tbc, "Bebas", 104, 10)
    lines = ""
    for i, (role, name) in enumerate(CREDITS):
        y = win_top + 26 + i * lh
        lines += T(624, y, role, "m", 13.5, GREY, "end", 2)
        lines += T(656, y, name, "s", 17, WHITE, ls=1.5)
    body = (
        start
        + T(640 - 30, 128, tbc, "d", 104, WHITE, "middle", 10)
        + "".join(f'<rect class="dot" x="{610 + tw / 2 + 8 + k * 18:.0f}" y="116" width="10" height="12" fill="{ICE}" '
                  f'style="animation-delay:{k * .25:.2f}s"/>' for k in range(3))
        + f'<g mask="url(#win)"><g class="roll">{lines}</g></g>'
        + f'<path d="M560 {win_bot + 22}H720" stroke="{LINE}"/>'
        + T(640, win_bot + 54, "NO AGENTS WERE HARMED IN THE MAKING OF THIS PROFILE. SOME WERE MILDLY OVERWORKED.",
            "m", 11.5, STEEL, "middle", 1.5)
        + end
    )
    return svg(W, H, body, css, defs, "End credits. To be continued.")


# ═════════════════════════════════════════════════════════════════════════

def main():
    shot = ROOT / "assets" / "src" / "graceos-desktop.jpg"
    out = {
        "hero.svg": hero(),
        "premiere-graceos.svg": premiere(shot),
        "cast.svg": cast(),
        "end-credits.svg": footer(),
    }
    reels = [
        (1, "THE PREMIERE", "GRACEOS  ·  AN AI-NATIVE ARCH DISTRO"),
        (2, "NOW SHOWING", "AGENTS  ·  RUNTIMES  ·  TOOLS"),
        (3, "CAST & CREW", "THE STACK"),
        (4, "BOX OFFICE", "LIVE NUMBERS  ·  REDRAWN DAILY"),
    ]
    for n, t, c in reels:
        out[f"reel-{n:02d}.svg"] = divider(n, t, c)
    for i, p in enumerate(POSTERS, 1):
        out[f"poster-{p['slug']}.svg"] = poster(i, p)
    tickets = [
        ("portfolio", "PORTFOLIO", "harshdabas.is-a.dev", "globe"),
        ("linkedin", "LINKEDIN", "in/harsh-dabas", "in"),
        ("email", "EMAIL", "harshdabas1314@gmail.com", "mail"),
        ("leetcode", "LEETCODE", "u/Harsh3456D", "leetcode"),
        ("instagram", "INSTAGRAM", "@_not.too.harsh", "instagram"),
    ]
    for key, label, sub, g in tickets:
        out[f"ticket-{key}.svg"] = ticket(label, sub, g)
    for name, content in out.items():
        size = write(ASSETS / name, content)
        print(f"{name:28s} {size / 1024:7.1f} KB")


if __name__ == "__main__":
    main()
