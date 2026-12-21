#!/usr/bin/env python3
"""Check an item's copy against its idea file before anything is produced.

usage: .venv/bin/python qa/copy_check.py items/<id>

Fails (exit 1) if a slide cites no claim or an unknown claim, a claim has no source URL, a
'reported' claim is used without a hedge, a length limit is broken, the caption is off-pattern,
or an image was set by the writer. Reports separately whether the idea has been approved by a
person: an unapproved idea can be drafted but is not cleared for production.
It checks structure and traceability. It cannot tell whether a sentence says what its source says.
"""
import json, pathlib, re, sys, yaml
ROOT = pathlib.Path(__file__).resolve().parent.parent
HEDGES = ("reportedly", "according to", "reports", "said to", "rumoured", "rumored", "is expected", "may ", "might ", "could ")
LIMITS = {("bau-carousel", "cover"): ("headline", 14), ("bau-carousel", "body"): ("text", 55),
          ("showbiz", "story"): ("text", 28), ("showbiz", "cover"): ("headline", 16)}
words = lambda s: len(re.findall(r"[\w’'&-]+", s.replace("*", "")))

def main():
    d = pathlib.Path(sys.argv[1]); item = json.loads((d / "item.json").read_text())
    idea = yaml.safe_load((ROOT / "ideas" / f"{item['idea']}.yaml").read_text())
    claims = {c["id"]: c for c in idea.get("claims", [])}; errs, warns = [], []
    for c in claims.values():
        if not str(c.get("source", {}).get("url", "")).startswith("http"): errs.append(f"claim {c['id']} has no source URL")
    if idea.get("single_source"): warns.append("idea rests on a single source")
    for n, s in enumerate(item["slides"], 1):
        tag = f"slide {n} ({s['template']})"; text = " ".join(str(s.get(k, "")) for k in ("headline", "kicker", "text"))
        cited = s.get("claims", [])
        if text.strip() and not cited: errs.append(f"{tag} cites no claim")
        for cid in cited:
            if cid not in claims: errs.append(f"{tag} cites unknown claim {cid}")
            elif claims[cid]["certainty"] == "reported" and not any(h in text.lower() for h in HEDGES): errs.append(f"{tag} uses reported claim {cid} without a hedge")
        lim = LIMITS.get((item["format"], s["template"]))
        if lim and words(s.get(lim[0], "")) > lim[1]: errs.append(f"{tag} {lim[0]} is {words(s[lim[0]])} words, limit {lim[1]}")
        if item["format"] == "showbiz" and not s.get("source"): errs.append(f"{tag} has no source line")
        if any(k in s for k in ("image", "image_top", "image_bottom")): errs.append(f"{tag} has an image set; photos are chosen by a person")
    cap = item.get("caption", ""); tags = [t.strip() for t in cap.split("|") if t.strip()]
    if not cap: errs.append("no caption")
    elif not 5 <= len(tags) - 1 <= 12: errs.append(f"caption has {max(len(tags) - 1, 0)} tags after the reaction line, want 5-12")
    approved = idea.get("status") == "approved" and bool(idea.get("approved_by"))
    print(json.dumps({"item": str(d), "idea": item["idea"], "errors": errs, "warnings": warns + [f"caution: {c}" for c in idea.get("cautions", [])],
                      "copy_ok": not errs, "idea_approved_by_a_person": approved,
                      "cleared_for_production": approved and not errs}, indent=1))
    sys.exit(1 if errs else 0)
if __name__ == "__main__": main()
