# -*- coding: utf-8 -*-
"""Lay every chapter on a timeline -> audio/chNN.m4a + audio/chNN-words.m4a + data.js

  python build/assemble.py            # all chapters
  python build/assemble.py ch01 ch02  # some chapters
  python build/assemble.py --allow-missing   # missing clips become silence (for layout tests)
Needs numpy, soundfile and an ffmpeg on PATH (or imageio-ffmpeg)."""
import hashlib, json, os, shutil, subprocess, sys, time
from pathlib import Path
import numpy as np, soundfile as sf
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import parse, plan  # noqa: E402
from lexicon import LEX, EAR  # noqa: E402
import gen_en  # noqa: E402

SR = 24000
EN_TEMPO = 1.0             # season 2: Hala at the model's natural pace
C_EN, C_AR, C_SLOW = HERE / ".cache" / "en", HERE / ".cache" / "ar", HERE / ".cache" / "en_slow"
C_SLOW.mkdir(parents=True, exist_ok=True)
C_ART = HERE / ".cache" / "ar_tempo"; C_ART.mkdir(parents=True, exist_ok=True)
# The dialect model speaks at natural TV pace. For a beginner every Arabic clip is slowed a little (pitch kept),
# and Hala's teaching repetitions a little more.
AR_TEMPO = {("hala", "s"): 0.80, ("hala", "n"): 0.92, ("jaddi", "n"): 0.86, ("jaddi", "s"): 0.80}
AR_TEMPO_DEFAULT = {"n": 0.92, "s": 0.82}
VERSION = (ROOT / "VERSION").read_text().strip() if (ROOT / "VERSION").exists() else "1.0.0"
ALLOW_MISSING = "--allow-missing" in sys.argv


def ffmpeg():
    exe = shutil.which("ffmpeg")
    if exe: return exe
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


FF = ffmpeg()
EN_TAKES = json.loads((HERE / ".cache" / "en_takes.json").read_text()) if (HERE / ".cache" / "en_takes.json").exists() else {}
AR_TAKES = json.loads((HERE / ".cache" / "ar_takes.json").read_text()) if (HERE / ".cache" / "ar_takes.json").exists() else {}
missing = []


def read(path):
    x, sr = sf.read(path, dtype="float32", always_2d=True)
    x = x.mean(1)
    assert sr == SR, (path, sr)
    return x


def envelope(x, win=0.005):
    n = max(1, int(SR * win)); pad = (-len(x)) % n
    a = np.abs(np.concatenate([x, np.zeros(pad, dtype=x.dtype)])).reshape(-1, n).max(axis=1)
    return np.repeat(a, n)[: len(x)]


def polish(x, target_db=-20.0, head=0.03, tail=0.10):
    """Trim silence, bring to a common loudness, tiny fades."""
    if len(x) == 0: return x
    env = envelope(x); peak = float(env.max()) or 1.0
    idx = np.nonzero(env > max(0.03 * peak, 0.004))[0]
    if len(idx) == 0: return np.zeros(0, dtype=np.float32)
    a = max(0, idx[0] - int(head * SR)); b = min(len(x), idx[-1] + int(tail * SR))
    x = x[a:b].copy(); env = env[a:b]
    active = x[env > 0.08 * peak]
    rms = float(np.sqrt(np.mean(active ** 2))) if len(active) else 0.05
    x *= min(10.0, (10 ** (target_db / 20.0)) / max(rms, 1e-4))
    pk = float(np.abs(x).max())
    if pk > 0.92: x *= 0.92 / pk
    f = int(0.008 * SR)
    if len(x) > 2 * f:
        r = np.linspace(0, 1, f, dtype=np.float32); x[:f] *= r; x[-f:] *= r[::-1]
    return x


_en, _ar = {}, {}


def en_clip(text):
    if text in _en: return _en[text]
    k = gen_en.key(text, EN_TAKES.get(text, 0)); src = C_EN / f"{k}.wav"; slow = C_SLOW / f"{k}_{EN_TEMPO}.wav"
    if not src.exists():
        missing.append(("en", text)); x = np.zeros(int(SR * max(1.0, len(text.split()) / 2.5)), dtype=np.float32)
    else:
        if not slow.exists():
            subprocess.run([FF, "-v", "error", "-y", "-i", str(src), "-af", f"atempo={EN_TEMPO}", "-ar", str(SR), "-ac", "1", str(slow)], check=True)
        x = polish(read(slow), target_db=-20.0)
    _en[text] = x
    return x


def ar_clip(voice, text, pace):
    voice = plan.voice_for(voice, text)
    j = (voice, text, pace)
    if j in _ar: return _ar[j]
    k = plan.job_key(voice, text, pace, take=AR_TAKES.get(f"{voice}|{text}|{pace}", 0)); src = C_AR / f"{k}.wav"
    if not src.exists():
        missing.append(("ar", j)); x = np.zeros(int(SR * plan.target_seconds(text, pace)), dtype=np.float32)
    else:
        f = AR_TEMPO.get((voice, pace), AR_TEMPO_DEFAULT[pace])
        raw = polish(read(src)); rate = plan.letters(text) / max(len(raw) / SR, 0.2)      # letters per second as spoken
        if rate > 12.0: f = min(f, 0.72)                                                 # rushed: give the beginner a chance
        elif rate > 9.5: f = min(f, 0.80)
        slow = C_ART / f"{k}_{f}.wav"
        if not slow.exists():
            subprocess.run([FF, "-v", "error", "-y", "-i", str(src), "-af", f"atempo={f}", "-ar", str(SR), "-ac", "1", str(slow)], check=True)
        x = polish(read(slow), target_db=-19.5 if voice == "hala" else -20.5)
    _ar[j] = x
    return x


def room_tone(n, level_db=-64.0, seed=11):
    """Very quiet, slightly dark noise under everything, so the pauses sound like a room and not like a switch."""
    rng = np.random.default_rng(seed)
    w = rng.standard_normal(n + 64).astype(np.float32)
    k = np.array([0.5, 0.3, 0.14, 0.06], dtype=np.float32)          # gentle low-pass
    y = np.convolve(w, k, mode="same")[:n]
    y *= (10 ** (level_db / 20.0)) / (float(np.sqrt(np.mean(y ** 2))) + 1e-9)
    f = int(0.4 * SR)
    if n > 2 * f:
        r = np.linspace(0, 1, f, dtype=np.float32); y[:f] *= r; y[-f:] *= r[::-1]
    return y


class Timeline:
    def __init__(self):
        self.parts, self.cues, self.t = [np.zeros(int(0.6 * SR), dtype=np.float32)], [], 0.6

    def add(self, x, cue=None, gap=0.0):
        d = len(x) / SR
        if cue is not None:
            cue = dict(a=round(self.t, 2), b=round(self.t + d, 2), **cue); self.cues.append(cue)
        self.parts.append(x); self.t += d
        if gap > 0: self.silence(gap)
        return cue

    def silence(self, d, cue=None):
        if cue is not None: self.cues.append(dict(a=round(self.t, 2), b=round(self.t + d, 2), **cue))
        self.parts.append(np.zeros(int(d * SR), dtype=np.float32)); self.t += d

    def audio(self, tail=1.4):
        x = np.concatenate(self.parts + [np.zeros(int(tail * SR), dtype=np.float32)])
        return x + room_tone(len(x))


def a_cue(v, ar, tl, en, zh, key=None, riddle=False):
    c = dict(k="a", v=v, ar=ar, tl=tl, en=en, zh=zh)
    if key: c["key"] = key
    if riddle: c["r"] = 1
    return c


def gap_after(text, nxt):
    """A breath after each of Hala's lines: not the same length every time."""
    g = parse.GAP_H
    t = text.rstrip()
    if t.endswith("…"): g += 0.30
    elif t.endswith("?"): g += 0.16
    if len(t.split()) <= 3: g -= 0.08
    if nxt is not None and nxt["t"] == "a": g += 0.10          # a beat before the Arabic
    if nxt is not None and nxt["t"] == "y": g -= 0.12          # the silence that follows is his
    g += ((int(hashlib.sha1(t.encode("utf-8")).hexdigest()[:4], 16) % 100) / 100.0 - 0.5) * 0.14
    return max(0.22, g)


def build_story(ch):
    T = Timeline()
    segs = ch["segs"]
    for i, s in enumerate(segs):
        nxt = segs[i + 1] if i + 1 < len(segs) else None
        if s["t"] == "h":
            T.add(en_clip(s["text"]), dict(k="h", x=s["text"]), gap=gap_after(s["text"], nxt))
        elif s["t"] == "a":
            T.add(ar_clip(s["v"], parse.tts_text(s["ar"]), s["pace"]), a_cue(s["v"], s["ar"], s["tl"], s["en"], s["zh"], s.get("key"), s.get("riddle")), gap=parse.GAP_A)
        elif s["t"] == "y":
            c = dict(k="y"); 
            if s.get("key"): c["key"] = s["key"]
            T.silence(s["d"], c); T.silence(0.15)
        elif s["t"] == "p":
            T.silence(s["d"])
    return T


def build_words(ch):
    T = Timeline(); spans = {}
    for it in plan.words_plan(ch):
        start = T.t; last = None
        for step in it["seq"]:
            if step[0] == "gloss":
                g = gen_en.gloss(it["en"]); T.add(en_clip(g), dict(k="h", x=g), gap=0.4)
            elif step[0] == "a":
                last = ar_clip(step[1], it["text"], step[2])
                T.add(last, a_cue(step[1], it["ar"], it["tl"], it["en"], it["zh"], it["key"]), gap=0.55)
            elif step[0] == "you":
                d = float(np.clip((len(last) / SR if last is not None else 1.5) * 1.25 + 1.3, 2.6, 6.5))
                T.silence(d, dict(k="y", key=it["key"])); T.silence(0.15)
            elif step[0] == "gap":
                T.silence(step[1])
        spans[it["key"]] = [round(start, 2), round(T.t, 2)]
        T.silence(1.1)
    return T, spans


def encode(x, out, title, track, kbps=56):
    tmp = HERE / ".cache" / "tmp.wav"
    sf.write(tmp, np.clip(x, -1, 1), SR, subtype="PCM_16")
    for codec in ("aac_at", "aac"):
        r = subprocess.run([FF, "-v", "error", "-y", "-i", str(tmp), "-c:a", codec, "-b:a", f"{kbps}k", "-ar", str(SR), "-ac", "1",
                            "-metadata", f"title={title}", "-metadata", "artist=Hala", "-metadata", "album=Rihla Saeeda 2",
                            "-metadata", f"track={track}", "-movflags", "+faststart", str(out)], capture_output=True)
        if r.returncode == 0 and out.exists() and out.stat().st_size > 2000:
            return codec
    raise RuntimeError(r.stderr.decode())


def track_info(path, samples):
    b = path.read_bytes()
    return dict(src=f"audio/{path.name}", dur=round(len(samples) / SR, 2), bytes=len(b), v=hashlib.sha1(b).hexdigest()[:10])


def main():
    chs = parse.load_all()
    only = [a for a in sys.argv[1:] if not a.startswith("--")]
    (ROOT / "audio").mkdir(exist_ok=True)
    prev = {}
    dj = ROOT / "data.js"
    if dj.exists():
        try: prev = {c["id"]: c for c in json.loads(dj.read_text(encoding="utf-8").split("=", 1)[1].rstrip(";\n"))["chapters"]}
        except Exception: prev = {}
    out, used = [], set()
    for n, ch in enumerate(chs, 1):
        for s in ch["segs"]:
            if s.get("key"): used.add(s["key"])
        used.update(ch["new"])
        if only and ch["id"] not in only and ch["id"] in prev:
            out.append(prev[ch["id"]]); continue
        T = build_story(ch); x = T.audio()
        p = ROOT / "audio" / f"{ch['id']}.m4a"; codec = encode(x, p, f"{n}. {ch['title']}", n)
        W, spans = build_words(ch); w = W.audio(tail=0.8)
        pw = ROOT / "audio" / f"{ch['id']}-words.m4a"; encode(w, pw, f"{n}. {ch['title']} · words", n)
        out.append(dict(id=ch["id"], n=n, title=ch["title"], zh=ch["zh"], blurb=ch["blurb"], zhblurb=ch["zhblurb"],
                        story=track_info(p, x), words=track_info(pw, w), cues=T.cues, wcues=W.cues, wspans=spans, new=ch["new"]))
        print(f"{ch['id']}  story {len(x)/SR/60:5.2f} min {p.stat().st_size/1e6:4.1f} MB | words {len(w)/SR/60:4.2f} min | {codec} | {ch['title']}", flush=True)
    data = dict(version=VERSION, built=time.strftime("%Y-%m-%d"),
                voices={k: dict(name=v["name"], zh=v["zh"]) for k, v in parse.VOICES.items()},
                lex={k: list(LEX[k]) for k in sorted(used)}, ear=sorted(EAR), chapters=out)
    dj.write_text("window.RIHLA=" + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")
    tot = sum(c["story"]["dur"] for c in out); size = sum(c["story"]["bytes"] + c["words"]["bytes"] for c in out)
    print(f"total story {tot/60:.1f} min, all audio {size/1e6:.1f} MB, missing clips {len(missing)}")
    if missing and not ALLOW_MISSING:
        for m in missing[:20]: print("  MISSING", m)
        raise SystemExit("some clips are missing (use --allow-missing for a layout test)")


if __name__ == "__main__":
    main()
