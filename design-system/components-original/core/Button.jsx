import React from 'react';
const sizeMap={sm:{padding:'8px 16px',fontSize:14},md:{padding:'12px 22px',fontSize:16},lg:{padding:'16px 30px',fontSize:18}};
export function Button({variant='primary',size='md',disabled=false,children,onClick}){
const s=sizeMap[size]||sizeMap.md;
const base={fontFamily:'var(--font-display)',fontWeight:700,borderRadius:'var(--radius-pill)',border:'1px solid transparent',cursor:disabled?'not-allowed':'pointer',opacity:disabled?0.45:1,transition:'background var(--duration-fast) var(--ease-out),transform var(--duration-fast) var(--ease-out)',letterSpacing:'var(--tracking-normal)',...s};
const variants={
primary:{background:'var(--accent-primary)',color:'var(--white)'},
secondary:{background:'var(--ink-700)',color:'var(--white)',border:'1px solid var(--border-strong)'},
ghost:{background:'transparent',color:'var(--white)',border:'1px solid var(--border-subtle)'},
negative:{background:'var(--negative)',color:'var(--white)'}
};
const style={...base,...variants[variant]};
return React.createElement('button',{style,disabled,onClick,onMouseDown:e=>{if(!disabled)e.currentTarget.style.transform='scale(0.97)'},onMouseUp:e=>{e.currentTarget.style.transform='scale(1)'},onMouseLeave:e=>{e.currentTarget.style.transform='scale(1)'}},children);
}
