import React from 'react';

export function SafeZoneGuide({ annotate = true, chrome = true, scale = 1 }) {
  const line = 'var(--red-500)';
  const px = (n) => n / scale;
  const chip = { position: 'absolute', fontFamily: 'var(--font-label)', fontSize: px(11), letterSpacing: 'var(--tracking-wide)', color: line, background: 'rgba(0,0,0,.6)', padding: `${px(3)}px ${px(7)}px`, borderRadius: px(6), whiteSpace: 'nowrap', lineHeight: 1 };
  return (
    <div style={{ position: 'absolute', inset: 0, pointerEvents: 'none' }}>
      {chrome && <div style={{ position: 'absolute', top: 0, left: 0, right: 0, height: 'var(--safe-top)', background: 'rgba(255,59,59,.07)' }} />}
      {chrome && <div style={{ position: 'absolute', bottom: 0, left: 0, right: 0, height: 'var(--safe-bottom)', background: 'rgba(255,59,59,.07)' }} />}
      {chrome && <div style={{ position: 'absolute', top: 0, bottom: 0, left: 0, width: 'var(--safe-left)', background: 'rgba(255,59,59,.07)' }} />}
      {chrome && <div style={{ position: 'absolute', right: 0, bottom: 0, width: 'var(--safe-right)', height: '700px', background: 'rgba(255,59,59,.1)' }} />}
      <div style={{ position: 'absolute', top: 'var(--safe-top)', right: 'var(--safe-right)', bottom: 'var(--safe-bottom)', left: 'var(--safe-left)', border: `${px(2)}px dashed ${line}`, borderRadius: px(6) }} />
      {annotate && <div style={{ ...chip, top: px(10), left: '50%', transform: 'translateX(-50%)' }}>TOP 250</div>}
      {annotate && <div style={{ ...chip, bottom: px(10), left: '50%', transform: 'translateX(-50%)' }}>BOTTOM 420</div>}
      {annotate && <div style={{ ...chip, left: px(10), top: `calc(50% - ${px(10)}px)` }}>70</div>}
      {annotate && <div style={{ ...chip, right: px(10), top: `calc(50% - ${px(10)}px)` }}>193</div>}
      {annotate && <div style={{ ...chip, top: `calc(var(--safe-top) + ${px(12)}px)`, left: `calc(var(--safe-left) + ${px(12)}px)` }}>SAFE ZONE</div>}
    </div>
  );
}
