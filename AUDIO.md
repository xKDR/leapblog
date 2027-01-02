# Articles read aloud

Each article can have two recordings, and the reader chooses between them:
**George** (male) and **Lily** (female), both British. They are made on our own
computer with [Kokoro](https://huggingface.co/hexgrad/Kokoro-82M), a free voice
model (Apache 2.0 licence). Nothing is sent to an outside service, and nothing
runs in the reader's browser except an ordinary audio player. That is what lets
it keep playing when the phone is locked or the reader changes tabs.

## The parts

| File | What it does |
|---|---|
| `scripts/make-audio.py` | records articles |
| `audio/pronunciation.yml` | how to say SEBI, lakh, people's names |
| `audio/posts/…/<slug>.json` | length, and when each paragraph starts (committed) |
| `audio/posts/…/<slug>-george.mp3`, `-lily.mp3` | the recordings (never committed: too large) |
| `scripts/add-audio.py` | runs in every build; gives each article page the addresses of its recordings, and marks each paragraph that is read |
| `scripts/audiolib.py` | shared by the two: which words of an article are read |

An article without a recording shows no player. The player itself (its look and
its buttons) is separate from all of this: it reads the block
`<script type="application/json" id="leap-audio">` that `add-audio.py` writes.

## Setting up (once on each computer)

You need `uv` and `ffmpeg` (`brew install uv ffmpeg`). Then, in the repository
folder:

```sh
uv venv --python 3.12 .venv-audio
uv pip install --python .venv-audio/bin/python -r scripts/requirements-audio.txt
```

The first recording downloads the voices (about 330 MB) into `_cache/kokoro/`.

## Recording an article

```sh
# 1. read what will be said, before spending time on it
.venv-audio/bin/python scripts/make-audio.py --script posts/2026/11/my-slug
# 2. record it in both voices
.venv-audio/bin/python scripts/make-audio.py posts/2026/11/my-slug
# 3. commit the .json file it wrote, and upload the two MP3s (below)
```

With no article named, the script says what is recorded, missing or out of
date. `--latest 5` records the newest five that need it, and `--all` does
everything, which takes many hours. It can be stopped at any time, and starts
again where it left off. Run one at a time: it needs a lot of memory. A Mac is
kept awake while it records, as long as the lid is open and it is plugged in.

What is read, in order: the title, the authors' names, the abstract, the
article, and a last line saying the voice is computer-generated. What is left
out: references, footnotes, pictures and their captions, and code. Where there
is a table, or a formula on a line of its own, the voice says so.

## When an article is edited

If its words change, the next build warns and leaves its player out, because the
voice would no longer match the page. Record it again to bring it back. Changes
to pictures, topics or references do not matter.

## Names, and words said wrongly

`audio/pronunciation.yml` is a list anyone can edit. Each line has the word and
how it sounds, in plain syllables with the stressed one in capitals:

```
Mascarenhas: mas-kuh-REN-us
```

The key to the sounds is at the top of that file. To check names by ear:

```sh
.venv-audio/bin/python scripts/make-audio.py --names
```

This makes `_cache/names.html`, a page where each author's name can be played,
corrected in a box, and copied out as lines for the list. The list also holds Indian
places, Indian words, and abbreviations: which are said as a word (SEBI) and
which letter by letter (CoC). Names are said with the right syllables and stress
in the voices' own British sounds, which was chosen by ear over Indian sounds.

After a change, run `make-audio.py` on the article again. Only the paragraphs
with the changed word are read again (the rest are kept in `_cache/audio/`), so
it takes a minute, not ten. A new author needs a line before the first recording.

## Where the MP3s live

Not in git, and not with the website's own files: all 288 articles in two
voices come to about 3.5 GB, and GitHub Pages allows 1 GB. They go on a file
host, under the same paths as in `audio/`. The suggestion is Cloudflare R2
(10 GB free, no charge for downloads). **This is not set up yet.**

When it is, build the site with the host's address:

```sh
LEAP_AUDIO_BASE=https://audio.example.org quarto render
```

The build checks that each MP3 is there and is the latest, and leaves out any
that is not. Without `LEAP_AUDIO_BASE`, it uses the MP3s on your own computer, which
is right for a preview.
