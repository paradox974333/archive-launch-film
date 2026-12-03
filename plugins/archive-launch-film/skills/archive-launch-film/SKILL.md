---
name: archive-launch-film
description: Make a launch film or brand spot from public-domain archive footage (Prelinger Archives, NASA, the Internet Archive) cut on the beat of a free (CC0) score, with one serif word landing on each shot, mono labels, a product reveal, a closing line and an end card, rendered with Remotion at 16:9, 9:16 and 1:1, plus a rights record of every shot. Use it whenever someone wants a launch video, product announcement film, teaser, sizzle reel or brand film "like the AI labs make", a video "with old film clips", "archive footage", "stock footage that's free", a cinematic text-on-footage video, or a launch video for a startup, app, open-source project or model release, even if they don't say "archive" or "Remotion".
---

# Archive launch film

The film this makes: archive footage of people and machines at work, hard cuts that land on the
notes of a piece of music, a sentence that builds one word per shot, small mono labels that tie
the old work to the product, the product itself, one closing line, and the mark on the last chord.
It is a style (many launch films use footage and serif type); what goes in it must be the user's
own words, their own product and freely licensed material. Never copy another company's film,
lines, logo or music.

A finished film of this kind, made with this skill: about 70 seconds, 38 shots from 12 archive
films, Bach's Prelude in C (Kimiko Ishizaka, CC0). `references/example-film.json` is its edit.

## What you need

- Node 20+ and npm (Remotion), Python 3.9+ with `numpy` and `Pillow` (`pip install numpy pillow`).
- ffmpeg. Any ffmpeg on PATH works; without one, the scripts use the copy Remotion installs in the
  project's node_modules (run them from the project folder after `npm install`).
- Internet access to archive.org.

Scripts live in this skill's `scripts/` folder. Run them with `python3 <skill>/scripts/<name>.py`
from the film's project folder (they look for `sources/`, `public/` and `src/` there).

## The workflow

Work through these in order. Each step leaves files the next one reads, so a film can be picked
up again at any step.

### 1. The brief and the script (before any footage)

Get from the user, or the product's site and README: what the product does in one sentence, who
it is for, two to four concrete things it does, the URL, platforms, and any line they love.
Then write the script as beats of a short film (read `references/style.md` for the grammar):

1. **Open** (1 bar): the mark and name on black.
2. **The old way** (2-3 bars): one sentence about how big work used to be done, one word per shot.
3. **Nouns** (1 bar): four people or things, one word per shot, each the literal subject of its shot.
4. **The turn** (1 bar): a short line ("All working at once.").
5. **Labels** (2-3 bars): shots of work, each with a mono label that names a real thing the
   product does, like a task in it (`fix-login · claude-code · build-server`).
6. **Payoff** (1 bar): the biggest shot you have (a launch, a bridge lit at night, a crowd).
7. **Reveal** (2 bars): the line finishes over the product ("fits in one window."), and the
   product shows what it really does (drawn window or a real screenshot).
8. **Closing line** (1 bar), then **end card** on the last chord: mark, name, URL.

Show the user the script as text before you search for footage. It is cheap to change words now.
Every claim in it must be true of the product; labels must name real features.

### 2. Music

Pick a free recording whose shape fits: a steady pulse that builds and resolves. Bach played by
Kimiko Ishizaka (The Open Well-Tempered Clavier, Open Goldberg Variations) and the Musopen
collection on archive.org are CC0. `references/music.md` lists sources and how to check a licence.
Download the file, then measure it:

```bash
python3 <skill>/scripts/beats.py music.flac beats-full.json          # tracked beat
python3 <skill>/scripts/beats.py music.flac beats-full.json --grid 4  # steady note streams: every 4th note
```

If the piece is longer than the film, keep the opening bars and jump to the ending (the
resolution), joining just before a beat's onset:

```bash
python3 <skill>/scripts/splice_music.py music.flac beats-full.json public/music.wav src/beats.json \
    --keep 0:48.53 --keep 136.82: --length 69.5
```

`src/beats.json` is now the film's clock: film.json counts in its beats. Know the beat numbers
where bars start (printed by beats.py) before you lay out the edit.

### 3. Footage

```bash
python3 <skill>/scripts/find_footage.py search typewriter switchboard "control room" assembly
python3 <skill>/scripts/find_footage.py files OnGuard1956          # its files, licence, HD masters
python3 <skill>/scripts/find_footage.py get OnGuard1956 Operator1949_4 MasterHa1936
python3 <skill>/scripts/contact_sheet.py sources/OnGuard1956.mp4 sheets/OnGuard1956.jpg --every 10
```

Search only returns public domain, CC0 and US government material, and `get` refuses anything
else. Look at every contact sheet (open the image) and pick shots for each beat of the script.
`references/sources.md` has collections that work well and what to avoid (logos, trademarks,
recognisable famous people, war footage unless the brief wants it, NASA insignia used as if NASA
endorsed the product).

Write `shots.json` (one entry per shot, see `cut_clips.py`'s header) and cut:

```bash
python3 <skill>/scripts/cut_clips.py shots.json public/clips
```

It places each clip inside a clean stretch (no hard cut, no fade) near the time you gave and
writes `public/clips/clips.json` with the real in-points and licences. Use `"crop": "auto"` for
films with black bars or rounded gate corners (NASA reels, some Prelinger transfers), and `"url"`
to cut a few seconds straight from a multi-gigabyte HD master without downloading it. Then make
one grid of a frame from every clip and look at it: the content must match the word or label it
carries. Recut any that don't.

### 4. The project

```bash
cp -R <skill>/assets/template my-film && cd my-film && npm install
```

Put clips in `public/clips/`, the score in `public/music.wav`, an optional white-on-transparent
mark in `public/mark.png`, and write `src/film.json` (the edit: `references/film-json.md` is the
full format, `references/example-film.json` a 70-second film). `npm run check` must pass.

### 5. Look at stills before rendering

```bash
npx remotion still src/index.ts Film16x9 out/s-0450.jpg --frame=450 --scale=0.5
```

Render stills at the key moments (open, middle of the first sentence, a label shot, the payoff,
the reveal, the closing line, the end card) for all three formats, and look at them. Check text
size and contrast over the footage, that labels sit inside the phone safe area in 9:16 (about
250 px top and 330 px bottom are covered by app chrome), and that crops keep faces and hands.
Adjust `focus` (horizontal crop point, 0-1) per shot for 9:16 and 1:1.

### 6. Render, check, record rights

```bash
npx remotion render src/index.ts Film16x9 out/film-16x9.mp4 --crf=18
npx remotion render src/index.ts Film9x16 out/film-9x16.mp4 --crf=18
npx remotion render src/index.ts Film1x1 out/film-1x1.mp4 --crf=18
python3 <skill>/scripts/edge_check.py out/film-16x9.mp4 src/film.json src/beats.json out/edges-16x9.jpg
python3 <skill>/scripts/rights_table.py src/film.json public/clips/clips.json RIGHTS.md --music "<title, performer, licence, url>"
python3 <skill>/scripts/encode_web.py out/film-16x9.mp4 out/film-16x9-web.mp4
```

Open the edge-check picture: every shot's `in` and `out` frames must show the same shot. Fix any
that don't before handing the film over. `RIGHTS.md` must list a free licence for every shot.

### 7. Hand over

Give the user the three masters, the web copies, `RIGHTS.md`, and post text for each platform
(`references/publish.md` has sizes, limits and a credit line). Posting publishes in their name:
ask which accounts, and post only where they say.

## Things that make the film work

- **Cut on the music.** Every cut on a beat (a slot of one beat is about 1.0-1.2 s), the closing
  line one word every half beat, the end card on the final chord. A film cut off the beat feels
  amateur even when nobody can say why.
- **The word is the shot.** "Operators." over an operator. "Machines." over machines. When the
  word is abstract ("used", "a"), the shot carries the sentence's mood instead.
- **One idea per line, nothing said twice.** If a line is in the film, don't repeat it on the
  page that hosts the film or in the post text.
- **People over machines, hands over faces of the famous.** Ordinary workers in public-domain
  films are what make this style warm.
- **Leave room.** The words sit in the centre with a soft dark scrim; labels low left; nothing
  else on the footage.
