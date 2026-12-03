#!/usr/bin/env python3
"""Cut each shot from its source film, never across a scene change.

  cut_clips.py shots.json public/clips [id ...]

shots.json is a list of shots:

  {"id": "a01", "src": "Bridging1937", "t": 950, "need": 1.4}
  {"id": "r1", "src": "nasa07", "t": 13, "need": 2.4, "crop": "auto",
   "url": "https://archive.org/download/<item>/<HD master>.mov"}

- src: a file in sources/ (<src>.mp4, from find_footage.py get) or a path.
- t: the time you saw the shot at on a contact sheet; the clip is placed around it.
- need: seconds of clean picture the shot needs (its slot length plus a little).
- crop: "auto" trims black bars and rounded film-gate corners; or "w:h:x:y" in source pixels.
- url: cut from this (an HD master) instead of the local file; the local file still finds the cuts.

For every shot the script looks 5 s either side of t, finds hard cuts and dark frames (fades),
and puts the clip inside the clean stretch nearest to t. Clips come out 1080 lines high, 30 fps,
silent H.264. Each one's real in-point goes in <out>/clips.json, with the source's licence when
sources/<src>.json exists. A shot whose stretch is too short is reported as SHORT: pick another t.
Note: a dissolve has no hard cut, so it is not found; look at the grid edge_check.py makes.
"""
import json
import os
import sys
import tempfile

import numpy as np
from PIL import Image

from _ff import run

FPS, W, H = 10, 64, 48


def frames(src, a, b):
    tmp = tempfile.mkdtemp()
    run(['-v', 'error', '-ss', f'{max(0, a):.3f}', '-i', src, '-t', f'{b - a:.3f}', '-an',
         '-vf', f'scale={W}:{H}', '-r', str(FPS), os.path.join(tmp, 'f%04d.png')])
    fs = sorted(os.listdir(tmp))
    x = np.stack([np.asarray(Image.open(os.path.join(tmp, f)).convert('L'), np.float32) for f in fs]) if fs else np.zeros((0, H, W))
    for f in fs:
        os.remove(os.path.join(tmp, f))
    os.rmdir(tmp)
    return x


def autocrop(src, t, iw, ih):
    """Content bounds of three frames (black bars off), then 2% more off each side for gate corners."""
    tmp = tempfile.mkdtemp(); boxes = []
    for k, dt in enumerate((-1.0, 0.0, 1.0)):
        p = os.path.join(tmp, f'{k}.png')
        run(['-v', 'error', '-y', '-ss', f'{max(0, t + dt):.3f}', '-i', src, '-frames:v', '1', p])
        g = np.asarray(Image.open(p).convert('L'), np.float32)
        cols, rows = np.where(g.mean(0) > 14)[0], np.where(g.mean(1) > 14)[0]
        if len(cols) and len(rows):
            boxes.append((cols[0], rows[0], cols[-1], rows[-1]))
        os.remove(p)
    os.rmdir(tmp)
    if not boxes:
        return None
    x0, y0 = max(b[0] for b in boxes), max(b[1] for b in boxes)
    x1, y1 = min(b[2] for b in boxes), min(b[3] for b in boxes)
    w, h = x1 - x0, y1 - y0
    mx, my = int(w * 0.02), int(h * 0.02)
    x0, y0, w, h = x0 + mx, y0 + my, w - 2 * mx, h - 2 * my
    return f'{w // 2 * 2}:{h // 2 * 2}:{x0}:{y0}'


def size(path):
    from _ff import ff
    import subprocess
    exe, env = ff('ffprobe')
    r = subprocess.run([exe, '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height',
                        '-of', 'csv=p=0', path], env=env, capture_output=True, text=True, check=True)
    w, h = r.stdout.strip().split(',')[:2]
    return int(w), int(h)


def place(src, t, need):
    a = max(0.0, t - 5)
    x = frames(src, a, t + 5)
    if len(x) < 3:
        return t, False, []
    d = np.abs(np.diff(x, axis=0)).mean(axis=(1, 2))
    thr = max(18.0, 4 * float(np.median(d)) + 6)
    cuts = [a + (i + 1) / FPS for i in np.where(d > thr)[0]]
    dark = [a + i / FPS for i in np.where(x.mean(axis=(1, 2)) < 12)[0]]
    bounds = sorted(set([a] + cuts + dark + [a + len(x) / FPS]))
    best = None
    for p, q in zip(bounds, bounds[1:]):
        p2, q2 = p + 0.12, q - 0.12
        if q2 - p2 >= need:
            st = min(max(t - need / 2, p2), q2 - need)
            dist = abs(st + need / 2 - t)
            if best is None or dist < best[0]:
                best = (dist, st)
    if best:
        return round(best[1], 2), True, cuts
    p, q = max(zip(bounds, bounds[1:]), key=lambda z: z[1] - z[0])
    return round(p + 0.12, 2), False, cuts


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    shots = json.load(open(sys.argv[1])); out = sys.argv[2]; only = set(sys.argv[3:])
    os.makedirs(out, exist_ok=True)
    index_path = os.path.join(out, 'clips.json')
    index = json.load(open(index_path)) if os.path.exists(index_path) else {}
    for s in shots:
        if only and s['id'] not in only:
            continue
        src = s['src'] if os.path.exists(s['src']) else os.path.join('sources', s['src'] + '.mp4')
        if not os.path.exists(src):
            sys.exit(f"{s['id']}: no source {src} (run find_footage.py get {s['src']})")
        st, ok, cuts = place(src, float(s['t']), float(s['need']))
        inp = s.get('url') or src
        if s.get('url'):
            # The local copy is a smaller derivative of the same master: same timeline, other size.
            iw, ih = size(inp)
        else:
            iw, ih = size(src)
        crop = s.get('crop')
        if crop == 'auto':
            crop = autocrop(inp, st + s['need'] / 2, iw, ih)
        vf = (f'crop={crop},' if crop else '') + 'scale=-2:1080:flags=lanczos'
        dest = os.path.join(out, s['id'] + '.mp4')
        run(['-v', 'error', '-y', '-ss', f'{st:.3f}', '-i', inp, '-t', f"{s['need'] + 0.1:.3f}", '-an', '-vf', vf,
             '-r', '30', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', dest])
        meta_path = os.path.join('sources', os.path.basename(s['src']).replace('.mp4', '') + '.json')
        meta = json.load(open(meta_path)) if os.path.exists(meta_path) else {}
        index[s['id']] = {'src': s['src'], 'asked': s['t'], 'in': st, 'seconds': s['need'], 'clean': ok,
                          'crop': crop, 'from_url': s.get('url'), **{k: meta.get(k) for k in
                          ('identifier', 'title', 'year', 'licence', 'licence_url', 'page') if meta.get(k)}}
        near = [round(float(c), 1) for c in cuts if abs(c - s['t']) < 5]
        print(f"{s['id']:<6} {s['src']:<28} asked {s['t']:>7} in {st:>8}  {'clean' if ok else 'SHORT'}  cuts near: {near}", flush=True)
    json.dump(index, open(index_path, 'w'), indent=1)


if __name__ == '__main__':
    main()
