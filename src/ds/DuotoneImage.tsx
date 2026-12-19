import React from 'react';
import { Img, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';

/* Editorial duotone for EVERY photograph (never native colour, never a
   hand-rolled filter stack). Grayscale → contrast 1.9 → screen over the shadow
   ink → highlight multiplied back. Includes the slow ≤3% push (Ken Burns).
   Tint the shadow toward the beat: shadow="#2a0d10" on a loss, ink for context.
   Logos never go through this — use <LogoPlate>. */

export function DuotoneImage({
  src,
  width,
  height,
  shadow = '#111318',
  highlight = '#F7F6F3',
  contrast = 1.9,
  brightness = 1.06,
  push = 0.03,
  focus = '50% 35%',
  radius = 0,
  style,
}: {
  /** Path inside the reel folder, e.g. "assets/ceo.jpg". */
  src: string;
  width: number;
  height: number;
  shadow?: string;
  highlight?: string;
  contrast?: number;
  brightness?: number;
  /** Total scale push over the element's Sequence (≤0.03). */
  push?: number;
  /** object-position / transform-origin — keep faces top-of-head to collarbone. */
  focus?: string;
  radius?: number;
  style?: React.CSSProperties;
}) {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const p = Math.min(1, Math.max(0, frame / Math.max(1, durationInFrames)));
  const scale = 1 + Math.min(push, 0.03) * p;
  return (
    <div
      style={{
        position: 'relative',
        overflow: 'hidden',
        width,
        height,
        backgroundColor: shadow,
        borderRadius: radius,
        ...style,
      }}
    >
      <Img
        src={staticFile(src)}
        style={{
          position: 'absolute',
          inset: 0,
          width: '100%',
          height: '100%',
          objectFit: 'cover',
          objectPosition: focus,
          transformOrigin: focus,
          transform: `scale(${scale.toFixed(4)})`,
          mixBlendMode: 'screen',
          filter: `grayscale(1) contrast(${contrast}) brightness(${brightness})`,
        }}
      />
      <div style={{ position: 'absolute', inset: 0, backgroundColor: highlight, mixBlendMode: 'multiply' }} />
    </div>
  );
}
