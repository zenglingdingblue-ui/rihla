# -*- coding: utf-8 -*-
"""Listen back to every synthesised clip with Whisper and flag the ones that do not say what the script says.

  python build/qa.py en            # check Hala's English lines
  python build/qa.py ar            # check the Arabic clips
  python build/qa.py ar --bump     # ...and schedule a new take for every flagged clip (then rerun gen_ar.py)
Run with the MLX environment (mlx-whisper). Results: build/.cache/qa_en.json / qa_ar.json"""
import json, os, re, sys, warnings
warnings.filterwarnings("ignore")
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import plan, gen_en  # noqa: E402
MODEL = "mlx-community/whisper-large-v3-turbo"
C = HERE / ".cache"


def lev(a, b):
    if a == b: return 0
    prev = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        curr = [i]
        for j, y in enumerate(b, 1):
            curr.append(min(prev[j] + 1, curr[j - 1] + 1, prev[j - 1] + (x != y)))
        prev = curr
    return prev[-1]


NAMES = r"\b(hala|hela|halla|saeed|said|sayeed|sa'id|sayid|saïd|abu|fahad|fahd|faisal|faysal|lama|llama|omar|rashid|rasheed|riyadh|amman|dubai|abu dhabi|mm+|hm+|oh|ah|ha)\b"
NUMS = r"\b(\d+|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|fourteen|nineteen|twenty|thirty|forty|fifty|hundred|sixty|eighty)\b"


def norm_en(s):
    s = s.lower().replace("’", "'").replace("-", " ")
    s = re.sub(NAMES, " ", s); s = re.sub(NUMS, " ", s)
    s = re.sub(r"[^a-z' ]", " ", s)
    s = re.sub(r"\b(okay|ok)\b", "ok", s)
    return s.split()


def norm_ar(s):
    s = re.sub(r"[ً-ْٰـ]", "", s)
    s = re.sub(r"[أإآ]", "ا", s).replace("ى", "ي").replace("ة", "ه").replace("ؤ", "و").replace("ئ", "ي")
    s = re.sub(r"[قغجك]", "ق", s)        # Riyadh g: Whisper spells it four ways
    s = s.replace("ذ", "د").replace("ظ", "ض").replace("ث", "ت")
    return re.sub(r"[^ء-ي]", "", s)


def transcribe(path, lang):
    import mlx_whisper
    r = mlx_whisper.transcribe(str(path), path_or_hf_repo=MODEL, language=lang, verbose=None, condition_on_previous_text=False, temperature=0.0)
    return r["text"].strip()


def dur(path):
    import soundfile as sf
    i = sf.info(str(path)); return i.frames / i.samplerate


def qa_en(bump):
    takes_p = C / "en_takes.json"; takes = json.loads(takes_p.read_text()) if takes_p.exists() else {}
    res_p = C / "qa_en.json"; res = json.loads(res_p.read_text()) if res_p.exists() else {}
    flagged = []
    lines = gen_en.all_lines()
    for n, text in enumerate(lines, 1):
        tk = takes.get(text, 0); k = gen_en.key(text, tk); p = C / "en" / f"{k}.wav"
        if not p.exists(): continue
        if k not in res:
            hyp = transcribe(p, "en"); a, b = norm_en(text), norm_en(hyp)
            wer = lev(a, b) / max(1, len(a)); d = dur(p); wps = len(text.split()) / max(d, 0.1)
            res[k] = dict(text=text, hyp=hyp, wer=round(wer, 3), dur=round(d, 2), wps=round(wps, 2), take=tk)
            if n % 50 == 0: res_p.write_text(json.dumps(res, ensure_ascii=False, indent=0)); print("  ..", n, flush=True)
        r = res[k]
        bad = (r["wer"] > 0.2 and len(norm_en(text)) >= 4) or (r["wer"] > 0.5) or r["wps"] > 4.3 or r["wps"] < 0.9
        if bad: flagged.append((k, r))
    res_p.write_text(json.dumps(res, ensure_ascii=False, indent=0))
    print(f"english: checked {sum(1 for t in lines if gen_en.key(t, takes.get(t, 0)) in res)}/{len(lines)}, flagged {len(flagged)}")
    for k, r in flagged:
        print(f"  wer {r['wer']:.2f} wps {r['wps']:.1f} take {r['take']} | {r['text'][:70]!r} -> {r['hyp'][:70]!r}")
        if bump and r["take"] < 3: takes[r["text"]] = r["take"] + 1
    if bump: takes_p.write_text(json.dumps(takes, ensure_ascii=False, indent=0)); print("scheduled new takes; rerun gen_en.py")


def qa_ar(bump):
    takes_p = C / "ar_takes.json"; takes = json.loads(takes_p.read_text()) if takes_p.exists() else {}
    res_p = C / "qa_ar.json"; res = json.loads(res_p.read_text()) if res_p.exists() else {}
    best_p = C / "ar_best.json"; best = json.loads(best_p.read_text()) if best_p.exists() else {}
    flagged, n_ok = [], 0
    jobs = plan.all_ar_jobs()
    for n, (v, text, pace) in enumerate(jobs, 1):
        jid = f"{v}|{text}|{pace}"; tk = takes.get(jid, 0); k = plan.job_key(v, text, pace, take=tk); p = C / "ar" / f"{k}.wav"
        if not p.exists(): continue
        if k not in res:
            hyp = transcribe(p, "ar"); a, b = norm_ar(text), norm_ar(hyp)
            cer = lev(a, b) / max(1, len(a)); d = dur(p)
            res[k] = dict(job=jid, hyp=hyp, cer=round(cer, 3), dur=round(d, 2), take=tk, n=len(a))
            if n % 50 == 0: res_p.write_text(json.dumps(res, ensure_ascii=False, indent=0)); print("  ..", n, flush=True)
        r = res[k]
        if jid not in best or r["cer"] < best[jid]["cer"]: best[jid] = dict(cer=r["cer"], take=tk)
        lim = 0.34 if r["n"] >= 6 else 0.5
        if r["cer"] > lim: flagged.append((jid, r))
        else: n_ok += 1
    res_p.write_text(json.dumps(res, ensure_ascii=False, indent=0)); best_p.write_text(json.dumps(best, ensure_ascii=False, indent=0))
    print(f"arabic: ok {n_ok}, flagged {len(flagged)} of {len(jobs)}")
    for jid, r in flagged:
        print(f"  cer {r['cer']:.2f} take {r['take']} | {jid} -> {r['hyp']!r}")
        if bump:
            if r["take"] < 3: takes[jid] = r["take"] + 1
            else: takes[jid] = best[jid]["take"]          # give up: keep the best take we heard
    if bump: takes_p.write_text(json.dumps(takes, ensure_ascii=False, indent=0)); print("scheduled new takes; rerun gen_ar.py")


if __name__ == "__main__":
    which = sys.argv[1]; bump = "--bump" in sys.argv
    (qa_en if which == "en" else qa_ar)(bump)
