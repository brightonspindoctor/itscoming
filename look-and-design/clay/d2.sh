sh mk.sh; sc=$1; shift
for s in "$@"; do timeout 100 /tmp/bv/bin/python clay13.py $s $sc 8 ev/d_$s.png -.1 2>&1 | grep -E "Error|line [0-9]+" ; done
/usr/bin/python3 - "$@" <<'P'
import sys
from PIL import Image
n=sys.argv[1:]; c=4; r=-(-len(n)//c); S=Image.new('RGB',(400*c,260*r))
for i,k in enumerate(n):
    try: a=Image.open(f'ev/d_{k}.png').convert('RGB'); a.thumbnail((400,260)); S.paste(a,(400*(i%c),260*(i//c)))
    except Exception as e: print(k,e)
S.save('ev/sheet.jpg',quality=90)
P
