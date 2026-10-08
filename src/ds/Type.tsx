import React from 'react';
import { useCurrentFrame } from 'remotion';
import { countUp, enter, inr } from './motion';

/* Type primitives. Colour is ALWAYS a tier (hero / primary / secondary /
   tertiary) or a direction (pos / neg) — never a hex (E-007).
   Exactly one `hero` per frame. Longhand font properties only. */

export type Tier = 'hero' | 'primary' | 'secondary' | 'tertiary' | 'accent' | 'pos' | 'neg';

export function tierColor(t: Tier): string {
  if (t === 'pos') return 'var(--canvas-pos)';
  if (t === 'neg') return 'var(--canvas-neg)';
  if (t === 'accent') return 'var(--text-accent)';
  return `var(--text-${t})`;
}

type Common = {
  /** Local frame the entry starts. */
  at?: number;
  tier?: Tier;
  aberration?: boolean;
  style?: React.CSSProperties;
  children?: React.ReactNode;
};

/** Uppercase data label: Satoshi 500, wide tracking, tabular figures. */
export function Label({ at = 0, tier = 'secondary', size = 28, aberration, style, children }: Common & { size?: number }) {
  const frame = useCurrentFrame();
  return (
    <div
      style={{
        fontFamily: "'Satoshi', 'Inter', system-ui, sans-serif",
        fontWeight: 500,
        fontSize: size,
        letterSpacing: '0.18em',
        textTransform: 'uppercase',
        fontVariantNumeric: 'tabular-nums',
        color: tierColor(tier),
        ...enter(frame, at, { aberration }),
        ...style,
      }}
    >
      {children}
    </div>
  );
}

/** Sentence-case headline: Satoshi 900, tight tracking, near-1 leading. */
export function Headline({ at = 0, tier = 'primary', size = 96, aberration = true, style, children }: Common & { size?: number }) {
  const frame = useCurrentFrame();
  return (
    <div
      style={{
        fontFamily: "'Satoshi', 'Inter', system-ui, sans-serif",
        fontWeight: 900,
        fontSize: size,
        lineHeight: 0.98,
        letterSpacing: '-0.035em',
        color: tierColor(tier),
        textWrap: 'balance' as React.CSSProperties['textWrap'],
        ...enter(frame, at, { aberration }),
        ...style,
      }}
    >
      {children}
    </div>
  );
}

/** Body copy: Inter. */
export function Body({ at = 0, tier = 'secondary', size = 36, style, children }: Common & { size?: number }) {
  const frame = useCurrentFrame();
  return (
    <div
      style={{
        fontFamily: "'Inter', system-ui, sans-serif",
        fontWeight: 500,
        fontSize: size,
        lineHeight: 1.3,
        color: tierColor(tier),
        ...enter(frame, at),
        ...style,
      }}
    >
      {children}
    </div>
  );
}

/**
 * The hero number — counts to its value, heaviest weight on the page.
 *   <HeroNumber at={v.word('₹3,600')} to={3600} prefix="₹" suffix=" Cr" />
 * On light canvases set inkFill for the editorial ink-gradient numerals
 * (safe in Remotion — the render is real Chrome).
 */
export function HeroNumber({
  at = 0,
  from = 0,
  to,
  countFrames = 42,
  decimals = 0,
  prefix = '',
  suffix = '',
  signed = false,
  tier = 'hero',
  size = 220,
  inkFill = false,
  bloom = false,
  style,
}: {
  at?: number;
  from?: number;
  to: number;
  countFrames?: number;
  decimals?: number;
  prefix?: string;
  suffix?: string;
  /** Show + / − sign. */
  signed?: boolean;
  tier?: Tier;
  size?: number;
  inkFill?: boolean;
  /** Direction-coloured bloom (for pos / neg). */
  bloom?: boolean;
  style?: React.CSSProperties;
}) {
  const frame = useCurrentFrame();
  const v = countUp(frame, at, countFrames, from, to);
  const sign = signed ? (to > 0 ? '+' : to < 0 ? '−' : '') : '';
  const text = `${sign}${prefix}${inr(Math.abs(v), decimals)}${suffix}`;
  const color = tierColor(tier);
  const fill: React.CSSProperties = inkFill
    ? {
        backgroundImage: 'linear-gradient(180deg, #0A0C10 0%, #252932 100%)',
        backgroundClip: 'text',
        WebkitBackgroundClip: 'text',
        color: 'transparent',
      }
    : { color };
  const bloomFilter =
    bloom && (tier === 'pos' || tier === 'neg')
      ? `drop-shadow(0 0 16px ${tier === 'pos' ? 'rgba(31,203,107,.35)' : 'rgba(255,59,59,.35)'})`
      : undefined;
  const e = enter(frame, at, { aberration: true });
  return (
    <div
      style={{
        fontFamily: "'Satoshi', 'Inter', system-ui, sans-serif",
        fontWeight: 900,
        fontSize: size,
        lineHeight: 0.9,
        letterSpacing: '-0.06em',
        fontVariantNumeric: 'tabular-nums',
        whiteSpace: 'nowrap',
        ...fill,
        ...e,
        filter: [e.filter, bloomFilter].filter(Boolean).join(' ') || undefined,
        ...style,
      }}
    >
      {text}
    </div>
  );
}
