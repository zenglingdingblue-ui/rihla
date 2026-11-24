# -*- coding: utf-8 -*-
"""Shared plan: which Arabic clips exist, how long each should be, and what the word-review tracks contain."""
import hashlib, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import parse  # noqa: E402
from lexicon import LEX, EAR  # noqa: E402

# voice -> (model, dialect token for the unified model, reference clip stem in build/voices/)
AR_VOICES = {
    "hala":   ("SAU", None, "hala_ar"),
    "lama":   ("SAU", None, "lama"),
    "woman":  ("SAU", None, "woman"),
    "jaddi":  ("SAU", None, "jaddi"),
    "fahad":  ("SAU", None, "fahad"),
    "faisal": ("SAU", None, "faisal"),
    "man":    ("SAU", None, "man"),
    "silver": ("SAU", None, "silver"),
    "man2":   ("SAU", None, "silver"),      # same reference as the silversmith; used as a stand-in voice
    "omar":   ("UNI", "LEV", "omar"),
    "rashid": ("UNI", "UAE", "rashid"),
}
EAR_VOICE = {"shoo": "omar", "hallaa": "omar", "biddi": "omar", "shhaalak": "rashid", "waayid": "rashid", "heeh": "rashid"}
PACE = {"s": (0.36, 0.128, 0.85), "n": (0.30, 0.104, 0.72)}       # base seconds, seconds per letter, minimum


# isolated words that the main anonymous voice kept mispronouncing after three takes
VOICE_SWAP = {("man", "تمر"): "man2", ("man", "يمين"): "fahad", ("man", "تعبان"): "man2", ("man", "تفضل"): "man2"}

# Spelling handed to the voice model when the everyday spelling is misread (checked with a phoneme recogniser):
# a final stop steadies very short words; سيده is read "seeda" where سيدا came out as "saydan".
SAY_AS = {("hala", "سيدا"): "سيدا.", ("man", "سيدا"): "سيده", ("hala", "حلو"): "حلو.", ("man", "حلو"): "حلو.", ("omar", "شو"): "شُو"}


def spoken(voice, text):
    return SAY_AS.get((voice, text), text)


def voice_for(voice, text):
    return VOICE_SWAP.get((voice, text), voice)


def letters(s):
    return len(re.sub(r"[^ء-ي]", "", s))


def target_seconds(text, pace):
    base, per, lo = PACE[pace]
    breaks = len(re.findall(r"[،.؟!]\s+\S", text))
    return max(lo, base + per * letters(text) + 0.24 * breaks)


def job_key(voice, text, pace, take=0):
    sp = spoken(voice, text)
    salt = "" if sp == text else f"|say={sp}"
    return hashlib.sha1(f"{voice}|{text}|{pace}|v1|{take}{salt}".encode("utf-8")).hexdigest()[:16]


def words_plan(ch):
    """Review loop for one chapter: list of (kind, payload)."""
    out = []
    for k in ch["new"]:
        ar, tl, en, zh = LEX[k]
        text = parse.tts_text(ar)
        item = dict(key=k, ar=ar, tl=tl, en=en, zh=zh, text=text)
        if k in EAR:
            item["seq"] = [("gloss", None), ("a", EAR_VOICE[k], "n"), ("gap", 0.7), ("a", EAR_VOICE[k], "n")]
        else:
            item["seq"] = [("gloss", None), ("a", "hala", "s"), ("a", "man", "n"), ("you", None), ("a", "hala", "s")]
        out.append(item)
    return out


def all_ar_jobs():
    """Unique (voice, text, pace) for story + review tracks, in a stable order."""
    seen, jobs = set(), []
    def add(v, text, pace):
        j = (voice_for(v, text), text, pace)
        if j not in seen:
            seen.add(j); jobs.append(j)
    chs = parse.load_all()
    for c in chs:
        for s in c["segs"]:
            if s["t"] == "a":
                add(s["v"], parse.tts_text(s["ar"]), s["pace"])
    for c in chs:
        for it in words_plan(c):
            for step in it["seq"]:
                if step[0] == "a":
                    add(step[1], it["text"], step[2])
    return jobs


if __name__ == "__main__":
    jobs = all_ar_jobs()
    by = {}
    for v, t, p in jobs:
        by[v] = by.get(v, 0) + 1
    tot = sum(target_seconds(t, p) for v, t, p in jobs)
    print(len(jobs), "arabic clips;", by, f"; ~{tot/60:.1f} min of speech")
