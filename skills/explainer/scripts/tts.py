#!/usr/bin/env python3
"""Text file -> WAV narration, for cinematic-film's `tts_say.py --cmd`. Lines (paragraphs) get a pause.

  python tts.py --in take.txt --out take.wav                       # best free voice on this machine
  python tts.py --in take.txt --out take.wav --engine elevenlabs   # needs ELEVENLABS_API_KEY
  python tts.py --list                                             # show the engines and voices found

Engines, in the order `auto` tries them:
  sapi        Windows built-in voices (System.Speech). Free, offline. Scratch quality.
  say         macOS built-in. Free, offline.
  espeak-ng   Linux/any. Free, offline, robotic.
  piper       Local neural voice if `piper` is on PATH and PIPER_MODEL points to a .onnx voice.
  elevenlabs  Cloud, best quality. Only when asked: --engine elevenlabs. Key from ELEVENLABS_API_KEY,
              voice from --voice or ELEVENLABS_VOICE_ID. Sends the narration text to ElevenLabs.

Use with cinematic-film (from the film's skill folder):
  python scripts/tts_say.py --project my-film --cmd "python <explainer>/scripts/tts.py --in {txt} --out {out}"
Stdlib only (ffmpeg needed for elevenlabs, to convert mp3 to wav).
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import urllib.request

PS_SAPI = r"""
Add-Type -AssemblyName System.Speech
$s = New-Object System.Speech.Synthesis.SpeechSynthesizer
if ($env:TTS_VOICE) { $s.SelectVoice($env:TTS_VOICE) }
$s.Rate = [int]$env:TTS_RATE
$text = [System.IO.File]::ReadAllText($env:TTS_IN, [System.Text.Encoding]::UTF8)
$paras = $text -split "(\r?\n){2,}" | Where-Object { $_.Trim().Length -gt 0 }
$p = New-Object System.Speech.Synthesis.PromptBuilder
$first = $true
foreach ($t in $paras) {
  if (-not $first) { $p.AppendBreak([TimeSpan]::FromMilliseconds([int]$env:TTS_PAUSE)) }
  $p.AppendText($t.Trim()); $first = $false
}
$s.SetOutputToWaveFile($env:TTS_OUT)
$s.Speak($p)
$s.Dispose()
"""
PS_LIST = r"""
Add-Type -AssemblyName System.Speech
$s = New-Object System.Speech.Synthesis.SpeechSynthesizer
$s.GetInstalledVoices() | ForEach-Object { $_.VoiceInfo.Name + " | " + $_.VoiceInfo.Culture }
"""


def paragraphs(path):
    text = open(path, encoding="utf-8", errors="replace").read()
    return [p.strip().replace("\n", " ") for p in text.replace("\r\n", "\n").split("\n\n") if p.strip()]


def run(cmd, env=None, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, env=env, **kw)
    if r.returncode != 0:
        sys.exit(f"TTS failed: {cmd[0]}\n{(r.stderr or r.stdout)[-1500:]}")
    return r.stdout


def sapi(a):
    env = dict(os.environ, TTS_IN=os.path.abspath(a.inp), TTS_OUT=os.path.abspath(a.out), TTS_VOICE=a.voice or "",
               TTS_RATE=str(a.rate if a.rate is not None else 0), TTS_PAUSE=str(a.pause))
    run(["powershell", "-NoProfile", "-NonInteractive", "-Command", PS_SAPI], env=env)


def say(a):
    text = f" [[slnc {a.pause}]] ".join(paragraphs(a.inp))
    with tempfile.TemporaryDirectory() as t:
        aiff = os.path.join(t, "o.aiff")
        run(["say", "-o", aiff] + (["-v", a.voice] if a.voice else []) + (["-r", str(a.rate)] if a.rate else []) + [text])
        run(["ffmpeg", "-y", "-v", "error", "-i", aiff, a.out])


def espeak(a):
    ssml = "<speak>" + f"<break time='{a.pause}ms'/>".join(paragraphs(a.inp)) + "</speak>"
    run(["espeak-ng", "-m", "-w", a.out] + (["-v", a.voice] if a.voice else []) + (["-s", str(a.rate)] if a.rate else []) + [ssml])


def piper(a):
    model = os.environ.get("PIPER_MODEL")
    if not model:
        sys.exit("piper: set PIPER_MODEL to a voice .onnx file")
    text = "\n".join(paragraphs(a.inp))
    r = subprocess.run(["piper", "-m", model, "-f", a.out, "--sentence_silence", str(a.pause / 1000)], input=text,
                       capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit("piper failed:\n" + r.stderr[-1500:])


def elevenlabs(a):
    key = os.environ.get("ELEVENLABS_API_KEY")
    if not key:
        sys.exit("elevenlabs: set ELEVENLABS_API_KEY in the environment (never paste the key into a file or chat)")
    voice = a.voice or os.environ.get("ELEVENLABS_VOICE_ID") or "JBFqnCBsd6RMkjVDRZzb"
    # one request per take keeps the delivery even; <break> tags give the pause that split_takes.py cuts at
    text = f' <break time="{a.pause / 1000:.1f}s" /> '.join(paragraphs(a.inp))
    body = json.dumps({"text": text, "model_id": os.environ.get("ELEVENLABS_MODEL", "eleven_multilingual_v2"),
                       "voice_settings": {"stability": 0.5, "similarity_boost": 0.75}}).encode()
    req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{voice}?output_format=mp3_44100_128",
                                 data=body, headers={"xi-api-key": key, "Content-Type": "application/json",
                                                     "Accept": "audio/mpeg"})
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            mp3 = r.read()
    except urllib.error.HTTPError as e:
        sys.exit(f"elevenlabs: HTTP {e.code}: {e.read()[:500].decode(errors='replace')}")
    with tempfile.TemporaryDirectory() as t:
        p = os.path.join(t, "o.mp3")
        open(p, "wb").write(mp3)
        run(["ffmpeg", "-y", "-v", "error", "-i", p, a.out])


ENGINES = {"sapi": sapi, "say": say, "espeak-ng": espeak, "piper": piper, "elevenlabs": elevenlabs}


def available():
    found = []
    if os.name == "nt" and shutil.which("powershell"):
        found.append("sapi")
    if shutil.which("say"):
        found.append("say")
    if shutil.which("piper") and os.environ.get("PIPER_MODEL"):
        found.insert(0, "piper")
    if shutil.which("espeak-ng"):
        found.append("espeak-ng")
    return found


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--in", dest="inp")
    ap.add_argument("--out")
    ap.add_argument("--engine", default="auto", choices=["auto"] + list(ENGINES))
    ap.add_argument("--voice", help="voice name (sapi/say/espeak) or ElevenLabs voice id")
    ap.add_argument("--rate", type=int, default=None, help="sapi: -10..10 (0 = normal); say/espeak: words per minute")
    ap.add_argument("--pause", type=int, default=700, help="pause between lines in ms (the take splitter cuts here)")
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args()
    if a.list:
        print("local engines found:", ", ".join(available()) or "none")
        print("elevenlabs:", "key set" if os.environ.get("ELEVENLABS_API_KEY") else "no ELEVENLABS_API_KEY")
        if "sapi" in available():
            print(run(["powershell", "-NoProfile", "-NonInteractive", "-Command", PS_LIST]))
        return
    if not a.inp or not a.out:
        ap.error("--in and --out are required")
    eng = a.engine
    if eng == "auto":
        av = available()
        if not av:
            sys.exit("no local TTS found: on Linux install espeak-ng, or use --engine elevenlabs with a key")
        eng = av[0]
    ENGINES[eng](a)
    if not os.path.exists(a.out) or os.path.getsize(a.out) < 1000:
        sys.exit(f"{eng}: no audio written")
    print(f"{eng}: wrote {a.out}")


if __name__ == "__main__":
    main()
