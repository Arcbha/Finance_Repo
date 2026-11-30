import type { CSSProperties } from 'react';
import { Easing, interpolate } from 'remotion';

/* ─────────────────────────────────────────────────────────────────────────
   The Rupee Magazine motion vocabulary — the ONLY easing in a reel.
   Everything is a pure function of the frame number, so preview == render.
   Never use CSS animation / transition / @keyframes in a reel.

   enter  → ease-out cubic, one-shot reveal (fade + 0.985→1 scale + resolving blur)
   draw   → ease-in-out cubic, continuous push (lines, rules, charts)
   pop    → sine up-and-down
   Elements never travel upward into place.
   ───────────────────────────────────────────────────────────────────────── */

export const EASE_OUT = Easing.bezier(0.215, 0.61, 0.355, 1); // ease-out cubic
export const EASE_IN_OUT = Easing.bezier(0.645, 0.045, 0.355, 1); // ease-in-out cubic
export const EASE_SETTLE = Easing.bezier(0.22, 1, 0.36, 1);

const clamp = { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' } as const;

/** 0→1 over [start, start+dur] frames. */
export function progress(frame: number, start: number, dur: number, easing = EASE_OUT): number {
  if (dur <= 0) return frame >= start ? 1 : 0;
  return interpolate(frame, [start, start + dur], [0, 1], { ...clamp, easing });
}

/** Seconds → frames (rounded). */
export const sec = (s: number, fps: number) => Math.round(s * fps);

export type EnterOpts = { dur?: number; aberration?: boolean; blur?: number };

/** One-shot reveal style. Default 16 frames (~0.52s at 30fps = --dur-enter). */
export function enter(frame: number, start: number, opts: EnterOpts = {}): CSSProperties {
  const dur = opts.dur ?? 16;
  const p = progress(frame, start, dur, EASE_OUT);
  const blur = (opts.blur ?? 6) * (1 - p);
  const style: CSSProperties = {
    opacity: p,
    transform: `scale(${0.985 + 0.015 * p})`,
    filter: blur > 0.05 ? `blur(${blur.toFixed(2)}px)` : undefined,
  };
  if (opts.aberration) {
    // 3px red/blue split that resolves to 0 with the entry (--aberration-max).
    const a = 3 * (1 - progress(frame, start, Math.max(4, Math.round(dur * 0.4)), EASE_OUT));
    if (a > 0.05) style.textShadow = `${(-a).toFixed(2)}px 0 rgba(255,40,70,.55), ${a.toFixed(2)}px 0 rgba(40,110,255,.55)`;
  }
  return style;
}

/** Continuous push 0→1 with ease-in-out cubic. */
export function draw(frame: number, start: number, dur: number): number {
  return progress(frame, start, dur, EASE_IN_OUT);
}

/** Sine up-and-down: 0 → 1 → 0 over dur. */
export function pop(frame: number, start: number, dur: number): number {
  const p = progress(frame, start, dur, (t) => t);
  return Math.sin(Math.PI * p);
}

/** A number ticking from `from` to `to`. Ease-out so it decelerates onto the value. */
export function countUp(frame: number, start: number, dur: number, from: number, to: number): number {
  return from + (to - from) * progress(frame, start, dur, EASE_OUT);
}

/** Slow ambient breathe, period in frames. Returns -1..1. Never resolves. */
export function breathe(frame: number, periodFrames: number, phase = 0): number {
  return Math.sin(((frame / periodFrames) * 2 + phase) * Math.PI);
}

/**
 * Fast travel with directional motion blur (along the travel axis only) that
 * resolves to 0 on settle. Requires <MotionBlurDefs/> (mounted by ReelCanvas).
 * `from` is the start offset in px; element settles at 0.
 */
export function travel(frame: number, start: number, dur: number, from: number, axis: 'x' | 'y' = 'x'): CSSProperties {
  const p = progress(frame, start, dur, EASE_OUT);
  const pPrev = progress(frame - 1, start, dur, EASE_OUT);
  const pos = from * (1 - p);
  const speed = Math.abs(from * (p - pPrev)); // px per frame
  const level = Math.min(6, Math.round(speed / 12)); // --blur-travel-max 6px
  if (axis === 'y' && from > 0) {
    // Guard: brand rule — nothing travels upward into place.
    console.warn('travel(): elements never travel upward into place; use enter()');
  }
  return {
    transform: axis === 'x' ? `translateX(${pos.toFixed(1)}px)` : `translateY(${pos.toFixed(1)}px)`,
    filter: level > 0 ? `url(#rm-blur-${axis}-${level})` : undefined,
  };
}

/** Format a number the Indian way: 1,40,000 · 14,000 · 3,600. */
export function inr(n: number, decimals = 0): string {
  return n.toLocaleString('en-IN', { minimumFractionDigits: decimals, maximumFractionDigits: decimals });
}
