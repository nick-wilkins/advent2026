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
.parent {{ display: block; color: #222; font-family: Georgia, serif; font-size: 10.5pt; line-height: 1.4; }}
.parent h1 {{ font-size: 17pt; margin: 0 0 2mm; }}
.parent h2 {{ font-size: 10pt; margin: 4mm 0 1mm; text-transform: uppercase; letter-spacing: .08em; color: #555; }}
.parent ol, .parent ul {{ margin: 0; padding-left: 6mm; }}
.parent .note {{ background: #f3efe4; padding: 3mm 4mm; border-radius: 2mm; }}
.parent table {{ border-collapse: collapse; margin-top: 1mm; }}
.parent td, .parent th {{ border: 0.2mm solid #ccc; padding: 1mm 3mm; text-align: left; }}
.codes {{ font: 700 16pt system-ui, sans-serif; letter-spacing: .1em; }}
.card {{ border: 0.6mm solid {NAVY}; padding: 5mm; display: flex; flex-direction: column; gap: 2.5mm; background: transparent; }}
.card.blue {{ border-color: {BLUE}; }}
.card.orange {{ border-color: {ORANGE}; }}
.card .inner {{ border: 0.25mm solid currentColor; padding: 4mm; height: 100%; display: flex; flex-direction: column; gap: 2.5mm; }}
.emblem {{ display: block; margin: 0 auto; }}
.banner {{ font-family: 'Cormorant Garamond', serif; font-weight: 700; text-transform: uppercase; letter-spacing: .12em; text-align: center; color: #f4ecd8; padding: 1.2mm 3mm; }}
.banner.navy {{ background: {NAVY}; }} .banner.blue {{ background: {BLUE}; }} .banner.orange {{ background: {ORANGE}; }}
.stamp {{ position: absolute; font-family: 'Cormorant Garamond', serif; font-weight: 700; letter-spacing: .1em; color: {RED_INK}; border: 0.6mm solid {RED_INK}; padding: .5mm 2mm; transform: rotate(-12deg); opacity: .85; }}
.letter {{ width: 144mm; height: 210mm; background: url(art/letterhead.jpg) center / 100% 100% no-repeat; padding: 70mm 17mm 24mm; font-size: 10pt; line-height: 6.6mm; }}
.letter.big {{ font-size: 14pt; line-height: 9mm; }}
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
    return f'<section class="sheet">{body}{foot(day, n, total, paper + " · print at 100%", note)}</section>'


def parent_sheet(day, total, title, tonight, morning, codes=None, after=None, answers=None, needs=None):
    parts = [f"<h1>Day {day}: {esc(title)}</h1>",
             '<div class="note"><strong>Parent card. Do not leave out.</strong> Print every sheet at 100% / actual size, never "fit to page".</div>']
    if codes:
        rows = "".join(f"<tr><th>{esc(k)}</th><td class='codes'>{esc(v)}</td></tr>" for k, v in codes)
        parts.append(f"<h2>Padlock codes (set tonight)</h2><table>{rows}</table>")
    if needs:
        parts.append("<h2>You need</h2><ul>" + "".join(f"<li>{x}</li>" for x in needs) + "</ul>")
    parts.append("<h2>Tonight</h2><ol>" + "".join(f"<li>{x}</li>" for x in tonight) + "</ol>")
    parts.append("<h2>Morning</h2><ol>" + "".join(f"<li>{x}</li>" for x in morning) + "</ol>")
    if answers:
        parts.append("<h2>Answers</h2><ul>" + "".join(f"<li>{x}</li>" for x in answers) + "</ul>")
    if after:
        parts.append("<h2>Afterwards</h2><ul>" + "".join(f"<li>{x}</li>" for x in after) + "</ul>")
    return f'<section class="sheet parent">{"".join(parts)}{foot(day, 1, total, "plain paper", "parent card")}</section>'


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


def red_noise(digits, width_mm, height_mm, seed, scale=1.0, title=""):
    rnd = random.Random(seed)
    w, h = width_mm, height_mm
    strokes = []
    reds = ["#e8343c", "#f05a5f", "#ff7a7a", "#d9262f", "#ff9a9a"]
    for _ in range(int(230 * scale)):
        x, y = rnd.uniform(0, w), rnd.uniform(0, h)
        pts = [f"{x:.1f},{y:.1f}"]
        for _ in range(rnd.randint(3, 7)):
            x += rnd.uniform(-9, 9)
            y += rnd.uniform(-9, 9)
            pts.append(f"{x:.1f},{y:.1f}")
        strokes.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="{rnd.choice(reds)}" stroke-width="{rnd.uniform(.5, 1.6):.2f}" stroke-linecap="round" stroke-linejoin="round"/>')
    decoys = []
    for _ in range(int(14 * scale)):
        decoys.append(f'<text x="{rnd.uniform(2, w - 8):.1f}" y="{rnd.uniform(8, h - 2):.1f}" font-size="{rnd.uniform(7, 13):.1f}" fill="{rnd.choice(reds)}" font-family="Special Elite" transform="rotate({rnd.uniform(-25, 25):.0f})">{rnd.randint(0, 9)}</text>')
    size = h * 0.42
    gap = w / (len(digits) + 1)
    message = "".join(
        f'<text x="{gap * (i + 1):.1f}" y="{h * 0.62:.1f}" font-size="{size:.1f}" text-anchor="middle" fill="#14b4dc" font-family="Special Elite" font-weight="700">{esc(d)}</text>'
        for i, d in enumerate(digits))
    return (f'<svg viewBox="0 0 {w} {h}" width="{w}mm" height="{h}mm" xmlns="http://www.w3.org/2000/svg">'
            f'{"".join(strokes[:40])}{message}{"".join(decoys)}{"".join(strokes[40:])}</svg>')


def red_noise_text(lines, width_mm, height_mm, seed, size=7.0):
    rnd = random.Random(seed)
    w, h = width_mm, height_mm
    reds = ["#e8343c", "#f05a5f", "#ff7a7a", "#d9262f", "#ff9a9a"]
    strokes = []
    for _ in range(260):
        x, y = rnd.uniform(0, w), rnd.uniform(0, h)
        pts = [f"{x:.1f},{y:.1f}"]
        for _ in range(rnd.randint(3, 6)):
            x += rnd.uniform(-7, 7)
            y += rnd.uniform(-7, 7)
            pts.append(f"{x:.1f},{y:.1f}")
        strokes.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="{rnd.choice(reds)}" stroke-width="{rnd.uniform(.4, 1.2):.2f}" stroke-linecap="round"/>')
    top = (h - len(lines) * size * 1.35) / 2 + size
    text = "".join(
        f'<text x="{w / 2:.1f}" y="{top + i * size * 1.35:.1f}" font-size="{size}" text-anchor="middle" fill="#14b4dc" font-family="Caveat" font-weight="700">{esc(line)}</text>'
        for i, line in enumerate(lines))
    return f'<svg viewBox="0 0 {w} {h}" width="{w}mm" height="{h}mm" xmlns="http://www.w3.org/2000/svg">{"".join(strokes[:60])}{text}{"".join(strokes[60:])}</svg>'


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
        parent_sheet(2, total, "Wednesday 2 December: The Field Kit",
                     codes=[("Blue lock", "417"), ("Orange lock", "283")],
                     needs=["Detective kit (A07)", "The Usborne Atlas (A01)", "Two field mirrors (B09)", "Lockable box and both padlocks"],
                     tonight=["Read last night's Outbox slips and write one line on each letter's P.S. answering something they wrote.",
                              "Cut out the padlock tags and tie them on: blue tag on the 417 lock, orange tag on the 283 lock.",
                              "Box: the two mirrors and the 'Field mirrors' note. Lock it with both padlocks.",
                              "Basket: the detective kit with the Field Kit tag, the Atlas with its note tucked in at the endpaper map, both letters, both specimen cards, the locked box."],
                     morning=["They read their own letters. Each uses the magnifying glass on their specimen card, reading clockwise from the star.",
                              "Each opens their own lock; the box opens only with both.",
                              "With the kit's ink pad, each puts a thumbprint in the Fingerprint box of their agent card. Agent cards go in their journals."],
                     answers=["Blue: 4, 1, 7 in tiny print around the ring (417).", "Orange: 2, 8, 3 in the larger ring (283)."]),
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
        parent_sheet(3, total, "Thursday 3 December: The sealed parcel",
                     needs=["The hollowed book (A05) wrapped as in 05-objects: brown paper, string crossways", "Two evidence bags (C06)", "Sheet 4's two photos. If they don't fit the 7 x 10 cm evidence bags, fold the bag over or tuck the photo in an airmail envelope with the evidence label on it"],
                     tonight=["Build the parcel (once): inside the book cavity, the inner envelope labelled FOR THE KEEPERS, with the 'I knew you'd peek' note on top of it. Wrap, tie crossways, put the R.A. seal across the knot, stick the DO NOT OPEN label on top.",
                              "Window photo in an evidence bag with Blue's label, under the sofa cushions. Lock photo in a bag with Orange's label, in the fridge.",
                              "Basket: the parcel and both mirror cards. Arm the iPad."],
                     morning=["Ring Day 3 'About that parcel'.",
                              "Each reads their mirror card with their field mirror and fetches their evidence.",
                              "Photos go on the Incident Board (or in journals until Saturday). The parcel lives next to the board, in plain view, unopened."],
                     answers=["Blue: LOOK UNDER THE SOFA CUSHIONS.", "Orange: IN THE FRIDGE.", "Both photos show nothing was forced. Let them notice; don't tell them."]),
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
        parent_sheet(4, total, "Friday 4 December: Thistlewick's lenses",
                     codes=[("Blue lock", "952"), ("Orange lock", "614")],
                     needs=["Two of the red squares (B10)", "Two biscuits (shortbread if you have it)", "Glue"],
                     tonight=["TEST FIRST: look at the noise cards through a red square. If the digits don't pop, print sheet 4 again with the printer's colour setting on 'vivid' or 'photo'.",
                              "Cut out the lens frames, cut the window out of each, glue a red square behind.",
                              "Box: two biscuits and Biscuit Ranking card No. 1. Lock with 952 (blue) and 614 (orange).",
                              "Basket: both letters, both lenses, both noise cards, the box."],
                     morning=["Each finds their digits through their lens, opens their lock, and they share the biscuits.", "The lenses live in their journals: they come back all month."],
                     answers=["Blue: 9 5 2.", "Orange: 6 1 4."]),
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
        parent_sheet(5, total, "Saturday 5 December: The evidence box (about 40 minutes)",
                     needs=["Corkboard and pins (the Incident Board)", "A cardboard box, the kit's caution tape and evidence markers", "Cornflour (or the kit's cornstarch) and a dark tray or mat", "Sheet 5: print the Jaipur photo once and tear it into three at the ticks. Today you need only the LEFT piece, in an evidence bag. Hide the other two (Day 9 and Day 12)"],
                     tonight=["Pin the INCIDENT BOARD header to the top of the corkboard and hang it in the kitchen.",
                              "Evidence box: stick on the box label. Inside: evidence markers, both case files, the footprint chart, Orange's bag (torn photo piece 1), Blue's bag (the lifted print card). Tape it shut.",
                              "Footprint: press a large adult shoe (not your usual) into cornflour on the tray and set it by the basket, or do this before they come down.",
                              "Basket: the evidence box, caution tape on top."],
                     morning=["Tape off the scene (basket) with caution tape. Put evidence markers by the footprint.",
                              "Blue measures the footprint length, Orange measures the width, then together they read the height off the chart.",
                              "Open the box. Each opens their own evidence bag. Pin everything on the board, linking clues with blue and orange wool."],
                     answers=["There is no right height: whatever they measure, read it off the chart. 'The courier is about 1.7 m tall' is fine.", "Orange's photo piece shows only a pink wall, an elbow and a hat. Don't explain it."]),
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
    photo = (f'<div style="position:relative;width:180mm;margin-top:6mm">{ticks}'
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
        parent_sheet(6, total, "Sunday 6 December: The thief wants to be followed",
                     codes=[("Blue lock", "738"), ("Orange lock", "125")],
                     tonight=["Box: R.A.'s note (red noise). Lock it: 738 blue, 125 orange.",
                              "Basket: both letters, the Professor's print card, both evidence forms, the box, both Outbox slips.",
                              "Arm the iPad."],
                     morning=["They compare the lifted print (on the board) with their own and the Professor's. It matches nobody.",
                              "Each fills in their form; the 'No' answers give the code.",
                              "Box: R.A.'s note, read with the red lenses. Then ring Day 6 'The thief wants to be followed'.",
                              "Outbox slips: 'Who do you think R.A. is?' back in the basket. Pin the note in the middle of the board."],
                     answers=["Blue: No 7, No 3, No 8 = 738.", "Orange: No 1, No 2, No 5 = 125."]),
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


def location_note(text_html):
    return (f'<div class="card cut" style="width:95mm;color:{NAVY}"><div class="inner" style="align-items:center;text-align:center">'
            f'{emblem(14)}<div class="banner navy" style="font-size:9pt;width:100%">Location note</div>'
            f'<div style="font-size:11pt;line-height:1.5">{text_html}</div>'
            f'<div style="width:80%;border-bottom:0.3mm dotted {NAVY};height:8mm"></div>'
            f'<div style="font-size:7pt;color:#777">(Quartermaster: write the place on the line)</div></div></div>')


def day07():
    total = 6
    key = 7
    blue_syms = " ".join(encode("360", key))
    orange_syms = " ".join(encode("847", key))
    blue_msg = (f"Agents,<br>Arrived in Prague. The bridge has thirty statues and I have argued with four of them.<br>"
                f"Enclosed: the Order's <b>cipher wheel</b>. Pin the small wheel on the big one. Turn the KEY arrow to <b>{SYMBOLS[key]}</b>. "
                f"Each symbol then sits over a number.<br>Your code: <span style='font-size:16pt;letter-spacing:.2em'>{blue_syms}</span>")
    orange_msg = (f"Agent Orange,<br>I am in Prague!<br>Make the wheel. Turn KEY to <b style='font-size:15pt'>{SYMBOLS[key]}</b>.<br>"
                  f"Your code:<br><span style='font-size:22pt;letter-spacing:.2em'>{orange_syms}</span>")
    wheel = lambda colour: (f'<div class="cut" style="padding:2mm">{cipher_outer(BLUE if colour == "blue" else ORANGE)}</div>'
                            f'<div class="cut" style="padding:2mm">{cipher_inner(BLUE if colour == "blue" else ORANGE)}</div>')
    postcard_front = '<img class="cut" src="art/postcard-prague.jpg" style="width:152.4mm">'
    return [
        parent_sheet(7, total, "Monday 7 December: Prague",
                     codes=[("Blue lock", "360"), ("Orange lock", "847")],
                     needs=["Czech 100 korun for Blue (or the €10 if it isn't Czech) and Poland 10 złoty for Orange", "Two airmail envelopes (C01) for the Atlas", "Four brass split pins (B13)", "Engine batch 1 (after your test build: the two bases and the first part of each tower, split evenly)"],
                     tonight=["Glue each postcard picture (sheet 2) to the back of its message (sheet 3), or print double-sided.",
                              "Cut out the four wheels (sheet 4 and 5). Leave the split pins loose in the basket: building the wheel is part of the fun.",
                              "Stick each Atlas label on an airmail envelope and slide in the note. Never stick anything to the note itself.",
                              "Write a hiding place on the location note (somewhere big enough for the Engine box). Hide Engine batch 1 there with both blueprint cards (sheet 6). Cover the digits on each blueprint card with a scratch-off sticker.",
                              "Box: the location note. Lock it: 360 blue, 847 orange.",
                              "Basket: postcards, Atlas envelopes, wheels and pins, the box. Arm the iPad."],
                     morning=["Ring Day 7 'Arrived in Prague'.",
                              "They pin their wheels together, turn KEY to " + SYMBOLS[key] + ", and decode their symbols.",
                              "Box: the location note. Fetch the Engine and start the towers this evening or at the weekend.",
                              "Atlas envelopes go in the journals. Bedtime story (optional): Nail Soup, page 82."],
                     answers=[f"Key {SYMBOLS[key]}: Blue {blue_syms} = 360. Orange {orange_syms} = 847.",
                              "Engine digits under the scratch-off: Blue 571, Orange 386 (only needed on Day 20)."]),
        sheet(7, 2, total, "photo paper or cream card", postcard_front + postcard_front, "Postcard fronts (two copies)"),
        sheet(7, 3, total, "cream card", postcard_back("blue", blue_msg, 10) + postcard_back("orange", orange_msg, 13), "Postcard backs"),
        sheet(7, 4, total, "cream card", wheel("blue") + atlas_label("blue", 1, "Czech Republic", "100 korun (or €10)", "Nail Soup, page 82", "1979"), "Agent Blue's cipher wheel · Atlas label"),
        sheet(7, 5, total, "cream card", wheel("orange") + atlas_label("orange", 1, "Poland", "10 złotych", "Nail Soup, page 82", "1979"), "Agent Orange's cipher wheel · Atlas label"),
        sheet(7, 6, total, "cream card", blueprint_card("blue", "571") + blueprint_card("orange", "386") + location_note("The first parts of the Engine<br>are waiting for you:"), "Blueprint cards (keep all month) · location note"),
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


def hunt_card(colour, html_body, size):
    return simple_card(colour, f"Field exercise · Agent {colour.title()}", f'<div style="font-size:{size}pt;line-height:1.5;text-align:center">{html_body}</div>', width=92)


def day08():
    total = 5
    blue_msg = ("Agents,<br>Istanbul! Two continents, one city, and a ferry captain who would not stop singing.<br>"
                "Someone has hidden playing cards in your house. Agent Blue: three <b>hearts</b>, somewhere in the lounge. "
                "Put them in order, smallest first. Ace counts as 1. That is your code.")
    orange_msg = ("Agent Orange,<br>I am in Istanbul!<br>Find 3 <b style='color:#b22'>♦</b> cards in the kitchen.<br>"
                  "Smallest first.<br>That is your code.")
    return [
        parent_sheet(8, total, "Tuesday 8 December: Istanbul",
                     codes=[("Blue lock", "258"), ("Orange lock", "136")],
                     needs=["From the deck (B04): 2, 5 and 8 of hearts; ace, 3 and 6 of diamonds", "Turkey 10 lira (Blue) and 500,000 lira (Orange), two airmail envelopes",
                            "Court Figures: two cream pawns (Blue), two red pawns (Orange), in two evidence bags", "Two Turkish delights if you have them (any sweet will do)"],
                     tonight=["Hide the three hearts in the lounge and the three diamonds in the kitchen, each card in a different spot.",
                              "Atlas envelopes: stick on the labels, slide in the notes.",
                              "Box: both bags of pawns with their labels, the biscuit card and the sweets. Lock: 258 blue, 136 orange.",
                              "Basket: postcards (front glued to back), Atlas envelopes, hunt cards, the box."],
                     morning=["Each hunts their own room, orders the cards smallest first, opens their lock.",
                              "Box: the first Court Figures, carved guardians. Nobody explains them yet (the China stop, Day 14, does).",
                              "Bedtime story (optional): How the Turtle got its Shell, page 19."],
                     answers=["Blue: 2, 5, 8 of hearts = 258.", "Orange: ace, 3, 6 of diamonds = 136 (ace is 1)."]),
        sheet(8, 2, total, "photo paper or cream card", postcard_fronts("istanbul"), "Postcard fronts"),
        sheet(8, 3, total, "cream card", postcard_back("blue", blue_msg, 10) + postcard_back("orange", orange_msg, 14), "Postcard backs"),
        sheet(8, 4, total, "cream card",
              atlas_label("blue", 2, "Turkey", "10 lira", "How the Turtle got its Shell, page 19", "1979")
              + atlas_label("orange", 2, "Turkey", "500,000 lira (half a million!)", "How the Turtle got its Shell, page 19", "1979")
              + hunt_card("blue", "Three hearts.<br>The lounge.<br>Smallest first.<br>Ace = 1.", 12)
              + hunt_card("orange", "<span style='font-size:34pt;color:#b22'>♦ ♦ ♦</span><br>The kitchen.<br>Smallest first.", 16),
              "Atlas labels · hunt cards"),
        sheet(8, 5, total, "cream card",
              figures_label("blue", "Istanbul", 2) + figures_label("orange", "Istanbul", 2)
              + biscuit_card(2, "Turkey", "Turkish delight", "Disqualified", "Not a biscuit. Delicious, though."),
              "Figure labels · biscuit card"),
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
    blue_msg = ("Agents,<br>Arabia. Sand in my boots, sand in my tea, sand in places I will not discuss.<br>"
                "The Atlas labels were always written in <b>lamp-ink</b>: invisible by day, bright under the Order's lamp. "
                "Shine the Field Kit's light on your new label in a dark corner.")
    orange_msg = ("Agent Orange,<br>Sand everywhere!<br>Take your new label to a dark place.<br>"
                  "Shine the Field Kit lamp on it.<br>Look for your numbers.")
    return [
        parent_sheet(9, total, "Wednesday 9 December: Arabia",
                     codes=[("Blue lock", "804"), ("Orange lock", "172")],
                     needs=["Saudi 5 riyal (Blue), UAE 5 dirhams (Orange), two airmail envelopes", "The kit's UV pen and light",
                            "The RIGHT piece of the Jaipur photo (torn on Day 5), in an evidence bag", "Court Figures: two more cream (Blue), two more red (Orange)"],
                     tonight=["Do this today if you can, it needs drying time: with the UV pen, write in each label's lamp-ink panel. Blue: <b>8 0 4</b> and <i>R.A. 1979</i>. Orange: <b>1 7 2</b> and <i>R.A. 1980</i>. Check under the UV light that it shows.",
                              "Stick the labels on the airmail envelopes, slide in the notes.",
                              "Box: Blue's photo piece in its evidence bag; both bags of figures. Lock: 804 blue, 172 orange.",
                              "Basket: postcards, Atlas envelopes, the box. Leave the UV light in the kit."],
                     morning=["Each takes their label somewhere dark and shines the UV light on it.",
                              "Box: Blue's piece of the torn photo. Let them try it against Orange's piece from Day 5: there is still a gap in the middle.",
                              "Bedtime story (optional): Leyla and the Lamp, page 11."],
                     answers=["Blue: 804 (glows on the label).", "Orange: 172 (glows on the label)."]),
        sheet(9, 2, total, "photo paper or cream card", postcard_fronts("arabia"), "Postcard fronts"),
        sheet(9, 3, total, "cream card", postcard_back("blue", blue_msg, 10) + postcard_back("orange", orange_msg, 14), "Postcard backs"),
        sheet(9, 4, total, "cream card",
              uv_label("blue", 3, "Saudi Arabia", "5 riyals", "Leyla and the Lamp, page 11", "1979")
              + uv_label("orange", 3, "United Arab Emirates", "5 dirhams", "Leyla and the Lamp, page 11", "1980"),
              "Atlas labels with lamp-ink panels"),
        sheet(9, 5, total, "cream card",
              evidence_label("blue", "Torn photograph, piece 2") + figures_label("blue", "Arabia", 2) + figures_label("orange", "Arabia", 2),
              "Evidence labels"),
    ]


def mirror_digits(colour, digits, size):
    return (f'<div class="card cut {colour}" style="width:92mm;height:62mm;color:{NAVY}"><div class="inner" style="align-items:center;justify-content:center">'
            f'<div class="banner {colour}" style="font-size:9pt;width:100%"><span class="mirror">Agent {colour.title()} · use your mirror</span></div>'
            f'<div class="mirror" style="font-size:{size}pt;letter-spacing:.25em">{digits}</div></div></div>')


def day10():
    total = 5
    blue_msg = ("Agents,<br>East Africa. Sunrise over the plains, and a giraffe ate my map.<br>"
                "Your field mirrors again: your code is written backwards. Then the box will tell you where to look. "
                "I have a strange feeling about this one.")
    orange_msg = ("Agent Orange,<br>A giraffe ate my map!<br>Use your mirror on the backwards card.<br>Then open the box.")
    tag = (f'<div class="card cut" style="width:80mm;color:{NAVY}"><div class="inner" style="align-items:center;text-align:center">'
           f'<div style="width:5mm;height:5mm;border:0.3mm solid currentColor;border-radius:50%"></div>'
           f'<div class="hand" style="font-size:22pt;line-height:1.1">Returned with thanks.<br>R.A.</div></div></div>')
    prof_note = simple_card("plain", "From the Professor",
                            '<div style="font-size:10pt;line-height:1.5">That is MY mortar. From MY study. The one in the photograph. '
                            'How is it in your house? Who sends back a mortar with a thank-you note? '
                            'Keep it safe. And look underneath it, but do not tell me what you find yet. I am not ready.</div><div class="sign" style="font-size:16pt">T.</div>',
                            width=92)
    return [
        parent_sheet(10, total, "Thursday 10 December: East Africa",
                     codes=[("Blue lock", "643"), ("Orange lock", "958")],
                     needs=["Uganda 5000 (Blue) and 1000 (Orange), two airmail envelopes", "The granite mortar and pestle (A11) wrapped in brown paper",
                            "Engine batch 2 (split evenly)", "The wooden jigsaws arrive today: put them away unseen"],
                     tonight=["Wrap the mortar, tie on the R.A. tag, and hide it with Engine batch 2 and the Professor's note. Write the place on the location note.",
                              "Box: the location note. Lock: 643 blue, 958 orange.",
                              "Basket: postcards, Atlas envelopes, both mirror cards, the box."],
                     morning=["Each reads their mirror card with their field mirror and opens their lock.",
                              "The location note leads to the mortar. They should recognise it from the Day 1 photos.",
                              "Bedtime story (optional): Stealing the Sun, page 94."],
                     answers=["Blue: 643.", "Orange: 958.", "Under the mortar is the symbol sticker (used in Chapter IV). Don't explain it."]),
        sheet(10, 2, total, "photo paper or cream card", postcard_fronts("east-africa"), "Postcard fronts"),
        sheet(10, 3, total, "cream card", postcard_back("blue", blue_msg, 10) + postcard_back("orange", orange_msg, 14), "Postcard backs"),
        sheet(10, 4, total, "cream card",
              atlas_label("blue", 4, "Uganda", "5000 shillings", "Stealing the Sun, page 94", "1980")
              + atlas_label("orange", 4, "Uganda", "1000 shillings", "Stealing the Sun, page 94", "1980")
              + mirror_digits("blue", "643", 40) + mirror_digits("orange", "958", 48),
              "Atlas labels · mirror cards"),
        sheet(10, 5, total, "cream card", location_note("Something has been returned.<br>It is waiting:") + tag + prof_note, "Location note · R.A. tag · the Professor's note"),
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
        "A question every explorer should answer: which sea?",
        "In one of your two glasses is water from the Dead Sea, so salty that things float in it. The other is plain water.",
        "Lower your egg gently into each glass with a spoon. Where it floats, that is the Dead Sea. Your code is under that glass. The other code is a trap.",
        "Mop up afterwards. Humphrey never does.",
    ])
    orange_letter = letter([
        "Agent Orange,",
        "Which glass is the salty sea?",
        "Put your egg in each glass with a spoon.",
        "In the salty sea, the egg FLOATS!",
        "Your code is under that glass.",
    ], big=True)
    return [
        parent_sheet(11, total, "Friday 11 December: The float glass",
                     codes=[("Blue lock", "179"), ("Orange lock", "402")],
                     needs=["Four glasses or clear cups, salt (about 6 big spoonfuls per salty glass), two eggs, two spoons, a tray", "The hydrometer (B05), if it is one: an adult demonstrates", "Court Figures: two more each"],
                     tonight=["On a tray: Blue's glasses A and B, Orange's glasses A and B, each about two-thirds full. Stir lots of salt into <b>Blue's B</b> and <b>Orange's A</b> until no more dissolves; plain water in the others.",
                              "Under each glass, put its code slip: the real codes go under the salty glasses (Blue B: 179, Orange A: 402); the decoys under the plain ones.",
                              "Box: figures (two each) and biscuit card No. 3. Lock: 179 blue, 402 orange.",
                              "Basket: letters, eggs, spoons. Leave the tray on the kitchen table."],
                     morning=["Each lowers their egg into each glass. It floats in the salty one: the code is under that glass.",
                              "If the hydrometer is real, show it floating higher in the salty water.",
                              "Weekend Engine building can start tomorrow."],
                     answers=["Blue: B is salty, 179 (decoy under A: 517).", "Orange: A is salty, 402 (decoy under B: 360)."]),
        sheet(11, 2, total, "cream card", blue_letter, "Agent Blue's letter"),
        sheet(11, 3, total, "cream card", orange_letter, "Agent Orange's letter"),
        sheet(11, 4, total, "cream card",
              glass_label("blue", "A", "517") + glass_label("blue", "B", "179") + glass_label("orange", "A", "402") + glass_label("orange", "B", "360")
              + figures_label("blue", "the Dead Sea", 2) + figures_label("orange", "the Dead Sea", 2)
              + biscuit_card(3, "Belgium", "Speculoos", "9 out of 10", "Ate it on the train. Regret nothing."),
              "Glass labels and code slips · figure labels · biscuit card"),
    ]


def day12():
    total = 5
    blue_msg = ("Agents,<br>Jaipur. The pink city. I have not been back since I was fourteen.<br>"
                "A sealed envelope is in your basket. I did not send it. Open it together, both of you at once, "
                "and put what is inside next to your two torn pieces. Then wait for my call.")
    orange_msg = ("Agent Orange,<br>I am in Jaipur.<br>Open the envelope TOGETHER with Agent Blue.<br>"
                  "Put the pieces together.<br>Then wait for my call.")
    envelope = (f'<div class="card cut" style="width:120mm;height:60mm;border-color:{RED_INK};color:{RED_INK}"><div class="inner" style="align-items:center;justify-content:center;text-align:center">'
                f'<div class="serif" style="font-size:18pt;font-weight:700;letter-spacing:.08em">FOR BOTH AGENTS</div>'
                f'<div class="hand" style="font-size:22pt;line-height:1.1">Open together.<br>R.A.</div></div></div>')
    outbox = lambda colour: simple_card(colour, "The Outbox", f'<div style="font-size:{10 if colour == "blue" else 13}pt">Question from the Professor:<br><b>What would you say to Rowan?</b></div><div style="height:30mm;border:0.3mm dashed {NAVY};margin-top:2mm"></div><div style="font-size:8pt">Return to the basket tonight.</div>', width=92)
    return [
        parent_sheet(12, total, "Saturday 12 December: Jaipur, 1984",
                     needs=["The MIDDLE piece of the Jaipur photo with the 'T. & R.A., Jaipur, 1984' label glued on its back", "India note (Blue) and Nepal Everest 50 (Orange), two airmail envelopes", "An airmail envelope for the sealed 'For both agents' envelope"],
                     tonight=["Put the middle photo piece in an airmail envelope and stick the FOR BOTH AGENTS label on it. Seal it.",
                              "Atlas envelopes: labels on, notes in.",
                              "Basket: postcards, Atlas envelopes, the sealed envelope, Outbox slips. Arm the iPad."],
                     morning=["They open the sealed envelope together and complete the photograph with their two pieces.",
                              "Turn it over: the label and the smudged print. Compare the print with the lifted print on the board: it matches.",
                              "Ring Day 12 'Jaipur, 1984'. The Professor admits who R.A. is.",
                              "Pin the photo in the centre of the Incident Board. Outbox slips: 'What would you say to Rowan?'",
                              "Weekend: Engine building with the batches so far. Bedtime story: The Snake Charmer, page 51."],
                     answers=["No padlock today.", "The print on the back matches the print lifted from the case: R.A. left it."]),
        sheet(12, 2, total, "photo paper or cream card", postcard_fronts("jaipur"), "Postcard fronts"),
        sheet(12, 3, total, "cream card", postcard_back("blue", blue_msg, 10) + postcard_back("orange", orange_msg, 14), "Postcard backs"),
        sheet(12, 4, total, "cream card",
              atlas_label("blue", 5, "India", "rupees", "The Snake Charmer, page 51", "1984")
              + atlas_label("orange", 5, "Nepal", "50 rupees (Everest)", "The Snake Charmer, page 51", "1984") + envelope,
              "Atlas labels · sealed envelope label"),
        sheet(12, 5, total, "cream card", outbox("blue") + outbox("orange"), "Outbox slips"),
    ]


DAYS = {2: day02, 3: day03, 4: day04, 5: day05, 6: day06, 7: day07, 8: day08, 9: day09, 10: day10, 11: day11, 12: day12}


def build(day):
    name = f"day-{day:02d}"
    html_path = PRINT / f"{name}.html"
    html_path.write_text(page(f"Day {day} print pack", DAYS[day]()))
    pdf = OUT / f"{name}.pdf"
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--virtual-time-budget=8000",
                    f"--print-to-pdf={pdf}", html_path.as_uri()], capture_output=True)
    if not pdf.exists() or pdf.stat().st_mtime < html_path.stat().st_mtime:
        raise SystemExit(f"PDF not written for day {day}")
    print(pdf.relative_to(ROOT))


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for d in [int(a) for a in sys.argv[1:]] or sorted(DAYS):
        build(d)
