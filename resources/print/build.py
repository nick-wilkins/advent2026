"""Builds the daily print packs: python3 resources/print/build.py [day ...]

Writes resources/print/day-NN.html and docs/meridian/print/day-NN.pdf.
Artwork lives in resources/print/art. Day 1 is hand-laid in day-01.html.
"""

import html
import math
import random
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PRINT = ROOT / "resources/print"
OUT = ROOT / "docs/meridian/print"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

NAVY = "#1d2d4f"
BLUE = "#2f5d8a"
ORANGE = "#c4581f"
RED_INK = "#9b2a22"

CSS = f"""
@import url('https://fonts.googleapis.com/css2?family=Caveat:wght@500;700&family=Cormorant+Garamond:wght@500;600;700&family=Special+Elite&display=block');
@page {{ size: A4; margin: 0; }}
* {{ box-sizing: border-box; }}
body {{ margin: 0; color: {NAVY}; font-family: 'Special Elite', monospace; }}
.sheet {{ width: 210mm; height: 297mm; padding: 10mm; position: relative; page-break-after: always; display: flex; flex-wrap: wrap; gap: 6mm; align-content: flex-start; justify-content: center; }}
.foot {{ position: absolute; bottom: 5mm; left: 10mm; right: 10mm; font: 7pt system-ui, sans-serif; color: #999; display: flex; justify-content: space-between; }}
.cut {{ outline: 0.15mm dashed #aaa; outline-offset: 1mm; position: relative; overflow: hidden; }}
.serif {{ font-family: 'Cormorant Garamond', serif; }}
.hand {{ font-family: 'Caveat', cursive; }}
.fig {{ position: relative; }}
.flow {{ display: block; width: 194mm; margin: 0 auto; page-break-before: always; text-align: left; font-size: 0; }}
.flow > .fig, .flow > .loose {{ display: inline-block; vertical-align: top; margin: 5mm 1.5mm 0; break-inside: avoid; page-break-inside: avoid; text-align: left; font-size: 11pt; }}
.flowhead {{ display: block; font: 600 8pt system-ui, sans-serif; color: #999; text-align: left; margin-bottom: 1mm; }}
@page flowpage {{ size: A4; margin: 8mm 10mm; }}
.flow {{ page: flowpage; }}
.fig > .figno {{ position: absolute; top: -4.2mm; left: 0; font: 600 7pt system-ui, sans-serif; color: #888; white-space: nowrap; }}
.parent {{ height: auto; min-height: 297mm; display: block; color: #222; font-family: Georgia, 'Apple Symbols', 'Segoe UI Symbol', serif; font-size: 9.5pt; line-height: 1.3; }}
.parent h1 {{ font-size: 17pt; margin: 0 0 2mm; }}
.parent h2 {{ font-size: 9.5pt; margin: 3mm 0 1mm; text-transform: uppercase; letter-spacing: .08em; color: #555; }}
.parent ol, .parent ul {{ margin: 0; padding-left: 6mm; }}
.parent li {{ margin-bottom: 1.2mm; }}
.parent .note {{ background: #f3efe4; padding: 3mm 4mm; border-radius: 2mm; }}
.parent table {{ border-collapse: collapse; margin-top: 1mm; font-size: 8.5pt; }}
.parent td, .parent th {{ border: 0.2mm solid #ccc; padding: 0.7mm 2mm; text-align: left; vertical-align: top; }}
.parent td:first-child {{ white-space: nowrap; }}
.codes {{ font: 700 16pt system-ui, sans-serif; letter-spacing: .1em; }}
.card {{ border: 0.6mm solid {NAVY}; padding: 5mm; display: flex; flex-direction: column; gap: 2.5mm; background: transparent; }}
.card.blue {{ border-color: {BLUE}; }}
.card.orange {{ border-color: {ORANGE}; }}
.card .inner {{ border: 0.25mm solid currentColor; padding: 4mm; height: 100%; display: flex; flex-direction: column; gap: 2.5mm; }}
.emblem {{ display: block; margin: 0 auto; }}
.banner {{ font-family: 'Cormorant Garamond', serif; font-weight: 700; text-transform: uppercase; letter-spacing: .12em; text-align: center; color: #f4ecd8; padding: 1.2mm 3mm; }}
.banner.navy {{ background: {NAVY}; }} .banner.blue {{ background: {BLUE}; }} .banner.orange {{ background: {ORANGE}; }}
.stamp {{ position: absolute; font-family: 'Cormorant Garamond', serif; font-weight: 700; letter-spacing: .1em; color: {RED_INK}; border: 0.6mm solid {RED_INK}; padding: .5mm 2mm; transform: rotate(-12deg); opacity: .85; }}
.letter {{ width: 128mm; height: 187mm; background: url(art/letterhead.jpg) center / 100% 100% no-repeat; padding: 62mm 15mm 21mm; font-size: 9pt; line-height: 5.9mm; }}
.letter.big {{ font-size: 12.5pt; line-height: 8mm; }}
.letter p {{ margin: 0 0 1.5mm; }}
.sign {{ font-family: 'Caveat', cursive; font-size: 22pt; }}
.ps {{ margin-top: 2mm; }}
.ps .line {{ display: inline-block; width: 85%; border-bottom: 0.3mm dotted {NAVY}; height: 6mm; vertical-align: bottom; }}
.mirror {{ transform: scaleX(-1); display: inline-block; }}
.label {{ border: 0.4mm solid {NAVY}; padding: 2.5mm 3.5mm; font-size: 9pt; display: flex; flex-direction: column; gap: 1mm; }}
.label .t {{ font-family: 'Cormorant Garamond', serif; font-weight: 700; font-size: 12pt; letter-spacing: .08em; text-transform: uppercase; }}
.rule {{ border-top: 0.3mm solid currentColor; margin: 1mm 0; }}
"""


def esc(text):
    return html.escape(text)


def emblem(mm):
    return f'<img class="emblem" src="art/emblem.png" style="width:{mm}mm">'


def foot(day, n, total, left, right=""):
    return f'<div class="foot"><span>Day {day} · sheet {n} of {total} · {esc(left)}</span><span>{esc(right)}</span></div>'


def sheet(day, n, total, paper, body, note=""):
    kind = "photo" if "photo" in paper else "card"
    return f'<section class="sheet" data-paper="{kind}">{body}{foot(day, n, total, paper + " · print at 100%", note)}</section>'


def parent_sheet(day, total, title, tonight, morning, codes=None, after=None, answers=None, needs=None, figures=None, ps=None, outbox=None):
    parts = [f"<h1>Day {day}: {esc(title)}</h1>",
             '<div class="note"><strong>Parent card. Do not leave out.</strong> Print from Preview at 100% / actual size, quality Best. '
             'Every printed item has a small grey <b>Fig.</b> number outside its cut line. Card pages come first; any photo pages come last (photo paper if you have it).</div>']
    flags = [f"<b>Write a P.S. tonight:</b> {ps}" if ps else "<b>Write a P.S. tonight:</b> no",
             f"<b>Outbox today:</b> {outbox}" if outbox else "<b>Outbox today:</b> no"]
    parts.append('<div style="margin-top:2mm">' + " &nbsp;·&nbsp; ".join(flags) + "</div>")
    if codes:
        rows = "".join(f"<tr><th>{esc(k)}</th><td class='codes'>{esc(v)}</td></tr>" for k, v in codes)
        parts.append(f"<h2>Padlock codes (set tonight)</h2><table>{rows}</table>")
    if figures:
        rows = "".join(f"<tr><td><b>Fig. {i}</b></td><td>{what}</td><td>{where}</td></tr>" for i, (what, where) in enumerate(figures, 1))
        parts.append(f"<h2>What's what</h2><table style='width:100%'><tr><th>Fig.</th><th>What it is</th><th>Where it goes</th></tr>{rows}</table>")
        FIGURE_ROWS[day] = len(figures)
    if needs:
        parts.append("<h2>Also need (not printed)</h2><ul>" + "".join(f"<li>{x}</li>" for x in needs) + "</ul>")
    parts.append("<h2>Tonight</h2><ol>" + "".join(f"<li>{x}</li>" for x in tonight) + "</ol>")
    parts.append("<h2>Morning</h2><ol>" + "".join(f"<li>{x}</li>" for x in morning) + "</ol>")
    if answers:
        parts.append("<h2>Answers</h2><ul>" + "".join(f"<li>{x}</li>" for x in answers) + "</ul>")
    if after:
        parts.append("<h2>Afterwards</h2><ul>" + "".join(f"<li>{x}</li>" for x in after) + "</ul>")
    return f'<section class="sheet parent">{"".join(parts)}{foot(day, 1, total, "plain paper", "parent card")}</section>'


FIGURE_ROWS = {}


def letter(paragraphs, big=False, sign="T.", ps=True):
    body = "".join(f"<p>{p}</p>" for p in paragraphs)
    ps_html = '<div class="ps">P.S. <span class="line"></span></div>' if ps else ""
    return f'<div class="letter cut{" big" if big else ""}">{body}<div class="sign">{esc(sign)}</div>{ps_html}</div>'


def padlock_tags():
    tag = lambda colour, name: (
        f'<div class="card cut {colour}" style="width:40mm;height:60mm;padding:3mm;color:{BLUE if colour == "blue" else ORANGE}">'
        f'<div class="inner" style="align-items:center;justify-content:center;text-align:center">'
        f'<div style="width:5mm;height:5mm;border:0.3mm solid currentColor;border-radius:50%"></div>'
        f'{emblem(18)}<div class="banner {colour}" style="font-size:9pt">{name}</div>'
        f'<div style="font-size:7pt">This lock answers to {name} alone.</div></div></div>')
    return tag("blue", "Agent Blue") + tag("orange", "Agent Orange")


NOISE = ["#e8343c", "#f05a5f", "#ff7a7a", "#d9262f", "#ff9a9a", "#f7a23b", "#ffc857", "#f2784b"]
CYAN = "#1fa3d6"


def scribble(rnd, w, h, count, spread, width):
    strokes = []
    for _ in range(count):
        x, y = rnd.uniform(-5, w + 5), rnd.uniform(-5, h + 5)
        pts = [f"{x:.1f},{y:.1f}"]
        for _ in range(rnd.randint(3, 6)):
            x += rnd.uniform(-spread, spread)
            y += rnd.uniform(-spread, spread)
            pts.append(f"{x:.1f},{y:.1f}")
        strokes.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="{rnd.choice(NOISE)}" stroke-width="{rnd.uniform(*width):.2f}" stroke-linecap="round" stroke-linejoin="round"/>')
    return "".join(strokes)


def hatch_defs(seed):
    return (f'<defs><pattern id="hatch{seed}" width="1.1" height="1.1" patternUnits="userSpaceOnUse" patternTransform="rotate(35)">'
            f'<rect width="0.85" height="1.1" fill="{CYAN}"/></pattern></defs>')


def red_noise(digits, width_mm, height_mm, seed, scale=1.0, title="", font="Arial Black, Arial, sans-serif"):
    """Blue digits that only read through a red lens: red/orange noise vanishes under red light, cyan turns dark.
    The noise crossing the digits is multiplied, never painted over them, so they stay whole through the lens."""
    rnd = random.Random(seed)
    w, h = width_mm, height_mm
    under = scribble(rnd, w, h, int(260 * scale), 7, (0.4, 1.3))
    decoys = "".join(
        f'<text x="{rnd.uniform(2, w - 8):.1f}" y="{rnd.uniform(10, h - 2):.1f}" font-size="{rnd.uniform(12, 24):.1f}" fill="{rnd.choice(NOISE)}" '
        f'font-family="Arial Black, Arial, sans-serif" font-weight="900" transform="rotate({rnd.uniform(-20, 20):.0f} {w / 2} {h / 2})">{rnd.randint(0, 9)}</text>'
        for _ in range(int(16 * scale)))
    size = h * 0.62
    gap = w / (len(digits) + 1)
    message = "".join(
        f'<text x="{gap * (i + 1):.1f}" y="{h * 0.72:.1f}" font-size="{size:.1f}" text-anchor="middle" fill="url(#hatch{seed})" '
        f'font-family="{font}" font-weight="900">{esc(d)}</text>'
        for i, d in enumerate(digits))
    over = scribble(rnd, w, h, int(260 * scale), 6, (0.4, 1.2))
    blue_noise = []
    for _ in range(int(300 * scale)):
        x, y = rnd.uniform(0, w), rnd.uniform(0, h)
        a = rnd.uniform(0, math.pi)
        length = rnd.uniform(1.5, 5)
        blue_noise.append(f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{x + length * math.cos(a):.1f}" y2="{y + length * math.sin(a):.1f}" stroke="{CYAN}" stroke-width="{rnd.uniform(0.2, 0.35):.2f}" stroke-linecap="round"/>')
    return (f'<svg viewBox="0 0 {w} {h}" width="{w}mm" height="{h}mm" xmlns="http://www.w3.org/2000/svg">{hatch_defs(seed)}'
            f'{under}{decoys}{message}{"".join(blue_noise)}<g style="mix-blend-mode:multiply">{over}</g></svg>')


def red_noise_text(lines, width_mm, height_mm, seed, size=7.0):
    rnd = random.Random(seed)
    w, h = width_mm, height_mm
    under = scribble(rnd, w, h, 480, 6, (0.4, 1.2))
    top = (h - len(lines) * size * 1.3) / 2 + size
    text = "".join(
        f'<text x="{w / 2:.1f}" y="{top + i * size * 1.3:.1f}" font-size="{size}" text-anchor="middle" fill="{CYAN}" font-family="Caveat" font-weight="700">{esc(line)}</text>'
        for i, line in enumerate(lines))
    over = scribble(rnd, w, h, 520, 5, (0.4, 1.1))
    dashes = []
    for _ in range(260):
        x, y = rnd.uniform(0, w), rnd.uniform(0, h)
        a = rnd.uniform(0, math.pi)
        length = rnd.uniform(1, 3)
        dashes.append(f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{x + length * math.cos(a):.1f}" y2="{y + length * math.sin(a):.1f}" stroke="{CYAN}" stroke-width="0.22" stroke-linecap="round"/>')
    return (f'<svg viewBox="0 0 {w} {h}" width="{w}mm" height="{h}mm" xmlns="http://www.w3.org/2000/svg">'
            f'{under}{text}{"".join(dashes)}<g style="mix-blend-mode:multiply">{over}</g></svg>')


def specimen(ring_text, size_mm, font_mm, colour):
    u = 10
    r = size_mm * u / 2
    rose = []
    for i in range(16):
        a = math.radians(i * 22.5 - 90)
        long = r * (0.62 if i % 4 == 0 else 0.42 if i % 2 == 0 else 0.3)
        tip = (r + long * math.cos(a), r + long * math.sin(a))
        left = (r + r * 0.07 * math.cos(a - math.pi / 2), r + r * 0.07 * math.sin(a - math.pi / 2))
        right = (r + r * 0.07 * math.cos(a + math.pi / 2), r + r * 0.07 * math.sin(a + math.pi / 2))
        fill = NAVY if i % 2 == 0 else "none"
        rose.append(f'<polygon points="{left[0]:.1f},{left[1]:.1f} {tip[0]:.1f},{tip[1]:.1f} {right[0]:.1f},{right[1]:.1f} {r},{r}" fill="{fill}" stroke="{NAVY}" stroke-width="2.5"/>')
    rings = "".join(f'<circle cx="{r}" cy="{r}" r="{r * k:.1f}" fill="none" stroke="{NAVY}" stroke-width="{w * u}"/>' for k, w in [(0.97, .5), (0.92, .2), (0.8, .2), (0.7, .35)])
    hatch = "".join(f'<line x1="{r + r * 0.71 * math.cos(math.radians(d)):.1f}" y1="{r + r * 0.71 * math.sin(math.radians(d)):.1f}" x2="{r + r * 0.79 * math.cos(math.radians(d)):.1f}" y2="{r + r * 0.79 * math.sin(math.radians(d)):.1f}" stroke="{NAVY}" stroke-width="1.5"/>' for d in range(0, 360, 3))
    text_r = r * 0.86
    size = font_mm * u
    chars = list(ring_text)
    step = 348 / len(chars)
    letters = []
    for i, ch in enumerate(chars):
        if ch == " ":
            continue
        deg = 6 + i * step
        a = math.radians(deg - 90)
        x, y = r + text_r * math.cos(a), r + text_r * math.sin(a)
        upright = ch.isdigit() and font_mm >= 1.8
        turn = 0 if upright else deg
        letters.append(f'<text x="{x:.1f}" y="{y:.1f}" transform="rotate({turn:.2f} {x:.1f} {y:.1f})" text-anchor="middle" dominant-baseline="central">{esc(ch)}</text>')
    small = font_mm < 1.8
    font = "Menlo, Courier New, monospace" if small else "Special Elite"
    sy = r - text_r
    star = (f'<polygon fill="{colour}" points="' + " ".join(
        f"{r + (size * 0.9 if k % 2 == 0 else size * 0.38) * math.cos(math.radians(k * 36 - 90)):.1f},{sy + (size * 0.9 if k % 2 == 0 else size * 0.38) * math.sin(math.radians(k * 36 - 90)):.1f}"
        for k in range(10)) + '"/>')
    return (f'<svg viewBox="0 0 {size_mm * u} {size_mm * u}" width="{size_mm}mm" height="{size_mm}mm" xmlns="http://www.w3.org/2000/svg">'
            f'{rings}{hatch}{"".join(rose)}'
            f'<g font-size="{size}" font-family="{font}" font-weight="{700 if small else 400}" fill="{"#000" if small else NAVY}">{"".join(letters)}</g>'
            f'{star}</svg>')


def fingerprint(seed, kind, size_mm=34, colour="#1c1c1c"):
    rnd = random.Random(seed)
    c = size_mm / 2
    paths = []
    for i in range(1, 22):
        rx = i * (0.78 if kind == "whorl" else 0.9)
        ry = i * (1.02 if kind == "whorl" else 0.8)
        start = rnd.uniform(0, 60)
        if kind == "whorl":
            sweep = 360 - rnd.uniform(25, 70)
        else:
            start, sweep = 200 + rnd.uniform(-8, 8), 300 + rnd.uniform(-15, 15)
        pts = []
        steps = 90
        for s in range(steps + 1):
            t = math.radians(start + sweep * s / steps)
            wobble = 1 + 0.035 * math.sin(t * 3 + seed) + 0.02 * math.sin(t * 7 + i)
            x = c + rx * wobble * math.cos(t) + (i * 0.12 if kind == "loop" else 0)
            y = c + ry * wobble * math.sin(t) - (i * 0.25 if kind == "loop" else 0)
            pts.append(f"{x:.2f},{y:.2f}")
        paths.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="{colour}" stroke-width="0.5" stroke-linecap="round" opacity="{rnd.uniform(.7, .95):.2f}"/>')
    for _ in range(14):
        x, y = c + rnd.uniform(-c * .7, c * .7), c + rnd.uniform(-c * .8, c * .8)
        paths.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{rnd.uniform(.3, .7):.2f}" fill="#f4ecd8"/>')
    return (f'<svg viewBox="0 0 {size_mm} {size_mm * 1.25}" width="{size_mm}mm" height="{size_mm * 1.25}mm" xmlns="http://www.w3.org/2000/svg">'
            f'<defs><clipPath id="fp{seed}"><ellipse cx="{c}" cy="{c * 1.15}" rx="{c * .82}" ry="{c * 1.12}"/></clipPath></defs>'
            f'<g clip-path="url(#fp{seed})" transform="translate(0,{c * .15})">{"".join(paths)}</g></svg>')


def simple_card(colour, title, body, width=90, height=None, stamp=None, banner_colour=None):
    style = f"width:{width}mm;" + (f"height:{height}mm;" if height else "")
    stamp_html = f'<div class="stamp" style="top:6mm;right:5mm;font-size:9pt">{esc(stamp)}</div>' if stamp else ""
    return (f'<div class="card cut {colour}" style="{style}color:{NAVY}">{stamp_html}<div class="inner">'
            f'{emblem(16)}<div class="banner {banner_colour or colour if colour != "plain" else "navy"}" style="font-size:10pt">{title}</div>{body}</div></div>')


def biscuit_card(number, country, biscuit, score, note):
    return (f'<div class="card cut" style="width:85mm;height:55mm;padding:3mm"><div class="inner" style="gap:1mm">'
            f'<div class="serif" style="font-weight:700;font-size:11pt;letter-spacing:.1em;text-align:center">THE THISTLEWICK BISCUIT RANKINGS</div>'
            f'<div style="text-align:center;font-size:8pt">Entry No. {number}</div><div class="rule"></div>'
            f'<div style="font-size:10pt"><b>Country:</b> {esc(country)}<br><b>Biscuit:</b> {esc(biscuit)}<br><b>Score:</b> {esc(score)}</div>'
            f'<div class="hand" style="font-size:14pt;line-height:1">{esc(note)}</div></div></div>')


def number_figures(sections):
    from html.parser import HTMLParser
    count = 0
    numbered = []
    for section in sections:
        if 'class="sheet parent"' in section:
            numbered.append(section)
            continue
        start = section.index(">") + 1
        end = section.rindex('<div class="foot">')
        body = section[start:end]
        spans = []

        class Top(HTMLParser):
            depth = 0
            current = None

            def pos(self):
                line, col = self.getpos()
                return sum(len(x) for x in body.splitlines(True)[:line - 1]) + col

            def handle_starttag(self, tag, attrs):
                if tag in ("img", "br", "input", "hr"):
                    if self.depth == 0:
                        spans.append((self.pos(), self.pos() + len(self.get_starttag_text()), self.get_starttag_text()))
                    return
                if self.depth == 0:
                    self.current = (self.pos(), self.get_starttag_text())
                self.depth += 1

            def handle_startendtag(self, tag, attrs):
                if self.depth == 0:
                    spans.append((self.pos(), self.pos() + len(self.get_starttag_text()), self.get_starttag_text()))

            def handle_endtag(self, tag):
                if tag in ("img", "br", "input", "hr"):
                    return
                self.depth -= 1
                if self.depth == 0 and self.current:
                    close = body.index(f"</{tag}>", self.pos()) + len(f"</{tag}>")
                    spans.append((self.current[0], close, self.current[1]))
                    self.current = None

        Top(convert_charrefs=False).feed(body)
        out, last = [], 0
        for a, b, tag in spans:
            out.append(body[last:a])
            piece = body[a:b]
            if "cut" in tag or "data-fig" in tag:
                count += 1
                piece = f'<div class="fig"><span class="figno">Fig. {count}</span>{piece}</div>'
            out.append(piece)
            last = b
        out.append(body[last:])
        numbered.append(section[:start] + "".join(out) + section[end:])
    return numbered, count


def flow_sections(day, sections):
    import re as _re
    groups = {"card": [], "photo": []}
    out = []
    for section in sections:
        match = _re.match(r'<section class="sheet" data-paper="(\w+)">', section)
        if not match:
            out.append(section)
            continue
        body = section[match.end():section.rindex('<div class="foot">')]
        groups[match.group(1)].append(body)
    labels = {"card": "Cream card (letters and notes can be plain paper)", "photo": "Photo paper (or cream card)"}
    for kind in ("card", "photo"):
        if groups[kind]:
            items = "".join(groups[kind])
            out.append(f'<section class="flow">{items}</section>')
    return out


def page(title, sections):
    return (f'<!doctype html><html lang="en-GB"><head><meta charset="utf-8"><title>{esc(title)}</title>'
            f'<style>{CSS}</style></head><body>{"".join(sections)}</body></html>')


# ---------------------------------------------------------------- days

def day02():
    total = 5
    blue_letter = letter([
        "Agent Blue,",
        "Your oath arrived safely. The Order is honoured.",
        "The basket holds our <b>Field Kit</b>. Two agents, one kit: look after it together.",
        "Also enclosed: the Order's <b>Atlas</b>. Every scroll on its map is a place the Order has been. Some I have visited twice. One I fell off.",
        "Your first test with the kit: the card marked SPECIMEN hides three tiny numbers. Use the magnifying glass. Start at the star and read clockwise.",
        "Your three numbers open the BLUE lock. Agent Orange's open the other. Neither works alone.",
    ])
    orange_letter = letter([
        "Agent Orange,",
        "I got your oath. Thank you!",
        "Look at your SPECIMEN card.",
        "Find 3 tiny numbers.",
        "Use the magnifying glass.",
        "Start at the star. Go round.",
        "Your numbers open the ORANGE lock.",
    ], big=True)
    blue_spec = specimen("THE ORDER OF THE LOST MERIDIAN · SPECIMEN 4 · TWO MUST TRAVEL · 1 · TWO MUST FIND · TWO MUST KEEP · 7 · OMNIS VIA DOMUM DUCIT · THE ORDER OF THE LOST MERIDIAN · TWO MUST TRAVEL · TWO MUST FIND · TWO MUST KEEP · OMNIS VIA DOMUM DUCIT ·", 78, 1.3, BLUE)
    orange_spec = specimen("LOOK · CLOSELY · 2 · AGENT · ORANGE · 8 · LOOK · CLOSELY · 3 · THE · LOST · MERIDIAN · ", 78, 2.1, ORANGE)
    spec_card = lambda colour, svg, who: (
        f'<div class="card cut {colour}" style="width:92mm;color:{NAVY}"><div class="inner" style="align-items:center">'
        f'<div class="banner {colour}" style="font-size:10pt;width:100%">Specimen · {who}</div>{svg}'
        f'<div style="font-size:7.5pt;text-align:center">Order Field Kit · Exercise 1 · magnification required</div></div></div>')
    kit_tag = simple_card("plain", "Order Field Kit", '<div style="text-align:center;font-size:9pt">Property of Agent Blue <i>and</i> Agent Orange.<br>Shared equipment. Handle with care.<br>Do not shine the lamp in anyone&#39;s eyes.</div>', width=70)
    atlas_note = simple_card("plain", "The Order's Atlas", '<div style="font-size:9pt">Every scroll on this map marks a place the Order has been, and a story the Keepers carried home.<br><br>Keep it in the basket. You will need it.</div><div class="sign" style="font-size:16pt">T.</div>', width=70)
    box_note = simple_card("plain", "Field mirrors", '<div style="font-size:10pt;text-align:center">Every explorer needs to see behind them.<br>One each. Keep them in your journal.</div><div class="sign" style="font-size:16pt;text-align:center">T.</div>', width=80)
    return [
        parent(2, total),
        sheet(2, 2, total, "cream card", blue_letter, "Agent Blue's letter"),
        sheet(2, 3, total, "cream card", orange_letter, "Agent Orange's letter"),
        sheet(2, 4, total, "cream card", spec_card("blue", blue_spec, "Agent Blue") + spec_card("orange", orange_spec, "Agent Orange") + padlock_tags(), "Specimen cards · padlock tags (keep all month)"),
        sheet(2, 5, total, "cream card", kit_tag + atlas_note + box_note, "Kit tag · Atlas note · box note"),
    ]


def day03():
    total = 4
    mirror = lambda colour, text, size: (
        f'<div class="card cut {colour}" style="width:92mm;height:62mm;color:{NAVY}"><div class="inner" style="align-items:center;justify-content:center">'
        f'<div class="banner {colour}" style="font-size:9pt;width:100%"><span class="mirror">Read me in a mirror</span></div>'
        f'<div class="mirror" style="font-size:{size}pt;text-align:center;line-height:1.25">{text}</div></div></div>')
    seal = (f'<div class="card cut" style="width:120mm;height:42mm;border-color:{RED_INK};color:{RED_INK}"><div class="inner" style="justify-content:center;text-align:center">'
            f'<div class="hand" style="font-size:20pt;line-height:1.05">Sealed by R.A.<br>To be opened by Agent Blue and Agent Orange together,<br>and only when I say.</div></div></div>')
    parcel_label = simple_card("plain", "Do not open", '<div style="text-align:center;font-size:11pt">To Agent Blue<br>and Agent Orange</div><div class="hand" style="text-align:center;font-size:15pt">by hand</div>', width=80, stamp="FRAGILE")
    peek = (f'<div class="card cut" style="width:95mm;height:55mm;color:{NAVY}"><div class="inner" style="justify-content:center;text-align:center">'
            f'<div class="hand" style="font-size:19pt;line-height:1.1">I knew you&#39;d peek.<br>I would have too.<br>Close it up and wait for my signal.<br>R.A.</div></div></div>')
    inner = (f'<div class="card cut" style="width:95mm;height:40mm;color:{NAVY}"><div class="inner" style="justify-content:center;text-align:center">'
             f'<div class="serif" style="font-size:14pt;font-weight:700">FOR THE KEEPERS</div><div class="hand" style="font-size:16pt">Not yet.</div></div></div>')
    bag = lambda colour, text: (f'<div class="label cut" style="width:62mm;border-color:{BLUE if colour == "blue" else ORANGE}">'
                                f'<div class="t">Evidence</div><div>Item: {text}</div><div>Recovered by: Agent {colour.title()}</div><div>Case: The Study, 28 Nov</div></div>')
    return [
        parent(3, total),
        sheet(3, 2, total, "cream card", mirror("blue", "LOOK UNDER<br>THE SOFA<br>CUSHIONS", 26) + mirror("orange", "IN THE<br>FRIDGE", 40) + bag("blue", "Photograph, study window") + bag("orange", "Photograph, case lock"), "Mirror cards · evidence labels"),
        sheet(3, 3, total, "cream card", seal + parcel_label + peek + inner, "Parcel seal · label · inside notes (keep inside until Day 17)"),
        sheet(3, 4, total, "photo paper or cream card", '<img class="cut" src="art/photo-day03-window.jpg" style="width:152.4mm"><img class="cut" src="art/photo-day03-case-lock.jpg" style="width:152.4mm">', "Photographs 6 x 4 in · window (Blue) · case lock (Orange)"),
    ]


def day04():
    total = 4
    frame = lambda colour, name: (
        f'<div class="card cut {colour}" style="width:70mm;height:90mm;color:{NAVY}"><div class="inner" style="align-items:center;text-align:center">'
        f'<div class="banner {colour}" style="font-size:9pt;width:100%">{name}</div>'
        f'<div style="width:54mm;height:54mm;border:0.6mm solid {NAVY};display:flex;align-items:center;justify-content:center;font:7pt system-ui;color:#999">cut out this square,<br>glue the red lens behind</div>'
        f'<div style="font-size:8pt">Thistlewick lens, 1976<br>Agent Red issue</div></div></div>')
    blue_letter = letter([
        "Agent Blue,",
        "Enclosed: my old lenses. Red, because in 1976 I was <b>Agent Red</b>. I was six. I wore them everywhere, including the bath.",
        "Red lenses see what ordinary eyes cannot. Hold yours over the scribbled card and look for the blue numbers hiding underneath.",
        "Blue lock, as before.",
        "There is something in the box from my travels. Score it honestly.",
    ])
    orange_letter = letter([
        "Agent Orange,",
        "These are my old red lenses.",
        "Hold yours over the messy card.",
        "Numbers will appear!",
        "They open the ORANGE lock.",
    ], big=True)
    card = lambda colour, digits, seed: (
        f'<div class="card cut {colour}" style="width:92mm;color:{NAVY}"><div class="inner" style="align-items:center">'
        f'<div class="banner {colour}" style="font-size:9pt;width:100%">Intercepted · Agent {colour.title()}</div>'
        f'{red_noise(digits, 78, 46, seed)}<div style="font-size:7.5pt">View through a red lens</div></div></div>')
    return [
        parent(4, total),
        sheet(4, 2, total, "cream card", blue_letter, "Agent Blue's letter"),
        sheet(4, 3, total, "cream card", orange_letter, "Agent Orange's letter"),
        sheet(4, 4, total, "cream card", frame("blue", "Agent Blue") + frame("orange", "Agent Orange") + card("blue", "952", 4) + card("orange", "614", 5) + biscuit_card(1, "Scotland", "Shortbread", "8 out of 10", "Humphrey ate the rest."), "Lens frames · red-noise cards · biscuit card"),
    ]


def day05():
    total = 5
    header = (f'<div class="cut" style="width:190mm;height:45mm;border:0.8mm solid {NAVY};display:flex;align-items:center;justify-content:center;gap:8mm">'
              f'{emblem(32)}<div style="text-align:center"><div class="serif" style="font-size:30pt;font-weight:700;letter-spacing:.12em">INCIDENT BOARD</div>'
              f'<div style="font-size:11pt">Case: The Meridian Stone · Opened 5 December</div></div>{emblem(32)}</div>')
    box_label = (f'<div class="cut" style="width:150mm;height:70mm;border:0.8mm solid {NAVY};padding:6mm;position:relative">'
                 f'<div class="stamp" style="top:8mm;right:8mm;font-size:16pt">EVIDENCE</div>'
                 f'<div class="serif" style="font-size:26pt;font-weight:700">STUDY, 28 NOV</div>'
                 f'<div style="font-size:11pt;margin-top:3mm">Sealed at the scene by Prof. A. Thistlewick.<br>To be opened by Agents Blue and Orange only.<br>Tape off the scene before opening.</div></div>')
    case_file = lambda colour, lines: simple_card(colour, f"Case file · Agent {colour.title()}", f'<div style="font-size:{9 if colour == "blue" else 12}pt;line-height:1.6">{lines}</div>', width=92, height=95)
    chart_rows = "".join(f"<tr><td>{l} cm</td><td>about {h}</td></tr>" for l, h in [(22, "1.45 m"), (24, "1.55 m"), (26, "1.65 m"), (27, "1.70 m"), (28, "1.75 m"), (30, "1.85 m"), (32, "1.95 m")])
    chart = simple_card("plain", "Footprint to height", f'<div style="font-size:9pt">Measure the footprint from heel to toe.<table style="width:100%;margin-top:2mm;border-collapse:collapse">{chart_rows}</table></div>', width=70)
    lifted = (f'<div class="card cut" style="width:70mm;color:{NAVY}"><div class="inner" style="align-items:center">'
              f'<div class="banner navy" style="font-size:9pt;width:100%">Lifted print</div><img src="art/print-lifted.jpg" style="width:38mm;mix-blend-mode:multiply">'
              f'<div style="font-size:8pt;text-align:center">Recovered from the glass case<br>28 November · not yet identified</div></div></div>')
    bag = lambda colour, text: (f'<div class="label cut" style="width:62mm;border-color:{BLUE if colour == "blue" else ORANGE}">'
                                f'<div class="t">Evidence</div><div>Item: {text}</div><div>Recovered by: Agent {colour.title()}</div><div>Case: The Study, 28 Nov</div></div>')
    return [
        parent(5, total),
        sheet(5, 2, total, "cream card or plain paper", header + box_label, "Incident Board header · evidence box label"),
        sheet(5, 3, total, "cream card",
              case_file("blue", "Find: one footprint.<br>Measure: heel to toe.<br>Your evidence bag holds something lifted from the case. Pin it on the board.<br>Question: who has been here?")
              + case_file("orange", "Find the footprint.<br>Measure how wide.<br>Open your evidence bag.<br>Pin it on the board.")
              + chart + lifted, "Case files · footprint chart · lifted print"),
        sheet(5, 4, total, "cream card", bag("blue", "Lifted fingerprint") + bag("orange", "Torn photograph, piece 1"), "Evidence labels"),
        sheet(5, 5, total, "photo paper", jaipur_sheet(), "Jaipur 1984: print once, tear into three · back label for the middle piece"),
    ]


def jaipur_sheet():
    ticks = "".join(
        f'<div style="position:absolute;left:{x}%;top:-4mm;height:3mm;border-left:0.3mm solid #999"></div>'
        f'<div style="position:absolute;left:{x}%;bottom:-4mm;height:3mm;border-left:0.3mm solid #999"></div>'
        for x in (28, 64.5))
    photo = (f'<div data-fig style="position:relative;width:180mm;margin-top:6mm">{ticks}'
             f'<img src="art/photo-jaipur-1984.jpg" style="width:180mm;display:block"></div>')
    back = (f'<div class="cut" style="width:62mm;height:56mm;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:1mm">'
            f'<div class="hand" style="font-size:20pt;line-height:1">T. &amp; R.A.</div><div class="hand" style="font-size:16pt;line-height:1">Jaipur, 1984</div>'
            f'<img src="art/print-lifted.jpg" style="width:20mm;opacity:.55;mix-blend-mode:multiply;transform:rotate(-8deg)"></div>')
    note = ('<div style="width:180mm;font:9pt Georgia,serif;color:#444">Tear by hand from tick to tick. '
            'Left piece: Orange, Day 5. Right piece: Blue, Day 9. Middle piece: Day 12, with the label below glued to its back '
            '(the smudged print matches the lifted print from Day 5).</div>')
    return photo + note + back


def day06():
    total = 5
    blue_letter = letter([
        "Agent Blue,",
        "I have been accused, by Humphrey, of being the thief. Ridiculous. To rule me out, enclosed is my own fingerprint.",
        "Compare three prints: yours, mine, and the one lifted from the case. Then answer the evidence form. Each answer has a number.",
        "Blue lock.",
        "Once the box is open, ring me. Well. I'll ring you.",
    ])
    orange_letter = letter([
        "Agent Orange,",
        "Here is MY fingerprint.",
        "Is it the same as the one from the case?",
        "Answer the 3 questions.",
        "Each answer has a number.",
    ], big=True)
    prof_print = (f'<div class="card cut" style="width:70mm;color:{NAVY}"><div class="inner" style="align-items:center">'
                  f'<div class="banner navy" style="font-size:9pt;width:100%">Prof. A. Thistlewick</div><img src="art/print-professor.jpg" style="width:38mm;mix-blend-mode:multiply">'
                  f'<div style="font-size:8pt;text-align:center">Right thumb · taken under protest</div></div></div>')

    def form(colour, questions, size):
        rows = ""
        for q, options in questions:
            opts = " ".join(f'<span style="display:inline-block;border:0.3mm solid {NAVY};border-radius:2mm;padding:0.5mm 2.5mm;margin:1mm 1.5mm 0 0">{o}</span>' for o in options)
            rows += f'<div style="margin-bottom:3mm"><div>{q}</div><div>{opts}</div></div>'
        return simple_card(colour, f"Evidence form · Agent {colour.title()}", f'<div style="font-size:{size}pt">{rows}<div style="font-size:8pt">Circle one answer each. The numbers, in order, open your lock.</div></div>', width=92)

    blue_form = form("blue", [
        ("1. Was the study window forced?", ["Yes 4", "No 7"]),
        ("2. Was the case lock forced?", ["Yes 9", "No 3"]),
        ("3. Does the lifted print match the Professor?", ["Yes 2", "No 8"]),
    ], 10)
    orange_form = form("orange", [
        ("1. Was the window broken? 🪟", ["Yes 6", "No 1"]),
        ("2. Was the lock broken? 🔒", ["Yes 9", "No 2"]),
        ("3. Same fingerprint as the Professor? 👆", ["Yes 3", "No 5"]),
    ], 13)
    ra_lines = ["Good. You found the first door.", "He'll say I'm a thief. Let him.", "Keep going, both of you. Together.", "R.A."]
    ra_svg = red_noise_text(ra_lines, 136, 78, 66, size=9)
    ra_note = (f'<div class="card cut" style="width:150mm;color:{NAVY}"><div class="inner" style="align-items:center">'
               f'{ra_svg}'
               f'<div style="font-size:7.5pt">Found inside the box. Nobody put it there. Use a red lens.</div></div></div>')
    outbox = lambda colour: simple_card(colour, "The Outbox", f'<div style="font-size:{10 if colour == "blue" else 13}pt">Question from the Professor:<br><b>Who do you think R.A. is?</b></div><div style="height:30mm;border:0.3mm dashed {NAVY};margin-top:2mm"></div><div style="font-size:8pt">Return to the basket tonight.</div>', width=92)
    return [
        parent(6, total),
        sheet(6, 2, total, "cream card", blue_letter, "Agent Blue's letter"),
        sheet(6, 3, total, "cream card", orange_letter, "Agent Orange's letter"),
        sheet(6, 4, total, "cream card", blue_form + orange_form + prof_print, "Evidence forms · the Professor's print"),
        sheet(6, 5, total, "cream card", ra_note + outbox("blue") + outbox("orange"), "R.A.'s first note · Outbox slips"),
    ]


SYMBOLS = ["◆", "▲", "●", "■", "★", "✚", "☾", "☀", "♥", "⚓"]


def cipher_outer(colour):
    size, r = 110, 55
    marks = []
    for i, sym in enumerate(SYMBOLS):
        a = math.radians(i * 36 - 90)
        x, y = r + 46 * math.cos(a), r + 46 * math.sin(a)
        marks.append(f'<text x="{x:.2f}" y="{y + 3.2:.2f}" font-size="9" text-anchor="middle" fill="{NAVY}" font-family="Apple Symbols, Segoe UI Symbol, sans-serif">{sym}</text>')
        a2 = math.radians(i * 36 - 90 + 18)
        marks.append(f'<line x1="{r + 40 * math.cos(a2):.2f}" y1="{r + 40 * math.sin(a2):.2f}" x2="{r + 53 * math.cos(a2):.2f}" y2="{r + 53 * math.sin(a2):.2f}" stroke="{NAVY}" stroke-width="0.3"/>')
    return (f'<svg viewBox="0 0 {size} {size}" width="{size}mm" height="{size}mm" xmlns="http://www.w3.org/2000/svg">'
            f'<circle cx="{r}" cy="{r}" r="54" fill="none" stroke="{colour}" stroke-width="1.2"/>'
            f'<circle cx="{r}" cy="{r}" r="40" fill="none" stroke="{NAVY}" stroke-width="0.3" stroke-dasharray="1,1"/>'
            f'{"".join(marks)}<circle cx="{r}" cy="{r}" r="0.9" fill="{NAVY}"/>'
            f'<text x="{r}" y="{r + 14}" font-size="3" text-anchor="middle" fill="#999" font-family="system-ui">split pin here</text></svg>')


def cipher_inner(colour):
    size, r = 80, 40
    marks = []
    for d in range(10):
        a = math.radians(d * 36 - 90)
        marks.append(f'<text x="{r + 31 * math.cos(a):.2f}" y="{r + 31 * math.sin(a) + 3:.2f}" font-size="8.5" text-anchor="middle" fill="{NAVY}" font-family="Special Elite">{d}</text>')
        a2 = math.radians(d * 36 - 90 + 18)
        marks.append(f'<line x1="{r + 25 * math.cos(a2):.2f}" y1="{r + 25 * math.sin(a2):.2f}" x2="{r + 39 * math.cos(a2):.2f}" y2="{r + 39 * math.sin(a2):.2f}" stroke="{NAVY}" stroke-width="0.3"/>')
    return (f'<svg viewBox="0 0 {size} {size}" width="{size}mm" height="{size}mm" xmlns="http://www.w3.org/2000/svg">'
            f'<circle cx="{r}" cy="{r}" r="39.5" fill="none" stroke="{colour}" stroke-width="1"/>{"".join(marks)}'
            f'<polygon points="{r - 3},{r - 13} {r + 3},{r - 13} {r},{r - 21}" fill="{RED_INK}"/>'
            f'<text x="{r}" y="{r - 8}" font-size="3.5" text-anchor="middle" fill="{RED_INK}" font-family="Special Elite">KEY</text>'
            f'<image href="art/emblem.png" x="{r - 9}" y="{r - 4}" width="18" height="18"/>'
            f'<circle cx="{r}" cy="{r}" r="0.9" fill="{NAVY}"/></svg>')


def encode(code, key):
    return [SYMBOLS[(int(d) + key) % 10] for d in code]


def postcard_back(colour, message_html, size_pt):
    return (f'<div class="cut" style="width:152.4mm;height:101.6mm;border:0.3mm solid #ccc;display:flex;padding:6mm;gap:5mm">'
            f'<div style="flex:1.3;font-size:{size_pt}pt;line-height:1.45">{message_html}<div class="sign" style="font-size:20pt">T.</div></div>'
            f'<div style="flex:1;border-left:0.3mm solid #999;padding-left:5mm;display:flex;flex-direction:column;gap:6mm">'
            f'<div style="align-self:flex-end;width:20mm;height:24mm;border:0.3mm dashed #999;font:6pt system-ui;color:#999;display:flex;align-items:center;justify-content:center;text-align:center">postmark<br>sticker</div>'
            f'<div style="border-bottom:0.3mm solid #999;padding-bottom:1mm">Agent {colour.title()}</div>'
            f'<div style="border-bottom:0.3mm solid #999;padding-bottom:1mm">The Supply Basket</div>'
            f'<div style="border-bottom:0.3mm solid #999;padding-bottom:1mm">By Order courier</div></div></div>')


def atlas_label(colour, stop, region, note, story, year):
    c = BLUE if colour == "blue" else ORANGE
    return (f'<div class="label cut" style="width:95mm;border-color:{c};border-width:0.6mm">'
            f'<div style="display:flex;justify-content:space-between;align-items:center"><div class="t">The Atlas of Notes</div><div style="font-size:8pt">Stop {stop}</div></div>'
            f'<div class="rule"></div><div><b>{esc(region)}</b> · {esc(note)}</div><div>Story: {esc(story)}</div>'
            f'<div>Collected {year} · <span class="hand" style="font-size:13pt">R.A.</span></div>'
            f'<div>Delivered to Agent {colour.title()}</div></div>')


def blueprint_card(colour, digits):
    c = BLUE if colour == "blue" else ORANGE
    return (f'<div class="cut" style="width:190mm;border:0.6mm solid {c};padding:3mm;display:flex;gap:4mm;align-items:center">'
            f'<img src="art/engine-blueprint.jpg" style="width:120mm">'
            f'<div style="flex:1;display:flex;flex-direction:column;gap:2mm;font-size:9pt">'
            f'<div class="banner {colour}" style="font-size:9pt">Tower {colour.title()}</div>'
            f'<div>Cogwell\'s Meridian Engine works only when two build it. This tower is yours; the other belongs to your partner.</div>'
            f'<div>Build each batch as it arrives. On the last day, you build the bridge together.</div>'
            f'<div style="margin-top:2mm;font-size:7.5pt">Engine digits (scratch only if the Engine is stubborn):</div>'
            f'<div style="width:48mm;height:15mm;border:0.3mm dashed #999;display:flex;align-items:center;justify-content:center;font:700 16pt system-ui;letter-spacing:.3em">{digits}</div>'
            f'</div></div>')


def trail_card(stop, icon, clue_html, ask="Where should the Professor go next?"):
    return (f'<div class="card cut" style="width:120mm;color:{NAVY}"><div class="inner" style="gap:2mm">'
            f'<div style="display:flex;justify-content:space-between;align-items:center"><div class="serif" style="font-size:9pt;font-weight:700;letter-spacing:.1em">THE TRAIL · STOP {stop}</div>'
            f'<div style="font-size:7pt">Left by R.A. for the Professor</div></div><div class="rule"></div>'
            f'<div style="display:flex;gap:4mm;align-items:center;color:{RED_INK}"><div style="font-size:30pt;line-height:1">{icon}</div>'
            f'<div class="hand" style="font-size:19pt;line-height:1.1">{clue_html}</div></div>'
            f'<div style="font-size:8pt">Find it on the Atlas map in the Usborne book. Agree together: Rule of Two.</div>'
            f'<div style="border:0.3mm solid {NAVY};padding:2mm"><b style="font-size:9pt">The Outbox · {ask}</b>'
            f'<div style="height:11mm;border-bottom:0.3mm dotted {NAVY}"></div>'
            f'<div style="font-size:7pt;margin-top:1mm">Return this card to the basket tonight. The Professor goes wherever you send him.</div></div></div></div>')


def ra_file():
    lines = "".join(f'<div style="display:flex;gap:2mm;align-items:flex-end;height:9mm;border-bottom:0.3mm dotted {NAVY}"><b>{i}.</b></div>' for i in range(1, 8))
    return (f'<div class="card cut" style="width:150mm;color:{NAVY}"><div class="inner" style="gap:1mm">'
            f'<div style="display:flex;align-items:center;gap:3mm">{emblem(16)}<div class="serif" style="font-size:18pt;font-weight:700;letter-spacing:.08em">WHAT WE KNOW ABOUT R.A.</div></div>'
            f'<div style="font-size:8.5pt">Case: The Meridian Stone. Add one fact each time you learn something. Pin this on the Incident Board.</div>'
            f'<div style="font-size:11pt">{lines}</div>'
            f'<div style="font-size:8pt;margin-top:2mm">Our best guess so far: R.A. is <span style="display:inline-block;width:80mm;border-bottom:0.3mm dotted {NAVY}"></span></div></div></div>')


def fact(text):
    return f'<div style="margin-top:1.5mm;border-left:1mm solid {RED_INK};padding-left:2mm"><b>For the R.A. file:</b> {text}</div>'


def location_note(text_html):
    return (f'<div class="card cut" style="width:95mm;color:{NAVY}"><div class="inner" style="align-items:center;text-align:center">'
            f'{emblem(14)}<div class="banner navy" style="font-size:9pt;width:100%">Location note</div>'
            f'<div style="font-size:11pt;line-height:1.5">{text_html}</div>'
            f'<div style="width:80%;border-bottom:0.3mm dotted {NAVY};height:8mm"></div>'
            f'<div style="font-size:7pt;color:#777">(Quartermaster: write the place on the line)</div></div></div>')


def day07():
    total = 7
    key = 7
    blue_syms = " ".join(encode("360", key))
    orange_syms = " ".join(encode("847", key))
    blue_msg = (f"Agents,<br>Prague. R.A. signed the castle visitors' book here <b>the day before me</b>.<br>"
                f"Build the <b>cipher wheel</b>: small disc on the big one, KEY arrow to <b>{SYMBOLS[key]}</b>. Each symbol sits over a number.<br>"
                f"Your code: <span style='font-size:15pt;letter-spacing:.2em'>{blue_syms}</span>"
                + fact("R.A. is one day ahead of the Professor."))
    orange_msg = (f"Agent Orange,<br>I am in Prague!<br>R.A. was here first.<br>Make the wheel. Turn KEY to <b style='font-size:15pt'>{SYMBOLS[key]}</b>.<br>"
                  f"Your code:<br><span style='font-size:22pt;letter-spacing:.2em'>{orange_syms}</span>")
    wheel = lambda colour: (f'<div class="cut" style="padding:2mm">{cipher_outer(BLUE if colour == "blue" else ORANGE)}</div>'
                            f'<div class="cut" style="padding:2mm">{cipher_inner(BLUE if colour == "blue" else ORANGE)}</div>')
    postcard_front = '<img class="cut" src="art/postcard-prague.jpg" style="width:152.4mm">'
    clue = trail_card(1, "🐢", "Next stop: where the turtle<br>got its shell.<br>R.A.")
    return [
        parent(7, total),
        sheet(7, 2, total, "photo paper or cream card", postcard_front + postcard_front, "Postcard fronts (two copies)"),
        sheet(7, 3, total, "cream card", postcard_back("blue", blue_msg, 10) + postcard_back("orange", orange_msg, 13), "Postcard backs"),
        sheet(7, 4, total, "cream card", wheel("blue") + atlas_label("blue", 1, "Czech Republic", "100 korun (or €10)", "Nail Soup, page 82", "1979"), "Agent Blue's cipher wheel · Atlas label"),
        sheet(7, 5, total, "cream card", wheel("orange") + atlas_label("orange", 1, "Poland", "10 złotych", "Nail Soup, page 82", "1979"), "Agent Orange's cipher wheel · Atlas label"),
        sheet(7, 6, total, "cream card", blueprint_card("blue", "571") + blueprint_card("orange", "386") + location_note("The first parts of the Engine<br>are waiting for you:"), "Blueprint cards (keep all month) · location note"),
        sheet(7, 7, total, "cream card", clue + ra_file(), "Trail card 1 · the R.A. file (keep all month)"),
    ]



def postcard_fronts(name):
    img = f'<img class="cut" src="art/postcard-{name}.jpg" style="width:152.4mm">'
    return img + img


def evidence_label(colour, item, case="The Trail"):
    c = BLUE if colour == "blue" else ORANGE
    return (f'<div class="label cut" style="width:62mm;border-color:{c}">'
            f'<div class="t">Evidence</div><div>Item: {esc(item)}</div><div>Recovered by: Agent {colour.title()}</div><div>Case: {esc(case)}</div></div>')


def figures_label(colour, place, count):
    court = "cream" if colour == "blue" else "red"
    return evidence_label(colour, f"{count} Court Figures ({court}), recovered in {place}")


def ferry_log(colour, columns, rows, clues, width, size):
    c = BLUE if colour == "blue" else ORANGE
    head = "".join(f'<th style="border:0.3mm solid {NAVY};padding:1.5mm 2mm;font-size:{size * 0.75:.1f}pt">{h}</th>' for h in columns)
    body = "".join(
        f'<tr><td style="border:0.3mm solid {NAVY};padding:1.5mm 2mm;font-size:{size * 0.75:.1f}pt;color:#888">{i}</td>'
        + "".join(f'<td style="border:0.3mm solid {NAVY};padding:1.5mm 2mm;white-space:nowrap">{cell}</td>' for cell in row) + "</tr>"
        for i, row in enumerate(rows, 1))
    clue_list = "".join(f"<li style='margin-bottom:1mm'>{x}</li>" for x in clues)
    return (f'<div class="card cut {colour}" style="width:{width}mm;color:{NAVY}"><div class="inner" style="gap:2mm">'
            f'<div style="display:flex;align-items:center;gap:3mm">{emblem(13)}<div><div class="serif" style="font-size:15pt;font-weight:700;letter-spacing:.08em">THE CAPTAIN\'S LOG</div>'
            f'<div style="font-size:8pt">Bosphorus ferry, Istanbul · copied for Agent {colour.title()}</div></div></div>'
            f'<table style="border-collapse:collapse;font-size:{size}pt;width:100%"><tr><th style="border:0.3mm solid {NAVY}"></th>{head}</tr>{body}</table>'
            f'<div class="banner {colour}" style="font-size:9pt">Which one is our R.A.? Cross out the rest.</div>'
            f'<ol style="margin:0;padding-left:6mm;font-size:{size}pt;line-height:1.35">{clue_list}</ol></div></div>')


def day08():
    total = 5
    key = 7
    seat = lambda code: f"<span style='letter-spacing:.15em'>{' '.join(encode(code, key))}</span>"
    blue_rows = [
        ("R.A.", "1.70 m", "Mon 7 Dec", "a big old book", seat("614")),
        ("M.K.", "1.95 m", "Tue 8 Dec", "a big old book", seat("903")),
        ("R.A.", "1.95 m", "Tue 8 Dec", "a big old book", seat("471")),
        ("R.A.", "1.95 m", "Mon 7 Dec", "a goat", seat("385")),
        ("R.A.", "1.95 m", "Mon 7 Dec", "a big old book", seat("258")),
        ("S.O.", "1.50 m", "Tue 8 Dec", "a lamp", seat("720")),
    ]
    blue_clues = [
        "Our R.A. signs with the letters <b>R.A.</b>",
        "Our R.A. is about <b>1.95 metres</b> tall. (Check the footprint chart on your board.)",
        "Our R.A. is always <b>one day ahead</b> of the Professor. He crossed on <b>Tuesday 8 December</b>.",
        "The captain says our R.A. carried <b>a big old book</b>.",
        f"One row is left. Its seat is in Order symbols: decode it with your cipher wheel, KEY on <b>{SYMBOLS[key]}</b>. That is your code.",
    ]
    orange_rows = [
        ("<b>R.A.</b>", "1.70 m", "<span style='font-size:20pt'>📖</span>", seat("592")),
        ("<b>R.A.</b>", "1.95 m", "<span style='font-size:20pt'>🐐</span>", seat("407")),
        ("<b>B.T.</b>", "1.95 m", "<span style='font-size:20pt'>📖</span>", seat("828")),
        ("<b>R.A.</b>", "1.95 m", "<span style='font-size:20pt'>📖</span>", seat("136")),
    ]
    orange_clues = [
        "Not <b>R.A.</b>? Cross it out.",
        "Not <b>1.95 m</b>? Cross it out.",
        "No <span style='font-size:16pt'>📖</span>? Cross it out.",
        f"One left! Its seat goes on your wheel. KEY on <b style='font-size:15pt'>{SYMBOLS[key]}</b>.",
    ]
    blue_msg = ("Agents,<br>Istanbul, in Turkey, just as you said! The turtle was right.<br>"
                "The ferry captain kept a log, and <b>four</b> passengers signed it R.A. (I told you. Could be anyone.)<br>"
                "Agent Blue: use what we already know to find <i>our</i> R.A. Their seat is your code."
                + fact("R.A. is about 1.95 metres tall and carries a big old book."))
    orange_msg = ("Agent Orange,<br>Istanbul! You were right!<br>Lots of people on the ferry<br>wrote R.A.!<br>"
                  "Find the real one.<br>The seat is your code.")
    return [
        parent(8, total),
        sheet(8, 2, total, "photo paper or cream card", postcard_fronts("istanbul"), "Postcard fronts"),
        sheet(8, 3, total, "cream card", postcard_back("blue", blue_msg, 10) + postcard_back("orange", orange_msg, 14), "Postcard backs"),
        sheet(8, 4, total, "cream card",
              ferry_log("blue", ["Signed", "Height", "Crossed", "Carrying", "Seat"], blue_rows, blue_clues, 190, 10.5)
              + atlas_label("blue", 2, "Turkey", "10 lira", "How the Turtle got its Shell, page 19", "1979")
              + atlas_label("orange", 2, "Turkey", "500,000 lira (half a million!)", "How the Turtle got its Shell, page 19", "1979"),
              "Agent Blue's captain's log · Atlas labels"),
        sheet(8, 5, total, "cream card",
              ferry_log("orange", ["Signed", "Height", "Carrying", "Seat"], orange_rows, orange_clues, 150, 13)
              + biscuit_card(2, "Turkey", "Turkish delight", "Disqualified", "Not a biscuit. Delicious, though.")
              + trail_card(2, "🪔", "Next stop:<br>follow the lamp.<br>R.A."),
              "Agent Orange's captain's log · biscuit card · trail card 2"),
    ]


def uv_label(colour, stop, region, note, story, year):
    c = BLUE if colour == "blue" else ORANGE
    return (f'<div class="label cut" style="width:95mm;border-color:{c};border-width:0.6mm">'
            f'<div style="display:flex;justify-content:space-between;align-items:center"><div class="t">The Atlas of Notes</div><div style="font-size:8pt">Stop {stop}</div></div>'
            f'<div class="rule"></div><div><b>{esc(region)}</b> · {esc(note)}</div><div>Story: {esc(story)}</div>'
            f'<div>Collected {year} · <span class="hand" style="font-size:13pt">R.A.</span></div>'
            f'<div style="margin-top:1mm;height:14mm;border:0.3mm dashed #bbb;font:6pt system-ui;color:#bbb;padding:1mm">lamp-ink panel</div></div>')


def day09():
    total = 5
    blue_msg = ("Agents,<br>Arabia! You followed the lamp, and so did I. Sand in my boots, sand in my tea.<br>"
                "Atlas labels are written in <b>lamp-ink</b>: invisible by day, bright under the Order's lamp. "
                "Shine the Field Kit's light on your new label in a dark corner. Only Keepers of the Order know lamp-ink."
                + fact("whatever else your lamp shows you."))
    orange_msg = ("Agent Orange,<br>Arabia! You were right!<br>Take your new label to a dark place.<br>"
                  "Shine the Field Kit lamp on it.<br>Look for your numbers.")
    return [
        parent(9, total),
        sheet(9, 2, total, "photo paper or cream card", postcard_fronts("arabia"), "Postcard fronts"),
        sheet(9, 3, total, "cream card", postcard_back("blue", blue_msg, 10) + postcard_back("orange", orange_msg, 14), "Postcard backs"),
        sheet(9, 4, total, "cream card",
              uv_label("blue", 3, "Saudi Arabia", "5 riyals", "Leyla and the Lamp, page 11", "1979")
              + uv_label("orange", 3, "United Arab Emirates", "5 dirhams", "Leyla and the Lamp, page 11", "1980"),
              "Atlas labels with lamp-ink panels"),
        sheet(9, 5, total, "cream card",
              evidence_label("blue", "Torn photograph, piece 2") + figures_label("blue", "Arabia", 2) + figures_label("orange", "Arabia", 2)
              + trail_card(3, "☀️", "Next stop: where somebody<br>stole the sun.<br>R.A."),
              "Evidence labels · trail card 3"),
    ]


def mirror_questions(colour, questions, size, width):
    items = "".join(f'<div style="display:flex;gap:3mm;align-items:center"><b>{i}.</b><span>{q}</span></div>' for i, q in enumerate(questions, 1))
    return (f'<div class="card cut {colour}" style="width:{width}mm;color:{NAVY}"><div class="inner mirror" style="display:flex;gap:2.5mm">'
            f'<div class="banner {colour}" style="font-size:9pt">Agent {colour.title()} · use your mirror</div>'
            f'<div style="font-size:{size}pt;line-height:1.35;display:flex;flex-direction:column;gap:2mm">{items}</div>'
            f'<div style="font-size:{size * 0.8:.1f}pt">Answer 1, then 2, then 3. That is your code.</div></div></div>')


def day10():
    total = 6
    blue_msg = ("Agents,<br>East Africa, where the sun was stolen, just as you said. A giraffe ate my map.<br>"
                "Your field mirrors again, but this time the card is not your code. It asks three questions. "
                "The answers are in your journal and on your board. A good agent keeps every scrap.")
    orange_msg = ("Agent Orange,<br>East Africa! Right again!<br>A giraffe ate my map!<br>Use your mirror.<br>Answer 3 questions.<br>That is your code.")
    tag = (f'<div class="card cut" style="width:80mm;color:{NAVY}"><div class="inner" style="align-items:center;text-align:center">'
           f'<div style="width:5mm;height:5mm;border:0.3mm solid currentColor;border-radius:50%"></div>'
           f'<div class="hand" style="font-size:22pt;line-height:1.1">Returned with thanks.<br>R.A.</div></div></div>')
    blue_questions = [
        "How many passengers are on your captain's log from Istanbul?",
        "How many of them signed it R.A.?",
        "How many Atlas envelopes did you have before today's?",
    ]
    big = "font-size:20pt;vertical-align:middle"
    orange_questions = [
        f"How many people on your <span style='{big}'>⛴️</span> log?",
        "How many say <b>R.A.</b>?",
        f"How many <span style='{big}'>✉️</span> before today?",
    ]
    return [
        parent(10, total),
        sheet(10, 2, total, "photo paper or cream card", postcard_fronts("east-africa"), "Postcard fronts"),
        sheet(10, 3, total, "cream card", postcard_back("blue", blue_msg, 10) + postcard_back("orange", orange_msg, 14), "Postcard backs"),
        sheet(10, 4, total, "cream card",
              atlas_label("blue", 4, "Uganda", "5000 shillings", "Stealing the Sun, page 94", "1980")
              + atlas_label("orange", 4, "Uganda", "1000 shillings", "Stealing the Sun, page 94", "1980")
              + mirror_questions("blue", blue_questions, 12, 150) + mirror_questions("orange", orange_questions, 17, 120),
              "Atlas labels · mirror question cards"),
        sheet(10, 5, total, "cream card", location_note("Something has been returned.<br>It is waiting:") + tag, "Location note · R.A. tag"),
        sheet(10, 6, total, "cream card", trail_card(4, "🌊", "Next stop:<br>where nobody sinks.<br>R.A.", "Where does nobody sink? Your best guess."), "Trail card 4"),
    ]


def glass_label(colour, letter_, digits):
    c = BLUE if colour == "blue" else ORANGE
    return (f'<div class="cut" style="width:44mm;height:44mm;border:0.6mm solid {c};display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2mm">'
            f'<div class="serif" style="font-size:9pt;font-weight:700;letter-spacing:.1em">SEA SAMPLE</div>'
            f'<div class="serif" style="font-size:36pt;font-weight:700;line-height:1">{letter_}</div>'
            f'<div style="font-size:8pt">Agent {colour.title()}</div></div>'
            f'<div class="cut" style="width:44mm;height:44mm;border:0.3mm dashed #999;display:flex;flex-direction:column;align-items:center;justify-content:center">'
            f'<div style="font:6pt system-ui;color:#999">goes UNDER glass {letter_}</div><div style="font:700 26pt system-ui;letter-spacing:.15em">{digits}</div></div>')


def day11():
    total = 4
    blue_letter = letter([
        "Agent Blue,",
        "Your guesses arrived. Thank you. Now we test them.",
        "This morning, outside my hotel door: two bottles of sea water marked A and B, and a speculoos biscuit. <b>My favourite.</b> Hardly anybody knows that. The note said: <i>Where nobody sinks.</i>",
        "I have sent the bottles to you. Lower your egg gently into each glass with a spoon. Where it floats, that is the <b>Dead Sea</b>, the sea where nobody sinks. Your code is under that glass. The other is a trap.",
        "For the R.A. file: R.A. knows my favourite biscuit. How?",
    ])
    orange_letter = letter([
        "Agent Orange,",
        "R.A. sent me 2 sea samples.",
        "Which glass is the salty sea?",
        "Put your egg in each glass with a spoon.",
        "In the salty sea, the egg FLOATS!",
        "Your code is under that glass.",
    ], big=True)
    return [
        parent(11, total),
        sheet(11, 2, total, "cream card", blue_letter, "Agent Blue's letter"),
        sheet(11, 3, total, "cream card", orange_letter, "Agent Orange's letter"),
        sheet(11, 4, total, "cream card",
              glass_label("blue", "A", "517") + glass_label("blue", "B", "179") + glass_label("orange", "A", "402") + glass_label("orange", "B", "360")
              + figures_label("blue", "the Dead Sea", 2) + figures_label("orange", "the Dead Sea", 2)
              + biscuit_card(3, "Belgium", "Speculoos", "10 out of 10", "Left at my door by R.A. Still my favourite.")
              + trail_card(5, "🐍", "Last stop: where the snake<br>charmer plays. The pink city,<br>where it all began. R.A."),
              "Glass labels and code slips · figure labels · biscuit card · trail card 5"),
    ]


def day12():
    total = 5
    blue_msg = ("Agents,<br>Jaipur, the pink city, just as you said. I have not been back since I was fourteen.<br>"
                "A sealed envelope is in your basket. I did not send it. Open it together, both of you at once, "
                "and put what is inside next to your two torn pieces. Then wait for my call.")
    orange_msg = ("Agent Orange,<br>Jaipur! You were right.<br>Open the envelope TOGETHER with Agent Blue.<br>"
                  "Put the pieces together.<br>Then wait for my call.")
    envelope = (f'<div class="card cut" style="width:120mm;height:60mm;border-color:{RED_INK};color:{RED_INK}"><div class="inner" style="align-items:center;justify-content:center;text-align:center">'
                f'<div class="serif" style="font-size:18pt;font-weight:700;letter-spacing:.08em">FOR BOTH AGENTS</div>'
                f'<div class="hand" style="font-size:22pt;line-height:1.1">Open together.<br>R.A.</div></div></div>')
    outbox = lambda colour: simple_card(colour, "The Outbox", f'<div style="font-size:{10 if colour == "blue" else 13}pt">Question from the Professor:<br><b>I want to say sorry to Rowan, but I am stuck. What should my first sentence be?</b></div><div style="height:26mm;border:0.3mm dashed {NAVY};margin-top:2mm"></div><div style="font-size:9pt">Or tick one: &#9744; Say sorry first &nbsp; &#9744; Say hello first</div><div style="font-size:8pt">Return to the basket tonight.</div>', width=92)
    return [
        parent(12, total),
        sheet(12, 2, total, "photo paper or cream card", postcard_fronts("jaipur"), "Postcard fronts"),
        sheet(12, 3, total, "cream card", postcard_back("blue", blue_msg, 10) + postcard_back("orange", orange_msg, 14), "Postcard backs"),
        sheet(12, 4, total, "cream card",
              atlas_label("blue", 5, "India", "rupees", "The Snake Charmer, page 51", "1984")
              + atlas_label("orange", 5, "Nepal", "50 rupees (Everest)", "The Snake Charmer, page 51", "1984") + envelope,
              "Atlas labels · sealed envelope label"),
        sheet(12, 5, total, "cream card", outbox("blue") + outbox("orange"), "Outbox slips"),
    ]


SYMBOL_FONT = "Apple Symbols, Segoe UI Symbol, sans-serif"


def sym(symbol, size_pt=15):
    return f"<span style=\"font-family:{SYMBOL_FONT};font-size:{size_pt}pt;line-height:1\">{symbol}</span>"


def wheel_table(key):
    return " · ".join(f"{SYMBOLS[(d + key) % 10]} {d}" for d in range(10))


def day13():
    total = 4
    blue_msg = ("Agents,<br>Cambodia. Angkor Wat, deep in the jungle. I read your advice for Rowan. Twice. It is on my hand so I do not forget.<br>"
                "Today's parcel is a puzzle egg, and there is only one of it. So: one of you holds, one of you steers. "
                "Swap every two minutes. Get the grey rod all the way out, and read what is on its tip.<br>"
                "Only then may you open the envelope.<div class=\"ps\">P.S. <span class=\"line\"></span></div>")
    orange_msg = ("Agent Orange,<br>I am in the jungle!<br>Thank you for your advice about Rowan.<br>"
                  "The egg is a puzzle.<br>One holds. One steers. Then swap!<br>Get the grey rod OUT.<div class=\"ps\">P.S. <span class=\"line\"></span></div>")
    egg_note = simple_card("plain", "Returned property", (
        '<div style="font-size:10pt;line-height:1.4">One puzzle egg, with skulls. <b>Mine.</b><br>'
        'Rowan won it from me in 1981, in a bet about a crocodile. She never gave it back.<br>'
        'Now she has. Which is somehow worse.</div><div class="sign" style="font-size:16pt">T.</div>'), width=92, stamp="1981")
    rule = lambda n, text: f'<div style="display:flex;gap:3mm;align-items:baseline"><b style="font-size:16pt">{n}</b><span>{text}</span></div>'
    turns = simple_card("plain", "The rules of the egg", (
        '<div style="font-size:11.5pt;line-height:1.3;display:flex;flex-direction:column;gap:1.5mm">'
        + rule(1, "One agent <b>holds</b> the egg. One agent <b>steers</b> the rod.")
        + rule(2, "Swap jobs every <b>two minutes</b>. Use the timer.")
        + rule(3, "The holder may give advice. The steerer may ignore it.")
        + rule(4, "No shaking. Shaking is cheating.")
        + rule(5, "Stuck? Go back the way you came and try another path.")
        + '</div><div style="font-size:8pt;text-align:center">Rule of Two: nobody solves this alone.</div>'), width=120)
    rod_label = (f'<div class="cut" style="width:34mm;height:9mm;border:0.2mm solid #999;display:flex;align-items:center;justify-content:center;color:{RED_INK}">'
                 f'<span class="hand" style="font-size:11pt;line-height:1;white-space:nowrap">Still mine. R. 1981</span></div>')
    envelope = (f'<div class="card cut" style="width:110mm;height:50mm;border-color:{NAVY};color:{NAVY}"><div class="inner" style="align-items:center;justify-content:center;text-align:center">'
                f'<div class="serif" style="font-size:16pt;font-weight:700;letter-spacing:.08em">DO NOT OPEN</div>'
                f'<div style="font-size:11pt;line-height:1.4">until the grey rod is all the way out<br>and you have both read its tip.</div></div></div>')
    return [
        parent(13, total),
        sheet(13, 2, total, "photo paper or cream card", postcard_fronts("cambodia"), "Postcard fronts"),
        sheet(13, 3, total, "cream card", postcard_back("blue", blue_msg, 10) + postcard_back("orange", orange_msg, 14), "Postcard backs"),
        sheet(13, 4, total, "cream card",
              atlas_label("blue", 6, "Thailand", "20 baht", "A Bag Full of Stories, page 123", "1979")
              + atlas_label("orange", 6, "Indonesia", "2000 rupiah", "A Bag Full of Stories, page 123", "1979")
              + egg_note + turns + rod_label + envelope + location_note("More of the Engine has come home.<br>It is waiting:"),
              "Atlas labels · egg note · rules · rod label · envelope label · location note"),
    ]


def day14():
    total = 5
    blue_key, orange_key = 8, 1
    red_card = lambda colour, title, hidden, seed, width=78, scale=1.0: (
        f'<div class="card cut {colour}" style="width:{width + 14}mm;color:{NAVY}"><div class="inner" style="align-items:center">'
        f'<div class="banner {colour}" style="font-size:9pt;width:100%">{title}</div>'
        f'{red_noise(hidden, width, 46, seed, scale, font=SYMBOL_FONT)}<div style="font-size:7.5pt">View through a red lens</div></div></div>')
    blue_msg = ("Agents,<br>China! Rowan was here before me, of course. She has hidden your numbers in red again, "
                "but this time she has turned them into <b>Order symbols</b>. And she has <b>moved the KEY</b>.<br>"
                "Agent Blue: you have two red cards. One hides the new KEY. One hides your code. "
                "You will need your lens <i>and</i> your cipher wheel. I am told this is good for the brain.")
    orange_msg = ("Agent Orange,<br>I am in China!<br>Get your red lens.<br>Find 3 shapes on your red card.<br>"
                  f"Turn KEY to {sym(SYMBOLS[orange_key], 18)} on your wheel.<br>The shapes turn into numbers!")
    courts = (f'<div class="card cut" style="width:150mm;color:{NAVY}"><div class="inner" style="gap:2mm">'
              f'<div style="display:flex;align-items:center;gap:3mm">{emblem(16)}<div><div class="serif" style="font-size:17pt;font-weight:700;letter-spacing:.08em">THE CHAMBER OF TWO COURTS</div>'
              f'<div style="font-size:8pt">From the records of the Order · for the Incident Board</div></div></div><div class="rule"></div>'
              f'<div style="font-size:10.5pt;line-height:1.45">Long ago the Order kept the Meridian Stone in a secret chamber in China. '
              f'The floor was <b>squares, light and dark</b>, eight across and eight down.<br>'
              f'Around the Stone stood two courts of carved guardians, the <b>Court Figures</b>: one court cream, one court red. '
              f'Two courts, because the Stone always has <b>two Keepers</b>.<br>'
              f'Each court has <b>sixteen</b> guardians. The cream court answers to Agent Blue. The red court answers to Agent Orange.</div>'
              f'<div style="font-size:9pt">Count your court. Is anyone missing? &nbsp; Blue: <span style="display:inline-block;width:14mm;border-bottom:0.3mm dotted {NAVY}"></span> &nbsp; Orange: <span style="display:inline-block;width:14mm;border-bottom:0.3mm dotted {NAVY}"></span></div>'
              f'</div></div>')
    rowan_note = (f'<div class="card cut" style="width:104mm;border-color:{RED_INK};color:{NAVY}"><div class="inner" style="align-items:center">'
                  f'{red_noise_text(["Keep the pieces.", "They are not", "where you think.", "R.A."], 90, 46, 142, 8.0)}'
                  f'<div style="font-size:7.5pt">Found with the wooden pieces</div></div></div>')
    return [
        parent(14, total),
        sheet(14, 2, total, "photo paper or cream card", postcard_fronts("china"), "Postcard fronts"),
        sheet(14, 3, total, "cream card", postcard_back("blue", blue_msg, 10) + postcard_back("orange", orange_msg, 14), "Postcard backs"),
        sheet(14, 4, total, "cream card",
              atlas_label("blue", 7, "China", "5 yuan (or Indonesia 10000 rupiah)", "The Ivory Wand, page 77", "1982")
              + atlas_label("orange", 7, "Indonesia", "rupiah, carried home through China", "The Ivory Wand, page 77", "1982")
              + red_card("blue", "Agent Blue · the code", encode("526", blue_key), 140, scale=1.4)
              + red_card("blue", "Agent Blue · the KEY", [SYMBOLS[blue_key]], 141, width=46, scale=0.9)
              + red_card("orange", "Agent Orange · the code", encode("391", orange_key), 143, scale=1.4),
              "Atlas labels · red-noise cards"),
        sheet(14, 5, total, "cream card",
              courts + rowan_note
              + figures_label("blue", "the chamber, China", 12) + figures_label("orange", "the chamber, China", 12)
              + evidence_label("blue", "2 wooden pieces, purpose unknown", "Rowan's map") + evidence_label("orange", "2 wooden pieces, purpose unknown", "Rowan's map"),
              "The Two Courts record · Rowan's note · evidence labels"),
    ]


def ink_card(colour, pictures):
    boxes = "".join(
        f'<div style="display:flex;flex-direction:column;align-items:center;gap:1.5mm"><div style="font-size:22pt;line-height:1.35">{picture}</div>'
        f'<div style="width:32mm;height:34mm;border:0.3mm dashed {NAVY}"></div></div>' for picture in pictures)
    return (f'<div class="card cut {colour}" style="width:124mm;color:{NAVY}"><div class="inner" style="align-items:center;gap:2mm">'
            f'<div class="banner {colour}" style="font-size:10pt;width:100%">Agent {colour.title()} · secret ink</div>'
            f'<div style="display:flex;gap:5mm;justify-content:center">{boxes}</div>'
            f'<div style="font-size:8pt;text-align:center">Not blank. A grown-up dabs the iodine. Agents watch.</div></div></div>')


def day15():
    total = 5
    blue_msg = ("Agents,<br>Mexico! A toad has been singing outside my window since midnight. He knows one song.<br>"
                "Your card is not blank. Ask a grown-up to dab it with iodine and three numbers will appear. "
                "But Rowan has <b>muddled the order</b>. Work it out:<br>"
                "The cactus is not first.<br>The toad sings before the cactus wakes.<br>The sun comes last of all.")
    big = "font-size:22pt;vertical-align:middle"
    orange_msg = ("Agent Orange,<br>I am in Mexico!<br>A toad sings ALL NIGHT.<br>Ask a grown-up to dab your card.<br>"
                  "3 numbers will appear!<br>Put them in this order:<br>"
                  f"<span style='{big}'>🐸</span> then <span style='{big}'>☀️</span> then <span style='{big}'>🌵</span>")
    return [
        parent(15, total),
        sheet(15, 2, total, "photo paper or cream card", postcard_fronts("mexico"), "Postcard fronts"),
        sheet(15, 3, total, "cream card", postcard_back("blue", blue_msg, 10) + postcard_back("orange", orange_msg, 13), "Postcard backs"),
        sheet(15, 4, total, "cream card",
              atlas_label("blue", 8, "Mexico", "20 pesos", "The Singing Toad, page 45", "1983")
              + atlas_label("orange", 8, "Guatemala", "10 quetzales", "The Singing Toad, page 45", "1983")
              + ink_card("blue", ["🌵", "☀️", "🐸"]) + ink_card("orange", ["☀️", "🌵", "🐸"]),
              "Atlas labels · secret ink cards"),
        sheet(15, 5, total, "cream card",
              evidence_label("blue", "2 wooden pieces, purpose unknown", "Rowan's map") + evidence_label("orange", "2 wooden pieces, purpose unknown", "Rowan's map")
              + location_note("More of the Engine has come home.<br>It is waiting:"),
              "Evidence labels · location note"),
    ]


def feathers(count, fill):
    plumes = "".join(
        f'<ellipse cx="20" cy="9" rx="2.1" ry="7.5" fill="{fill}" stroke="{NAVY}" stroke-width="0.3" transform="rotate({(i - (count - 1) / 2) * 17:.1f} 20 25)"/>'
        for i in range(count))
    return (f'<svg viewBox="-3 0 46 30" width="46mm" height="30mm" xmlns="http://www.w3.org/2000/svg">{plumes}'
            f'<ellipse cx="20" cy="25" rx="5" ry="4" fill="{fill}" stroke="{NAVY}" stroke-width="0.4"/>'
            f'<circle cx="18.5" cy="24" r="0.7" fill="{NAVY}"/><circle cx="21.5" cy="24" r="0.7" fill="{NAVY}"/>'
            f'<polygon points="19.2,25.3 20.8,25.3 20,27" fill="{NAVY}"/></svg>')


def feather_key(colour, clues, code):
    bands = [("Red or orange", "#d8322b", "#ee8a2c"), ("Yellow or pale green", "#f2cf3a", "#b9cf5a"), ("Dark green, blue or purple", "#2c7a4b", "#34508f")]
    rows = "".join(
        f'<div style="display:flex;align-items:center;gap:4mm;height:31mm;border-bottom:0.3mm dotted {NAVY}">'
        f'<div style="width:20mm;height:20mm;border:0.3mm solid {NAVY};background:linear-gradient(90deg,{a} 50%,{b} 50%)"></div>'
        f'<div style="width:32mm;font-size:10pt;line-height:1.3">{name}</div>'
        f'<div style="flex:1;text-align:center;font-size:15pt">{clue}</div></div>'
        for (name, a, b), clue in zip(bands, clues))
    task = "Solve the sum beside your colour." if colour == "blue" else "Count the tail feathers!"
    return (f'<div class="card cut {colour}" style="width:135mm;color:{NAVY}"><div class="inner" style="gap:1.5mm">'
            f'<div class="banner {colour}" style="font-size:10pt">Agent {colour.title()} · the feather key</div>'
            f'<div style="font-size:9.5pt;text-align:center">Dip one strip in each flask. Find its colour. <b>{task}</b></div>{rows}'
            f'<div style="font-size:10pt;display:flex;justify-content:space-around;margin-top:2mm"><span>Flask 1: ____</span><span>Flask 2: ____</span><span>Flask 3: ____</span></div>'
            f'<div style="display:flex;align-items:center;gap:3mm;justify-content:center;margin-top:1mm"><div style="font-size:7.5pt;width:40mm">Scratch only if the strips let you down:</div>'
            f'<div style="width:46mm;height:13mm;border:0.3mm dashed #999;display:flex;align-items:center;justify-content:center;font:700 16pt system-ui;letter-spacing:.3em">{code}</div></div></div></div>')


def flask_labels(colour):
    c = BLUE if colour == "blue" else ORANGE
    labels = "".join(
        f'<div style="width:40mm;height:30mm;border:0.5mm solid {c};display:flex;flex-direction:column;align-items:center;justify-content:center;gap:1mm">'
        f'<div class="serif" style="font-size:9pt;font-weight:700;letter-spacing:.08em">EXPEDITION FLASK</div>'
        f'<div class="serif" style="font-size:26pt;font-weight:700;line-height:1;font-variant-numeric:lining-nums">{n}</div><div style="font-size:7.5pt">Agent {colour.title()} · do not taste</div></div>' for n in (1, 2, 3))
    return f'<div class="cut" style="width:128mm;display:flex;gap:4mm">{labels}</div>'


def day16():
    total = 5
    blue_msg = ("Agents,<br>Chile! High in the mountains, with more birds than I can count. A green one has stolen my pencil, so this is written with his.<br>"
                "Three expedition flasks each. I forgot to write down what is in them. The strips will tell you: <b>one strip, one flask</b>.<br>"
                "Find each colour on your feather key and solve the sum beside it. Flask 1 first, then 2, then 3.")
    orange_msg = ("Agent Orange,<br>I am up a mountain!<br>A bird stole my pencil!<br>Dip 1 strip in each flask.<br>"
                  "Find the colour on your key.<br>Count the tail feathers.<br>That is your number!")
    return [
        parent(16, total),
        sheet(16, 2, total, "photo paper or cream card", postcard_fronts("south-america"), "Postcard fronts"),
        sheet(16, 3, total, "cream card", postcard_back("blue", blue_msg, 10) + postcard_back("orange", orange_msg, 14), "Postcard backs"),
        sheet(16, 4, total, "cream card",
              atlas_label("blue", 9, "Chile", "1000 pesos", "How Birds got Bright Feathers, page 28", "1985")
              + atlas_label("orange", 9, "Colombia", "2000 pesos", "How Birds got Bright Feathers, page 28", "1985")
              + flask_labels("blue") + flask_labels("orange"),
              "Atlas labels · flask labels"),
        sheet(16, 5, total, "cream card",
              feather_key("blue", ["3 × 3, take away 6", "2 × 2, add 3", "5 × 2, take away 6"], "437")
              + feather_key("orange", [feathers(0, "#d8322b"), feathers(7, "#f2cf3a"), feathers(8, "#2c7a4b")], "780")
              + evidence_label("blue", "1 wooden piece, purpose unknown", "Rowan's map") + evidence_label("orange", "1 wooden piece, purpose unknown", "Rowan's map")
              + biscuit_card(4, "Chile", "Alfajor", "9 out of 10", "Two biscuits, stuck together. Better than one."),
              "Feather keys · evidence labels · biscuit card"),
    ]


def boarding_pass(colour, sums, size_pt):
    c = BLUE if colour == "blue" else ORANGE
    cells = "".join(
        f'<div style="flex:1;border:0.4mm solid {c};padding:2.5mm;text-align:center">'
        f'<div class="serif" style="font-weight:700;font-size:13pt;letter-spacing:.12em;color:{c}">{name}</div>'
        f'<div style="font-size:{size_pt}pt;line-height:1.4;height:40mm;margin-top:2mm;text-align:left">{question}</div>'
        f'<div style="width:20mm;height:20mm;border:0.4mm dashed {NAVY};margin:0 auto"></div></div>'
        for name, question in sums)
    return (f'<div class="card cut {colour}" style="width:186mm;padding:3mm;color:{NAVY}"><div class="inner" style="gap:3mm">'
            f'<div class="banner {colour}" style="font-size:14pt">Boarding pass ✈ Agent {colour.title()}</div>'
            f'<div style="display:flex;justify-content:space-between;font-size:10pt"><span>From: <b>Chile</b></span><span>To: <b>Canada</b></span><span>Passenger: <b>Prof. Thistlewick</b></span></div>'
            f'<div style="display:flex;gap:4mm">{cells}</div>'
            f'<div style="font-size:10pt;text-align:center">Do the sums. Your three answers, in order, open the <b>{colour.upper()}</b> lock.</div></div></div>')


def tonight_note():
    return (f'<div class="cut" style="width:96mm;padding:8mm;background:#fbf7ee;border:0.3mm solid #d8cfbd;text-align:center">'
            f'<div class="hand" style="color:{RED_INK};font-size:38pt;font-weight:700;line-height:1.05">Tonight.<br>Together.</div>'
            f'<div class="hand" style="color:#2b2b2b;font-size:17pt;line-height:1.2;margin-top:5mm">Bring the parcel to dinner.<br>Don\'t touch the strings<br>until the telephone rings.</div>'
            f'<div class="hand" style="color:#2b2b2b;font-size:24pt;margin-top:3mm">R.A.</div></div>')


def outbox_slip(colour, prompt, lines):
    rules = f'<div style="height:9mm;border-bottom:0.3mm dotted {NAVY}"></div>' * lines
    return (f'<div class="card cut {colour}" style="width:90mm;padding:3mm;color:{NAVY}"><div class="inner" style="gap:1mm">'
            f'<div class="banner {colour}" style="font-size:10pt">The Outbox · Agent {colour.title()}</div>'
            f'<div style="font-size:10.5pt;line-height:1.5;margin-top:1mm">{prompt}</div>{rules}'
            f'<div style="font-size:7pt;margin-top:1.5mm">Leave this in the basket tonight.</div></div></div>')


def day17():
    total = 2
    return [
        parent(17, total),
        sheet(17, 2, total, "cream card",
              boarding_pass("blue", [
                  ("Gate", "My plane has 23 rows, with 4 seats in each row. There are 85 passengers. How many seats are empty?"),
                  ("Row", "I packed 50 biscuits. I ate 6 a day for 8 days. How many are left?"),
                  ("Seat", "I'm thinking of a number. I double it, then add 6, and I get 24. What is my number?"),
              ], 11)
              + boarding_pass("orange", [
                  ("Gate", "I had 10 biscuits. I ate 5. How many are left?"),
                  ("Row", "I saw 4 red birds and 4 blue birds. How many birds?"),
                  ("Seat", "6 people were on the bus. 2 got off. How many are left?"),
              ], 14)
              + tonight_note()
              + outbox_slip("blue", "The Professor doesn't know what Rowan's letter says. What should we tell him?", 4)
              + outbox_slip("orange", "Is Rowan a thief?<br>☐ Yes &nbsp;&nbsp; ☐ No<br>Tell the Professor:", 2),
              "Boarding passes · R.A.'s message · Outbox slips"),
    ]


def number_slip(colour):
    c = BLUE if colour == "blue" else ORANGE
    boxes = f'<div style="width:18mm;height:20mm;border:0.4mm solid {c}"></div>' * 3
    return (f'<div class="card cut {colour}" style="width:85mm;padding:3mm;color:{NAVY}"><div class="inner" style="gap:2.5mm;align-items:center">'
            f'<div class="banner {colour}" style="font-size:10pt;width:100%">Agent {colour.title()} · listen</div>'
            f'<div style="font-size:9.5pt;text-align:center">Write down your three numbers.</div>'
            f'<div style="display:flex;gap:4mm">{boxes}</div></div></div>')


def register_page():
    signature = lambda name: f'<div class="hand" style="flex:1;font-size:23pt;line-height:1;text-align:center;color:#2b2b2b">{name}</div>'
    blank = lambda name, c: (f'<div style="flex:1;text-align:center"><div style="height:13mm;border-bottom:0.4mm solid {c}"></div>'
                             f'<div style="font-size:9pt;margin-top:1mm;color:{c}">{name}</div></div>')
    row = lambda year, cells: (f'<div style="display:flex;align-items:center;gap:5mm;min-height:27mm;border-top:0.3mm solid {NAVY};padding:2mm 0">'
                               f'<div class="serif" style="font-size:22pt;font-weight:700;width:20mm">{year}</div>{cells}</div>')
    faded = '<div class="hand" style="flex:1;font-size:17pt;text-align:center;color:#b9ad97">(too faded to read)</div>'
    return (f'<div class="card cut" style="width:150mm;color:{NAVY}"><div class="inner" style="gap:1mm">{emblem(22)}'
            f'<div class="serif" style="font-size:22pt;font-weight:700;letter-spacing:.08em;text-align:center">THE REGISTER OF KEEPERS</div>'
            f'<div style="font-size:9pt;text-align:center;margin-bottom:3mm">Two Keepers. Fifty years. Then two more.</div>'
            f'{row("1926", faded)}{row("1976", signature("Rowan Ashwood") + signature("Thistlewick"))}'
            f'{row("2026", blank("Agent Blue", BLUE) + blank("Agent Orange", ORANGE))}'
            f'<div style="border-top:0.3mm solid {NAVY};padding-top:3mm" class="hand"><div style="font-size:17pt;line-height:1.2;color:{RED_INK}">'
            f'I told you I put you in the records. This is your page.<br>Don\'t sign it yet. You will know when. R.A.</div></div></div></div>')


def waiting_card(colour):
    return (f'<div class="card cut {colour}" style="width:85mm;height:55mm;padding:2.5mm;color:{NAVY}"><div class="inner" style="padding:2.5mm;gap:1.5mm;align-items:center;text-align:center">'
            f'{emblem(13)}<div class="banner {colour}" style="font-size:11pt;width:100%">Keeper in waiting</div>'
            f'<div style="font-size:12pt">Agent {colour.title()}</div><div style="font-size:8pt">Chosen by R. Ashwood, Keeper since 1976</div></div></div>')


def day18():
    total = 5
    blue_msg = ("Agents,<br>Canada! The snow is up to my knees and my moustache has frozen solid.<br>"
                "I have read what you told me about Rowan's letter. Twice. Then I had to sit down on a log.<br>"
                "Keep a pencil ready. I think the telephone is about to ring, and I don't think it will be me.")
    orange_msg = ("Agent Orange,<br>I am in Canada!<br>Snow up to my knees!<br>I read your note.<br>I had to sit down.<br>"
                  "Get a pencil.<br>The phone will ring.<br>It will not be me!")
    return [
        parent(18, total),
        sheet(18, 2, total, "photo paper or cream card", postcard_fronts("canada"), "Postcard fronts"),
        sheet(18, 3, total, "cream card", postcard_back("blue", blue_msg, 10) + postcard_back("orange", orange_msg, 13), "Postcard backs"),
        sheet(18, 4, total, "cream card",
              atlas_label("blue", 10, "Canada", "5 dollars", "The Magic Doll, page 112", "1986")
              + atlas_label("orange", 10, "USA", "5 dollars", "The Magic Doll, page 112", "1986")
              + number_slip("blue") + number_slip("orange"),
              "Atlas labels · number slips"),
        sheet(18, 5, total, "cream card", register_page() + waiting_card("blue") + waiting_card("orange"), "The Register · Keeper cards"),
    ]


EMOJI_FONT = "Apple Color Emoji, Segoe UI Emoji, sans-serif"
FLOOR_WALKS = [("B2", "3 squares north, then 2 squares east", "D5", "2"),
               ("G7", "4 squares south, then 3 squares west", "D3", "4"),
               ("A4", "2 squares east, 3 squares north, then 3 squares east", "F7", "8")]
FLOOR_STARTS = {"B2": "7", "G7": "5", "A4": "3"}
FLOOR_PICTURES = {"F2": ("🐢", "6"), "B6": ("🐸", "1"), "G5": ("🐍", "9"),
                  "C1": ("🪔", "4"), "E8": ("☀️", "2"), "H3": ("🌵", "8"), "A8": ("🐘", "3"), "D7": ("🦜", "5")}


def chamber_floor():
    rnd = random.Random(19)
    s, m, top = 20.5, 10, 10
    size = 8 * s + 2 * m
    fixed = {**FLOOR_STARTS, **{end: digit for _, _, end, digit in FLOOR_WALKS}}
    cells = []
    for row in range(8, 0, -1):
        for col in range(8):
            name = f"{'ABCDEFGH'[col]}{row}"
            x, y = m + col * s, top + (8 - row) * s
            dark = (col + 1 + row) % 2 == 0
            cells.append(f'<rect x="{x}" y="{y}" width="{s}" height="{s}" fill="{"#d9cba9" if dark else "none"}" stroke="{NAVY}" stroke-width="0.25"/>')
            if name in FLOOR_PICTURES:
                picture, digit = FLOOR_PICTURES[name]
                cells.append(f'<text x="{x + s / 2}" y="{y + 9.5}" font-size="8" text-anchor="middle" font-family="{EMOJI_FONT}">{picture}</text>')
                base, height = y + 18.2, 7.5
            else:
                digit = fixed.get(name) or str(rnd.randint(0, 9))
                base, height = y + 14, 10.5
            cells.append(f'<text x="{x + s / 2}" y="{base}" font-size="{height}" text-anchor="middle" fill="{NAVY}" font-family="Cormorant Garamond" font-weight="700" style="font-variant-numeric:lining-nums">{digit}</text>')
            if digit in "69":
                cells.append(f'<line x1="{x + s / 2 - 2}" y1="{base + 1.2}" x2="{x + s / 2 + 2}" y2="{base + 1.2}" stroke="{NAVY}" stroke-width="0.4"/>')
    edge = f'font-size="4.5" text-anchor="middle" fill="{NAVY}" font-family="Cormorant Garamond" font-weight="700"'
    for i in range(8):
        cx, cy = m + i * s + s / 2, top + (7 - i) * s + s / 2 + 1.6
        cells.append(f'<text x="{cx}" y="{top - 1.8}" {edge}>{"ABCDEFGH"[i]}</text><text x="{cx}" y="{top + 8 * s + 5}" {edge}>{"ABCDEFGH"[i]}</text>')
        cells.append(f'<text x="{m - 3.5}" y="{cy}" {edge} style="font-variant-numeric:lining-nums">{i + 1}</text><text x="{m + 8 * s + 3.5}" y="{cy}" {edge} style="font-variant-numeric:lining-nums">{i + 1}</text>')
    word = f'font-size="3" text-anchor="middle" fill="{RED_INK}" font-family="Special Elite" letter-spacing="1"'
    mid = top + 4 * s
    cells.append(f'<text x="{size / 2}" y="{top - 6.2}" {word}>↑ NORTH ↑</text><text x="{size / 2}" y="{top + 8 * s + 9}" {word}>SOUTH</text>')
    cells.append(f'<text x="2.6" y="{mid}" {word} transform="rotate(-90 2.6 {mid})">WEST</text><text x="{size - 1.6}" y="{mid}" {word} transform="rotate(90 {size - 1.6} {mid})">EAST</text>')
    board = (f'<svg viewBox="0 0 {size} {top + 8 * s + 11}" width="{size}mm" height="{top + 8 * s + 11}mm" xmlns="http://www.w3.org/2000/svg">'
             f'{"".join(cells)}<rect x="{m}" y="{top}" width="{8 * s}" height="{8 * s}" fill="none" stroke="{NAVY}" stroke-width="0.8"/></svg>')
    return (f'<div class="cut" style="width:{size + 4}mm;padding:2mm;color:{NAVY}">'
            f'<div style="display:flex;align-items:center;justify-content:center;gap:4mm;margin-bottom:1mm"><div>{emblem(13)}</div>'
            f'<div><div class="serif" style="font-size:19pt;font-weight:700;letter-spacing:.1em;line-height:1.15">THE CHAMBER FLOOR</div>'
            f'<div style="font-size:8pt">Copied from the Chamber of Two Courts. The numbers lie where the guardians stand.</div></div></div>{board}</div>')


def placement_card(colour, rows, intro, outro, size_pt):
    c = BLUE if colour == "blue" else ORANGE
    court = "cream" if colour == "blue" else "red"
    lines = "".join(
        f'<div style="display:flex;align-items:center;gap:3mm;border-bottom:0.3mm dotted {NAVY};padding:1.5mm 0">'
        f'<b class="serif" style="font-size:20pt;width:7mm;font-variant-numeric:lining-nums">{i}</b><div style="flex:1;font-size:{size_pt}pt;line-height:1.35">{text}</div>'
        f'<div style="width:15mm;height:15mm;border:0.4mm dashed {c}"></div></div>'
        for i, text in enumerate(rows, 1))
    return (f'<div class="card cut {colour}" style="width:120mm;padding:3mm;color:{NAVY}"><div class="inner" style="gap:1.5mm">'
            f'<div class="banner {colour}" style="font-size:10pt">Agent {colour.title()} · the {court} court</div>'
            f'<div style="font-size:{size_pt * 0.85:.1f}pt;line-height:1.35">{intro}</div>{lines}'
            f'<div style="font-size:{size_pt * 0.85:.1f}pt;line-height:1.35">{outro}</div></div></div>')


def shared_atlas_label(stop, region, note, story, year):
    return (f'<div class="label cut" style="width:95mm;border-width:0.6mm">'
            f'<div style="display:flex;justify-content:space-between;align-items:center"><div class="t">The Atlas of Notes</div><div style="font-size:8pt">Stop {stop}</div></div>'
            f'<div class="rule"></div><div><b>{esc(region)}</b> · {esc(note)}</div><div>Story: {esc(story)}</div>'
            f'<div>Collected {year} · <span class="hand" style="font-size:13pt">R.A.</span></div>'
            f'<div>Delivered to <b>both agents</b>. One note, shared: keep it in the Atlas.</div></div>')


def day19():
    total = 5
    blue_msg = ("Agents,<br>Rome! A pigeon has been staring at my sandwich for an hour.<br>"
                "Enclosed: the chamber floor, copied square for square. Agent Blue, your card is written like an old treasure map: "
                "a square to start on, then paces by the compass. <b>Stand your guardian where the walk ends</b>, not where it begins. "
                "The treasure is never where you think.")
    orange_msg = ("Agent Orange,<br>I am in Rome!<br>A pigeon wants my sandwich!<br>Look at the big floor.<br>"
                  "Find the pictures on your card.<br>Stand a guardian on each one.<br>Lift it up. Find the number!")
    big = f"font-family:{EMOJI_FONT};font-size:24pt;vertical-align:middle"
    blue_card = placement_card("blue", [f"Start on <b>{start}</b>. Walk {walk}." for start, walk, _, _ in FLOOR_WALKS],
                               "Three guardians, three walks. Find each start square, then pace it out by the compass.",
                               "Stand a guardian where each walk <b>ends</b>. A true walk always ends on a pale square. "
                               "Lift the guardian and write down the number underneath. 1, 2, 3 open the <b>BLUE</b> lock.", 11)
    orange_card = placement_card("orange", [f"Stand a guardian on the <span style='{big}'>{p}</span>" for p in ("🐢", "🐸", "🐍")],
                                 "Three guardians. Three pictures.",
                                 "Lift each guardian. Write the number in the box. 1, 2, 3 open the <b>ORANGE</b> lock.", 14)
    rowan_note = (f'<div class="card cut" style="width:124mm;border-color:{RED_INK};color:{NAVY}"><div class="inner" style="align-items:center">'
                  f'{red_noise_text(["I borrowed two pieces back.", "Here they are.", "Two more to come.", "R.A."], 110, 46, 190, 7.5)}'
                  f'<div style="font-size:7.5pt">Found with the wooden pieces</div></div></div>')
    return [
        parent(19, total),
        sheet(19, 2, total, "photo paper or cream card", postcard_fronts("italy"), "Postcard fronts"),
        sheet(19, 3, total, "cream card", postcard_back("blue", blue_msg, 10) + postcard_back("orange", orange_msg, 13), "Postcard backs"),
        sheet(19, 4, total, "cream card", chamber_floor(), "The chamber floor"),
        sheet(19, 5, total, "cream card",
              shared_atlas_label(11, "Italy", "10 euros", "Buried Treasure, page 62", "1987")
              + blue_card + orange_card
              + evidence_label("blue", "1 wooden piece, borrowed and returned", "Rowan's map") + evidence_label("orange", "1 wooden piece, borrowed and returned", "Rowan's map")
              + biscuit_card(5, "Italy", "Cantuccini", "7 out of 10", "Hard as a Roman road. Dunk it first.")
              + rowan_note,
              "Atlas label · placement cards · evidence labels · biscuit card · Rowan's note"),
    ]


def cup_label(colour):
    c = BLUE if colour == "blue" else ORANGE
    return (f'<div class="cut" style="width:92mm;height:30mm;border:0.6mm solid {c};display:flex;flex-direction:column;align-items:center;justify-content:center;gap:1mm;color:{NAVY}">'
            f'<div class="serif" style="font-size:14pt;font-weight:700;letter-spacing:.1em">CATCH CUP · TOWER {colour.upper()}</div>'
            f'<div style="font-size:8.5pt">Hands off until the Engine has run.</div></div>')


def cup_disc(colour, code, key, partner, partner_key):
    c = BLUE if colour == "blue" else ORANGE
    symbols = " ".join(sym(s, 24) for s in encode(code, key))
    return (f'<div class="cut" style="width:54mm;height:54mm;border-radius:50%;border:0.6mm solid {c};display:flex;flex-direction:column;align-items:center;justify-content:center;gap:1mm;text-align:center;color:{NAVY}">'
            f'<div class="serif" style="font-size:9pt;font-weight:700;letter-spacing:.08em">AGENT {colour.upper()}</div>'
            f'<div style="font-size:8pt;line-height:1.25">Your numbers,<br>the Order\'s way:</div><div style="letter-spacing:.15em">{symbols}</div>'
            f'<div style="width:38mm;border-top:0.3mm solid {c}"></div>'
            f'<div style="font-size:9pt;line-height:1.3;width:40mm">Tell Agent {partner}:<br>his KEY is {sym(SYMBOLS[partner_key], 17)}</div></div>')


def passed_seal(colour):
    return (f'<div class="cut" style="width:40mm;height:40mm;border-radius:50%;border:0.8mm double {RED_INK};display:flex;flex-direction:column;align-items:center;justify-content:center;color:{RED_INK};text-align:center;transform:rotate(-8deg)">'
            f'<div class="serif" style="font-size:7.5pt;font-weight:700;letter-spacing:.1em">THE KEEPERS\' TEST</div>'
            f'<div class="serif" style="font-size:17pt;font-weight:700;letter-spacing:.08em;line-height:1.1">PASSED</div>'
            f'<div style="font-size:7pt">Agent {colour.title()} · 20 Dec 2026</div></div>')


def day20():
    total = 4
    blue_key, orange_key = 6, 9
    blue_letter = letter([
        "Agent Blue,",
        "Today is the day. Both towers are standing. Only the bridge is missing.",
        "Cogwell built the Meridian Engine in 1898 for one purpose: to test new Keepers. One person cannot run it. It takes two.",
        "Build the bridge <b>together</b>. Then send one marble each from the top of your own tower, at the very same moment.",
        "When both marbles land in the catch cups, the Engine has run. Hands off the cups until then. The old machine room will send me word, and I shall ring at once.",
        "I am too nervous to eat my breakfast.",
    ], ps=False)
    orange_letter = letter([
        "Agent Orange,",
        "Today we test the Engine!",
        "Build the bridge with Agent Blue.",
        "Count 3, 2, 1. Drop your marbles together.",
        "Do they both land in the cups?",
        "Then wait for the telephone!",
    ], big=True, ps=False)
    rule = lambda n, text: f'<div style="display:flex;gap:3mm;align-items:baseline"><b style="font-size:16pt">{n}</b><span>{text}</span></div>'
    test_card = simple_card("plain", "The Keepers' test", (
        '<div style="font-size:8.5pt;text-align:center">Cogwell\'s Meridian Engine · built 1898 · to be run by two</div>'
        '<div style="font-size:11.5pt;line-height:1.3;display:flex;flex-direction:column;gap:1.5mm">'
        + rule(1, "Finish <b>both</b> towers.")
        + rule(2, "Build the bridge <b>together</b>. One holds, one fixes. Then swap.")
        + rule(3, "One marble each. Count down together: 3, 2, 1. Let go at the same moment.")
        + rule(4, "Both marbles must reach the catch cups. If one sticks, mend the Engine together and go again.")
        + rule(5, "Hands off the cups until the Engine has run. No peeking. Cogwell is watching.")
        + '</div><div style="font-size:8pt;text-align:center">Nobody has ever passed this test alone.</div>'), width=130)
    certificate = (f'<div class="card cut" style="width:150mm;color:{NAVY}"><div class="inner" style="gap:2mm;align-items:center;text-align:center">'
                   f'<div class="stamp" style="top:9mm;right:7mm;font-size:13pt">PASSED</div>{emblem(20)}'
                   f'<div class="serif" style="font-size:22pt;font-weight:700;letter-spacing:.08em">THE KEEPERS\' TEST IS PASSED</div>'
                   f'<div style="font-size:10.5pt;line-height:1.5">On 20 December 2026 Cogwell\'s Meridian Engine ran again.<br>'
                   f'It was built and run by <b style="color:{BLUE}">Agent Blue</b> and <b style="color:{ORANGE}">Agent Orange</b>, together.<br>'
                   f'It had not run since 1976.</div><div class="rule" style="width:100%"></div>'
                   f'<div class="hand" style="font-size:18pt;line-height:1.15;color:{RED_INK}">I knew it would run for you.<br>The last two pieces come tomorrow. R.A.</div></div></div>')
    return [
        parent(20, total),
        sheet(20, 2, total, "cream card", blue_letter, "Agent Blue's letter"),
        sheet(20, 3, total, "cream card", orange_letter, "Agent Orange's letter"),
        sheet(20, 4, total, "cream card",
              test_card + cup_label("blue") + cup_label("orange")
              + cup_disc("blue", "571", blue_key, "Orange", orange_key) + cup_disc("orange", "386", orange_key, "Blue", blue_key)
              + certificate + passed_seal("blue") + passed_seal("orange"),
              "Test card · cup labels · cup discs · certificate · seals"),
    ]


def day01():
    total = 5
    img = lambda src, w: f'<img class="cut" src="art/{src}" style="width:{w}">'
    return [
        parent(1, total),
        sheet(1, 2, total, "cream card", img("agent-card-blue.jpg", "85mm") + img("agent-card-orange.jpg", "85mm") + img("journal-blue.jpg", "120mm") + img("journal-orange.jpg", "120mm"), "Agent cards 85 x 55 mm · journal labels"),
        sheet(1, 3, total, "cream card", f'<img class="cut" src="art/mission-blue.jpg" style="height:148mm">' + f'<img class="cut" src="art/mission-orange.jpg" style="height:148mm">' + img("supply-tag.jpg", "70mm"), "Mission cards · supply drop tag"),
        sheet(1, 4, total, "cream card", img("outbox-blue.jpg", "92mm") + img("outbox-orange.jpg", "92mm") + img("trail-tags.jpg", "180mm"), "Outbox slips · trail tags"),
        sheet(1, 5, total, "photo paper or cream card", img("photo-study-1-nov.jpg", "152.4mm") + img("photo-study-28-nov.jpg", "152.4mm"), "Photographs 6 x 4 in"),
    ]


B = "<b style='color:#2f5d8a'>Blue</b>"
O = "<b style='color:#c4581f'>Orange</b>"
STEER = " If they're stuck or pick the wrong place, steer them: the next postcard says they were right."

PARENTS = {
    1: dict(
        title="Tuesday 1 December: Recruitment",
        outbox="yes, Fig. 8 and Fig. 9 come back in the basket tonight",
        figures=[
            ("Agent card, Agent Blue", f"{B}'s airmail envelope"),
            ("Agent card, Agent Orange", f"{O}'s airmail envelope"),
            ("Journal label, Agent Blue", "Stick on the front of a kraft notebook: Blue's journal"),
            ("Journal label, Agent Orange", "Stick on the front of a kraft notebook: Orange's journal"),
            ("Mission card (Field Order No. 1), Agent Blue", f"{B}'s airmail envelope, with Fig. 1"),
            ("Mission card, Agent Orange", f"{O}'s airmail envelope, with Fig. 2"),
            ("Supply drop luggage tag", "Tied to the basket handle"),
            ("Outbox oath slip, Agent Blue", "Inside the back cover of Blue's journal"),
            ("Outbox oath slip, Agent Orange", "Inside the back cover of Orange's journal"),
            ("Six trail tags (top row blue, bottom row orange)", "Cut apart. Tape a postmark sticker (still on its backing) in each circle. Peg or tape along the wool trails, 3 per trail"),
            ("Photo 'The study, 1 Nov' (the Stone on the desk)", "Inside the front cover of Blue's journal"),
            ("Photo 'The study, 28 Nov' (the empty case)", "Inside the front cover of Orange's journal"),
        ],
        needs=["The basket, two kraft notebooks, blue and orange wool, 6 postmark stickers, two airmail envelopes, two pens, the iPad"],
        tonight=[
            "<b>The journals.</b> Stick the Blue journal label (Fig. 3) on one kraft notebook. Tuck the photo of the study with the Stone on the desk (Fig. 11) inside its front cover, and Blue's Outbox oath slip (Fig. 8) inside its back cover. Do the same for Orange: label (Fig. 4), the empty-case photo (Fig. 12) inside the front, and the oath slip (Fig. 9) inside the back. The photos are a before and after.",
            "<b>The envelopes.</b> Mark two airmail envelopes B and O. Blue's gets his agent card (Fig. 1) and his mission card (Fig. 5); Orange's gets his agent card (Fig. 2) and mission card (Fig. 6).",
            "<b>The trails.</b> Cut the six trail tags apart (Fig. 10) and tape a postmark sticker, still on its backing, in each circle. Hide Blue's journal at the end of one downstairs route and Orange's at the end of a different route of about the same length. Tie both wools to the basket handle and run each to its journal, taping the three matching tags along the way. Nothing on the stairs.",
            "<b>The basket.</b> On the kitchen table, with the supply drop tag (Fig. 7) on the handle. Inside: both envelopes and two pens on top, the iPad hidden underneath a tea towel.",
            "<b>The iPad.</b> Open the /terminal page, turn the volume up and tap Arm terminal; set Auto-Lock to Never. On your phone, open /control and check it says 'iPad ready'.",
        ],
        morning=[
            "When they're standing at the basket, press Ring on Day 1 'Recruitment'. They answer and the Professor speaks for about 90 seconds, ending with 'Follow your threads'.",
            "Each opens their own envelope, then follows their own thread, collecting the three tags.",
            "At the end each finds their journal with a photo inside. Get them together to compare: the Stone has gone from the case.",
            "Each finds the Outbox slip in the back of their journal, signs the oath and answers 'What is missing from the study?'. The slips go back in the basket.",
        ],
        after=["Read the Outbox slips tonight (you answer them on Day 2). Stickers go on page 1 of the journals; wind up the wool and keep it."],
    ),
    2: dict(
        title="Wednesday 2 December: The Field Kit",
        ps="yes, on Fig. 1 and Fig. 2, answering what each wrote on their Day 1 Outbox slip (e.g. 'P.S. Correct, the Stone. Well spotted.')",
        codes=[("Blue lock", "417"), ("Orange lock", "283")],
        figures=[
            ("Letter from the Professor to Agent Blue", f"{B}'s airmail envelope (write your P.S. on the dotted line first)"),
            ("Letter to Agent Orange (big print)", f"{O}'s airmail envelope (write your P.S. first)"),
            ("Specimen card, Agent Blue (compass rose, tiny ring of text)", f"{B}'s envelope, with Fig. 1"),
            ("Specimen card, Agent Orange", f"{O}'s envelope, with Fig. 2"),
            ("Padlock tag, blue", "Tie or tape to the padlock you set to 417. Keep all month"),
            ("Padlock tag, orange", "Tie or tape to the padlock you set to 283. Keep all month"),
            ("'Order Field Kit' tag", "Tape onto the detective kit box"),
            ("'The Order's Atlas' card", "Tuck inside the Usborne book's front cover, on the map"),
            ("'Field mirrors' note", "Inside the locked box, with the two mirrors"),
        ],
        needs=["The detective kit (the whole box)", "The Usborne book", "The two folding mirrors", "The lockable box and both padlocks", "Two airmail envelopes (B and O)"],
        tonight=[
            "<b>Your P.S.</b> Read the Outbox slips from last night. On each boy's letter (Blue Fig. 1, Orange Fig. 2), write one line on the dotted P.S. line answering what he wrote, as the Professor.",
            "<b>The envelopes.</b> Blue's airmail envelope gets his letter (Fig. 1) and his compass-rose specimen card (Fig. 3). Orange's gets his letter (Fig. 2) and specimen card (Fig. 4). The letters tell them to find three tiny numbers on the card with the magnifying glass.",
            "<b>The padlocks.</b> Set one padlock to 417 and tie the blue padlock tag (Fig. 5) on it; set the other to 283 with the orange tag (Fig. 6). The tags stay on all month so each boy knows his lock.",
            "<b>The box.</b> Put the two mirrors and the 'Field mirrors' note (Fig. 9) in the box and lock it with both padlocks.",
            "<b>The kit and the Atlas.</b> Tape the 'Order Field Kit' tag (Fig. 7) on the detective kit box. Tuck 'The Order's Atlas' card (Fig. 8) inside the Usborne book's front cover, on the map.",
            "<b>The basket:</b> both envelopes, the kit, the book and the locked box. Open /terminal on the iPad and tap it once.",
        ],
        morning=[
            "<b>The call.</b> When they find the basket, press <b>The Field Kit</b> on /control (iPad tapped once and awake). About two minutes; it ends on its own.",
            "Each reads his letter, then uses the kit's magnifying glass on his specimen card, reading clockwise from the star.",
            "Each opens his own padlock; the box opens only with both. One mirror each.",
            "With the kit's ink pad, each puts a thumbprint on his Day 1 agent card. Agent cards go back in the journals.",
        ],
        answers=["Blue: 4, 1, 7 hidden in the ring = 417.", "Orange: 2, 8, 3 = 283."],
    ),
    3: dict(
        title="Thursday 3 December: The sealed parcel",
        figures=[
            ("Mirror card, Agent Blue (backwards writing)", f"{B}'s envelope"),
            ("Mirror card, Agent Orange", f"{O}'s envelope"),
            ("Evidence label, Blue: 'Photograph, study window'", "On an evidence bag (or envelope) holding Fig. 9"),
            ("Evidence label, Orange: 'Photograph, case lock'", "On an evidence bag (or envelope) holding Fig. 10"),
            ("R.A. seal strip ('Sealed by R.A. ...')", "Across the string knot on the wrapped parcel"),
            ("'Do not open' parcel label", "On top of the wrapped parcel"),
            ("'I knew you'd peek' note", "Inside the book's hollow, on top of the inner envelope"),
            ("'For the Keepers. Not yet.' label", "On the inner envelope inside the hollow (holds the parcel-contents pack)"),
            ("Photo 'The window, 28 Nov'", "In Blue's evidence bag, under the sofa cushions"),
            ("Photo 'The case lock, 28 Nov'", "In Orange's evidence bag, in the fridge"),
        ],
        needs=["The hollowed book, brown paper, string", "An envelope for inside the hollow, the long key, and the parcel-contents pack (Rowan's letters and photo)", "Two evidence bags (or airmail envelopes if the photos don't fit)", "Two airmail envelopes (B and O)"],
        tonight=[
            "<b>The sealed parcel (a one-off job).</b> This is the hollowed book, wrapped up so the boys are forbidden to open it until Day 17. Take an ordinary envelope, stick the 'For the Keepers. Not yet.' label (Fig. 8) on it, fill it with Rowan's letters, the long key and the glowing-box photo (see the separate 'parcel-contents' pack), seal it and put it in the book's hollow. On top of it lay the 'I knew you'd peek' note (Fig. 7), so if they do sneak a look they find a joke instead of a spoiler. Close the book, wrap it in brown paper, tie string round it both ways, put the R.A. seal strip (Fig. 5) across the knot so any tampering shows, and stick the 'Do not open' label (Fig. 6) on top.",
            "<b>The evidence.</b> Put the window photo (Fig. 9) in an evidence bag with Blue's evidence label (Fig. 3) and hide it under the sofa cushions. Put the case-lock photo (Fig. 10) in a bag with Orange's label (Fig. 4) and put it in the fridge. Both photos quietly show that nothing was forced.",
            "<b>The envelopes.</b> Blue's envelope gets his backwards-writing mirror card (Fig. 1); Orange's gets his (Fig. 2). Each card, read in a mirror, says where his evidence is.",
            "<b>The basket:</b> the parcel and both envelopes. Arm the iPad.",
        ],
        morning=[
            "Press Ring on Day 3 'About that parcel'. The Professor is rattled and tells them not to open it.",
            "Each reads his mirror card with his mirror and fetches his evidence bag.",
            "The photos go in their journals (the board arrives on Saturday). The parcel stays in plain view, unopened, until Day 17.",
        ],
        answers=["Blue: LOOK UNDER THE SOFA CUSHIONS.", "Orange: IN THE FRIDGE.", "Both photos show nothing was forced. Let them notice."],
    ),
    4: dict(
        title="Friday 4 December: Thistlewick's lenses",
        codes=[("Blue lock", "952"), ("Orange lock", "614")],
        figures=[
            ("Letter to Agent Blue", f"{B}'s envelope"),
            ("Letter to Agent Orange", f"{O}'s envelope"),
            ("Lens frame, Agent Blue", "Cut out the square window, glue a red square behind. Into Blue's envelope"),
            ("Lens frame, Agent Orange", "Same, into Orange's envelope"),
            ("Red scribble card, Agent Blue (hidden 952)", f"{B}'s envelope"),
            ("Red scribble card, Agent Orange (hidden 614)", f"{O}'s envelope"),
            ("Biscuit Rankings No. 1", "Inside the locked box, with two biscuits"),
        ],
        needs=["Two of the red plastic squares, glue", "Two biscuits", "Two airmail envelopes"],
        tonight=[
            "<b>Test first.</b> Hold a red plastic square over Blue's red scribble card (Fig. 5): the blue digits should stand out. If they don't, reprint that sheet with colour set to vivid or photo.",
            "<b>The lenses.</b> Cut out both lens frames (Blue Fig. 3, Orange Fig. 4), cut out the square window in each and glue a red square behind it. These are 'the Professor's lenses from 1976' and they come back all month.",
            "<b>The envelopes.</b> Blue's gets his letter (Fig. 1), lens (Fig. 3) and red scribble card (Fig. 5). Orange's gets his letter (Fig. 2), lens (Fig. 4) and card (Fig. 6).",
            "<b>The box.</b> Two biscuits and the first Biscuit Rankings card (Fig. 7). Lock with 952 on the blue lock and 614 on the orange lock.",
            "<b>The basket:</b> both envelopes and the box.",
        ],
        morning=[
            "Each looks through his lens at his scribble card to find his code, and opens his own lock. They share the biscuits.",
            "Lenses go in their journals.",
        ],
        answers=["Blue: 952.", "Orange: 614."],
    ),
    5: dict(
        title="Saturday 5 December: The evidence box (about 40 minutes)",
        figures=[
            ("INCIDENT BOARD header", "Pin across the top of the corkboard"),
            ("'STUDY, 28 NOV' evidence box label", "On the lid of a cardboard box"),
            ("Case file, Agent Blue", "Inside the evidence box"),
            ("Case file, Agent Orange", "Inside the evidence box"),
            ("Footprint-to-height chart", "Inside the evidence box"),
            ("Lifted print card", "In an evidence bag with Fig. 7, inside the box"),
            ("Evidence label, Blue: lifted fingerprint", "On the bag holding Fig. 6"),
            ("Evidence label, Orange: torn photograph, piece 1", "On the bag holding the LEFT piece of Fig. 9"),
            ("Jaipur 1984 photo (tear at the tick marks)", "Tear into three. LEFT piece in Orange's bag today. Hide the RIGHT piece (Day 9) and MIDDLE piece (Day 12)"),
            ("'T. & R.A., Jaipur, 1984' back label", "Glue to the back of the MIDDLE piece. Put away until Day 12"),
        ],
        needs=["Corkboard and pins", "A cardboard box, the kit's caution tape and evidence markers", "Cornflour, a dark tray or mat, a large adult shoe that isn't yours", "Two evidence bags"],
        tonight=[
            "<b>The Incident Board.</b> Pin the INCIDENT BOARD header (Fig. 1) across the top of the corkboard and hang it in the kitchen. From today all the evidence goes on it.",
            "<b>The torn photo.</b> Tear the Jaipur photo (Fig. 9) into three at the tick marks. The LEFT piece goes in an evidence bag with Orange's label (Fig. 8) for today. Glue the 'T. & R.A., Jaipur, 1984' label (Fig. 10) on the back of the MIDDLE piece. Hide the middle and right pieces: they come back on Days 9 and 12.",
            "<b>The lifted print.</b> Put the lifted print card (Fig. 6) in an evidence bag with Blue's label (Fig. 7).",
            "<b>The evidence box.</b> Stick the 'STUDY, 28 NOV' label (Fig. 2) on the lid of a cardboard box. Inside: both evidence bags, both case files (Blue Fig. 3, Orange Fig. 4), the footprint chart (Fig. 5) and the kit's evidence markers. Tape it shut.",
            "<b>The footprint.</b> Press a large adult shoe (not your usual one) into cornflour and then onto a dark tray, and set it by the basket. Put the evidence box in the basket with the caution tape on top.",
        ],
        morning=[
            "They tape off the basket with the caution tape and put evidence markers by the footprint.",
            "Blue measures the footprint's length and Orange its width; together they read the courier's height off the chart.",
            "They open the box, each opens his own bag, and everything goes on the board, linked with blue and orange wool.",
        ],
        answers=["Any height they read off the chart is right.", "Orange's piece shows only a wall, an elbow and a hat. Don't explain it."],
    ),
    6: dict(
        title="Sunday 6 December: The thief wants to be followed",
        outbox="yes, Fig. 7 and Fig. 8 come back tonight ('Who do you think R.A. is?')",
        codes=[("Blue lock", "738"), ("Orange lock", "125")],
        figures=[
            ("Letter to Agent Blue", f"{B}'s envelope"),
            ("Letter to Agent Orange", f"{O}'s envelope"),
            ("Evidence form, Agent Blue", f"{B}'s envelope"),
            ("Evidence form, Agent Orange", f"{O}'s envelope"),
            ("The Professor's fingerprint card", "Loose in the basket"),
            ("R.A.'s first note (red scribble)", "Inside the locked box"),
            ("Outbox slip, Agent Blue", f"{B}'s envelope"),
            ("Outbox slip, Agent Orange", f"{O}'s envelope"),
        ],
        needs=["Two airmail envelopes", "Pens"],
        tonight=[
            "<b>The box.</b> Put R.A.'s first note (Fig. 6, the red scribble message) inside and lock it: 738 blue, 125 orange. This is the day's big reveal: the thief left a friendly note.",
            "<b>The envelopes.</b> Blue's gets his letter (Fig. 1), evidence form (Fig. 3) and Outbox slip (Fig. 7). Orange's gets his letter (Fig. 2), evidence form (Fig. 4) and Outbox slip (Fig. 8).",
            "<b>The basket:</b> both envelopes, the Professor's fingerprint card (Fig. 5) loose on top, pens and the box. Arm the iPad.",
        ],
        morning=[
            "They compare the lifted print on the board with their own thumbprints and the Professor's card. It matches nobody.",
            "Each fills in his evidence form. The 'No' answers give his code.",
            "Inside the box is R.A.'s note: they read it through the red lenses. Then press Ring on Day 6.",
            "Outbox slips ('Who do you think R.A. is?') go back in the basket. R.A.'s note goes in the middle of the board.",
        ],
        answers=["Blue: No 7, No 3, No 8 = 738.", "Orange: No 1, No 2, No 5 = 125."],
    ),
    7: dict(
        title="Monday 7 December: Prague",
        outbox="yes, trail card 1 (Fig. 14) comes back tonight",
        ps="yes, under Fig. 3 and Fig. 4, answering their Day 6 'Who is R.A.?' vaguely: 'P.S. Interesting theory.'",
        codes=[("Blue lock", "360"), ("Orange lock", "847")],
        figures=[
            ("Prague postcard picture", "Glue onto the back of Fig. 3"),
            ("Prague postcard picture", "Glue onto the back of Fig. 4"),
            ("Postcard message, Agent Blue (with symbols)", "Basket. Add a postmark sticker in the dotted box"),
            ("Postcard message, Agent Orange", "Basket. Add a postmark sticker"),
            ("Cipher wheel, large disc, Blue", "Basket, loose with a split pin (they build it)"),
            ("Cipher wheel, small disc, Blue", "Basket, with Fig. 5"),
            ("Atlas label, Blue: Czech Republic", "Stick on an airmail envelope holding Blue's Czech (or €10) note"),
            ("Cipher wheel, large disc, Orange", "Basket, with a split pin"),
            ("Cipher wheel, small disc, Orange", "Basket, with Fig. 8"),
            ("Atlas label, Orange: Poland", "Stick on an airmail envelope holding the Polish note"),
            ("Engine blueprint, Tower Blue", "Cover the digits with a scratch-off sticker. Hide with Engine batch 1"),
            ("Engine blueprint, Tower Orange", "Scratch-off over the digits. Hide with Engine batch 1"),
            ("Location note", "Write the Engine's hiding place on the line. Inside the locked box"),
            ("Trail card 1 (turtle): R.A.'s clue to the next stop", "Inside the locked box"),
            ("'What we know about R.A.' file", "Basket. Pinned on the Incident Board all month"),
        ],
        needs=["Czech 100 korun (or €10), Poland 10 złoty, 2 airmail envelopes, 4 split pins, 2 scratch-offs, Engine batch 1"],
        tonight=[
            "<b>The postcards.</b> Glue the Prague pictures (Fig. 1, 2) to the backs of the messages (Blue Fig. 3, Orange Fig. 4). Postmark stickers in the dotted boxes, then your P.S.",
            "<b>The Atlas envelopes.</b> Blue's label (Fig. 7) on an airmail envelope with the Czech note; Orange's (Fig. 10) with the Polish note.",
            "<b>The Engine.</b> Hide Engine batch 1 with both blueprints (Fig. 11, 12). Scratch-off stickers over each blueprint's digits (a Day 20 backup). Write the hiding place on the location note (Fig. 13) and put it in the box with trail card 1 (Fig. 14). Lock: 360 blue, 847 orange.",
            "<b>The trail (new).</b> Until Day 11 the box holds an R.A. card naming the next stop by an Atlas-map story; they work it out, write it on and return it, and the next postcard says 'just as you said'. The R.A. file (Fig. 15) goes in the basket.",
            "<b>The basket:</b> postcards, the four cipher-wheel discs (Fig. 5, 6, 8, 9) with four split pins, the Atlas envelopes, the R.A. file and the box. Arm the iPad.",
        ],
        morning=[
            "Press Ring on Day 7 'Arrived in Prague'. Each pins his small disc onto his big one, turns the KEY arrow to the ☀ symbol, and decodes the symbols on his postcard.",
            "The box: the location note (to the Engine) and trail card 1. Atlas envelopes into journals. Story (optional): Nail Soup, p82.",
            "Pin the R.A. file on the board; fact 1 is on Blue's postcard. Trail card 1: the turtle story on the Atlas map (Turkey)." + STEER,
        ],
        answers=["Blue ◆ ■ ☀ = 360 · Orange ✚ ▲ ★ = 847 · Trail: Turkey (the turtle story) · Blueprint backup digits, Day 20 only: Blue 571, Orange 386."],
    ),
    8: dict(
        title="Tuesday 8 December: Istanbul (a catch-up day)",
        outbox="yes, trail card 2 (Fig. 10) comes back tonight",
        codes=[("Blue lock", "258"), ("Orange lock", "136")],
        figures=[
            ("Istanbul postcard picture", "Glue onto the back of Fig. 3"),
            ("Istanbul postcard picture", "Glue onto the back of Fig. 4"),
            ("Postcard message, Agent Blue", "Basket"),
            ("Postcard message, Agent Orange", "Basket"),
            ("The captain's log, Agent Blue (six passengers)", "Basket, with a pencil"),
            ("Atlas label, Blue: Turkey 10 lira", "On an airmail envelope holding the 10 lira note"),
            ("Atlas label, Orange: Turkey 500,000 lira", "On an airmail envelope holding the 500,000 lira note"),
            ("The captain's log, Agent Orange (four passengers)", "Basket, with a pencil"),
            ("Biscuit Rankings No. 2", "In the box, with a Turkish delight each if you have them"),
            ("Trail card 2 (lamp)", "In the box"),
        ],
        needs=["Turkey 10 lira and 500,000 lira, two airmail envelopes", "Two pencils; both cipher wheels from yesterday", "Turkish delight if you have it"],
        tonight=[
            "<b>The postcards.</b> Glue an Istanbul picture (Fig. 1, Fig. 2) on the back of each message (Blue Fig. 3, Orange Fig. 4).",
            "<b>The Atlas envelopes.</b> Blue's label (Fig. 6) on an envelope with the 10 lira note; Orange's (Fig. 7) with the 500,000 lira note.",
            "<b>The box.</b> The Biscuit Rankings card (Fig. 9), trail card 2 (Fig. 10) and a Turkish delight each if you have them. Lock: 258, 136. No Court Figures today: they start tomorrow.",
            "<b>The basket:</b> postcards, both captain's logs (Blue Fig. 5, Orange Fig. 8), two pencils, the Atlas envelopes and the box. Make sure both cipher wheels are on the table or the Incident Board. Arm the iPad.",
        ],
        morning=[
            "Press Ring on Day 8 'What we know'. It recaps the whole case in plain words and explains the Engine pieces (a machine R.A. took apart; two towers, more pieces every few days, nothing to do with it today).",
            "Each reads his postcard and works through his captain's log with a pencil, crossing out passengers clue by clue. The last one left has a seat in Order symbols; with the cipher wheel (KEY on ☀, same as yesterday) that's his code. Let them use the Incident Board: they worked out 1.95 m from the footprint, and the R.A. file says one day ahead.",
            "R.A. file, fact 2 (on Blue's postcard): about 1.95 metres tall and carries a big old book. (The book is Rowan's half of the Atlas; don't say so.)",
            "Trail card 2: 'follow the lamp'. Leyla and the Lamp on the Atlas map (Arabia)." + STEER,
            "Bedtime story (optional): How the Turtle got its Shell, page 19.",
        ],
        answers=["Blue: row 5 (R.A., 1.95 m, Mon 7 Dec, big old book). Seat ⚓ ● ✚ = 258.",
                 "Orange: row 4 (R.A., 1.95 m, book). Seat ♥ ◆ ■ = 136.",
                 "If a wheel goes missing, KEY on ☀ gives: ☀ 0 · ♥ 1 · ⚓ 2 · ◆ 3 · ▲ 4 · ● 5 · ■ 6 · ★ 7 · ✚ 8 · ☾ 9.",
                 "Trail: Arabia (Leyla and the Lamp)."],
    ),
    9: dict(
        title="Wednesday 9 December: Arabia",
        outbox="yes, trail card 3 (Fig. 10) comes back tonight",
        codes=[("Blue lock", "804"), ("Orange lock", "172")],
        figures=[
            ("Arabia postcard picture", "Glue onto the back of Fig. 3"),
            ("Arabia postcard picture", "Glue onto the back of Fig. 4"),
            ("Postcard message, Agent Blue", "Basket"),
            ("Postcard message, Agent Orange", "Basket"),
            ("Atlas label with lamp-ink panel, Blue: Saudi 5 riyals", "Write 8 0 4 and 'R.A. 1979' in UV pen in the panel. On an airmail envelope with the riyal note"),
            ("Atlas label with lamp-ink panel, Orange: UAE 5 dirhams", "Write 1 7 2 and 'R.A. 1980' in UV pen. On an envelope with the dirham note"),
            ("Evidence label, Blue: torn photograph, piece 2", "On a bag holding the RIGHT Jaipur piece, in the box"),
            ("Evidence label, Blue: 2 Court Figures", "On a bag with two cream pawns, in the box"),
            ("Evidence label, Orange: 2 Court Figures", "On a bag with two red pawns, in the box"),
            ("Trail card 3 (sun)", "In the box"),
        ],
        needs=["Saudi 5 riyals, UAE 5 dirhams, two airmail envelopes", "The kit's UV pen and light", "The RIGHT Jaipur piece; two pawns each (cream for Blue, red for Orange); three evidence bags"],
        tonight=[
            "<b>The invisible codes</b> (ideally a day early, so the ink dries). With the kit's UV pen, write 8 0 4 and 'R.A. 1979' in the dashed panel on Blue's Atlas label (Fig. 5), and 1 7 2 and 'R.A. 1980' on Orange's (Fig. 6). Check they glow under the UV light.",
            "<b>The Atlas envelopes.</b> Blue's label on an envelope with the 5 riyal note; Orange's with the 5 dirham note.",
            "<b>The postcards.</b> Arabia pictures (Fig. 1, Fig. 2) glued on the back of each message (Blue Fig. 3, Orange Fig. 4).",
            "<b>The box.</b> The RIGHT piece of the torn Jaipur photo in a bag with Blue's label (Fig. 7), plus two cream pawns (label Fig. 8), two red pawns (label Fig. 9) and trail card 3 (Fig. 10). Lock: 804, 172.",
            "<b>The basket:</b> postcards, Atlas envelopes and the box. The UV light stays in the kit for them to find.",
        ],
        morning=[
            "Press Ring on Day 9 'Lamp-ink' when they find the basket. Each takes his Atlas label somewhere dark and shines the UV light on it to find his code.",
            "R.A. file, fact 3: the lamp also shows 'R.A. 1979' and 'R.A. 1980'. So R.A. has been in the Order for years, and knows lamp-ink.",
            "Blue's photo piece: let them try it against Orange's from Saturday. There's still a gap in the middle.",
            "The box also holds the first Court Figures. Nobody explains them yet; the China stop on Day 14 does.",
            "Trail card 3: 'where somebody stole the sun'. Stealing the Sun on the Atlas map (East Africa)." + STEER,
            "Bedtime story (optional): Leyla and the Lamp, page 11.",
        ],
        answers=["Blue: 804.", "Orange: 172.", "Trail: East Africa (Stealing the Sun)."],
    ),
    10: dict(
        title="Thursday 10 December: East Africa",
        outbox="yes, trail card 4 (Fig. 11) comes back tonight with their guess",
        codes=[("Blue lock", "643"), ("Orange lock", "433")],
        figures=[
            ("East Africa postcard picture", "Glue onto the back of Fig. 3"),
            ("East Africa postcard picture", "Glue onto the back of Fig. 4"),
            ("Postcard message, Agent Blue", "Basket"),
            ("Postcard message, Agent Orange", "Basket"),
            ("Atlas label, Blue: Uganda 5000", "On an airmail envelope with the 5000 note. Hold back until the locks open"),
            ("Atlas label, Orange: Uganda 1000", "On an airmail envelope with the 1000 note. Hold back until the locks open"),
            ("Mirror question card, Agent Blue", "Basket"),
            ("Mirror question card, Agent Orange", "Basket"),
            ("Location note", "Write where the mortar is hidden. Inside the locked box"),
            ("'Returned with thanks. R.A.' tag", "Tied to the wrapped mortar"),
            ("Trail card 4 (wave)", "In the box, with the location note"),
        ],
        needs=["Uganda 5000 and 1000, two airmail envelopes", "The granite pestle and mortar, brown paper, string", "Engine batch 2", "Both Day 8 captain's logs and each boy's Atlas envelopes from Days 7 to 9", "The jigsaws arrive today: put them away unseen"],
        tonight=[
            "<b>Check the evidence is findable.</b> Each boy's Day 8 captain's log and his three Atlas envelopes (Prague, Istanbul, Arabia) should be in his journal or on the board. If a log is lost, the answers are below.",
            "<b>The mortar.</b> Wrap the granite pestle and mortar in brown paper and tie on the 'Returned with thanks. R.A.' tag (Fig. 10). Hide it with Engine batch 2. The boys saw this mortar in the Day 1 study photos.",
            "<b>The location note.</b> Write the mortar's hiding place on the location note (Fig. 9) and lock it in the box with trail card 4 (Fig. 11): 643 blue, 433 orange.",
            "<b>The postcards and Atlas envelopes.</b> East Africa pictures (Fig. 1, Fig. 2) on the back of the messages (Blue Fig. 3, Orange Fig. 4). Blue's Atlas label (Fig. 5) with the Uganda 5000 note; Orange's (Fig. 6) with the 1000. Keep the new envelopes out of the basket until the locks open, or question 3 gets confusing.",
            "<b>The basket:</b> postcards, both mirror question cards (Blue Fig. 7, Orange Fig. 8) and the box. The wooden jigsaws arrive today: put them away unseen. Arm the iPad.",
        ],
        morning=[
            "Each reads his backwards questions with his mirror, then finds the answers in his own journal and on the board: his Day 8 captain's log and his Atlas envelopes. The three answers in order are his code.",
            "The location note leads them to the mortar and Engine batch 2. Then press Ring on Day 10 'My mortar!'.",
            "R.A. file, fact 4: R.A. gives things back (so not an ordinary thief). Hand over today's Atlas envelopes.",
            "Trail card 4: 'where nobody sinks'. This one is NOT on the Atlas map, so any guess is fine. Tomorrow's egg test answers it.",
            "Bedtime story (optional): Stealing the Sun, page 94.",
        ],
        answers=["Blue: 6 passengers, 4 signed R.A., 3 envelopes = 643.",
                 "Orange: 4 people, 3 say R.A., 3 envelopes = 433.",
                 "Trail: the Dead Sea (proved tomorrow)."],
    ),
    11: dict(
        title="Friday 11 December: The float glass",
        outbox="yes, trail card 5 (Fig. 14) comes back tonight",
        codes=[("Blue lock", "179"), ("Orange lock", "402")],
        figures=[
            ("Letter to Agent Blue", "Basket"),
            ("Letter to Agent Orange", "Basket"),
            ("Glass label: Blue, A", "On Blue's glass A (plain water)"),
            ("Code slip 517 (decoy)", "Under Blue's glass A"),
            ("Glass label: Blue, B", "On Blue's glass B (SALTY)"),
            ("Code slip 179 (real)", "Under Blue's glass B"),
            ("Glass label: Orange, A", "On Orange's glass A (SALTY)"),
            ("Code slip 402 (real)", "Under Orange's glass A"),
            ("Glass label: Orange, B", "On Orange's glass B (plain water)"),
            ("Code slip 360 (decoy)", "Under Orange's glass B"),
            ("Evidence label, Blue: 2 Court Figures", "On a bag with two cream pawns, in the box"),
            ("Evidence label, Orange: 2 Court Figures", "On a bag with two red pawns, in the box"),
            ("Biscuit Rankings No. 3", "In the box, with a speculoos biscuit each if you have them"),
            ("Trail card 5 (snake)", "In the box"),
        ],
        needs=["Four glasses, salt (about 6 big spoonfuls per salty glass), two eggs, two spoons, a tray", "Two more figures each, two evidence bags"],
        tonight=[
            "<b>The sea samples.</b> On a tray, fill four glasses two-thirds with water. Stir lots of salt (about 6 big spoonfuls) into Blue's glass B and Orange's glass A until no more dissolves. Label the glasses: Blue A (Fig. 3), Blue B (Fig. 5), Orange A (Fig. 7), Orange B (Fig. 9).",
            "<b>The codes.</b> Each glass sits on a code slip. Under the salty ones go the real codes: 179 under Blue B (Fig. 6) and 402 under Orange A (Fig. 8). Under the plain ones go the decoys: 517 under Blue A (Fig. 4) and 360 under Orange B (Fig. 10).",
            "<b>The box.</b> Two more cream figures (label Fig. 11), two more red ones (label Fig. 12), Biscuit Rankings No. 3 (Fig. 13) and trail card 5 (Fig. 14). Lock: 179, 402.",
            "<b>The basket:</b> both letters (Blue Fig. 1, Orange Fig. 2), two eggs and two spoons. Leave the tray on the kitchen table.",
        ],
        morning=[
            "Each lowers his egg into both his glasses. It floats in the salty one, and his code is underneath that glass.",
            "If the hydrometer is real, show it floating higher in the salty water.",
            "R.A. file, fact 5: R.A. knows the Professor's favourite biscuit. Ask them who would know that.",
            "Trail card 5: 'where the snake charmer plays, the pink city'. The Snake Charmer on the Atlas map (India)." + STEER,
        ],
        answers=["Blue: B is salty, 179.", "Orange: A is salty, 402.", "Trail: India, the pink city is Jaipur."],
    ),
    12: dict(
        title="Saturday 12 December: Jaipur, 1984",
        codes=[("Blue lock", "365"), ("Orange lock", "947")],
        outbox="yes, Fig. 8 and Fig. 9 come back tonight ('What should the Professor's first sentence to Rowan be?')",
        figures=[
            ("Jaipur postcard picture", "Glue onto the back of Fig. 3"),
            ("Jaipur postcard picture", "Glue onto the back of Fig. 4"),
            ("Postcard message, Agent Blue", "Basket"),
            ("Postcard message, Agent Orange", "Basket"),
            ("Atlas label, Blue: India", "On an airmail envelope with the India note"),
            ("Atlas label, Orange: Nepal (Everest 50)", "On an airmail envelope with the Nepal note"),
            ("'For both agents. Open together.' label", "On a sealed airmail envelope holding the MIDDLE Jaipur piece (label already on its back)"),
            ("Outbox slip, Agent Blue", "In the box"),
            ("Outbox slip, Agent Orange", "In the box"),
        ],
        needs=["India and Nepal notes, three airmail envelopes", "The MIDDLE Jaipur piece (Fig. 10 from Day 5 glued on its back)"],
        tonight=[
            "<b>The sealed envelope.</b> Put the MIDDLE piece of the Jaipur photo (with the 'T. & R.A.' label already glued on its back) in an airmail envelope, seal it, and stick the 'For both agents. Open together.' label (Fig. 7) on the front.",
            "<b>The postcards and Atlas envelopes.</b> Jaipur pictures (Fig. 1, Fig. 2) on the back of the messages (Blue Fig. 3, Orange Fig. 4). Blue's Atlas label (Fig. 5) with the India note; Orange's (Fig. 6) with the Nepal Everest note.",
            "<b>The box.</b> Both Outbox slips (Blue Fig. 8, Orange Fig. 9) go inside. They name Rowan, so they stay hidden until the call. Lock it with both padlocks: 365 (Blue) and 947 (Orange).",
            "<b>The basket:</b> postcards, Atlas envelopes, the sealed envelope, the box (locked, see below) and pens. Arm the iPad.",
        ],
        morning=[
            "They open the sealed envelope together and complete the photograph with their two earlier pieces.",
            "On the back: the label and a smudged fingerprint that matches the lifted print on the board.",
            "Press Ring on Day 12 'Jaipur, 1984': the Professor admits who R.A. is. The photo goes in the centre of the board.",
            "In the call the Professor reads out the two codes (Blue 365, Orange 947) and each boy opens his own lock. The Outbox slips are inside. They answer them and put them in the basket tonight.",
            "Weekend Engine building. Bedtime story: The Snake Charmer, page 51.",
        ],
        answers=["Blue: 365 (said in the call).", "Orange: 947 (said in the call)."],
    ),
    13: dict(
        title="Sunday 13 December: The puzzle egg",
        ps="yes, on the postcards (Fig. 3 and Fig. 4): quote what each boy wrote on his Day 12 slip as the Professor's first sentence to Rowan, e.g. 'P.S. Dylan, I will start with \"Sorry about the biscuit\".' If a slip is blank, 'P.S. I am still thinking about your advice.'",
        figures=[
            ("Cambodia postcard picture", "Glue onto the back of Fig. 3"),
            ("Cambodia postcard picture", "Glue onto the back of Fig. 4"),
            ("Postcard message, Agent Blue", "Basket"),
            ("Postcard message, Agent Orange", "Basket"),
            ("Atlas label, Blue: Thailand 20 baht", "On an airmail envelope with the 20 baht note"),
            ("Atlas label, Orange: Indonesia 2000 rupiah", "On an airmail envelope with the 2000 rupiah note"),
            ("'Returned property' note from the Professor", "In the egg's box, on top of the egg"),
            ("The rules of the egg", "Basket, next to the egg's box"),
            ("Rod label: 'Still mine. R. 1981'", "Wrapped round the tip of the grey rod, hidden inside the egg"),
            ("'Do not open' envelope label", "On a sealed envelope holding Fig. 11"),
            ("Location note", "Write where Engine batch 3 is hidden. Inside the sealed envelope"),
        ],
        needs=["Thailand 20 baht and Indonesia 2000 rupiah, three airmail envelopes", "The skull puzzle egg and a small box for it", "Engine batch 3", "A two-minute timer (phone or kitchen timer)"],
        tonight=[
            "<b>Solve the egg yourself first</b> (5 to 10 minutes), so you know the route and can hint tomorrow.",
            "<b>The rod label.</b> With the rod out, wrap the tiny label (Fig. 9) round the rod's tip with a dab of glue or clear tape, then feed the rod back in to the start. Check it doesn't jam. If it does, stick the label under the egg's box lid instead and tell them to look there once the rod is free.",
            "<b>The egg's box.</b> The egg goes in a small box with the Professor's note (Fig. 7) on top.",
            "<b>The sealed envelope.</b> Hide Engine batch 3, write the place on the location note (Fig. 11), seal it in an envelope and stick the 'Do not open' label (Fig. 10) on the front.",
            "<b>The postcards and Atlas envelopes.</b> Cambodia pictures (Fig. 1, Fig. 2) on the back of the messages (Blue Fig. 3, Orange Fig. 4). Blue's Atlas label (Fig. 5) with the 20 baht note; Orange's (Fig. 6) with the 2000 rupiah note.",
            "<b>The basket:</b> postcards, Atlas envelopes, the egg's box, the rules card (Fig. 8) and the sealed envelope. Arm the iPad.",
        ],
        morning=[
            "Press Ring on Day 13 'A bet about a crocodile' when they find the basket.",
            "The egg: one holds, one steers, swap every two minutes (you run the timer). No shaking. Orange gets exactly as many turns as Blue.",
            "If they're stuck for more than a few minutes: 'Peer into the slot. Tilt, don't push. At a dead end, go back to the last fork.' Then point at the right fork, but let them move the rod.",
            "When the rod is out they read its tip: 'Still mine. R. 1981'. Rowan is teasing the Professor from 45 years away. Then they may open the envelope, which sends them to Engine batch 3.",
            "Weekend Engine building. Bedtime story: A Bag Full of Stories, page 123.",
        ],
        answers=["No padlock today.", "Rod label: 'Still mine. R. 1981'."],
    ),
    14: dict(
        title="Monday 14 December: China",
        codes=[("Blue lock", "526"), ("Orange lock", "391")],
        figures=[
            ("China postcard picture", "Glue onto the back of Fig. 3"),
            ("China postcard picture", "Glue onto the back of Fig. 4"),
            ("Postcard message, Agent Blue", "Basket"),
            ("Postcard message, Agent Orange", "Basket"),
            ("Atlas label, Blue: China (or Indonesia 10000)", "On an airmail envelope with the China note, or the Indonesia 10000 if it isn't Chinese"),
            ("Atlas label, Orange: Indonesia", "On an airmail envelope with another Indonesia note"),
            ("Red card, Agent Blue: the code (hidden ■ ◆ ★)", "Basket"),
            ("Red card, Agent Blue: the KEY (hidden ♥)", "Basket"),
            ("Red card, Agent Orange: the code (hidden ★ ◆ ●)", "Basket"),
            ("The Chamber of Two Courts record", "Basket; pin on the Incident Board afterwards"),
            ("Rowan's red-noise note", "In the box, with the wooden pieces"),
            ("Evidence label, Blue: 12 Court Figures", "On a bag with the rest of the cream court, in the box"),
            ("Evidence label, Orange: 12 Court Figures", "On a bag with the rest of the red court, in the box"),
            ("Evidence label, Blue: 2 wooden pieces", "On a bag with two pieces of Blue's jigsaw, in the box"),
            ("Evidence label, Orange: 2 wooden pieces", "On a bag with two pieces of Orange's jigsaw, in the box"),
        ],
        needs=["The China note (or Indonesia 10000) and one more Indonesia note, two airmail envelopes",
               "The other 12 cream and 12 red chess pieces, four evidence bags",
               "Two pieces from each jigsaw, with the house plan already drawn on. Pick middle pieces that give nothing away",
               "Both red lenses and both cipher wheels, on the table or in their journals"],
        tonight=[
            "<b>Test first.</b> Hold a red square over Blue's code card (Fig. 7): three blue shapes (■ ◆ ★) should stand out. If they don't, reprint that sheet with colour set to vivid or photo.",
            "<b>The box.</b> The rest of both courts in two bags (labels Fig. 12 cream, Fig. 13 red), two jigsaw pieces each in two more bags (labels Fig. 14, Fig. 15) and Rowan's red-noise note (Fig. 11). If it won't all fit, the figures go in the box and the rest sits under it. Lock: 526 blue, 391 orange.",
            "<b>The postcards and Atlas envelopes.</b> China pictures (Fig. 1, Fig. 2) on the back of the messages (Blue Fig. 3, Orange Fig. 4). Blue's Atlas label (Fig. 5) with the China note; Orange's (Fig. 6) with an Indonesia note.",
            "<b>The basket:</b> postcards, Atlas envelopes, Blue's two red cards (Fig. 7, Fig. 8), Orange's red card (Fig. 9), the Two Courts record (Fig. 10) and the box. Check the lenses and cipher wheels are findable. Arm the iPad.",
        ],
        morning=[
            "Press Ring on Day 14 'The Court Figures' when they find the basket.",
            "Two steps each. Blue: the lens shows ♥ on his KEY card and three shapes on his code card; he turns his wheel's KEY arrow to ♥ and reads the number under each shape. Orange: the lens shows three shapes; his postcard tells him KEY on ▲. Don't explain the wheel unless they ask: they used it on Days 7 and 8.",
            "In the box: the rest of both courts. Let them count (16 each) and fill in the Two Courts record, then pin it on the board.",
            "Rowan's note needs the lens too: 'Keep the pieces. They are not where you think. R.A.' Nobody knows what the wooden pieces are yet. They go in the journals or an evidence bag on the board.",
            "Bedtime story (optional): The Ivory Wand, page 77.",
        ],
        answers=[f"Blue: KEY on ♥, then ■ ◆ ★ = 526. (KEY on ♥ gives: {wheel_table(8)}.)",
                 f"Orange: KEY on ▲, then ★ ◆ ● = 391. (KEY on ▲ gives: {wheel_table(1)}.)",
                 "Rowan's note: 'Keep the pieces. They are not where you think. R.A.'"],
    ),
    15: dict(
        title="Tuesday 15 December: Mexico",
        codes=[("Blue lock", "815"), ("Orange lock", "264")],
        figures=[
            ("Mexico postcard picture", "Glue onto the back of Fig. 3"),
            ("Mexico postcard picture", "Glue onto the back of Fig. 4"),
            ("Postcard message, Agent Blue", "Basket"),
            ("Postcard message, Agent Orange", "Basket"),
            ("Atlas label, Blue: Mexico 20 pesos", "On an airmail envelope with the 20 pesos note"),
            ("Atlas label, Orange: Guatemala 10 quetzales", "On an airmail envelope with the 10 quetzales note"),
            ("Secret ink card, Agent Blue", "Write the starch digits, let it dry, then basket"),
            ("Secret ink card, Agent Orange", "Write the starch digits, let it dry, then basket"),
            ("Evidence label, Blue: 2 wooden pieces", "On a bag with two more pieces of Blue's jigsaw, in the box"),
            ("Evidence label, Orange: 2 wooden pieces", "On a bag with two more pieces of Orange's jigsaw, in the box"),
            ("Location note", "Write where Engine batch 4 is hidden. Inside the locked box"),
        ],
        needs=["Mexico 20 pesos and Guatemala 10 quetzales, two airmail envelopes",
               "Cornflour, warm water, two cotton buds, the kit's iodine, a tray and kitchen paper. <b>Keep the iodine yourself, not in the basket</b>",
               "Two more pieces from each jigsaw, two evidence bags", "Engine batch 4"],
        tonight=[
            "<b>Test the ink first.</b> Stir half a teaspoon of cornflour into 2 tablespoons of warm water. Write on a scrap of the same card, let it dry, then dab on iodine. The writing should go blue-black. If the whole scrap goes dark, the card has starch in it: write the digits on three squares of kitchen paper or coffee filter instead, test that too, and lay them on the boxes.",
            "<b>The secret digits.</b> With a cotton bud, write one large digit in each box. Blue (Fig. 7): cactus <b>1</b>, sun <b>5</b>, toad <b>8</b>. Orange (Fig. 8): sun <b>6</b>, cactus <b>4</b>, toad <b>2</b>. Let them dry flat.",
            "<b>The box.</b> Two jigsaw pieces each in two bags (labels Fig. 9, Fig. 10). Hide Engine batch 4, write the place on the location note (Fig. 11) and put it in too. Lock: 815 blue, 264 orange.",
            "<b>The postcards and Atlas envelopes.</b> Mexico pictures (Fig. 1, Fig. 2) on the back of the messages (Blue Fig. 3, Orange Fig. 4). Blue's Atlas label (Fig. 5) with the 20 pesos; Orange's (Fig. 6) with the 10 quetzales.",
            "<b>The basket:</b> postcards, Atlas envelopes, both secret ink cards and the box. Arm the iPad.",
        ],
        morning=[
            "Press Ring on Day 15 'Across the Pacific' when they find the basket.",
            "Put the Atlas envelopes well out of the way: iodine marks banknotes. Cards on the tray. <b>You dab the iodine</b>, lightly, one card each. It stains skin, clothes and worktops.",
            "Three digits appear on each card, in the wrong order. Blue works out the order from the three clues on his postcard. Orange follows the pictures on his.",
            "In the box: two more wooden pieces each, and the location note that sends them to Engine batch 4. Bedtime story (optional): The Singing Toad, page 45.",
        ],
        answers=["Blue: toad 8, cactus 1, sun 5 = 815. Orange: toad 2, sun 6, cactus 4 = 264."],
    ),
    16: dict(
        title="Wednesday 16 December: South America",
        codes=[("Blue lock", "437"), ("Orange lock", "780")],
        figures=[
            ("South America postcard picture", "Glue onto the back of Fig. 3"),
            ("South America postcard picture", "Glue onto the back of Fig. 4"),
            ("Postcard message, Agent Blue", "Basket"),
            ("Postcard message, Agent Orange", "Basket"),
            ("Atlas label, Blue: Chile 1000", "On an airmail envelope with the Chile note"),
            ("Atlas label, Orange: Colombia 2000", "On an airmail envelope with the Colombia note"),
            ("Flask labels 1 to 3, Agent Blue", "Cut into three, one on each of Blue's cups"),
            ("Flask labels 1 to 3, Agent Orange", "Cut into three, one on each of Orange's cups"),
            ("Feather key, Agent Blue", "Scratch-off sticker over the dashed box, then basket"),
            ("Feather key, Agent Orange", "Scratch-off sticker over the dashed box, then basket"),
            ("Evidence label, 1 wooden piece (Blue)", "On a bag with one jigsaw piece, in the box"),
            ("Evidence label, 1 wooden piece (Orange)", "On a bag with one jigsaw piece, in the box"),
            ("Biscuit Rankings No. 4", "In the box"),
        ],
        needs=["Chile 1000 and Colombia 2000 (if that note isn't Colombian, use Costa Rica 1000 and correct Fig. 6 by hand), two airmail envelopes, two evidence bags, two scratch-off stickers, two pieces of the shared jigsaw (one each). <b>Keep back the two pieces that give the house away</b> for Day 21",
               "Six small cups, lemon juice, milk and a <b>bar of soap</b> (washing-up liquid is often too neutral to change the strip)",
               "The kit's pH strips: six, one per cup. If you are short, cut them in half lengthways"],
        tonight=[
            "<b>Test the colours</b> with slivers cut from one strip: lemon should go red or orange, milk yellow or pale green, soapy water dark green or blue. If the soap looks like the milk, use a spoonful of bicarbonate of soda in water and test that. If they still look alike, plan on the scratch-off.",
            "<b>The cups.</b> Stick on the labels (Blue Fig. 7, Orange Fig. 8). Swirl the soap in a little warm water until cloudy. Fill them in the morning.",
            "<b>The box.</b> One jigsaw piece each in bags (Fig. 11, Fig. 12) and the biscuit card (Fig. 13). Lock: 437 blue, 780 orange.",
            "<b>The postcards and Atlas envelopes.</b> Pictures (Fig. 1, Fig. 2) on the back of the messages (Fig. 3, Fig. 4). Labels Fig. 5 (Blue) and Fig. 6 (Orange) on the envelopes.",
            "<b>The basket:</b> postcards, envelopes, feather keys (Fig. 9, Fig. 10) and the box. Arm the iPad.",
        ],
        morning=[
            "Fill the cups. <b>Blue: 1 soap, 2 lemon, 3 milk. Orange: 1 milk, 2 soap, 3 lemon.</b> Nobody tastes them.",
            "Press Ring on Day 16 'Bright feathers'. Then one strip per flask: dip, wait a few seconds, match the colour at once.",
            "Blue solves the sum beside each colour. Orange counts tail feathers (the red bird has none, so 0). If a strip fails, scratch.",
            "Bedtime story (optional): How Birds got Bright Feathers, page 28. Tomorrow at dinner the parcel opens.",
        ],
        answers=["Blue: soap 4, lemon 3, milk 7 = 437. Orange: milk 7, soap 8, lemon 0 = 780."],
    ),
    17: dict(
        title="Thursday 17 December: The parcel opens",
        codes=[("Blue lock", "729"), ("Orange lock", "584")],
        outbox="yes, after dinner",
        figures=[
            ("Boarding pass, Agent Blue", "Basket"),
            ("Boarding pass, Agent Orange", "Basket"),
            ("R.A.'s message: Tonight. Together.", "Inside the locked box"),
            ("Outbox slip, Agent Blue", "Keep back until after dinner"),
            ("Outbox slip, Agent Orange", "Keep back until after dinner"),
        ],
        needs=["Two pencils, and scrap paper for Blue's working out", "Scissors, for dinner", "The sealed parcel, still by the Incident Board"],
        tonight=[
            "<b>The box.</b> Put R.A.'s message (Fig. 3) inside, and nothing else. Lock: 729 blue, 584 orange.",
            "<b>The basket:</b> both boarding passes (Fig. 1, Fig. 2), two pencils, scrap paper and the box. Arm the iPad.",
        ],
        morning=[
            "Press Ring on Day 17 'The story so far' when they find the basket. The Professor goes over the whole case, then sets the sums.",
            "Each does his own three sums and opens his own lock. The message inside tells them to wait for tonight.",
        ],
        after=[
            "<b>At dinner.</b> Arm the iPad again and put the parcel on the table. Press Ring on the second Day 17 call, 'Tonight. Together.'",
            "When he hangs up, they cut one string each, then break the seal together. Help with the scissors.",
            "Inside are the 'I knew you'd peek' note and the sealed envelope: a letter from Rowan each, the long key and the photo of the glowing box. Read Orange's letter with him. Keep the key safe: it is needed on Christmas Eve.",
            "Give them the Outbox slips (Fig. 4, Fig. 5). The slips go in the basket, and tomorrow's postcards say the Professor has read them.",
        ],
        answers=["Blue: 23 × 4 = 92, 92 − 85 = 7. 6 × 8 = 48, 50 − 48 = 2. 24 − 6 = 18, half is 9. So 729.", "Orange: 10 − 5 = 5, 4 + 4 = 8, 6 − 2 = 4, so 584."],
    ),
    18: dict(
        title="Friday 18 December: R.A. speaks",
        codes=[("Blue lock", "962"), ("Orange lock", "153")],
        ps="yes, on the postcards (Fig. 3 and Fig. 4): one line answering what each boy wrote on his Outbox slip. If they skipped the slips, tell them you passed the news on",
        figures=[
            ("Canada postcard picture", "Glue onto the back of Fig. 3"),
            ("Canada postcard picture", "Glue onto the back of Fig. 4"),
            ("Postcard message, Agent Blue", "Basket"),
            ("Postcard message, Agent Orange", "Basket"),
            ("Atlas label, Blue: Canada $5", "On an airmail envelope with the Canadian $5"),
            ("Atlas label, Orange: USA $5", "On an airmail envelope with the US $5"),
            ("Number slip, Agent Blue", "Basket"),
            ("Number slip, Agent Orange", "Basket"),
            ("The Register of Keepers (shared)", "Inside the locked box, folded if needed"),
            ("Keeper in waiting card, Agent Blue", "Inside the locked box"),
            ("Keeper in waiting card, Agent Orange", "Inside the locked box"),
        ],
        needs=["Canadian $5 and US $5, two airmail envelopes", "Two pencils"],
        tonight=[
            "<b>Take the Outbox slips</b> out of the basket and write the P.S. lines.",
            "<b>The box.</b> The Register (Fig. 9) and both Keeper cards (Fig. 10, Fig. 11). No Engine parts and no jigsaw pieces. Lock: 962 blue, 153 orange.",
            "<b>The postcards and Atlas envelopes.</b> Canada pictures (Fig. 1, Fig. 2) on the back of the messages (Blue Fig. 3, Orange Fig. 4). Blue's Atlas label (Fig. 5) with the Canadian $5; Orange's (Fig. 6) with the US $5.",
            "<b>The basket:</b> postcards, Atlas envelopes, number slips (Fig. 7, Fig. 8), pencils and the box. Arm the iPad.",
        ],
        morning=[
            "Let them read the postcards and get their pencils ready. Then press Ring on Day 18 'R.A. speaks'. It is Rowan's first call.",
            "She reads each code out twice. They write the numbers on their slips and open their own locks. Ring again if they miss one.",
            "Pin the Register on the Incident Board, <b>unsigned</b>. They sign it on Christmas Eve, so pack it for Grandma's. Each keeps his own Keeper card.",
            "Bedtime story (optional): The Magic Doll, page 112.",
        ],
        answers=["Blue 962, Orange 153, read out in the call."],
    ),
    19: dict(
        title="Saturday 19 December: Italy, buried treasure",
        codes=[("Blue lock", "248"), ("Orange lock", "619")],
        figures=[
            ("Italy postcard picture", "Glue onto the back of Fig. 3"),
            ("Italy postcard picture", "Glue onto the back of Fig. 4"),
            ("Postcard message, Agent Blue", "Basket"),
            ("Postcard message, Agent Orange", "Basket"),
            ("The chamber floor (shared)", "Basket, flat. Cut round the outside only"),
            ("Atlas label, shared: Italy €10", "On one airmail envelope with the €10"),
            ("Placement card, Agent Blue (three compass walks)", "Basket"),
            ("Placement card, Agent Orange (three pictures)", "Basket"),
            ("Evidence label, 1 wooden piece (Blue)", "On a bag with one of the jigsaw pieces you took back, in the box"),
            ("Evidence label, 1 wooden piece (Orange)", "On a bag with the other one, in the box"),
            ("Biscuit Rankings No. 5", "In the box"),
            ("Rowan's red-noise note", "In the box"),
        ],
        needs=["The €10 note and one airmail envelope",
               "The two jigsaw pieces you took back, two evidence bags. <b>Still keep the two that give the house away</b> for Day 21",
               "Two pencils. The boys bring their Court Figures and red lenses"],
        tonight=[
            "<b>The box.</b> One returned jigsaw piece each in bags (Fig. 9, Fig. 10), the biscuit card (Fig. 11) and Rowan's note (Fig. 12). Lock: 248 blue, 619 orange.",
            "<b>The postcards and Atlas envelope.</b> Italy pictures (Fig. 1, Fig. 2) on the back of the messages (Blue Fig. 3, Orange Fig. 4). The shared label (Fig. 6) on one envelope with the €10: it lives in the Atlas, not in either journal.",
            "<b>The basket:</b> postcards, the Atlas envelope, the chamber floor (Fig. 5), both placement cards (Fig. 7, Fig. 8), pencils and the box. Arm the iPad.",
        ],
        morning=[
            "Press Ring on Day 19 'Not where you think' when they find the basket.",
            "Lay the floor flat with row 1 nearest them, so north points away. Each picks any three guardians from his own court. If the big figures overhang the squares, use the small ones in hats.",
            "Blue finds each start square and paces out the walk (north is up the numbers, east is along the letters). Orange stands a guardian on each of his three pictures.",
            "They lift each guardian, write the number on the card and open their own locks. Blue's check: every walk ends on a pale square.",
            "In the box: the two borrowed pieces (10 of 12 now out, so they can start fitting them) and Rowan's note, for the red lens.",
            "Then they finish <b>both Engine towers</b>; the bridge waits for tomorrow. Story (optional): Buried Treasure, page 62.",
        ],
        answers=["Blue: B2 to D5 = 2, G7 to D3 = 4, A4 to F7 = 8, so 248. Orange: turtle (F2) 6, toad (B6) 1, snake (G5) 9, so 619."],
    ),
    20: dict(
        title="Sunday 20 December: The Engine runs",
        codes=[("Blue lock", "571"), ("Orange lock", "386")],
        figures=[
            ("Letter from the Professor to Agent Blue", "Basket"),
            ("Letter to Agent Orange (big print)", "Basket"),
            ("The Keepers' test card (shared)", "Basket"),
            ("Catch cup label, Tower Blue", "Tape round a small cup"),
            ("Catch cup label, Tower Orange", "Tape round a second small cup"),
            ("Cup disc, Agent Blue", "<b>Face down</b> in the bottom of Blue's cup (trim or fold to fit)"),
            ("Cup disc, Agent Orange", "<b>Face down</b> in the bottom of Orange's cup"),
            ("Certificate: the Keepers' test is passed (shared)", "Inside the locked box"),
            ("Passed seal, Agent Blue", "Inside the locked box"),
            ("Passed seal, Agent Orange", "Inside the locked box"),
        ],
        needs=["Two small cups (the Day 16 flasks will do), sticky tape",
               "Every Engine piece and the marbles; both blueprint cards with their scratch-offs still on",
               "Both cipher wheels (in the journals since Day 14) and a glue stick for the seals"],
        tonight=[
            "<b>Test run, after bedtime.</b> Fit the bridge between the towers and send a marble down each. See where each one comes out, and fix anything that sticks. Then take the bridge off again and leave the towers as the boys built them.",
            "<b>The cups.</b> Labels on (Fig. 4, Fig. 5), discs face down in the bottom (Fig. 6, Fig. 7). Stand each cup where its tower's marble comes out. If both marbles come out in one place, use one cup with both discs in it.",
            "<b>The box.</b> The certificate (Fig. 8) and both seals (Fig. 9, Fig. 10). No jigsaw pieces. Lock: 571 blue, 386 orange.",
            "<b>The basket:</b> both letters (Fig. 1, Fig. 2), the test card (Fig. 3) and the box. Arm the iPad, but there is no call first thing.",
        ],
        morning=[
            "They read the letters and the test card, then build the bridge together. Help only with stiff joins.",
            "Each drops a marble from the top of his own tower at the same moment. When both have landed in the cups, press Ring on Day 20 'The Engine runs'.",
            "After the call they tip out the cups and turn the discs over. Each disc has that agent's code in Order symbols, and the <b>other</b> agent's KEY: they have to tell each other. Then it's the cipher wheel, as on Day 7.",
            "<b>If the Engine is stubborn</b> after a fair try, ring anyway, and let them scratch the blueprint cards for the digits.",
            "In the box: the certificate goes on the Incident Board, and each glues his seal onto his Keeper in waiting card from Day 18.",
        ],
        answers=["Blue: ▲ ■ ☀ with KEY on ☾ = 571. Orange: ● ☀ ✚ with KEY on ⚓ = 386.", "Blueprint scratch-offs (backup): Blue 571, Orange 386."],
    ),
}


def parent(day, total):
    return parent_sheet(day, total, **PARENTS[day])


def rowan_letter(paragraphs, big=False):
    size, lead = ("14pt", "1.2") if big else ("12pt", "1.22")
    body = "".join(f"<p style='margin:0 0 3mm'>{x}</p>" for x in paragraphs)
    return (f'<div class="cut" style="width:94mm;padding:8mm 9mm;background:#fbf7ee;border:0.3mm solid #d8cfbd">'
            f'<div class="hand" style="font-size:{size};line-height:{lead};color:#2b2b2b">{body}'
            f'<div style="font-size:22pt;margin-top:2mm">R.A.</div></div></div>')


def parcel_contents():
    blue = rowan_letter([
        "Dear Agent Blue,",
        "If you are reading this, it is the right moment, and you opened it together. Good.",
        "You have been told I am a thief. I did take the Stone. But I did not steal it. I was keeping it safe for someone.",
        "Every fifty years the Stone passes to two new Keepers. In 1976 it was Thistlewick and me. This year is the fiftieth. He forgot. He always forgets the important things and remembers every biscuit.",
        "So I chose the new Keepers myself. You, and Agent Orange. I put your names in the Order's records, and I built every clue on this trail for the two of you.",
        "The key in this parcel opens nothing you can see. Keep it safe. When the time comes, you will know where it fits.",
        "This book has been in your house all along. The Stone is closer than you think.",
    ])
    orange = rowan_letter([
        "Dear Agent Orange,",
        "You opened it together. Good.",
        "I took the Stone. But I am not a thief.",
        "I was keeping it safe for YOU.",
        "I chose you and Agent Blue to be the new Keepers.",
        "Keep this key safe. You will know where it fits.",
        "The Stone is closer than you think.",
    ], big=True)
    photo = '<img class="cut" src="art/photo-empty-glow.jpg" style="width:70mm">'
    card = parent_sheet(17, 2, "Rowan's parcel contents (wrap these inside the book NOW)",
        figures=[
            ("Rowan's letter to Agent Blue", "Folded small, inside the inner envelope"),
            ("Rowan's letter to Agent Orange", "Folded small, inside the inner envelope"),
            ("Photo of the empty, glowing box", "Inside the inner envelope"),
        ],
        needs=["The long metal key", "The envelope labelled 'For the Keepers. Not yet.' (Day 3, Fig. 8)"],
        tonight=[
            "<b>Fill the inner envelope.</b> Fold both of Rowan's letters (Fig. 1, Fig. 2) small, and put them in the 'For the Keepers. Not yet.' envelope with the glowing-box photo (Fig. 3) and the long key. Seal it.",
            "<b>Into the book.</b> Put the sealed envelope in the hollow and lay the 'I knew you'd peek' note on top. Then wrap the book as on the Day 3 card.",
            "<b>If the cavity is too shallow</b>, fold the letters into quarters and trim the photo's white border.",
        ],
        morning=["Nothing until Day 17, when they open it together at dinner."])
    sections = [card,
                sheet(17, 2, 2, "plain paper", blue + orange + photo, "Rowan's letters · glowing box photo")]
    numbered, count = number_figures(sections)
    numbered = flow_sections(17, numbered)
    assert count == 3
    name = "parcel-contents"
    html_path = PRINT / f"{name}.html"
    html_path.write_text(page("Parcel contents", numbered))
    pdf = OUT / f"{name}.pdf"
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--virtual-time-budget=8000",
                    f"--print-to-pdf={pdf}", html_path.as_uri()], capture_output=True)
    print(pdf.relative_to(ROOT))

DAYS = {1: day01, 2: day02, 3: day03, 4: day04, 5: day05, 6: day06, 7: day07, 8: day08, 9: day09, 10: day10, 11: day11, 12: day12, 13: day13, 14: day14, 15: day15, 16: day16, 17: day17, 18: day18, 19: day19, 20: day20}


def build(day):
    name = f"day-{day:02d}"
    html_path = PRINT / f"{name}.html"
    sections, count = number_figures(DAYS[day]())
    sections = flow_sections(day, sections)
    if FIGURE_ROWS.get(day) != count:
        raise SystemExit(f"Day {day}: parent card lists {FIGURE_ROWS.get(day)} figures but the pack has {count}")
    html_path.write_text(page(f"Day {day} print pack", sections))
    pdf = OUT / f"{name}.pdf"
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--virtual-time-budget=8000",
                    f"--print-to-pdf={pdf}", html_path.as_uri()], capture_output=True)
    if not pdf.exists() or pdf.stat().st_mtime < html_path.stat().st_mtime:
        raise SystemExit(f"PDF not written for day {day}")
    print(pdf.relative_to(ROOT))


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    if sys.argv[1:] == ["parcel"]:
        parcel_contents()
        raise SystemExit
    for d in [int(a) for a in sys.argv[1:]] or sorted(DAYS):
        build(d)
