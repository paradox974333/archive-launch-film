#!/usr/bin/env python3
"""Make an upload-size copy of a render (two-pass H.264 to a target size).

  encode_web.py out/film-16x9.mp4 out/film-16x9-web.mp4 [--mb 19] [--size 1280:720]

Grain makes the masters large (100+ MB a minute). Many upload paths cap files (browser
automation tools often at 20 MB, some APIs lower), and sites want something light to embed.
The default size follows the input's shape: 1280x720, 720x1280 or 1080x1080.
"""
import argparse
import os
import subprocess
import tempfile

from _ff import duration, ff, run


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('src'); ap.add_argument('dest')
    ap.add_argument('--mb', type=float, default=19.0)
    ap.add_argument('--size')
    ap.add_argument('--audio-kbps', type=int, default=128)
    a = ap.parse_args()
    exe, env = ff('ffprobe')
    w, h = map(int, subprocess.run([exe, '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height',
                                    '-of', 'csv=p=0', a.src], env=env, capture_output=True, text=True, check=True).stdout.strip().split(',')[:2])
    size = a.size or ('1280:720' if w > h * 1.2 else '720:1280' if h > w * 1.2 else '1080:1080')
    secs = duration(a.src)
    kbps = int(a.mb * 8 * 1024 * 0.95 / secs - a.audio_kbps)
    vf = f'scale={size}:flags=lanczos'
    log = os.path.join(tempfile.mkdtemp(), 'pass')
    run(['-v', 'error', '-y', '-i', a.src, '-vf', vf, '-c:v', 'libx264', '-preset', 'slow', '-b:v', f'{kbps}k',
         '-pass', '1', '-passlogfile', log, '-an', '-f', 'mp4', os.devnull])
    run(['-v', 'error', '-y', '-i', a.src, '-vf', vf, '-c:v', 'libx264', '-preset', 'slow', '-b:v', f'{kbps}k',
         '-maxrate', f'{int(kbps * 1.5)}k', '-bufsize', f'{kbps * 2}k', '-pass', '2', '-passlogfile', log,
         '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', f'{a.audio_kbps}k', '-movflags', '+faststart', a.dest])
    print(a.dest, f'{os.path.getsize(a.dest) / 1e6:.1f} MB', size, f'{kbps} kbps')


if __name__ == '__main__':
    main()
