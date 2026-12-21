#!/usr/bin/env python3
"""Cut a reel from a recipe: shots + graphics + sounds -> out/reels/<name>.mp4 and a contact sheet.

usage: edit.py render/edits/<name>.json
recipe: {"format": "bidding-war", "size": [1080,1920], "fps": 25,
  "shots":    [{"src", "in", "dur", "zoom": 1.0, "focus": [x,y 0-1], "pixelate": [x,y,w,h], "dim": 0-1, "bw": true, "box": [x,y,w,h] to fill part of the frame, "push": end_zoom}],   hard cuts, in order; src "black" = a black gap
  "graphics": [{"at", "end", "motion": "cut|pop|stamp|fade", "pivot": [px,py], + template and its fields}],     rendered by render.py
  "media":    [{"file", "at", "end", "in", "freeze": true to hold one frame}],            alpha video or PNG from a kit, scaled to the frame
  "flashes":  [{"at", "end", "colour", "alpha"}],
  "sounds":   [{"file", "at", "db", "in", "dur", "fade"}], "dialogue_db": gain on the footage's own sound, null = mute, "master_db", "fade_out": seconds to black}
Later graphics sit on top. Order of layers: shots, flashes, media, graphics.
"""
import json, pathlib, subprocess, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
src = pathlib.Path(sys.argv[1]).resolve(); E = json.loads(src.read_text()); name = src.stem
W, H = E.get("size", [1080, 1920]); fps = E.get("fps", 25)
out = ROOT / "out" / "reels"; out.mkdir(parents=True, exist_ok=True)
path = lambda p: str((ROOT / p).resolve())

G = E.get("graphics", [])
if G:   # identical states share one PNG
    META = {"at", "end", "motion", "pivot"}; states = []
    for g in G:
        s = {k: v for k, v in g.items() if k not in META}
        if s not in states: states.append(s)
        g["png"] = out / name / f"slide{states.index(s) + 1:02d}.png"
    tmp = out / f"{name}.states.json"; tmp.write_text(json.dumps({"format": E["format"], "slides": states}, ensure_ascii=False))
    r = subprocess.run(["python3", path("render/render.py"), str(tmp)], capture_output=True, text=True)
    if r.returncode: sys.exit(r.stdout + r.stderr)
    made = ROOT / "out" / tmp.stem; dst = out / name; dst.mkdir(exist_ok=True)
    for p in made.iterdir(): p.replace(dst / p.name)
    made.rmdir(); tmp.unlink()

args, f, n = [], [], 0
def inp(*a):
    global n; args.extend(a); n += 1; return n - 1
total = sum(s["dur"] for s in E["shots"]); cuts = []; t = 0
for i, s in enumerate(E["shots"]):
    if s["src"] == "black":
        k = inp("-f", "lavfi", "-t", str(s["dur"]), "-i", f"color=black:s={W}x{H}:r={fps}"); f.append(f"[{k}:v]setsar=1,format=yuv420p[v{i}]")
        if E.get("dialogue_db") is not None: q = inp("-f", "lavfi", "-t", str(s["dur"]), "-i", "anullsrc=r=48000:cl=stereo"); f.append(f"[{q}:a]atrim=duration={s['dur']}[s{i}]")
        cuts.append(t); t += s["dur"]; continue
    k = inp("-ss", str(s["in"]), "-t", str(s["dur"]), "-i", path(s["src"])); z = s.get("zoom", 1); fx, fy = s.get("focus", [.5, .5])
    z1 = s.get("push", z); ze = f"({z}+({z1}-{z})*min(t/{s['dur']}\\,1))"
    v = f"[{k}:v]fps={fps},setpts=PTS-STARTPTS,scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}:(iw-ow)*{s.get('pan', .5)}:(ih-oh)/2"
    if s.get("box"):   # the clip fills only this box, on black
        x, y, w, h = s["box"]; v = f"[{k}:v]fps={fps},setpts=PTS-STARTPTS,scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{h},pad={W}:{H}:{x}:{y}:black"
    if s.get("drop"): v += f",crop={W}:{H - s['drop']}:0:0,pad={W}:{H}:0:{s['drop']},fillborders=top={s['drop']}:mode=smear"   # slide the shot down and stretch the wall above it
    if s.get("pixelate"):
        x, y, w, h = s["pixelate"]; v += f",split[a{i}][b{i}];[b{i}]crop={w}:{h}:{x}:{y},scale={round(w*z/24)}:{round(h*z/24)},scale={w}:{h}:flags=neighbor[c{i}];[a{i}][c{i}]overlay={x}:{y}"
    sharp = z1 == z and z != 1 and not (s.get("box") or s.get("drop") or s.get("pixelate"))
    if sharp:   # fixed crop: scale the source straight to the zoomed size, so a 4K clip keeps its detail at 250-300%
        Wz, Hz = round(W * z / 2) * 2, round(H * z / 2) * 2
        v = f"[{k}:v]fps={fps},setpts=PTS-STARTPTS,scale={Wz}:{Hz}:force_original_aspect_ratio=increase:flags=lanczos,crop={Wz}:{Hz},crop={W}:{H}:{min(max(round(Wz * fx - W / 2), 0), Wz - W)}:{min(max(round(Hz * fy - H / 2), 0), Hz - H)}"
    if z1 != z:   # moving zoom: crop's iw is fixed at start-up, so a push needs zoompan
        nf = round(s['dur'] * fps)
        if not (s.get("box") or s.get("drop") or s.get("pixelate")): v = f"[{k}:v]fps={fps},setpts=PTS-STARTPTS,scale={3*W}:{3*H}:force_original_aspect_ratio=increase:flags=lanczos,crop={3*W}:{3*H}"   # straight from the source, so the push stays sharp
        else: v += f",scale={3*W}:{3*H}"
        v += rf",zoompan=z='{z}+({z1}-{z})*min(in/{nf}\,1)':x='max(min(iw*{fx}-iw/zoom/2\,iw-iw/zoom)\,0)':y='max(min(ih*{fy}-ih/zoom/2\,ih-ih/zoom)\,0)':d=1:s={W}x{H}:fps={fps}"
    elif z != 1 and not sharp:
        v += f",scale=w='trunc(iw*{ze}/2)*2':h='trunc(ih*{ze}/2)*2':eval=frame:flags=bicubic,crop={W}:{H}:'min(max(iw*{fx}-ow/2,0),iw-ow)':'min(max(ih*{fy}-oh/2,0),ih-oh)'"
    if s.get("bw"): v += ",hue=s=0"
    if s.get("dim"): v += f",drawbox=c=black@{s['dim']}:t=fill"
    f.append(v + f",tpad=stop_mode=clone:stop_duration=0.2,trim=duration={s['dur']},setsar=1,format=yuv420p[v{i}]")
    if E.get("dialogue_db") is not None: f.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,apad,atrim=duration={s['dur']},asetpts=PTS-STARTPTS[s{i}]")
    cuts.append(t); t += s["dur"]
N = len(E["shots"]); f.append("".join(f"[v{i}]" for i in range(N)) + f"concat=n={N}:v=1:a=0[base]"); cur = "base"
def lay(k, pre, at, end, pos="0:0"):   # start and stop half a frame early, so rounding never leaves a blank frame between two states
    global cur; at = max(at - .5 / fps, 0); end = end - .5 / fps; lab = f"l{k}"; f.append(f"[{k}:v]{pre},setpts=PTS-STARTPTS+{at}/TB[{lab}]"); f.append(f"[{cur}][{lab}]overlay={pos}:eof_action=pass:enable='between(t,{at},{end})'[o{k}]"); cur = f"o{k}"
for x in E.get("flashes", []):
    d = x["end"] - x["at"]; k = inp("-f", "lavfi", "-t", str(d), "-i", f"color={x['colour']}@{x.get('alpha', .5)}:s={W}x{H}:r={fps},format=rgba"); lay(k, "null", x["at"], x["end"])
for x in E.get("media", []):
    still = x["file"].endswith(".png"); d = x["end"] - x["at"]
    k = inp(*(["-loop", "1", "-framerate", str(fps)] if still else ["-ss", str(x.get("in", 0))]), "-t", str(d + .1), "-i", path(x["file"])); lay(k, f"fps={fps},scale={W}:{H},format=rgba" + (f",trim=end_frame=1,tpad=stop_mode=clone:stop_duration={d + .2}" if x.get("freeze") else ""), x["at"], x["end"])
for x in G:
    d = x["end"] - x["at"]; m = x.get("motion", "cut"); px, py = x.get("pivot", [W / 2, H / 2])
    k = inp("-loop", "1", "-framerate", str(fps), "-t", str(d + .1), "-i", str(x["png"])); pre, pos = "format=rgba", "0:0"; L = f"(t-{x['at']})"
    if m in ("pop", "stamp"):   # pop: 45% -> 106% -> 100% over 5 frames. stamp: lands from 170% over 4 frames
        c = (lambda u: f"if(lt({u}\\,.12)\\,.45+.61*{u}/.12\\,if(lt({u}\\,.2)\\,1.06-.06*({u}-.12)/.08\\,1))") if m == "pop" else (lambda u: f"if(lt({u}\\,.16)\\,1.7-.7*{u}/.16\\,1)")
        pre += f",scale=w='iw*({c('t')})':h='ih*({c('t')})':eval=frame"; pos = f"x='{px}*(1-w/{W})':y='{py}*(1-h/{H})'"
    if m == "fade": pre += f",fade=in:st=0:d=.2:alpha=1,fade=out:st={max(d - .2, 0)}:d=.2:alpha=1"
    lay(k, pre, x["at"], x["end"], pos)
mix = []
if E.get("dialogue_db") is not None:
    f.append("".join(f"[s{i}]" for i in range(N)) + f"concat=n={N}:v=0:a=1,highpass=f=100,afftdn=nr=8,volume={E['dialogue_db']}dB,acompressor=threshold=0.05:ratio=4:attack=8:release=180:makeup=2[dlg]"); mix.append("[dlg]")
for x in E.get("sounds", []):
    a = ["-ss", str(x.get("in", 0))] + (["-t", str(x["dur"])] if x.get("dur") else []); k = inp(*a, "-i", path(x["file"])); ms = int(x["at"] * 1000)
    fade = f",afade=t=out:st={x['dur'] - x['fade']}:d={x['fade']}" if x.get("fade") else ""
    f.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,volume={x.get('db', 0)}dB{fade},adelay={ms}|{ms}[x{k}]"); mix.append(f"[x{k}]")
if mix: f.append("".join(mix) + f"amix=inputs={len(mix)}:normalize=0:duration=longest,volume={E.get('master_db', 0)}dB,alimiter=limit=0.5:level=0" + (f",afade=t=out:st={total - E['fade_out']}:d={E['fade_out']}" if E.get("fade_out") else "") + f",apad,atrim=duration={total}[aud]")
if E.get("fade_out"): f.append(f"[{cur}]fade=t=out:st={total - E['fade_out']}:d={E['fade_out']}[end]"); cur = "end"
mp4 = out / f"{name}.mp4"
cmd = ["ffmpeg", "-v", "error", "-y", *args, "-filter_complex", ";".join(f), "-map", f"[{cur}]"] + (["-map", "[aud]", "-c:a", "aac", "-b:a", "192k"] if mix else []) + ["-t", str(total), "-r", str(fps), "-c:v", "libx264", "-crf", "19", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(mp4)]
r = subprocess.run(cmd, capture_output=True, text=True)
if r.returncode: sys.exit(r.stderr[-1500:])
if mix and E.get("target_lufs", -14) is not None:   # second pass: bring the whole mix to the target, peaks held at -6 dB
    for _ in range(2):
        m = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(mp4), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
        gain = E.get("target_lufs", -14) - float(m.split("Integrated loudness:")[1].split("I:")[1].split()[0])
        if abs(gain) < 1: break
        tmp = mp4.with_suffix(".tmp.mp4"); subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(mp4), "-c:v", "copy", "-af", f"volume={gain:.1f}dB,alimiter=limit=0.4:attack=2:release=60:level=0", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(tmp)], check=True); tmp.replace(mp4)
cols = 8; step = total / 16; th = 300 * H // W
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(mp4), "-vf", f"fps=1/{step}:start_time={step/2},scale=240:-2,tile={cols}x2", "-frames:v", "1", str(out / f"{name}_frames.jpg")])
print(f"{mp4.relative_to(ROOT)}  {total:.2f}s  {N} shots, average {total / N:.2f}s, longest {max(s['dur'] for s in E['shots']):.2f}s")
