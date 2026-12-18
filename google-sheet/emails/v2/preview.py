"""Fills each built email with sample data (first name Mike, a sample buddy link) and saves
a screenshot of each to the scratch folder given, plus a print-ready HTML of all of them.

python3 preview.py OUTDIR [key ...]
"""
import os, re, sys, subprocess, tempfile
from liquid import Environment
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
LOCAL = 'file://' + os.path.join(ROOT, 'assets', 'email', 'v2') + '/'
env = Environment()
CTX = dict(customer={'first_name': 'Mike', 'email': 'mike@example.com', 'tags': ['wait-list', 'ref-K7M2QX']},
           unsubscribe_url='#', open_tracking_block='')


def filled(key):
    s = open(os.path.join(HERE, 'out', key + '.html'), encoding='utf-8').read()
    return env.from_string(s).render(**CTX).replace('https://drinkteel.com/assets/email/v2/', LOCAL)


def shot(key, outdir):
    tmp = tempfile.mkdtemp()
    page = os.path.join(tmp, key + '.html')
    open(page, 'w', encoding='utf-8').write(filled(key))
    png = os.path.join(tmp, key + '.png')
    subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--allow-file-access-from-files',
                    f'--user-data-dir={tmp}/p', '--force-device-scale-factor=1', '--window-size=600,9000',
                    '--virtual-time-budget=8000', f'--screenshot={png}', 'file://' + page], capture_output=True)
    im = Image.open(png).convert('RGB')
    px = im.load(); W, Hh = im.size
    bottom = Hh - 1
    while bottom > 0 and all(px[x, bottom] == px[0, bottom] for x in range(0, W, 7)) and px[0, bottom] == (243, 235, 211):
        bottom -= 1
    im = im.crop((0, 0, W, bottom + 1))
    im.save(os.path.join(outdir, key + '.png'))
    return im.size


if __name__ == '__main__':
    outdir = sys.argv[1]
    os.makedirs(outdir, exist_ok=True)
    keys = sys.argv[2:] or [f[:-5] for f in sorted(os.listdir(os.path.join(HERE, 'out')))]
    for k in keys:
        print(k, shot(k, outdir))
