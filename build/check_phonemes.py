# -*- coding: utf-8 -*-
"""Vowel-level check of every taught item: an IPA phoneme recogniser (wav2vec2, espeak labels) listens to each clip
and its vowels are compared with the romanisation.  Catches homograph misreadings (huna for hina, hulw for hilu)
that a letters-only transcript cannot see.   CPU is fine.   usage: python build/check_phonemes.py [--all]"""
import json, os, re, sys, warnings
warnings.filterwarnings("ignore")
import numpy as np, soundfile as sf, torch, torchaudio
from huggingface_hub import hf_hub_download
from transformers import Wav2Vec2ForCTC
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import plan, parse
from lexicon import LEX, EAR
REPO = "facebook/wav2vec2-lv-60-espeak-cv-ft"
vocab = json.load(open(hf_hub_download(REPO, "vocab.json"), encoding="utf-8")); inv = {v: k for k, v in vocab.items()}
model = Wav2Vec2ForCTC.from_pretrained(REPO).eval()
TAKES = json.load(open(os.path.join(HERE, ".cache", "ar_takes.json"))) if os.path.exists(os.path.join(HERE, ".cache", "ar_takes.json")) else {}


def ipa(path):
    x, sr = sf.read(path, dtype="float32", always_2d=True); x = torch.from_numpy(x.mean(1))
    if sr != 16000: x = torchaudio.functional.resample(x, sr, 16000)
    x = (x - x.mean()) / (x.std() + 1e-7)
    with torch.no_grad(): ids = model(x[None]).logits[0].argmax(-1).tolist()
    out, prev = [], None
    for i in ids:
        if i != prev and inv[i] not in ("<pad>", "<s>", "</s>", "<unk>", "|"): out.append(inv[i])
        prev = i
    return out


A, I, U = set("aæɑɐʌ"), set("iɪeɛɨ"), set("uʊoɔ")
def vclass_ipa(tokens):
    seq = []
    for t in tokens:
        c = t[0]
        if c in A: seq.append("A")
        elif c in I: seq.append("I")
        elif c in U: seq.append("U")
    return seq
def vclass_tl(tl):
    t = tl.lower().split("—")[0]
    t = re.sub(r"saeed", "sa'eed", t)
    seq = []
    for m in re.finditer(r"aa|ai|ee|oo|a|e|i|o|u", t):
        v = m.group(0); seq.append("A" if v in ("a", "aa") else "I" if v in ("i", "ee", "e", "ai") else "U")
    return seq


show_all = "--all" in sys.argv
chs = parse.load_all(); keys = []
for c in chs:
    for k in c["new"]:
        if k not in keys: keys.append(k)
for c in chs:
    for s in c["segs"]:
        if s.get("key") and s["key"] not in keys: keys.append(s["key"])
bad = 0; n = 0
for k in keys:
    ar, tl = LEX[k][0], LEX[k][1]; text = parse.tts_text(ar)
    voices = [(plan.EAR_VOICE[k], "n")] if k in EAR else [("hala", "s"), ("man", "n")]
    for v, pace in voices:
        v2 = plan.voice_for(v, text)
        p = os.path.join(HERE, ".cache", "ar", plan.job_key(v2, text, pace, take=TAKES.get(f"{v2}|{text}|{pace}", 0)) + ".wav")
        if not os.path.exists(p): continue
        toks = ipa(p); got, want = vclass_ipa(toks), vclass_tl(tl); n += 1
        first_ok = (not want) or (got[:1] == want[:1])
        close = first_ok and abs(len(got) - len(want)) <= max(1, len(want) // 2)
        if not close: bad += 1
        if show_all or not close:
            print(f"{'  ' if close else '??'} {k:16s} {v2:6s} {tl:28s} want {''.join(want):10s} got {''.join(got):10s} /{' '.join(toks)}/")
print(f"checked {n} clips, {bad} to look at")
