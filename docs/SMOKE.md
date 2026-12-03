# Smoke test (2026-12-02)

A clean project built only from this skill's files and scripts, end to end:

1. Copied `assets/template` → `/tmp/alf-smoke/film`, `npm install` (Remotion 4.0.547).
2. `find_footage.py search` / `get` for `Operator1949_4`, `MasterHa1936`, NASA reel `nasa07`.
3. Downloaded Bach Prelude in C (Kimiko Ishizaka, Public Domain Mark).
4. `beats.py --grid 4` → `splice_music.py` → 38 s score, 25 beats.
5. Contact sheets → `shots.json` (9 shots) → `cut_clips.py` (clean in-points).
6. Wrote `src/film.json`, rendered `Film16x9` and `Film9x16` (CRF 18).
7. `edge_check.py` — every shot's in and out frames match.
8. `rights_table.py` — 9 shots, all free → `RIGHTS.md`.
9. `encode_web.py` — 17.6 MB 720p upload copy.

Edge sheet from that run:

![edge check](smoke-edges.jpg)
