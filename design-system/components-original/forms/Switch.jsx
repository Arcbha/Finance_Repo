import React, { useState } from 'react';
export function Switch({checked:checkedProp,defaultChecked=false,onChange}){
const [internal,setInternal]=useState(defaultChecked);
const checked=checkedProp!=null?checkedProp:internal;
const toggle=()=>{if(onChange)onChange(!checked);if(checkedProp==null)setInternal(!checked);};
return React.createElement('button',{onClick:toggle,style:{width:44,height:26,borderRadius:'var(--radius-pill)',border:'none',background:checked?'var(--accent-primary)':'var(--ink-600)',position:'relative',cursor:'pointer',transition:'background var(--duration-fast) var(--ease-out)'}},
React.createElement('span',{style:{position:'absolute',top:3,left:checked?21:3,width:20,height:20,borderRadius:'50%',background:'var(--white)',transition:'left var(--duration-fast) var(--ease-out)'}})
);
}
