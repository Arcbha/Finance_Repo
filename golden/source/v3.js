const $=id=>document.getElementById(id);
const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)), lerp=(a,b,t)=>a+(b-a)*t, P=(t,a,b)=>clamp((t-a)/(b-a));
const eOut=x=>1-Math.pow(1-x,3), eIO=x=>x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2, eExpIn=x=>x<=0?0:Math.pow(2,10*x-10);
const eBack=x=>{const c=1.4;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)}; // single gentle overshoot
const css=(el,o)=>{for(const k in o)el.style[k]=o[k]};
const show=(el,on)=>el.style.display=on?'block':'none';
const AX=478,AY=860;
window.DUR=28.9;

// one deliberate move per shot: piecewise ease-in-out between keys (zoom in log space)
function cam(K,t){
  if(t<=K[0][0])return K[0].slice(1);if(t>=K[K.length-1][0])return K[K.length-1].slice(1);
  let i=0;while(K[i+1][0]<t)i++;const a=K[i],b=K[i+1],u=eIO((t-a[0])/(b[0]-a[0]));
  return [lerp(a[1],b[1],u),lerp(a[2],b[2],u),Math.exp(lerp(Math.log(a[3]),Math.log(b[3]),u))];
}
const setCam=(el,c)=>el.style.transform=`translate(${AX}px,${AY}px) scale(${c[2]}) translate(${-c[0]}px,${-c[1]}px)`;
const toScr=(c,x,y)=>[(x-c[0])*c[2]+AX,(y-c[1])*c[2]+AY];
// blur-in helper: element enters from soft focus
const blurIn=(el,t,t0,d=.32,dy=24)=>{const k=eOut(P(t,t0,t0+d));css(el,{opacity:k,filter:`blur(${(1-k)*14}px)`,transform:`translateY(${(1-k)*dy}px)`})};

const KA=[[0,478,860,1.0],[3.0,478,860,1.11],[3.55,478,860,1.0],[4.25,478,860,1.0],[4.95,478,1040,1.0],[6.8,478,1040,1.05],[7.45,478,860,1.0],[9.0,478,840,1.1]];
const KD=[[9.25,478,860,1.0],[14.4,478,860,1.15]];
const KH=[[14.0,478,760,1.0],[15.8,478,760,1.1]];
const KP=[[15.8,478,860,1.0],[17.3,478,860,1.07],[17.85,478,780,1.0],[19.4,420,800,1.08],[20.0,478,790,1.0],[21.0,478,790,1.0],[24.2,478,900,1.12]];
const KK=[[24.2,478,860,1.2],[27.3,478,840,1.36]];
const KE=[[27.35,478,860,1.0],[28.9,478,860,1.07]];
function camA(t){let c=cam(KA,t);if(t>9.0){const k=eExpIn(P(t,9.0,9.45)),m=eIO(P(t,9.0,9.3));c=[lerp(c[0],478,m),lerp(c[1],800,m),c[2]*lerp(1,14,k)]}return c}

// ---- setup ----
(function(){
  const g=$('pins');for(let i=0;i<8;i++){for(const x of [6,200]){const r=document.createElementNS('http://www.w3.org/2000/svg','rect');
    r.setAttribute('x',x);r.setAttribute('y',40+i*19);r.setAttribute('width',14);r.setAttribute('height',9);r.setAttribute('rx',2);r.setAttribute('fill','url(#pin)');g.appendChild(r)}}
  const T=$('tiles');[['SAMSUNG',22],['SK hynix',26],['Micron',30],['CXMT',36]].forEach(([n,f],i)=>{const d=document.createElement('div');d.id='tile'+i;d.className='abs surf';
    css(d,{width:'136px',height:'136px',marginLeft:'-68px',marginTop:'-68px',borderRadius:'34px',display:'flex',alignItems:'center',justifyContent:'center',
    fontWeight:'600',fontSize:f+'px',letterSpacing:'-.01em',color:i==3?'#0a5cff':'#0d1222'});if(i==3)d.style.boxShadow='0 0 0 3px #0a5cff,0 18px 40px rgba(10,92,255,.35)';d.textContent=n;T.appendChild(d)});
  $('LA').style.zIndex=6;$('blue').style.zIndex=5;$('LE').style.zIndex=7;
})();

// ---- shots ----
function blueField(t){
  const on=t<3.65||t>27.15;show($('blue'),on);if(!on)return;
  let x=0;if(t>=3.05&&t<3.65)x=-1350*eIO(P(t,3.05,3.6));if(t>27.15)x=1350*(1-eIO(P(t,27.2,27.65)));
  $('blue').style.transform=`translateX(${x}px)`;
  $('bw').setAttribute('cx',1350+120*Math.sin(.4*t));$('bw').setAttribute('cy',900+200*Math.sin(.3*t));
  $('bd').setAttribute('cx',300+150*Math.sin(.35*t+1));$('bd').setAttribute('cy',1500+150*Math.sin(.27*t));
}
function shotA(t){
  const L=$('LA');const on=t<9.46;show(L,on);if(!on)return;
  const c=camA(t);setCam($('cA'),c);L.style.opacity=1-P(t,9.32,9.46);
  // opening type -> morph into the Micron card
  const m=eIO(P(t,3.05,3.55)),up=eIO(P(t,0.76,1.1));
  const mic=$('bigMicron'),ent=eOut(P(t,-0.15,0.35));
  css(mic,{top:lerp(lerp(640,540,up),482,m)+'px',fontSize:lerp(lerp(150,92,up),54,m)+'px',color:m>0?`rgb(${lerp(255,13,m)},${lerp(255,18,m)},${lerp(255,34,m)})`:'#fff',
    opacity:ent,filter:`blur(${(1-ent)*14}px)`,fontWeight:Math.round(lerp(550,600,m))});
  const num=$('bigNum'),ne=eOut(P(t,0.76,1.16)),cnt=eOut(P(t,0.85,1.62));
  num.textContent='−'+(3.9*cnt).toFixed(1)+'%';
  css(num,{top:lerp(lerp(760,690,ne),590,m)+'px',fontSize:lerp(300,150,m)+'px',opacity:ne,filter:`blur(${(1-ne)*16}px)`,
    color:m>0?`rgb(255,${lerp(255,59,m)},${lerp(255,48,m)})`:'#fff',fontWeight:Math.round(lerp(450,500,m))});
  [['w1',2.2],['w2',2.42],['w3',2.71]].forEach(([id,tt])=>blurIn($(id),t,tt,.25,14));
  css($('sess'),{opacity:1-P(t,3.0,3.25)});
  const cd=eOut(P(t,3.2,3.55));css($('muCard'),{opacity:cd,transform:`scale(${lerp(1.04,1,cd)})`});
  css($('muSub'),{opacity:P(t,3.4,3.7)});
  css($('swLine'),{transform:`scaleY(${eOut(P(t,3.62,4.0))})`});
  blurIn($('swLbl'),t,3.72,.3,0);
  const cx=eOut(P(t,4.25,4.65));css($('cxCard'),{opacity:cx,transform:`translateY(${(1-cx)*110}px)`,filter:`blur(${(1-cx)*10}px)`});
  [4.785,5.029,5.191,5.342].forEach((tt,i)=>blurIn($('L'+i),t,tt-.04,.18,18));
  blurIn($('cxSub'),t,5.62,.3,10);blurIn($('cxDram'),t,6.35,.3,10);
  // chip: rises into the CXMT card, then becomes the hero (object continuity)
  const ap=eOut(P(t,6.0,6.38)),hero=eIO(P(t,6.85,7.45));
  const x=lerp(722,478,hero),y=lerp(1060,800,hero)+lerp(30,0,ap)+(hero>0?6*Math.sin(t*1.6):0),s=lerp(lerp(.85,1,ap),2.6,hero);
  css($('chipWrap'),{opacity:ap,transform:`translate(${x}px,${y}px) scale(${s}) rotate(${lerp(-4,0,hero)}deg)`});
  const sw=[[6.1,6.9],[7.5,8.3],[8.6,9.2]].map(([a,b])=>P(t,a,b)).find(v=>v>0&&v<1);
  $('sheen').setAttribute('x',sw===undefined?-200:lerp(-160,260,eIO(sw)));
  const fo=P(t,6.85,7.4);
  $('swLine').style.opacity='1';['muCard','muSub','swLine'].forEach(id=>$(id).style.filter='');
  ['muCard','muSub','bigMicron','bigNum','swLine','swLbl','cxCard'].forEach(id=>{if(fo>0){$(id).style.filter=`blur(${fo*16}px)`;$(id).style.opacity=String((1-fo)*Number($(id).style.opacity||1))}});
  blurIn($('tgtLbl'),t,7.0,.3,10);
  [['y0',7.69],['y1',7.75],['y2',8.05],['y3',8.38]].forEach(([id,tt])=>blurIn($(id),t,tt,.22,26));
  const yo=P(t,8.75,9.0);if(yo>0){$('tgtLbl').style.opacity=1-yo;$('yr').style.opacity=1-yo}else $('yr').style.opacity=1;
}
// inside the chip die (canvas): production sweep, then cells shrink
function die(t){
  const g=$('die').getContext('2d');
  const bg=g.createRadialGradient(478,860,80,478,860,1300);bg.addColorStop(0,'#2050ec');bg.addColorStop(.55,'#0b2496');bg.addColorStop(1,'#040a2e');
  g.fillStyle=bg;g.fillRect(0,0,1080,1920);
  const k=eIO(P(t,12.71,13.4)),s=lerp(64,30,k),gap=s*0.14,off=(t*18)%s;
  const f=lerp(-500,2700,P(t,10.6,12.3)),spot=P(t,12.6,13.0);
  const arrive=1-P(t,9.25,9.7);
  for(let y=-s+((860-off)%s)-s;y<1920+s;y+=s)for(let x=-s+(478%s)-s;x<1080+s;x+=s){
    const d=x*.6+(1920-y)*.8;let a=.09+(d<f?.16:0)+.5*Math.exp(-Math.pow((f-d)/240,2))*(f>-400&&f<2700?1:0);
    const r=Math.hypot(x+s/2-478,y+s/2-760);a+=spot*.45*Math.exp(-Math.pow(r/420,2))+arrive*.25;
    g.fillStyle=`rgba(150,185,255,${clamp(a,0,.85)})`;const w=s-gap;
    g.beginPath();g.roundRect(x+gap/2,y+gap/2,w,w,w*.18);g.fill();
  }
}
function shotD(t){
  const L=$('LD');const on=t>=9.25&&t<14.42;show(L,on);if(!on)return;
  die(t);setCam($('cD'),cam(KD,t));
  const out=P(t,14.0,14.4);css(L,{opacity:P(t,9.28,9.42)*(1-out),filter:`blur(${out*18}px)`});
  blurIn($('g5'),t,9.57,.35,30);blurIn($('g5l'),t,9.79,.3,12);blurIn($('mpPill'),t,10.45,.3,16);
  $('mpFill').style.width=500*eIO(P(t,10.65,11.35))+'px';
  const ck=P(t,11.35,11.6);css($('mpCk'),{transform:`scale(${ck>0?eBack(ck):0})`});
  css($('mpSep'),{opacity:P(t,11.73,11.95)});
  const fo=P(t,12.55,12.85);if(fo>0)['g5','g5l','mpPill'].forEach(id=>css($(id),{opacity:1-fo,filter:`blur(${fo*18}px)`}));
  blurIn($('smT'),t,12.71,.35,24);blurIn($('smS'),t,13.6,.3,12);
}
function shotH(t){
  const L=$('LH');const on=t>=14.0&&t<16.36;show(L,on);if(!on)return;
  const c=cam(KH,t);setCam($('cH'),c);
  const inn=eOut(P(t,14.05,14.45));css(L,{opacity:inn,filter:`blur(${(1-inn)*18}px)`});
  const e=eOut(P(t,14.05,14.65)),fl=eIO(P(t,15.85,16.3));
  // fly into the search pill's attachment slot (screen 118,816 120x88) -> world coords of this camera
  const tx=(118-AX)/c[2]+c[0],ty=(816-AY)/c[2]+c[1];
  const sx=lerp(1,120/c[2]/817,fl),sy=lerp(1,88/c[2]/329,fl);
  css($('head'),{transform:`perspective(1600px) translate(${lerp(0,tx-70,fl)}px,${lerp(40*(1-e),ty-568,fl)}px) rotateX(${lerp(12,0,e)}deg) scale(${sx},${sy})`,borderRadius:lerp(30,18*817/120,fl)/1+'px'});
  $('head').style.opacity=t>16.28?0:1;
  blurIn($('pin1'),t,14.43,.28,12);blurIn($('pin2'),t,15.07,.28,12);
  $('hl').style.width=603*eOut(P(t,14.9,15.55))+'px';
  css($('srcL'),{opacity:P(t,14.9,15.1)*(1-P(t,15.8,15.95))});
  $('pinC').style.opacity=1-P(t,15.8,15.95);
}
function shotP(t){
  const L=$('LP');const on=t>=15.85&&t<24.62;show(L,on);if(!on)return;
  setCam($('cP'),cam(KP,t));
  const ex=P(t,24.2,24.6);css(L,{opacity:1-ex,filter:`blur(${ex*16}px)`});
  const mi=eOut(P(t,15.85,16.1)),mo=eIO(P(t,17.38,17.85));
  css($('morph'),{left:lerp(98,70,mo)+'px',top:lerp(796,330,mo)+'px',width:lerp(760,817,mo)+'px',height:lerp(128,900,mo)+'px',borderRadius:lerp(64,44,mo)+'px',
    opacity:mi,transform:`scale(${lerp(.96,1,mi)})`});
  const pc=$('pillC');show(pc,t<17.5);pc.style.opacity=mi*(1-P(t,17.38,17.5));
  $('thumb').style.opacity=t>=16.26?1:0;
  const txt='MU vs Nasdaq',n=Math.floor(clamp((t-16.35)*17,0,txt.length));
  $('typed').innerHTML=txt.slice(0,n)+((Math.floor(t*3.2)%2===0&&t<17.3)?'<span style="color:#0a5cff;font-weight:300">|</span>':'');
  css($('send'),{transform:`scale(${t>=17.33&&t<17.45?.88:1})`});
  const cc=$('chartC');show(cc,t>=17.66);cc.style.opacity=P(t,17.68,17.92);
  const g=eOut(P(t,18.21,19.38));$('muB').style.height=420*g+'px';$('muV').textContent='−'+(3.9*g).toFixed(1)+'%';
  const tg=eOut(P(t,19.86,20.05));$('togk').style.left=lerp(4,42,tg)+'px';$('tog').style.background=tg>.5?'#0a5cff':'#d9dde8';
  $('nqG').style.opacity=1-P(t,19.9,20.2);$('nqL').style.opacity=lerp(.45,1,P(t,19.9,20.2));
  const g2=eOut(P(t,20.52,21.0));$('nqB').style.height=420*0.4395/3.883*g2+'px';
  $('nqV').textContent='−'+(0.4*g2).toFixed(1)+'%';$('nqV').style.opacity=P(t,20.4,20.55);
  const c1=P(t,22.26,22.5);css($('ch1'),{opacity:c1,transform:`scale(${c1>0?eBack(c1)*.1+.9:.9})`});
  const c2=P(t,23.52,23.76);css($('ch2'),{opacity:c2*(1-.4*P(t,23.95,24.2)),transform:`scale(${c2>0?eBack(c2)*.1+.9:.9})`});
  $('strike').style.width=196*eOut(P(t,23.83,24.08))+'px';
}
function shotK(t){
  const L=$('LK');const on=t>=24.2&&t<27.7;show(L,on);if(!on)return;
  setCam($('cK'),cam(KK,t));
  const inn=eOut(P(t,24.25,24.6)),out=P(t,27.25,27.6);css(L,{opacity:inn,filter:`blur(${(1-inn)*16+out*10}px)`});
  const sq=eIO(P(t,25.5,25.85)),dw=lerp(760,600,sq),dl=98+(760-dw)/2;
  css($('dock'),{width:dw+'px',left:dl+'px',transform:`translateY(${(1-inn)*30}px)`});
  const n4=eIO(P(t,24.8,25.15));
  let tx4=0;
  for(let i=0;i<4;i++){const d=$('tile'+i);let x,y=1000,o=1,s=1;
    if(i<3){x=lerp(98+760*[.2,.5,.8][i],dl+dw*(.14+.24*i),n4)}else{x=dl+dw*.86;const f=eOut(P(t,24.75,25.0));y=lerp(560,1000,f);o=P(t,24.72,24.8);s=f<1?1.06:lerp(1.06,1,P(t,25.0,25.15))}
    if(i===3)tx4=x;
    css(d,{left:x+'px',top:y+'px',opacity:o,transform:`scale(${s*lerp(1,.88,sq)},${s})`})}
  css($('newT'),{left:(tx4-84)+'px',top:'872px',opacity:P(t,25.0,25.15)*(1-P(t,25.85,26.05)),transform:`translateY(${(1-eOut(P(t,25.0,25.2)))*10}px)`});
  blurIn($('mgL'),t,25.95,.3,14);blurIn($('mgT'),t,26.0,.3,14);
  const mg=eIO(P(t,26.62,27.0));css($('mgF'),{width:lerp(600,330,mg)+'px',background:mg>.5?'linear-gradient(90deg,#ff8e88,#ff3b30)':'linear-gradient(90deg,#5a8dff,#0a5cff)'});
}
function shotE(t){
  const L=$('LE');const on=t>=27.35;show(L,on);if(!on)return;
  setCam($('cE'),cam(KE,t));
  blurIn($('wm'),t,27.5,.4,30);blurIn($('tagL'),t,27.75,.3,12);blurIn($('fol'),t,27.9,.3,12);
  if(t>=28.25){$('fol').textContent='Following ✓'}else $('fol').textContent='Follow';
  if(t>=28.2&&t<28.32)$('fol').style.transform='scale(.93)';
}
// ---- cursor: only where a person would actually tap ----
const CUR=[ // [t0,t1,layerCamFn,x0,y0,x1,y1,pressAt]
  [16.85,17.55,t=>cam(KP,t),700,1150,794,860,17.33],
  [19.4,20.25,t=>cam(KP,t),860,1000,797,409,19.86],
  [27.95,28.65,t=>cam(KE,t),600,1320,263,1056,28.22]];
function cursor(t){
  const c=$('cursor'),r=$('ripple');c.style.opacity=0;r.style.opacity=0;
  for(const [a,b,cf,x0,y0,x1,y1,pa] of CUR){if(t<a||t>b)continue;
    const k=eIO(P(t,a,pa-.08)),cm=cf(t),[x,y]=toScr(cm,lerp(x0,x1,k),lerp(y0,y1,k));
    css(c,{left:x+'px',top:y+'px',opacity:Math.min(P(t,a,a+.15),1-P(t,b-.15,b)),transform:`scale(${t>=pa&&t<pa+.12?.82:1})`});
    if(t>=pa&&t<pa+.45){const q=P(t,pa,pa+.45),z=40+q*150;css(r,{left:(x-z/2)+'px',top:(y-z/2)+'px',width:z+'px',height:z+'px',opacity:(1-q)*.8})}}
}
// ---- captions (spliced timeline) ----
const CAPS=[[0.35,3.612,'Micron lost *_3.9* percent in a single session.'],[3.612,4.309,'The same week,'],[4.309,6.852,"China's CXMT said its server DRAM"],
 [6.852,9.357,'lands by end of *2026*.'],[9.357,10.97,'Its *fifth generation* line entered'],[10.97,12.596,'mass production in September.'],
 [12.596,14.07,'A *smaller* memory cell followed,'],[14.07,16.305,'shown in Shanghai on 10 Oct.'],[16.305,19.695,'On 12 Oct, Micron closed *_minus 3.9*.'],
 [19.695,22.133,'The Nasdaq, *_0.4 off*.'],[22.133,24.614,'A *stock* move, not a market move.'],[24.614,25.95,'A fourth supplier squeezes'],[25.95,27.6,"memory makers' *_margins*."]];
function caps(t){
  const c=CAPS.find(c=>t>=c[0]&&t<c[1]),el=$('capt');if(!c){el.style.opacity=0;return}el.style.opacity=1;
  const mode=(t<3.3||t>=27.4)?'blue':(t>=9.3&&t<14.15)?'dark':'light';
  const col={blue:['#fff','#d6e4ff','#ffd9d6'],dark:['#fff','#a9c4ff','#ff9a93'],light:['#0d1222','#0a5cff','#ff3b30']}[mode];
  css(el,{color:col[0],textShadow:mode==='light'?'0 0 22px rgba(255,255,255,.95),0 0 4px rgba(255,255,255,.9)':'0 2px 16px rgba(0,16,70,.35)'});
  el.innerHTML=c[2].replace(/\*([\^_]?)([^*]+)\*/g,(m,f,w)=>`<span style="color:${f==='_'?col[2]:col[1]};white-space:nowrap">${w}</span>`);
}
const FAST=[[3.05,3.6],[6.85,7.45],[9.0,9.45],[14.0,14.4],[15.85,16.3],[17.38,17.85],[24.2,24.6],[27.2,27.65]];
window.mb=t=>FAST.some(([a,b])=>t>=a&&t<=b)?6:1;
window.render=t=>{blueField(t);shotA(t);shotD(t);shotH(t);shotP(t);shotK(t);shotE(t);cursor(t);caps(t)};
window.ready=document.fonts.ready.then(()=>{window.render(0);return true});
