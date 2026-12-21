"""Solve font sizes: render text at 100px, report the size (px) whose ink width equals a measured target, and the cap height that gives.
Used by hand when a template's font changes. ROWS: (name, family, weight, letter-spacing em, text, target width in 1080 space, live ink height or 0)"""
import subprocess, pathlib, html, sys, json, numpy as np
from PIL import Image
R=pathlib.Path(__file__).resolve().parent.parent
def solve(rows):
    q=R/'out/font-match/_ink.html'; q.parent.mkdir(parents=True,exist_ok=True)
    L=''.join(f'<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family={f.replace(" ","+")}:{("ital,wght@1,%d"%w) if it else "wght@%d"%w}&display=block">' if (w!=400 or it) else f'<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family={f.replace(" ","+")}&display=block">' for f,w,it in {(r[1],r[2],len(r)>7) for r in rows})
    b=''.join(f'<div style="height:200px;font:{"italic " if len(r)>7 else ""}{r[2]} 100px/200px \'{r[1]}\',monospace;letter-spacing:{r[3]}em;white-space:nowrap">{html.escape(r[4])}</div>' for r in rows)
    q.write_text(f'<!doctype html><meta charset=utf-8><meta name="canvas" content="4200x{200*len(rows)}">{L}<style>*{{margin:0}}body{{background:#fff;padding-left:10px}}</style>{b}')
    print(subprocess.run(['node',str(R/'render/shoot.mjs'),str(q)],capture_output=True,text=True).stdout.split('fonts:')[-1].strip())
    a=np.asarray(Image.open(q.with_suffix('.png')).convert('L'))<128
    for i,r in enumerate(rows):
        m=a[200*i:200*i+200]; x=np.where(m.any(0))[0]; y=np.where(m.any(1))[0]; w=x[-1]-x[0]+1; s=r[5]/w*100
        print(f'{r[0]:16} {r[1]} {r[2]} ls{r[3]}: size {s:.1f}px  ink height {(y[-1]-y[0]+1)*s/100:.0f} (live {r[6] or "?"})')
if __name__=='__main__': solve(json.load(open(sys.argv[1])))
