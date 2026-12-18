"""Shrinks out/*.html into out-min/*.liquid for pasting into Shopify: repeated style strings become Liquid variables."""
import os, re, collections
HERE = os.path.dirname(os.path.abspath(__file__))
SUBS = [
    ('U', 'https://drinkteel.com/assets/email/v2/'),
    ('F', "font-family:Montserrat,'Helvetica Neue',Helvetica,Arial,sans-serif;"),
    ('I', 'display:block;width:100%;max-width:600px;height:auto;border:0;margin:0 auto'),
]
os.makedirs(os.path.join(HERE, 'out-min'), exist_ok=True)
for f in sorted(os.listdir(os.path.join(HERE, 'out'))):
    s = open(os.path.join(HERE, 'out', f), encoding='utf-8').read()
    n0 = len(s)
    head = ''
    for k, v in SUBS:
        if s.count(v) > 1:
            s = s.replace(v, '{{' + k + '}}')
            q = "'" if '"' in v else '"'
            head += '{% assign ' + k + ' = ' + q + v + q + ' %}'
    # put the assigns right after <body ...>
    m = re.search(r'<body[^>]*>', s)
    s = s[:m.end()] + head + s[m.end():]
    open(os.path.join(HERE, 'out-min', f.replace('.html', '.liquid')), 'w', encoding='utf-8').write(s)
    print(f, n0, '->', len(s))
