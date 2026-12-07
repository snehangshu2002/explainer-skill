# Lessons

Things that broke while building and testing this skill, and the fixes. Add to this list.

## Text
- **The lint missed inflected words.** "ensures" and "replenished" passed a check for "ensure" and "replenish". `ste_lint.py` now matches -s, -ed, -ing forms too.
- **"Approximately" is approved in strict STE.** The STE-lite swap "approximately -> about" is wrong in strict mode, where "about" means "concerned with". The swap table now says so, and `ste_lint.py --strict` does not flag it.
- **Forced STE changes facts.** Nearest-word swaps ("lost" → "decrease") and deleted hedges look compliant and are wrong. Compare with the source, claim by claim, after every rewrite.

## Diagram
- **Annotated sentences wrapped** in a 5/12 panel at 15px mono and the labels stacked into tall gaps. The sentence now shrinks (down to 11px) to stay on one line; keep sentences to about 75 characters.
- **Tables overflowed their panel** when headers were `nowrap`. Headers wrap; only the status cells (tick / cross) stay on one line.
- **The PNG cut off the bottom row.** It now renders in a tall window and Pillow crops the empty paper. Without Pillow, pass `--height`.
- **Web fonts may not load** offline or in a sandboxed preview. The template falls back to Segoe UI / Consolas, which still look right.
- **PNG failed with `net::ERR_FILE_NOT_FOUND` on a very long Windows path.** Fixed: `build_sheet.py` now copies the HTML to a short temp folder before the screenshot.
- **Inline `code` in an annotated `heading` lost its spaces.** Fixed: the heading text is wrapped in its own span, so flex layout no longer eats the spaces.
- **`**bold**` in `intro.text` showed as literal stars.** Fixed: markup is stripped there (the intro is plain text with red flags).
- **A stacked panel without `id` and `title` drew an empty header bar.** Fixed: the header is drawn only when the panel has an `id`, `title` or `tag`.
- **Runs of spaces in an annotated `sentence` collapsed.** Fixed: the sentence keeps its spaces (`white-space: pre-wrap`), so aligned code and arrows stay as written.

## Video
- **No `say` or `espeak-ng` on Windows.** cinematic-film's `tts_say.py` takes `--cmd`; `scripts/tts.py` uses the built-in Windows voices (System.Speech) through PowerShell.
- **`render.py` failed with "studio.png not found"** on a project with no photos. Run `prep_assets.py` first: it also makes the board textures.
- **`make_beats.py` warned that typed text equals spoken text.** Type only the key term ("20 WORDS"), not the whole spoken line.
- **Piper with `--sentence-silence` adds the same pause inside a line as between lines**, so a two-sentence line can split in the wrong place. `tts.py` makes one clip per line (short in-line pauses, 0.25 s) and joins them with the full pause.
- **The `piper-tts` module was renamed** from `piper` to `piper_tts` in 1.9.0. `tts.py` tries both.
