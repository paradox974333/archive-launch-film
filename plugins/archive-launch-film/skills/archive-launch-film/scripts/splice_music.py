#!/usr/bin/env python3
"""Cut a piece of music down to the film's length, on the beat, and move the beat map with it.

  splice_music.py music.flac beats.json public/music.wav src/beats.json \
      --keep 0:48.53 --keep 136.82: --length 69.5

Each --keep is start:end in seconds of the original (end may be empty = to the end). Pieces are
joined with a 70 ms equal-power crossfade. Put each join 30-40 ms before a beat's onset
(beats.json "onsets"), the same distance on both sides, so the attack after the join lands
whole: for Bach's Prelude in C, bars 1-11 then 32-35 joins a G chord to C7 and the piece still
resolves. The output is normalised to -1 dBFS and fades out over the last --fade seconds. The
beat map written next holds the beats of the kept pieces, in film time, for the composition.
"""
import argparse
import json
import os
import tempfile
import wave

import numpy as np

from _ff import run


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('audio'); ap.add_argument('beats'); ap.add_argument('out_audio'); ap.add_argument('out_beats')
    ap.add_argument('--keep', action='append', required=True)
    ap.add_argument('--length', type=float, help='film length in seconds (pads or trims)')
    ap.add_argument('--xfade', type=float, default=0.07)
    ap.add_argument('--fade', type=float, default=1.6)
    a = ap.parse_args()
    tmp = os.path.join(tempfile.mkdtemp(), 's.wav')
    run(['-v', 'error', '-y', '-i', a.audio, '-ar', '48000', '-ac', '2', '-c:a', 'pcm_s16le', tmp])
    w = wave.open(tmp); sr = w.getframerate()
    x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32).reshape(-1, 2) / 32768
    total = len(x) / sr
    spans = []
    for k in a.keep:
        s, e = k.split(':')
        spans.append((float(s or 0), float(e) if e else total))
    nx = int(a.xfade * sr)
    t = np.linspace(0, 1, nx)[:, None]
    fo, fi = np.cos(t * np.pi / 2), np.sin(t * np.pi / 2)
    out = None; offsets = []; pos = 0.0
    for i, (s, e) in enumerate(spans):
        lo = int(round(s * sr)) - (nx // 2 if i else 0)
        hi = int(round(e * sr)) + (nx // 2 if i < len(spans) - 1 else 0)
        piece = x[max(0, lo):min(len(x), hi)].copy()
        if out is None:
            out = piece
        else:
            out = np.concatenate([out[:-nx], out[-nx:] * fo + piece[:nx] * fi, piece[nx:]])
        offsets.append((s, e, pos - s))
        pos += e - s
    if a.length:
        n = int(a.length * sr)
        out = out[:n] if len(out) >= n else np.pad(out, ((0, n - len(out)), (0, 0)))
    f = int(a.fade * sr)
    out[-f:] *= np.linspace(1, 0, f)[:, None] ** 2
    out = out / (np.abs(out).max() + 1e-9) * 0.89
    os.makedirs(os.path.dirname(os.path.abspath(a.out_audio)), exist_ok=True)
    o = wave.open(a.out_audio, 'wb'); o.setnchannels(2); o.setsampwidth(2); o.setframerate(sr)
    o.writeframes((out * 32767).astype(np.int16).tobytes()); o.close()
    b = json.load(open(a.beats))
    move = lambda key: [round(v + off, 3) for v in b[key] for (s, e, off) in offsets if s - 0.001 <= v < e - 0.001]
    res = {'duration': round(len(out) / sr, 3), 'tempo': b.get('tempo'), 'beats': move('beats'),
           'onsets': move('onsets'), 'bars': move('bars'), 'joins': [round(s + off, 3) for (s, e, off) in offsets[1:]]}
    json.dump(res, open(a.out_beats, 'w'))
    print(f'{a.out_audio}: {res["duration"]}s, joins at {res["joins"]}; {len(res["beats"])} beats -> {a.out_beats}')


if __name__ == '__main__':
    main()
