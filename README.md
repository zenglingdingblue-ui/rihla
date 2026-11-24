# Rihla Saeeda · رحلة سعيدة

A story in twelve chapters that teaches beginner **Saudi (Riyadh) Arabic** by ear.
Put your headphones in, press play, and Hala does the rest.

**Open the app:** https://zenglingdingblue-ui.github.io/rihla/

*Rihla sa'eeda* means "have a happy journey". It is also, word for word, "Saeed's journey".

## What it is

- **One listener, one teacher.** Hala is from Riyadh. She used to read the night programme on the radio, she does not
  like landing, and so she talks. She speaks English; every Arabic word is said in Saudi dialect.
- **A story, not a word list.** A night flight into Riyadh, a string of amber prayer beads left on a seat, and one
  sentence the listener cannot understand. Riyadh, Amman, Dubai and back, in time for Thursday.
- **Twelve chapters of 9 to 12 minutes**, about 2 hours in all. Each one teaches a handful of new words, brings
  earlier ones back at spaced intervals, and leaves silence for the listener to answer under his breath.
- **About 80 new words and phrases** on top of the ~40 from the learner's own beginner class, all recycled in the story.
- **House rules** carried over from that class: one word plus one very short phrase; masculine forms only; street
  words over textbook words; explanations in English. Amman and Dubai variants are for the ear only.

| Screen | What it does |
| --- | --- |
| **故事 / Story** | Twelve chapters, one tap, continuous play. Works with the screen locked; the lock screen shows the current word. Sentence-level skip, replay, speed, sleep timer, synced transcript. |
| **词卡 / Words** | Every new item by chapter. Tap one to hear Hala (slow), then a Riyadh voice. "Loop all" plays only the words, no story. |
| **关于 / About** | Who Hala is, how to use it on a plane, storage. |

## Use it on a plane

1. Open the link once while online and tap **全部下载** (about 58 MB). Wait for **✓ 已离线可用**.
2. iPhone: Share → **Add to Home Screen**. Android: menu → **Install app**.
3. No account, no server, no tracking. Everything lives on the phone.

## How the voices are made (and what they are not)

Nothing here is a recording of a real person speaking these lines. All audio is synthesised locally.

- **Hala's English** is [Breeze TTS 2](https://huggingface.co/BreezeBlue/Breeze-TTS-2) (MLX build). Her voice was
  *designed* from a text description, then every line was cloned from that one designed sample. No human voice was used.
- **Arabic** is [Habibi-TTS](https://github.com/SWivid/Habibi-TTS), the Saudi-specialised checkpoint (`Specialized/SAU`),
  with plain dialect spelling. The Amman and Dubai guests use the unified checkpoint with its Levantine and Emirati tags.
- **Hala's Arabic** uses her own designed voice as the reference. **The supporting cast** uses short reference clips of
  Najdi speakers from the public [SADA](https://www.kaggle.com/datasets/sdaiancai/sada2022) corpus (Saudi Data and AI
  Authority, CC BY-NC-SA 4.0), as redistributed in the Habibi benchmark and `AhmedEladl/sada2022-Najdi-Clean`.
  The reference clips themselves are not in this repository.
- **Checked by machine, not by a native ear.** Every clip was transcribed back with Whisper and re-taken when the
  transcript did not match (319 of 321 Arabic clips match letter for letter; the other two were inspected). Each
  finished chapter was then cut up and transcribed again. A phoneme recogniser was used to catch unvowelled words read
  with the wrong vowel, and a handful of clips were hand-picked from alternative takes or given a steadier spelling
  (`SAY_AS` in `build/plan.py`). A published dialect-vs-MSA classifier (`nsa01n/najdi-classifier`, validated against
  a native Najdi listener at system level) gives the 118 multi-word Saudi phrases in this build a mean of 0.78
  (cast voices 0.80 to 0.92, Hala's own synthetic voice 0.69). On a ten-phrase comparison the Microsoft Edge `ar-SA`
  voices used in the previous app scored 0.29 and 0.39; real Najdi recordings score about 0.83. All Arabic clips are
  slowed a little without changing pitch, Hala's teaching repetitions a little more. A Saudi teacher should still
  have the last word on any item.
- **Dialect notes.** Romanisation follows Riyadh speech where it differs from the textbook (`baiti baitik`,
  `indina`, g for ق). The voices sometimes go further than the romanisation, as real speakers do: `mita` for متى,
  `yimeen` for يمين, `isaar` for يسار.

**Licences.** Code in this repository: MIT. Generated audio: personal, educational, non-commercial use only, because
Breeze TTS 2 (BreezeBlue Research and Non-Commercial License), the Habibi SAU checkpoint and SADA (CC BY-NC-SA 4.0)
are all non-commercial. Do not sell or repackage the audio.

## Rebuild

Everything teachable lives in `build/lexicon.py` (the words) and `build/script/chNN.txt` (every line Hala says).

```bash
# English lines (Apple Silicon, Python 3.11):   pip install mlx-audio soundfile numpy
python build/gen_en.py
# Arabic clips (PyTorch):                        pip install habibi-tts "torch==2.8.0" "torchaudio==2.8.0"
python build/gen_ar.py
# listen back with Whisper and re-take what is wrong:   pip install mlx-whisper
python build/qa.py ar --bump && python build/gen_ar.py
python build/qa.py en --bump && python build/gen_en.py
# lay out the chapters, encode, write data.js
python build/assemble.py
```

Reference clips go in `build/voices/` (`<voice>.wav` + `<voice>.txt`); see `build/plan.py` for the voice table.
Bump `VERSION` and the cache name in `sw.js`, commit, push. GitHub Pages serves the `main` branch.

## Honest notes

- The story mentions real places and a few things that were true in late 2026 (Riyadh Season, the Riyadh Metro, the
  new passenger train between Dubai and Abu Dhabi). It is fiction; the people in it are invented.
- Romanisation is a listening aid in the learner's class style, not a strict transcription.
- Isolated one-syllable words are the hardest thing for this kind of voice model. They were each checked, but if one
  sounds odd, trust the longer phrase next to it.
