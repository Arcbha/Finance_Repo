import React, { useState } from 'react';
export function Tooltip({label,children}){
const [show,setShow]=useState(false);
return React.createElement('span',{style:{position:'relative',display:'inline-block'},onMouseEnter:()=>setShow(true),onMouseLeave:()=>setShow(false)},
children,
show?React.createElement('span',{style:{position:'absolute',bottom:'calc(100% + 8px)',left:'50%',transform:'translateX(-50%)',background:'var(--ink-700)',border:'1px solid var(--border-strong)',color:'var(--white)',fontFamily:'var(--font-body)',fontSize:13,padding:'6px 10px',borderRadius:'var(--radius-sm)',whiteSpace:'nowrap',boxShadow:'var(--shadow-md)',zIndex:10}},label):null
);
}
