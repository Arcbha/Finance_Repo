import React from 'react';
import { DeltaValue } from './DeltaValue.jsx';
export function StatCard({label,value,delta,accent=false}){
return React.createElement('div',{style:{background:'var(--ink-800)',border:accent?'1px solid var(--border-accent)':'1px solid var(--border-subtle)',borderRadius:'var(--radius-lg)',padding:'20px 24px',minWidth:200,boxShadow:accent?'var(--shadow-glow)':'var(--shadow-sm)'}},
React.createElement('div',{style:{fontFamily:'var(--font-label)',fontSize:'var(--text-micro)',letterSpacing:'var(--tracking-wide)',textTransform:'uppercase',color:'var(--text-muted)',marginBottom:8}},label),
React.createElement('div',{style:{fontFamily:'var(--font-display)',fontWeight:800,fontSize:36,color:'var(--white)',marginBottom:6}},value),
delta!=null?React.createElement(DeltaValue,{value:delta}):null
);
}
