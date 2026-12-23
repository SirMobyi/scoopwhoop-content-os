#!/usr/bin/env python3
"""Draw the stand-in footage for the test reels: one or two faceless players on a sofa. No real person, nothing to license.
usage: .venv/bin/python render/make_stage.py   ->  assets/placeholders/video/stage_solo.mp4, stage_duo.mp4 (100 s loops, silent track)
Heads sit where the test recipes zoom: solo at (540, 700) with a card on the forehead, duo at (400, 640) and (680, 640)."""
import math, pathlib, subprocess
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFilter
R = pathlib.Path(__file__).resolve().parent.parent; OUT = R / "assets/placeholders/video"; OUT.mkdir(parents=True, exist_ok=True)
W, H, FPS, N = 1080, 1920, 25, 100
WALL, FLOOR, SOFA, SEAT, SKIN, SKIN2 = "#1b2440", "#10162a", "#2f56b0", "#264891", "#c9ccd8", "#a9adbd"

def backdrop():
    im = Image.new("RGB", (W, H), WALL); d = ImageDraw.Draw(im)
    glow = Image.new("L", (W, H), 0); ImageDraw.Draw(glow).ellipse([90, 150, 990, 1150], fill=95)
    im.paste(Image.new("RGB", (W, H), "#4a5c96"), (0, 0), glow.filter(ImageFilter.GaussianBlur(170)))
    d.rectangle([0, 1560, W, H], fill=FLOOR)
    d.rounded_rectangle([70, 860, 1010, 1500], 90, fill=SOFA); d.rounded_rectangle([110, 1240, 970, 1600], 60, fill=SEAT)
    d.rounded_rectangle([20, 1080, 190, 1640], 80, fill=SOFA); d.rounded_rectangle([890, 1080, 1060, 1640], 80, fill=SOFA)
    return im

def person(im, x, y, r, top, dy, lean, card=False):
    d = ImageDraw.Draw(im); hx, hy = x + lean, y + dy
    d.rounded_rectangle([x - r * .85, y + r * 5.6, x - r * .08, y + r * 9], r * .35, fill="#39415f"); d.rounded_rectangle([x + r * .08, y + r * 5.6, x + r * .85, y + r * 9], r * .35, fill="#39415f")   # legs
    d.rounded_rectangle([x - r * 1.45, y + r * 1.5 + dy / 2, x + r * 1.45, y + r * 6], r * .8, fill=top)                      # body
    d.rounded_rectangle([hx - r * .35, hy + r * .7, hx + r * .35, hy + r * 1.8], r * .3, fill=SKIN2)                          # neck
    d.ellipse([hx - r * .85, hy - r * 1.05, hx + r * .85, hy + r * 1.1], fill=SKIN)                                         # face, left blank
    d.pieslice([hx - r * .9, hy - r * 1.2, hx + r * .9, hy + r * .55], 180, 360, fill="#2a2f45")                              # hair
    d.ellipse([x - r * .95, y + r * 5.1, x - r * .35, y + r * 5.7], fill=SKIN); d.ellipse([x + r * .35, y + r * 5.1, x + r * .95, y + r * 5.7], fill=SKIN)   # hands
    if card:
        d.rounded_rectangle([hx - r * .62, hy - r * 2.05, hx + r * .62, hy - r * .55], 14, fill="#f4f4f4"); d.rounded_rectangle([hx - r * .5, hy - r * 1.93, hx + r * .5, hy - r * .67], 8, fill="#8b93ad")
        d.ellipse([hx - r * .2, hy - r * 1.72, hx + r * .2, hy - r * 1.32], fill="#f4f4f4"); d.pieslice([hx - r * .38, hy - r * 1.22, hx + r * .38, hy - r * .1], 180, 360, fill="#f4f4f4")

def clip(name, people):
    base = backdrop(); dst = OUT / f"{name}.mp4"
    def frame(i):
        im = base.copy(); a = 2 * math.pi * i / N
        for k, p in enumerate(people): person(im, *p[:4], 7 * math.sin(a * 2 + k * 2.1), 9 * math.sin(a + k * 1.7), *p[4:])
        return im.tobytes()
    loop = OUT / f"{name}.loop.mp4"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", str(loop)], stdin=subprocess.PIPE)
    for i in range(N): p.stdin.write(frame(i))
    p.stdin.close(); p.wait()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-stream_loop", "24", "-i", str(loop), "-f", "lavfi", "-t", "100", "-i", "anullsrc=r=48000:cl=stereo", "-c:v", "copy", "-c:a", "aac", "-b:a", "32k", "-t", "100", str(dst)], check=True); loop.unlink()
    print(dst.relative_to(R))
with ThreadPoolExecutor(2) as ex:
    list(ex.map(lambda a: clip(*a), [("stage_solo", [(540, 700, 135, "#5b3fa0", True)]), ("stage_duo", [(400, 640, 100, "#5b3fa0"), (680, 640, 100, "#b0522f")])]))
