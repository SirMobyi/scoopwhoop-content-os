#!/usr/bin/env python3
"""S-Log3 / S-Gamut3.Cine -> Rec.709 with the Bidding War look. usage: make_lut.py <out.cube> [exposure_stops] [saturation]
Curve and matrix are Sony's published ones. The look after them is ours, steered by the kit: shadows up, mild contrast, slightly warm, blue wall kept."""
import sys, numpy as np
out = sys.argv[1]; ev = float(sys.argv[2]) if len(sys.argv) > 2 else 0.6; sat = float(sys.argv[3]) if len(sys.argv) > 3 else 1.12
N = 49; g = np.linspace(0, 1, N); b, gr, r = np.meshgrid(g, g, g, indexing="ij"); x = np.stack([r, gr, b], -1).reshape(-1, 3)
c = x * 1023; lin = np.where(c >= 171.2102946929, 10 ** ((c - 420) / 261.5) * 0.19 - 0.01, (c - 95) * 0.01125 / (171.2102946929 - 95))
M = np.array([[1.6269474, -.5401385, -.0868089], [-.1785155, 1.4179409, -.2394254], [-.0444361, -.1959199, 1.2403560]])
lin = lin @ M.T * 2 ** ev * np.array([1.03, 1.0, .965])
Y = lin @ np.array([.2126, .7152, .0722]); lin = np.maximum(Y[:, None] + (lin - Y[:, None]) * sat, 0)
def tone(v):   # filmic shoulder (Hable-style rational), 18% grey lands near 0.42 on screen, white rolls off instead of clipping
    a, b_, c_, d, e = 2.51, .03, 2.43, .59, .14; v = v * .82; return np.clip(v * (a * v + b_) / (v * (c_ * v + d) + e), 0, 1)
peak = tone(lin); Yl = np.maximum(lin @ np.array([.2126, .7152, .0722]), 1e-6); ratio = lin / Yl[:, None] * tone(Yl)[:, None]
v = np.clip(.65 * peak + .35 * np.minimum(ratio, 1), 0, 1) ** (1 / 2.4)
v = v + .035 * np.exp(-((v - .22) / .16) ** 2)   # kit: shadows lifted
with open(out, "w") as f:
    f.write(f'TITLE "SW Bidding War S-Log3 ev{ev} sat{sat}"\nLUT_3D_SIZE {N}\n'); np.savetxt(f, np.clip(v, 0, 1), fmt="%.6f")
