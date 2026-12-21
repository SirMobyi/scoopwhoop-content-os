#!/usr/bin/env python3
"""Measure the top block of a news-label render (1080x1920) and compare it with formats/news-label/spec.yaml.

usage: .venv/bin/python qa/label_check.py <slide.png>
Finds the yellow label box and the white text lines under it by colour. Prints what it measured and any check that fails.
It does not look at the clip area, the wording or the fonts.
"""
import json, pathlib, sys, numpy as np, yaml
from PIL import Image
ROOT = pathlib.Path(__file__).resolve().parent.parent
def bands(row, thr, minlen=3):
    out, s = [], None
    for y, v in enumerate(row):
        if v > thr and s is None: s = y
        elif v <= thr and s is not None:
            if y - s >= minlen: out.append([s, y - 1])
            s = None
    return out
def main():
    im = Image.open(sys.argv[1]).convert("RGB"); a = np.asarray(im).astype(int); r, g, b = a[..., 0], a[..., 1], a[..., 2]
    c = yaml.safe_load((ROOT / "formats/news-label/spec.yaml").read_text())["checks"]["label"]; fails = []
    if list(im.size) != c["canvas"]: fails.append(f"canvas {im.size}")
    yel = (r > 200) & (g > 190) & (b < 130); ys = np.where(yel.sum(1) > 200)[0]
    if not len(ys): print(json.dumps({"failures": ["no yellow label found"]})); sys.exit(1)
    xs = np.where(yel[ys[0]:ys[-1] + 1].sum(0) > 5)[0]; box = {"x": [int(xs[0]), int(xs[-1])], "y": [int(ys[0]), int(ys[-1])]}
    wh = (r > 235) & (g > 235) & (b > 235); wh[:box["y"][1] + 5] = False; wh[box["y"][1] + 420:] = False
    lines = [l for l in bands(wh.sum(1), 3) if l[1] - l[0] >= 20]; tops = [l[0] for l in lines]
    left = int(np.where(wh.sum(0) > 2)[0][0]) if lines else None
    pitch = round(float(np.mean(np.diff(tops))), 1) if len(tops) > 1 else None
    m = {"box": box, "box_height": box["y"][1] - box["y"][0] + 1, "text_lines": len(lines), "text_left": left, "line_pitch": pitch,
         "gap_box_to_text": tops[0] - box["y"][1] if tops else None}
    for k in ("box_height", "text_lines", "text_left", "line_pitch", "gap_box_to_text"):
        lo, hi = c[k]
        if m[k] is None or not lo <= m[k] <= hi: fails.append(f"{k} {m[k]} outside {c[k]}")
    if not c["box_left"][0] <= box["x"][0] <= c["box_left"][1]: fails.append(f"box_left {box['x'][0]} outside {c['box_left']}")
    if box["x"][1] > c["box_right_max"]: fails.append(f"box right edge {box['x'][1]} past {c['box_right_max']}")
    print(json.dumps({"slide": sys.argv[1], "measured": m, "failures": fails})); sys.exit(1 if fails else 0)
if __name__ == "__main__": main()
