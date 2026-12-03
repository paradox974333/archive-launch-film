// Film texture and timing helpers: easing, grain, vignette. Pure functions of the frame, so every
// render of the same frame is identical (no Math.random at render time).
import React, { useMemo } from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';

const clamp01 = (x: number) => (x < 0 ? 0 : x > 1 ? 1 : x);

// CSS-style cubic-bezier easing.
export const bezier = (x1: number, y1: number, x2: number, y2: number) => {
  const ax = 1 - 3 * x2 + 3 * x1, bx = 3 * x2 - 6 * x1, cx = 3 * x1;
  const ay = 1 - 3 * y2 + 3 * y1, by = 3 * y2 - 6 * y1, cy = 3 * y1;
  const sx = (u: number) => ((ax * u + bx) * u + cx) * u;
  const sy = (u: number) => ((ay * u + by) * u + cy) * u;
  const dx = (u: number) => (3 * ax * u + 2 * bx) * u + cx;
  return (t: number) => {
    if (t <= 0) return 0;
    if (t >= 1) return 1;
    let u = t;
    for (let i = 0; i < 8; i++) {
      const e = sx(u) - t;
      if (Math.abs(e) < 1e-6) break;
      const d = dx(u);
      if (Math.abs(d) < 1e-6) break;
      u -= e / d;
    }
    return sy(clamp01(u));
  };
};

export const EASE = { out: bezier(0.22, 1, 0.36, 1), exit: bezier(0.7, 0, 0.84, 0) };
export const ramp = (frame: number, start: number, dur: number, ease = EASE.out) => ease(clamp01((frame - start) / Math.max(1e-6, dur)));

export const hash = (n: number) => {
  const s = Math.sin(n * 127.1 + 311.7) * 43758.5453;
  return s - Math.floor(s);
};

// Six tiles of seeded noise, drawn once in the browser; each frame shows one at a new offset.
const useNoiseTiles = (size = 256) =>
  useMemo(() => {
    if (typeof document === 'undefined') return [] as string[];
    const out: string[] = [];
    for (let k = 0; k < 6; k++) {
      const c = document.createElement('canvas');
      c.width = c.height = size;
      const g = c.getContext('2d')!;
      const img = g.createImageData(size, size);
      let seed = 1013904223 * (k + 1);
      for (let i = 0; i < size * size; i++) {
        seed = (1664525 * seed + 1013904223) >>> 0;
        const v = seed >>> 24;
        img.data[i * 4] = img.data[i * 4 + 1] = img.data[i * 4 + 2] = v;
        img.data[i * 4 + 3] = 255;
      }
      g.putImageData(img, 0, 0);
      out.push(c.toDataURL('image/png'));
    }
    return out;
  }, [size]);

export const Grain: React.FC<{ opacity?: number; scale?: number; blend?: React.CSSProperties['mixBlendMode'] }> = ({
  opacity = 0.12, scale = 1.4, blend = 'overlay',
}) => {
  const f = useCurrentFrame();
  const tiles = useNoiseTiles();
  if (!tiles.length) return null;
  const s = 256 * scale;
  return (
    <AbsoluteFill
      style={{
        pointerEvents: 'none', opacity, mixBlendMode: blend,
        backgroundImage: `url(${tiles[f % tiles.length]})`, backgroundSize: `${s}px ${s}px`,
        backgroundPosition: `${Math.floor(hash(f * 3 + 1) * s)}px ${Math.floor(hash(f * 7 + 2) * s)}px`,
      }}
    />
  );
};

export const Vignette: React.FC<{ strength?: number; inner?: number }> = ({ strength = 0.6, inner = 0.36 }) => (
  <AbsoluteFill
    style={{
      pointerEvents: 'none',
      background:
        `radial-gradient(ellipse 72% 72% at 50% 46%, rgba(0,0,0,0) ${inner * 100}%, rgba(0,0,0,${(strength * 0.32).toFixed(3)}) ${((inner + (1 - inner) * 0.55) * 100).toFixed(1)}%, rgba(0,0,0,${strength}) 100%), ` +
        `radial-gradient(ellipse 100% 100% at 50% 46%, rgba(0,0,0,0) 60%, rgba(0,0,0,${(strength * 0.6).toFixed(3)}) 100%)`,
    }}
  />
);
