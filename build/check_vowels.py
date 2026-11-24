# -*- coding: utf-8 -*-
"""First-vowel check for unvowelled homographs (hina/huna, hilu/hulw, nuss/nass, sibha/subha ...).
Measures F1/F2 of the first vowel with LPC and says which vowel it is closest to.  (PyTorch env: needs librosa)"""
import json, sys, os, warnings
warnings.filterwarnings("ignore")
import numpy as np, librosa
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import plan, parse
from lexicon import LEX
TAKES = json.load(open(os.path.join(HERE, ".cache", "ar_takes.json"))) if os.path.exists(os.path.join(HERE, ".cache", "ar_takes.json")) else {}
WANT = {"nuss": "u", "hilu": "i", "hina": "i", "sibha": "i", "tamr": "a", "gabl": "a", "abshir": "a", "tfaddal": "a", "bass": "a", "kam": "a", "marra": "a", "taarif": "a", "bard": "a" , "baarid": "a", "hala": "a", "mata": "a", "wesh": "i", "leesh": "i", "yameen": "a", "yasaar": "a"}
REF = {"i": (320, 2200), "u": (350, 950), "a": (700, 1400)}


def formants(y, sr):
    y = librosa.effects.preemphasis(y, coef=0.97)
    out = []
    n = int(0.03 * sr); hop = int(0.01 * sr)
    for i in range(0, len(y) - n, hop):
        fr = y[i:i + n] * np.hamming(n)
        if np.sqrt(np.mean(fr ** 2)) < 1e-4: continue
        a = librosa.lpc(fr, order=int(2 + sr / 1000))
        r = [z for z in np.roots(a) if np.imag(z) > 0.01]
        f = sorted(np.arctan2(np.imag(r), np.real(r)) * sr / (2 * np.pi))
        bw = [-0.5 * sr / (2 * np.pi) * np.log(np.abs(z)) for z in r]
        f = [x for x in f if 200 < x < 3500]
        if len(f) >= 2: out.append((f[0], f[1]))
    return out


def first_vowel(path):
    y, sr = librosa.load(path, sr=11025)
    f0, vf, vp = librosa.pyin(y, fmin=70, fmax=400, sr=sr, frame_length=512, hop_length=110)
    idx = np.nonzero(vf)[0]
    if len(idx) < 4: return None
    # first run of voiced frames
    runs, s = [], idx[0]
    for a, b in zip(idx, idx[1:]):
        if b != a + 1: runs.append((s, a)); s = b
    runs.append((s, idx[-1]))
    runs = [r for r in runs if r[1] - r[0] >= 4] or runs
    a, b = runs[0]; ln = b - a
    seg = y[int((a + 0.25 * ln) * 110): int((a + 0.75 * ln) * 110) + 330]
    fm = formants(seg, sr)
    if not fm: return None
    return float(np.median([x[0] for x in fm])), float(np.median([x[1] for x in fm]))


for key, want in WANT.items():
    if key not in LEX: continue
    text = parse.tts_text(LEX[key][0])
    for v, pace in (("hala", "s"), ("man", "n")):
        k = plan.job_key(v, text, pace, take=TAKES.get(f"{v}|{text}|{pace}", 0)); p = os.path.join(HERE, ".cache", "ar", k + ".wav")
        if not os.path.exists(p): continue
        fv = first_vowel(p)
        if not fv: print(f"{key:9s} {v:5s} no vowel found"); continue
        d = {vw: ((np.log(fv[0]) - np.log(r[0])) ** 2 + (np.log(fv[1]) - np.log(r[1])) ** 2) for vw, r in REF.items()}
        got = min(d, key=d.get)
        print(f"{'  ' if got == want else '??'} {key:9s} {LEX[key][0]:8s} {v:5s} F1 {fv[0]:5.0f} F2 {fv[1]:5.0f} -> /{got}/ (expect /{want}/)")
