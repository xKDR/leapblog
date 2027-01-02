#!/usr/bin/env python3
"""Record articles being read aloud, in two voices: George and Lily.

    .venv-audio/bin/python scripts/make-audio.py                        # what is recorded, missing or out of date
    .venv-audio/bin/python scripts/make-audio.py posts/2026/11/my-slug  # record one, or several
    .venv-audio/bin/python scripts/make-audio.py --latest 10            # the newest ten that need it
    .venv-audio/bin/python scripts/make-audio.py --all                  # everything that needs it (many hours)
    .venv-audio/bin/python scripts/make-audio.py --script posts/...     # print what would be read, and how
    add --force to record again although nothing changed

The voices are Kokoro (Apache 2.0), run on this computer: nothing is sent
anywhere. For each article this writes, under audio/ and the article's own path,
    <slug>.json         when each paragraph starts, in each voice (committed)
    <slug>-george.mp3   the recordings (never committed: too large)
    <slug>-lily.mp3
A recording is out of date when the words to be read, or how one of them is
said (audio/pronunciation.yml), have changed since. It can be stopped at any
time: a finished voice is kept. AUDIO.md is the guide.
"""
import argparse
import atexit
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import time

try:
    import soundfile  # noqa: F401
except ImportError:
    sys.exit("Run this with the recording Python: .venv-audio/bin/python " + " ".join(sys.argv) + "  (AUDIO.md, Setting up)")

import audiolib as L
from audiolib import AUDIO, PAUSE, ROOT, articles, notes, pieces, sayings, script, stamp

MODEL = ROOT / "_cache" / "kokoro"
REPO = "hexgrad/Kokoro-82M"
VOICES = {"george": "bm_george", "lily": "bf_lily"}
RATE = 24000


# ---- recording ------------------------------------------------------------

def kokoro(model=True):
    import warnings
    warnings.filterwarnings("ignore")
    import torch
    if not hasattr(torch.jit, "script"):                  # gone from new versions; only an unused add-on asks for it
        torch.jit.script = lambda f=None, *a, **k: f
    import espeakng_loader                                # its data cannot be found at a path over about 150 letters
    data = espeakng_loader.get_data_path()
    if len(data) > 140:
        short = pathlib.Path(tempfile.mkdtemp(prefix="leap-")) / "espeak-ng-data"
        shutil.copytree(data, short)                       # a link would be followed back to the long path
        atexit.register(shutil.rmtree, short.parent, True)
        espeakng_loader.get_data_path = lambda: str(short)
    from kokoro import KModel, KPipeline
    if not model:
        return KPipeline(lang_code="b", repo_id=REPO, model=False)
    from huggingface_hub import hf_hub_download
    for f in ["config.json", "kokoro-v1_0.pth", *(f"voices/{v}.pt" for v in VOICES.values())]:
        if not (MODEL / f).exists():
            print(f"downloading {f}", flush=True)
            hf_hub_download(REPO, f, local_dir=MODEL)
    torch.set_num_threads(4)
    m = KModel(repo_id=REPO, config=str(MODEL / "config.json"), model=str(MODEL / "kokoro-v1_0.pth")).eval()
    return KPipeline(lang_code="b", repo_id=REPO, model=m)


def record(pipe, title, parts, voice, mp3):
    import numpy as np
    import soundfile as sf
    wav, new = mp3.with_suffix(".wav"), mp3.with_suffix(".new.mp3")
    n, starts = 0, []
    try:
        with sf.SoundFile(wav, "w", RATE, 1) as f:
            for kind, text in parts:
                starts.append(round(n / RATE, 2))
                for p in pieces(text):
                    for r in pipe(p, voice=str(MODEL / "voices" / f"{VOICES[voice]}.pt")):
                        a = r.audio.numpy()
                        f.write(a)
                        n += len(a)
                gap = int(RATE * PAUSE[kind])
                f.write(np.zeros(gap))
                n += gap
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav), "-af", "loudnorm=I=-16:TP=-1.5",
                        "-ar", str(RATE), "-ac", "1", "-b:a", "64k", "-metadata", f"title={title}",
                        "-metadata", "album=The Leap Journal", "-metadata", f"artist=Read by {voice.title()}", str(new)], check=True)
        new.replace(mp3)
    finally:
        wav.unlink(missing_ok=True)
        new.unlink(missing_ok=True)
    return {"seconds": round(n / RATE, 2), "starts": starts}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("folders", nargs="*")
    ap.add_argument("--latest", type=int, metavar="N")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--script", action="store_true")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    say = sayings()
    chosen = []
    for f in a.folders:
        p = pathlib.Path(f).resolve()
        p = p.parent if p.name == "index.qmd" else p
        if not (p / "index.qmd").exists():
            sys.exit(f"{f}: no article there")
        chosen.append(p.relative_to(ROOT).as_posix())

    if a.script:
        pipe = kokoro(model=False)
        for folder in chosen or sys.exit("--script needs an article"):
            for kind, text in script(folder, say)[1]:
                print(f"\n{'# ' if kind == 'heading' else ''}{text}")
                for p in pieces(text):
                    print("    " + " ".join(r.phonemes for r in pipe(p)))
        return

    def needs(folder, parts):
        have, now = notes(folder).get("voices", {}), stamp(parts)
        return [v for v in VOICES if a.force or have.get(v, {}).get("stamp") != now]

    if not (chosen or a.all or a.latest):                 # only say how things stand
        known = [f for f in articles() if notes(f)]
        old = [f for f in known if needs(f, script(f, say)[1])]
        print(f"{len(articles())} articles: {len(known) - len(old)} recorded, {len(old)} out of date or half done, {len(articles()) - len(known)} not recorded")
        for f in old:
            print("  out of date: " + f)
        for f in known:
            lost = [v for v in VOICES if not (AUDIO / f"{f}-{v}.mp3").exists()]
            if lost:
                print(f"  not on this computer: {f} ({', '.join(lost)})")
        return

    pipe, done = None, 0
    for folder in chosen or articles():
        if a.latest and done == a.latest:
            break
        title, parts = script(folder, say)
        todo = needs(folder, parts)
        if not todo:
            if chosen:
                print(f"{folder}: up to date")
            continue
        if not pipe:
            if shutil.which("caffeinate"):                # a Mac would fall asleep in the middle; this ends with us
                subprocess.Popen(["caffeinate", "-i", "-w", str(os.getpid())])
            pipe = kokoro()
        out = AUDIO / f"{folder}.json"
        out.parent.mkdir(parents=True, exist_ok=True)
        for v in todo:
            t = time.time()
            made = record(pipe, title, parts, v, AUDIO / f"{folder}-{v}.mp3")
            n = notes(folder)
            n.setdefault("voices", {})[v] = {"stamp": stamp(parts), "words": L.words_stamp(parts),
                                            "bytes": (AUDIO / f"{folder}-{v}.mp3").stat().st_size, **made}
            out.write_text(json.dumps(n) + "\n")
            print(f"{folder}  {v}: {made['seconds'] / 60:.1f} min, made in {(time.time() - t) / 60:.1f} min", flush=True)
        done += 1


main()
