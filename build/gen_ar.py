# -*- coding: utf-8 -*-
"""Arabic clips -> build/.cache/ar/<hash>.wav with Habibi-TTS (Saudi-specialised F5-TTS; unified model for the neighbours).
Run with the PyTorch environment:  python build/gen_ar.py [voice ...]"""
import json, os, sys, time
os.environ["PYTORCH_ENABLE_MPS_FALLBACK"] = "1"
from pathlib import Path
import soundfile as sf
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import plan  # noqa: E402

CACHE = HERE / ".cache" / "ar"; CACHE.mkdir(parents=True, exist_ok=True)
TAKES = HERE / ".cache" / "ar_takes.json"


def load_takes():
    return json.loads(TAKES.read_text()) if TAKES.exists() else {}


def take_id(takes, v, t, p):
    return takes.get(f"{v}|{t}|{p}", 0)


def main():
    only = set(sys.argv[1:])
    takes = load_takes()
    jobs = [j for j in plan.all_ar_jobs() if not only or j[0] in only]
    todo = [j for j in jobs if not (CACHE / f"{plan.job_key(*j, take=take_id(takes, *j))}.wav").exists()]
    print(f"arabic clips {len(jobs)}, to synthesise {len(todo)}", flush=True)
    if not todo: return
    import torch
    from importlib.resources import files
    from cached_path import cached_path
    from hydra.utils import get_class
    from omegaconf import OmegaConf
    from f5_tts.infer.utils_infer import load_model, load_vocoder, preprocess_ref_audio_text
    from habibi_tts.infer.utils_infer import infer_process, device
    from habibi_tts.model.utils import dialect_id_map
    cfg = OmegaConf.load(str(files("f5_tts").joinpath("configs/F5TTS_v1_Base.yaml")))
    cls = get_class(f"f5_tts.model.{cfg.model.backbone}")
    voc_name = cfg.model.mel_spec.mel_spec_type
    vocoder = load_vocoder(vocoder_name=voc_name, is_local=False, device=device)
    t0 = time.time(); n = 0
    for model_name in ("SAU", "UNI"):
        mj = [j for j in todo if plan.AR_VOICES[j[0]][0] == model_name]
        if not mj: continue
        sub = "Specialized/SAU" if model_name == "SAU" else "Unified"
        ck = str(cached_path(f"hf://SWivid/Habibi-TTS/{sub}/model_200000.safetensors"))
        vb = str(cached_path(f"hf://SWivid/Habibi-TTS/{sub}/vocab.txt"))
        model = load_model(cls, cfg.model.arch, ck, mel_spec_type=voc_name, vocab_file=vb, device=device)
        refs = {}
        for v, text, pace in mj:
            _, dia, stem = plan.AR_VOICES[v]
            if v not in refs:
                a, t = preprocess_ref_audio_text(str(HERE / "voices" / f"{stem}.wav"), (HERE / "voices" / f"{stem}.txt").read_text(encoding="utf-8").strip())
                i = sf.info(a); refs[v] = (a, t, i.frames / i.samplerate)
            a, t, rl = refs[v]
            tk = take_id(takes, v, text, pace)
            k = plan.job_key(v, text, pace, take=tk)
            torch.manual_seed((int(k[:8], 16) % 100000) + 1)
            sp = plan.spoken(v, text)
            say = sp if (tk == 0 or sp[-1] in ".؟!") else sp + "."      # re-takes: a full stop helps very short words land
            wav, sr, _ = infer_process(a, t, say, model, vocoder, mel_spec_type=voc_name, nfe_step=16 if tk == 0 else 32,
                                       cfg_strength=2.0, speed=1.0, fix_duration=rl + plan.target_seconds(text, pace),
                                       device=device, dialect_id=dialect_id_map[dia] if dia else None, show_info=lambda *a, **k: None, progress=None)
            tmp = CACHE / f"{k}.tmp.wav"; sf.write(tmp, wav, sr); os.replace(tmp, CACHE / f"{k}.wav")
            n += 1
            if n % 20 == 0 or n == len(todo):
                print(f"  {n}/{len(todo)}  elapsed {(time.time()-t0)/60:.1f} min", flush=True)
        del model
        try: torch.mps.empty_cache()
        except Exception: pass


if __name__ == "__main__":
    main()
