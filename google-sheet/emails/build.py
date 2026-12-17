#!/usr/bin/env python3
"""Writes the confirm email (sent by Code.gs to a buddy who joined through someone's link) into Code.gs.
   The Shopify emails are the .liquid files next to this one. Shopify needs every HTML tag written out whole and
   nothing before <!DOCTYPE>, so only CSS is shortened there. Pictures come from art.html; run art.sh after changing it."""
import os, re
HERE = os.path.dirname(os.path.abspath(__file__)); SITE = 'https://drinkteel.com/'; IMG = SITE + 'assets/email/'
F = "font-family:Montserrat,'Helvetica Neue',Helvetica,Arial,sans-serif"
TEAL, NAVY, LEMON, CREAM, CARD, INK = '#1F6384', '#173A4C', '#F2D43D', '#F3EBD3', '#FBF6EA', '#36464F'
FIRST = '{{ customer.first_name | default: "there" }}'
MINE, REF = SITE + '?my={{ code }}', SITE + '?ref={{ code }}'
CODE = "{% assign code = '' %}{% assign tags = customer.tags | join: ',' | split: ',' %}{% for t in tags %}{% assign tag = t | strip %}{% assign start = tag | slice: 0, 4 %}{% if start == 'ref-' %}{% assign code = tag | remove: 'ref-' %}{% endif %}{% endfor %}"

def row(inner, bg='#FFFFFF', pad='0 40px', align='center'):
    return f'<tr><td align="{align}" bgcolor="{bg}" style="background:{bg};padding:{pad};{F}">{inner}</td></tr>\n'
def img(name, alt, w=600, h=None, style=''):
    return f'<img src="{IMG}{name}" alt="{alt}" width="{w}"{f" height={chr(34)}{h}{chr(34)}" if h else ""} style="display:block;width:100%;max-width:{w}px;height:auto;border:0;{style}">'
def wide(name, alt='', bg='#FFFFFF'): return row(img(name, alt, style=f'{F};font-size:34px;line-height:1.2;font-weight:bold;color:{TEAL};text-align:center'), bg, '0')
def text(t, bg='#FFFFFF', color=INK, size=17, pad='0 48px', weight=500):
    return row(f'<p style="margin:0;font-size:{size}px;line-height:1.55;font-weight:{weight};color:{color}">{t}</p>', bg, pad)
def button(label, href, bg='#FFFFFF', pad='20px 40px 24px', fill=LEMON):
    return row(f'<a href="{href}" style="display:block;max-width:380px;margin:0 auto;background:{fill};color:{NAVY};{F};font-size:17px;line-height:1.2;font-weight:800;text-decoration:none;text-align:center;padding:17px 20px;border-radius:999px;border:2px solid {NAVY};border-right-width:5px;border-bottom-width:6px">{label}</a>', bg, pad)
FACTS = row(f'<p style="margin:0;font-size:15px;line-height:1.5;font-weight:800;letter-spacing:.03em;color:#FFFFFF"><span style="color:{LEMON}">8G FIBER</span> &nbsp;|&nbsp; 5G CANE SUGAR &nbsp;|&nbsp; <span style="color:{LEMON}">MADE FOR MEN</span></p>', TEAL, '16px 12px')
def foot(stop, claims=False, fine=''):
    small = f'margin:0 0 14px;font-size:12px;line-height:1.6;font-weight:500;color:{CREAM}'
    a = f'color:{CREAM};text-decoration:underline'
    return (row((f'<p style="{small}">{fine}</p>' if fine else '') +
        (f'<p style="{small}"><i>These statements have not been evaluated by the Food and Drug Administration. This product is not intended to diagnose, treat, cure or prevent any disease.</i></p>' if claims else '') +
        f'<a href="{SITE}">{img("logo-foot.png", "teel.", 150, 66, "margin:10px auto 8px")}</a>'
        f'<p style="margin:0 0 16px;font-size:15px;font-weight:700"><a href="https://instagram.com/drinkteel" style="color:{LEMON};text-decoration:none">Instagram</a> <span style="color:{CREAM}">&nbsp;&middot;&nbsp;</span> <a href="https://www.tiktok.com/@drinkteel" style="color:{LEMON};text-decoration:none">TikTok</a></p>'
        f'<p style="{small};margin:0">Teel Nutrition LLC<br>260 1st Ave S, Ste 200 #120, St. Petersburg, FL 33701<br>{stop.replace("STYLE", a)}</p>', NAVY, '26px 40px 30px'))

def page(title, peek, strip, body):
    return (f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="light only"><meta name="supported-color-schemes" content="light"><title>{title}</title>\n'
        "<style>@import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@500;600;700;800&display=swap');body{margin:0;padding:0}a{color:#1F6384}</style></head>\n"
        f'<body style="margin:0;padding:0;background:{CREAM}"><div style="display:none;max-height:0;overflow:hidden">{peek}{{% for i in (1..60) %}}&nbsp;&zwnj;{{% endfor %}}</div>\n'
        f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" bgcolor="{CREAM}"><tr><td align="center"><table role="presentation" width="600" cellpadding="0" cellspacing="0" style="width:100%;max-width:600px">\n'
        + row(f'<p style="margin:0;font-size:13px;line-height:1.4;font-weight:800;letter-spacing:.06em;color:{LEMON}">{strip}</p>', NAVY, '12px 16px')
        + row(f'<a href="{SITE}">{img("logo.png", "teel.", 150, 66)}</a>', pad='24px 20px 8px') + body + '</table></td></tr></table></body></html>')

SHOP_STOP = '<a href="{{ unsubscribe_url }}" style="STYLE">Unsubscribe</a>'
RULES = f"Buddies must use their own email. Canceled orders don't count. Rewards ship with Batch #1. US only. No purchase necessary to enter the drawing. <a href=\"{SITE}rules\" style=\"color:{CREAM}\">Official rules</a>"
SCOOP = [('i-fiber.png', '8g of prebiotic fiber', 'Most men get about half the fiber they need. This closes a real chunk of the gap.'),
         ('i-bug.png', 'Spore-based probiotic', 'Shelf-stable. No fridge, no pills.'),
         ('i-lemon.png', 'Tastes like lemonade', 'Real lemon and ginger, 5g of cane sugar. No stevia.')]

# 4. Confirm: sent by Code.gs to a buddy who joined the list through someone's link. NAME, WHO and LINK are filled in there.
CONFIRM = page('Confirm your email for teel.', 'One tap and you count.', 'BATCH #1 PREORDERS OPEN SOON',
    wide('h-confirm.png', 'One tap, and you count.') + text('WHO. Confirm your email so it counts.', pad='6px 40px 0', weight=600) + button('Confirm my email', 'LINK', pad='20px 40px 34px') +
    FACTS + foot("Didn't sign up? Ignore this email."))

gs = os.path.join(HERE, '..', 'Code.gs'); s = open(gs).read()
line = 'var CONFIRM_HTML = ' + __import__('json').dumps(CONFIRM).replace('</', '<\\/') + ';   // written by emails/build.py'
s = re.sub(r'^var CONFIRM_HTML = .*$', lambda m: line, s, flags=re.M) if 'var CONFIRM_HTML' in s else s
open(gs, 'w').write(s)
