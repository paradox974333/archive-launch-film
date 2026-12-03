// Turns film.json (written in beats) into frames. scripts/edit.py does the same in Python for
// edge_check.py and rights_table.py, so keep the two in step.
import film from './film.json';
import beatMap from './beats.json';

export type Label = [string, string];
export type Shot = { id: string; from: number; to: number; focus: number; label?: Label };
export type Line = { words: string[]; at: number[]; until: number; accent: string[] };

export const FILM: any = film;
export const BEATS: number[] = (beatMap as any).beats;
export const FPS: number = FILM.fps ?? 30;
export const DURATION = Math.round((FILM.seconds ?? (beatMap as any).duration) * FPS);

// Beat index -> frame. Fractions sit between two beats; past the last beat the tempo carries on.
export const fr = (b: number) => {
  const n = BEATS.length;
  const at = (i: number) => (i < n ? BEATS[i] : BEATS[n - 1] + (i - n + 1) * (BEATS[n - 1] - BEATS[n - 2]));
  const i = Math.floor(b);
  const t = at(i) + (b - i) * (at(i + 1) - at(i));
  return Math.round(t * FPS);
};

const steps = (from: number, every: number, n: number) => Array.from({ length: n }, (_, j) => from + every * j);

export const SHOTS: Shot[] = (FILM.shots as any[]).flatMap((s) => {
  if (s.ids) {
    const every = s.every ?? 4;
    return s.ids.map((id: string, j: number) => ({
      id, from: s.from + every * j, to: s.from + every * (j + 1),
      focus: FILM.focus?.[id] ?? 0.5, label: s.labels?.[j] ?? undefined,
    }));
  }
  return [{ id: s.id, from: s.from, to: s.to, focus: FILM.focus?.[s.id] ?? 0.5, label: s.label }];
});

// A line's words land on its beats; "one": true shows one word at a time instead of building a sentence.
export const lineOf = (l: any): Line[] => {
  const words: string[] = l.words ?? String(l.text).split(' ');
  const at: number[] = l.beats ?? steps(l.from, l.every ?? 4, words.length);
  if (l.one) {
    const every = l.every ?? 4;
    return words.map((w, j) => ({ words: [w], at: [at[j]], until: l.until ?? at[j] + every, accent: l.accent ?? [] }))
      .map((x, j, all) => ({ ...x, until: j < all.length - 1 ? all[j + 1].at[0] : x.until }));
  }
  return [{ words, at, until: l.until ?? at[at.length - 1] + 4, accent: l.accent ?? [] }];
};

export const LINES: Line[] = (FILM.lines ?? []).flatMap(lineOf);

export const FOOTAGE_FROM = Math.min(...SHOTS.map((s) => s.from));
export const FOOTAGE_TO = Math.max(...SHOTS.map((s) => s.to));
