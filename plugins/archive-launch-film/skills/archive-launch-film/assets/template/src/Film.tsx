// The film: open on the mark, archive shots cut on the beat with one serif word landing on each,
// mono labels, a product reveal, a closing line, then the end card on the last chord.
// Everything it shows comes from film.json; timing comes from beats.json (scripts/beats.py).
import React from 'react';
import { AbsoluteFill, Audio, Img, OffthreadVideo, Sequence, interpolate, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';
import { loadFont as loadSerif } from '@remotion/google-fonts/Newsreader';
import { loadFont as loadMono } from '@remotion/google-fonts/IBMPlexMono';
import { DURATION, FILM, FOOTAGE_FROM, FOOTAGE_TO, LINES, SHOTS, fr, lineOf } from './edit';
import { EASE, Grain, Vignette, hash, ramp } from './texture';

const { fontFamily: SERIF } = loadSerif('normal', { weights: ['300', '400'], subsets: ['latin'] });
const { fontFamily: MONO } = loadMono('normal', { weights: ['400'], subsets: ['latin'] });
const SANS = '-apple-system, BlinkMacSystemFont, "Segoe UI", Inter, "Helvetica Neue", Arial, sans-serif';

const ACCENT = FILM.colors?.accent ?? '#f2c4a2';
const ACCENT_INK = FILM.colors?.accentInk ?? '#2b1b10';
const WHITE = '#ffffff';

const useLayout = () => {
  const { width: W, height: H } = useVideoConfig();
  return { W, H, u: Math.min(W, H) / 1080, portrait: H > W * 1.2, square: Math.abs(W - H) < 10 };
};

// Runs children on film time: a Sequence starting at `by` would otherwise restart the clock at 0.
const FilmClock: React.FC<{ by: number; children: React.ReactNode }> = ({ by, children }) => (
  <Sequence from={-by} layout="none">{children}</Sequence>
);

// ── footage ─────────────────────────────────────────────────────────────────────────────────
const Footage: React.FC<{ id: string; dur: number; focus: number }> = ({ id, dur, focus }) => {
  const f = useCurrentFrame();
  const push = interpolate(f, [0, dur], [1, 1.045]);
  const flicker = 0.035 * (hash(f * 13 + id.length) - 0.5);
  const g = FILM.grade ?? {};
  return (
    <AbsoluteFill style={{ overflow: 'hidden', background: '#000' }}>
      <OffthreadVideo
        src={staticFile(`clips/${id}.mp4`)}
        muted
        style={{
          width: '100%', height: '100%', objectFit: 'cover', objectPosition: `${focus * 100}% 42%`,
          transform: `scale(${push})`,
          filter: `contrast(${g.contrast ?? 1.1}) brightness(${((g.brightness ?? 0.84) + flicker).toFixed(3)}) saturate(${g.saturate ?? 0.85}) sepia(${g.sepia ?? 0.12})`,
        }}
      />
    </AbsoluteFill>
  );
};

// ── words ───────────────────────────────────────────────────────────────────────────────────
const Word: React.FC<{ w: string; at: number; accent?: boolean; color?: string }> = ({ w, at, accent, color = WHITE }) => {
  const t = ramp(useCurrentFrame(), at, 9);
  return (
    <span style={{
      display: 'inline-block', opacity: t, color: accent ? ACCENT : color,
      transform: `translateY(${((1 - t) * 0.14).toFixed(3)}em)`, filter: `blur(${((1 - t) * 6).toFixed(2)}px)`,
    }}>{w}</span>
  );
};

// The whole sentence is laid out from the start (unshown words keep their place), so the
// words already on screen never move when the next one lands.
const Sentence: React.FC<{ words: string[]; at: number[]; accent?: string[]; size: number; maxW: number; shadow?: boolean; color?: string }> = ({
  words, at, accent = [], size, maxW, shadow = true, color,
}) => (
  <div style={{
    fontFamily: SERIF, fontWeight: 300, fontSize: size, lineHeight: 1.12, letterSpacing: '-0.02em', textAlign: 'center',
    maxWidth: maxW, margin: '0 auto', textWrap: 'balance' as any,
    textShadow: shadow ? '0 2px 28px rgba(0,0,0,0.55), 0 0 2px rgba(0,0,0,0.35)' : undefined,
  }}>
    {words.map((w, i) => (
      <React.Fragment key={i}>
        {i > 0 ? ' ' : null}
        <Word w={w} at={at[i]} accent={accent.includes(w)} color={color} />
      </React.Fragment>
    ))}
  </div>
);

// Words sharing a beat land a few frames apart, in order.
const frames = (beats: number[]) => beats.map((b, i) => fr(b) + 4 * beats.slice(0, i).filter((x) => x === b).length);

const Label: React.FC<{ label: [string, string] }> = ({ label }) => {
  const { u, portrait } = useLayout();
  const t = ramp(useCurrentFrame(), 1, 6);
  return (
    <AbsoluteFill style={{ opacity: t }}>
      <div style={{ position: 'absolute', left: 0, right: 0, bottom: 0, height: (portrait ? 620 : 260) * u, background: 'linear-gradient(rgba(0,0,0,0), rgba(0,0,0,0.55))' }} />
      <div style={{
        position: 'absolute', left: 64 * u, bottom: (portrait ? 400 : 58) * u, maxWidth: portrait ? 960 * u : undefined,
        display: 'flex', flexWrap: 'wrap', alignItems: 'center', columnGap: 14 * u, rowGap: 6 * u,
        fontFamily: MONO, fontSize: (portrait ? 32 : 30) * u, textShadow: '0 1px 14px rgba(0,0,0,0.8)',
      }}>
        <span style={{ width: 11 * u, height: 11 * u, borderRadius: 11 * u, background: ACCENT, boxShadow: `0 0 ${12 * u}px ${ACCENT}99` }} />
        <span style={{ color: 'rgba(255,255,255,0.97)' }}>{label[0]}</span>
        {label[1] ? <span style={{ color: 'rgba(255,255,255,0.4)' }}>·</span> : null}
        {label[1] ? <span style={{ color: 'rgba(255,255,255,0.68)' }}>{label[1]}</span> : null}
      </div>
    </AbsoluteFill>
  );
};

// ── brand mark: a white-on-transparent PNG, tinted to any colour ────────────────────────────
const Mark: React.FC<{ size: number; color: string }> = ({ size, color }) => {
  if (!FILM.brand?.mark) return null;
  const url = `url(${staticFile(FILM.brand.mark)})`;
  return <div style={{ width: size, height: size, background: color, WebkitMaskImage: url, maskImage: url, WebkitMaskSize: 'contain', maskSize: 'contain', WebkitMaskRepeat: 'no-repeat', maskRepeat: 'no-repeat', WebkitMaskPosition: 'center', maskPosition: 'center' }} />;
};

// ── product: a window drawn in the product's colours (or a screenshot) ─────────────────────
const AppWindow: React.FC<{ base: number; s: number; w: number }> = ({ base, s, w }) => {
  const f = useCurrentFrame();
  const win = FILM.product.window;
  const c = { bg: win.bg ?? '#141414', chrome: win.chrome ?? '#0d0d0d', text: win.text ?? '#ebebeb' };
  let k = 0;
  return (
    <div style={{
      width: w * s, borderRadius: 22 * s, overflow: 'hidden', background: c.bg, fontFamily: SANS, border: '1px solid rgba(255,255,255,0.09)',
      boxShadow: `0 ${40 * s}px ${120 * s}px rgba(0,0,0,0.7), 0 ${8 * s}px ${24 * s}px rgba(0,0,0,0.5)`,
    }}>
      <div style={{ height: 54 * s, background: c.chrome, display: 'flex', alignItems: 'center', position: 'relative', borderBottom: '1px solid rgba(255,255,255,0.06)' }}>
        <div style={{ display: 'flex', gap: 9 * s, marginLeft: 20 * s }}>
          {['#ff5f57', '#febc2e', '#28c840'].map((d) => <span key={d} style={{ width: 13 * s, height: 13 * s, borderRadius: 13 * s, background: d }} />)}
        </div>
        <div style={{ position: 'absolute', left: 0, right: 0, textAlign: 'center', color: c.text, fontSize: 19 * s, fontWeight: 600 }}>{win.title}</div>
      </div>
      <div style={{ padding: `${16 * s}px ${30 * s}px ${22 * s}px` }}>
        {(win.groups as any[]).map((g) => (
          <div key={g.name ?? k}>
            {g.name ? <div style={{ color: 'rgba(255,255,255,0.45)', fontSize: 16 * s, fontWeight: 500, margin: `${12 * s}px 0 ${4 * s}px` }}>{g.name}</div> : null}
            {(g.rows as any[]).map((r) => {
              const t = ramp(f, fr(base + (win.rowsFrom ?? 1) + (win.rowEvery ?? 2) * k++), 10);
              return (
                <div key={r.title} style={{ display: 'flex', alignItems: 'center', gap: 18 * s, height: 66 * s, opacity: t, transform: `translateY(${((1 - t) * 14 * s).toFixed(2)}px)` }}>
                  <div style={{ width: 46 * s, height: 46 * s, borderRadius: 11 * s, background: '#f4f4f2', display: 'grid', placeItems: 'center', flexShrink: 0, color: '#141414', fontWeight: 700, fontSize: 20 * s }}>
                    {r.icon === 'mark' ? <Mark size={28 * s} color="#141414" /> : r.icon ? <Img src={staticFile(r.icon)} style={{ width: 31 * s, height: 31 * s }} /> : (r.title[0] ?? '')}
                  </div>
                  <div style={{ flex: 1, minWidth: 0 }}>
                    <div style={{ color: c.text, fontSize: 22 * s, fontWeight: 500, lineHeight: 1.22 }}>{r.title}</div>
                    {r.sub ? <div style={{ color: 'rgba(255,255,255,0.48)', fontSize: 17.5 * s, lineHeight: 1.3, whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>{r.sub}</div> : null}
                  </div>
                  {r.dot ? <span style={{ width: 10 * s, height: 10 * s, borderRadius: 10 * s, background: r.dot, flexShrink: 0 }} /> : null}
                </div>
              );
            })}
          </div>
        ))}
      </div>
    </div>
  );
};

const Product: React.FC = () => {
  const f = useCurrentFrame();
  const P = FILM.product;
  const { u, W, H, portrait, square } = useLayout();
  const rise = ramp(f, fr(P.from), 16);
  const drift = interpolate(f, [fr(P.from), fr(P.to)], [1, 1.025]);
  const size = (portrait ? 72 : square ? 56 : 60) * u;
  const maxW = portrait ? 940 * u : W * 0.86;
  const headTop = (portrait ? 290 : square ? 66 : 70) * u;
  const winTop = (portrait ? 560 : square ? 186 : 178) * u;
  const heads: any[] = P.headlines ?? [];
  return (
    <AbsoluteFill style={{ background: '#000' }}>
      <AbsoluteFill style={{ background: 'radial-gradient(ellipse 70% 60% at 50% 0%, rgba(70,56,44,0.55), rgba(0,0,0,0) 70%)' }} />
      {heads.map((h, i) => {
        const [line] = lineOf(h);
        const shown = h.shown ?? 0;
        const at = frames(line.at).map((x, j) => (j < shown ? -99 : x));
        const next = heads[i + 1];
        const out = next ? ramp(f, frames(lineOf(next)[0].at)[next.shown ?? 0] - 7, 7, EASE.exit) : 0;
        if (f < Math.min(...at.filter((x) => x > -99), Infinity) - 1 && shown === 0) return null;
        return (
          <div key={i} style={{ position: 'absolute', top: headTop, left: 0, right: 0, opacity: 1 - out, filter: `blur(${(out * 8).toFixed(2)}px)` }}>
            <Sentence words={line.words} at={at} accent={line.accent} size={size} maxW={maxW} shadow={false} />
          </div>
        );
      })}
      <div style={{ position: 'absolute', top: winTop, left: 0, width: W, display: 'flex', justifyContent: 'center', opacity: rise, transform: `translateY(${((1 - rise) * 60 * u).toFixed(1)}px) scale(${drift})`, transformOrigin: '50% 0%' }}>
        {P.image ? (
          <Img src={staticFile(P.image)} style={{ width: (portrait ? 1000 : square ? 940 : 1240) * u, borderRadius: 18 * u, boxShadow: `0 ${40 * u}px ${120 * u}px rgba(0,0,0,0.7)` }} />
        ) : (
          <AppWindow base={P.from} s={(portrait ? 1.12 : square ? 0.92 : 1.14) * u} w={portrait ? 920 : square ? 1060 : 1080} />
        )}
      </div>
      <div style={{ position: 'absolute', left: 0, right: 0, height: H * 0.14, bottom: 0, background: 'linear-gradient(rgba(0,0,0,0), rgba(0,0,0,0.85))' }} />
    </AbsoluteFill>
  );
};

// ── open, closing line, end card ────────────────────────────────────────────────────────────
const Open: React.FC = () => {
  const f = useCurrentFrame();
  const { u } = useLayout();
  const to = FILM.open?.to ?? 16;
  const m = ramp(f, fr(0), 26);
  const w = ramp(f, fr(Math.min(4, to / 4)), 22);
  const out = ramp(f, fr(to) - 14, 12, EASE.exit);
  return (
    <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center', flexDirection: 'column', opacity: 1 - out }}>
      <div style={{ opacity: m, filter: `blur(${((1 - m) * 10).toFixed(2)}px)`, transform: `scale(${(0.92 + 0.08 * m).toFixed(4)}) rotate(${((1 - m) * -20).toFixed(2)}deg)` }}>
        <Mark size={124 * u} color={WHITE} />
      </div>
      <div style={{ marginTop: 28 * u, fontFamily: SERIF, fontWeight: 300, fontSize: 64 * u, letterSpacing: '-0.03em', color: WHITE, opacity: w }}>{FILM.brand?.name}</div>
    </AbsoluteFill>
  );
};

const Closing: React.FC = () => {
  const { u, portrait, W } = useLayout();
  const [line] = lineOf(FILM.closing);
  return (
    <AbsoluteFill style={{ background: '#000', justifyContent: 'center' }}>
      <Sentence words={line.words} at={frames(line.at)} accent={line.accent} size={(portrait ? 86 : 80) * u} maxW={portrait ? 900 * u : W * 0.9} shadow={false} />
    </AbsoluteFill>
  );
};

const EndCard: React.FC = () => {
  const f = useCurrentFrame();
  const { u } = useLayout();
  const a = fr(FILM.end.from);
  const bloom = ramp(f, a, 12), m = ramp(f, a + 4, 18), w = ramp(f, a + 14, 18), l = ramp(f, a + 30, 18);
  return (
    <AbsoluteFill style={{ background: '#000' }}>
      <AbsoluteFill style={{ background: ACCENT, opacity: bloom }} />
      <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center', flexDirection: 'column' }}>
        <div style={{ opacity: m, transform: `scale(${(0.94 + 0.06 * m).toFixed(4)})`, marginBottom: 30 * u }}><Mark size={132 * u} color={ACCENT_INK} /></div>
        <div style={{ fontFamily: SERIF, fontWeight: 300, fontSize: 104 * u, letterSpacing: '-0.035em', color: ACCENT_INK, opacity: w, transform: `translateY(${((1 - w) * 12 * u).toFixed(1)}px)` }}>{FILM.brand?.name}</div>
        <div style={{ marginTop: 26 * u, opacity: l, textAlign: 'center' }}>
          {FILM.brand?.url ? <div style={{ fontFamily: SANS, fontSize: 30 * u, color: ACCENT_INK, fontWeight: 500 }}>{FILM.brand.url}</div> : null}
          {FILM.brand?.note ? <div style={{ fontFamily: MONO, fontSize: 19 * u, color: ACCENT_INK, opacity: 0.62, marginTop: 12 * u, letterSpacing: '0.04em' }}>{FILM.brand.note}</div> : null}
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ── the film ────────────────────────────────────────────────────────────────────────────────
export const Film: React.FC<{ music: boolean }> = ({ music }) => {
  const { u, W, portrait, square } = useLayout();
  const f = useCurrentFrame();
  const size = (portrait ? 78 : square ? 70 : 74) * u;
  const maxW = portrait ? 900 * u : square ? 960 * u : W * 0.82;
  const endFade = interpolate(f, [DURATION - 26, DURATION - 2], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const P = FILM.product, C = FILM.closing, E = FILM.end;
  return (
    <AbsoluteFill style={{ background: '#000', color: WHITE }}>
      <Sequence name="open" from={0} durationInFrames={Math.max(1, fr(FILM.open?.to ?? 16))}><Open /></Sequence>
      {SHOTS.map((s) => {
        const from = fr(s.from), d = Math.max(1, fr(s.to) - from);
        return (
          <Sequence key={s.id + s.from} name={s.id} from={from} durationInFrames={d}>
            <Footage id={s.id} dur={d} focus={s.focus} />
            {s.label ? <Label label={s.label} /> : null}
          </Sequence>
        );
      })}
      <Sequence name="texture" from={fr(FOOTAGE_FROM)} durationInFrames={Math.max(1, fr(FOOTAGE_TO) - fr(FOOTAGE_FROM))}>
        <AbsoluteFill style={{ background: 'radial-gradient(ellipse 60% 34% at 50% 50%, rgba(0,0,0,0.34), rgba(0,0,0,0) 100%)' }} />
        <Vignette />
        <Grain opacity={0.16} />
      </Sequence>
      {LINES.map((l, i) => {
        const from = fr(l.at[0]);
        return (
          <Sequence key={i} name={`words ${l.words.join(' ').slice(0, 24)}`} from={from} durationInFrames={Math.max(1, fr(l.until) - from)}>
            <AbsoluteFill style={{ justifyContent: 'center' }}>
              <Sentence words={l.words} at={frames(l.at).map((x) => x - from)} accent={l.accent} size={size} maxW={maxW} />
            </AbsoluteFill>
          </Sequence>
        );
      })}
      {P ? <Sequence name="product" from={fr(P.from)} durationInFrames={Math.max(1, fr(P.to) - fr(P.from))}><FilmClock by={fr(P.from)}><Product /></FilmClock></Sequence> : null}
      {C ? <Sequence name="closing" from={fr(C.from)} durationInFrames={Math.max(1, fr(C.until ?? E.from) - fr(C.from))}><FilmClock by={fr(C.from)}><Closing /></FilmClock></Sequence> : null}
      {E ? <Sequence name="end" from={fr(E.from)}><FilmClock by={fr(E.from)}><EndCard /></FilmClock></Sequence> : null}
      <Grain opacity={0.06} blend="soft-light" />
      <AbsoluteFill style={{ background: '#000', opacity: endFade }} />
      {music && FILM.music ? <Audio src={staticFile(FILM.music)} /> : null}
    </AbsoluteFill>
  );
};
