#!/usr/bin/env python3
"""Render a content item (JSON) to PNG slides: 1080x1350, or the size a template declares in <meta name="canvas">.

usage: render.py <item.json> [--html-only]
Writes out/<item>/slideNN.html, then screenshots each to slideNN.png unless --html-only.
item.json: {"format": "bau-carousel", "slides": [{"template": "cover", ...fields}]}
In text fields, *asterisks* mark a yellow highlight. Missing fields render empty.
"""
import json, re, subprocess, sys, html, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
DEFAULTS = {"bottom": "179", "split": "675", "caption_y": "62", "read_time": "2 Mins",
            "side": "60", "title_size": "93", "label_size": "67", "label_pad": "14", "top": "267", "logo_top": "80",
            "headline_tracking": "0", "text_top": "948", "name_y": "285", "shift": "0"}

def fmt(v):
    v = html.escape(str(v)).replace("\n", "<br>")
    return re.sub(r"\*(.+?)\*", r'<span class="hl">\1</span>', v)

def main():
    item = json.loads(pathlib.Path(sys.argv[1]).read_text())
    html_only = "--html-only" in sys.argv
    src = pathlib.Path(sys.argv[1]).resolve()
    out = ROOT / "out" / (src.parent.name if src.stem == "item" else src.stem)   # items/<id>/item.json -> out/<id>/
    out.mkdir(parents=True, exist_ok=True)
    pages = []
    for n, s in enumerate(item["slides"], 1):
        tpl = (ROOT / "formats" / item["format"] / "templates" / f"{s['template']}.html").read_text()
        f = {**DEFAULTS, **s, "base": "../.."}
        if s["template"] == "cover" and s.get("byline") and "bottom" not in s: f["bottom"] = "106"
        if "bottom" not in s and s["template"] == "stacked": f["bottom"] = "1350"
        if s["template"] == "stacked": f.setdefault("cap_y", f["split"]); f.setdefault("punch_y", str(int(f["split"]) + 190))
        if s["template"] == "single": f.setdefault("cap_y", "820"); f.setdefault("cap_size", "60")
        if s["template"] == "stacked": f.setdefault("cap_size", "52")
        for k in ("image", "image_top", "image_bottom", "avatar", "image_left", "image_right", "cutout", "hero", "photo"):
            if f.get(k) and not re.match(r"^(https?|file|data):", f[k]): f[k] = (pathlib.Path(sys.argv[1]).parent / f[k]).resolve().as_uri()
        page = re.sub(r"\{\{(\w+)\}\}", lambda m: str(f.get(m.group(1), "")) if m.group(1) in ("base","image","photo","image_top","image_bottom","bottom","split","caption_y","headline_size","headline_leading","side","chip","kicker_style","label_size","top","logo_top","cap_y","punch_y","avatar","image_left","image_right","title_size","headline_tracking","subline_style","label_pad","cap_size","state_left","state_right","look","side_class","hero_box","hero","pos","caption_style","cutout","text_top","name_y","shift") else fmt(f.get(m.group(1), "")), tpl)
        if 'over' in str(f.get('look', '')).split() or f.get('look') == 'strip': page = page.replace('<meta charset="utf-8">', '<meta charset="utf-8"><meta name="transparent">', 1)
        if s.get("image_pos") or s.get("image_zoom"):   # steer the crop: image_pos "50% 20%", image_zoom "1.2" (zooms around image_pos)
            page += f"<style>.bg{{object-position:{s.get('image_pos', '50% 50%')}!important;transform:scale({s.get('image_zoom', '1')});transform-origin:{s.get('image_pos', '50% 50%')}}}</style>"
        if s.get("corner_shade"):   # same job, but only behind the logo: no grey band across a pale sky
            a = float(s["corner_shade"]); stops = ",".join(f"rgba(0,0,0,{a*(1-t)**2*(1+2*t):.3f}) {t*100:.0f}%" for t in (0, .15, .3, .45, .6, .75, .9, 1))
            page += f"<style>.slide::after{{content:'';position:absolute;left:0;top:0;width:760px;height:460px;background:radial-gradient(ellipse 100% 100% at 0 0,{stops});z-index:1}}.logo{{z-index:2}}</style>"
        if s.get("top_shade"):   # darken the top so the white logo reads on a pale photo, e.g. "0.45"
            page += f"<style>.slide::after{{content:'';position:absolute;left:0;right:0;top:0;height:300px;background:linear-gradient(rgba(0,0,0,{s['top_shade']}),rgba(0,0,0,0));z-index:1}}.logo{{z-index:2}}</style>"
        h = out / f"slide{n:02d}.html"; h.write_text(page)
        pages.append(str(h))
    if html_only: print("\n".join(pages)); return
    r = subprocess.run(["node", str(ROOT / "render" / "shoot.mjs"), *pages], capture_output=True, text=True)
    (out / "render.log").write_text(r.stdout + r.stderr)   # the QA font gate reads this
    print(r.stdout + r.stderr, end=""); sys.exit(r.returncode)
if __name__ == "__main__": main()
