# -*- coding: utf-8 -*-
"""Turn build/script/chNN.txt into structured chapters.

Line types
  #! id / #title / #zh / #blurb / #zhblurb     chapter header
  H: text                    Hala speaks English
  - 0.8                      silence (seconds)
  A voice key [s|n]          Arabic item from the lexicon, said by a voice (s = slow & clear, n = natural)
  S voice [s|n]: ar | romanised | English | 中文 [| riddle]     one-off Arabic line
  Y secs [key]               the learner's turn (silence)
  N key                      marks a lexicon item as new in this chapter
"""
import glob, json, os, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from lexicon import LEX, KNOWN, NEW, EAR  # noqa: E402

VOICES = {
    "hala":   dict(name="Hala", zh="Hala 老师", g="f"),
    "lama":   dict(name="Lama", zh="Lama", g="f"),
    "woman":  dict(name="A Riyadh woman", zh="利雅得女声", g="f"),
    "jaddi":  dict(name="The old man", zh="老人", g="m"),
    "fahad":  dict(name="Abu Fahad", zh="Abu Fahad", g="m"),
    "faisal": dict(name="Faisal", zh="Faisal", g="m"),
    "man":    dict(name="A Riyadh man", zh="利雅得男声", g="m"),
    "silver": dict(name="The silversmith", zh="老银匠", g="m"),
    "man2":   dict(name="A Riyadh man", zh="利雅得男声", g="m"),
    "omar":   dict(name="Omar (Amman)", zh="Omar（安曼）", g="m"),
    "rashid": dict(name="Rashid (Dubai)", zh="Rashid（迪拜）", g="m"),
}
GAP_H, GAP_A = 0.42, 0.55


def strip_marks(s):
    return re.sub(r"[ً-ْٰـ]", "", s)


def parse_file(path):
    ch = dict(id=None, title="", zh="", blurb="", zhblurb="", segs=[], new=[])
    for ln, raw in enumerate(open(path, encoding="utf-8"), 1):
        line = raw.strip()
        if not line:
            continue
        def bad(msg):
            raise SystemExit(f"{os.path.basename(path)}:{ln}: {msg}: {line}")
        if line.startswith("#!"):
            ch["id"] = line[2:].strip(); continue
        m = re.match(r"^#(title|zh|blurb|zhblurb)\s+(.*)$", line)
        if m:
            ch[m.group(1)] = m.group(2).strip(); continue
        if line.startswith("#"):
            continue
        if line.startswith("H:"):
            ch["segs"].append(dict(t="h", text=line[2:].strip())); continue
        if line.startswith("- "):
            ch["segs"].append(dict(t="p", d=float(line[2:]))); continue
        if line.startswith("N "):
            k = line[2:].strip()
            if k not in LEX: bad("unknown key")
            if k not in ch["new"]: ch["new"].append(k)
            continue
        if line.startswith("Y "):
            parts = line.split()
            k = parts[2] if len(parts) > 2 else None
            if k and k not in LEX: bad("unknown key")
            ch["segs"].append(dict(t="y", d=float(parts[1]), key=k)); continue
        if line.startswith("A "):
            parts = line.split()
            v, k = parts[1], parts[2]
            pace = parts[3] if len(parts) > 3 else ("s" if v == "hala" else "n")
            if v not in VOICES: bad("unknown voice")
            if k not in LEX: bad("unknown key")
            ar, tl, en, zh = LEX[k]
            ch["segs"].append(dict(t="a", v=v, key=k, ar=ar, tl=tl, en=en, zh=zh, pace=pace)); continue
        if line.startswith("S "):
            head, body = line[2:].split(":", 1)
            hp = head.split()
            v = hp[0]; pace = hp[1] if len(hp) > 1 else ("s" if v == "hala" else "n")
            if v not in VOICES: bad("unknown voice")
            f = [x.strip() for x in body.split("|")]
            if len(f) < 4: bad("S needs ar | tl | en | zh")
            seg = dict(t="a", v=v, key=None, ar=strip_marks(f[0]), tl=f[1], en=f[2], zh=f[3], pace=pace)
            if len(f) > 4 and f[4] == "riddle": seg["riddle"] = True
            ch["segs"].append(seg); continue
        bad("cannot parse")
    if not ch["id"]:
        raise SystemExit(f"{path}: missing #! id")
    return ch


def load_all():
    return [parse_file(p) for p in sorted(glob.glob(str(HERE / "script" / "ch*.txt")))]


def tts_text(ar):
    """What the dialect model reads: plain letters, light punctuation."""
    t = strip_marks(ar)
    t = t.replace("…", "،").replace("!", ".").replace("؟", "؟")
    return re.sub(r"\s+", " ", t).strip()


if __name__ == "__main__":
    chs = load_all()
    en_lines, ar_jobs, total_y, words = set(), set(), 0, 0
    seen_new = []
    for c in chs:
        h = [s for s in c["segs"] if s["t"] == "h"]
        a = [s for s in c["segs"] if s["t"] == "a"]
        y = [s for s in c["segs"] if s["t"] == "y"]
        w = sum(len(s["text"].split()) for s in h)
        words += w
        for s in h: en_lines.add(s["text"])
        for s in a: ar_jobs.add((s["v"], tts_text(s["ar"]), s["pace"]))
        ysec = sum(s["d"] for s in y); total_y += ysec
        est = w / 150 * 60 + sum(1.6 for _ in a) + ysec + sum(s["d"] for s in c["segs"] if s["t"] == "p") + len(h) * GAP_H + len(a) * GAP_A
        dup = [k for k in c["new"] if k in seen_new]; seen_new += c["new"]
        print(f"{c['id']}  H {len(h):3d} ({w:4d} w)  A {len(a):3d}  Y {len(y):3d} ({ysec:5.1f}s)  new {len(c['new']):2d}  ~{est/60:4.1f} min  {c['title']}" + (f"  DUP {dup}" if dup else ""))
    used = {s["key"] for c in chs for s in c["segs"] if s.get("key")}
    print("english lines", len(en_lines), "words", words, "| arabic jobs", len(ar_jobs), "| by voice",
          {v: sum(1 for j in ar_jobs if j[0] == v) for v in VOICES})
    print("new items taught", len(seen_new), "| NEW never marked:", sorted(set(NEW) - set(seen_new)), "| EAR unmarked:", sorted(set(EAR) - set(seen_new)))
    print("lexicon keys never used:", sorted(set(LEX) - used))
