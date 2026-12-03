#!/usr/bin/env python3
"""Find, inspect and download public-domain films on archive.org.

  find_footage.py search typewriter switchboard "control room" [--collections prelinger,nasa,FedFlix] [--rows 15]
  find_footage.py files <identifier>
  find_footage.py get <identifier> [--out sources] [--file NAME --as SHORT]

`search` only returns items whose licence field is public domain, CC0 or the Public Domain Mark,
plus NASA's own collections (NASA's films are US government works). Other archives of government
films (FedFlix, the National Archives) also hold foreign and private films, so there only items
with a free licence field count. `get` saves the film as sources/<identifier>.mp4 and its metadata as
sources/<identifier>.json; cut_clips.py and rights_table.py read that metadata later. For an item
that holds several films (NASA's reels), pick one with --file and save it under its own name with
--as (sources/<SHORT>.mp4), so each part keeps its own metadata.
"""
import argparse
import json
import os
import sys
import urllib.parse
import urllib.request

UA = {'User-Agent': 'archive-launch-film/1.0 (+https://github.com/paradox974333/archive-launch-film)'}
FREE = ('publicdomain', 'zero/1.0', 'mark/1.0')
GOV = {'nasa', 'nasa-apollo-multimedia-gallery', 'jsc-pao-video-collection',
       'johnsonspacecentervideocollection', 'kennedyspacecentermediaarchive', 'nasacastvideo'}


def get_json(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def licence_of(meta):
    lic = meta.get('licenseurl') or ''
    cols = meta.get('collection') or []
    cols = [cols] if isinstance(cols, str) else cols
    if any(k in lic for k in FREE):
        return 'CC0' if 'zero' in lic else 'Public domain', lic
    if GOV & {c.lower() for c in cols}:
        return 'US government work', lic or 'https://www.usa.gov/government-works'
    return None, lic


def search(words, collections, rows):
    out = []
    for w in words:
        w = w.replace('"', '')
        for col in collections:
            free = 'licenseurl:*publicdomain* OR licenseurl:*zero*' + (' OR collection:nasa' if col == 'nasa' else '')
            q = (f'(title:("{w}") OR description:("{w}") OR subject:("{w}")) AND mediatype:movies '
                 f'AND collection:{col} AND ({free})')
            url = ('https://archive.org/advancedsearch.php?' + urllib.parse.urlencode(
                {'q': q, 'rows': rows, 'output': 'json', 'sort[]': 'downloads desc'}) +
                ''.join('&fl[]=' + f for f in ('identifier', 'title', 'year', 'licenseurl', 'collection', 'downloads')))
            docs = [d for d in get_json(url)['response']['docs'] if licence_of(d)[0]]
            if not docs:
                continue
            print(f'\n== {w} in {col}: {len(docs)}')
            for d in docs:
                title = (d.get('title') or '')[:64]
                print(f"  {d['identifier']:<40} {str(d.get('year') or ''):<6} {licence_of(d)[0]:<20} {title}")
                out.append(d)
    return out


def item(identifier):
    return get_json(f'https://archive.org/metadata/{urllib.parse.quote(identifier)}')


VIDEO = ('.mp4', '.mpeg', '.mpg', '.mov', '.m4v', '.ogv', '.mxf', '.avi')


def videos(meta):
    fs = [f for f in meta.get('files', []) if f['name'].lower().endswith(VIDEO)]
    for f in fs:
        f['_h'] = int(f.get('height') or 0)
        f['_mb'] = int(f.get('size') or 0) / 1e6
    return fs


def best(fs):
    """The h.264 MP4 with the most lines that is still a sane download (under 1.5 GB)."""
    mp4 = [f for f in fs if f['name'].lower().endswith('.mp4') and f['_mb'] < 1500]
    if not mp4:
        return None
    return max(mp4, key=lambda f: (f['_h'], '512kb' not in f['name'].lower(), -f['_mb']))


def cmd_files(identifier):
    meta = item(identifier)
    name, lic = licence_of(meta.get('metadata', {}))
    m = meta.get('metadata', {})
    print(f"{identifier}: {m.get('title')} ({m.get('year') or m.get('date') or '?'})")
    print(f"  licence: {name or 'NOT FREE / unknown'}  {lic}")
    fs = videos(meta)
    b = best(fs)
    for f in sorted(fs, key=lambda f: -f['_h']):
        mark = '  <- get' if b and f['name'] == b['name'] else ''
        print(f"  {f['name']:<60} {f.get('format', ''):<14} {f.get('width', '?')}x{f.get('height', '?')} "
              f"{f['_mb']:8.1f} MB {f.get('length', '')}{mark}")
    hd = [f for f in fs if f['_h'] >= 720 and f['_mb'] >= 1500]
    if hd:
        print('  Large HD masters can be cut without downloading them (cut_clips.py "url"):')
        for f in hd:
            print('   ', f"https://archive.org/download/{identifier}/{urllib.parse.quote(f['name'])}")


def cmd_get(identifier, out, fname=None, short=None):
    meta = item(identifier)
    m = meta.get('metadata', {})
    name, lic = licence_of(m)
    if not name:
        sys.exit(f'{identifier}: its licence is not public domain or CC0 ({lic or "none given"}); not downloading.')
    fs = videos(meta)
    f = next((x for x in fs if x['name'] == fname), None) if fname else best(fs)
    if not f:
        sys.exit(f'{identifier}: no MP4 to download (see `files`).')
    os.makedirs(out, exist_ok=True)
    base = short or identifier
    dest = os.path.join(out, base + '.mp4')
    url = f"https://archive.org/download/{identifier}/{urllib.parse.quote(f['name'])}"
    if not os.path.exists(dest) or os.path.getsize(dest) < int(f.get('size') or 0):
        print(f'Downloading {url} ({f["_mb"]:.0f} MB)…', flush=True)
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=120) as r, open(dest + '.part', 'wb') as w:
            while True:
                b = r.read(1 << 20)
                if not b:
                    break
                w.write(b)
        os.replace(dest + '.part', dest)
    info = {'identifier': identifier, 'title': m.get('title'), 'year': m.get('year') or m.get('date'),
            'licence': name, 'licence_url': lic, 'page': f'https://archive.org/details/{identifier}',
            'file': f['name'], 'url': url, 'width': f.get('width'), 'height': f.get('height')}
    json.dump(info, open(os.path.join(out, base + '.json'), 'w'), indent=1)
    print(f'{dest}  [{name}]')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    s = sub.add_parser('search'); s.add_argument('words', nargs='+')
    s.add_argument('--collections', default='prelinger,nasa,FedFlix')
    s.add_argument('--rows', type=int, default=8)
    f = sub.add_parser('files'); f.add_argument('identifier')
    g = sub.add_parser('get'); g.add_argument('identifier', nargs='+')
    g.add_argument('--out', default='sources'); g.add_argument('--file'); g.add_argument('--as', dest='short')
    a = ap.parse_args()
    if a.cmd == 'search':
        search(a.words, a.collections.split(','), a.rows)
    elif a.cmd == 'files':
        cmd_files(a.identifier)
    else:
        for i in a.identifier:
            cmd_get(i, a.out, a.file, a.short)


if __name__ == '__main__':
    main()
