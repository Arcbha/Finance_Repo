import React from 'react';

const CELL = { grid: '72px', 'grid-fine': '24px', dot: '34px', column: '120px', iso: 'auto', rings: 'auto', hatch: 'auto' };

export function ReelCanvas({ canvas = 'ink', pattern = 'grid', patternOpacity = 1, cell, vignette = true, grain = true, children, style, className }) {
  const size = cell || CELL[pattern] || 'auto';
  return (
    <div data-canvas={canvas} className={className} style={{ position: 'relative', width: '100%', height: '100%', overflow: 'hidden', background: 'var(--canvas-base)', color: 'var(--canvas-text)', ...style }}>
      {pattern !== 'none' && <div aria-hidden="true" style={{ position: 'absolute', inset: 0, color: 'var(--canvas-line)', backgroundImage: `var(--pattern-${pattern})`, backgroundSize: size === 'auto' ? undefined : `${size} ${size}`, opacity: patternOpacity, pointerEvents: 'none' }} />}
      {vignette && <div aria-hidden="true" style={{ position: 'absolute', inset: 0, background: 'var(--canvas-vignette)', pointerEvents: 'none' }} />}
      {grain && <div aria-hidden="true" style={{ position: 'absolute', inset: 0, opacity: 'var(--canvas-grain)', mixBlendMode: 'overlay', pointerEvents: 'none', backgroundImage: `url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='1.5' numOctaves='3'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E")` }} />}
      <div style={{ position: 'relative', width: '100%', height: '100%' }}>{children}</div>
    </div>
  );
}
