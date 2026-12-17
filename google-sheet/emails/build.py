#!/usr/bin/env python3
"""Writes every teel. email from one set of blocks, so they always look alike.
   python3 google-sheet/emails/build.py   ->  google-sheet/emails/*.liquid  (paste into Shopify: Messaging > Code your own)
                                              and the confirm email inside google-sheet/Code.gs
   Pictures (headlines, photos with stickers) come from art.html; run art.sh after changing it.
   In Shopify, {{ customer... }} and {{ unsubscribe_url }} fill themselves in. A person's link code is their "ref-CODE" tag."""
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
def cards(items, bg):
    out = ''
    for icon, h, p in items:
        left = f'<td width="64" valign="middle" style="padding:16px 0 16px 18px">{img(icon, "", 48, 48)}</td>' if icon else ''
        out += (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin:0 0 12px;background:{CARD};border-radius:16px"><tr>{left}'
                f'<td align="left" style="padding:16px 20px;{F}"><b style="display:block;font-size:19px;line-height:1.25;font-weight:800;color:{TEAL}">{h}</b>'
                f'<span style="font-size:15px;line-height:1.45;font-weight:500;color:{INK}">{p}</span></td></tr></table>')
    return row(out, bg, '6px 32px 8px')
def steps(n, bg):
    out = ''
    for at, label in [(1, 'Entered to win free teel. for a year'), (5, 'A free pouch with your Batch #1 order'), (15, 'Founding Member: shaker, hat and a vote on our next flavor')]:
        got, left = n >= at, at - n
        a, b, c = (TEAL, '#FFFFFF', LEMON) if got else (CARD, INK, TEAL)
        out += (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin:0 0 12px;background:{a};border-radius:16px"><tr>'
                f'<td align="left" style="padding:16px 8px 16px 20px;{F}"><b style="display:block;font-size:19px;line-height:1.25;font-weight:800;color:{c}">{at} {"buddy" if at == 1 else "buddies"}</b>'
                f'<span style="font-size:15px;line-height:1.45;font-weight:500;color:{b}">{label}</span></td>'
                f'<td width="92" align="right" style="padding:16px 18px 16px 0;{F};font-size:15px;font-weight:800;white-space:nowrap;color:{c if got else NAVY}">{"Earned" if got else f"{left} to go"}</td></tr></table>')
    return row(out, bg, '6px 32px 8px')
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

EMAILS = {}
# 1. Welcome: goes to everyone who joins the list.
EMAILS['welcome'] = ("You're in.", 'You get the first shot at Batch #1.', page("You're in.", 'You get the first shot at Batch #1.', 'BATCH #1 PREORDERS OPEN SOON',
    wide('h-welcome.png', "You're in. Way early, too.") + text('The first 1,000 pouches get 25% off for life.<br>You\'ll hear before anyone else.', pad='6px 40px 0', weight=600) +
    button("See what's in it", SITE + '#inside') + wide('p-welcome.jpg', 'A teel. Lemon Ginger pouch next to a splashing glass of teel.') +
    text(f'Hey {FIRST}. teel. is a gut health drink made for men. One lemon ginger scoop in cold water, once a day. That\'s the whole routine.', pad='20px 48px 14px') +
    wide('w-lemon.png') + wide('s-inside.png', "What's in a scoop.", LEMON) + cards(SCOOP, LEMON) +
    button('Follow along on Instagram', 'https://instagram.com/drinkteel', LEMON, '12px 40px 30px', '#FFFFFF') + FACTS + foot(SHOP_STOP, True)))

# 2. Buddy emails: at 1, 5 and 15 buddies, and one away from 5 and 15.
def buddy(key, n, subject, peek, alt, sub, photo_alt, para, btn):
    nudge = n in (4, 14)
    EMAILS[f'buddies-{n:02d}'] = (subject, peek, CODE + page(subject, peek, 'BATCH #1 PREORDERS ARE OPEN',
        wide(f'h-{key}.png', alt) + text(sub, pad='6px 40px 0', weight=600) + button(btn, MINE) + wide(f'p-{key}.jpg', photo_alt) +
        text(f'Hey {FIRST}. {para}', pad='20px 48px 14px') +
        wide('w-lemon.png') + wide('s-buddies.png', 'Your buddies so far.', LEMON) + steps(n, LEMON) +
        wide('w-lemon-teal.png', '', LEMON) + wide('s-share.png', 'Send this to your group chat.', TEAL) +
        row(f'<a href="{REF}" style="display:block;background:#FFFFFF;border-radius:14px;padding:16px 12px;{F};font-size:18px;font-weight:800;color:{TEAL};text-decoration:none">drinkteel.com/?ref={{{{ code }}}}</a>', TEAL, '8px 40px 30px') +
        foot(SHOP_STOP, False, RULES)))
buddy('b1', 1, "You're in the drawing.", 'Your first buddy just came through.', "That's one buddy. You're entered.", 'You could win free teel. for a year.', 'A teel. pouch next to a glass of teel.',
      'Your first buddy came through, and that gets you one entry. Four more and a free pouch ships with your Batch #1 order.', 'See your rewards')
buddy('b4', 4, "You're one buddy away.", 'One more and a free pouch is yours.', 'One buddy away from a free pouch.', "Four down. Who's number five?", 'A hand picking up a teel. pouch',
      "Four buddies in. One more and we'll put a free pouch in with your Batch #1 order.", 'Get your link')
buddy('b5', 5, 'You earned a free pouch.', "It ships with your Batch #1 order.", 'Free pouch. You earned it.', 'It ships with your Batch #1 order.', 'A hand picking up a teel. pouch',
      "Five buddies. That's a free pouch, and there's nothing you need to do. At 15 you're a Founding Member: teel. shaker, hat and a vote on our next flavor.", 'See your rewards')
buddy('b14', 14, 'One. More. Buddy.', 'Founding Member is right there.', 'One. More. Buddy.', 'Founding Member is right there.', 'A teel. pouch next to a finished glass of teel.',
      "Fourteen buddies. One more gets you the teel. shaker, the hat and a vote on our next flavor.", 'Get your link')
buddy('b15', 15, 'Welcome, Founding Member.', 'Shaker, hat and a vote on our next flavor.', 'Welcome, Founding Member.', 'Shaker, hat and a vote on our next flavor.', 'Luka, Aubrey and Brennen, the founders of teel.',
      "Fifteen buddies. Your shaker and hat ship with Batch #1, and we'll email you when it's time to vote. Thank you. Seriously.<br><br>Luka, Aubrey and Brennen", 'See your rewards')

# 3. The drop: sent by hand when preorders open.
EMAILS['batch-1-open'] = ("Batch #1 is open.", 'First 1,000 pouches get 25% off for life.', page('Batch #1 is open.', 'First 1,000 pouches get 25% off for life.', 'FIRST 1,000 POUCHES: 25% OFF FOR LIFE',
    wide('h-launch.png', "It's here. Batch #1 is open.") + text('$25.99 a pouch. The first 1,000 pouches lock in 25% off for life.', pad='6px 48px 0', weight=600) +
    button('Preorder Batch #1', SITE + '#reserve') + wide('p-launch.jpg', 'A teel. Lemon Ginger pouch next to a splashing glass of teel.') +
    text(f'Hey {FIRST}. You were early, so you\'re hearing this first. Order today and your pouches ship SHIP_DATE.', pad='20px 48px 14px') +
    wide('w-lemon.png') + wide('s-inside.png', "What's in a scoop.", LEMON) + cards(SCOOP, LEMON) + button('Claim yours', SITE + '#reserve', LEMON, '14px 40px 18px', '#FFFFFF') +
    wide('w-lemon-teal.png', '', LEMON) + wide('s-bring.png', 'Bring your buddies.', TEAL) +
    cards([(None, '1 buddy', "You're entered to win free teel. for a year."), (None, '5 buddies', 'A free pouch with your Batch #1 order.'), (None, '15 buddies', 'Founding Member: teel. shaker, hat and a vote on our next flavor.')], TEAL) +
    text('You get your own link when you order.', TEAL, CREAM, 15, '4px 40px 26px', 600) + foot(SHOP_STOP, True, RULES)))

# 4. Confirm: sent by Code.gs to a buddy who joined the list through someone's link. NAME, WHO and LINK are filled in there.
CONFIRM = page('Confirm your email for teel.', 'One tap and you count.', 'BATCH #1 PREORDERS OPEN SOON',
    wide('h-confirm.png', 'One tap, and you count.') + text('WHO. Confirm your email so it counts.', pad='6px 40px 0', weight=600) + button('Confirm my email', 'LINK', pad='20px 40px 34px') +
    FACTS + foot("Didn't sign up? Ignore this email."))

def shrink(html):
    """Same email, shorter code: anything repeated is named once with {% capture %} and reused. Checked by expanding it again."""
    html = re.sub(r'>\n<', '><', html); names, out = iter('abcdfghjkmpquvwyzABCDEFGHJKMPQRSTUVWXYZ'), html
    caps = []
    while True:
        best = (40, None)
        for size in (400, 300, 220, 160, 120, 90, 70, 55, 45, 36, 30):
            seen = {}
            for i in range(0, len(out) - size):
                t = out[i:i + size]
                if '{' in t or '}' in t or '\n' in t: continue
                if t in seen: continue
                seen[t] = 1
                if out.find(t, i + size) < 0: continue
                # stretch it as far as it still repeats
                e = i + size
                while e < len(out) and out[e] not in '{}\n' and out.count(out[i:e + 1]) > 1: e += 1
                t = out[i:e]; gain = (out.count(t) - 1) * len(t) - out.count(t) * 5 - 32
                if gain > best[0]: best = (gain, t)
            if best[1]: break
        if not best[1]: break
        try: n = next(names)
        except StopIteration: break
        out = out.replace(best[1], '{{%s}}' % n); caps.append((n, best[1]))
    back = out
    for n, t in caps: back = back.replace('{{%s}}' % n, t)
    assert back == html
    return ''.join('{%% capture %s %%}%s{%% endcapture %%}' % c for c in caps) + '\n' + out

for name, (subject, peek, html) in EMAILS.items():
    html = html.replace('</body>', '{{ open_tracking_block }}</body>')   # Shopify requires this and the unsubscribe link
    html = shrink(html)
    open(f'{HERE}/{name}.liquid', 'w').write(html)
    print(f'{name:14} {len(html) // 1024:>3} KB  subject: {subject}  |  preview: {peek}')
gs = os.path.join(HERE, '..', 'Code.gs'); s = open(gs).read()
line = 'var CONFIRM_HTML = ' + __import__('json').dumps(CONFIRM).replace('</', '<\\/') + ';   // written by emails/build.py'
s = re.sub(r'^var CONFIRM_HTML = .*$', lambda m: line, s, flags=re.M) if 'var CONFIRM_HTML' in s else s
open(gs, 'w').write(s)
