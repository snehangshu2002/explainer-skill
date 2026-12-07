<p align="center">
  <img src="docs/images/banner.svg" alt="Explainer: understand anything. Text first, then a diagram or a video." width="100%" />
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-24292f?style=flat" alt="MIT License" /></a>
  &nbsp;
  <img src="https://img.shields.io/badge/built%20for-Claude%20Code-d97757?style=flat" alt="Built for Claude Code" />
  &nbsp;
  <img src="https://img.shields.io/badge/writing-ASD--STE100%20lite-2a5db0?style=flat" alt="ASD-STE100 lite" />
  &nbsp;
  <img src="https://img.shields.io/badge/video-cinematic--film-14403f?style=flat" alt="Video by cinematic-film" />
</p>

<p align="center"><b>An agent skill that makes AI output easy to understand.</b><br/>
It answers in plain text first, then asks if you want a <b>diagram</b> or a <b>video</b>. Say yes, and it builds it.</p>

---

## Why

This skill puts into practice an idea from [Andrej Karpathy's post on X](https://x.com/karpathy/status/2105819303471976479) about how to understand the output of language models.

His point: as LLMs do more of the legwork, more of our work moves up to **oversight and understanding**. LLMs can help here too. He describes a ladder of output formats, each one "even better" than the one before:

| Karpathy's rung | What he suggests | In this skill |
|---|---|---|
| **1 Writing** | Ask for **ASD-STE100**, the controlled language from aerospace maintenance docs, or soften it to **"80% of the way to ASD-STE100"** | **Level 1:** STE-lite text (and strict ASD-STE100 on request) |
| **2 Diagrams** | Ask for a **diagram** instead of writing: easier to process, parse and understand | **Level 2:** the drafting sheet |
| **3 Web pages** | Ask for output **"in HTML"** to get an interactive page | Level 2 is a standalone **HTML** page (plus a PNG) |
| **4 Explainer videos** | Bespoke videos on any topic, like a **3Blue1Brown-style explainer** with narration (ElevenLabs, or a free local voice) | **Level 3:** a narrated video with cinematic-film and the local Piper voice |

His summary is the reason this skill exists: intelligence and code are now abundant, so you can ask for **large, custom, discardable software artifacts**, like web apps and video explainers, that would never have made sense to build before.

So the skill answers in plain controlled text first, then offers the next rung. Each rung costs more to make and is faster to understand.

<p align="center">
  <img src="docs/gifs/demo-flow.gif" alt="A chat: the user asks how a database index works, gets a plain text answer, is offered a diagram or a video, types 'diagram', and the one-page sheet slides in" width="85%" />
</p>

## How it works

```mermaid
flowchart LR
    A["You ask<br/><i>explain how HTTPS works</i>"] --> B["Level 1: text answer<br/>STE-lite, plain and short"]
    B --> C{"Do you want a diagram<br/>or a short video?"}
    C -- "diagram" --> D["Level 2: drafting sheet<br/>HTML + PNG"]
    C -- "video" --> E["Level 3: narrated video<br/>MP4 with captions"]
    C -- "no" --> F["Done"]
    D -. "now a video" .-> E

    style B fill:#e3ebf6,stroke:#2a5db0
    style D fill:#e3ebf6,stroke:#2a5db0
    style E fill:#fbe9e7,stroke:#c8322b
```

The whole system on one sheet, drawn with the skill itself ([open the HTML](docs/how-it-works.html), source: [how-it-works.json](docs/how-it-works.json)):

<p align="center">
  <img src="docs/images/how-it-works.png" alt="The how-it-works drafting sheet: the request flow, the three levels, the diagram and video pipelines, a before-and-after STE example, and what you say versus what you get" width="100%" />
</p>

### The three levels

| Level | You get | Time | Made when |
|---|---|---|---|
| **1 Text** | An answer in **STE-lite**: about 80% of [ASD-STE100](https://www.asd-ste100.org) Simplified Technical English. Short sentences, one meaning per word, active voice. | seconds | Always first |
| **2 Diagram** | A one-page **drafting sheet** in an engineering-drawing style: standalone HTML + PNG | minutes | You ask, or say yes to the offer |
| **3 Video** | A narrated **explainer video** with captions, built with [cinematic-film](https://github.com/Moh4696/cinematic-skill) | 15-60 min | You ask, or say yes to the offer |

If your first message already asks for a diagram or a video, the skill skips the offer and builds it at once.

## What it makes

### Level 1: STE-lite text

Rules from aircraft maintenance writing, softened for explanations. Facts, numbers and hedges always stay.

| Before | After |
|---|---|
| It is <b>imperative</b> that the operator <b>ensures</b> the hydraulic reservoir is <b>replenished prior to commencing</b> operation. | Make sure that the hydraulic reservoir is full before you start the operation. |
| You should utilize a torque wrench in order to tighten the nuts. | Use a torque wrench to tighten the nuts. |

Ask for *"strict ASD-STE100"* and it applies the full rules (numbered steps, one command each, WARNING and CAUTION before the step) and lists the changes. A checker, `ste_lint.py`, flags long sentences, unclear words, weak modals and tense problems.

### Level 2: drafting-sheet diagrams

You (or the agent) write a small `content.json`. The template draws the sheet: a zoned border, labelled panels, blue for "approved / explanation", red for "wrong / risk". There are 10 panel types: `tree`, `flow`, `annotated`, `table`, `limits`, `timeline`, `list`, `text`, `callout` and `titleblock`.

<p align="center">
  <img src="docs/gifs/sheet-tour.gif" alt="A camera moves across the ASD-STE100 overview sheet: the document tree, the annotated sentences, the verb table, the dictionary and the limits" width="90%" />
</p>

<table>
  <tr>
    <td width="50%"><img src="docs/images/sheet-https.png" alt="Sheet: how HTTPS keeps a connection private, with the TLS handshake as a flow, a URL explained part by part and a threat table" /></td>
    <td width="50%"><img src="docs/images/sheet-git.png" alt="Sheet: git branching cheat sheet with parts, the branch workflow, merge versus rebase, conflict markers and fix steps" /></td>
  </tr>
  <tr>
    <td align="center"><sub><a href="docs/sheet-https.html">How HTTPS works</a></sub></td>
    <td align="center"><sub>Git branching (made by the skill in a test run)</sub></td>
  </tr>
</table>

```bash
python skills/explainer/scripts/build_sheet.py content.json out/sheet.html --png out/sheet.png
```

The builder checks the file first (unknown panels, row widths, annotation text that is not in its sentence), then renders the HTML and takes a PNG cropped to the sheet.

### Level 3: narrated explainer videos

The video engine is the **cinematic-film** skill: one camera moves over a board of cards, arrows and numbers, and every hit lands on the narrator's word. This skill adds the explainer story shape (question, steps, surprise, answer), STE-lite narration, and voices for every platform.

<p align="center">
  <img src="docs/gifs/video-preview.gif" alt="A clip from a 27 second test video: cards titled ASD-STE100, ONE WORD, SHORT and COMMAND appear one by one with arrows, and a counter rolls up to 20" width="70%" />
</p>

| Voice | Quality | Cost |
|---|---|---|
| [Piper](https://github.com/OHF-Voice/piper1-gpl) (default) | Good, natural | Free, offline |
| Windows (SAPI), macOS `say`, `espeak-ng` (fallback) | Draft | Free, offline |
| [ElevenLabs](https://elevenlabs.io) | Best | Paid, needs `ELEVENLABS_API_KEY` |

Set up the local Piper voice once (installs `piper-tts` and downloads the public-domain `en_US-ljspeech-high` voice, about 110 MB):

```bash
python skills/explainer/scripts/tts.py --setup-piper
```

Piper is GPL-3.0. It is installed separately with pip, not bundled. Each Piper voice has its own licence; the default voice is public domain.

## Install

**With the `skills` CLI** (Claude Code, Codex, Cursor, Gemini CLI and more):

```bash
npx skills add snehangshu2002/explainer-skill
```

**As a Claude Code plugin:**

```
/plugin marketplace add snehangshu2002/explainer-skill
/plugin install explainer-skill@explainer-skill
```

**By hand:** copy `skills/explainer` into your skills folder.

```bash
git clone https://github.com/snehangshu2002/explainer-skill
cp -r explainer-skill/skills/explainer ~/.claude/skills/
```

```powershell
git clone https://github.com/snehangshu2002/explainer-skill
Copy-Item -Recurse explainer-skill\skills\explainer $HOME\.claude\skills\
```

Start a new agent session afterwards.

### Requirements

| For | You need |
|---|---|
| Text | Nothing |
| Diagrams | Python 3.9+, Chrome or Edge (for the PNG), optional `pillow` (crops the PNG) |
| Videos | The cinematic-film skill, `pip install skia-python numpy pillow`, and ffmpeg. Run `python skills/explainer/scripts/find_film.py --install` to set it up. For the voice, run `python skills/explainer/scripts/tts.py --setup-piper`. |

## Use it

Just talk to your agent:

| You say | You get |
|---|---|
| `explain how a database index works` | A plain text answer, then the offer |
| `yes` / `diagram` | The drafting sheet, HTML + PNG |
| `make a video` | The finished MP4, no more questions |
| `make a cheat sheet of git branching` | The diagram at once |
| `rewrite this procedure in ASD-STE100` | Strict STE text with a list of changes |

## Inside

```
skills/explainer/
├── SKILL.md                    # the flow, the three levels, the rules
├── references/
│   ├── ste-lite.md             # writing rules, failure modes, word swaps, strict mode
│   ├── diagram.md              # sheet planning, every panel type, look rules
│   ├── video.md                # cinematic-film for explainers: shape, narration, voices
│   └── lessons.md              # what broke, and the fixes
├── scripts/
│   ├── ste_lint.py             # STE-lite checker (text, Markdown or sheet JSON)
│   ├── build_sheet.py          # content.json -> HTML + PNG, with validation
│   ├── tts.py                  # one voice command: Piper (default), SAPI, say, espeak-ng, ElevenLabs
│   └── find_film.py            # finds or installs cinematic-film, runs its setup check
├── assets/
│   ├── sheet/template.html     # the sheet renderer (do not edit per topic)
│   ├── sheet/examples/         # ste100.json, https.json
│   └── film/ste-example/       # a 20 s film project: script.json + scene.py
└── evals/                      # 3 test cases with graders
```

## Tests

Three test prompts were run with and without the skill, then scored with scripted checks:

| Test | With skill | Without |
|---|---|---|
| Explain a database index to a non-native speaker | 6/6 | 5/6 |
| Rewrite a pump procedure in strict ASD-STE100 | 8/8 | 7/8 |
| One-page git branching cheat sheet | 6/6 | 6/6 |

The test runs also found real bugs (one STE dictionary rule, four template bugs). All are fixed and logged in [`lessons.md`](skills/explainer/references/lessons.md). Known gap: the diagram has no panel that draws graphs (commit histories, state machines) yet.

## Credits

- The idea, the ladder of output formats (ASD-STE100 writing, diagrams, HTML pages, explainer videos), comes from [Andrej Karpathy's post on X](https://x.com/karpathy/status/2105819303471976479) on understanding LLM output.
- Video engine: [cinematic-film](https://github.com/Moh4696/cinematic-skill) by exploraX (MIT). It is installed separately, not bundled.
- Local voice: [Piper](https://github.com/OHF-Voice/piper1-gpl) by the Open Home Foundation (GPL-3.0), installed separately with pip. Default voice `en_US-ljspeech-high` (LJ Speech dataset, public domain).
- The drafting-sheet look was inspired by [Inkworks](https://github.com/Moh4696/inkworks-skill).
- ASD-STE100 is a specification of ASD (Aerospace, Security and Defence Industries Association of Europe). This skill is an independent summary for readability, not the official standard and not certified compliance. Get the standard free from [asd-ste100.org](https://www.asd-ste100.org).

## License

[MIT](LICENSE)
