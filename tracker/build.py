#!/usr/bin/env python3
"""Builds the dashboard page tracker/index.html from the folder: ideas/*.yaml, items/*/item.json, render/edits/*.json that carry "doubts",
and the hand-kept format list tracker/formats.js. Run from content-os/ after tracker/make_previews.sh:  .venv/bin/python tracker/build.py
Then update the artifact with tracker/index.html and tracker/previews/* (slug in the memory note / SKILL.md)."""
import datetime, glob, json, pathlib, subprocess, yaml
R = pathlib.Path(__file__).resolve().parent.parent; T = R / "tracker"; P = T / "previews"; P.mkdir(exist_ok=True)
ff = lambda *a: subprocess.run(["ffmpeg", "-v", "error", "-y", *a], check=True)
ideas = []
for f in sorted(glob.glob(str(R / "ideas/*.yaml"))):
    d = yaml.safe_load(open(f)); src = lambda c: c.get("source") or {}
    ideas.append({"id": d["id"], "status": d.get("status", "proposed"), "found_on": str(d.get("found_on", "")), "topic": d.get("topic", ""), "why_now": d.get("why_now", ""),
        "suggested_format": d.get("suggested_format", ""), "sources_opened": bool(d.get("sources_opened")), "rejected_because": d.get("rejected_because", ""),
        "claims": [{"text": c.get("text", ""), "certainty": c.get("certainty", ""), "outlet": src(c).get("outlet", ""), "url": src(c).get("url", "")} for c in d.get("claims") or []],
        "excluded": d.get("excluded") or [], "cautions": d.get("cautions") or []})
by_id = {i["id"]: i for i in ideas}; pieces = []
for f in sorted(glob.glob(str(R / "items/*/item.json"))):
    d = json.load(open(f)); iid = pathlib.Path(f).parent.name; slides = []
    for n, png in enumerate(sorted(glob.glob(str(R / f"out/{iid}/slide*.png"))), 1):
        o = P / f"piece-{iid}-{n}.jpg"; ff("-i", png, "-vf", "scale=540:-2", "-q:v", "4", str(o)); slides.append(o.name)
    idea = by_id.get(d.get("idea"), {}); cover = next((s for s in d.get("slides", []) if s.get("headline")), {})
    doubts = list(idea.get("cautions", []))
    if any("placeholders" in str(s.get("image", "")) for s in d.get("slides", [])): doubts.insert(0, "Photos are placeholders. A person must supply or clear the real ones.")
    pieces.append({"title": (cover.get("headline") or d.get("title") or iid).replace("\n", " "), "format": d.get("format", ""), "kind": "stills", "status": d.get("status", "draft"), "detail": f"{len(slides)} slides", "slides": slides,
        "video": "", "caption": d.get("caption", ""), "doubts": doubts, "path": f"items/{iid}/item.json"})
for f in sorted(glob.glob(str(R / "render/edits/*.json"))):
    d = json.load(open(f)); name = pathlib.Path(f).stem
    if "doubts" not in d: continue                     # format test recipes have none and stay in the Formats view
    mp4 = R / f"out/reels/{name}.mp4"
    if mp4.exists() and not (P / f"{name}.mp4").exists():
        ff("-i", str(mp4), "-vf", "scale=540:-2", "-c:v", "libx264", "-preset", "slow", "-crf", "27", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart", str(P / f"{name}.mp4"))
        ff("-ss", "3", "-i", str(mp4), "-frames:v", "1", "-vf", "scale=540:-2", "-q:v", "4", str(P / f"{name}.jpg"))
    secs = sum(s["dur"] for s in d["shots"])
    pieces.append({"title": d.get("title") or name, "format": d.get("format", ""), "kind": "reel", "status": "test" if "TEST" in d.get("note", "").upper() else "draft",
        "detail": f"{secs:.0f} seconds, {len(d['shots'])} shots", "slides": [], "video": name if mp4.exists() else "", "caption": "", "doubts": d["doubts"], "path": f"out/reels/{name}.mp4"})
page = (T / "page.html").read_text()
for a, b in (("/*BASECSS*/", (T / "base.css").read_text()), ("/*CATS*/", (T / "formats.js").read_text()),
             ("/*LIVE*/", (T / "live.js").read_text()), ("/*DATA*/", json.dumps({"ideas": ideas, "pieces": pieces}, ensure_ascii=False).replace("</", "<\\/")),
             ("<!--CREDITS-->", (T / "credits.html").read_text()), ("{{DATE}}", datetime.date.today().strftime("%-d %B %Y"))):
    assert a in page, a; page = page.replace(a, b)
(T / "index.html").write_text(page); print(f"tracker/index.html: {len(ideas)} ideas, {len(pieces)} pieces, {len(page)} bytes")
