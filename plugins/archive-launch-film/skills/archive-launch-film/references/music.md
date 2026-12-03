# Music

## Free recordings

The composition being old is not enough: the recording must be free too. These are:

| recording | where | licence |
|---|---|---|
| Kimiko Ishizaka, Bach: The Open Well-Tempered Clavier, Book 1 | archive.org `bach-well-tempered-clavier-book-1` (MP3 + FLAC per piece) | Public Domain Mark |
| Kimiko Ishizaka, The Open Goldberg Variations | archive.org `OpenGoldbergVariations` | CC0 |
| Kimiko Ishizaka, Bach: The Art of the Fugue | archive.org `pandacd-715-js-bach-the-art-of-the-fugue-kunst-der-fuge-bwv-1080` | CC0 |
| Musopen recordings (Chopin, Beethoven symphonies, more) | archive.org `musopen-chopin`, `MusopenCollectionAsFlac`, `musopen-lossless-dvd`, musopen.org | CC0 / Public Domain Mark |

Recordings marked CC BY-NC or with no licence are out for a commercial film.

## Choosing

A steady pulse that builds and comes home. Bach's Prelude in C (BWV 846) is the model: an even
stream of sixteenth notes, so every beat is audible, rising tension through the middle, and a
plain resolution in the last four bars. Variation 1 of the Goldberg Variations is brighter; the
Aria is too slow for cutting. For 60-75 s, keep the opening 10-11 bars and join to the last 4:
the edit hears as one piece if the join goes from a dominant chord (bar 11 of the Prelude, G) to
the closing pedal (bar 32, C7).

## Measuring

`beats.py --grid 4` on a stream of sixteenths gives quarter-note beats that follow the player's
rubato exactly. Check the onset count against the score (the Prelude: 34 bars x 16 notes plus the
final chord = 545; measured 547). Uneven gaps that `beats.py` reports in the part you keep mean
a missed or doubled note: look at the bar starts it prints.

Without `--grid`, `beats.py` tracks the beat (tempo from autocorrelation, beats placed by dynamic
programming). Fine for music with drums or a clear pulse; check the tempo it prints.

## Splicing

Join just before a beat's attack (onset minus 30-40 ms) on both sides; splice_music.py crossfades
70 ms (equal power). Normalised to -1 dBFS, faded over the last 1.6 s. Then `src/beats.json` holds
the beats in film time; count the edit in those.
