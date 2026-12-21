#!/usr/bin/env python3
"""Writes render/edits/bw-chakna-test.json: a Bidding War test cut from the chakna shoot (log clip A0403 graded, sound from C0033).
Every time below is on the C0033 sound clock; render/grade_segments.sh made the graded sections they point into.
usage: build_bw_chakna.py [RIGHT_PLAYER_NAME]     then: python3 render/edit.py render/edits/bw-chakna-test.json
Checked against the picture (mouths at each line) and the large-v3 transcript on 22 Dec 2026. Doubts are listed in DOUBTS and printed."""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
LEFT, RIGHT = "BACHA", (sys.argv[1] if len(sys.argv) > 1 else "")
G = "assets/footage/bw-test/graded/seg_%d.mp4"; SEGS = [(150, 171), (178, 222), (234, 283), (399, 416), (596, 643), (838, 884)]
SFX = "assets/drive/files/biddingwar/Assects/02 SFX/"; PH = "../../assets/web/chakna/"
# Five crops from the one wide (kit). Positions are for this seating: host stands centre-left behind the sofa.
CROP = {"W": {"zoom": 1}, "H": {"zoom": 3, "focus": [.46, .40]}, "M": {"zoom": 2.2, "focus": [.46, .475]},   # M = host medium, face above the hero card
        "L": {"zoom": 2.5, "focus": [.30, .56]}, "R": {"zoom": 2.5, "focus": [.68, .56]}, "P": {"zoom": 1, "push": 3, "focus": [.46, .40]}}
SHOTS = [  # (in, out, crop)
 # cold open: the rules line across four crops (kit)
 (151.56, 152.76, "H"), (152.76, 153.72, "L"), (153.72, 154.92, "R"), (154.92, 156.44, "W"),
 # intro, with the episode's one push-in on the host
 (159.92, 161.72, "W"), (161.72, 163.80, "L"), (163.80, 165.00, "R"), (165.00, 168.20, "P"), (168.20, 169.80, "W"),
 # lot 1: boiled eggs
 (179.76, 181.52, "W"), (181.52, 183.96, "H"), (183.96, 185.56, "M"), (189.92, 191.64, "M"),
 (194.96, 195.84, "L"), (195.84, 196.36, "R"), (196.36, 198.48, "H"), (200.36, 201.72, "L"), (201.72, 202.56, "L2"),
 (205.40, 206.88, "W"), (206.88, 208.16, "H"), (208.16, 209.40, "L"),
 (211.96, 213.12, "W"), (213.12, 214.96, "R"), (214.96, 216.20, "L"), (216.20, 217.40, "W"),
 # lot 2: masala fried kaju. Who called each bid is not clear on camera, so bids stay on the host and the wide (kit: unclear bids keep their crop)
 (236.08, 237.36, "W"), (237.36, 239.20, "H"), (239.20, 241.64, "M"), (241.64, 243.04, "H"), (243.04, 244.04, "W"), (244.04, 245.20, "H"),
 (246.96, 248.20, "W"), (248.20, 249.16, "H"), (249.16, 250.92, "R"),
 # lot 3: Wai Wai noodles, unsold
 (251.84, 253.04, "W"), (253.04, 254.80, "H"), (254.80, 256.84, "M"), (256.84, 258.00, "R"), (259.08, 260.88, "R2"),
 (276.24, 278.52, "H"), (279.20, 280.56, "W"),
 # team reveal
 (839.56, 841.72, "H"), (841.72, 843.08, "R"), (843.08, 847.40, "W"),
 (855.32, 856.84, "H"), (856.84, 858.60, "W"), (858.60, 860.20, "L"), (860.20, 863.60, "W"), (863.60, 865.60, "L"), (865.60, 867.00, "W"),
 # sign-off: the host gives a free pick, then the end card
 (870.88, 873.92, "H"), (873.92, 876.40, "W"), (876.40, 879.68, "H"), (879.68, 883.88, "W"),
]
SUBS = [  # (time, words): what is said, Roman Hinglish, 2-5 words (kit)
 (151.64, "Build the best"), (153.16, "chakna team"), (153.76, "under 20 rupees"), (154.98, "Cheers!"),
 (159.96, "Hum leke aaye hain"), (161.74, "is company ke"), (162.62, "do sabse zyada"), (163.80, "experienced bewdon ko"),
 (165.02, "Aur unko host"), (166.12, "kar raha hai"), (166.60, "North Pole da Gabru"), (169.10, "Are you ready?"),
 (179.79, "First chakna"), (180.95, "to go on"), (182.57, "the bidding table is"), (183.99, "boiled eggs"),
 (189.95, "Any bids for"), (190.91, "uble ande?"), (194.99, "Ek rupaye"), (195.87, "Do"), (196.37, "You can skip also"), (198.07, "you know that"),
 (200.37, "Ab toh ande"), (201.19, "le liye humne"), (201.73, "Teen"), (205.43, "Rakho, rakho"), (206.91, "Teen rupaye ke ande"), (208.19, "Sold!"),
 (211.96, "This is so sad"), (213.12, "because anda bahar"), (213.96, "6 rupaye ka milta hai"), (215.02, "Bhai, 20 ke andar"), (215.92, "3 rupaye ande pe"), (216.68, "daal diye"),
 (236.11, "Next chakna"), (237.37, "coming up for bidding is"), (239.21, "masala fried kaju"), (241.67, "One"), (243.07, "Two"), (244.07, "Three"),
 (246.99, "Three, going once"), (248.21, "Three, going twice"), (249.17, "Three, sold!"), (249.91, "Masala kaju"),
 (251.86, "Next up"), (252.57, "in bidding is"), (254.81, "Wai Wai noodles"), (256.85, "Why?"), (259.09, "Why noodles?"),
 (276.25, "Wai Wai,"), (277.03, "I would like to say"), (277.83, "bye bye"), (279.23, "No space"), (279.85, "on this table"),
 (839.60, "Apna line-up batao"), (841.74, "Line-up:"), (843.10, "Doritos"), (844.22, "fries"), (844.80, "kaju"), (845.96, "fish"),
 (855.33, "Bacha, your line-up"), (856.85, "Ande"), (857.55, "Lays"), (860.21, "Chicken tikka"), (862.85, "Cherry pineapple"), (864.75, "aur navratan mixture"),
 (870.89, "Waise main kyunki"), (871.9, "bahut achha insaan hoon"), (872.9, "aur Santa Claus bhi hoon"), (873.93, "aur main khud personally"), (875.2, "bewda bhi hoon"),
 (876.41, "Meri taraf se"), (878.01, "for everyone on this table"), (879.69, "free masala peanuts"), (881.41, "Let's go!"),
]
DOUBTS = [
 "Right-hand player's name: never said on the recording, so his budget label is the placeholder %s." % (RIGHT or "left blank"),
 "Eggs: bids read off mouths (Bacha 1, right player 2, Bacha 3). Kaju: bids are called on the host's shots because the bidder is not clear on camera.",
 "Kaju buyer (right player) is taken from his own line-up at 13:59, not seen at the sale.",
 "Reveal: budgets are hidden because the lots between Wai Wai and the reveal are not in this cut and their prices are not all confirmed.",
 "Right player's fifth pick is not clear on the recording, so his list stops at four.",
 "Sign-off: 'FREE PICK → EVERYONE' follows the kit's free-pick rule, but the kit only shows it with a player's name; no peanuts photo, so no card.",
 "Edition line 'CHAKNA EDITION' is my wording from the host's rules line; the team has not named this episode.",
 "Food photos are openly licensed web images (assets/web/chakna/SOURCES.tsv), not the dishes on the table.",
]

q = lambda x: round(round(x * 25) / 25, 2)
seg = lambda t: next(a for a, b in SEGS if a <= t < b)
shots, T, t = [], [], 0.0
for a, b, c in SHOTS:
    d = q(b - a); s = {"src": G % seg(a), "in": q(a - seg(a)), "dur": d, **CROP[c[0]]}; shots.append(s); T.append((a, b, t, c[0])); t = q(t + d)
TOTAL = t
def at(c):   # sound-clock time -> time in the cut (start of the next kept shot if it falls in a removed stretch)
    for a, b, o, _ in T:
        if c < a: return o
        if c < b: return q(o + c - a)
    return TOTAL
def kept(c): return any(a <= c < b for a, b, _, _ in T)

# ---- scoreboard: a list of (time in cut, changes); the state between two changes becomes one overlay ----
EV = []; ev = lambda c, **k: EV.append((at(c), k))
card = lambda f, box="inset(0% 20% 0% 20%)": {"hero": PH + f, "hero_box": box}; nocard = {"hero": "", "hero_box": ""}
bl = lambda n: f"{LEFT}: ₹{n}"; br = lambda n: f"{RIGHT}: ₹{n}" if RIGHT else ""
EV.append((0, {"edition": "CHAKNA EDITION", "budget_left": bl(20), "budget_right": br(20), "tl": [], "tr": []}))
# eggs
ev(183.99, hero_name="BOILED EGGS", **card("eggs.jpg")); ev(194.99, bid="₹1", **nocard); ev(195.87, bid="₹2"); ev(201.73, bid="₹3")
ev(208.19, bid="", hero_name="", spend_left="–₹3"); EV.append((q(at(208.19) + 1.6), {"spend_left": "", "budget_left": bl(17), "tl": ["Boiled Eggs"]}))
# kaju
ev(239.21, hero_name="MASALA FRIED KAJU", **card("kaju.jpg")); ev(241.67, bid="₹1", **nocard); ev(243.07, bid="₹2"); ev(244.07, bid="₹3")
ev(249.43, bid="", hero_name="", spend_right="–₹3" if RIGHT else ""); EV.append((q(at(249.43) + 1.48), {"spend_right": "", "budget_right": br(17), "tr": ["Masala Kaju"]}))
# wai wai: no bid, no sale
ev(254.81, hero_name="WAI WAI NOODLES", **card("waiwai.jpg")); ev(256.84, **nocard); ev(280.0, hero_name="")
# reveal: lists fill as each pick is named; budgets off (see DOUBTS)
ev(839.56, budget_left="", budget_right="", tl=[], tr=[])
for c, n in ((843.10, "Doritos"), (844.22, "Peri Peri Fries"), (844.80, "Masala Kaju"), (845.96, "Fish Fry")): EV.append((at(c), {"tr+": n}))
for c, n in ((856.85, "Boiled Eggs"), (857.55, "Masala Lays"), (860.21, "Chicken Tikka"), (862.85, "Cherry Pineapple"), (865.63, "Navratan Mixture")): EV.append((at(c), {"tl+": n}))
END = q(TOTAL - 2.2)
ev(870.88, tl=[], tr=[]); ev(879.69, free_pick="FREE PICK → EVERYONE", hero_name="MASALA PEANUTS")
# subtitles
subs = [(at(c), w) for c, w in SUBS if kept(c)]
for i, (o, w) in enumerate(subs):
    nxt = subs[i + 1][0] if i + 1 < len(subs) else TOTAL; e = min(nxt, q(o + 1.8), END)
    if e > o: EV.append((o, {"subtitle": w})); EV.append((e, {"subtitle~": w}))
for a, b, o, c in T: EV.append((o, {"wide": c == "W"}))
EV.append((END, {"subtitle": "", "tl": [], "tr": [], "wide": False, "end": True, "free_pick": "", "hero_name": ""}))

st = {"wide": False, "tl": [], "tr": []}; pts = sorted({o for o, _ in EV} | {TOTAL}); graphics = []
for i, o in enumerate(pts[:-1]):
    for oo, k in EV:
        if oo != o: continue
        for key, v in k.items():
            if key == "tl+": st["tl"] = st["tl"] + [v]
            elif key == "tr+": st["tr"] = st["tr"] + [v]
            elif key == "subtitle~":
                if st.get("subtitle") == v and not any(o2 == o and "subtitle" in k2 for o2, k2 in EV): st["subtitle"] = ""
            else: st[key] = v
    lst = lambda L: "\n".join(f"{j + 1}. {n}" for j, n in enumerate(L)) if st["wide"] and not st.get("end") else ""
    g = {"template": "board", **{k: st.get(k, "") for k in ("edition", "budget_left", "budget_right", "spend_left", "spend_right", "hero", "hero_box", "hero_name", "bid", "free_pick", "subtitle")},
         "team_left": lst(st["tl"]), "team_right": lst(st["tr"])}
    if graphics and {k: v for k, v in graphics[-1].items() if k not in ("at", "end")} == g: graphics[-1]["end"] = pts[i + 1]
    else: graphics.append({**g, "at": o, "end": pts[i + 1]})
for c in (208.19, 249.43): graphics.append({"template": "moment", "look": "sold", "at": at(c), "end": q(at(c) + 1.3), "motion": "stamp", "pivot": [540, 1500]})
graphics.append({"template": "moment", "look": "end", "at": END, "end": TOTAL, "motion": "pop", "pivot": [540, 1400]})

snd = lambda f, c, db, **k: {"file": SFX + f, "at": max(q((at(c) if c is not None else 0) + k.pop("shift", 0)), 0), "db": db, **k}
sounds = [snd("processed/title_swoosh.wav", None, -15)]
for c in (183.99, 239.21, 254.81, 879.69): sounds.append(snd("processed/title_swoosh.wav", c, -15, shift=-.16))   # hero swoosh leads the card by 0.16 s
for c, n in ((194.99, 1), (195.87, 2), (201.73, 3), (241.67, 1), (243.07, 2), (244.07, 3)): sounds.append(snd(f"processed/bid_{n}.wav", c, -10))
for c in (208.19, 249.43): sounds.append(snd("generated/sold_C_gameshow.wav", c, -15))
sounds.append(snd("processed/gag_crickets.wav", 279.23, -12, dur=1.3, fade=.3))   # "no space on this table": nobody wanted it

E = {"title": "Bidding War: chakna shoot, test cut", "note": "TEST CUT. Log clip A0403 graded with assets/luts/bw_slog3.cube, sound from C0033. Food photos are web placeholders. Not for publishing.", "doubts": DOUBTS,
     "format": "bidding-war", "shots": shots, "graphics": graphics, "sounds": sounds, "dialogue_db": 14, "target_lufs": -14}
out = ROOT / "render/edits/bw-chakna-test.json"; out.write_text(json.dumps(E, indent=1, ensure_ascii=False))
print(f"{out.relative_to(ROOT)}: {TOTAL:.2f}s, {len(shots)} shots (average {TOTAL / len(shots):.2f}s), {len(graphics)} overlays, {len(sounds)} sounds"); print("\n".join("doubt: " + d for d in DOUBTS))
