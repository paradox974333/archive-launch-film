#!/usr/bin/env python3
"""The film's rights record: every shot, where it came from, at what second, under what licence.

  rights_table.py src/film.json public/clips/clips.json RIGHTS.md [--music "Title, performer, licence, URL"]

Reads the shots the film uses (film.json) and the in-points and licences cut_clips.py saved
(clips.json, filled from sources/<item>.json). Any shot whose licence is missing or is not public
domain, CC0 or a US government work is listed under "Check before publishing", and the script
exits with status 1 so it can't be missed.
"""
import argparse
import json
import sys

FREE = ('Public domain', 'CC0', 'US government work')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('film'); ap.add_argument('clips'); ap.add_argument('out')
    ap.add_argument('--music', default='')
    a = ap.parse_args()
    film = json.load(open(a.film)); clips = json.load(open(a.clips))
    ids = []
    for s in film['shots']:
        ids += s['ids'] if 'ids' in s else [s['id']]
    rows, bad = [], []
    for i in dict.fromkeys(ids):
        c = clips.get(i, {})
        lic = c.get('licence') or '?'
        rows.append(f"| {i} | {c.get('title') or c.get('src') or '?'} | {c.get('in', '?')} s | {lic} | {c.get('page') or c.get('from_url') or c.get('src') or ''} |")
        if lic not in FREE:
            bad.append(i)
    name = film.get('brand', {}).get('name', 'The film')
    doc = [f'# {name}: rights record', '', 'Every shot in the film, the source it was cut from, the second it starts at, and its licence.', '']
    if a.music:
        doc += [f'Music: {a.music}', '']
    doc += ['| shot | source | from | licence | item |', '|---|---|---|---|---|', *rows, '']
    doc += ['Public domain footage needs no permission. Credit the archive anyway (it costs nothing and helps others',
            'find it), keep logos and trademarks out of frame, and do not let footage of a government agency or of a',
            'recognisable person suggest that they endorse the product.', '']
    if bad:
        doc += ['## Check before publishing', '', 'No free licence on record for: ' + ', '.join(bad), '']
    open(a.out, 'w').write('\n'.join(doc))
    print(a.out, len(rows), 'shots', ('CHECK: ' + ', '.join(bad)) if bad else 'all free')
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
