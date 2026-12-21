#!/usr/bin/env python3
"""Part A of qa/rubric.yaml: measure a rendered slide and score it against its format spec.

usage: .venv/bin/python qa/layout_check.py <format> <template> <slide.png> [--reference ref.jpg]

Finds the logo, yellow text lines and white text lines by colour, in 1080x1350 space, and compares
them with the `checks` block of formats/<format>/spec.yaml. With --reference it measures the
published slide the same way and reports the per-line offset.

Limits: text is found by colour below y=560, so a photo with large pure-white or yellow areas in
its lower half can be misread as text. Scores are for layout only; Parts B and C need eyes.
"""
import json, pathlib, sys
import numpy as np, yaml
from PIL import Image
ROOT = pathlib.Path(__file__).resolve().parent.parent
W, H = 1080, 1350
POINTS = {"canvas_size": 5, "logo_position": 8, "line_count_within_limit": 6, "type_size_in_range": 8,
          "inside_side_margins": 6, "vertical_placement": 6, "colour_match": 6}

def runs(mask, minlen=6, gap=3):
    idx = np.where(mask)[0]; out = []
    if not len(idx): return out
    s = p = idx[0]
    for i in idx[1:]:
        if i - p > gap: out.append((s, p)); s = i
        p = i
    out.append((s, p)); return [(a, b) for a, b in out if b - a >= minlen]

def lines(mask, y0=560):
    sub = mask[y0:]; res = []
    for a, b in runs(sub.sum(1) > 4):
        cols = np.where(sub[a:b + 1].sum(0) > 0)[0]
        if cols[-1] - cols[0] > 80: res.append({"top": int(a + y0), "bottom": int(b + y0), "left": int(cols[0]), "right": int(cols[-1])})
    return res

def measure(path):
    src = Image.open(path).convert("RGB"); size = src.size
    im = np.asarray(src.resize((W, H))).astype(int); r, g, b = im[..., 0], im[..., 1], im[..., 2]
    white = (r > 235) & (g > 235) & (b > 235); yellow = (r > 200) & (g > 180) & (b < 130) & (r - b > 90)
    lg = white[10:170, 20:220]; ys, xs = np.where(lg.sum(1) > 0)[0], np.where(lg.sum(0) > 0)[0]
    logo = [int(xs[0] + 20), int(xs[-1] + 20), int(ys[0] + 10), int(ys[-1] + 10)] if len(ys) else None
    strong = im[yellow & (r > 222)]
    return {"size": list(size), "logo": logo, "yellow": lines(yellow), "white": lines(white),
            "yellow_rgb": [int(v) for v in np.median(strong, 0)] if len(strong) > 200 else None}

def score(m, c):
    s, notes = {}, []
    def award(key, ok, why):
        s[key] = POINTS[key] if ok else 0
        if not ok: notes.append(f"{key}: {why}")
    award("canvas_size", m["size"] == [W, H], f"is {m['size']}, want [{W}, {H}]")
    if "logo_box" in c:
        d = max(abs(a - b) for a, b in zip(m["logo"], c["logo_box"])) if m["logo"] else 999
        award("logo_position", d <= 5, f"logo box {m['logo']} vs {c['logo_box']}")
    else: s["logo_position"] = None      # format has its own lockup; judged in Part B
    kind = "yellow" if "yellow_lines" in c else "white" if "white_lines" in c else None
    if kind:
        L = m[kind]; lo, hi = c[f"{kind}_lines"]
        award("line_count_within_limit", lo <= len(L) <= hi, f"{len(L)} {kind} lines, want {lo}-{hi}")
        if f"{kind}_line_height" in c:
            a, b = c[f"{kind}_line_height"]; hs = [l["bottom"] - l["top"] + 1 for l in L]
            award("type_size_in_range", bool(hs) and all(a <= h <= b for h in hs), f"line heights {hs}, want {a}-{b}")
        else: s["type_size_in_range"] = None
        a, b = c[f"{kind}_x"]
        award("inside_side_margins", bool(L) and min(l["left"] for l in L) >= a and max(l["right"] for l in L) <= b, f"text spans {[ (l['left'], l['right']) for l in L]}, want within {a}-{b}")
        a, b = c[f"{kind}_bottom"]
        award("vertical_placement", bool(L) and a <= L[-1]["bottom"] <= b, f"last line ends at y={L[-1]['bottom'] if L else None}, want {a}-{b}")
    if "yellow_rgb" in c:
        d = max(abs(a - b) for a, b in zip(m["yellow_rgb"], c["yellow_rgb"])) if m["yellow_rgb"] else 999
        award("colour_match", d <= 14, f"yellow {m['yellow_rgb']} vs {c['yellow_rgb']}")
    else: s["colour_match"] = None
    for k in POINTS: s.setdefault(k, None)
    got = sum(v for v in s.values() if v is not None); possible = sum(POINTS[k] for k, v in s.items() if v is not None)
    return {"part_a_points": got, "part_a_possible": possible, "part_a_scaled_to_45": round(45 * got / possible, 1) if possible else None, "detail": s, "failures": notes}

def main():
    fmt, tpl, png = sys.argv[1:4]
    spec = yaml.safe_load((ROOT / "formats" / fmt / "spec.yaml").read_text())
    m = measure(png); out = {"slide": png, "format": fmt, "template": tpl, **score(m, spec["checks"][tpl]), "measured": m}
    if "--reference" in sys.argv:
        ref = measure(sys.argv[sys.argv.index("--reference") + 1]); deltas = []
        for kind in ("yellow", "white"):
            if len(ref[kind]) != len(m[kind]): deltas.append({"kind": kind, "note": f"line count differs: reference {len(ref[kind])}, render {len(m[kind])}"}); continue
            for i, (a, b) in enumerate(zip(ref[kind], m[kind])):
                deltas.append({"kind": kind, "line": i + 1, **{k: b[k] - a[k] for k in ("top", "bottom", "left", "right")}})
        nums = [abs(v) for d in deltas for k, v in d.items() if k in ("top", "bottom", "left", "right")]
        out["replication"] = {"mean_offset_px": round(sum(nums) / len(nums), 1) if nums else None, "max_offset_px": max(nums) if nums else None,
                              "logo_reference": ref["logo"], "logo_render": m["logo"], "lines": deltas}
    print(json.dumps(out, indent=1))
if __name__ == "__main__": main()
