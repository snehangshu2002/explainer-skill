# Changelog

## 1.1.0 (2026-12-07)

- **Piper voice by default:** `tts.py` now uses [Piper](https://github.com/OHF-Voice/piper1-gpl) (`piper-tts`, GPL-3.0, installed separately) when it is set up. `tts.py --setup-piper` installs it and downloads the public-domain `en_US-ljspeech-high` voice. Auto mode never downloads a voice by itself.
- Piper speaks one clip per line with an exact pause between lines, so the film's line splitter never cuts inside a line.
- New options: `--speed` and `--voice` for Piper, `PIPER_VOICE` and `PIPER_DATA_DIR`.

## 1.0.0 (2026-12-07)

First release.

- **Text level:** STE-lite writing rules (about 80% of ASD-STE100), strict ASD-STE100 mode, and `ste_lint.py`.
- **Diagram level:** drafting-sheet template with 10 panel types (`tree`, `flow`, `annotated`, `table`, `limits`, `timeline`, `list`, `text`, `callout`, `titleblock`) and `build_sheet.py` (content.json to HTML + PNG, with validation).
- **Video level:** uses the cinematic-film skill; `tts.py` adds Windows SAPI, macOS say, espeak-ng, Piper and ElevenLabs voices; `find_film.py` finds or installs the engine.
- **Flow:** text answer first, then an offer of a diagram or video, built automatically on yes.
- Worked examples: ASD-STE100 overview sheet, HTTPS sheet, a 20 s STE film project. Three test cases under `skills/explainer/evals/`.
