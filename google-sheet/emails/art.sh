#!/bin/zsh
# Redraws assets/email/*.png from art.html (needs Google Chrome and Python with Pillow).
cd "$(dirname "$0")"; out=../../assets/email; tmp=$(mktemp -d)
python3 - <<'PY' > $tmp/list
import re
for n,w,h in re.findall(r'id="([\w-]+)" data-w="(\d+)" data-h="(\d+)"',open('art.html').read()): print(n,w,h)
PY
while read n w h; do
  "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --disable-gpu --allow-file-access-from-files --user-data-dir=$tmp/p --hide-scrollbars \
    --force-device-scale-factor=2 --window-size=$(( w > 500 ? w : 500 )),$(( h > 300 ? h : 300 )) --virtual-time-budget=5000 --screenshot=$tmp/$n.png "file://$PWD/art.html?n=$n" >/dev/null 2>&1
  python3 - $tmp/$n.png $out $n $w $h <<'PY'
import sys; from PIL import Image
f,o,n,w,h=sys.argv[1:]; im=Image.open(f).convert('RGB').crop((0,0,int(w)*2,int(h)*2))
im.save(f'{o}/{n}.jpg',quality=84,optimize=True) if n.startswith('p-') else im.quantize(64).save(f'{o}/{n}.png',optimize=True)
PY
done < $tmp/list
rm -rf $tmp
