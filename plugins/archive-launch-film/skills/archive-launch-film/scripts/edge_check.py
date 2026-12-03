#!/usr/bin/env python3
"""After a render: the first and last frame of every shot, side by side, in one picture.

  edge_check.py out/film-16x9.mp4 src/film.json src/beats.json out/edges-16x9.jpg

Each shot appears twice (`<id> in`, `<id> out`). Both must show the same shot. If the `out` frame
shows something else, the clip holds a cut or a dissolve: pick another time for it in
shots.json and run cut_clips.py again for that id. Look at this picture before you call a
render finished; a stray frame of the wrong shot is the most common flaw in this kind of edit.
"""
import concurrent.futures as cf
import os
import sys
import tempfile

from PIL import Image, ImageDraw

from _ff import run
from edit import load


def main():
    if len(sys.argv) != 5:
        sys.exit(__doc__)
    video, film_p, beats_p, out = sys.argv[1:]
    _, shots, _, fps = load(film_p, beats_p)
    probe = [(f"{s['id']} in", (s['f0'] + 0.5) / fps) for s in shots] + [(f"{s['id']} out", (s['f1'] - 1.5) / fps) for s in shots]
    order = {k: i for i, k in enumerate(x for s in shots for x in (f"{s['id']} in", f"{s['id']} out"))}
    probe.sort(key=lambda p: order[p[0]])
    tmp = tempfile.mkdtemp()

    def grab(i_p):
        i, (name, t) = i_p
        p = os.path.join(tmp, f'{i:04d}.jpg')
        run(['-v', 'error', '-y', '-ss', f'{max(0, t):.3f}', '-i', video, '-frames:v', '1', '-vf', 'scale=240:-2', p])
        return name, p

    with cf.ThreadPoolExecutor(8) as ex:
        got = list(ex.map(grab, enumerate(probe)))
    ims = [(n, Image.open(p).convert('RGB')) for n, p in got]
    w, h = ims[0][1].size
    cols = 10 if w > h else 16
    rows = (len(ims) + cols - 1) // cols
    g = Image.new('RGB', (cols * w, rows * (h + 14)), 'black')
    d = ImageDraw.Draw(g)
    for i, (n, im) in enumerate(ims):
        x, y = (i % cols) * w, (i // cols) * (h + 14)
        g.paste(im, (x, y + 14)); d.text((x + 3, y + 1), n, fill='yellow')
    g.save(out, quality=82)
    print(out, len(ims), 'frames')


if __name__ == '__main__':
    main()
