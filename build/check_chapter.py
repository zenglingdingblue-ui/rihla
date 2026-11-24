# -*- coding: utf-8 -*-
"""Cut every Arabic cue out of a finished chapter file and transcribe it: a last check on what the listener will actually hear.
usage (MLX env): python build/check_chapter.py ch01 [--words]"""
import json, subprocess, shutil, sys, tempfile, os, warnings
warnings.filterwarnings("ignore")
import numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qa import norm_ar, lev
import mlx_whisper
cid = sys.argv[1]; words = "--words" in sys.argv
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
d = json.loads(open(os.path.join(root, "data.js"), encoding="utf-8").read().split("=", 1)[1].rstrip(";\n"))
c = [x for x in d["chapters"] if x["id"] == cid][0]
src = os.path.join(root, c["words" if words else "story"]["src"]); cues = c["wcues" if words else "cues"]
raw = subprocess.run([shutil.which("ffmpeg"), "-v", "error", "-i", src, "-f", "s16le", "-ac", "1", "-ar", "16000", "-"], capture_output=True).stdout
x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768
bad = 0; n = 0
for q in cues:
    if q["k"] != "a": continue
    seg = x[int(max(0, q["a"] - 0.15) * 16000): int((q["b"] + 0.2) * 16000)]
    hyp = mlx_whisper.transcribe(seg, path_or_hf_repo="mlx-community/whisper-large-v3-turbo", language="ar", verbose=None, condition_on_previous_text=False, temperature=0.0)["text"].strip()
    a, b = norm_ar(q["ar"]), norm_ar(hyp); cer = lev(a, b) / max(1, len(a)); n += 1
    flag = cer > (0.34 if len(a) >= 6 else 0.5); bad += flag
    print(f"{'!!' if flag else '  '} {q['a']:7.2f} {q['b']-q['a']:4.2f}s {q['v']:7s} cer {cer:.2f} | {q['ar']} -> {hyp}")
print(f"{cid}: {n} arabic cues, {bad} flagged")
