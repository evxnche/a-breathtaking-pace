"""Writes down every word of a recording with its start and end time.  hear.py in.wav out.json [model] [start end]"""
import json, sys, time, subprocess
import soundfile as sf
from faster_whisper import WhisperModel
src, out, model = sys.argv[1], sys.argv[2], (sys.argv[3] if len(sys.argv) > 3 else "small.en")
a = float(sys.argv[4]) if len(sys.argv) > 4 else 0; b = float(sys.argv[5]) if len(sys.argv) > 5 else None
cut = out + ".16k.wav"; subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", str(a)] + (["-t", str(b - a)] if b else []) + ["-i", src, "-ac", "1", "-ar", "16000", cut], check=True)
t = time.time(); m = WhisperModel(model, device="cuda", compute_type="float16")
seg, info = m.transcribe(sf.read(cut, dtype="float32")[0], word_timestamps=True, language="en", beam_size=5, condition_on_previous_text=False)
W = [dict(w=w.word.strip(), a=round(w.start + a, 3), b=round(w.end + a, 3), p=round(w.probability, 2)) for s in seg for w in s.words]
json.dump(W, open(out, "w")); print(len(W), "words", round(time.time() - t), "s")
