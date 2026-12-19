import React from 'react';
const tones={positive:{bg:'rgba(31,203,107,.14)',fg:'var(--positive)'},negative:{bg:'rgba(255,59,59,.14)',fg:'var(--negative)'},accent:{bg:'rgba(47,92,255,.16)',fg:'var(--blue-300)'},neutral:{bg:'var(--ink-700)',fg:'var(--gray-300)'}};
export function Badge({tone='neutral',children}){
const t=tones[tone]||tones.neutral;
return React.createElement('span',{style:{display:'inline-flex',alignItems:'center',gap:6,fontFamily:'var(--font-label)',fontSize:'var(--text-micro)',fontWeight:500,letterSpacing:'var(--tracking-wide)',textTransform:'uppercase',padding:'5px 10px',borderRadius:'var(--radius-pill)',background:t.bg,color:t.fg}},children);
}
