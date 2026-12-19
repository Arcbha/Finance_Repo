import React from 'react';
import { useCurrentFrame, useVideoConfig } from 'remotion';

/* Story-relevant ticker tape. Items travel RIGHT → LEFT (standard tape).
   Position is a pure function of the frame, so it can never freeze in the
   render (E-009). Symbols must be relevant to THIS story; vary `y` per reel. */

export type TickerItem = { symbol: string; change: number };
type Tier = 'hero' | 'primary' | 'secondary' | 'tertiary';

const ITEM_W = 250;

export function TickerTape({
  items,
  y,
  pxPerSec = 70,
  tier = 'secondary',
  gap = 68,
  rule = true,
  fade = true,
}: {
  items: TickerItem[];
  /** px from top. Must differ from the previous two reels. */
  y: number;
  /** 45–110. */
  pxPerSec?: number;
  tier?: Tier;
  gap?: number;
  rule?: boolean;
  fade?: boolean;
}) {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const trackW = Math.max(1, items.length) * (ITEM_W + gap);
  const offset = ((frame / fps) * pxPerSec) % trackW;
  const seq = [...items, ...items, ...items];
  return (
    <div
      style={{
        position: 'absolute',
        left: 0,
        right: 0,
        top: y,
        height: 46,
        display: 'flex',
        alignItems: 'center',
        overflow: 'hidden',
        color: 'var(--canvas-line-strong)',
      }}
    >
      {rule && <div style={{ position: 'absolute', left: 0, right: 0, top: 0, height: 1, backgroundColor: 'currentColor' }} />}
      <div style={{ display: 'flex', gap, whiteSpace: 'nowrap', transform: `translateX(${(-offset).toFixed(2)}px)` }}>
        {seq.map((it, i) => (
          <div
            key={i}
            style={{
              display: 'flex',
              alignItems: 'baseline',
              gap: 14,
              minWidth: ITEM_W,
              fontFamily: "'Satoshi', 'Inter', system-ui, sans-serif",
              fontSize: 22,
              fontWeight: 500,
              letterSpacing: '0.16em',
              fontVariantNumeric: 'tabular-nums',
            }}
          >
            <span style={{ color: `var(--text-${tier})` }}>{it.symbol}</span>
            <span
              style={{
                color: it.change > 0 ? 'var(--canvas-pos)' : it.change < 0 ? 'var(--canvas-neg)' : `var(--text-${tier})`,
                letterSpacing: '0.06em',
              }}
            >
              {it.change > 0 ? '+' : it.change < 0 ? '−' : ''}
              {Math.abs(it.change).toFixed(1)}%
            </span>
          </div>
        ))}
      </div>
      {fade && (
        <>
          <div style={{ position: 'absolute', left: 0, top: 0, bottom: 0, width: 90, backgroundImage: 'linear-gradient(90deg, var(--canvas-scrim) 0%, transparent 100%)' }} />
          <div style={{ position: 'absolute', right: 0, top: 0, bottom: 0, width: 90, backgroundImage: 'linear-gradient(270deg, var(--canvas-scrim) 0%, transparent 100%)' }} />
        </>
      )}
    </div>
  );
}
