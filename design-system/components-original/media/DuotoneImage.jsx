import React from 'react';

export function DuotoneImage({ src, alt = '', shadow = 'var(--ink)', highlight = 'var(--paper-mid)', contrast = 1.9, brightness = 1.06, grain = true, radius = '0px', style, className }) {
  return (
    <div className={className} style={{ position: 'relative', overflow: 'hidden', background: shadow, borderRadius: radius, ...style }}>
      <img src={src} alt={alt} style={{ position: 'absolute', inset: 0, width: '100%', height: '100%', objectFit: 'cover', mixBlendMode: 'screen', filter: `grayscale(1) contrast(${contrast}) brightness(${brightness})` }} />
      <div style={{ position: 'absolute', inset: 0, background: highlight, mixBlendMode: 'multiply' }} />
      {grain && <div style={{ position: 'absolute', inset: 0, backgroundImage: `url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='g'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='1.5' numOctaves='3'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23g)'/%3E%3C/svg%3E")`, opacity: 'var(--grain-opacity)', mixBlendMode: 'multiply', pointerEvents: 'none' }} />}
    </div>
  );
}
