"""film.json in frames, the same way the template's src/edit.ts reads it. Keep the two in step."""
import json
import math


def load(film_path, beats_path):
    film = json.load(open(film_path))
    beats = json.load(open(beats_path))['beats']
    fps = film.get('fps', 30)

    def fr(b):
        n = len(beats)
        at = lambda i: beats[i] if i < n else beats[-1] + (i - n + 1) * (beats[-1] - beats[-2])
        i = math.floor(b)
        return round((at(i) + (b - i) * (at(i + 1) - at(i))) * fps)

    shots = []
    for s in film['shots']:
        if 'ids' in s:
            every = s.get('every', 4)
            labels = s.get('labels') or []
            for j, sid in enumerate(s['ids']):
                shots.append({'id': sid, 'from': s['from'] + every * j, 'to': s['from'] + every * (j + 1),
                              'label': labels[j] if j < len(labels) else None})
        else:
            shots.append({'id': s['id'], 'from': s['from'], 'to': s['to'], 'label': s.get('label')})
    for s in shots:
        s['f0'], s['f1'] = fr(s['from']), fr(s['to'])
    return film, shots, fr, fps
