import React from 'react';
export function DeltaValue({value,size='md'}){
const up=value>=0;
const fs=size==='lg'?28:size==='sm'?14:18;
return React.createElement('span',{style:{fontFamily:'var(--font-label)',fontWeight:500,fontSize:fs,color:up?'var(--positive)':'var(--negative)',display:'inline-flex',alignItems:'center',gap:4}},(up?'▲ ':'▼ ')+Math.abs(value).toFixed(2)+'%');
}
