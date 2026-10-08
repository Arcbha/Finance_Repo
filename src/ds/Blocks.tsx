import React from 'react';
import { getRemotionEnvironment, Img, staticFile, useCurrentFrame } from 'remotion';
import { DuotoneImage } from './DuotoneImage';
import { draw, enter, progress } from './motion';
import { Label, Headline } from './Type';

/* Composite blocks used across beats. All respect the safe zone:
   top 250 · bottom 420 · left 70 · right 193 on 1080×1920. */

export const SAFE = { top: 250, bottom: 420, left: 70, right: 193, width: 817, height: 1250 } as const;

/** Absolute box = the safe zone. Put beat content inside it. */
export function Safe({ children, justify = 'center', gap = 40, style }: { children: React.ReactNode; justify?: 'flex-start' | 'center' | 'flex-end'; gap?: number; style?: React.CSSProperties }) {
  return (
    <div
      style={{
        position: 'absolute',
        top: SAFE.top,
        bottom: SAFE.bottom,
        left: SAFE.left,
        right: SAFE.right,
        display: 'flex',
        flexDirection: 'column',
        justifyContent: justify,
        gap,
        ...style,
      }}
    >
      {children}
    </div>
  );
}

/** A raised light-register card: hairline + three-shadow ramp + inset highlight. Lifts 2px as it settles. */
export function Card({ at = 0, children, style }: { at?: number; children: React.ReactNode; style?: React.CSSProperties }) {
  const frame = useCurrentFrame();
  const settle = progress(frame, at + 10, 40);
  const e = enter(frame, at);
  return (
    <div
      style={{
        backgroundColor: 'var(--canvas-plate)',
        borderWidth: 1,
        borderStyle: 'solid',
        borderColor: 'var(--canvas-line-strong)',
        borderRadius: 20,
        padding: 36,
        boxShadow: 'var(--shadow-ramp), inset 0 1px 0 rgba(255,255,255,.35)',
        ...e,
        transform: `${e.transform} translateY(${(-2 * settle).toFixed(2)}px)`,
        ...style,
      }}
    >
      {children}
    </div>
  );
}

/** Named person: duotone photo + name + role between two ink rules. */
export function AttributionStrip({
  photo,
  name,
  role,
  at = 0,
  photoSize = 300,
  shadow,
}: {
  photo: string;
  name: string;
  role: string;
  at?: number;
  photoSize?: number;
  shadow?: string;
}) {
  const frame = useCurrentFrame();
  const rule = draw(frame, at + 6, 24);
  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 22, ...enter(frame, at) }}>
      <DuotoneImage src={photo} width={photoSize} height={Math.round(photoSize * 1.2)} radius={16} shadow={shadow} />
      <div style={{ height: 2, width: `${rule * 100}%`, backgroundColor: 'var(--text-primary)' }} />
      <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
        <Headline at={at + 10} tier="primary" size={48} aberration={false}>{name}</Headline>
        <Label at={at + 16} tier="secondary" size={22}>{role}</Label>
      </div>
      <div style={{ height: 2, width: `${rule * 100}%`, backgroundColor: 'var(--text-primary)' }} />
    </div>
  );
}

/** Company mark: full colour, small, never duotoned. Editorial identification only. */
export function LogoPlate({ src, at = 0, height = 96, plate = true, style }: { src: string; at?: number; height?: number; plate?: boolean; style?: React.CSSProperties }) {
  const frame = useCurrentFrame();
  return (
    <div
      style={{
        display: 'inline-flex',
        alignItems: 'center',
        justifyContent: 'center',
        padding: plate ? '22px 30px' : 0,
        backgroundColor: plate ? '#ffffff' : 'transparent',
        borderRadius: 16,
        boxShadow: plate ? 'var(--shadow-ramp)' : undefined,
        ...enter(frame, at),
        ...style,
      }}
    >
      <Img src={staticFile(src)} style={{ height, width: 'auto', display: 'block' }} />
    </div>
  );
}

/** Hand-drawn arrow for "pays" / "pays back" beats. Draws tail → head. */
export function DrawnArrow({ at = 0, dur = 22, length = 360, color = 'var(--text-primary)', thickness = 5 }: { at?: number; dur?: number; length?: number; color?: string; thickness?: number }) {
  const frame = useCurrentFrame();
  const p = draw(frame, at, dur);
  const head = progress(frame, at + dur - 4, 8);
  return (
    <svg width={length + 30} height={40} style={{ overflow: 'visible' }}>
      <line x1={0} y1={20} x2={length * p} y2={20} stroke={color} strokeWidth={thickness} strokeLinecap="round" />
      <polygon points={`${length},4 ${length + 28},20 ${length},36`} fill={color} style={{ opacity: head }} />
    </svg>
  );
}

/** Fixed end-card formula: wordmark + tagline + "Follow us →" pill. No third-party marks. */
export function EndCard({ at = 0 }: { at?: number }) {
  const frame = useCurrentFrame();
  const pill = enter(frame, at + 22);
  return (
    <Safe justify="center" gap={34} style={{ alignItems: 'center', textAlign: 'center' }}>
      <Headline at={at} tier="hero" size={112} style={{ letterSpacing: '-0.04em', textTransform: 'uppercase' }}>
        Rupee
        <br />
        Mechanics
      </Headline>
      <Label at={at + 12} tier="secondary" size={24}>Capital markets · in less than a minute</Label>
      <div
        style={{
          ...pill,
          marginTop: 20,
          paddingTop: 20,
          paddingBottom: 20,
          paddingLeft: 44,
          paddingRight: 44,
          borderRadius: 999,
          backgroundColor: 'var(--blue-500)',
          color: '#ffffff',
          fontFamily: "'Satoshi', 'Inter', system-ui, sans-serif",
          fontWeight: 700,
          fontSize: 38,
          letterSpacing: '0.02em',
        }}
      >
        Follow us →
      </div>
    </Safe>
  );
}

/** Safe-zone overlay — shows in the Studio only, never in the render. */
export function SafeZoneGuide({ force = false }: { force?: boolean }) {
  if (!force && !getRemotionEnvironment().isStudio) return null;
  const line = '#ff3b3b';
  return (
    <div style={{ position: 'absolute', inset: 0, pointerEvents: 'none', zIndex: 1000 }}>
      <div style={{ position: 'absolute', top: 0, left: 0, right: 0, height: SAFE.top, backgroundColor: 'rgba(255,59,59,.07)' }} />
      <div style={{ position: 'absolute', bottom: 0, left: 0, right: 0, height: SAFE.bottom, backgroundColor: 'rgba(255,59,59,.07)' }} />
      <div style={{ position: 'absolute', right: 0, bottom: 0, width: SAFE.right, height: 700, backgroundColor: 'rgba(255,59,59,.1)' }} />
      <div style={{ position: 'absolute', top: SAFE.top, right: SAFE.right, bottom: SAFE.bottom, left: SAFE.left, borderWidth: 2, borderStyle: 'dashed', borderColor: line, borderRadius: 6 }} />
      <div style={{ position: 'absolute', bottom: 470, left: SAFE.left, right: SAFE.right, borderTopWidth: 1, borderTopStyle: 'dotted', borderTopColor: line }} />
    </div>
  );
}
