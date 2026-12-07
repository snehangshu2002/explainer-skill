#!/usr/bin/env python3
"""STE-lite lint: flags the mechanical problems in a text. It does not judge meaning.

  python ste_lint.py answer.md                 # a file (Markdown or plain text)
  python ste_lint.py sheet.json                # every string in a diagram content.json
  echo "text" | python ste_lint.py -           # stdin
  python ste_lint.py answer.md --strict        # also flags passive voice and long paragraphs harder

Checks: sentence length (20 words for an instruction, 25 for a description), words with a
plainer swap, modals other than can/must, perfect tenses, -ing after be, likely passives,
paragraphs over 6 sentences, noun clusters over 3 words (rough), idioms. Code blocks, inline code,
URLs and headings are skipped. Exit code 0 always: the output is advice for the writer.
Stdlib only.
"""
import argparse
import json
import re
import sys

SWAPS = {
    "utilize": "use", "utilise": "use", "utilization": "use", "leverage": "use", "employ": "use",
    "commence": "start", "initiate": "start", "begin": "start", "terminate": "stop/end", "conclude": "end",
    "ensure": "make sure", "prior to": "before", "subsequent to": "after", "in order to": "to",
    "approximately": "about", "sufficient": "enough", "numerous": "many", "facilitate": "help",
    "demonstrate": "show", "obtain": "get", "acquire": "get", "require": "need", "requires": "needs",
    "replenish": "fill", "modify": "change", "indicate": "show", "indicates": "shows",
    "additional": "more", "however": "but", "therefore": "so", "thus": "so", "hence": "so",
    "in the event that": "if", "due to the fact that": "because", "it is imperative that": "you must",
    "a number of": "some/many", "at this point in time": "now", "whereas": "but", "whilst": "while",
    "endeavour": "try", "endeavor": "try", "commencing": "starting", "assist": "help",
    "regarding": "about", "pertaining to": "about", "in addition": "also", "furthermore": "also",
    "moreover": "also", "nevertheless": "but", "consequently": "so",
    "via": "through/by", "e.g.": "for example", "i.e.": "that is", "etc.": "(list them)",
}
# approved in the ASD-STE100 dictionary, so not flagged with --strict ("about" there means "concerned with")
STRICT_OK = {"approximately"}
MODALS = {"may": "can, or state the condition", "might": "can", "could": "can",
          "should": "must, or the imperative", "shall": "must", "would": "simple present or can",
          "ought": "must"}
IDIOMS = ["under the hood", "kick off", "boil down", "out of the box", "on the fly", "low-hanging",
          "at the end of the day", "in a nutshell", "game changer", "deep dive", "rule of thumb",
          "the bottom line", "heavy lifting", "spin up", "bake in", "baked in"]
BE = r"(?:am|is|are|was|were|be|been|being)"
IMPERATIVE_HINT = re.compile(r"^(?:\d+[.)]\s*|[-*]\s*)?(?:if [^,]+,\s*)?(?:do not |don't )?([A-Z][a-z]+)\b")
COMMON_IMPERATIVES = set("""add apply ask build check choose click close connect copy create cut delete do download
drain enter fill find fit give go hold install keep let lift look make move open pick press pull push put read remove
replace run save select send set show start stop take tell test touch turn type use wait write""".split())


def strings_from_json(obj, out):
    if isinstance(obj, str):
        out.append(obj)
    elif isinstance(obj, list):
        for x in obj:
            strings_from_json(x, out)
    elif isinstance(obj, dict):
        for k, v in obj.items():
            if k in ("type", "id", "tone", "color", "w", "span", "mono", "kind", "status", "icon", "level"):
                continue
            strings_from_json(v, out)


def clean_markdown(text):
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    text = re.sub(r"`[^`]*`", "X", text)
    text = re.sub(r"https?://\S+", "URL", text)
    text = re.sub(r"<[^>]+>", " ", text)
    lines = []
    for ln in text.splitlines():
        s = ln.strip()
        if s.startswith("#") or s.startswith("|") and set(s) <= set("|-: "):
            lines.append("")
            continue
        if s.startswith("|"):
            s = " ".join(c.strip() for c in s.strip("|").split("|"))
        lines.append(s)
    return "\n".join(lines)


def paragraphs(text):
    return [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]


def sentences(par):
    par = re.sub(r"\s+", " ", par)
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9\"'(])|(?<=:)\s+(?=[A-Z])", par)
    return [p.strip() for p in parts if len(p.strip().split()) > 0]


def words(s):
    return re.findall(r"[A-Za-z0-9][A-Za-z0-9'’\-/.]*", s)


def is_procedural(s):
    m = IMPERATIVE_HINT.match(s)
    return bool(m and m.group(1).lower() in COMMON_IMPERATIVES)


def lint(text, strict=False):
    issues = []
    for pi, par in enumerate(paragraphs(text), 1):
        sents = sentences(par)
        if len(sents) > 6 and not all(len(words(s)) < 8 for s in sents):
            issues.append((pi, "", f"paragraph has {len(sents)} sentences (max 6)"))
        for s in sents:
            w = words(s)
            n = len(w)
            low = " " + s.lower() + " "
            limit = 20 if is_procedural(s) else 25
            short = s if len(s) < 90 else s[:87] + "..."
            if n > limit:
                issues.append((pi, short, f"{n} words ({'instruction' if limit == 20 else 'description'} max {limit})"))
            for bad, good in SWAPS.items():
                if strict and bad in STRICT_OK:
                    continue
                stem = re.escape(bad)
                if " " not in bad and bad[-1].isalpha():   # also catch ensures, utilized, commencing...
                    stem = re.escape(bad[:-1] if bad.endswith("e") else bad) + r"(?:e|es|s|ed|d|ing)?"
                if re.search(r"(?<![a-z])" + stem + r"(?![a-z])", low):
                    issues.append((pi, short, f'"{bad}" -> {good}'))
            for m, good in MODALS.items():
                if re.search(r"\b" + m + r"\b", low):
                    issues.append((pi, short, f'modal "{m}" -> {good}'))
            if re.search(r"\b(?:has|have|had)\s+(?:not\s+)?(?:been\s+)?\w{2,}(?:ed|en|wn)\b", low) and not re.search(r"\b(?:has|have|had)\s+(?:seven|eleven|ten|often|open|children|kitchen|garden|token|screen|green)\b", low):
                issues.append((pi, short, "perfect tense: use simple past or present"))
            if re.search(r"\b" + BE + r"\s+(?:not\s+)?\w{3,}ing\b", low) and not re.search(r"\b(?:is|are) (?:during|nothing|something|anything|thing)\b", low):
                issues.append((pi, short, "-ing verb form: use simple present/past"))
            if re.search(r"\b" + BE + r"\s+(?:not\s+)?\w+ed\b(?!\s+(?:to|of|with)\b)", low):
                if strict or is_procedural(s):
                    issues.append((pi, short, "possible passive voice: make it active"))
            for idiom in IDIOMS:
                if idiom in low:
                    issues.append((pi, short, f'idiom "{idiom}": say it plainly'))
    return issues


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("path", help="file path, or - for stdin")
    ap.add_argument("--strict", action="store_true", help="flag every likely passive")
    a = ap.parse_args()
    raw = sys.stdin.read() if a.path == "-" else open(a.path, encoding="utf-8").read()
    if a.path.endswith(".json"):
        out = []
        strings_from_json(json.loads(raw), out)
        text = "\n\n".join(out)
    else:
        text = clean_markdown(raw)
    issues = lint(text, a.strict)
    nsent = sum(len(sentences(p)) for p in paragraphs(text))
    if not issues:
        print(f"OK: {nsent} sentences, no STE-lite issues found.")
        return
    print(f"{len(issues)} notes in {nsent} sentences (advice, not errors; technical names can stay):\n")
    last = None
    for pi, s, msg in issues:
        if s and s != last:
            print(f"  [{pi}] {s}")
            last = s
        print(f"        - {msg}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
