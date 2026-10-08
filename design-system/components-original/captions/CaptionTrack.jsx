import React from 'react';

/* Every value below is a LITERAL, deliberately. Captions are the one piece of
   mandated reel markup, so they must survive the export path — which strips
   external stylesheet rules and unresolved custom properties. Classes and
   var() would resolve in preview and vanish in the download (E-011).
   Geometry mirrors tokens/captions.css exactly; if that file changes, change
   these literals to match. accentColor is a prop, not a var(), for the same
   reason. */
const KEY_RE = /\*([^*]+)\*/g;
const LAYER = { position: 'absolute', left: '70px', right: '70px', display: 'flex', justifyContent: 'center', pointerEvents: 'none' };
const TEXT = { maxWidth: '820px', margin: 0, textAlign: 'center', fontFamily: "'Inter',system-ui,sans-serif", fontWeight: 800, fontSize: '58px', lineHeight: 1.12, letterSpacing: '-0.02em', color: '#ffffff', textWrap: 'balance', textShadow: '0 4px 18px rgba(0,0,0,.55)' };
const PLATE = { backgroundColor: 'rgba(0,0,0,.42)', paddingTop: '12px', paddingBottom: '12px', paddingLeft: '22px', paddingRight: '22px', borderRadius: '6px', textShadow: 'none' };
const PLATE_LIGHT = { backgroundColor: 'rgba(0,0,0,.78)' };

function renderLine(text, accentColor) {
  const parts = [];
  let last = 0, m, i = 0;
  while ((m = KEY_RE.exec(text)) !== null) {
    if (m.index > last) parts.push(text.slice(last, m.index));
    parts.push(React.createElement('span', { key: `k${i++}`, style: { color: accentColor, fontStyle: 'normal' } }, m[1]));
    last = m.index + m[0].length;
  }
  if (last < text.length) parts.push(text.slice(last));
  return parts.length ? parts : text;
}

export function CaptionTrack({ cues = [], t = 0, plate = 'none', baseline = '470px', accentColor = '#2f5cff', missing = false, style, className }) {
  if (missing || !cues.length) {
    return (
      <div className={className} style={{ ...LAYER, bottom: baseline, ...style }}>
        <div style={{ fontFamily: "'Satoshi','Inter',system-ui,sans-serif", fontWeight: 700, fontSize: '34px', letterSpacing: '0.18em', color: '#ff3b3b', backgroundColor: 'rgba(0,0,0,.82)', borderWidth: '2px', borderStyle: 'dashed', borderColor: '#ff3b3b', paddingTop: '18px', paddingBottom: '18px', paddingLeft: '30px', paddingRight: '30px', textAlign: 'center', lineHeight: 1.35 }}>
          NO CAPTION TRACK<div style={{ fontWeight: 500, fontSize: '20px', letterSpacing: '0.06em', color: '#ffb3b3', marginTop: '8px' }}>burned-in captions are mandatory — mount cues</div>
        </div>
      </div>
    );
  }
  const cue = cues.find(c => t >= c.in && t < c.out);
  if (!cue) return null;
  const textStyle = plate === 'light' ? { ...TEXT, ...PLATE, ...PLATE_LIGHT } : plate === 'dark' ? { ...TEXT, ...PLATE } : TEXT;
  return (
    <div className={className} style={{ ...LAYER, bottom: baseline, ...style }}>
      <p style={textStyle}>{renderLine(cue.text, accentColor)}</p>
    </div>
  );
}
