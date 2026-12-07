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

## 2. Choose the structure from the content

**Never force every video into the same template.** Do not default to `studio` + a horizontal row of `Card`s + `Question -> Steps -> Surprise -> Close`. Before writing `script.json` or `scene.py`, design four things to fit the subject:

### A. Pick the story shape
Match the narrative arc to what the topic actually is (see `cinematic-film`'s `references/story.md` for details):

| Content type | Story shape | When to use |
|---|---|---|
| **Process / Mechanism** | Question -> Steps in causal order -> Bottleneck or surprise -> Answer | How a protocol, algorithm, engine, or workflow runs |
| **Comparison / Myth vs Reality** | Common misconception (or problem) -> Side-by-side contrast -> Turning point / rule -> Verdict | `merge` vs `rebase`, old vs new, before vs after, good vs bad |
| **System / Architecture** | Whole-system problem -> Zoom into parts & connections -> Key trade-off -> Full-system pull-back | Codebases, network layers, databases, hardware anatomy |
| **History / Origin / Incident** | Cold open (defining moment) -> Bridge back -> Chronological beats -> Turn -> Modern payoff | How a standard/tool evolved, postmortems, case studies |
| **Concept / Paradox / Rule** | Surprising claim or counter-intuitive number -> Concrete example -> Why it happens -> Takeaway | Math/CS ideas, limits, laws, design principles |

### B. Pick the spatial board layout
Do **not** lay everything out as a flat horizontal row of `Card`s unless the topic is strictly a short linear sequence. Choose the geometry that makes the structure visible at a glance:

- **Hub-and-spoke / radial map:** Central concept (`BigText` or `Card`) with surrounding clusters connected by `StringLine` or `Route` (architectures, ecosystems, multi-part concepts).
- **Split / two-column arena:** Left vs Right (`Wrong` vs `Right`, `Before` vs `After`, `A` vs `B`) using contrasting accents (`RED` vs `BLUE`), `Stamp`, `PenMark("strike")`, and `PenMark("underline")`.
- **Layered stack / vertical hierarchy:** Top-to-bottom or bottom-to-top tiers with vertical connectors (protocol stacks, abstraction layers, memory hierarchies).
- **Winding timeline:** Years as `BigText`, `PaperDoc` recreations, `Print`s, or `Ledger`s along a curved `Route` or `StringLine` (history, evolution, releases).
- **Map-centered:** `GeoMap` + `RegionFill` + `MapPin` / `XMarker` + `Route` when geography, scale, or distribution matters.
- **Evidence / investigation board:** `Print`, `PaperDoc`, `Stamp`, `StringLine`, `Holes`, `Chalk` for real-world incidents, audits, or document breakdowns.
- **Stepped flow (horizontal or zig-zag):** `Card`s joined by `Route` arrows — use only when the content is genuinely sequential steps.
- **Custom `Item` subclass:** When a topic has a signature visual (a tree, wave, bar chart, packet layout, or state machine), subclass `Item` or `Cached` in `scene.py` instead of cramming everything into `Card` text.

### C. Pick the look (`Film(look=...)`)
Choose the board and finish for the mood of the topic — do not default to `studio`:

- `blueprint`: engineering, protocols, systems, architecture, math.
- `paper`: gentle, editorial, language, writing, everyday concepts.
- `night`: tech, space, performance, security, trailers.
- `wall` or `slate`: history, postmortems, investigations, business/policy.
- `charcoal`: photo-led or high-contrast visual topics.
- `studio`: clean product or modern explainers.

### D. Vary the opening, items, and camera
- **Opening hook:** Do not always open with `BigText` + `PenMark("underline")`. Open on a rolling `Counter`, a `PaperDoc` quote, a `Stamp` slam, a `MapPin` zoom-out, or a cold-open `Print` when it fits the hook.
- **Camera motion:** Whip-pan between clusters, push in on `PenMark` / `Stamp` hits, and pull back to reveal connections. Do not copy-paste the same `for x in XS` camera loop across different topics.

Length: 20 to 40 s for one focused idea (5 to 9 lines), 60 to 90 s for a full topic (150 to 230 words).

## 3. Narration in STE-lite

Narration is the strongest place for STE-lite, because a listener cannot re-read.

- One idea per line, 4 to 18 words. Simple present tense. Active voice.
- One term per thing, the same term every time. Define a new term in the line that first uses it.
- `spoken` is what the voice says: numbers and abbreviations as words ("twenty", "A S D S T E one hundred"). `text` keeps digits for captions.
- Do not type on screen the exact words the narrator says (cinematic-film rule 3). Show the key term or number instead.
- Every fact gets a `fact_notes` entry with its source. The user approves them at the first gate.
- Run `python <explainer>/scripts/ste_lint.py script.json` before the beat table.

## 4. From a diagram sheet to a film

If a sheet exists for the topic (`content.json`), reuse its facts and map its panels to the chosen spatial layout (not a rigid card row):

| Sheet panel | Film item |
|---|---|
| tree | Hub-and-spoke or vertical hierarchy of `Card`s joined by `StringLine` or `Route` |
| flow | Stepped or zig-zag `Card`s (or custom `Item` nodes) joined by `Route` arrows |
| annotated | A `PaperDoc` or `Card` with the sentence/code, then `PenMark("underline")` / `PenMark("ellipse")` on each marked phrase, timed with `doc.W(line, "word")` |
| limits | A `Counter` rolling up to each limit, or `DotField` / `Chalk` for scale |
| table (allowed vs not) | Split two-column arena; `Stamp("NOT APPROVED")` or `PenMark("strike")` on the wrong side |
| timeline | `BigText` years along a winding `Route` with `Print` or `PaperDoc` milestones |
| titleblock | The final pull-back plus the source in the closing view |

Keep the sheet's colour meanings: blue = approved / explanation, red = wrong / risk (`(42, 93, 176)` and `(200, 50, 43)`).

## 5. Pipeline, with the gates

`$FILM` is the cinematic-film folder; `$EX` is this skill's folder; `P` is the project folder.

```bash
python $FILM/scripts/new_project.py P --title "Plain words for hard jobs"
# write P/script.json (narration) and P/scene.py (custom layout, look, and items for this topic — keep only build_film(doc) from the starter)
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
