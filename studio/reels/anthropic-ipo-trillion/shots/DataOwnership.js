// @shot {"props":["valuation","days","aroll","kinetic"],"anchors":["in","figure","your","fund","own","rule","fifteen","listing"]}
'use strict';
// Ownership aperture: one continuous elastic skin, mathematically sampled at t, no frame history.
// Palette from color.json: material highlights use its type token; the seam uses its accent.
E.ownership={accent:'#E040FF',ground:'#04120F',pool:'#0A2A26',type:'#EDEFE6'};
E.background('ownership-field',{build(el){el.innerHTML='<div style="position:absolute;inset:0;background:radial-gradient(ellipse at 78% 60%,#0A2A26,#04120F 75%)"></div>';},render(el,t){el.style.opacity='1';}});
E.capStyle('field-caption',{build(c,i,el){el.innerHTML=`<div style="font:42px Inter;color:#EDEFE6">${E.esc(c.text||c.words.map(w=>w.t).join(' '))}</div>`;return t=>{el.style.opacity=t<10.11?'0':'1';};}});
E.shot('DataOwnership',ctx=>{
 const {props:p,at,cam}=ctx,C=E.ownership,P=E.P,mix=E.lerp;
 const arrive=E.bez(.23,1,.32,1),commit=E.bez(.77,0,.175,1);
 const value='$'+Number(p.valuation.value).toFixed(2)+'T',count=Number(p.days.value);
 let canvas,g,title,price,upto,fund,stake,ant,eligible,days,dayText,after;
 const type=(str,x,y,size,weight=500,family='Space Grotesk')=>{
  const el=E.el(`<div class="abs" style="left:${x}px;top:${y}px;font-family:'${family}',Inter,sans-serif;font-size:${size}px;line-height:1.04;font-weight:${weight};font-feature-settings:'tnum';letter-spacing:-.035em;color:${C.type};white-space:nowrap">${E.esc(str)}</div>`);cam.append(el);return el;
 };
 function pose(el,o,dx=0,dy=0,scale=1){el.style.opacity=String(o);el.style.transform=`translate(${dx}px,${dy}px) scale(${scale})`;}
 function contour(cx,cy,rx,ry,k,phase,distort){
  for(let i=0;i<=180;i++){
   const a=i/180*Math.PI*2;
   const r=1+distort*(.13*Math.sin(3*a+phase)+.07*Math.cos(2*a-.6));
   const x=cx+Math.sign(Math.cos(a))*Math.pow(Math.abs(Math.cos(a)),.72)*rx*k*r+Math.sin(a)*42;
   const y=cy+Math.sign(Math.sin(a))*Math.pow(Math.abs(Math.sin(a)),.76)*ry*k*r;
   if(i===0)g.moveTo(x,y);else g.lineTo(x,y);
  }g.closePath();
 }
 return {
  win:[0,10.11],keys:[[0,478,860,1],[10.11,478,860,1]],fast:[],
  events:[0,.26,.87,1.23,1.58,2.448,3.517,3.83,4.3,5.017,5.969,6.427,6.686,7.337,7.798,8.386,8.711,9.102,9.564],capModes:[[0,10.11,'dark']],
  build(){
   canvas=E.el('<canvas class="abs" data-asset="ownership-membrane" width="1080" height="1920" style="inset:0"></canvas>');cam.append(canvas);g=canvas.getContext('2d');
   title=type('ANTHROPIC',100,332,77,600);title.dataset.asset='company-name';
   fund=type('YOUR NASDAQ 100 FUND',100,1260,31,500);fund.style.letterSpacing='.035em';fund.dataset.asset='viewer-fund';
   stake=type('COULD OWN IT',100,1315,66,500);stake.dataset.asset='viewer-stake';
   upto=type('UP TO',112,647,28,500);upto.style.letterSpacing='.12em';
   price=type(value,96,706,145,600,'Unbounded');price.dataset.asset='valuation';price.style.transformOrigin='50% 50%';
   ant=type('ANT',298,720,120,600,'Unbounded');ant.style.width='360px';ant.style.textAlign='center';ant.style.color=C.accent;ant.dataset.asset='conditional-holding';
   eligible=type('IF ELIGIBLE',100,520,32,500);eligible.style.letterSpacing='.10em';
   days=type(String(count),100,610,218,600,'Unbounded');days.dataset.asset='fifteen-trading-days';
   dayText=type('TRADING\nDAYS',560,657,51,500);dayText.style.whiteSpace='pre';dayText.style.lineHeight='1.14';
   after=type('AFTER LISTING',100,1130,30,500);after.style.letterSpacing='.10em';
  },
  render(t){
   const tension=arrive(P(t,.65,1.18))*(1-commit(P(t,1.18,1.60)));
   const open=commit(P(t,1.18,1.64));
   const transfer=commit(P(t,at.your,at.your+.42));
   const complete=arrive(P(t,4.30,5.017));
   const rule=commit(P(t,at.rule,at.rule+.62));
   const unroll=commit(P(t,6.56,7.78));
   const closing=arrive(P(t,9.102,9.45));
   const read=arrive(P(t,1.42,1.72));
   const figureGone=commit(P(t,at.your,at.your+.32));
   pose(title,1,0,-22*transfer,1-.18*transfer);title.style.transformOrigin='0 0';
   pose(upto,read*(1-figureGone));
   pose(price,read*(1-figureGone),0,10*(1-read),.985+.015*read);
   // Reveal the viewer consequence after the valuation reads; each arrival adds meaning.
   const fundRead=arrive(P(t,2.40,2.66)), stakeRead=arrive(P(t,2.88,3.12));
   pose(fund,(1-rule)*fundRead,0,12*(1-fundRead));pose(stake,(1-rule)*stakeRead,0,16*(1-stakeRead));
   const antEarly=arrive(P(t,at.your+.24,at.your+.55))*(1-arrive(P(t,at.rule,at.rule+.4)));
   pose(ant,Math.max(antEarly,closing),closing*300,closing*232,1-closing*.68);
   pose(eligible,arrive(P(t,at.rule+.18,at.rule+.48)),0,12*(1-rule));
   pose(days,arrive(P(t,7.337,7.798)),0,16*(1-arrive(P(t,7.337,7.798))));
   pose(dayText,arrive(P(t,7.861,8.19)));pose(after,arrive(P(t,8.711,9.10)));
   g.clearRect(0,0,1080,1920);
   // One material, not a new shot: elastic skin first reveals valuation, then encloses its possible ownership.
   const cx=mix(490,478,transfer),cy=mix(794,792,transfer);
   const rx=mix(420,326,transfer)*(1-.08*tension)*(1-.12*complete),ry=mix(284,205,transfer)*(1-.11*tension)*(1+.08*complete);
   const morph=mix(1.2,.22,open)*(1-.55*transfer);
   const phase=.35+t*.09;
   const alpha=1-unroll;
   if(alpha>.001){
    // Unequal lip width and a displaced eye create a continuous surface, not concentric contour strokes.
    const pin=transfer;
    const ox=cx+38*(1-pin),oy=cy+30;
    const ix=cx-30*(1-pin),iy=cy-18;
    const grad=g.createLinearGradient(ox-rx,oy-ry,ox+rx*.8,oy+ry*1.2);
    grad.addColorStop(0,`rgba(39,62,55,${alpha})`);
    grad.addColorStop(.24,`rgba(116,137,124,${alpha})`);
    grad.addColorStop(.48,`rgba(237,239,230,${alpha})`);
    grad.addColorStop(.66,`rgba(198,211,199,${alpha})`);
    grad.addColorStop(.84,`rgba(246,247,238,${alpha})`);
    grad.addColorStop(1,`rgba(53,79,66,${alpha})`);
    g.fillStyle=grad;g.beginPath();contour(ox,oy,rx,ry,1.32,phase,morph);contour(ix,iy,rx,ry,1.0,phase,morph);g.fill('evenodd');
    g.strokeStyle=`rgba(224,64,255,${alpha*.95})`;g.lineWidth=12;g.beginPath();contour(ix,iy,rx,ry,1.015,phase,morph);g.stroke();
    // Upper-right lip folds inward around a pinned lower-left contact point; the fold casts a local contact shadow.
    const fold=commit(P(t,at.your-.10,at.your+.28))*(1-arrive(P(t,at.your+.32,at.your+.73)));
    const fx=cx+rx*.98,fy=cy-ry*.42;
    const reach=75+fold*210;
    const skin=g.createLinearGradient(fx-reach,fy+180,fx+90,fy-70);
    skin.addColorStop(0,`rgba(23,45,35,${alpha})`);skin.addColorStop(.48,`rgba(246,247,238,${alpha})`);skin.addColorStop(.73,`rgba(142,168,150,${alpha})`);skin.addColorStop(1,`rgba(49,78,60,${alpha})`);
    g.fillStyle=`rgba(0,9,5,${alpha*.6})`;g.beginPath();g.moveTo(fx+14,fy-90);g.bezierCurveTo(fx+85,fy+90,fx-reach-15,fy+160,fx-reach-32,fy+265);g.lineTo(fx+38,fy+80);g.closePath();g.fill();
    g.fillStyle=skin;g.beginPath();g.moveTo(fx,fy-100);g.bezierCurveTo(fx+70,fy+45,fx-reach-20,fy+130,fx-reach,fy+245);g.bezierCurveTo(fx+10,fy+140,fx+65,fy+45,fx,fy-100);g.closePath();g.fill();
   }
   // Fifteen interval ribs peel from the lower contact edge; uneven group cadence follows clause structure.
   for(let i=0;i<count;i++){
    const delay=[0,.035,.07,.105,.14,.19,.23,.27,.31,.35,.40,.44,.47,.50,.53][i];
    const k=arrive(P(t,6.56+delay,7.15+delay));
    if(k<=0)continue;
    const x=100+i*44,y=960;
    const fromX=478+Math.cos((i/count)*Math.PI)*195,fromY=980+Math.sin(i/count*Math.PI)*25;
    const px=mix(fromX,x,k),py=mix(fromY,y,k);
    const wave=Math.sin(Math.PI*k)*(45+10*Math.sin(i));
    const w=mix(6,i===count-1?33+88*closing:33,k),h=mix(35,142,k);
    const grad=g.createLinearGradient(px,py,px+w,py);
    grad.addColorStop(0,C.ground);grad.addColorStop(.22,'#879A92');grad.addColorStop(.46,C.type);grad.addColorStop(.75,'#9AA99D');grad.addColorStop(1,C.pool);
    g.globalAlpha=k;g.fillStyle=grad;g.beginPath();g.roundRect(px,py-wave,w,h,Math.min(8,w/2));g.fill();
    const filled=arrive(P(t,7.337+i*.027,7.53+i*.027));
    g.fillStyle=`rgba(224,64,255,${.88*filled})`;g.fillRect(px+3,py-wave+h-12,w-6,8);
    g.globalAlpha=1;
   }
   // Final holding has a wider material collar around the last interval, while eligibility remains explicit.
   if(closing>0){
    g.strokeStyle=`rgba(224,64,255,${closing})`;g.lineWidth=3;g.beginPath();g.roundRect(713,952,128,156,10);g.stroke();
   }
  }
 };
});
