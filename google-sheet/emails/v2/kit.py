"""teel. email kit v2: pictures (headlines, charts, diagrams, icons) and the HTML building blocks.

Pictures are drawn as HTML with the brand fonts, screenshotted by headless Chrome at 2x and saved to
assets/email/v2/. Body copy, tables and buttons stay real HTML so inboxes can read them.
"""
import json, os, re, subprocess, tempfile, html as H
from PIL import Image, ImageDraw

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
ART_DIR = os.path.join(ROOT, 'assets', 'email', 'v2')
PHOTOS = os.path.join(ROOT, 'assets', 'photos')
CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
LIVE = 'https://drinkteel.com/assets/email/v2/'

TEAL, NAVY, LEMON, CREAM, CARD, TILE, LINE, TEXT, WHITE = (
    '#1F6384', '#173A4C', '#F2D43D', '#F3EBD3', '#FBF6EA', '#E5D9BD', '#C9B995', '#36464F', '#FFFFFF')

ART = {}      # id -> dict(html=..., kind='png'|'jpg', alt=...)
SIZES = {}    # id -> (w, h) display size in CSS px
FILES = {}    # id -> file name in assets/email/v2/


def photo(name):
    from urllib.parse import quote
    return "'file://" + quote(os.path.join(PHOTOS, name)) + "'"


# ---------------------------------------------------------------- icons
ICONS = {
    'sprout': '<path d="M12 21v-9"/><path d="M12 12C12 8 9 5 5 5c0 4 3 7 7 7z"/><path d="M12 10c0-3 2.5-6 6.5-6 0 3.5-2.5 6-6.5 6z"/>',
    'cube': '<path d="M12 3l8 4.5v9L12 21l-8-4.5v-9z"/><path d="M4 7.5l8 4.5 8-4.5"/><path d="M12 12v9"/>',
    'lemon': '<circle cx="12" cy="12" r="8.5"/><circle cx="12" cy="12" r="5.2"/><path d="M12 6.8v10.4M6.8 12h10.4M8.3 8.3l7.4 7.4M15.7 8.3l-7.4 7.4"/>',
    'noleaf': '<path d="M6 18c0-7 5-12 13-12 0 8-5 13-13 13"/><path d="M6 18l7-7"/><path d="M3.5 3.5l17 17"/>',
    'glass': '<path d="M6 4h12l-1.6 15.2a2 2 0 0 1-2 1.8H9.6a2 2 0 0 1-2-1.8z"/><path d="M6.6 9h10.8"/>',
    'drop': '<path d="M12 3c3.5 4.5 6 7.8 6 11a6 6 0 0 1-12 0c0-3.2 2.5-6.5 6-11z"/>',
    'clock': '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3.2 2"/>',
    'calendar': '<rect x="4" y="5.5" width="16" height="14.5" rx="2"/><path d="M4 10h16M8.5 3.5v4M15.5 3.5v4"/>',
    'check': '<path d="M5 12.5l4.5 4.5L19 7.5"/>',
    'x': '<path d="M7 7l10 10M17 7L7 17"/>',
    'gift': '<rect x="4" y="10" width="16" height="10" rx="1.5"/><path d="M3 7h18v3H3zM12 7v13"/><path d="M12 7C10 3.5 6.5 4 7 6.2 7.4 7.5 12 7 12 7zM12 7c2-3.5 5.5-3 5-.8C16.6 7.5 12 7 12 7z"/>',
    'people': '<circle cx="9" cy="8" r="3.2"/><path d="M3 20c.4-3.6 3-5.5 6-5.5s5.6 1.9 6 5.5"/><path d="M16 4.8a3.2 3.2 0 0 1 0 6.4M18 14.8c1.9.6 3 2.4 3.2 5.2"/>',
    'truck': '<path d="M3 6.5h11v9.5H3zM14 9.5h4.2l2.8 3.2V16H14"/><circle cx="7" cy="17.5" r="1.8"/><circle cx="17" cy="17.5" r="1.8"/>',
    'tag': '<path d="M3.5 12.5V4.5a1 1 0 0 1 1-1h8l8.2 8.2a1.4 1.4 0 0 1 0 2l-7 7a1.4 1.4 0 0 1-2 0z"/><circle cx="8" cy="8" r="1.4"/>',
    'sun': '<circle cx="12" cy="12" r="4"/><path d="M12 2.5v2.5M12 19v2.5M2.5 12H5M19 12h2.5M5.3 5.3l1.8 1.8M16.9 16.9l1.8 1.8M5.3 18.7l1.8-1.8M16.9 7.1l1.8-1.8"/>',
    'dumbbell': '<path d="M6.5 7v10M17.5 7v10M3.5 9.5v5M20.5 9.5v5M6.5 12h11"/>',
    'coffee': '<path d="M4.5 9h12v5.5a5 5 0 0 1-5 5h-2a5 5 0 0 1-5-5z"/><path d="M16.5 11h1.5a2.5 2.5 0 0 1 0 5h-2"/><path d="M8.5 3.5v2.5M12.5 3.5v2.5"/>',
    'bell': '<path d="M6 16.5V11a6 6 0 0 1 12 0v5.5l1.8 1.8H4.2z"/><path d="M10 21h4"/>',
    'bag': '<rect x="4" y="7.5" width="16" height="12.5" rx="2"/><path d="M9 7.5V5.5a1.5 1.5 0 0 1 1.5-1.5h3A1.5 1.5 0 0 1 15 5.5v2"/>',
    'mail': '<rect x="3.5" y="5.5" width="17" height="13" rx="2"/><path d="M4 7l8 6 8-6"/>',
    'bacteria': '<rect x="5" y="8.5" width="14" height="7" rx="3.5"/><path d="M8 8.5V6M12 8.5V5.5M16 8.5V6M8 15.5V18M12 15.5v3M16 15.5V18"/>',
    'shaker': '<path d="M8 7h8l-1.2 13.5H9.2z"/><path d="M7.5 3.5h9V7h-9z"/>',
    'hat': '<path d="M4 15c0-5 3.5-8.5 8-8.5s8 3.5 8 8.5z"/><path d="M12 15h9.5"/>',
    'vote': '<rect x="4" y="4" width="16" height="16" rx="2.5"/><path d="M8 12.3l2.8 2.7L16.5 9.3"/>',
    'scoop': '<path d="M3 10.5h9.5a4.75 4.75 0 0 1-9.5 0z"/><path d="M12.5 11h8.5"/>',
    'restart': '<path d="M20 11a8 8 0 1 0-2.3 5.7"/><path d="M20 5v6h-6"/>',
    'chat': '<path d="M4 5.5h16v10H9.5L5.5 19v-3.5H4z"/>',
    'apple': '<path d="M12 7.5c-1.5-1.2-5-1.5-6.5 1.2C4 11.5 5 16 7.5 19c1.3 1.5 2.7 1.5 4.5.6 1.8.9 3.2.9 4.5-.6C19 16 20 11.5 18.5 8.7 17 6 13.5 6.3 12 7.5z"/><path d="M12 7.5c0-2 1-3.5 3-4"/>',
    'bread': '<path d="M5.5 20v-8.5a3.5 3.5 0 0 1-1.5-6.2C6 3.6 9 3.5 12 3.5s6 .1 8 1.8a3.5 3.5 0 0 1-1.5 6.2V20z"/>',
    'broccoli': '<circle cx="8" cy="9.5" r="3.5"/><circle cx="16" cy="9.5" r="3.5"/><circle cx="12" cy="6.5" r="3.5"/><path d="M10 13l2 8 2-8"/>',
    'phone': '<rect x="7" y="2.5" width="10" height="19" rx="2.2"/><path d="M11 18.5h2"/>',
}


def icon_svg(name, stroke, size, sw=2):
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{stroke}" stroke-width="{sw}" '
            f'stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</svg>')


def chip(name, fill=LEMON, stroke=NAVY, size=56):
    """A round icon chip, saved as its own picture (transparent corners)."""
    i = f'i-{name}-{fill[1:]}-{stroke[1:]}-{size}'.lower()
    if i not in ART:
        ART[i] = dict(kind='png', alt='', html=(
            f'<div class="it sm" id="{i}" style="width:{size}px;height:{size}px;border-radius:50%;background:{fill};'
            f'display:flex;align-items:center;justify-content:center">{icon_svg(name, stroke, round(size*.52))}</div>'))
    return i


# ---------------------------------------------------------------- pictures
def headline(i, text, bg=WHITE, fg=TEAL, dot=LEMON, size=54):
    end = '' if text.rstrip().endswith('?') else f'<span style="color:{dot}">.</span>'
    ART[i] = dict(kind='png', alt=re.sub('<[^>]+>', ' ', text).replace('  ', ' ') + ('' if end == '' else '.'), html=(
        f'<div class="it" id="{i}" style="background:{bg};padding:8px 28px 6px;text-align:center">'
        f'<div style="font:400 {size}px/1.1 \'Young Serif\',serif;letter-spacing:-.02em;color:{fg}">{text}{end}</div></div>'))
    return i


def title(i, text, bg=WHITE, fg=TEAL, kicker=None, kick_fg=None, size=38, dot=None):
    k = (f'<div style="font:800 12px/1 Montserrat;letter-spacing:.16em;text-transform:uppercase;color:{kick_fg or fg};'
         f'margin-bottom:12px">{kicker}</div>') if kicker else ''
    d = f'<span style="color:{dot}">.</span>' if dot else ''
    ART[i] = dict(kind='png', alt=re.sub('<[^>]+>', ' ', text) + ('.' if dot else ''), html=(
        f'<div class="it" id="{i}" style="background:{bg};padding:22px 30px 10px;text-align:center">{k}'
        f'<div style="font:400 {size}px/1.14 \'Young Serif\',serif;letter-spacing:-.015em;color:{fg}">{text}{d}</div></div>'))
    return i


def hero(i, img, pos, sticker, alt, bg=WHITE):
    a, b, c = sticker
    ART[i] = dict(kind='jpg', alt=alt, html=(
        f'<div class="it" id="{i}" style="background:{bg};height:450px">'
        f'<div style="position:absolute;left:40px;top:12px;width:520px;height:400px;border:5px solid {LEMON};'
        f'background:url({photo(img)}) {pos}/cover no-repeat"></div>'
        f'<div style="position:absolute;right:16px;bottom:6px;width:150px;height:150px;border-radius:50%;background:{TEAL};'
        f'border:4px solid {LEMON};box-shadow:0 0 0 3px {NAVY};color:#fff;display:flex;flex-direction:column;align-items:center;'
        f'justify-content:center;text-align:center;transform:rotate(-9deg)">'
        f'<span style="font:700 12.5px/1.2 Montserrat">{a}</span>'
        f'<b style="font:400 31px/1.1 \'Young Serif\';color:{LEMON};letter-spacing:-.02em;padding:2px 6px 4px">{b}</b>'
        f'<span style="font:700 12.5px/1.2 Montserrat">{c}</span></div></div>'))
    return i


def wave(top, bottom):
    i = f'w-{top[1:]}-{bottom[1:]}'.lower()
    if i not in ART:
        ART[i] = dict(kind='png', alt='', html=(
            f'<div class="it" id="{i}" style="height:44px;background:{top}"><svg width="600" height="44" viewBox="0 0 600 44" '
            f'preserveAspectRatio="none" style="display:block"><path d="M0 26 C 90 6 190 6 300 22 S 510 40 600 16 V44 H0Z" '
            f'fill="{bottom}"/></svg></div>'))
    return i


def inside(i, bg=LEMON):
    """'What's in a scoop' diagram: the pouch with four callouts."""
    lab = lambda x, y, big, small, align: (
        f'<div style="position:absolute;left:{x}px;top:{y}px;width:150px;text-align:{align}">'
        f'<div style="font:400 44px/1 \'Young Serif\';color:{NAVY};letter-spacing:-.02em">{big}</div>'
        f'<div style="font:700 14.5px/1.3 Montserrat;color:{NAVY};margin-top:6px">{small}</div></div>')
    line = lambda x1, y1, x2, y2: (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{NAVY}" stroke-width="2" '
                                   f'stroke-dasharray="1 6" stroke-linecap="round"/><circle cx="{x2}" cy="{y2}" r="5" fill="{NAVY}"/>'
                                   f'<circle cx="{x2}" cy="{y2}" r="2.2" fill="{LEMON}"/>')
    ART[i] = dict(kind='jpg', alt='What is in one scoop of teel.: 8g prebiotic fiber, 4g cane sugar, real lemon and ginger, 30 scoops a pouch.', html=(
        f'<div class="it" id="{i}" style="background:{bg};height:440px">'
        f'<div style="position:absolute;left:180px;top:50px;width:240px;height:340px;border-radius:22px;border:6px solid #fff;'
        f'box-shadow:0 0 0 3px {NAVY};background:url({photo("step-enjoy.jpg")}) -51px -86px/420px 420px no-repeat;transform:rotate(-2deg)"></div>'
        f'<svg width="600" height="440" style="position:absolute;left:0;top:0">'
        f'{line(160, 110, 222, 150)}{line(160, 318, 214, 300)}{line(440, 110, 382, 128)}{line(440, 318, 386, 330)}</svg>'
        f'{lab(14, 62, "8g", "prebiotic fiber<br>from 3 sources", "right")}{lab(14, 262, "Real", "lemon juice, lemon<br>peel and ginger", "right")}'
        f'{lab(436, 62, "4g", "cane sugar.<br>That&rsquo;s a teaspoon.", "left")}{lab(436, 262, "30", "scoops a pouch.<br>One a day.", "left")}</div>'))
    return i


def fibergap(i, bg=TEAL):
    fg, lab = (WHITE, CREAM) if bg in (TEAL, NAVY) else (NAVY, TEXT)
    trk = NAVY if bg == TEAL else (TILE if bg != LEMON else '#E8C72E')
    def row(y, label, parts, val, vcol):
        bars, x = '', 0
        for w, col in parts:
            bars += f'<div style="position:absolute;left:{x}px;top:0;width:{w}px;height:34px;background:{col}"></div>'; x += w
        return (f'<div style="position:absolute;left:40px;top:{y}px;font:700 14px/1 Montserrat;color:{lab}">{label}</div>'
                f'<div style="position:absolute;left:40px;top:{y+22}px;width:400px;height:34px;border-radius:17px;overflow:hidden;background:{trk}">{bars}</div>'
                f'<div style="position:absolute;left:458px;top:{y+16}px;font:400 40px/1 \'Young Serif\';color:{vcol}">{val}</div>')
    u = 400 / 38
    ART[i] = dict(kind='png', alt='Fiber per day. Target for men under 50: 38g. What most men eat: about 18g. Most men plus one scoop of teel.: about 26g.', html=(
        f'<div class="it" id="{i}" style="background:{bg};height:262px">'
        f'{row(18, "Daily target, men under 50", [(400, CREAM if bg in (TEAL, NAVY) else TEAL)], "38g", fg)}'
        f'{row(98, "What most men actually eat", [(round(18*u), TILE if bg in (TEAL, NAVY) else LINE)], "~18g", fg)}'
        f'{row(178, "Most men + one scoop of teel.", [(round(18*u), TILE if bg in (TEAL, NAVY) else LINE), (round(8*u), LEMON if bg != LEMON else TEAL)], "~26g", LEMON if bg in (TEAL, NAVY) else TEAL)}'
        f'</div>'))
    return i


def ring(i, bg=WHITE):
    import math
    r, C = 70, 2 * math.pi * 70
    parts = [(8, TEAL), (4, '#D8C59A'), (4.45, LEMON)]
    tot, gap, off, arcs = sum(p for p, _ in parts), 3, 0, ''
    for p, col in parts:
        L = (C - gap * 3) * p / tot
        arcs += (f'<circle cx="110" cy="110" r="{r}" fill="none" stroke="{col}" stroke-width="30" '
                 f'stroke-dasharray="{L:.2f} {C:.2f}" stroke-dashoffset="{-off:.2f}"/>'); off += L + gap
    fg = WHITE if bg in (TEAL, NAVY) else NAVY
    sub = CREAM if bg in (TEAL, NAVY) else TEXT
    key = lambda col, big, small: (f'<div style="display:flex;gap:12px;align-items:flex-start;margin-bottom:16px">'
                                   f'<i style="flex:0 0 14px;height:14px;border-radius:4px;background:{col};margin-top:6px"></i>'
                                   f'<div><div style="font:400 22px/1.15 \'Young Serif\';color:{fg}">{big}</div>'
                                   f'<div style="font:600 13px/1.4 Montserrat;color:{sub};margin-top:3px">{small}</div></div></div>')
    ART[i] = dict(kind='png', alt='One scoop: 8g prebiotic fiber, 4g cane sugar, 4.5g lemon and ginger.', html=(
        f'<div class="it" id="{i}" style="background:{bg};height:262px">'
        f'<svg width="220" height="220" style="position:absolute;left:24px;top:20px"><g transform="rotate(-90 110 110)">{arcs}</g>'
        f'<text x="110" y="112" text-anchor="middle" style="font:400 44px \'Young Serif\'" fill="{fg}">8g</text>'
        f'<text x="110" y="138" text-anchor="middle" style="font:700 13px Montserrat" fill="{sub}">of fiber</text></svg>'
        f'<div style="position:absolute;left:262px;top:24px;width:318px">'
        f'{key(TEAL, "8g prebiotic fiber", "Acacia 5g, guar gum (PHGG) 2g, XOS 1g")}'
        f'{key("#D8C59A", "4g cane sugar", "Plus allulose and monk fruit. No stevia.")}'
        f'{key(LEMON, "4.5g lemon + ginger", "Lemon juice, crystallized lemon, ginger")}</div></div>'))
    return i


def calendar(i, day, bg=WHITE):
    """Days 1 to 30 as a track, phases under it, a pin on today."""
    x0, w = 40, 520
    px = lambda d: x0 + (d - 0.5) / 30 * w
    phases = [(1, 7, 'Half a scoop'), (8, 14, 'Full scoop'), (15, 29, 'Make it a habit')]
    fg = WHITE if bg in (TEAL, NAVY) else NAVY
    sub = CREAM if bg in (TEAL, NAVY) else TEXT
    done = TEAL if bg not in (TEAL, NAVY) else LEMON
    todo = TILE if bg not in (TEAL, NAVY) else '#2C7396'
    ticks = ''.join(
        f'<div style="position:absolute;left:{px(d)-6.5:.1f}px;top:92px;width:13px;height:13px;border-radius:50%;'
        f'background:{done if d < day else (LEMON if d == day else todo)};{"box-shadow:0 0 0 3px " + NAVY + ";" if d == day else ""}"></div>'
        for d in range(1, 31))
    labels = ''.join(
        f'<div style="position:absolute;left:{px(a)-8:.0f}px;width:{px(b)-px(a)+16:.0f}px;top:122px;border-top:2px solid {LINE if bg not in (TEAL, NAVY) else "#5B8FAB"};'
        f'padding-top:8px;text-align:center;font:700 12px/1.25 Montserrat;color:{sub}">{"Day " + str(a) if a == b else f"Days {a}&ndash;{b}"}<br>'
        f'<span style="font-weight:600;opacity:.85">{t}</span></div>' for a, b, t in phases)
    labels += (f'<div style="position:absolute;left:{px(30)-62:.0f}px;width:76px;top:122px;border-top:2px solid {LINE if bg not in (TEAL, NAVY) else "#5B8FAB"};'
               f'padding-top:8px;text-align:right;font:700 12px/1.25 Montserrat;color:{sub}">Day 30<br><span style="font-weight:600;opacity:.85">Pouch done</span></div>')
    pin_x = px(day)
    ART[i] = dict(kind='png', alt=f'Your first month, day {day} of 30.', html=(
        f'<div class="it" id="{i}" style="background:{bg};height:186px">'
        f'<div style="position:absolute;left:{min(max(pin_x-62,8),468):.0f}px;top:22px;width:124px;height:46px;border-radius:12px;background:{NAVY};'
        f'color:#fff;text-align:center;padding-top:7px"><div style="font:400 19px/1 \'Young Serif\';color:{LEMON}">Day {day}</div>'
        f'<div style="font:700 11px/1.4 Montserrat">You are here</div></div>'
        f'<div style="position:absolute;left:{pin_x-7:.1f}px;top:66px;width:0;height:0;border-left:7px solid transparent;'
        f'border-right:7px solid transparent;border-top:9px solid {NAVY}"></div>{ticks}{labels}</div>'))
    return i


def buddyprog(i, n, bg=LEMON):
    x0, w = 46, 508
    px = lambda k: x0 + k / 15 * w
    nodes = [(1, 'A shot at a<br>free year'), (5, 'Free<br>pouch'), (15, 'Founding<br>Member')]
    fill = min(n, 15)
    dots = ''
    for k, t in nodes:
        on = n >= k
        dots += (f'<div style="position:absolute;left:{px(k)-21:.0f}px;top:70px;width:42px;height:42px;border-radius:50%;'
                 f'background:{TEAL if on else "#fff"};border:3px solid {NAVY};color:{LEMON if on else NAVY};text-align:center;'
                 f'font:400 19px/36px \'Young Serif\'">{k}</div>'
                 f'<div style="position:absolute;left:{min(px(k)-60, 600-130):.0f}px;width:120px;top:122px;text-align:center;'
                 f'font:700 12.5px/1.3 Montserrat;color:{NAVY}">{t}</div>')
    pin = px(fill)
    ART[i] = dict(kind='png', alt=f'Your progress: {n} of 15 buddies.', html=(
        f'<div class="it" id="{i}" style="background:{bg};height:172px">'
        f'<div style="position:absolute;left:{x0}px;top:84px;width:{w}px;height:14px;border-radius:7px;background:#fff;border:2px solid {NAVY}"></div>'
        f'<div style="position:absolute;left:{x0}px;top:84px;width:{pin-x0:.0f}px;height:14px;border-radius:7px;background:{TEAL};border:2px solid {NAVY}"></div>'
        f'{dots}<div style="position:absolute;left:{min(max(pin-58, 6), 478):.0f}px;top:14px;width:116px;height:40px;border-radius:11px;'
        f'background:{NAVY};color:#fff;text-align:center;padding-top:6px"><div style="font:400 17px/1 \'Young Serif\';color:{LEMON}">You: {n}</div>'
        f'<div style="font:700 10.5px/1.5 Montserrat">{"buddy" if n == 1 else "buddies"}</div></div></div>'))
    return i


def ladder(i, bg=LEMON):
    steps = [(1, 'buddy', 'A shot at a free year of teel.', 120), (5, 'buddies', 'A free pouch with your Batch #1 order', 170), (15, 'buddies', '6&nbsp;months of teel. free and a vote on our next flavor', 220)]
    cols = ''
    for k, (n, unit, text, h) in enumerate(steps):
        x = 40 + k * 178
        cols += (f'<div style="position:absolute;left:{x}px;bottom:24px;width:164px;height:{h + 60}px;border-radius:16px 16px 6px 6px;'
                 f'background:{[CARD, WHITE, TEAL][k]};border:3px solid {NAVY};padding:16px 14px;text-align:left">'
                 f'<div style="font:400 50px/1 \'Young Serif\';color:{[TEAL, TEAL, LEMON][k]}">{n}</div>'
                 f'<div style="font:800 12px/1 Montserrat;letter-spacing:.1em;text-transform:uppercase;color:{[NAVY, NAVY, WHITE][k]};margin:6px 0 10px">{unit}</div>'
                 f'<div style="font:700 14px/1.35 Montserrat;color:{[TEXT, TEXT, WHITE][k]}">{text}</div></div>')
    ART[i] = dict(kind='png', alt='Rewards: 1 buddy, a shot at a free year of teel. 5 buddies, a free pouch. 15 buddies, Founding Member: 6 months of teel. free and a flavor vote.', html=(
        f'<div class="it" id="{i}" style="background:{bg};height:330px">{cols}</div>'))
    return i


def flow(i, steps, bg=TEAL):
    fg, sub = (WHITE, CREAM) if bg in (TEAL, NAVY) else (NAVY, TEXT)
    circ_bg, circ_fg = (LEMON, NAVY) if bg in (TEAL, NAVY, WHITE, CARD) else (WHITE, NAVY)
    out = ''
    for k, (ic, t, s) in enumerate(steps):
        x = 20 + k * 190
        out += (f'<div style="position:absolute;left:{x}px;top:14px;width:180px;text-align:center">'
                f'<div style="width:84px;height:84px;margin:0 auto;border-radius:50%;background:{circ_bg};border:3px solid {NAVY};'
                f'display:flex;align-items:center;justify-content:center">{icon_svg(ic, circ_fg, 40, 2.2)}</div>'
                f'<div style="font:400 21px/1.15 \'Young Serif\';color:{fg};margin-top:14px">{t}</div>'
                f'<div style="font:600 13.5px/1.4 Montserrat;color:{sub};margin-top:6px;padding:0 8px">{s}</div></div>')
        if k < 2:
            out += (f'<svg width="40" height="20" style="position:absolute;left:{x + 160}px;top:46px"><path d="M2 10h30M26 4l7 6-7 6" '
                    f'fill="none" stroke="{LEMON if bg in (TEAL, NAVY) else NAVY}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/></svg>')
    ART[i] = dict(kind='png', alt=' Then '.join(f'{t}: {s}' for _, t, s in steps), html=(
        f'<div class="it" id="{i}" style="background:{bg};height:236px">{out}</div>'))
    return i


def scoops(i, bg=LEMON):
    def sc(x, fill, big, top, small):
        return (f'<div style="position:absolute;left:{x}px;top:20px;width:250px;text-align:center">'
                f'<div style="font:800 12px/1 Montserrat;letter-spacing:.14em;text-transform:uppercase;color:{NAVY}">{top}</div>'
                f'<svg width="200" height="110" viewBox="0 0 200 110" style="margin:14px auto 0;display:block">'
                f'<path d="M20 40h100a50 50 0 0 1-100 0z" fill="#fff" stroke="{NAVY}" stroke-width="4"/>'
                f'<clipPath id="c{x}"><path d="M20 40h100a50 50 0 0 1-100 0z"/></clipPath>'
                f'<rect x="20" y="{90 - fill*50}" width="100" height="60" fill="#F7F1E1" clip-path="url(#c{x})"/>'
                f'<path d="M20 {90 - fill*50:.0f}h100" stroke="#D8C59A" stroke-width="3" clip-path="url(#c{x})"/>'
                f'<path d="M120 42h70" stroke="{NAVY}" stroke-width="10" stroke-linecap="round"/></svg>'
                f'<div style="font:400 52px/1 \'Young Serif\';color:{TEAL};margin-top:8px">{big}</div>'
                f'<div style="font:700 14px/1.35 Montserrat;color:{NAVY};margin-top:6px">{small}</div></div>')
    ART[i] = dict(kind='png', alt='Week 1: half a scoop, 4g fiber. Week 2 on: a full scoop, 8g fiber.', html=(
        f'<div class="it" id="{i}" style="background:{bg};height:300px">{sc(40, .5, "4g", "Week 1", "Half a scoop.<br>Let your gut catch up.")}'
        f'<svg width="40" height="30" style="position:absolute;left:280px;top:96px"><path d="M4 15h26M24 7l8 8-8 8" fill="none" stroke="{NAVY}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg>'
        f'{sc(310, 1, "8g", "Week 2 on", "A full scoop.<br>All 8g of fiber.")}</div>'))
    return i


def gauge(i, bg=WHITE):
    ART[i] = dict(kind='png', alt='Your pouch: about 2 scoops left.', html=(
        f'<div class="it" id="{i}" style="background:{bg};height:300px">'
        f'<svg width="200" height="260" viewBox="0 0 200 260" style="position:absolute;left:70px;top:22px">'
        f'<clipPath id="pc"><path d="M22 34h156v206a10 10 0 0 1-10 10H32a10 10 0 0 1-10-10z"/></clipPath>'
        f'<path d="M22 34h156v206a10 10 0 0 1-10 10H32a10 10 0 0 1-10-10z" fill="#fff"/>'
        f'<rect x="22" y="222" width="156" height="40" fill="{LEMON}" clip-path="url(#pc)"/><path d="M24 222h152" stroke="{NAVY}" stroke-width="3"/>'
        f'<path d="M22 34h156v206a10 10 0 0 1-10 10H32a10 10 0 0 1-10-10z" fill="none" stroke="{NAVY}" stroke-width="4"/>'
        f'<path d="M22 20h156v14H22z" fill="{TILE}" stroke="{NAVY}" stroke-width="4"/>'
        f'<text x="100" y="120" text-anchor="middle" style="font:400 46px \'Young Serif\'" fill="{TEAL}">teel<tspan fill="{LEMON}">.</tspan></text>'
        f'</svg>'
        f'<div style="position:absolute;left:300px;top:70px;width:260px">'
        f'<div style="font:400 64px/1 \'Young Serif\';color:{TEAL}">~2</div>'
        f'<div style="font:700 16px/1.4 Montserrat;color:{NAVY};margin-top:8px">scoops left in a pouch<br>that started at 30.</div>'
        f'<div style="font:600 14px/1.45 Montserrat;color:{TEXT};margin-top:14px">Order now and the next one<br>shows up before you run out.</div></div></div>'))
    return i


def bigstat(i, num, line, bg=TEAL):
    fg = LEMON if bg in (TEAL, NAVY) else TEAL
    sub = WHITE if bg in (TEAL, NAVY) else NAVY
    ART[i] = dict(kind='png', alt=f'{num} {line}', html=(
        f'<div class="it" id="{i}" style="background:{bg};padding:18px 40px 22px;text-align:center">'
        f'<div style="font:400 120px/1 \'Young Serif\';letter-spacing:-.03em;color:{fg}">{num}</div>'
        f'<div style="font:700 18px/1.4 Montserrat;color:{sub};margin-top:10px">{line}</div></div>'))
    return i


def ticket(i, big, line, sub, bg=WHITE):
    ART[i] = dict(kind='png', alt=f'{big} {line}', html=(
        f'<div class="it" id="{i}" style="background:{bg};height:200px">'
        f'<div style="position:absolute;left:70px;top:20px;width:460px;height:160px;background:{LEMON};border-radius:14px;border:3px solid {NAVY};'
        f'-webkit-mask:radial-gradient(circle 16px at 0 50%,#0000 98%,#000) left/51% 100% no-repeat,radial-gradient(circle 16px at 100% 50%,#0000 98%,#000) right/51% 100% no-repeat"></div>'
        f'<div style="position:absolute;left:94px;top:42px;width:412px;height:116px;border:2px dashed {NAVY};border-radius:8px;'
        f'display:flex;align-items:center;gap:22px;padding:0 26px">'
        f'<div style="font:400 66px/1 \'Young Serif\';color:{NAVY};letter-spacing:-.02em">{big}</div>'
        f'<div><div style="font:800 19px/1.2 Montserrat;color:{NAVY}">{line}</div><div style="font:600 13.5px/1.4 Montserrat;color:{NAVY};margin-top:6px">{sub}</div></div></div></div>'))
    return i


def quote(i, text, sig, bg=LEMON):
    card = WHITE if bg == LEMON else LEMON
    ART[i] = dict(kind='png', alt=f'"{text}" {sig}', html=(
        f'<div class="it" id="{i}" style="background:{bg};padding:26px 34px 30px">'
        f'<div style="position:relative;background:{card};border:3px solid {NAVY};border-radius:18px;padding:40px 36px 28px">'
        f'<div style="position:absolute;left:26px;top:-34px;font:400 110px/1 \'Young Serif\';color:{TEAL}">&ldquo;</div>'
        f'<div style="font:400 27px/1.3 \'Young Serif\';color:{NAVY};letter-spacing:-.01em">{text}</div>'
        f'<div style="font:800 13px/1 Montserrat;letter-spacing:.12em;text-transform:uppercase;color:{TEAL};margin-top:20px">{sig}</div></div></div>'))
    return i


def trust(i='trust', bg=WHITE):
    items = [('sprout', '8g prebiotic<br>fiber'), ('cube', 'Just 4g<br>cane sugar'), ('noleaf', 'No stevia,<br>no sugar alcohols'), ('lemon', 'Real lemon<br>+ ginger')]
    cols = ''.join(f'<div style="width:130px;text-align:center"><div style="width:58px;height:58px;margin:0 auto;border-radius:50%;'
                   f'border:2.5px solid {TEAL};display:flex;align-items:center;justify-content:center">{icon_svg(ic, TEAL, 30, 2)}</div>'
                   f'<div style="font:700 11.5px/1.35 Montserrat;color:{NAVY};margin-top:10px;letter-spacing:.02em">{t}</div></div>'
                   for ic, t in items)
    ART[i] = dict(kind='png', alt='8g prebiotic fiber. Just 4g cane sugar. No stevia, no sugar alcohols. Real lemon and ginger.', html=(
        f'<div class="it" id="{i}" style="background:{bg};padding:22px 20px 20px;display:flex;justify-content:space-around">{cols}</div>'))
    return i


def logo(i='logo-v2', fg=TEAL, bg=WHITE, w=150):
    ART[i] = dict(kind='png', alt='teel.', html=(
        f'<div class="it sm" id="{i}" style="width:{w}px;background:{bg};padding:0">'
        f'<div style="font:400 {w*0.42:.0f}px/1 \'Young Serif\';color:{fg};letter-spacing:-.02em;text-align:center;padding:2px 0 6px">teel<span style="color:{LEMON}">.</span></div></div>'))
    return i


def pie(f, size=40):
    """A dot filled f quarters with lemon, for the 'how it tends to feel' stages."""
    i = f'pie-{f}'
    if i not in ART:
        ART[i] = dict(kind='png', alt='', html=(
            f'<div class="it sm" id="{i}" style="width:{size}px;height:{size}px;border-radius:50%;border:3px solid {TEAL};'
            f'background:conic-gradient({LEMON} {f*25}%,{CARD} 0)"></div>'))
    return i


# ---------------------------------------------------------------- photo crops (no Chrome needed)
def circle_crop(name, src, box, size=150):
    """Round crop of a site photo for feature rows. box is (x0, y0, x1, y1) as fractions."""
    out = os.path.join(ART_DIR, name + '.png')
    im = Image.open(os.path.join(PHOTOS, src)).convert('RGB')
    W, Hh = im.size
    c = im.crop((int(box[0]*W), int(box[1]*Hh), int(box[2]*W), int(box[3]*Hh))).resize((size*2, size*2), Image.LANCZOS)
    big = size * 8
    m = Image.new('L', (big, big), 0); ImageDraw.Draw(m).ellipse((0, 0, big-1, big-1), fill=255)
    m = m.resize((size*2, size*2), Image.LANCZOS)
    ring = Image.new('RGBA', (size*2, size*2), (0, 0, 0, 0)); ring.paste(c, (0, 0), m)
    d = ImageDraw.Draw(ring); d.ellipse((3, 3, size*2-4, size*2-4), outline=LEMON, width=10)
    ring.save(out, optimize=True)
    SIZES[name] = (size, size); FILES[name] = name + '.png'
    return name


def thumb(name, src, size=176):
    out = os.path.join(ART_DIR, name + '.jpg')
    Image.open(os.path.join(PHOTOS, src)).convert('RGB').resize((size*2, size*2), Image.LANCZOS).save(out, quality=84, optimize=True)
    SIZES[name] = (size, size); FILES[name] = name + '.jpg'
    return name


# ---------------------------------------------------------------- render
CSS = ("*{box-sizing:border-box;margin:0;padding:0}html,body{background:transparent;width:600px}"
       "body{font-family:Montserrat,sans-serif;-webkit-font-smoothing:antialiased}.it{width:600px;position:relative;overflow:hidden}"
       ".it.sm{display:block}.gap{height:24px}")
FONTS = '<link href="https://fonts.googleapis.com/css2?family=Young+Serif&family=Montserrat:wght@500;600;700;800&display=swap" rel="stylesheet">'
JS = ("<script>document.fonts.ready.then(function(){setTimeout(function(){var r=[].map.call(document.querySelectorAll('.it'),function(e){"
      "var b=e.getBoundingClientRect();return [e.id,b.left,b.top,b.width,b.height]});var p=document.createElement('pre');p.id='rects';"
      "p.style.display='none';p.textContent=JSON.stringify(r);document.body.appendChild(p)},400)})</script>")


def render(ids, tmp):
    page = os.path.join(tmp, 'p.html')
    open(page, 'w', encoding='utf-8').write(
        f'<!DOCTYPE html><html><head><meta charset="utf-8">{FONTS}<style>{CSS}</style></head><body>'
        + '<div class="gap"></div>'.join(ART[i]['html'] for i in ids) + JS + '</body></html>')
    base = [CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--allow-file-access-from-files',
            '--default-background-color=00000000', '--force-device-scale-factor=2', f'--user-data-dir={tmp}/prof']
    dom = subprocess.run(base + ['--window-size=600,1000', '--virtual-time-budget=9000', '--dump-dom', 'file://' + page],
                         capture_output=True, text=True).stdout
    rects = json.loads(H.unescape(re.search(r'<pre id="rects"[^>]*>(.*?)</pre>', dom, re.S).group(1)))
    height = int(max(t + h for _, _, t, _, h in rects)) + 10
    png = os.path.join(tmp, 'p.png')
    subprocess.run(base + [f'--window-size=600,{height}', '--virtual-time-budget=9000', f'--screenshot={png}', 'file://' + page],
                   capture_output=True)
    sheet = Image.open(png).convert('RGBA')
    for i, l, t, w, h in rects:
        im = sheet.crop((round(l*2), round(t*2), round((l+w)*2), round((t+h)*2)))
        SIZES[i] = (round(w), round(h))
        if ART[i]['kind'] == 'jpg':
            bg = Image.new('RGB', im.size, (255, 255, 255)); bg.paste(im, (0, 0), im)
            bg.save(os.path.join(ART_DIR, i + '.jpg'), quality=85, optimize=True, progressive=True); FILES[i] = i + '.jpg'
        else:
            im.save(os.path.join(ART_DIR, i + '.png'), optimize=True); FILES[i] = i + '.png'


def render_all():
    os.makedirs(ART_DIR, exist_ok=True)
    ids = list(ART)
    batch, est, tmp = [], 0, tempfile.mkdtemp()
    def guess(i):
        m = re.search(r'height:(\d+)px', ART[i]['html'])
        return int(m.group(1)) if m else 220
    for i in ids:
        if batch and est + guess(i) > 5200:
            render(batch, tmp); batch, est = [], 0
        batch.append(i); est += guess(i) + 24
    if batch:
        render(batch, tmp)


def copy_logo(name, src, w=150):
    """The real teel. wordmark pictures from v1."""
    im = Image.open(os.path.join(ROOT, 'assets', 'email', src))
    im.save(os.path.join(ART_DIR, name + '.png'), optimize=True)
    SIZES[name] = (w, round(w * im.size[1] / im.size[0])); FILES[name] = name + '.png'
    return name
