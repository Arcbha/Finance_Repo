import React from 'react';
export function Input({placeholder,type='text',value,onChange}){
return React.createElement('input',{type,placeholder,value,onChange,style:{fontFamily:'var(--font-body)',fontSize:15,background:'var(--ink-800)',border:'1px solid var(--border-subtle)',borderRadius:'var(--radius-md)',padding:'12px 16px',color:'var(--white)',outline:'none',width:'100%',boxSizing:'border-box'}});
}
