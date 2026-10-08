import React from 'react';
import { AbsoluteFill, random, useCurrentFrame, useVideoConfig } from 'remotion';

/* ReelCanvas — the mandatory background layer: canvas theme × geometric
   structure × vignette × grain, with ambient drift that never stops.
   Every scene element must be a child, so the [data-canvas] scope gives it the
   right text tiers (--text-hero / primary / secondary / tertiary). */

export type Canvas = 'white' | 'paper' | 'grey' | 'black' | 'ink' | 'navy';
export type Pattern = 'grid' | 'grid-fine' | 'dot' | 'iso' | 'rings' | 'column' | 'hatch' | 'none';

type Drift = { cell?: number; dx: number; dy: number; cycleSec: number };

// Loop offsets are whole multiples of each cell so the seam never snaps.
const DRIFT: Record<Exclude<Pattern, 'none'>, Drift> = {
  grid: { cell: 72, dx: 0, dy: 720, cycleSec: 30 },
  'grid-fine': { cell: 24, dx: 0, dy: 240, cycleSec: 30 },
  dot: { cell: 34, dx: 340, dy: 340, cycleSec: 50 },
  column: { cell: 120, dx: 1200, dy: 0, cycleSec: 30 },
  hatch: { dx: 212.132, dy: 212.132, cycleSec: 30 }, // 300px along the 45° normal = 20 periods
  iso: { dx: 200.918, dy: 0, cycleSec: 36 }, // 3 × (58 / sin 60°) — horizontal lines unaffected
  rings: { dx: 0, dy: 0, cycleSec: 16 }, // breathes instead of drifting
};

export type ExtraLayer = {
  pattern: Exclude<Pattern, 'none'>;
  /** Override cell size in px (e.g. 90 hairline over a 450 heavy rule). */
  cell?: number;
  /** 0–1 multiplier on the structure opacity. */
  opacity?: number;
  /** Use --canvas-line-strong instead of --canvas-line. */
  strong?: boolean;
  /** Drift cycle override in seconds (20–40). */
  cycleSec?: number;
};

const GRAIN_URL =
  "url(\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='360' height='360'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='1.5' numOctaves='3' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E\")";

function PatternLayer({ layer, frame, fps }: { layer: ExtraLayer; frame: number; fps: number }) {
  const d = DRIFT[layer.pattern];
  const cell = layer.cell ?? d.cell;
  const cycle = (layer.cycleSec ?? d.cycleSec) * fps;
  const t = (frame % cycle) / cycle;
  // Scale loop distance with a custom cell so the seam still lands on a whole cell.
  const k = cell && d.cell ? cell / d.cell : 1;
  const x = d.dx * k * t;
  const y = d.dy * k * t;
  const isRings = layer.pattern === 'rings';
  const scale = isRings ? 1 + 0.0175 * (1 - Math.cos(t * 2 * Math.PI)) : 1; // 1 → 1.035 → 1
  return (
    <AbsoluteFill
      aria-hidden
      style={{
        color: layer.strong ? 'var(--canvas-line-strong)' : 'var(--canvas-line)',
        backgroundImage: `var(--pattern-${layer.pattern})`,
        backgroundSize: cell ? `${cell}px ${cell}px` : undefined,
        backgroundPosition: `${x.toFixed(2)}px ${y.toFixed(2)}px`,
        opacity: layer.opacity ?? 1,
        transform: isRings ? `scale(${scale.toFixed(4)})` : undefined,
        pointerEvents: 'none',
      }}
    />
  );
}

/** SVG filter defs for directional motion blur, used by motion.travel(). */
export function MotionBlurDefs() {
  const levels = [1, 2, 3, 4, 5, 6];
  return (
    <svg width="0" height="0" style={{ position: 'absolute' }} aria-hidden>
      <defs>
        {levels.map((l) => (
          <filter key={`x${l}`} id={`rm-blur-x-${l}`} x="-20%" y="0" width="140%" height="100%">
            <feGaussianBlur stdDeviation={`${l} 0`} />
          </filter>
        ))}
        {levels.map((l) => (
          <filter key={`y${l}`} id={`rm-blur-y-${l}`} x="0" y="-20%" width="100%" height="140%">
            <feGaussianBlur stdDeviation={`0 ${l}`} />
          </filter>
        ))}
      </defs>
    </svg>
  );
}

export function ReelCanvas({
  canvas = 'ink',
  pattern = 'grid',
  cell,
  layers = [],
  vignette = true,
  grain = true,
  children,
}: {
  canvas?: Canvas;
  pattern?: Pattern;
  cell?: number;
  /** Extra structure layers — this reel's fresh background move. Same hue, 5–8% contrast. */
  layers?: ExtraLayer[];
  vignette?: boolean;
  grain?: boolean;
  children?: React.ReactNode;
}) {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const grainSeed = Math.floor(frame / 2); // re-seed every 2 frames
  const gx = Math.round(random(`gx-${grainSeed}`) * 360);
  const gy = Math.round(random(`gy-${grainSeed}`) * 360);

  return (
    <AbsoluteFill
      data-canvas={canvas}
      style={{ background: 'var(--canvas-base)', color: 'var(--canvas-text)', overflow: 'hidden' }}
    >
      <MotionBlurDefs />
      {pattern !== 'none' && <PatternLayer layer={{ pattern, cell }} frame={frame} fps={fps} />}
      {layers.map((l, i) => (
        <PatternLayer key={i} layer={l} frame={frame} fps={fps} />
      ))}
      {vignette && <AbsoluteFill aria-hidden style={{ background: 'var(--canvas-vignette)', pointerEvents: 'none' }} />}
      <AbsoluteFill>{children}</AbsoluteFill>
      {grain && (
        <AbsoluteFill
          aria-hidden
          style={{
            opacity: 'var(--canvas-grain)' as unknown as number,
            mixBlendMode: 'overlay',
            backgroundImage: GRAIN_URL,
            backgroundPosition: `${gx}px ${gy}px`,
            pointerEvents: 'none',
          }}
        />
      )}
    </AbsoluteFill>
  );
}
