#!/usr/bin/env python3
"""A contact sheet of a film: one frame every N seconds, each labelled with its exact time.

  contact_sheet.py sources/Bridging1937.mp4 sheets/Bridging1937.jpg [--every 10] [--from 0] [--to END]

Every frame is its own exact seek, so the label is the time you pass to cut_clips.py. (Sheets made
with ffmpeg's `-r` output option drift by a frame interval, which picks the wrong shot.) Look at
the sheet, note the times of the shots you want, then make a finer sheet (--every 1) around a
time when a shot is short.
"""
import argparse
import concurrent.futures as cf
import os
import tempfile

from PIL import Image, ImageDraw

from _ff import duration, run


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('video'); ap.add_argument('out')
    ap.add_argument('--every', type=float, default=10.0)
    ap.add_argument('--from', dest='start', type=float, default=0.0)
    ap.add_argument('--to', type=float)
    ap.add_argument('--cols', type=int, default=8)
    ap.add_argument('--width', type=int, default=200)
    a = ap.parse_args()
    end = a.to if a.to is not None else duration(a.video) - 0.5
    times, t = [], a.start
    while t <= end:
        times.append(round(t, 2)); t += a.every
    tmp = tempfile.mkdtemp()

    def grab(i_t):
        i, t = i_t
        out = os.path.join(tmp, f'{i:05d}.jpg')
        run(['-v', 'error', '-y', '-ss', f'{t:.3f}', '-i', a.video, '-frames:v', '1',
             '-vf', f'scale={a.width}:-2', '-q:v', '4', out])
        return out

    with cf.ThreadPoolExecutor(8) as ex:
        files = list(ex.map(grab, enumerate(times)))
    ims = [Image.open(f).convert('RGB') for f in files if os.path.exists(f)]
    if not ims:
        raise SystemExit('no frames')
    w, h = ims[0].size
    rows = (len(ims) + a.cols - 1) // a.cols
    sheet = Image.new('RGB', (a.cols * w, rows * (h + 14)), 'black')
    d = ImageDraw.Draw(sheet)
    for i, (t, im) in enumerate(zip(times, ims)):
        x, y = (i % a.cols) * w, (i // a.cols) * (h + 14)
        sheet.paste(im.resize((w, h)), (x, y + 14))
        d.text((x + 3, y + 1), f'{int(t // 60)}:{t % 60:04.1f}  ({t:g}s)', fill='yellow')
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    sheet.save(a.out, quality=80)
    for f in files:
        os.path.exists(f) and os.remove(f)
    print(a.out, len(ims), 'frames')


if __name__ == '__main__':
    main()
