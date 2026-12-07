#!/usr/bin/env python3
"""Build a drafting-sheet diagram: content.json -> one standalone HTML file (and optionally a PNG).

  python build_sheet.py content.json out.html
  python build_sheet.py content.json out.html --png out.png            # also a screenshot
  python build_sheet.py content.json out.html --png out.png --width 1600

The HTML has no dependencies apart from optional web fonts (it falls back to system fonts offline).
The PNG uses a headless Chrome or Edge, found automatically, or set BROWSER=<path>.
Validation catches the common mistakes (unknown panel types, row widths that do not add to 12,
annotation phrases that are not in their sentence) before you look at the page.
Stdlib only.
"""
import argparse
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
TEMPLATE = HERE.parent / "assets" / "sheet" / "template.html"
TYPES = {"tree", "annotated", "table", "limits", "timeline", "flow", "list", "text", "callout", "titleblock"}
REQUIRED = {"tree": ["root", "branches"], "annotated": ["items"], "table": ["columns", "rows"], "limits": ["bars"],
            "timeline": ["events"], "flow": ["steps"], "list": ["items"], "text": ["paragraphs"],
            "titleblock": ["title"], "callout": []}


def validate(c):
    errs, warns = [], []
    rows = c.get("rows")
    if not rows:
        errs.append("no rows")
        return errs, warns
    ids = []

    def check_panel(p, where):
        t = p.get("type")
        if t not in TYPES:
            errs.append(f"{where}: unknown type {t!r} (use one of {sorted(TYPES)})")
            return
        for k in REQUIRED[t]:
            if k not in p:
                errs.append(f"{where} ({t}): missing {k!r}")
        if p.get("id"):
            ids.append(p["id"])
        if t == "annotated":
            for i, it in enumerate(p.get("items", [])):
                s = it.get("sentence", "")
                for m in it.get("marks", []):
                    if m.get("text") and m["text"] not in s:
                        errs.append(f"{where} item {i + 1}: mark {m['text']!r} is not in its sentence")
                if len(s) > 95 and it.get("marks"):
                    warns.append(f"{where} item {i + 1}: sentence is {len(s)} chars; labels read best on one line (<= ~90)")
            intro = p.get("intro")
            if intro:
                for f in intro.get("flags", []):
                    if f not in intro.get("text", ""):
                        errs.append(f"{where} intro: flag {f!r} is not in the intro text")
        if t == "table":
            n = len(p.get("columns", []))
            for i, r in enumerate(p.get("rows", [])):
                if len(r) != n:
                    errs.append(f"{where} row {i + 1}: {len(r)} cells for {n} columns")
        if t == "limits":
            for b in p.get("bars", []):
                if b.get("value", 0) > b.get("max", 0):
                    errs.append(f"{where}: bar {b.get('label')!r} value > max")
        for sub in (p.get("below") if isinstance(p.get("below"), list) else [p["below"]] if p.get("below") else []):
            check_panel(sub, where + " below")

    for ri, row in enumerate(rows, 1):
        cells = row if isinstance(row, list) else row.get("cells", [])
        total = sum(cell.get("w", 4) for cell in cells)
        if total != 12:
            warns.append(f"row {ri}: widths add to {total}, not 12")
        for ci, cell in enumerate(cells, 1):
            if "stack" in cell:
                for si, p in enumerate(cell["stack"], 1):
                    check_panel(p, f"row {ri} cell {ci} stack {si}")
            else:
                check_panel(cell, f"row {ri} cell {ci}")
    dup = {i for i in ids if ids.count(i) > 1}
    if dup:
        warns.append(f"duplicate panel ids: {sorted(dup)}")
    return errs, warns


def find_browser():
    env = os.environ.get("BROWSER")
    if env and pathlib.Path(env).exists():
        return env
    cands = [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    ]
    for c in cands:
        if pathlib.Path(c).exists():
            return c
    for name in ("google-chrome", "chromium", "chromium-browser", "chrome", "msedge", "microsoft-edge"):
        p = shutil.which(name)
        if p:
            return p
    return None


def screenshot(html, png, width, height):
    br = find_browser()
    if not br:
        sys.exit("no Chrome/Edge found for --png; set BROWSER=<path> or open the HTML and screenshot it")
    # Chrome fails on very long Windows paths (net::ERR_FILE_NOT_FOUND), so render from a short temp folder
    with tempfile.TemporaryDirectory(prefix="xs") as tmp:
        short_html = pathlib.Path(tmp) / "s.html"
        short_png = pathlib.Path(tmp) / "s.png"
        shutil.copy(html, short_html)
        cmd = [br, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--user-data-dir={pathlib.Path(tmp) / 'p'}",
               "--virtual-time-budget=4000", "--force-device-scale-factor=1",
               f"--window-size={width},{height}", f"--screenshot={short_png}", short_html.as_uri()]
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        if short_png.exists():
            shutil.copy(short_png, png)
    if not pathlib.Path(png).exists():
        sys.exit(f"screenshot failed:\n{r.stderr[-1500:]}")
    return trim(png)


def trim(png):
    """Crop the empty paper below the sheet. Needs Pillow; without it the PNG keeps the window height."""
    try:
        from PIL import Image, ImageChops
    except ImportError:
        return None
    im = Image.open(png).convert("RGB")
    bg = Image.new("RGB", im.size, (255, 255, 255))
    box = ImageChops.difference(im, bg).getbbox()
    if box:
        im.crop((0, 0, im.width, min(im.height, box[3] + 14))).save(png)
        if box[3] >= im.height - 2:
            print("warning: the sheet reaches the bottom of the window; raise --height to see all of it")
    return im.height


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("content")
    ap.add_argument("out")
    ap.add_argument("--png", help="also write a screenshot here")
    ap.add_argument("--width", type=int, default=1600)
    ap.add_argument("--height", type=int, default=0, help="screenshot height (default: estimated from rows)")
    a = ap.parse_args()

    c = json.loads(pathlib.Path(a.content).read_text(encoding="utf-8"))
    errs, warns = validate(c)
    for w in warns:
        print("warning:", w)
    if errs:
        for e in errs:
            print("error:", e)
        sys.exit(1)
    payload = json.dumps(c, ensure_ascii=False).replace("</", "<\\/")
    title = (c.get("meta") or {}).get("title", "Explainer")
    html = TEMPLATE.read_text(encoding="utf-8")
    html = html.replace("__TITLE__", title.replace("<", "&lt;")).replace("__CONTENT__", payload)
    out = pathlib.Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")
    print(f"wrote {out}")
    if a.png:
        h = a.height or 3200          # tall window; trim() crops the empty paper below the sheet
        screenshot(out, a.png, a.width, h)
        print(f"wrote {a.png} ({a.width} px wide); read it and check every panel")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
