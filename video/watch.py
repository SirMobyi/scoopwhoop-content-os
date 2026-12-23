#!/usr/bin/env python3
"""Watch a video so Claude can talk about what is in it. Everything runs on this Mac; nothing is uploaded.

usage: .venv/bin/python video/watch.py clip.mp4 [--every SECONDS] [--from S] [--to S] [--lang hi] [--model NAME] [--no-speech] [--out DIR]

Writes to out/watch/<name>/ (or --out):
  sheet_01.jpg ...   frames in order, each stamped with its time
  watch.json         size, length, cut times, loudness, silences and a word-timed transcript
and prints a short summary. Speech uses whisper-cli with a multilingual model already on the machine (fast, rough on
Hinglish), otherwise faster-whisper large-v3 if that is here. It never downloads a model on its own.
--model large-v3 is the careful, slow choice: use it before any spoken word goes on screen. --model small fetches
faster-whisper's small model (about 460 MB, once). It hears words, not music or effects; use earshot for those.
Cuts are found from sudden picture changes, so a dissolve is missed and a flash can count as a cut.
"""
import argparse, json, math, os, pathlib, re, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont
ROOT = pathlib.Path(__file__).resolve().parent.parent
run = lambda *c: subprocess.run([str(x) for x in c], capture_output=True, text=True)
stamp = lambda t: f"{int(t // 60)}:{t % 60:04.1f}"

def probe(src):
    r = run("ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", src)
    if r.returncode: sys.exit(f"cannot open {src}: {r.stderr.strip()}")
    d = json.loads(r.stdout); v = next((s for s in d["streams"] if s["codec_type"] == "video" and not s.get("disposition", {}).get("attached_pic")), None)
    if not v: sys.exit(f"{src} has no picture")
    w, h = v["width"], v["height"]
    rot = next((abs(int(x.get("rotation", 0))) for x in v.get("side_data_list", []) if "rotation" in x), 0)
    if rot in (90, 270): w, h = h, w
    n, m = map(int, v["avg_frame_rate"].split("/"))
    return {"width": w, "height": h, "fps": round(n / m, 3) if m else None, "duration": round(float(d["format"]["duration"]), 2),
            "has_audio": any(s["codec_type"] == "audio" for s in d["streams"])}

def sheets(src, out, info, a, b, every):
    wide = info["width"] >= info["height"]; W = 420 if wide else 270; H = round(W * info["height"] / info["width"]); cols = 4 if wide else 6; rows = 4 if wide else 3
    font = ImageFont.load_default(size=20); made = []
    with tempfile.TemporaryDirectory() as t:
        r = run("ffmpeg", "-v", "error", "-ss", a, "-t", b - a, "-i", src, "-vf", f"fps=1/{every}:round=up:start_time=0,scale={W}:{H}", "-q:v", 3, f"{t}/%05d.jpg")
        fr = sorted(pathlib.Path(t).glob("*.jpg"))
        if not fr: sys.exit(f"no frames came out: {r.stderr.strip()}")
        fr = [f for i, f in enumerate(fr) if a + i * every < b]
        for k in range(0, len(fr), cols * rows):
            part = fr[k:k + cols * rows]; S = Image.new("RGB", (cols * (W + 6), math.ceil(len(part) / cols) * (H + 6)), "#222"); d = ImageDraw.Draw(S)
            for i, f in enumerate(part):
                x, y = i % cols * (W + 6), i // cols * (H + 6); S.paste(Image.open(f), (x, y)); s = stamp(a + (k + i) * every)
                d.rectangle([x, y, x + d.textlength(s, font=font) + 12, y + 28], fill="black"); d.text((x + 6, y + 2), s, fill="#ffe600", font=font)
            p = out / f"sheet_{len(made) + 1:02d}.jpg"; S.save(p, quality=88); made.append(str(p))
    return made

def cuts(src, a, b):
    e = run("ffmpeg", "-hide_banner", "-nostats", "-ss", a, "-t", b - a, "-i", src, "-an", "-vf", "scale=320:-2,select='gt(scene,0.3)',showinfo", "-f", "null", "-").stderr
    return [round(a + float(x), 2) for x in re.findall(r"pts_time:([\d.]+)", e)]

def sound(src, a, b):
    e = run("ffmpeg", "-hide_banner", "-nostats", "-ss", a, "-t", b - a, "-i", src, "-vn", "-af", "silencedetect=n=-45dB:d=0.7,ebur128=peak=true:framelog=quiet", "-f", "null", "-").stderr
    g = lambda p: (float(m[-1]) if (m := re.findall(p, e)) else None)
    st, en = re.findall(r"silence_start: (-?[\d.]+)", e), re.findall(r"silence_end: ([\d.]+)", e)
    return {"loudness_lufs": g(r"I:\s+(-?[\d.]+) LUFS"), "peak_dbfs": g(r"Peak:\s+(-?[\d.]+) dBFS"),
            "silences": [[round(a + max(0, float(s)), 2), round(a + float(en[i]), 2) if i < len(en) else b] for i, s in enumerate(st)]}

def ggml():
    """a multilingual whisper.cpp model on this machine: $WHISPER_CPP_MODEL, or the best one in the usual folders"""
    if os.environ.get("WHISPER_CPP_MODEL"): return pathlib.Path(os.environ["WHISPER_CPP_MODEL"]).expanduser()
    h, rank = pathlib.Path.home(), ["large-v3-turbo", "small", "medium", "base"]
    f = [p for d in (h / ".cache/hyperframes/whisper/models", h / ".cache/whisper.cpp", h / "whisper.cpp/models", pathlib.Path("/opt/homebrew/share/whisper-cpp"))
         for p in d.glob("ggml-*.bin") if p.stem[5:] in rank]
    return min(f, key=lambda p: rank.index(p.stem[5:]), default=None)

def lines(words):
    """group (start, end, word, certainty) into lines at pauses, sentence ends or 14 words"""
    out, cur = [], []
    for w in words:
        if cur and (w[0] - cur[-1][1] > .6 or len(cur) >= 14 or cur[-1][2][-1:] in ".?!।"): out.append(cur); cur = []
        cur.append(w)
    return [{"start": c[0][0], "end": c[-1][1], "text": " ".join(w[2] for w in c), "certainty": round(sum(w[3] for w in c) / len(c), 2),
             "words": [list(w[:3]) for w in c]} for c in out + [cur] if c]

def speech(src, a, b, lang, name):
    cpp = ggml() if name == "auto" and shutil.which("whisper-cli") else None
    if cpp and cpp.exists():
        with tempfile.TemporaryDirectory() as t:
            run("ffmpeg", "-v", "error", "-ss", a, "-t", b - a, "-i", src, "-vn", "-ac", 1, "-ar", 16000, f"{t}/a.wav")
            r = run("whisper-cli", "-m", cpp, "-f", f"{t}/a.wav", "-l", lang or "auto", "-ml", 1, "-sow", "-ojf", "-of", f"{t}/a", "-np")
            if r.returncode or not os.path.exists(f"{t}/a.json"): return {"error": "whisper-cli failed: " + r.stderr.strip()[-300:]}
            d = json.loads(pathlib.Path(f"{t}/a.json").read_text(errors="replace"))
        ws = []
        for x in d["transcription"]:
            p = [k["p"] for k in x["tokens"] if not k["text"].startswith("[_")]
            if x["text"].strip(): ws.append((round(a + x["offsets"]["from"] / 1000, 2), round(a + x["offsets"]["to"] / 1000, 2), x["text"].strip(), sum(p) / len(p) if p else 0))
        return {"engine": f"whisper-cli, {cpp.stem[5:]}", "rough": True, "language": d["result"]["language"], "lines": lines(ws)}
    import numpy as np
    from faster_whisper import WhisperModel
    try: m = WhisperModel("large-v3" if name == "auto" else name, device="cpu", compute_type="int8", local_files_only=name == "auto")
    except Exception as e: return {"error": f"no speech model could be loaded ({type(e).__name__}). To fetch a small one, about 460 MB, run again with --model small"}
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a), "-t", str(b - a), "-i", str(src), "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout
    seg, inf = m.transcribe(np.frombuffer(pcm, np.float32), language=lang, word_timestamps=True, vad_filter=True)   # own reader: faster-whisper's breaks on some PyAV versions
    ws = [(round(a + float(x.start), 2), round(a + float(x.end), 2), x.word.strip(), float(x.probability)) for s in seg for x in s.words]
    return {"engine": "faster-whisper, " + ("large-v3" if name == "auto" else name), "rough": name not in ("auto", "large-v3"), "language": inf.language, "lines": lines(ws)}

def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("video"); p.add_argument("--every", type=float); p.add_argument("--from", dest="a", type=float, default=0); p.add_argument("--to", dest="b", type=float)
    p.add_argument("--lang"); p.add_argument("--model", default="auto"); p.add_argument("--no-speech", action="store_true"); p.add_argument("--out")
    o = p.parse_args(); src = pathlib.Path(o.video).expanduser(); src.exists() or sys.exit(f"no such file: {src}")
    info = probe(src); a, b = max(0, o.a), min(o.b or info["duration"], info["duration"])
    if a >= b: sys.exit(f"--from {a} is past the end ({b} s)")
    every = o.every or max(.5, round((b - a) / 48 * 2) / 2)   # about 48 frames whatever the length
    out = pathlib.Path(o.out) if o.out else ROOT / "out" / "watch" / src.stem; out.mkdir(parents=True, exist_ok=True)
    for f in out.glob("sheet_*.jpg"): f.unlink()
    with ThreadPoolExecutor() as ex:
        fs, fc = ex.submit(sheets, src, out, info, a, b, every), ex.submit(cuts, src, a, b)
        fa = ex.submit(sound, src, a, b) if info["has_audio"] else None
        ft = ex.submit(speech, src, a, b, o.lang, o.model) if info["has_audio"] and not o.no_speech else None
        sh, cu, au, sp = fs.result(), fc.result(), fa and fa.result(), ft and ft.result()
    n = len(cu) + 1
    r = {"file": str(src), "watched": [a, b], **info, "frame_every_s": every, "sheets": sh, "cuts": cu, "shots": n, "average_shot_s": round((b - a) / n, 2), "sound": au, "speech": sp}
    (out / "watch.json").write_text(json.dumps(r, ensure_ascii=False, indent=1))
    print(f"{src.name}: {info['width']}x{info['height']}, {info['fps']} fps, {info['duration']} s" + ("" if (a, b) == (0, info["duration"]) else f" (watched {a}-{b} s)"))
    print(f"{n} shot{'s' * (n > 1)}, {r['average_shot_s']} s on average; cuts at {', '.join(stamp(c) for c in cu[:20]) or 'none found'}{' ...' if n > 21 else ''}")
    print("no sound track" if not au else f"loudness {au['loudness_lufs']} LUFS, peak {au['peak_dbfs']} dBFS, {len(au['silences'])} silent gaps")
    if sp and "error" in sp: print("speech:", sp["error"])
    elif sp:
        print(f"speech: {sp['language']}, {sp['engine']}, {len(sp['lines'])} lines" + (" (rough: check by ear or with --model large-v3 before using any word on screen)" if sp["rough"] else ""))
        for l in sp["lines"][:40]: print(f"  {stamp(l['start'])}  {l['text']}" + ("   [unsure]" if l["certainty"] < .5 else ""))
        if len(sp["lines"]) > 40: print(f"  ... {len(sp['lines']) - 40} more in watch.json")
    print("look at:", *sh, sep="\n  ")
if __name__ == "__main__": main()
