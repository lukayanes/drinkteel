"""Builds every teel. customer email (v2) into google-sheet/emails/v2/out/<key>.html.

python3 build.py            draw the pictures, then write the emails
python3 build.py --no-art   write the emails only (pictures already drawn)

Each file is the complete code for one Shopify Messaging email. Pictures live at
https://drinkteel.com/assets/email/v2/ (push the site after drawing them).
"""
import os, sys, html as H
from kit import *  # noqa

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out')
F = "font-family:Montserrat,'Helvetica Neue',Helvetica,Arial,sans-serif;"
NAME = '{{ customer.first_name | default: "there" }}'
CODE = ('{% assign code = "" %}{% assign tags = customer.tags | join: "," | split: "," %}{% for t in tags %}{% assign g = t | strip %}'
        '{% assign s = g | slice: 0, 4 %}{% if s == "ref-" %}{% assign code = g | remove: "ref-" %}{% endif %}{% endfor %}')
SITE = 'https://drinkteel.com/'
DOCTOR = 'Pregnant or nursing, on medication, or have a medical condition? Talk to your doctor before you start.'
FDA = ('These statements have not been evaluated by the Food and Drug Administration. This product is not intended to '
       'diagnose, treat, cure or prevent any disease.')

# ---------------------------------------------------------------- HTML blocks
def esc(s): return H.escape(s, quote=True)


def row(bg, inner, pad='0', align='center'):
    return f'<tr><td align="{align}" style="background:{bg};{F}padding:{pad}">{inner}</td></tr>'


def img(i, small=False, alt=None):
    w, h = SIZES.get(i, (600, 100))
    a = ART.get(i, {}).get('alt', '') if alt is None else alt
    st = f'display:block;width:{w}px;max-width:100%;height:auto;border:0;margin:0 auto' if small else \
         f'display:block;width:100%;max-width:{w}px;height:auto;border:0;margin:0 auto'
    return f'<img src="@@U@@{FILES.get(i, i + ".png")}" width="{w}" alt="{esc(a)}" style="{st}">'


def pic(i, bg=WHITE, pad='0'): return row(bg, img(i), pad)


def w(top, bottom): return pic(wave(top, bottom), top)


def p(text, bg=WHITE, pad='18px 44px 6px', size=17, weight=500, color=TEXT, align='center'):
    return row(bg, f'<p style="margin:0;font-size:{size}px;line-height:1.6;color:{color};font-weight:{weight};text-align:{align}">{text}</p>', pad)


def sub(text, bg=WHITE, color=NAVY): return p(text, bg, '4px 44px 0', 18, 700, color)


def btn(label, link, bg=WHITE, fill=LEMON, pad='22px 40px 28px'):
    return row(bg, f'<a href="{link}" style="display:block;max-width:360px;margin:0 auto;background:{fill};color:{NAVY};font-size:17px;'
                   f'font-weight:800;text-decoration:none;padding:17px 20px;border-radius:99px;border:2px solid {NAVY};border-right-width:5px;'
                   f'border-bottom-width:6px;{F}">{label}</a>', pad)


def strip(text, bg=NAVY, fg=LEMON):
    return row(bg, f'<b style="font-size:13px;letter-spacing:.08em;color:{fg}">{text}</b>', '12px 16px')


def top(strip_text, head_id, head_text, strip_bg=NAVY, strip_fg=LEMON):
    return [strip(strip_text, strip_bg, strip_fg), row(WHITE, img('logo-v2', True), '24px 0 6px'), pic(headline(head_id, head_text))]


def fine(text, bg, color=TEXT, pad='4px 44px 24px'):
    return row(bg, f'<p style="margin:0;font-size:12px;line-height:1.55;color:{color};text-align:center">{text}</p>', pad)


def cards(items, bg, card=CARD, tcol=TEAL, xcol=TEXT, chip_fill=LEMON, chip_stroke=NAVY, pad='6px 32px 14px'):
    """Icon + title + text, one card per row."""
    out = ''
    for ic, t, x in items:
        c = chip(ic, chip_fill, chip_stroke, 52)
        out += (f'<table width="100%" cellpadding="0" cellspacing="0" style="margin:0 0 12px;border-radius:16px;background:{card}"><tr>'
                f'<td width="74" valign="top" style="padding:16px 0 14px 18px">{img(c, True)}</td>'
                f'<td align="left" style="padding:16px 20px 16px 6px;{F}font-size:15px;line-height:1.5;color:{xcol}">'
                f'<b style="display:block;font-size:19px;line-height:1.3;font-weight:800;color:{tcol};margin-bottom:2px">{t}</b>{x}</td></tr></table>')
    return row(bg, out, pad)


def grid(items, bg, card=WHITE, tcol=TEAL, xcol=TEXT, chip_fill=LEMON, chip_stroke=NAVY, pad='6px 24px 16px'):
    """2 by 2 icon cards."""
    cells = []
    for ic, t, x in items:
        c = chip(ic, chip_fill, chip_stroke, 52)
        cells.append(f'<td width="50%" valign="top" style="padding:6px"><table width="100%" cellpadding="0" cellspacing="0" '
                     f'style="border-radius:16px;background:{card};border:2px solid {NAVY}"><tr><td align="center" style="padding:18px 14px 18px;{F}">'
                     f'{img(c, True)}<b style="display:block;font-size:18px;line-height:1.25;font-weight:800;color:{tcol};margin:10px 0 4px">{t}</b>'
                     f'<span style="font-size:14px;line-height:1.45;color:{xcol}">{x}</span></td></tr></table></td>')
    rows = ''.join('<tr>' + ''.join(cells[k:k+2]) + '</tr>' for k in range(0, len(cells), 2))
    return row(bg, f'<table width="100%" cellpadding="0" cellspacing="0">{rows}</table>', pad)


def numbered(items, bg, card=NAVY, tcol=LEMON, xcol=WHITE, ncol=NAVY, nfill=LEMON, pad='6px 32px 16px'):
    out = ''
    for k, (t, x) in enumerate(items, 1):
        out += (f'<table width="100%" cellpadding="0" cellspacing="0" style="margin:0 0 12px;border-radius:16px;background:{card}"><tr>'
                f'<td width="62" valign="top" style="padding:16px 0 16px 18px"><div style="width:40px;height:40px;border-radius:50%;'
                f'background:{nfill};color:{ncol};text-align:center;font:800 18px/40px Montserrat,Helvetica,Arial,sans-serif">{k}</div></td>'
                f'<td align="left" style="padding:16px 20px 16px 8px;{F}font-size:15px;line-height:1.5;color:{xcol}">'
                f'<b style="display:block;font-size:18px;line-height:1.3;font-weight:800;color:{tcol};margin-bottom:2px">{t}</b>{x}</td></tr></table>')
    return row(bg, out, pad)


def stat_cards(items, bg, card=WHITE, pad='6px 24px 10px'):
    cells = ''.join(f'<td width="{100//len(items)}%" valign="top" style="padding:6px"><table width="100%" cellpadding="0" cellspacing="0" '
                    f'style="border-radius:16px;background:{card};border:2px solid {NAVY}"><tr><td align="center" style="padding:18px 8px;{F}">'
                    f'<b style="display:block;font-size:32px;line-height:1;font-weight:800;color:{TEAL};letter-spacing:-.02em">{big}</b>'
                    f'<span style="display:block;margin-top:8px;font-size:13px;line-height:1.4;font-weight:600;color:{TEXT}">{small}</span></td></tr></table></td>'
                    for big, small in items)
    return row(bg, f'<table width="100%" cellpadding="0" cellspacing="0"><tr>{cells}</tr></table>', pad)


def panel(title_text, rows_, bg, pad='6px 40px 18px'):
    """Label-style table: heavy rules, two columns."""
    r = ''.join(f'<tr><td align="left" style="padding:10px 0;border-top:1px solid {NAVY};{F}font-size:15px;color:{NAVY};font-weight:700">{a}</td>'
                f'<td align="right" style="padding:10px 0;border-top:1px solid {NAVY};{F}font-size:15px;color:{NAVY};font-weight:{800 if b[:1].isdigit() else 600}">{b}</td></tr>'
                for a, b in rows_)
    return row(bg, f'<table width="100%" cellpadding="0" cellspacing="0" style="background:#fff;border:3px solid {NAVY};border-radius:4px"><tr><td style="padding:16px 20px 12px">'
                   f'<p style="margin:0 0 8px;{F}font-size:26px;font-weight:800;color:{NAVY};letter-spacing:-.01em">{title_text}</p>'
                   f'<table width="100%" cellpadding="0" cellspacing="0" style="border-top:8px solid {NAVY}">{r}</table></td></tr></table>', pad)


def compare(left_title, left, right_title, right, bg, pad='6px 28px 18px'):
    def col(t, items, ic, fill, stroke, head_bg, head_fg):
        c = chip(ic, fill, stroke, 30)
        li = ''.join(f'<tr><td width="40" valign="top" style="padding:10px 0 0 14px">{img(c, True)}</td>'
                     f'<td align="left" style="padding:13px 12px 0 6px;{F}font-size:15px;line-height:1.35;color:{TEXT};font-weight:600">{x}</td></tr>' for x in items)
        return (f'<td width="50%" valign="top" style="padding:6px"><table width="100%" cellpadding="0" cellspacing="0" style="background:#fff;border-radius:16px;'
                f'border:2px solid {NAVY};overflow:hidden"><tr><td colspan="2" align="center" style="background:{head_bg};padding:12px;{F}font-size:15px;'
                f'font-weight:800;color:{head_fg}">{t}</td></tr>{li}<tr><td colspan="2" style="height:16px"></td></tr></table></td>')
    return row(bg, f'<table width="100%" cellpadding="0" cellspacing="0"><tr>{col(left_title, left, "check", TEAL, WHITE, TEAL, WHITE)}'
                   f'{col(right_title, right, "x", "#C2492E", WHITE, NAVY, LEMON)}</tr></table>', pad)


def qa(items, bg, pad='6px 32px 18px', head=TEAL):
    r = ''.join(f'<tr><td align="left" valign="top" width="42%" style="padding:14px 14px 14px 18px;background:{CARD if k % 2 == 0 else WHITE};{F}'
                f'font-size:15px;line-height:1.4;font-weight:800;color:{head}">{a}</td><td align="left" valign="top" style="padding:14px 18px 14px 4px;'
                f'background:{CARD if k % 2 == 0 else WHITE};{F}font-size:15px;line-height:1.45;color:{TEXT}">{b}</td></tr>'
                for k, (a, b) in enumerate(items))
    return row(bg, f'<table width="100%" cellpadding="0" cellspacing="0" style="border:2px solid {NAVY};border-radius:16px;overflow:hidden;background:#fff">{r}</table>', pad)


def checklist(items, bg=WHITE, cols=None, pad='6px 32px 18px'):
    head = ''
    if cols:
        head = (f'<tr><td></td>' + ''.join(f'<td align="center" width="70" style="padding:12px 0 4px;{F}font-size:12px;font-weight:800;'
                                           f'letter-spacing:.08em;text-transform:uppercase;color:{TEAL}">{c}</td>' for c in cols) + '</tr>')
    box = f'<div style="width:24px;height:24px;border:2.5px solid {NAVY};border-radius:6px;background:#fff;margin:0 auto"></div>'
    r = ''.join(f'<tr><td align="left" style="padding:14px 10px 14px 20px;border-top:1px solid {TILE};{F}font-size:16px;line-height:1.4;font-weight:700;color:{NAVY}">{x}</td>'
                + ''.join(f'<td align="center" style="padding:14px 0;border-top:1px solid {TILE}">{box}</td>' for _ in (cols or [1])) + '</tr>'
                for x in items)
    return row(bg, f'<table width="100%" cellpadding="0" cellspacing="0" style="background:#fff;border:2px solid {NAVY};border-radius:16px">{head}{r}'
                   f'<tr><td colspan="3" style="height:6px"></td></tr></table>', pad)


def features(items, bg=WHITE, pad='10px 34px 10px'):
    """Round photo + text, alternating sides."""
    out = ''
    for k, (c, t, x) in enumerate(items):
        pic_td = f'<td width="160" valign="middle" style="padding:8px">{img(c, True)}</td>'
        txt_td = (f'<td valign="middle" align="{"left" if k % 2 == 0 else "right"}" style="padding:8px 10px;{F}font-size:16px;line-height:1.5;color:{TEXT}">'
                  f'<b style="display:block;font-size:30px;line-height:1.1;font-weight:800;color:{TEAL};letter-spacing:-.02em;margin-bottom:6px">{t}</b>{x}</td>')
        out += f'<table width="100%" cellpadding="0" cellspacing="0" style="margin-bottom:8px"><tr>{pic_td + txt_td if k % 2 == 0 else txt_td + pic_td}</tr></table>'
    return row(bg, out, pad)


def steps_row(items, bg=WHITE, pad='14px 24px 8px'):
    cells = ''.join(f'<td width="33%" valign="top" align="center" style="padding:6px;{F}">{img(t, True)}'
                    f'<b style="display:block;margin-top:10px;font-size:18px;color:{TEAL};font-weight:800">{k}. {a}</b>'
                    f'<span style="display:block;margin-top:2px;font-size:13.5px;line-height:1.4;color:{TEXT}">{b}</span></td>'
                    for k, (t, a, b) in enumerate(items, 1))
    return row(bg, f'<table width="100%" cellpadding="0" cellspacing="0"><tr>{cells}</tr></table>', pad)


def linkbox(bg=TEAL):
    return row(bg, f'<a href="{SITE}?ref={{{{code}}}}" style="display:block;background:#fff;border:2px dashed {NAVY};border-radius:14px;padding:16px 12px;'
                   f'font-size:19px;font-weight:800;color:{TEAL};text-decoration:none">drinkteel.com/?ref={{{{code}}}}</a>', '8px 40px 10px')


def textbubble(bg=WHITE, pad='6px 40px 8px'):
    msg = (f'Been waiting on this lemon ginger fiber drink called teel. 8g of fiber, 4g sugar. '
           f'First 1,000 pouches get 25% off for life: drinkteel.com/?ref={{{{code}}}}')
    return row(bg, f'<p style="margin:0 0 8px;font-size:12px;font-weight:800;letter-spacing:.1em;text-transform:uppercase;color:{TEAL}">Copy, paste, send</p>'
                   f'<table cellpadding="0" cellspacing="0" align="right" style="max-width:420px"><tr><td align="left" style="background:#1F8BF3;border-radius:20px 20px 4px 20px;'
                   f'padding:14px 18px;{F}font-size:15px;line-height:1.45;color:#fff;font-weight:500">{msg}</td></tr></table>', pad, 'left')


def quickreplies(items, bg=WHITE, pad='10px 36px 18px'):
    pills = ''.join(f'<a href="mailto:hello@drinkteel.com?subject={t.replace("&rsquo;", "%27").replace(" ", "%20")}" style="display:inline-block;margin:5px 4px;padding:12px 18px;'
                    f'border:2px solid {NAVY};border-radius:99px;background:{c};color:{NAVY};font-size:15px;font-weight:800;text-decoration:none">{t}</a>'
                    for t, c in items)
    return row(bg, pills, pad)


def footer(offer='FIRST 1,000 POUCHES &nbsp;&middot;&nbsp; 25% OFF FOR LIFE', doctor=False, extra=''):
    d = DOCTOR + '<br><br>' if doctor else ''
    S = f'margin:0 0 14px;font-size:12px;line-height:1.6;color:{CREAM}'
    return [
        row(LEMON, f'<b style="font-size:14px;letter-spacing:.08em;color:{NAVY}">{offer}</b>', '14px 12px'),
        pic(trust(), WHITE),
        row(NAVY, f'<p style="{S}">{extra}{d}<i>{FDA}</i></p>{img("logo-foot-v2", True)}'
                  f'<p style="margin:14px 0;font-size:15px;font-weight:700;color:{CREAM}"><a href="https://instagram.com/drinkteel" style="color:{LEMON};text-decoration:none">Instagram</a>'
                  f' &nbsp;&middot;&nbsp; <a href="https://www.tiktok.com/@drinkteel" style="color:{LEMON};text-decoration:none">TikTok</a></p>'
                  f'<p style="{S}">Teel Nutrition LLC<br>260 1st Ave S, Ste 200 #120, St. Petersburg, FL 33701<br>'
                  f'<a href="{{{{ unsubscribe_url }}}}" style="color:{CREAM}">Unsubscribe</a></p>', '28px 40px 30px'),
    ]


def page(title_text, pre, rows_, liquid=''):
    return ('<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width">'
            '<meta name="color-scheme" content="light only"><title>' + esc(title_text) + '</title>'
            "<style>@import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@500;600;700;800&display=swap');"
            '@media(max-width:480px){.px{padding-left:20px!important;padding-right:20px!important}}</style></head>'
            f'<body style="margin:0;background:{CREAM}">' + liquid +
            '<div style="display:none;max-height:0;overflow:hidden">' + pre + '{% for i in (1..60) %}&nbsp;&zwnj;{% endfor %}</div>'
            '<table width="100%" cellpadding="0" cellspacing="0" style="background:' + CREAM + '"><tr><td align="center">'
            '<table width="600" cellpadding="0" cellspacing="0" style="width:100%;max-width:600px">' + ''.join(rows_) +
            '</table></td></tr></table>{{ open_tracking_block }}</body></html>')


# ---------------------------------------------------------------- shared pictures
def setup():
    copy_logo('logo-v2', 'logo.png'); copy_logo('logo-foot-v2', 'logo-foot.png')
    for n in ('scoop', 'stir', 'enjoy'):
        thumb(f't-{n}', f'step-{n}.jpg')
    circle_crop('c-scoop', 'step-scoop.jpg', (0.46, 0.00, 0.92, 0.46))
    circle_crop('c-enjoy', 'step-enjoy.jpg', (0.60, 0.06, 1.00, 0.46))
    circle_crop('c-stir', 'step-stir.jpg', (0.48, 0.04, 0.92, 0.48))
    circle_crop('c-pouch', 'step-enjoy.jpg', (0.10, 0.24, 0.70, 0.84))


FOUND = "We couldn't find anything made for men that we'd actually want to drink every day. So we made it."
PRE = SITE + '#reserve'
STICK_25 = ('First 1,000', '25% off', 'for life')
POS = '50% 86%'


# ---------------------------------------------------------------- the emails
def welcome():
    r = top('BATCH #1 PREORDERS ARE OPEN', 'h2-welcome', "You're in.<br>Way early, too")
    r += [sub('The first 1,000 pouches get 25% off for life.<br>Batch #1 ships February 2027.'), btn('Preorder Batch #1', PRE),
          pic(hero('p2-welcome', 'step-scoop.jpg', POS, STICK_25, 'A scoop of teel. pouring into a glass of water next to a teel. pouch.')),
          p(f'Hey {NAME}. teel. is a gut health drink made for men. One lemon ginger scoop in cold water, once a day. Here&rsquo;s what&rsquo;s in it, and why guys stick with it.'),
          row(WHITE, '', '18px 0 0'), w(WHITE, LEMON),
          pic(title('t-w-inside', "What's in a scoop", LEMON, NAVY, dot=TEAL), LEMON), pic(inside('d-inside'), LEMON),
          fine('Fiber from acacia, guar gum (PHGG) and XOS. Sweetened with cane sugar, allulose and monk fruit. No stevia.', LEMON, NAVY, '4px 56px 26px'),
          w(LEMON, TEAL), pic(title('t-w-gap', 'Most guys get about half<br>the fiber they need', TEAL, WHITE, dot=LEMON, size=34), TEAL),
          pic(fibergap('d-gap-teal'), TEAL),
          fine('Sources: National Academies, Dietary Reference Intakes; USDA, What We Eat in America.', TEAL, CREAM, '0 44px 26px'),
          w(TEAL, WHITE), pic(title('t-w-why', 'Why guys stick with it', WHITE, TEAL, dot=LEMON)),
          features([('c-scoop', 'Easy', 'One scoop, 14 oz of cold water, thirty seconds. No pills, no blender.'),
                    ('c-enjoy', 'Tastes like lemonade', 'Real lemon and ginger. Not chalky, not gritty, not a supplement.'),
                    ('c-stir', 'Starts gentle', 'Half a scoop the first week while your gut gets used to more fiber.')]),
          w(WHITE, CREAM), pic(title('t-w-price', 'The founders price', CREAM, TEAL, dot=LEMON), CREAM),
          stat_cards([('$25.99', 'intro price a pouch<br>($45.99 after preorders)'), ('$0.87', 'a scoop<br>30 scoops a pouch'), ('25%', 'off every order<br>after, for life')], CREAM),
          fine('25% off for life is for the first 1,000 pouches only. Then the offer ends.', CREAM, TEXT, '4px 44px 0'),
          btn('Claim a founders pouch', PRE, CREAM)]
    return page("You're in.", 'Batch #1 ships February 2027.', r + footer())


def launch():
    r = top('PREORDERS ARE OPEN &nbsp;&middot;&nbsp; SHIPS FEBRUARY 2027', 'h2-launch', "It's here.<br>Batch #1 is open", LEMON, NAVY)
    r += [sub('1,000 pouches lock in 25% off for life.<br>When they&rsquo;re gone, the offer ends.'), btn('Preorder now', PRE),
          pic(hero('p2-launch', 'step-enjoy.jpg', POS, STICK_25, 'A splashing glass of teel. over ice next to a teel. pouch.')),
          p(f'Hey {NAME}. You signed up early, so you&rsquo;re hearing it first. Preorders for Batch #1 are open right now, and the founders price won&rsquo;t come back.'),
          row(WHITE, '', '18px 0 0'), w(WHITE, TEAL),
          pic(title('t-l-how', 'How the preorder works', TEAL, WHITE, dot=LEMON), TEAL),
          pic(flow('d-l-flow', [('tag', 'Order today', '$25.99 a pouch. Nothing else to pay later.'), ('calendar', 'We make it', 'Batch #1. Your pouch is held for you.'),
                               ('truck', 'It ships', 'February 2027. We email you the day it does.')]), TEAL),
          w(TEAL, WHITE), pic(title('t-l-get', "What you're getting", WHITE, TEAL, dot=LEMON)), pic(ring('d-ring')),
          panel('One scoop', [('Scoop', '20g in 14 oz of cold water'), ('Prebiotic fiber', '8g'), ('Cane sugar', '4g'), ('Also sweetened with', 'Allulose + monk fruit'),
                              ('Flavor', 'Real lemon + ginger'), ('Scoops a pouch', '30')], WHITE),
          w(WHITE, LEMON), pic(quote('q-founders', FOUND, 'Luka, Aubrey and Brennen'), LEMON),
          btn('Get my pouch', PRE, LEMON, WHITE, '6px 40px 30px')]
    return page('Batch #1 is open.', '1,000 pouches at the founders price. Then it&rsquo;s gone.', r + footer())


def share():
    r = top('BATCH #1 SHIPS FEBRUARY 2027', 'h2-share', "You're in. Now<br>bring a buddy")
    r += [sub('Thanks for preordering. Your pouches ship in February 2027.'), btn('Get your link', SITE + '?ref={{code}}'),
          pic(hero('p2-share', 'step-enjoy.jpg', POS, ('1 buddy', 'In', 'the drawing'), 'A splashing glass of teel. next to a teel. pouch.')),
          p(f'Hey {NAME}. Here&rsquo;s the easy win while you wait: send your link to the guys who&rsquo;d actually use this. Every buddy who preorders through it counts.'),
          row(WHITE, '', '18px 0 0'), w(WHITE, LEMON),
          pic(title('t-s-get', 'What your buddies get you', LEMON, NAVY, dot=TEAL), LEMON), pic(ladder('d-ladder'), LEMON),
          w(LEMON, TEAL), pic(title('t-s-how', 'How it works', TEAL, WHITE, dot=LEMON), TEAL),
          pic(flow('d-s-flow', [('chat', 'Send your link', 'Text it to the group chat.'), ('people', 'A buddy preorders', 'With his own email.'),
                               ('gift', 'You earn', 'Rewards ship with Batch #1.')]), TEAL),
          linkbox(), fine(f'Track your buddies any time at <a href="{SITE}account.html" style="color:{LEMON}">drinkteel.com/account.html</a>', TEAL, CREAM, '6px 40px 28px'),
          w(TEAL, WHITE), textbubble(), row(WHITE, '', '0 0 26px')]
    rules = ('Buddies must preorder with their own email. Canceled orders don&rsquo;t count. Rewards ship with Batch #1. US only. No purchase necessary to enter the drawing. '
             f'<a href="{SITE}rules.html" style="color:{CREAM}">Official rules</a><br><br>')
    return page('Bring a buddy.', 'Every buddy who preorders through your link counts.', r + footer(extra=rules), CODE)


BUDDY = {
    1: ("That's one buddy.<br>You're entered", 'You could win free teel. for a year.', 'step-scoop.jpg', ('1 buddy', 'Entered', 'to win'),
        'Your first buddy came through, so you&rsquo;re in the drawing for a free year of teel. Four more and a free pouch ships with your Batch #1 order.', 'See your rewards'),
    4: ('One buddy away<br>from a free pouch', 'Four down. Who&rsquo;s number five?', 'step-stir.jpg', ('Just', '1 to go', 'free pouch'),
        'Four buddies in. One more and we&rsquo;ll put a free pouch in with your Batch #1 order.', 'Get your link'),
    5: ('Free pouch.<br>You earned it', 'It ships with your Batch #1 order.', 'step-enjoy.jpg', ('On us', 'Free', 'pouch'),
        'Five buddies. That&rsquo;s a free pouch, and there&rsquo;s nothing you need to do. It ships with your Batch #1 order.', 'See your rewards'),
    14: ('One. More.<br>Buddy', 'Founding Member is right there.', 'step-stir.jpg', ('Just', '1 to go', 'Founding Member'),
         'Fourteen buddies. One more gets you the teel. shaker, the hat and a vote on our next flavor.', 'Get your link'),
    15: ('Welcome, Founding<br>Member', 'Shaker, hat and a vote on our next flavor.', '../founders.jpg', ('From the', '3 of us', 'thank you'),
         'Fifteen buddies. Your shaker and hat ship with Batch #1, and we&rsquo;ll email you when it&rsquo;s time to vote on our next flavor.', 'See your rewards'),
}
PERKS = [('shaker', 'teel. shaker', 'Shake it, take it to the gym.'), ('hat', 'teel. hat', 'Yours when you hit 15.'),
         ('vote', 'A flavor vote', 'Help pick what comes after Lemon Ginger.'), ('gift', 'Free pouch', 'Already yours at 5 buddies.')]


def buddy(n):
    head, s, ph, st, body, cta = BUDDY[n]
    link = SITE + ('account.html' if cta.startswith('See') else '?ref={{code}}')
    r = top('YOUR BUDDY REWARDS', f'h2-b{n}', head, LEMON, NAVY)
    r += [sub(s), btn(cta, link),
          pic(hero(f'p2-b{n}', ph, '50% 30%' if 'founders' in ph else POS, st, 'teel.')), p(f'Hey {NAME}. {body}'), row(WHITE, '', '18px 0 0'),
          w(WHITE, LEMON), pic(title(f't-b{n}-prog', 'Your progress', LEMON, NAVY, dot=TEAL), LEMON), pic(buddyprog(f'd-prog-{n}', n), LEMON), row(LEMON, '', '0 0 18px')]
    if n == 1:
        r += [w(LEMON, TEAL), pic(title('t-b1-who', 'Who to send it to', TEAL, WHITE, dot=LEMON), TEAL),
              grid([('dumbbell', 'The gym crew', 'They already care what goes in.'), ('people', 'The group chat', 'One text, a dozen guys.'),
                    ('coffee', 'The coffee guy', 'Three cups by noon. Needs this.'), ('phone', 'Your brother', 'He&rsquo;ll pretend he doesn&rsquo;t need it.')], TEAL),
              linkbox(), row(TEAL, '', '0 0 22px'), w(TEAL, WHITE)]
    elif n in (4, 14):
        r += [w(LEMON, TEAL), pic(title(f't-b{n}-next', 'Here&rsquo;s what&rsquo;s next' if n == 14 else 'One more gets you', TEAL, WHITE, dot=LEMON), TEAL)]
        r += [cards(PERKS[:3] if n == 14 else [('gift', 'A free pouch', 'Ships in the same box as your Batch #1 order.')], TEAL, NAVY, LEMON, WHITE)]
        r += [linkbox(), row(TEAL, '', '0 0 22px'), w(TEAL, WHITE), row(WHITE, '', '20px 0 0'), textbubble(), row(WHITE, '', '0 0 22px')]
    elif n == 5:
        r += [w(LEMON, TEAL), pic(title('t-b5-next', 'Next stop: Founding Member', TEAL, WHITE, kicker='10 more buddies', kick_fg=LEMON, dot=LEMON), TEAL),
              grid(PERKS[:3] + [('people', '15 buddies', 'That&rsquo;s all it takes.')], TEAL), linkbox(), row(TEAL, '', '0 0 22px'), w(TEAL, WHITE)]
    else:
        r += [w(LEMON, WHITE), pic(quote('q-b15', 'Fifteen guys are drinking teel. because of you. That&rsquo;s how this thing grows. Thank you. Seriously.',
                                         'Luka, Aubrey and Brennen', WHITE), WHITE),
              pic(title('t-b15-earned', "What you've earned", WHITE, TEAL, dot=LEMON)),
              checklist_done([('A shot at a free year of teel.', 'You&rsquo;re in the drawing.'), ('A free pouch', 'Ships with Batch #1.'),
                              ('The teel. shaker and hat', 'Ships with Batch #1.'), ('A vote on our next flavor', 'We&rsquo;ll email you.')])]
    rules = ('Buddies must preorder with their own email. Canceled orders don&rsquo;t count. Rewards ship with Batch #1. US only. No purchase necessary to enter the drawing. '
             f'<a href="{SITE}rules.html" style="color:{CREAM}">Official rules</a><br><br>')
    return page(head.replace('<br>', ' '), s, r + footer(extra=rules), CODE)


FEEL = [('Week 1', 'Getting used to it', 'Your gut is adjusting to more fiber. A little gas or rumbling is normal.'),
        ('Weeks 2&ndash;4', 'Things start moving', 'Regularity tends to show up. Going around the same time most days.'),
        ('Month 2', 'Easier, lighter', 'Easier trips. You feel lighter after you go, and stop thinking about it.'),
        ('Month 3 and on', 'Your new normal', 'One scoop is just part of the day, and your gut keeps getting the fiber it was missing.')]


def feel(bg, pad='6px 32px 6px'):
    out = ''
    for k, (when, t, x) in enumerate(FEEL, 1):
        last = k == 4
        hi = LEMON if bg == TEAL else TEAL
        out += (f'<table width="100%" cellpadding="0" cellspacing="0" style="margin:0 0 10px;border-radius:16px;background:{hi if last else CARD}"><tr>'
                f'<td width="64" valign="top" style="padding:18px 0 14px 18px">{img(pie(k), True)}</td>'
                f'<td align="left" style="padding:14px 20px 16px 6px;{F}font-size:15px;line-height:1.5;color:{(NAVY if hi == LEMON else CREAM) if last else TEXT}">'
                f'<span style="display:block;font-size:13px;font-weight:700;color:{(NAVY if hi == LEMON else CREAM) if last else TEAL}">{when}</span>'
                f'<b style="display:block;font-size:19px;line-height:1.3;font-weight:800;color:{(NAVY if hi == LEMON else WHITE) if last else NAVY};margin:2px 0 2px">{t}</b>{x}</td></tr></table>')
    return [row(bg, out, pad), fine('Everyone&rsquo;s gut is different. This is what a daily fiber habit tends to do, not a promise.', bg,
                                    CREAM if bg in (TEAL, NAVY) else TEXT, '2px 44px 24px')]


def checklist_done(items, bg=WHITE, pad='6px 32px 22px'):
    c = chip('check', TEAL, WHITE, 34)
    r = ''.join(f'<tr><td width="54" valign="top" style="padding:14px 0 14px 18px;border-top:{"0" if k == 0 else "1px solid " + TILE}">{img(c, True)}</td>'
                f'<td align="left" style="padding:14px 18px 14px 4px;border-top:{"0" if k == 0 else "1px solid " + TILE};{F}font-size:15px;line-height:1.4;color:{TEXT}">'
                f'<b style="display:block;font-size:17px;color:{NAVY}">{a}</b>{b}</td></tr>' for k, (a, b) in enumerate(items))
    return row(bg, f'<table width="100%" cellpadding="0" cellspacing="0" style="border:2px solid {NAVY};border-radius:16px;background:{CARD}">{r}</table>', pad)


def month_top(strip_text, key, head, s, ph, st, alt, cta=None):
    r = top(strip_text, f'h2-{key}', head)
    r += [sub(s)]
    if cta: r += [btn(*cta)]
    else: r += [row(WHITE, '', '18px 0 0')]
    r += [pic(hero(f'p2-{key}', ph, '50% 30%' if ph == 'founders.jpg' else POS, st, alt))]
    return r


def m0():
    r = month_top('DAY ONE', 'm0', "It's here.<br>Start with half", 'Half a scoop a day for the first week.', 'step-scoop.jpg', ('Week one', 'Half', 'a scoop'),
                  'Half a scoop of teel. pouring into a glass of water.', ('See how to make it', SITE + '#routine'))
    r += [p(f'Hey {NAME}. Your gut isn&rsquo;t used to this much fiber yet. Most guys get about half of what they need. Go slow this week and the rest of the month goes a lot smoother.'),
          row(WHITE, '', '10px 0 0'), pic(title('t-m0-how', 'How to make it', WHITE, TEAL, dot=LEMON)),
          steps_row([('t-scoop', 'Scoop', 'Half a scoop this week.'), ('t-stir', 'Stir', 'Into 14 oz of cold water.'), ('t-enjoy', 'Enjoy', 'Same time every day.')]),
          row(WHITE, '', '0 0 22px'), w(WHITE, LEMON), pic(title('t-m0-month', 'Your first month', LEMON, NAVY, dot=TEAL), LEMON),
          pic(calendar('d-cal-1', 1, LEMON), LEMON), row(LEMON, '', '0 0 20px'),
          w(LEMON, TEAL), pic(title('t-m0-feel', 'How it tends to feel', TEAL, WHITE, dot=LEMON), TEAL)] + feel(TEAL) + [
          w(TEAL, WHITE), pic(title('t-m0-tips', 'Three tips for week one', WHITE, TEAL, dot=LEMON)),
          cards([('drop', 'Drink more water', 'An extra glass or two a day. Fiber needs water to do its job.'),
                 ('clock', 'Pick a time', 'Same time every day. Breakfast and after the gym both work.'),
                 ('scoop', 'Stay at half', 'Move to a full scoop around day 8, once you feel fine.')], WHITE), row(WHITE, '', '0 0 12px')]
    return page("It's here.", 'Half a scoop a day for the first week.', r + footer('ONE SCOOP &nbsp;&middot;&nbsp; ONCE A DAY', True))


def m2():
    r = month_top('DAY THREE', 'm2', 'Find your<br>teel. time', 'Same time every day is the whole trick.', 'step-stir.jpg', ('Same time', 'Every', 'day'),
                  'A glass of teel. being mixed with a frother next to a teel. pouch.')
    r += [p(f'Hey {NAME}. The guys who stick with fiber don&rsquo;t think about it. They tie it to something they already do. Pick your time this week and the rest takes care of itself.'),
          row(WHITE, '', '18px 0 0'), w(WHITE, LEMON), pic(title('t-m2-pick', 'Pick one', LEMON, NAVY, dot=TEAL), LEMON),
          grid([('sun', 'With breakfast', 'Before the day gets away from you.'), ('dumbbell', 'After the gym', 'Cold and lemony when you&rsquo;re thirsty anyway.'),
                ('coffee', 'The 3pm slump', 'Swap the second coffee for it.'), ('clock', 'Your call', 'Any time works. Same time daily is the trick.')],
               LEMON, WHITE, TEAL, TEXT, TEAL, WHITE),
          row(LEMON, '', '0 0 14px'), w(LEMON, TEAL), pic(title('t-m2-stick', 'Make it stick', TEAL, WHITE, dot=LEMON), TEAL),
          numbered([('Keep it in sight', 'Pouch next to the coffee maker or your shaker.'), ('Stack it', 'Right after something you already do every day.'),
                    ('Set a reminder', 'One phone alarm for the first two weeks.')], TEAL),
          w(TEAL, WHITE), pic(title('t-m2-where', 'Where you are', WHITE, TEAL, dot=LEMON)), pic(calendar('d-cal-3', 3)), row(WHITE, '', '0 0 14px')]
    return page('Find your teel. time.', 'Same time every day is the whole trick.', r + footer('ONE SCOOP &nbsp;&middot;&nbsp; ONCE A DAY', True))


def m4():
    r = month_top('WEEK ONE', 'm4', "A little gassy?<br>That's normal", 'Your gut is getting used to more fiber.', 'step-enjoy.jpg', ('Totally', 'Normal', 'it settles'),
                  'A glass of teel. next to a teel. pouch.')
    r += [p(f'Hey {NAME}. This is the easiest week to quit. Don&rsquo;t. Here&rsquo;s what&rsquo;s going on, and how to make it easier.'),
          row(WHITE, '', '18px 0 0'), w(WHITE, TEAL), pic(title('t-m4-what', "What's happening", TEAL, WHITE, dot=LEMON), TEAL),
          pic(flow('d-m4-flow', [('sprout', 'More fiber', 'More than your gut is used to.'), ('bacteria', 'Good bacteria eat it', 'That&rsquo;s what prebiotic fiber is for.'),
                                ('clock', 'Gas while they adjust', 'For most guys it settles in a week or two.')]), TEAL),
          w(TEAL, WHITE), pic(title('t-m4-normal', 'Normal or not?', WHITE, TEAL, dot=LEMON)),
          compare('Normal this week', ['Some gas', 'Rumbling', 'Feeling a little full'], 'Call your doctor', ['Bad pain', 'Blood', 'Anything not settling down'], WHITE),
          w(WHITE, LEMON), pic(title('t-m4-fix', 'Easy fixes', LEMON, NAVY, dot=TEAL), LEMON),
          cards([('scoop', 'Stay at half a scoop', 'Don&rsquo;t move up until you feel fine. A few extra days is okay.'),
                 ('drop', 'Keep the water up', 'Fiber without enough water can back you up.'),
                 ('clock', 'Same time every day', 'Your gut likes a routine.')], LEMON, WHITE),
          row(LEMON, '', '0 0 10px'), w(LEMON, WHITE), pic(calendar('d-cal-5', 5)), row(WHITE, '', '0 0 14px')]
    return page("A little gassy? That's normal.", 'Your gut is getting used to more fiber.', r + footer('ONE SCOOP &nbsp;&middot;&nbsp; ONCE A DAY', True))


def m6():
    r = month_top('WEEK ONE', 'm6', 'Did you take<br>it today?', 'If yes, nice. If not, there&rsquo;s still time.', 'step-scoop.jpg', ('Day seven', '8g', 'of fiber'),
                  'A scoop of teel. pouring into a glass of water.')
    apple, bread, broc = (chip(x, LEMON, NAVY, 64) for x in ('apple', 'bread', 'broccoli'))
    foods = ''.join(f'<td width="33%" align="center" valign="top" style="padding:6px;{F}"><table width="100%" cellpadding="0" cellspacing="0" style="background:#fff;'
                    f'border:2px solid {NAVY};border-radius:16px"><tr><td align="center" style="padding:18px 8px">{img(c, True)}'
                    f'<b style="display:block;margin-top:10px;font-size:26px;color:{TEAL};font-weight:800">{n}</b><span style="font-size:13.5px;line-height:1.4;color:{TEXT};font-weight:600">{t}</span></td></tr></table></td>'
                    for c, n, t in ((apple, '2', 'medium apples'), (bread, '4', 'slices of whole wheat bread'), (broc, '1&frac12;', 'cups of cooked broccoli')))
    r += [p(f'Hey {NAME}. A week in. This is the part nobody posts about: just doing it again today. Here&rsquo;s why the daily part matters.'),
          row(WHITE, '', '18px 0 0'), w(WHITE, TEAL), pic(title('t-m6-gap', 'The fiber gap', TEAL, WHITE, dot=LEMON), TEAL), pic(fibergap('d-gap-teal'), TEAL),
          fine('Sources: National Academies, Dietary Reference Intakes; USDA, What We Eat in America.', TEAL, CREAM, '0 44px 26px'),
          w(TEAL, CREAM), pic(title('t-m6-looks', '8g of fiber is about', CREAM, TEAL, dot=LEMON), CREAM),
          row(CREAM, f'<table width="100%" cellpadding="0" cellspacing="0"><tr>{foods}</tr></table>', '6px 24px 6px'),
          row(CREAM, f'<p style="margin:0;font-size:19px;font-weight:800;color:{NAVY}">Or one scoop of teel.</p>', '12px 30px 4px'),
          fine('Approximate, from USDA FoodData Central.', CREAM, TEXT, '4px 44px 24px'),
          w(CREAM, LEMON), pic(title('t-m6-daily', 'Daily beats bursts', LEMON, NAVY, dot=TEAL), LEMON),
          cards([('calendar', 'Every day counts', 'Fiber helps while you keep feeding it. Skipping days slows it down.'),
                 ('restart', 'Missed yesterday?', 'Just take it today. No doubling up.')], LEMON, WHITE),
          pic(calendar('d-cal-7', 7, LEMON), LEMON), row(LEMON, '', '0 0 16px')]
    return page('Did you take it today?', 'If yes, nice. If not, there&rsquo;s still time.', r + footer('ONE SCOOP &nbsp;&middot;&nbsp; ONCE A DAY', True))


def m8():
    r = month_top('WEEK TWO', 'm8', 'Week two.<br>Full scoop', 'If week one felt fine, it&rsquo;s time to move up.', 'step-stir.jpg', ('Week two', 'Full', 'scoop'),
                  'A glass of teel. being mixed next to a teel. pouch.')
    r += [p(f'Hey {NAME}. You got through the hardest week. A full scoop is 8g of fiber, about a fifth of what a man under 50 needs in a day.'),
          row(WHITE, '', '18px 0 0'), w(WHITE, LEMON), pic(title('t-m8-half', 'Half vs. full', LEMON, NAVY, dot=TEAL), LEMON), pic(scoops('d-scoops'), LEMON),
          w(LEMON, WHITE), pic(title('t-m8-ready', 'Ready to move up?', WHITE, TEAL)),
          qa([('Feeling fine?', 'Go to a full scoop in 14 oz of cold water.'), ('Still gassy?', 'Stay at half for a few more days. There&rsquo;s no rush.'),
              ('Gas comes back?', 'A day or two of it after you move up is normal.'), ('Thinking two scoops?', 'Don&rsquo;t. One a day is the plan.')], WHITE),
          w(WHITE, TEAL), pic(title('t-m8-full', "What's in a full scoop", TEAL, WHITE, dot=LEMON), TEAL), pic(ring('d-ring-teal', TEAL), TEAL),
          row(TEAL, '', '0 0 10px'), w(TEAL, WHITE), pic(calendar('d-cal-9', 9)), row(WHITE, '', '0 0 14px')]
    return page('Week two. Full scoop.', 'If week one felt fine, it&rsquo;s time to move up.', r + footer('ONE SCOOP &nbsp;&middot;&nbsp; ONCE A DAY', True))


def m10():
    r = month_top('WEEK TWO', 'm10', "Ten days in.<br>Let's recap", 'You&rsquo;ve got a streak going.', 'step-scoop.jpg', ('Day ten', 'Keep', 'it going'),
                  'A scoop of teel. pouring into a glass of water.')
    r += [p(f'Hey {NAME}. You made it through week one and moved up to a full scoop. Here&rsquo;s where you are.'),
          pic(calendar('d-cal-11', 11)), row(WHITE, '', '0 0 14px'),
          w(WHITE, TEAL), pic(title('t-m10-sofar', 'So far', TEAL, WHITE, dot=LEMON), TEAL),
          numbered([('Week one: done', 'Half a scoop, a little extra water.'), ('Now', 'A full scoop, same time every day.'),
                    ('Next', 'Weeks three and four, when regularity tends to show up.')], TEAL),
          w(TEAL, LEMON), pic(title('t-m10-keep', 'Keep the streak', LEMON, NAVY, dot=TEAL), LEMON),
          grid([('bag', 'Traveling?', 'Bring a few scoops in a bag.'), ('restart', 'Missed a day?', 'Start again today. It still counts.'),
                ('glass', 'Make it icy', 'It&rsquo;s best cold, over ice.'), ('mail', 'Questions?', 'Hit reply. We read every one.')], LEMON),
          row(LEMON, '', '0 0 14px')]
    return page("Ten days in. Let's recap.", 'You&rsquo;ve got a streak going.', r + footer('ONE SCOOP &nbsp;&middot;&nbsp; ONCE A DAY', True))


def review():
    r = [strip('A NOTE FROM THE FOUNDERS'), row(WHITE, img('logo-v2', True), '24px 0 6px'), pic(headline('h2-r16', 'A quick favor<br>from the 3 of us')),
         pic(hero('p2-r16', '../founders.jpg', '50% 30%', ('Leave a review', '$5', 'off'), 'Luka, Aubrey and Brennen, the founders of teel.')),
         p(f'Hey {NAME},', align='left', pad='20px 48px 4px'),
         p('You&rsquo;re about two weeks into teel. We started this because our own guts ran our lives, and we didn&rsquo;t have anyone to ask what actually works.', align='left', pad='8px 48px 4px'),
         p('That&rsquo;s why your review matters more than anything we could say. It&rsquo;s what the next guy reads before he gives it a shot.', align='left', pad='8px 48px 4px'),
         p('Leave an honest review, good or bad, and we&rsquo;ll give you $5 off your next order.', align='left', pad='8px 48px 6px', weight=700, color=NAVY),
         pic(ticket('d-ticket', '$5', 'off your next order', 'Leave a review. Good or bad, same $5.')),
         btn('Leave a review', SITE + 'review.html', pad='4px 40px 26px'),
         w(WHITE, LEMON), pic(title('t-r16-tell', 'What to tell us', LEMON, NAVY, dot=TEAL), LEMON),
         grid([('calendar', 'How long', 'How long you&rsquo;ve been taking it.'), ('check', 'What changed', 'Anything you&rsquo;ve noticed, or haven&rsquo;t.'),
               ('lemon', 'The taste', 'Love it, hate it, somewhere in between.'), ('clock', 'Your routine', 'When you take it and how.')], LEMON),
         row(LEMON, '', '0 0 14px'), w(LEMON, WHITE),
         p('Something not right? Just reply. It comes straight to the three of us.', align='left', pad='18px 48px 4px'),
         p('Luka, Aubrey and Brennen<br><span style="font-weight:500;font-size:15px">Founders, teel.</span>', align='left', pad='14px 48px 30px', weight=700, color=NAVY)]
    extra = ('The $5 is the same whether your review is good or bad. By sending a review you let teel. share it, with your first name and last initial, '
             'on our site and social posts.<br><br>')
    return page('A quick favor.', 'Tell us how it&rsquo;s going. $5 off your next order as thanks.', r + footer('ONE SCOOP &nbsp;&middot;&nbsp; ONCE A DAY', False, extra))


def m18():
    r = month_top('WEEK THREE', 'm18', "Week three.<br>Don't quit now", 'The work you can&rsquo;t see is happening.', 'step-enjoy.jpg', ('From us', 'Hang in', 'you got this'),
                  'A glass of teel. next to a teel. pouch.')
    r += [p(f'Hey {NAME}. The newness is gone and it might not feel like much. Meanwhile, every scoop is feeding the good bacteria in your gut. That takes weeks, not days.'),
          row(WHITE, '', '18px 0 0'), w(WHITE, TEAL), pic(title('t-m18-inside', "What's going on inside", TEAL, WHITE, dot=LEMON), TEAL),
          pic(flow('d-m18-flow', [('sprout', 'Prebiotic fiber', 'Acacia, guar gum and XOS.'), ('bacteria', 'Feeds good bacteria', 'They use it as food.'),
                                 ('calendar', 'Takes weeks', 'Not days. That&rsquo;s why it&rsquo;s a month.')]), TEAL),
          w(TEAL, WHITE), pic(title('t-m18-check', 'Quick self-check', WHITE, TEAL, dot=LEMON)),
          checklist(['Going around the same time most days?', 'No straining, no rushing?', 'Feel lighter after you go?']),
          pic(calendar('d-cal-19', 19)), row(WHITE, '', '0 0 10px'),
          w(WHITE, LEMON), cards([('restart', 'Missed a day?', 'Pick it back up tomorrow. No need to double up.'),
                                  ('mail', 'Not sure it&rsquo;s working?', 'Hit reply and tell us. We read every one.')], LEMON, WHITE, pad='18px 32px 14px')]
    return page("Week three. Don't quit now.", 'The work you can&rsquo;t see is happening.', r + footer('ONE SCOOP &nbsp;&middot;&nbsp; ONCE A DAY', True))


def m27():
    r = month_top('DAY 30 IS CLOSE', 'm27', 'One month in.<br>How do you feel?', 'Think back to day one.', 'step-stir.jpg', ('Day', '30', 'nice work'),
                  'A glass of teel. next to a teel. pouch.', ('Get your next pouch', PRE))
    r += [p(f'Hey {NAME}. Your first pouch is almost done. Here&rsquo;s what a month of teel. adds up to.'), row(WHITE, '', '18px 0 0'),
          w(WHITE, TEAL), pic(bigstat('d-240', '240g', 'of prebiotic fiber this month.<br>Thirty scoops, one a day.'), TEAL),
          w(TEAL, WHITE), pic(title('t-m27-vs', 'Day 1 vs. today', WHITE, TEAL, dot=LEMON)),
          checklist(['Going regularly', 'Easier trips', 'Feeling lighter', 'Same time most days'], WHITE, ['Day 1', 'Today']),
          w(WHITE, TEAL), pic(title('t-m27-feel', 'Where it goes from here', TEAL, WHITE, dot=LEMON), TEAL)] + feel(TEAL) + [
          w(TEAL, LEMON), pic(title('t-m27-next', "What's next", LEMON, NAVY, dot=TEAL), LEMON),
          cards([('restart', 'Keep it going', 'Your gut gets the benefit while you&rsquo;re feeding it. When the fiber stops, so does the help.'),
                 ('drop', 'Not feeling it?', 'Check your water and how many days you missed. Then hit reply.'),
                 ('x', 'Something still off?', 'teel. doesn&rsquo;t replace a doctor. Go get it checked.')], LEMON, WHITE),
          btn('Get your next pouch', PRE, LEMON, WHITE, '8px 40px 30px')]
    return page('One month in.', 'Think back to day one.', r + footer('25% OFF FOR LIFE IF YOU&rsquo;RE ON THE FOUNDERS LIST', True))


def r31():
    r = top('TIME TO RESTOCK', 'h2-r31', 'Almost out?<br>Stay on it')
    r += [sub('Your pouch runs out in a few days.'), btn('Get your next pouch', PRE), pic(gauge('d-gauge')),
          p(f'Hey {NAME}. The help lasts while you keep feeding your gut. When the fiber stops, so does the help. Don&rsquo;t lose the month you just put in.'),
          row(WHITE, '', '18px 0 0'), w(WHITE, LEMON), pic(title('t-r31-cost', 'What it costs', LEMON, NAVY, dot=TEAL), LEMON),
          stat_cards([('$45.99', 'a pouch'), ('$1.53', 'a scoop'), ('25%', 'off for life if<br>you&rsquo;re a founder')], LEMON),
          fine('Founders: order with the same email you preordered with to get your 25% off.', LEMON, NAVY, '6px 44px 4px'),
          btn('Restock now', PRE, LEMON, WHITE, '16px 40px 26px'), w(LEMON, TEAL), pic(title('t-r31-gap', 'No days off', TEAL, WHITE, dot=LEMON), TEAL),
          pic(flow('d-r31-flow', [('tag', 'Order today', 'Takes a minute.'), ('truck', 'It ships', 'Shipping takes 4 to 5 days.'), ('check', 'No gap', 'You never miss a scoop.')]), TEAL),
          row(TEAL, '', '0 0 10px')]
    return page('Almost out? Stay on it.', 'Your pouch runs out in a few days.', r + footer('ONE SCOOP &nbsp;&middot;&nbsp; ONCE A DAY'))


def r38():
    r = month_top("DON'T LOSE THE HABIT", 'r38', 'Ran out?<br>Pick it back up', 'You already did the hard part.', 'step-scoop.jpg', ('Back', 'On it', 'one scoop'),
                  'A scoop of teel. pouring into a glass of water.', ('Get a pouch', PRE))
    r += [p(f'Hey {NAME}. A month of teel. is a real habit. If you ran out, the best time to restart is this week, before the routine fades.'),
          row(WHITE, '', '18px 0 0'), w(WHITE, TEAL), pic(title('t-r38-plan', 'Your restart plan', TEAL, WHITE, dot=LEMON), TEAL),
          numbered([('Days 1 to 3', 'Half a scoop. Let your gut catch back up.'), ('Days 4 to 7', 'Full scoop, once you feel fine.'),
                    ('After that', 'Same time every day. You know the drill.')], TEAL),
          w(TEAL, CREAM), pic(title('t-r38-why', 'Why it&rsquo;s worth it', CREAM, TEAL, dot=LEMON), CREAM), pic(fibergap('d-gap-cream', CREAM), CREAM),
          fine('Sources: National Academies, Dietary Reference Intakes; USDA, What We Eat in America.', CREAM, TEXT, '0 44px 10px'),
          btn('Pick it back up', PRE, CREAM)]
    return page('Ran out? Pick it back up.', 'You already did the hard part.', r + footer('ONE SCOOP &nbsp;&middot;&nbsp; ONCE A DAY'))


def r50():
    r = top('ONE LAST THING', 'h2-r50', 'Not for you?<br>Tell us why')
    r += [sub('Hit reply. We read every one.'),
          p(f'Hey {NAME}. This is the last time we&rsquo;ll ask about your next pouch. If teel. wasn&rsquo;t for you, we want to know what went wrong. Tap one:', pad='16px 44px 6px'),
          quickreplies([('The taste', LEMON), ('Too sweet', WHITE), ('Didn&rsquo;t notice a difference', WHITE), ('The price', LEMON), ('Too much gas', LEMON), ('Something else', WHITE)]),
          pic(hero('p2-r50', 'step-stir.jpg', POS, ('We', 'Read', 'every reply'), 'A glass of teel. next to a teel. pouch.')),
          p('Every answer goes to the three of us, and it shapes what we make next.'), row(WHITE, '', '10px 0 0'),
          w(WHITE, LEMON), pic(title('t-r50-back', 'Changed your mind?', LEMON, NAVY), LEMON),
          p('Your founders price is still here if you want it.', LEMON, '0 44px 0', 16, 600, NAVY), btn('Get a pouch', PRE, LEMON, WHITE)]
    return page('Not for you? Tell us why.', 'Hit reply. We read every one.', r + footer('ONE SCOOP &nbsp;&middot;&nbsp; ONCE A DAY'))


EMAILS = [('welcome', welcome), ('launch', launch), ('share', share)] + [(f'buddy-{n}', (lambda n=n: buddy(n))) for n in (1, 4, 5, 14, 15)] + [
    ('day-1', m0), ('day-3', m2), ('day-5', m4), ('day-7', m6), ('day-9', m8), ('day-11', m10), ('day-17-review', review), ('day-19', m18),
    ('day-28', m27), ('day-32', r31), ('day-39', r38), ('day-51', r50)]

if __name__ == '__main__':
    setup()
    for _, f in EMAILS: f()          # pass 1: register every picture
    if '--no-art' not in sys.argv:
        render_all()
    else:
        for i in ART:
            for e in ('png', 'jpg'):
                fp = os.path.join(ART_DIR, f'{i}.{e}')
                if os.path.exists(fp):
                    im = Image.open(fp); SIZES[i] = (im.size[0] // 2, im.size[1] // 2); FILES[i] = f'{i}.{e}'
    os.makedirs(OUT, exist_ok=True)
    for key, f in EMAILS:            # pass 2: write the emails with real sizes
        open(os.path.join(OUT, key + '.html'), 'w', encoding='utf-8').write(f().replace('@@U@@', LIVE))
    print(len(ART), 'pictures,', len(EMAILS), 'emails')
