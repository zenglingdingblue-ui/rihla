# -*- coding: utf-8 -*-
"""Hala's English lines -> build/.cache/en/<hash>.wav  (Breeze TTS 2 on MLX, cloned from one designed anchor clip).
Run with the MLX environment:  python build/gen_en.py [--only-missing] [--redo hash,hash]"""
import hashlib, json, os, sys, time
from pathlib import Path
import numpy as np, soundfile as sf
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import parse  # noqa: E402
from lexicon import LEX  # noqa: E402

CACHE = HERE / ".cache" / "en"; CACHE.mkdir(parents=True, exist_ok=True)
REF = str(HERE / "voices" / "hala2_anchor.wav")
REFT = (HERE / "voices" / "hala2_anchor.txt").read_text(encoding="utf-8").strip()
MODEL = "mlx-community/Breeze-TTS-2-mlx-8bit"


def key(text, take=0):
    return hashlib.sha1(f"hala2|v1|{take}|{text}".encode("utf-8")).hexdigest()[:16]


def gloss(en):
    """How Hala says an item's meaning in the review loop."""
    g = en.split(" — ")[0].replace(" / ", ", or ").strip()
    return g if g.endswith(("?", "!", ".")) else g + "."


def all_lines():
    seen, out = set(), []
    chs = parse.load_all()
    for c in chs:
        for s in c["segs"]:
            if s["t"] == "h" and s["text"] not in seen:
                seen.add(s["text"]); out.append(s["text"])
    used = [k for c in chs for k in c["new"]]
    for k in used:
        g = gloss(LEX[k][2])
        if g not in seen:
            seen.add(g); out.append(g)
    return out


def main():
    takes = {}
    tf = HERE / ".cache" / "en_takes.json"
    if tf.exists(): takes = json.loads(tf.read_text())
    lines = all_lines()
    todo = [t for t in lines if not (CACHE / f"{key(t, takes.get(t, 0))}.wav").exists()]
    print(f"english lines {len(lines)}, to synthesise {len(todo)}", flush=True)
    if not todo: return
    import mlx.core as mx
    from mlx_audio.tts import load
    try: mx.set_cache_limit(768 * 1024 * 1024)        # keep the Metal buffer cache small: 16 GB machine
    except Exception: pass
    m = load(MODEL)
    _enc, _memo = m._encode_reference, {}
    def _encode_once(ref):                       # the anchor never changes: tokenise it once, not once per line
        k = str(ref)
        if k not in _memo:
            _memo[k] = _enc(ref); mx.eval(_memo[k])
        return _memo[k]
    m._encode_reference = _encode_once
    t0 = time.time(); done_audio = 0.0
    for i, text in enumerate(todo):
        tk = takes.get(text, 0)
        k = key(text, tk)
        seed = int(k[:8], 16) % 100000
        a = np.concatenate([np.array(c.audio) for c in m.generate(text=text, ref_audio=REF, ref_text=REFT, seed=seed, max_tokens=1100)])
        tmp = CACHE / f"{k}.tmp.wav"; sf.write(tmp, a, 24000); os.replace(tmp, CACHE / f"{k}.wav")
        done_audio += len(a) / 24000
        del a
        try: mx.clear_cache()
        except Exception: pass
        if (i + 1) % 10 == 0 or i + 1 == len(todo):
            el = time.time() - t0
            print(f"  {i+1}/{len(todo)}  audio {done_audio/60:.1f} min  elapsed {el/60:.1f} min  rtf {el/max(done_audio,1e-6):.2f}", flush=True)
    idx = {t: key(t, takes.get(t, 0)) for t in lines}
    (HERE / ".cache" / "en_index.json").write_text(json.dumps(idx, ensure_ascii=False, indent=0), encoding="utf-8")


if __name__ == "__main__":
    main()
