# Diagram: the drafting sheet

One topic on one page, drawn like an engineering drawing sheet: a zoned border (1 to 8 across, A to D down), labelled panels A, B, C... and a title block. White paper, dark ink, one blue for "approved / explanation" and one red for "not approved / risk". The template does the drawing; you write `content.json`.

```bash
python scripts/build_sheet.py content.json out/<topic>.html --png out/<topic>.png
```

`assets/sheet/examples/ste100.json` (tree, annotated, tables, limits, timeline) and `assets/sheet/examples/https.json` (flow, text + callout, annotated code, numbered list) are worked examples. Copy the structure of the closer one.

## Contents
1. Plan the sheet
2. File shape
3. Panel types
4. Inline markup
5. Look rules
6. Check

## 1. Plan the sheet

Before you write JSON, answer:
- **The one question** the sheet answers ("What is STE and how do its rules work?").
- **5 to 7 panels**, each answering one sub-question. A good mix: one structure view (tree or flow), one worked example (annotated), one or two reference tables, one numbers view (limits), one context view (timeline or list), the title block.
- **Reading order:** left to right, top to bottom. Put the big picture in A, the worked example in B, the detail after.

Pick the panel type from the shape of the idea:

| The idea is... | Panel type |
|---|---|
| Parts of a whole, a hierarchy | `tree` |
| Steps in order, a pipeline, cause and effect | `flow` |
| A sentence, a line of code, a command, explained part by part | `annotated` |
| Items compared on the same attributes; allowed vs not allowed | `table` |
| Limits, sizes, quotas, thresholds | `limits` |
| Events in time | `timeline` |
| Rules, tips, checklist | `list` (add `"numbered": true` for steps) |
| A short explanation | `text` (STE-lite, max 3 short paragraphs) |
| A warning or key fact | `callout` |
| Name, source, owner, version | `titleblock` |

## 2. File shape

```json
{
  "meta": { "title": "Sheet title (also the browser tab)", "zones": [8, 4] },
  "rows": [
    [ {panel, "w": 4}, {panel, "w": 5}, {panel, "w": 3} ],
    [ {panel, "w": 5}, {panel, "w": 4}, { "w": 3, "stack": [ {panel}, {titleblock} ] } ]
  ]
}
```

- A row is a list of cells. Widths `w` are out of 12 and should add up to 12.
- A cell is a panel, or `{"w": n, "stack": [panels]}` for panels on top of each other (the title block goes last in a stack, bottom right).
- Panels in a row stretch to the same height, so put panels of a similar size in one row.
- 2 rows is normal. 3 rows is fine for a big topic. More than 7 panels is too many: make two sheets.

Every panel (except `titleblock`) takes:

| Field | Meaning |
|---|---|
| `id` | The letter in the black box: "A", "B"... In reading order |
| `title` | The panel name, 1 to 4 words |
| `tag` | Small mono text on the right: a source, a section number, a unit |
| `type` | One of the types below |
| `footer` | A string or list of strings: notes and conventions under a rule |
| `below` | Another panel body (or a list of them) drawn under this one, same panel. Example: a `list` under `limits` |

## 3. Panel types

### tree
```json
{ "type": "tree", "root": {"label": "ASD-STE100", "sub": "Simplified Technical English"},
  "branches": [
    { "label": "Part 1: Writing rules", "items": [ {"tag": "Section 1", "text": "Words"}, "Plain item" ] },
    { "label": "Part 2: Dictionary", "items": [ {"text": "Approved words", "sub": "one meaning each"} ],
      "aside": {"title": "About 900 approved words", "text": "Each word: one part of speech"} } ] }
```
2 to 4 branches. Up to about 10 items per branch.

### annotated
The strongest panel: it explains a real example part by part.
```json
{ "type": "annotated",
  "intro": { "label": "Original text, not STE: unapproved words in red", "text": "...", "flags": ["imperative", "prior to"] },
  "items": [
    { "heading": "1 Procedural sentence", "measure": true, "limit": 20,
      "sentence": "Make sure that the reservoir is full before you start.",
      "marks": [ {"text": "Make sure", "label": "Approved verb"},
                 {"text": "before", "label": "Not \"prior to\"", "tone": "blue"},
                 {"text": "WARNING:", "tone": "red", "redText": true, "label": "Risk of injury"} ],
      "meta": "12 words, limit 25", "note": "Small note under the example" } ] }
```
- `marks[].text` must appear in `sentence` exactly (use `"occurrence": 2` for the second copy). Marks must not overlap.
- `measure: true` draws a dimension line with the word count over the sentence; `limit` adds ", limit N". Or give `measure` a string.
- Keep each sentence to about 75 characters so it stays on one line at the default size; longer sentences wrap and the labels stack, which works but is harder to read. Labels: 2 to 6 words.
- Up to 6 marks per sentence, 3 items per panel. The labels place themselves and drop to a second level when they would touch.
- Works for code too: put a command or one line of code in `sentence` and mark its parts.

### table
```json
{ "type": "table",
  "columns": [ {"label": "Word", "mono": true}, "Status", {"label": "Use instead", "w": "22%"} ],
  "rows": [ [ "utilize (v)", {"text": "Not approved", "tone": "bad"}, {"text": "USE", "tone": "blue"} ] ] }
```
- A cell is a string or `{text, tone, mono, bold}`. Tones: `ok` (blue with a tick), `bad` (red with a cross), `blue`, `red`, `muted`, `ink`.
- Every row needs one cell per column. Max about 10 rows and 5 columns; wider tables need a 5+ wide cell.

### limits
```json
{ "type": "limits", "bars": [
  {"label": "Procedural sentence", "value": 20, "max": 30, "unit": "words"},
  {"label": "Instructions per sentence", "note": "(except simultaneous actions)", "value": 1, "max": 3, "valueLabel": "max 1", "tick": 1} ] }
```
Choose `max` a little above `value` so the bar reads as "how much of the scale". Use the same `max` for bars the reader should compare.

### timeline
`{ "type": "timeline", "events": [ {"at": "1979", "text": "AECMA starts work"} ] }` with 3 to 6 events, short texts (under 10 words).

### flow
`{ "type": "flow", "steps": [ {"title": "Request", "text": "Browser sends ClientHello", "tone": "blue"} ], "vertical": false }` with 3 to 5 steps. `tone`: `blue` or `red` fills the box lightly. Use `"vertical": true` in a narrow cell.

### list, text, callout
- `{ "type": "list", "items": ["...", "..."], "numbered": false }`
- `{ "type": "text", "paragraphs": ["...", "..."] }`
- `{ "type": "callout", "key": "WARNING", "text": "...", "tone": "red" }` or `{ "type": "callout", "items": [ {key, text, tone}, ... ] }`

### titleblock
`{ "type": "titleblock", "title": "Sheet title", "fields": [ ["Specification", "ASD-STE100"], ["Source", "asd-ste100.org"], ["Sheet", "1 of 1"] ] }` with an even number of fields (2 columns). Always include a **Source** field when the sheet states facts.

## 4. Inline markup (any text field)

`**bold**`, `` `code` ``, `{red:text}`, `{blue:text}`, `{muted:text}`, `{ink:text}`. Nothing else: no HTML.

## 5. Look rules

- **Colour has one meaning each.** Blue = approved, correct, explanation. Red = not approved, wrong, risk. Do not use red for decoration. Everything else is ink and grey.
- **All words in STE-lite** (`references/ste-lite.md`): labels, notes, list items. Short labels, no full stops in labels.
- **Real examples beat abstract ones.** Show a real sentence, command, value or case in every panel you can.
- **Footers carry conventions** ("UPPERCASE = approved word") and sources, not new ideas.
- Numbers come with units. Facts come from a source you name in the title block or a footer.
- Do not change the template's colours or fonts per sheet. A consistent look is the point.

## 6. Check

1. `build_sheet.py` must print no `error:` lines. Fix `warning:` lines unless you have a reason.
2. Look at the PNG (Read it). Check: no text runs out of a panel, no labels collide, nothing important is cut off at the bottom (the PNG is cropped to the sheet; a warning means raise `--height`), rows are balanced (no panel mostly empty next to a full one; move or resize panels).
3. Run `python scripts/ste_lint.py content.json` and fix real issues.
4. Give the user the HTML (it opens in any browser and prints well) and the PNG (for sharing).
