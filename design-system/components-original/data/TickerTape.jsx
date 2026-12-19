import React from 'react';

const TIERS = { hero: 'var(--text-hero)', primary: 'var(--text-primary)', secondary: 'var(--text-secondary)', tertiary: 'var(--text-tertiary)' };
const ITEM_W = 250;

export function TickerTape({ items = [], y = '1180px', pxPerSec = 60, tier = 'tertiary', direction = 'left', rule = true, fade = true, gap = 68, offset = null, style, className }) {
  const seq = items.length ? [...items, ...items] : [];
  const trackW = (items.length || 1) * (ITEM_W + gap);
  const dur = `${(trackW / Math.max(12, pxPerSec)).toFixed(2)}s`;
  const anim = direction === 'right' ? 'rm-ticker-rtl' : 'rm-ticker-ltr';
  const frozen = offset !== null;
  const trackStyle = { display: 'flex', gap: `${gap}px`, whiteSpace: 'nowrap', willChange: 'transform' };
  if (frozen) trackStyle.transform = `translate3d(${-((offset % 1) * trackW).toFixed(2)}px,0,0)`;
  else trackStyle.animation = `${anim} ${dur} linear infinite`;
  return (
    <div className={className} style={{ position: 'absolute', left: 0, right: 0, top: y, height: 46, display: 'flex', alignItems: 'center', overflow: 'hidden', color: 'var(--canvas-line)', ...style }}>
      {rule && <div style={{ position: 'absolute', left: 0, right: 0, top: 0, height: 1, backgroundColor: 'currentColor' }} />}
      <div style={trackStyle}>
        {seq.map((it, i) => (
          <div key={i} style={{ display: 'flex', alignItems: 'baseline', gap: 14, fontFamily: "'Satoshi','Inter',system-ui,sans-serif", fontSize: 21, fontWeight: 500, letterSpacing: '0.16em', fontVariantNumeric: 'tabular-nums' }}>
            <span style={{ color: TIERS[tier] || TIERS.tertiary }}>{it.symbol}</span>
            <span style={{ color: it.change > 0 ? 'var(--canvas-pos)' : it.change < 0 ? 'var(--canvas-neg)' : TIERS.tertiary, letterSpacing: '0.06em' }}>
              {it.change > 0 ? '+' : ''}{it.change.toFixed(1)}%
            </span>
          </div>
        ))}
      </div>
      {fade && <><div style={{ position: 'absolute', left: 0, top: 0, bottom: 0, width: 90, backgroundImage: 'linear-gradient(90deg,var(--canvas-scrim) 0%,transparent 100%)', pointerEvents: 'none' }} /><div style={{ position: 'absolute', right: 0, top: 0, bottom: 0, width: 90, backgroundImage: 'linear-gradient(270deg,var(--canvas-scrim) 0%,transparent 100%)', pointerEvents: 'none' }} /></>}
    </div>
  );
}
