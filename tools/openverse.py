#!/usr/bin/env python3
"""Find openly licensed sound effects and music on Openverse (api.openverse.org) and log the licence of anything fetched.
  search:  python3 tools/openverse.py search "crowd cheer" [--music] [--max-s 10] [--licenses cc0,by] [--n 8]
  fetch:   python3 tools/openverse.py get <id> [<id> ...]      -> assets/web/sound/<id>.<ext> + a row in assets/web/sound/SOURCES.tsv
Defaults to CC0 and CC BY, which allow use in a brand's posts (CC BY needs the credit line from SOURCES.tsv in the caption or credits).
NC licences do not allow that use; ND does not allow cutting or mixing; SA puts a share-alike condition on the edit. The tool refuses those unless --allow is given.
Needs no account. Without a key Openverse limits searches per day (it reports the limit, printed after each search); set OPENVERSE_TOKEN to a key from
their API docs to raise it. The file Openverse links may be the source site's preview encode, not its original upload."""
import argparse, csv, json, os, pathlib, sys, urllib.parse, urllib.request
ROOT = pathlib.Path(__file__).resolve().parent.parent; OUT = ROOT / "assets/web/sound"; API = "https://api.openverse.org/v1/audio/"
SAFE = {"cc0", "pdm", "by"}
def call(url):
    h = {"User-Agent": "content-os-openverse/1.0"}
    if os.environ.get("OPENVERSE_TOKEN"): h["Authorization"] = "Bearer " + os.environ["OPENVERSE_TOKEN"]
    try: r = urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=30)
    except urllib.error.HTTPError as e: sys.exit(f"Openverse answered {e.code}: {e.read()[:200].decode(errors='replace')}")
    return json.load(r), r.headers
def search(a):
    q = {"q": a.query, "license": a.licenses, "page_size": a.n, "mature": "false"}
    if a.music: q["category"] = "music"
    if a.max_s and a.max_s <= 30: q["length"] = "shortest"
    d, h = call(API + "?" + urllib.parse.urlencode(q))
    for r in d["results"]:
        s = (r.get("duration") or 0) / 1000
        if a.max_s and s > a.max_s: continue
        print(f'{r["id"]}  {s:6.1f}s  {r["license"]:<6} {r.get("filetype") or "?":<4} {r["source"]:<10} {r["title"][:50]}  by {r.get("creator") or "unknown"}')
    left = [f"{k.split('-')[-1]} {v}" for k, v in h.items() if k.lower().startswith("x-ratelimit-available")]
    print(f'{d["result_count"]} matches in all. Requests left: {", ".join(left) or "not reported"}')
def get(a):
    OUT.mkdir(parents=True, exist_ok=True); log = OUT / "SOURCES.tsv"; new = not log.exists()
    with log.open("a", newline="") as f:
        w = csv.writer(f, delimiter="\t")
        if new: w.writerow(["file", "title", "creator", "licence", "source_page", "credit_line", "seconds"])
        for i in a.ids:
            r, _ = call(API + i + "/")
            if r["license"] not in SAFE and not a.allow: print(f"skipped {i}: licence {r['license']} needs a person's OK (--allow)"); continue
            p = OUT / f'{i}.{r.get("filetype") or "mp3"}'
            req = urllib.request.Request(r["url"], headers={"User-Agent": "content-os-openverse/1.0"}); p.write_bytes(urllib.request.urlopen(req, timeout=60).read())
            w.writerow([p.name, r["title"], r.get("creator") or "", f'{r["license"]} {r.get("license_version") or ""}'.strip(), r["foreign_landing_url"], r.get("attribution") or "", round((r.get("duration") or 0) / 1000, 2)])
            print(f"{p.relative_to(ROOT)}  {p.stat().st_size} bytes  {r['license']}")
ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest="cmd", required=True)
s = sp.add_parser("search"); s.add_argument("query"); s.add_argument("--music", action="store_true"); s.add_argument("--max-s", type=float); s.add_argument("--licenses", default="cc0,by"); s.add_argument("--n", type=int, default=8); s.set_defaults(f=search)
g = sp.add_parser("get"); g.add_argument("ids", nargs="+"); g.add_argument("--allow", action="store_true"); g.set_defaults(f=get)
a = ap.parse_args(); a.f(a)
