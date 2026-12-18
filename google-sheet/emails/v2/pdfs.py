"""Makes docs/teel-every-email.pdf (every email as the customer sees it) and docs/teel-email-journey.pdf
(one row per email: when, subject, what's in it, status) from the built emails in out/."""
import os, re, html as H, subprocess, tempfile
from preview import filled, ROOT, CHROME

HERE = os.path.dirname(os.path.abspath(__file__))
DOCS = os.path.join(ROOT, 'docs')
V2 = 'file://' + os.path.join(ROOT, 'assets', 'email', 'v2') + '/'

# key, stage, when, subject, status, status note
J = [
    ('welcome', 'Signs up for the wait list', 'Right away', "You're in.", 'live', 'Live in Shopify with the new design.'),
    ('launch', 'Signs up for the wait list', 'One time, only when you OK it', 'Batch #1 is open.', 'hold', 'Saved in Shopify as a draft campaign. Not sent. Needs your OK.'),
    ('share', 'Preorders', '1 hour after the preorder', "You're in. Now bring a buddy.", 'built', 'Loaded in Flow "teel. Preorder placed". Off.'),
    ('buddy-1', 'Buddy milestones', 'When buddy #1 preorders', "That's one buddy. You're entered.", 'built', 'Loaded in Flow "teel. Buddy milestones". Off.'),
    ('buddy-4', 'Buddy milestones', 'When buddy #4 preorders', 'One buddy away from a free pouch.', 'built', 'Loaded in Flow "teel. Buddy milestones". Off.'),
    ('buddy-5', 'Buddy milestones', 'When buddy #5 preorders', 'Free pouch. You earned it.', 'built', 'Loaded in Flow "teel. Buddy milestones". Off.'),
    ('buddy-14', 'Buddy milestones', 'When buddy #14 preorders', 'One. More. Buddy.', 'built', 'Loaded in Flow "teel. Buddy milestones". Off.'),
    ('buddy-15', 'Buddy milestones', 'When buddy #15 preorders', 'Welcome, Founding Member.', 'built', 'Loaded in Flow "teel. Buddy milestones". Off.'),
    ('day-1', 'First month (after delivery)', 'Delivery day', "It's here. Start with half.", 'off', 'Loaded in Flow "First month + reorder v2". Off until Batch #1 ships.'),
    ('day-3', 'First month (after delivery)', 'Day 3', 'Find your teel. time.', 'off', 'Loaded in Flow "First month + reorder v2". Off until Batch #1 ships.'),
    ('day-5', 'First month (after delivery)', 'Day 5', "A little gassy? That's normal.", 'off', 'Loaded in Flow "First month + reorder v2". Off until Batch #1 ships.'),
    ('day-7', 'First month (after delivery)', 'Day 7', 'Did you take it today?', 'off', 'Loaded in Flow "First month + reorder v2". Off until Batch #1 ships.'),
    ('day-9', 'First month (after delivery)', 'Day 9', 'Week two. Full scoop.', 'off', 'Loaded in Flow "First month + reorder v2". Off until Batch #1 ships.'),
    ('day-11', 'First month (after delivery)', 'Day 11', "Ten days in. Let's recap.", 'off', 'Loaded in Flow "First month + reorder v2". Off until Batch #1 ships.'),
    ('day-17-review', 'First month (after delivery)', 'Day 17', 'A quick favor from the 3 of us.', 'off', 'Loaded in Flow, off. $5 code THANKYOU5 is live; review page waits on the script update.'),
    ('day-19', 'First month (after delivery)', 'Day 19', "Week three. Don't quit now.", 'off', 'Loaded in Flow "First month + reorder v2". Off until Batch #1 ships.'),
    ('day-28', 'First month (after delivery)', 'Day 28', 'One month in. How do you feel?', 'off', 'Loaded in Flow "First month + reorder v2". Off until Batch #1 ships.'),
    ('day-32', 'Reorder', 'Day 32', 'Almost out? Stay on it.', 'off', 'Loaded in Flow "First month + reorder v2". Off until Batch #1 ships.'),
    ('day-39', 'Reorder', 'Day 39', 'Ran out? Pick it back up.', 'off', 'Loaded in Flow "First month + reorder v2". Off until Batch #1 ships.'),
    ('day-51', 'Reorder', 'Day 51', 'Not for you? Tell us why.', 'off', 'Loaded in Flow "First month + reorder v2". Off until Batch #1 ships.'),
]
SHOPIFY = [
    ('Preorders', 'Right away', 'You\'re in for Batch #1. (order confirmation)', 'live', 'Live. Shopify receipt plus our ship date, 25% for life and buddy link.'),
    ('Shipping (February 2027)', 'Label bought', 'Shipping confirmation', 'built', 'teel. block written. Paste in before Batch #1 ships.'),
    ('Shipping (February 2027)', 'Out for delivery', 'Out for delivery', 'built', 'teel. block written. Paste in before Batch #1 ships.'),
    ('Shipping (February 2027)', 'Delivered', 'Delivered', 'built', 'teel. block written. Paste in before Batch #1 ships.'),
]
LAB = {'live': 'Live', 'built': 'Loaded, off', 'off': 'Loaded, off', 'hold': 'Draft, needs OK'}
FONTS = '<link href="https://fonts.googleapis.com/css2?family=Montserrat:wght@500;600;700;800&family=Young+Serif&display=swap" rel="stylesheet">'


def sections(key):
    s = open(os.path.join(HERE, 'out', key + '.html'), encoding='utf-8').read()
    alts = re.findall(r'<img src="[^"]*/(t-[^"/]+)\.png"[^>]*alt="([^"]*)"', s)
    return [H.unescape(a).strip() for _, a in alts]


def pdf(html_path, pdf_path):
    subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--allow-file-access-from-files', '--no-pdf-header-footer',
                    f'--user-data-dir={tempfile.mkdtemp()}', '--virtual-time-budget=20000', f'--print-to-pdf={pdf_path}', 'file://' + html_path],
                   capture_output=True)


def every():
    out = ''
    for n, (key, stage, when, subj, st, note) in enumerate(J, 1):
        body = re.search(r'<body[^>]*>(.*)</body>', filled(key), re.S).group(1)
        out += (f'<section><header><span class="n">{n}</span><div><p class="g">{stage} &middot; {when}</p><h2>{H.escape(subj)}</h2>'
                f'<p class="s">{LAB[st]}: {note}</p></div></header><div class="mail">{body}</div></section>')
    page = (f'<!DOCTYPE html><html><head><meta charset="utf-8">{FONTS}<style>@page{{size:7in 13in;margin:.3in}}'
            'body{margin:0;font-family:Montserrat,sans-serif;color:#173A4C;-webkit-print-color-adjust:exact;print-color-adjust:exact}'
            'section{break-before:page;width:600px;margin:0 auto}section:first-of-type{break-before:auto}'
            'header{display:flex;gap:12px;align-items:flex-start;margin:0 0 10px}'
            '.n{flex:0 0 30px;height:30px;border-radius:50%;background:#F2D43D;display:grid;place-items:center;font-weight:800;font-size:13px}'
            '.g{margin:0;font-size:10px;font-weight:700;text-transform:uppercase;letter-spacing:.05em;color:#6b5f3e}'
            'h2{margin:2px 0;font:400 17px/1.2 "Young Serif",serif}.s{margin:0;font-size:10px;font-weight:700;color:#1F6384}'
            '.mail{border:1px solid #E5D9BD;border-radius:8px;overflow:hidden}</style></head><body>'
            '<div style="width:600px;margin:0 auto 14px;background:#1F6384;color:#F3EBD3;border-radius:10px;padding:18px 20px">'
            '<div style="font:400 24px \'Young Serif\',serif;color:#fff">Every teel. email, in order<span style="color:#F2D43D">.</span></div>'
            f'<div style="font-size:12px;margin-top:4px">{len(J)} marketing emails, shown with the name Mike and a sample buddy link. Nothing here has been sent.</div></div>'
            + out + '</body></html>')
    p = os.path.join(tempfile.mkdtemp(), 'every.html'); open(p, 'w', encoding='utf-8').write(page)
    pdf(p, os.path.join(DOCS, 'teel-every-email.pdf'))


def journey():
    groups, order = {}, []
    for key, stage, when, subj, st, note in J:
        if stage not in groups: groups[stage] = []; order.append(stage)
        groups[stage].append((when, subj, st, note, f'{V2}h2-{key.replace("day-17-review", "r16").replace("day-", "m").replace("buddy-", "b")}.png', sections(key)))
    for stage, when, subj, st, note in SHOPIFY:
        if stage not in groups: groups[stage] = []; order.append(stage)
        groups[stage].append((when, subj, st, note, None, []))
    order = ['Signs up for the wait list', 'Preorders', 'Buddy milestones', 'Shipping (February 2027)', 'First month (after delivery)', 'Reorder']
    cards, n = '', 0
    for k, stage in enumerate(order, 1):
        cards += f'<section><h2><span>{k}</span>{stage}</h2>'
        for when, subj, st, note, im, secs in groups[stage]:
            n += 1
            pic = f'<img src="{im}">' if im else '<div class="noimg">Shopify notification</div>'
            sec = ('<p class="wh">' + ' &middot; '.join(H.escape(x) for x in secs) + '</p>') if secs else ''
            cards += (f'<div class="row"><div class="when"><b>{when}</b><i class="st {st}">{LAB[st]}</i></div><div class="pic">{pic}</div>'
                      f'<div class="txt"><p class="sj">{H.escape(subj)}</p>{sec}<p class="nt">{note}</p></div></div>')
        cards += '</section>'
    live = sum(1 for g in groups.values() for r in g if r[2] == 'live')
    ready = sum(1 for g in groups.values() for r in g if r[2] in ('built', 'off'))
    hold = sum(1 for g in groups.values() for r in g if r[2] == 'hold')
    page = (f'<!DOCTYPE html><html><head><meta charset="utf-8">{FONTS}<style>@page{{size:Letter;margin:.5in .5in .55in}}'
            '*{box-sizing:border-box}body{margin:0;font:400 10.5px/1.45 Montserrat,sans-serif;color:#36464F;-webkit-print-color-adjust:exact;print-color-adjust:exact}'
            '.cover{background:#1F6384;color:#F3EBD3;border-radius:14px;padding:26px 28px;margin-bottom:18px}'
            '.cover h1{font:400 34px/1.1 "Young Serif",serif;margin:0 0 6px;color:#fff}.cover h1 i{color:#F2D43D;font-style:normal}.cover p{margin:0;font-size:12px}'
            '.sum{display:flex;gap:10px;margin:16px 0 0}.sum div{flex:1;background:#173A4C;border-radius:10px;padding:10px 12px}'
            '.sum b{display:block;font:400 22px/1 "Young Serif",serif;color:#F2D43D}.sum span{font-size:10px}'
            'h2{font:400 17px/1.2 "Young Serif",serif;color:#1F6384;margin:18px 0 8px;display:flex;align-items:center;gap:8px;break-after:avoid}'
            'h2 span{display:inline-grid;place-items:center;width:22px;height:22px;border-radius:50%;background:#F2D43D;color:#173A4C;font:800 11px Montserrat}'
            '.row{display:grid;grid-template-columns:100px 170px 1fr;gap:12px;align-items:start;background:#FBF6EA;border:1px solid #E5D9BD;border-radius:10px;padding:10px 12px;margin-bottom:7px;break-inside:avoid}'
            '.when b{display:block;font-weight:800;color:#173A4C;font-size:11px}'
            '.st{display:inline-block;white-space:nowrap;margin-top:6px;font-style:normal;font-weight:700;font-size:8.5px;letter-spacing:.04em;text-transform:uppercase;padding:3px 7px;border-radius:99px}'
            '.st.live{background:#1F6384;color:#fff}.st.built{background:#F2D43D;color:#173A4C}.st.off{background:#E5D9BD;color:#173A4C}.st.hold{background:#173A4C;color:#F2D43D}'
            '.pic img{width:100%;display:block;border-radius:6px;background:#fff}'
            '.noimg{height:44px;border:1px dashed #C9B995;border-radius:6px;display:grid;place-items:center;font-size:9px;color:#8a8a7a}'
            '.txt p{margin:0}.sj{font:400 13.5px/1.25 "Young Serif",serif;color:#173A4C;margin:0 0 4px!important}'
            '.wh{font-size:9.5px;color:#36464F}.nt{margin-top:5px!important;font-weight:700;color:#1F6384;font-size:9.5px}'
            '.foot{margin-top:16px;border-top:1px solid #E5D9BD;padding-top:10px;font-size:9.5px}.foot h3{font:400 13px "Young Serif",serif;color:#1F6384;margin:0 0 6px}'
            '</style></head><body><div class="cover"><h1>Every email a teel. customer gets<i>.</i></h1>'
            '<p>From wait list signup to his second pouch, in order. Status as of December 18, 2026. Under each subject: the sections in that email.</p>'
            f'<div class="sum"><div><b>{n}</b><span>emails in the journey</span></div><div><b>{live}</b><span>live now</span></div>'
            f'<div><b>{ready}</b><span>loaded in Shopify, turned off</span></div><div><b>{hold}</b><span>waiting on your OK</span></div></div></div>{cards}'
            '<div class="foot"><h3>Rules every email follows</h3><ul>'
            '<li>Only the Scoop, Stir and Enjoy photos from the site, plus the founders photo in founder-signed emails. No AI images.</li>'
            '<li>Facts and numbers come from the site and label: 8g fiber, 4g cane sugar, $25.99, $0.87 a scoop, the 38g vs. ~18g fiber gap (National Academies; USDA).</li>'
            '<li>No claims that teel. treats or cures anything. Regularity and feeding good bacteria only. FDA line in every footer.</li>'
            '<li>No reviews or customer counts until real ones exist.</li></ul></div></body></html>')
    p = os.path.join(tempfile.mkdtemp(), 'journey.html'); open(p, 'w', encoding='utf-8').write(page)
    pdf(p, os.path.join(DOCS, 'teel-email-journey.pdf'))


if __name__ == '__main__':
    every(); journey(); print('ok')
