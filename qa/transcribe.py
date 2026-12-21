#!/usr/bin/env python3
"""Word-timed transcript on this Mac (faster-whisper large-v3, nothing uploaded). usage: transcribe.py audio.wav out.json [language]"""
import sys, json, wave
import numpy as np
from faster_whisper import WhisperModel
m = WhisperModel("large-v3", device="cpu", compute_type="int8", local_files_only=True)
w = wave.open(sys.argv[1]); assert (w.getframerate(), w.getnchannels()) == (16000, 1), "make it 16 kHz mono first"
audio = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
seg, info = m.transcribe(audio, language=sys.argv[3] if len(sys.argv) > 3 else None, word_timestamps=True, vad_filter=True,
                         initial_prompt="Kya main actor hoon? Haan. Nahi. Marvel character hai. Am I a superhero?")
r = [{"start": round(s.start, 2), "end": round(s.end, 2), "text": s.text.strip(), "confidence": round(s.avg_logprob, 2),
      "words": [[round(w.start, 2), round(w.end, 2), w.word.strip()] for w in s.words]} for s in seg]
json.dump(r, open(sys.argv[2], "w"), ensure_ascii=False, indent=1)
for s in r: print(s["start"], s["end"], s["confidence"], s["text"])
