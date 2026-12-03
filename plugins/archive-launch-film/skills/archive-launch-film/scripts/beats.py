#!/usr/bin/env python3
"""Measure a piece of music: note onsets, the beat, and where the bars start.

  beats.py music.flac beats.json [--grid 4] [--per-bar 4]

Writes {"onsets": [...], "beats": [...], "bars": [...], "tempo": bpm, "duration": s}, all in
seconds. The film cuts on `beats`.

- Without --grid the beat is tracked (onset strength, tempo from autocorrelation, then dynamic
  programming that keeps beats on strong onsets and evenly spaced). Good for most music.
- With --grid N every Nth measured onset is a beat. Use it for music that plays a steady stream
  of notes (Bach preludes, arpeggios, minimal piano): it follows the player's rubato exactly.
  Check the printed note count against the score first (Bach's Prelude in C: 34 bars x 16).
- --per-bar: beats in a bar (default 4); bars[k] is the start of bar k+1.
"""
import argparse
import json
import os
import tempfile
import wave

import numpy as np

from _ff import run

SR, HOP, N = 22050, 256, 2048


def load(path):
    tmp = os.path.join(tempfile.mkdtemp(), 'm.wav')
    run(['-v', 'error', '-y', '-i', path, '-ac', '1', '-ar', str(SR), '-c:a', 'pcm_s16le', tmp])
    w = wave.open(tmp)
    x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    os.remove(tmp)
    return x


def strength(x):
    win = np.hanning(N)
    fr = np.lib.stride_tricks.sliding_window_view(x, N)[::HOP] * win
    S = np.log1p(100 * np.abs(np.fft.rfft(fr, axis=1)))
    flux = np.maximum(0, np.diff(S, axis=0)).sum(axis=1)
    return (flux - flux.mean()) / (flux.std() + 1e-9)


def onsets(env):
    t = (np.arange(len(env)) + 1) * HOP / SR
    k = max(1, int(0.08 * SR / HOP))
    out = []
    for i in range(k, len(env) - k):
        seg = env[i - k:i + k + 1]
        if env[i] == seg.max() and env[i] > np.median(seg) + 0.5 and (not out or t[i] - out[-1] > 0.12):
            out.append(float(t[i]))
    return out


def track(env, lo=60, hi=180, centre=110):
    fps = SR / HOP
    e = np.maximum(env, 0)
    ac = np.correlate(e, e, 'full')[len(e) - 1:]
    lags = np.arange(int(fps * 60 / hi), int(fps * 60 / lo) + 1)
    bpm = 60 * fps / lags
    weight = np.exp(-0.5 * (np.log2(bpm / centre) / 0.9) ** 2)
    period = lags[np.argmax(ac[lags] * weight)]
    # Ellis-style dynamic programming.
    score = e.copy(); back = np.full(len(e), -1)
    for i in range(len(e)):
        a, b = i - 2 * period, i - period // 2
        if b <= 0:
            continue
        js = np.arange(max(0, a), b)
        cost = score[js] - 100 * (np.log((i - js) / period)) ** 2
        j = np.argmax(cost)
        score[i] = e[i] + cost[j]; back[i] = js[j]
    i = int(np.argmax(score[-int(2 * period):]) + len(e) - int(2 * period))
    beats = []
    while i >= 0:
        beats.append(i); i = back[i]
    beats = np.array(beats[::-1])
    return [float((b + 1) * HOP / SR) for b in beats], float(60 * fps / period)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('audio'); ap.add_argument('out')
    ap.add_argument('--grid', type=int, help='every Nth onset is a beat (steady note streams)')
    ap.add_argument('--per-bar', type=int, default=4)
    a = ap.parse_args()
    x = load(a.audio)
    env = strength(x)
    ons = onsets(env)
    if a.grid:
        beats = ons[::a.grid]
        tempo = 60 / float(np.median(np.diff(beats))) if len(beats) > 2 else 0
    else:
        beats, tempo = track(env)
        if ons:  # no beats in the silence before the first note
            beats = [b for b in beats if b >= ons[0] - 0.05]
    bars = beats[::a.per_bar]
    d = np.diff(ons)
    odd = int(((d < 0.6 * np.median(d)) | (d > 1.6 * np.median(d))).sum()) if len(d) else 0
    json.dump({'duration': round(len(x) / SR, 3), 'tempo': round(tempo, 1), 'onsets': [round(v, 3) for v in ons],
               'beats': [round(v, 3) for v in beats], 'bars': [round(v, 3) for v in bars]}, open(a.out, 'w'))
    print(f'{len(ons)} onsets (median gap {np.median(d):.3f}s, {odd} uneven), {len(beats)} beats, '
          f'{tempo:.1f} bpm, {len(bars)} bars, {len(x) / SR:.1f}s -> {a.out}')
    print('first bars at', [round(v, 2) for v in bars[:12]])


if __name__ == '__main__':
    main()
