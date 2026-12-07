#!/usr/bin/env python3
"""Text file -> WAV narration, for cinematic-film's `tts_say.py --cmd`. Lines (paragraphs) get a pause.

  python tts.py --in take.txt --out take.wav                       # best free voice on this machine
  python tts.py --in take.txt --out take.wav --engine elevenlabs   # needs ELEVENLABS_API_KEY
  python tts.py --list                                             # show the engines and voices found
  python tts.py --setup-piper                                      # pip install piper-tts + download the default voice

Engines, in the order `auto` tries them:
  piper       Piper (github.com/OHF-Voice/piper1-gpl), a local neural voice. Free, offline, natural.
              Used when `piper-tts` is installed and the voice is downloaded (run --setup-piper once).
              Voice: --voice or PIPER_VOICE (default en_US-ljspeech-high, public domain); a name from
              `python -m piper_tts.download_voices` or a path to a .onnx file. Voices live in
              PIPER_DATA_DIR (default ~/.cache/explainer/piper-voices). --speed 1.1 talks 10% faster.
  sapi        Windows built-in voices (System.Speech). Free, offline. Scratch quality.
  say         macOS built-in. Free, offline.
  espeak-ng   Linux/any. Free, offline, robotic.
  elevenlabs  Cloud, best quality. Only when asked: --engine elevenlabs. Key from ELEVENLABS_API_KEY,
              voice from --voice or ELEVENLABS_VOICE_ID. Sends the narration text to ElevenLabs.

Use with cinematic-film (from the film's skill folder):
  python scripts/tts_say.py --project my-film --cmd "python <explainer>/scripts/tts.py --in {txt} --out {out}"
Stdlib only. Piper is GPL-3.0 and is installed separately with pip; this script only runs it.
ffmpeg is needed for elevenlabs (mp3 to wav) and say.
"""
import argparse
import importlib.util
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import urllib.request
import wave

PIPER_DEFAULT_VOICE = "en_US-ljspeech-high"     # public domain dataset: safe for published videos
PIPER_DIR = pathlib.Path(os.environ.get("PIPER_DATA_DIR", pathlib.Path.home() / ".cache" / "explainer" / "piper-voices"))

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


def piper_module():
    """piper-tts >= 1.9 is `piper_tts`; older releases were `piper`."""
    for mod in ("piper_tts", "piper"):
        try:
            if importlib.util.find_spec(mod) and importlib.util.find_spec(mod + ".__main__"):
                return mod
        except (ImportError, ValueError):
            pass
    return None


def piper_voice(a):
    v = a.voice or os.environ.get("PIPER_VOICE") or os.environ.get("PIPER_MODEL") or PIPER_DEFAULT_VOICE
    p = pathlib.Path(v)
    if p.suffix == ".onnx":
        return str(p), p.exists()
    return v, (PIPER_DIR / f"{v}.onnx").exists()


def piper_download(mod, voice):
    PIPER_DIR.mkdir(parents=True, exist_ok=True)
    print(f"piper: downloading voice {voice} to {PIPER_DIR} (about 60-120 MB, once)")
    run([sys.executable, "-m", f"{mod}.download_voices", "--data-dir", str(PIPER_DIR), voice])


def piper(a):
    mod = piper_module()
    if not mod:
        sys.exit("piper: not installed. Run: python tts.py --setup-piper   (or: pip install piper-tts)")
    voice, have = piper_voice(a)
    if not have:
        if voice.endswith(".onnx"):
            sys.exit(f"piper: voice file not found: {voice}")
        piper_download(mod, voice)
    # One clip per line, then an exact pause between lines. A pause inside a line stays short,
    # so cinematic-film's split_takes.py cuts only between lines.
    cmd = [sys.executable, "-m", mod, "--data-dir", str(PIPER_DIR), "-m", voice, "--sentence-silence", "0.25"]
    if a.speed:
        cmd += ["--length-scale", f"{1 / a.speed:.3f}"]
    with tempfile.TemporaryDirectory() as t:
        clips = []
        for i, para in enumerate(paragraphs(a.inp)):
            txt = os.path.join(t, f"{i}.txt")
            open(txt, "w", encoding="utf-8").write(para + "\n")
            wav = os.path.join(t, f"{i}.wav")
            run(cmd + ["--input-file", txt, "-f", wav])
            clips.append(wav)
        with wave.open(clips[0], "rb") as w0:
            params = w0.getparams()
        gap = b"\x00" * (int(params.framerate * a.pause / 1000) * params.sampwidth * params.nchannels)
        with wave.open(a.out, "wb") as out:
            out.setparams(params)
            for i, c in enumerate(clips):
                if i:
                    out.writeframes(gap)
                with wave.open(c, "rb") as w:
                    out.writeframes(w.readframes(w.getnframes()))


def setup_piper(a):
    if not piper_module():
        print("installing piper-tts (GPL-3.0, github.com/OHF-Voice/piper1-gpl) ...")
        run([sys.executable, "-m", "pip", "install", "piper-tts"])
    mod = piper_module()
    if not mod:
        sys.exit("piper-tts did not install; see the pip output above")
    voice, have = piper_voice(a)
    if not have:
        piper_download(mod, voice)
    print(f"piper ready: voice {voice} in {PIPER_DIR}")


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


def available(a=None):
    found = []
    # piper first, but only when its voice is already on disk: auto mode never starts a big download
    if piper_module() and piper_voice(a or argparse.Namespace(voice=None))[1]:
        found.append("piper")
    if os.name == "nt" and shutil.which("powershell"):
        found.append("sapi")
    if shutil.which("say"):
        found.append("say")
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
    ap.add_argument("--speed", type=float, default=None, help="piper: 1.0 normal, 1.1 = 10%% faster, 0.9 = slower")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--setup-piper", action="store_true", help="pip install piper-tts and download the voice")
    a = ap.parse_args()
    if a.setup_piper:
        setup_piper(a)
        return
    if a.list:
        av = available(a)
        print("local engines found:", ", ".join(av) or "none")
        mod = piper_module()
        voice, have = piper_voice(a)
        print("piper:", f"installed ({mod}), voice {voice} {'ready' if have else 'not downloaded: run --setup-piper'}"
              if mod else "not installed: run --setup-piper")
        print("elevenlabs:", "key set" if os.environ.get("ELEVENLABS_API_KEY") else "no ELEVENLABS_API_KEY")
        if "sapi" in av:
            print(run(["powershell", "-NoProfile", "-NonInteractive", "-Command", PS_LIST]))
        return
    if not a.inp or not a.out:
        ap.error("--in and --out are required")
    eng = a.engine
    if eng == "auto":
        av = available(a)
        if not av:
            sys.exit("no local TTS found: run --setup-piper (free neural voice), install espeak-ng, "
                     "or use --engine elevenlabs with a key")
        eng = av[0]
    ENGINES[eng](a)
    if not os.path.exists(a.out) or os.path.getsize(a.out) < 1000:
        sys.exit(f"{eng}: no audio written")
    print(f"{eng}: wrote {a.out}")


if __name__ == "__main__":
    main()
