#!/usr/bin/env python3
"""Contact sheet. usage: sheet.py out.jpg row_height name [name ...]   (names are folders in out/)"""
import sys, glob
from PIL import Image
h=int(sys.argv[2]); rows=[[Image.open(p).convert('RGB') for p in sorted(glob.glob(f'out/{n}/slide*.png'))] for n in sys.argv[3:]]
rows=[[i.resize((int(i.width*h/i.height),h)) for i in r] for r in rows]
S=Image.new('RGB',(max(sum(i.width+8 for i in r) for r in rows),len(rows)*(h+8)),'#333')
for k,r in enumerate(rows):
    x=0
    for i in r: S.paste(i,(x,k*(h+8))); x+=i.width+8
S.save(sys.argv[1],quality=90)
