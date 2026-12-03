# src/film.json

The whole edit, counted in beats: indices into `src/beats.json` "beats" (beat 0 is the first
beat of the music). Fractions are allowed (16.5 = halfway between beats 16 and 17); past the last
beat the tempo carries on. `src/edit.ts` and `scripts/edit.py` read this file the same way.

```jsonc
{
  "fps": 30,
  "seconds": 69.5,                      // film length (the music is cut to it)
  "music": "music.wav",                 // in public/; null for a silent film
  "brand": { "name": "Acme", "url": "acme.dev", "note": "Mac · Windows · Linux", "mark": "mark.png" },
  "colors": { "accent": "#f2c4a2", "accentInk": "#2b1b10" },   // labels' dot, accent words, end card
  "grade": { "contrast": 1.1, "brightness": 0.84, "saturate": 0.85, "sepia": 0.12 },  // optional

  "open": { "to": 16 },                 // mark + name from beat 0 to here

  "shots": [
    // a run of shots, one every `every` beats from `from`:
    { "from": 16, "every": 4, "ids": ["a01", "a02", "a03"] },
    // labels go with a run, one per shot ([bright part, dim part]):
    { "from": 96, "every": 4, "ids": ["l01", "l02"], "labels": [["fix-login", "claude-code · build-server"], ["migrate-db", "codex · gpu-box"]] },
    // or one shot with its own length:
    { "id": "r1", "from": 144, "to": 152, "label": ["ship-release", "done"] }
  ],
  "focus": { "a01": 0.45, "a06": 0.65 },   // horizontal crop point per shot (0 left … 1 right), default 0.5

  "lines": [
    // a sentence that builds, one word per beat step, held until `until`:
    { "text": "Big things used to take a room full of people.", "from": 16, "every": 4, "until": 64 },
    // one word at a time, each replacing the last:
    { "words": ["Operators.", "Typists.", "Builders.", "Machines."], "from": 64, "every": 4, "one": true },
    // explicit beats per word, and words drawn in the accent colour:
    { "text": "All working at once.", "beats": [80, 84, 88, 92], "until": 96, "accent": [] }
  ],

  "product": {
    "from": 176, "to": 208,
    "headlines": [
      // `shown`: how many words are already on screen when the reveal starts (the sentence carries on)
      { "text": "Now the whole room fits in one window.", "shown": 4, "beats": [0, 0, 0, 0, 176, 180, 184, 188] },
      // words that share a beat land 4 frames apart
      { "text": "Every agent. Every machine.", "beats": [192, 192, 200, 200] }
    ],
    // either a drawn window …
    "window": {
      "title": "Sessions", "rowsFrom": 1, "rowEvery": 2,     // rows land from beat from+1, every 2 beats
      "groups": [
        { "name": "Working", "rows": [
          { "icon": "icons/claude.svg", "title": "Fix login", "sub": "Claude Code on build-server · Editing auth.ts", "dot": "#4da3f5" },
          { "icon": "mark", "title": "Ship release", "sub": "Operator · 11 sessions finished", "dot": "#3ccf8e" }
        ] }
      ]
    },
    // … or a real screenshot (in public/), used instead of the window when set:
    "image": null
  },

  "closing": { "text": "Build like a room full of people.", "from": 208, "every": 2, "until": 224, "accent": ["people."] },
  "end": { "from": 224 }
}
```

Notes

- A row's `icon` is a file in `public/` (SVG or PNG, drawn on a light tile), `"mark"` for the
  brand mark, or left out for the title's first letter.
- The film texture (grade, grain, vignette) covers the footage from the first shot to the last.
- Words are white serif (Newsreader Light) centred on the footage; labels are IBM Plex Mono low
  left. Both fonts load from Google Fonts at render time (network needed).
- Product headlines sit above the window; keep them short (one line at 16:9).
