"""Find an ffmpeg/ffprobe to run.

Order: $FFMPEG_DIR, then ffmpeg on PATH, then the copy Remotion ships inside a project's
node_modules (@remotion/compositor-*). Remotion's copy only has a few filters (scale, crop,
format), so every script here sticks to those. It also needs its own folder on the library
path, which ff() sets.
"""
import glob
import os
import shutil
import subprocess
import sys


def _remotion_dirs():
    roots = [os.getcwd(), os.environ.get('FILM_PROJECT', '')]
    for root in filter(None, roots):
        for pat in ('node_modules/@remotion/compositor-*', '*/node_modules/@remotion/compositor-*'):
            for d in sorted(glob.glob(os.path.join(root, pat))):
                if os.path.exists(os.path.join(d, 'ffmpeg')) or os.path.exists(os.path.join(d, 'ffmpeg.exe')):
                    yield d


def ff(tool='ffmpeg'):
    """Return (path, env) for ffmpeg or ffprobe."""
    env = dict(os.environ)
    d = os.environ.get('FFMPEG_DIR')
    if d:
        return os.path.join(d, tool), _libpath(env, d)
    found = shutil.which(tool)
    if found:
        return found, env
    for d in _remotion_dirs():
        exe = os.path.join(d, tool + ('.exe' if os.name == 'nt' else ''))
        if os.path.exists(exe):
            return exe, _libpath(env, d)
    sys.exit(f'No {tool} found. Install ffmpeg, or run from a Remotion project after `npm install` '
             f'(its bundled copy is used), or set FFMPEG_DIR.')


def _libpath(env, d):
    for key in ('DYLD_LIBRARY_PATH', 'LD_LIBRARY_PATH'):
        env[key] = d + (os.pathsep + env[key] if env.get(key) else '')
    return env


def run(args, tool='ffmpeg', **kw):
    exe, env = ff(tool)
    return subprocess.run([exe, *args], env=env, check=True, **kw)


def duration(path):
    exe, env = ff('ffprobe')
    r = subprocess.run([exe, '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path],
                       env=env, capture_output=True, text=True, check=True)
    return float(r.stdout.strip())
