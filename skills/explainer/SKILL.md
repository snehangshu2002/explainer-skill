---
name: explainer
description: Explains any topic, document, codebase, AI output or idea in a form that is fast to understand, at three levels; it answers in plain text first, then offers a diagram or video and builds it automatically when the user says yes. (1) Text in STE-lite, about 80% of ASD-STE100 Simplified Technical English (short sentences, one meaning per word, active voice), or strict ASD-STE100 on request. (2) A drafting-sheet diagram, a one-page engineering-drawing style HTML/PNG with panels for structure, annotated examples, tables, limits and timelines. (3) A narrated explainer video built with the cinematic-film skill and a free or ElevenLabs voice. Use whenever the user asks to "explain", "help me understand", "break down", "summarize clearly", "make an explainer", "explain in STE / ASD-STE100 / Simplified Technical English / plain technical English", "diagram this", "one-page overview", "cheat sheet", "explainer video", "3b1b style video", or wants a long or confusing output made easier to read, even if they do not name a format.
---

# Explainer

Make understanding cheap. The idea comes from Andrej Karpathy's ladder for reading AI output: plain controlled text, then a diagram, then a page, then a video. Each level costs more to make and is faster to understand. Code is now cheap, so a custom, throw-away artifact made for one reader and one topic is worth it.

This skill has three levels. **Text comes first. Then offer a diagram or a video, and let the user choose.** Never build a diagram or video the user did not ask for or say yes to.

| Level | Output | Cost | Make it when |
|---|---|---|---|
| **1 Text** | STE-lite prose in the chat (or a `.md` file if the user asks for a file) | Seconds | Always first, unless the user already asked for a diagram or a video |
| **2 Diagram** | A drafting sheet: standalone `.html` + `.png` | Minutes | The user asks for one, or says yes to your offer |
| **3 Video** | A narrated `.mp4` with captions | 15 to 60 min | The user asks for one, or says yes to your offer |

### The flow

1. **Answer in text.** "Explain X", "help me understand X", "break this down": write the level 1 answer. Build no files yet.
2. **Offer the next level.** End the answer with one short question that names both choices, for example:
   > Do you want a diagram (one-page sheet) or a short narrated video of this for better understanding?

   Skip the offer only when it cannot help: a one-line answer, a pure yes/no fact, or the user said they want text only. Do not offer again in the same conversation after the user declined or ignored it.
3. **When the user says yes, build it without more questions.** "Yes", "diagram", "make the video", "both": start at once and run the whole pipeline to the finished files. Use the text answer you already wrote as the content. For a video, skip the approval gates in `references/video.md`; still check the probe stills yourself before rendering. If the user says only "yes", build the diagram (it is fast); then offer the video in one line.
4. **When the user asks for a level directly,** skip the offer: "Explain X with a diagram" or "make a cheat sheet of X" builds the diagram (with a short text summary in the chat); "make a video about X" builds the video.

The levels build on each other: the text feeds the diagram, the diagram feeds the video.

## Before you start (all levels)

Settle these, from the request when you can. Ask only what you cannot infer, in one short question:
1. **The one question** the explanation answers. Write it down. Everything that does not help answer it goes.
2. **The reader:** what they already know. Default: a smart reader who is new to the topic and may not be a native English speaker.
3. **The source of truth:** a file, a URL, code, earlier output in this chat, or your own knowledge. For facts you state as true, prefer the source; for recent or niche facts, check them.

## Level 1: Text (STE-lite)

Read `references/ste-lite.md` before you write. The core:

- **Meaning first.** Never change a fact, drop a condition or delete a hedge ("can", "about") to make a sentence shorter. This is the main way STE rewrites go wrong.
- One idea per sentence. Max 20 words for an instruction, 25 for a description. Most sentences 8 to 15.
- One term for one thing, every time. Define each technical term once, in plain words.
- Active voice, simple tenses, "can" and "must" as the only modals.
- Plain word swaps: use (not utilize), start (not commence), before (not prior to), make sure (not ensure).
- Procedures as numbered steps, one command each, condition first. WARNING (injury) and CAUTION (damage) go before the step.
- Max 6 sentences per paragraph. Lists for 3+ parallel items. Tables for comparisons.

Shape of an explanation:
1. The answer in one or two sentences.
2. How it works, step by step or part by part.
3. One concrete example.
4. Limits, risks or exceptions, if they matter.

Check: run `python scripts/ste_lint.py <file>` (or `-` for stdin) on anything longer than a few paragraphs. Fix real issues; technical names can stay. Then compare with the source, claim by claim.

**Strict ASD-STE100** (only when asked, for manuals and procedures): apply section 10 of `references/ste-lite.md` and say that this is a best effort, not certified compliance.

## Level 2: Diagram (drafting sheet)

Read `references/diagram.md` before you write. The template does the drawing; you write `content.json` only.

1. Plan 5 to 7 panels. Each panel answers one sub-question. Pick panel types from the idea's shape: `tree` (parts), `flow` (steps), `annotated` (a real sentence or line of code explained part by part), `table` (compare, allowed vs not), `limits` (numbers), `timeline`, `list`, `text`, `callout`, and a `titleblock` with the source.
2. Copy the structure of `assets/sheet/examples/ste100.json` and write the content. All text in STE-lite.
3. Build and look:
   ```bash
   python scripts/build_sheet.py content.json out/<topic>.html --png out/<topic>.png
   ```
   Read the PNG. Fix overflow, collisions, empty panels and cut-off bottoms, then build again. Run `python scripts/ste_lint.py content.json`.
4. Give the user both files: the HTML (opens in any browser, prints well) and the PNG (to share).

Keep the look: white paper, ink, blue = approved / explanation, red = wrong / risk. Do not restyle the template per sheet. A consistent look is what makes the sheets fast to read.

## Level 3: Video (cinematic-film)

Read `references/video.md` before you start, then the cinematic-film skill's own `SKILL.md` for the engine.

1. `python scripts/find_film.py`. If cinematic-film is missing, ask the user before `--install` (it clones a GitHub repo and installs Python packages).
2. Start a project with cinematic-film's `new_project.py`. Choose the story shape, spatial board layout, look (`blueprint`, `paper`, `night`, `wall`, `slate`, `studio`, `charcoal`), and visual items to fit the topic (see `references/video.md` — never default to one fixed card-row template). Write `script.json` with STE-lite narration, and build a custom `scene.py` for that structure. Reuse the diagram's content and colours when a sheet exists.
3. Follow the pipeline in `references/video.md`. Use `scripts/tts.py` as the voice command. It picks Piper (a free, offline neural voice from github.com/OHF-Voice/piper1-gpl) when it is set up, else the system voice. If `tts.py --list` says Piper is not set up, ask the user once, then run `tts.py --setup-piper`. ElevenLabs only when the user asks and has `ELEVENLABS_API_KEY` set.
4. Run straight through to the finished MP4: the user's yes is the approval. Stop at the gates (beats and facts, look stills, 30 s draft) only when the user asks to review the steps. Look at the probe stills yourself every time before you render.

## Rules for every level

1. **True before simple.** A simple sentence that is wrong is a failure. Keep numbers, conditions and hedges.
2. **Show a real example.** A real sentence, command, value or case beats an abstract description.
3. **Colour and words have one meaning each.** Blue explains or approves, red warns or rejects. One term per thing.
4. **Name the source** of every fact that is not common knowledge: a footer, the title block, `fact_notes`, or a line at the end of the text.
5. **Look before you claim.** Read the PNG or the probe stills before you say a diagram or film is done.
6. **Learn.** When something breaks or the user corrects the look or the writing, add the fix to `references/lessons.md`.

## Files

| Path | What it is |
|---|---|
| `references/ste-lite.md` | Writing rules, failure modes, word swaps, strict ASD-STE100 additions |
| `references/diagram.md` | Sheet planning, file shape, every panel type, look rules |
| `references/video.md` | Using cinematic-film for explainers: shape, narration, sheet-to-film mapping, pipeline, voices |
| `references/lessons.md` | Things that broke, and the fixes |
| `scripts/ste_lint.py` | STE-lite checker for text, Markdown or a sheet's JSON |
| `scripts/build_sheet.py` | `content.json` to standalone HTML (+ PNG with headless Chrome/Edge), with validation |
| `scripts/tts.py` | One voice command for cinematic-film: Piper (default, `--setup-piper`), Windows SAPI, macOS say, espeak-ng, ElevenLabs |
| `scripts/find_film.py` | Finds or installs cinematic-film and runs its setup check |
| `assets/sheet/template.html` | The drafting-sheet renderer (CSS + JS); do not edit per topic |
| `assets/sheet/examples/ste100.json` | Worked example: the ASD-STE100 overview sheet (tree, annotated, tables, limits, timeline) |
| `assets/sheet/examples/https.json` | Worked example: how HTTPS works (flow, text + callout, annotated code, numbered list) |
| `assets/film/ste-example/` | Worked example film project: `script.json` + `scene.py` (20 s, studio look) |
