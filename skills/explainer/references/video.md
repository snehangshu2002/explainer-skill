# Video: a narrated explainer, made with cinematic-film

The film engine is the **cinematic-film** skill (github.com/Moh4696/cinematic-skill, MIT). It renders a camera moving over a board of cards, numbers and arrows, with every hit timed to a spoken word. This file says how an explainer uses it. For engine details, read cinematic-film's own `SKILL.md` and its `references/` (story, film, voice, sound). Do not copy them here.

## Contents
1. Setup
2. The explainer film shape
3. Narration in STE-lite
4. From a diagram sheet to a film
5. Pipeline, with the gates
6. Voice choices
7. Known issues

## 1. Setup

```bash
python <explainer>/scripts/find_film.py            # finds cinematic-film and runs its check_setup.py
python <explainer>/scripts/find_film.py --install  # only after the user says yes: clones it, pip installs skia-python etc.
python <explainer>/scripts/find_film.py --path     # the folder, for the commands below ($FILM)
```

Needs Python 3.9+, `skia-python numpy pillow` (scipy optional) and ffmpeg. `check_setup.py` says "no local voice" on Windows: ignore it, `scripts/tts.py` supplies the Windows voice.

Use `python` on Windows where the film docs say `python3`.

## 2. The explainer film shape

Use cinematic-film's **Explainer** shape (its `references/story.md`):

1. **The question** (1 line), the way a curious person asks it.
2. **Steps** (one card each), in the order things happen. Arrows draw on between them.
3. **The surprise:** the counter-intuitive fact (often a number: use a `Counter`).
4. **Close:** the answer to the question in one sentence, while the camera pulls back to the whole board.

Length: 20 to 40 s for one idea (5 to 9 lines), 60 to 90 s for a topic (150 to 230 words). Look: `studio` (light, cards) by default; `blueprint` for engineering and science; `paper` for gentle topics; `night` for tech.

## 3. Narration in STE-lite

Narration is the strongest place for STE-lite, because a listener cannot re-read.

- One idea per line, 4 to 18 words. Simple present tense. Active voice.
- One term per thing, the same term every time. Define a new term in the line that first uses it.
- `spoken` is what the voice says: numbers and abbreviations as words ("twenty", "A S D S T E one hundred"). `text` keeps digits for captions.
- Do not type on screen the exact words the narrator says (cinematic-film rule 3). Show the key term or number instead.
- Every fact gets a `fact_notes` entry with its source. The user approves them at the first gate.
- Run `python <explainer>/scripts/ste_lint.py script.json` before the beat table.

## 4. From a diagram sheet to a film

If a sheet exists for the topic (`content.json`), reuse it:

| Sheet panel | Film item |
|---|---|
| tree, flow | A row of `Card`s joined by `Route` arrows, one card per branch or step |
| annotated | A `Card` with the sentence, then `PenMark("underline")` on each marked phrase, timed with `doc.W(line, "word")` |
| limits | A `Counter` rolling up to each limit |
| table (allowed vs not) | Two cards side by side; `Stamp("NOT APPROVED")` on the wrong one |
| timeline | `BigText` years along a `Route` |
| titleblock | The final pull-back plus the source in the last card |

Keep the sheet's colour meanings: blue = approved / explanation, red = wrong / risk (`(42, 93, 176)` and `(200, 50, 43)`).

## 5. Pipeline, with the gates

`$FILM` is the cinematic-film folder; `$EX` is this skill's folder; `P` is the project folder.

```bash
python $FILM/scripts/new_project.py P --title "Plain words for hard jobs"
# write P/script.json (narration) and P/scene.py (start from P/scene.py, the card template)
python $FILM/scripts/make_beats.py --project P            # GATE 1: user approves beats.md and the facts
python $FILM/scripts/tts_say.py --project P --cmd "python \"$EX/scripts/tts.py\" --in {txt} --out {out}"
python $FILM/scripts/split_takes.py --project P           # listen to any flagged line
python $FILM/scripts/build_narration.py --project P
python $FILM/scripts/prep_assets.py --project P           # board textures; needed even with no photos
python $FILM/scripts/render.py --project P --probe 2,8,13 --size 1280x720   # GATE 2: show stills of the look
python $FILM/scripts/render.py --project P --size 1280x720 --out out/draft.mp4 --audio audio/narration.m4a   # GATE 3
```

Paths after `--out` and `--audio` are inside the project folder.

Then, when the user approves the draft: final voice (re-run tts, split, build; the scene re-times itself), sound effects (`render.py --cues`, `build_sfx.py`, `mix_soundtrack.py`), final render at 1920x1080, captions (`burn_captions.py`). Follow cinematic-film's workflow steps 9 to 11 for those.

By default, run the pipeline straight through: when the user asked for the video or said yes to the offer, do not stop at the gates. Use the gates only when the user asks to review the script, the look or a draft first. Either way, look at the probe stills yourself before rendering.

## 6. Voice choices

`scripts/tts.py` gives cinematic-film one command for every voice:

| Engine | Quality | Cost | Use |
|---|---|---|---|
| `piper` ([piper1-gpl](https://github.com/OHF-Voice/piper1-gpl)) | Good, natural | Free, offline | **Default** for drafts and final videos once set up |
| `sapi` (Windows), `say` (macOS), `espeak-ng` (Linux) | Scratch | Free, offline | Fallback when Piper is not set up |
| `elevenlabs` with `ELEVENLABS_API_KEY` | Best | Paid | Final voice when the user asks for it |

- **Piper setup, once:** `python $EX/scripts/tts.py --setup-piper`. It runs `pip install piper-tts` and downloads the default voice `en_US-ljspeech-high` (about 110 MB) to `~/.cache/explainer/piper-voices` (`PIPER_DATA_DIR` to change). Ask the user before the first setup: it installs a package and downloads a model.
- After setup, `auto` picks Piper by itself. Auto mode never downloads a voice; only `--setup-piper` or an explicit `--engine piper` does.
- **Other Piper voices:** `--voice en_US-joe-medium` or `PIPER_VOICE=...`; list them with `python -m piper_tts.download_voices`; hear them at rhasspy.github.io/piper-samples. `--speed 1.1` talks 10% faster.
- **Voice licences:** the Piper engine is GPL-3.0 and stays a separate pip install. Each voice has its own dataset licence (see the voice's MODEL_CARD and piper1-gpl's `docs/COMMERCIAL_USE.md`). The default `ljspeech` voice is public domain. For a published or commercial video, keep a voice from that list (for example `en_US-joe-medium`, `en_US-kristin-medium`); avoid `lessac`-based voices.
- `tts.py` makes one Piper clip per line and puts an exact pause between lines, so `split_takes.py` cuts between lines, never inside a line with two sentences.
- ElevenLabs: `--cmd "python \"$EX/scripts/tts.py\" --engine elevenlabs --in {txt} --out {out}"`. Voice: `--voice <id>` or `ELEVENLABS_VOICE_ID`. The key must come from the environment. Never ask the user to paste a key into chat or a file, and tell them the narration text goes to ElevenLabs.
- One take per section keeps the delivery even. Do not record line by line.
- `tts.py --list` shows the engines and the Windows voices found.

## 7. Known issues

- The film fades out over the last second: a probe at the very end looks dark. That is the finish, not a bug.
- `make_beats.py` warns when `typed` equals the spoken words. Change `typed` to the key term only.
- A probe that shows an empty frame usually means the camera key is before the item's `t_in`. Land the camera about 0.3 s after an item appears.
