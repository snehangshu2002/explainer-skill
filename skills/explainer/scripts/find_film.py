#!/usr/bin/env python3
"""Find the cinematic-film skill (the video engine), or install it, then run its setup check.

  python find_film.py              # prints the cinematic-film folder, runs its check_setup.py
  python find_film.py --install    # if missing: git clone github.com/Moh4696/cinematic-skill (MIT)
                                   # into ~/.claude/skills/cinematic-film, then pip install its needs
  python find_film.py --path       # print only the folder (for scripts)

Set CINEMATIC_FILM=<folder with SKILL.md> to use a copy somewhere else.
Stdlib only.
"""
import argparse
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile

REPO = "https://github.com/Moh4696/cinematic-skill.git"
HOME = pathlib.Path.home()


def candidates():
    env = os.environ.get("CINEMATIC_FILM")
    if env:
        yield pathlib.Path(env)
    here = pathlib.Path(__file__).resolve().parent.parent
    for base in (here.parent, HOME / ".claude" / "skills", HOME / ".agents" / "skills", HOME / ".codex" / "skills",
                 HOME / ".cinematic-skill" / "skills"):
        yield base / "cinematic-film"
    # plugin installs keep the repo layout
    for root in (HOME / ".claude" / "plugins",):
        if root.exists():
            for p in root.rglob("cinematic-film/SKILL.md"):
                yield p.parent


def find():
    for c in candidates():
        if (c / "SKILL.md").exists() and (c / "scripts" / "render.py").exists():
            return c
    return None


def install():
    if not shutil.which("git"):
        sys.exit("git is needed to install cinematic-film")
    dest = HOME / ".claude" / "skills" / "cinematic-film"
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as t:
        subprocess.run(["git", "clone", "--depth", "1", REPO, t + "/repo"], check=True)
        shutil.copytree(pathlib.Path(t) / "repo" / "skills" / "cinematic-film", dest, dirs_exist_ok=True)
        shutil.copy(pathlib.Path(t) / "repo" / "LICENSE", dest / "LICENSE")
        shutil.copy(pathlib.Path(t) / "repo" / "requirements.txt", dest / "requirements.txt")
    subprocess.run([sys.executable, "-m", "pip", "install", "-r", str(dest / "requirements.txt")], check=True)
    return dest


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--install", action="store_true")
    ap.add_argument("--path", action="store_true")
    a = ap.parse_args()
    film = find()
    if not film and a.install:
        film = install()
    if not film:
        sys.exit("cinematic-film not found. Ask the user, then run: python find_film.py --install")
    if a.path:
        print(film)
        return
    print(f"cinematic-film: {film}")
    subprocess.run([sys.executable, str(film / "scripts" / "check_setup.py")])


if __name__ == "__main__":
    main()
