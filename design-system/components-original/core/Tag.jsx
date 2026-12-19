import React from 'react';
export function Tag({children,active=false,onClick}){
return React.createElement('button',{onClick,style:{fontFamily:'var(--font-label)',fontSize:13,fontWeight:500,padding:'6px 14px',borderRadius:'var(--radius-pill)',border:active?'1px solid var(--border-accent)':'1px solid var(--border-subtle)',background:active?'rgba(47,92,255,.14)':'var(--ink-800)',color:active?'var(--blue-300)':'var(--gray-300)',cursor:'pointer',transition:'all var(--duration-fast) var(--ease-out)'}},children);
}
