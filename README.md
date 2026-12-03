# archive-launch-film

An open-source [Claude Code](https://claude.ai/code) skill that makes a launch film the way the AI labs do: public-domain archive footage, hard cuts on the notes of a free score, one serif word per shot, mono labels, a product reveal, a closing line, and an end card — rendered with [Remotion](https://www.remotion.dev/) at **16:9**, **9:16** and **1:1**, with a rights record for every shot.

Made by cutting [HyperOrbs](https://code.hyperorbs.com/#film)'s own launch film *A room full of people* down to a repeatable workflow. The skill never copies another company's film, lines, logo or music — only the grammar (footage + serif type + music).

<p align="center">
  <img src="docs/example-still.jpg" alt="Still from an archive launch film" width="720" />
</p>

**Watch the worked example:** [YouTube](https://www.youtube.com/watch?v=6G4IW-1eDWQ) · [X](https://x.com/manoj31671/status/2128175091003613559) · [code.hyperorbs.com/#film](https://code.hyperorbs.com/#film)

## Install in Claude Code

```bash
claude plugin marketplace add paradox974333/archive-launch-film
claude plugin install archive-launch-film@archive-launch-film
```

Or clone this repo and point Claude at `plugins/archive-launch-film/skills/archive-launch-film/`.

Then ask something like:

> Make a 60-second launch film for my product, like the Anthropic archive-footage spots. Use free footage from archive.org.

## What you get

| Step | What the skill does |
|---|---|
| Script | Opens → old-way sentence → nouns → turn → mono labels → payoff → product reveal → closing line → end card |
| Music | Measures note onsets of a CC0 recording (`beats.py`), splices opening + ending on the bar (`splice_music.py`) |
| Footage | Searches archive.org for public-domain / CC0 / US-gov only (`find_footage.py`), contact sheets, clean cuts (`cut_clips.py`) |
| Render | Remotion template at three aspect ratios, grain + vignette, serif words, mono labels, drawn product window |
| QC | First/last frame of every shot (`edge_check.py`), upload-size encode (`encode_web.py`), `RIGHTS.md` |

## Requirements

- Node 20+ and npm
- Python 3.9+ with `numpy` and `Pillow` (`pip install numpy pillow`)
- ffmpeg on PATH, or Remotion's bundled copy after `npm install` in the film project
- Internet access to [archive.org](https://archive.org)

## Repo layout

```
archive-launch-film/
├── .claude-plugin/marketplace.json          # Claude Code marketplace
├── plugins/archive-launch-film/
│   ├── .claude-plugin/plugin.json
│   └── skills/archive-launch-film/
│       ├── SKILL.md                         # the skill
│       ├── scripts/                         # find / cut / beat / splice / QC
│       ├── references/                      # style, sources, music, film.json, publish
│       ├── assets/template/                 # Remotion project you copy
│       └── evals/                           # skill-creator test cases
└── docs/                                    # stills from the smoke test
```

## Quick smoke (no Claude)

```bash
S=plugins/archive-launch-film/skills/archive-launch-film
cp -R $S/assets/template /tmp/my-film && cd /tmp/my-film && npm install
python3 $S/scripts/find_footage.py search switchboard typewriter --rows 5
# …then follow SKILL.md from music → cut → film.json → render
```

A full pipeline run (search → download → beats → cut → Remotion → edge check → rights → web encode) passed on 2026-12-02; see `docs/SMOKE.md`.

## Licence

- **This repo (skill, scripts, Remotion template):** [MIT](LICENSE)
- **Footage and music you download:** whatever their own licence says. The scripts only fetch public domain, CC0, Public Domain Mark, or US government works. Always keep the `RIGHTS.md` the skill writes next to the film.

## Credits

Workflow distilled from HyperOrbs' film *A room full of people* (2026-12-02): Prelinger Archives + NASA Resource Reels + Kimiko Ishizaka's Bach (Public Domain Mark). Built with the Anthropic skill-creator.
