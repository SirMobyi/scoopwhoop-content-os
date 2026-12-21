#!/usr/bin/env python3
"""Every frame of a test reel must carry the SW logo (catches one-frame graphic dropouts). usage: reel_check.py name [...]"""
import json, subprocess, sys
import numpy as np
# core (faint logo) and the disc-logo series reels are checked by eye
BOX = {"guess-who": (64, 62, 150, 118), "bidding-war": (58, 98, 124, 96), "bw-chakna-test": (58, 98, 124, 96), "guess-the": (72, 88, 134, 104), "leave-the-room": (56, 70, 130, 100), "news-label": (60, 80, 98, 76), "core-slide": (50, 44, 102, 80), "news-label-over": (60, 56, 98, 76), "original-opinion": (56, 106, 124, 94)}
bad = 0
for n in sys.argv[1:]:
    x, y, w, h = BOX[n]
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", f"out/reels/{n}.mp4", "-vf", f"format=yuv444p,crop={w}:{h}:{x}:{y}:exact=1,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
    a = np.frombuffer(r, np.uint8).reshape(-1, h, w); v = (a > 170).mean((1, 2)); miss = np.where(v < .2)[0]
    print(n, len(a), "frames, logo missing in", len(miss), list(np.round(miss[:6] / 25, 2))); bad += len(miss) > 0
sys.exit(bad > 0)
