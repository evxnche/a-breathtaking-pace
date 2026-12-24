"""Keeps the short stretches of archive film the scenes use in a small form.
clips.py pack clips_folder small_folder      clips/*.npy (raw pictures) -> small/*.mkv
clips.py unpack small_folder clips_folder    and back again, ready for engine.py"""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
mode, src, dst = sys.argv[1:4]; os.makedirs(dst, exist_ok=True)
def pack(n):
    x = np.load(f"{src}/{n}", mmap_mode="r"); fps = json.load(open(f"{src}/{n}.json")); k, h, w, _ = x.shape
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(fps), "-i", "-", "-c:v", "libx264rgb", "-preset", "medium", "-crf", "9", "-threads", "4", "-metadata", f"title={fps!r}", f"{dst}/{n[:-4]}.mkv"], input=x.tobytes(), check=True); return n
def unpack(n):
    f = f"{src}/{n}"; q = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=width,height:format_tags=title", "-of", "json", f], capture_output=True, check=True).stdout); w, h = q["streams"][0]["width"], q["streams"][0]["height"]
    d = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout; np.save(f"{dst}/{n[:-4]}.npy", np.frombuffer(d, np.uint8).reshape(-1, h, w, 3)); json.dump(float(q["format"]["tags"]["title"]), open(f"{dst}/{n[:-4]}.npy.json", "w")); return n
F = sorted(f for f in os.listdir(src) if f.endswith(".npy" if mode == "pack" else ".mkv"))
with ThreadPoolExecutor(4) as ex: done = list(ex.map(pack if mode == "pack" else unpack, F))
print(mode, len(done), "stretches;", round(sum(os.path.getsize(f"{dst}/{f}") for f in os.listdir(dst)) / 1e6), "MB in", dst)
