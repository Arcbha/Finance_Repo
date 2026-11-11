// @shot {"props":["valuation","days","aroll","kinetic"],"anchors":["in","figure","your","fund","own","rule","fifteen","listing"]}
'use strict';
// Tokens intentionally copied from this reel's color.json; the director never invents another palette.
E.ownership = {accent:'#E040FF', ground:'#04120F', pool:'#0A2A26', type:'#EDEFE6'};
E.background('ownership-field', {
  build(el) { el.innerHTML = '<div style="position:absolute;inset:0;background:radial-gradient(ellipse at 76% 49%,#0A2A26 0%,#04120F 68%)"></div>'; },
  render(el,t) { el.style.opacity='1'; }
});
E.capStyle('field-caption', {build(c,i,el) {
  el.innerHTML=`<div style="font-family:Inter,sans-serif;font-size:42px;color:#EDEFE6;text-align:center">${E.esc(c.text||c.words.map(w=>w.t).join(' '))}</div>`;
  return t => {el.style.opacity=t<10.11?'0':'1';};
}});
E.shot('DataOwnership', ctx => {
  const {props:p,at,cam}=ctx, C=E.ownership;
  const out=E.bez(.23,1,.32,1), io=E.bez(.77,0,.175,1);
  const P=E.P, mix=E.lerp;
  const hash=i=>{let x=Math.sin(i*127.1+311.7)*43758.5453123;return x-Math.floor(x);};
  let canvas,g,points=null,title,price,upTo,stake,fundName,ant,condition,days,dayLabel,rule,bracket,calendar,foot,ring;
  const valuation='$'+Number(p.valuation.value).toFixed(2)+'T';
  const nDays=Number(p.days.value);
  const text=(s,x,y,size,weight=500,family='Space Grotesk')=>E.el(`<div class="abs" style="left:${x}px;top:${y}px;font-family:'${family}',Inter,sans-serif;font-size:${size}px;line-height:1.08;font-weight:${weight};font-feature-settings:'tnum';letter-spacing:-.035em;color:${C.type};white-space:nowrap">${E.esc(s)}</div>`);
  function set(el,opacity,x=0,y=0,scale=1){el.style.opacity=String(opacity);el.style.transform=`translate(${x}px,${y}px) scale(${scale})`;}
  function makePoints(){
    const mask=document.createElement('canvas');mask.width=1080;mask.height=1920;
    const m=mask.getContext('2d');m.font='600 146px Unbounded';m.fillStyle='white';m.textAlign='center';m.fillText(valuation,478,873);
    const pixels=m.getImageData(0,0,1080,1920).data, targets=[];
    for(let y=700;y<900;y+=4)for(let x=70;x<887;x+=4)if(pixels[(y*1080+x)*4+3]>150)targets.push([x,y]);
    points=targets.map(([x,y],i)=>({x,y,h:hash(i),h2:hash(i+761),h3:hash(i+1601)}));
  }
  return {
    win:[0,10.11],keys:[[0,478,860,1],[10.11,478,860,1]],fast:[],
    events:[0,.25,.65,1.3,1.578,2.448,3.517,3.843,4.3,4.626,5.017,5.969,6.427,6.686,7.337,7.798,8.386,8.711,9.102,9.564],
    capModes:[[0,10.11,'dark']],
    build(){
      canvas=E.el('<canvas class="abs" data-asset="collective-data-field" width="1080" height="1920" style="inset:0"></canvas>');g=canvas.getContext('2d');cam.append(canvas);
      title=text('ANTHROPIC',96,1050,86,600);title.dataset.asset='company-name';cam.append(title);
      upTo=text('UP TO',100,692,28,500);upTo.style.letterSpacing='.16em';cam.append(upTo);
      price=text(valuation,78,723,146,600,'Unbounded');price.style.width='800px';price.style.textAlign='center';price.style.transformOrigin='50% 50%';price.dataset.asset='valuation';cam.append(price);
      stake=text('COULD OWN IT',100,375,64,500);stake.dataset.asset='ownership-stake';cam.append(stake);
      fundName=text('YOUR NASDAQ 100 FUND',100,310,31,500);fundName.style.letterSpacing='.035em';cam.append(fundName);
      bracket=E.el(`<div class="abs" data-asset="fund-boundary" style="left:100px;top:590px;width:760px;height:390px;border:2px solid ${C.type}66;border-top:0;border-radius:0 0 42px 42px"></div>`);cam.append(bracket);
      ant=text('ANT',328,724,82,550,'Unbounded');ant.style.width='300px';ant.style.textAlign='center';ant.style.color=C.accent;ant.dataset.asset='conditional-ant-holding';cam.append(ant);
      condition=text('COULD OWN IT',100,375,64,500);condition.dataset.asset='conditional-ownership';cam.append(condition);
      rule=text('IF ELIGIBLE',100,375,31,500);rule.style.letterSpacing='.12em';cam.append(rule);
      days=text(String(nDays),96,570,220,600,'Unbounded');days.dataset.asset='trading-day-count';cam.append(days);
      dayLabel=text('TRADING\nDAYS',565,632,48,500);dayLabel.style.whiteSpace='pre';dayLabel.style.lineHeight='1.12';cam.append(dayLabel);
      foot=text('AFTER LISTING',100,1190,28,500);foot.style.letterSpacing='.12em';cam.append(foot);
      calendar=E.el('<div class="abs" data-asset="eligibility-calendar" style="inset:0"></div>');
      for(let i=0;i<nDays;i++)calendar.append(E.el(`<div data-asset="day-${i+1}" style="position:absolute;left:${100+(i%5)*154}px;top:${805+Math.floor(i/5)*72}px;width:132px;height:60px;border:1px solid ${C.accent};border-radius:5px;background:${C.accent}08"></div>`));
      cam.append(calendar);
      // The large figure's DOM forces font loading before window.ready; sampled only on first render after font readiness.
    },
    render(t){
      if(!points)makePoints();
      const assemble=io(P(t,.20,at.figure)), transfer=io(P(t,at.your,at.own));
      const next=io(P(t,at.rule,at.fifteen));
      const titleSmall=out(P(t,at.your,at.your+.65));
      set(title,1,0,0,1-.36*titleSmall);title.style.transformOrigin='0 0';
      const figureSolid=out(P(t,at.figure-.16,at.figure+.08))*(1-out(P(t,at.your,at.your+.30)));
      set(price,figureSolid);set(upTo,out(P(t,1.7,1.95))*(1-out(P(t,at.your,at.your+.25))));
      set(stake,(1-out(P(t,at.your-.1,at.your+.1))),0,12*(1-out(P(t,0,.4))));
      set(fundName,1-out(P(t,at.rule,at.rule+.3)));
      set(bracket,out(P(t,at.your,at.your+.45))*(1-out(P(t,at.rule,at.rule+.4))),0,35*(1-out(P(t,at.your,at.your+.45))));
      const antLate=out(P(t,8.711,9.564));
      set(ant,Math.max(out(P(t,at.own-.35,at.own))*(1-out(P(t,at.rule,at.rule+.35))),antLate),antLate*302,antLate*210,1-antLate*.68);
      set(condition,out(P(t,at.your-.12,at.your+.1))*(1-out(P(t,at.rule,at.rule+.3))));
      set(rule,out(P(t,at.rule+.08,at.rule+.42)),0,14*(1-out(P(t,at.rule+.08,at.rule+.42))));
      set(days,out(P(t,at.fifteen-.4,at.fifteen)),0,18*(1-out(P(t,at.fifteen-.4,at.fifteen))));
      set(dayLabel,out(P(t,at.fifteen-.25,at.fifteen+.15)));set(foot,out(P(t,8.711,9.1)));
      [...calendar.children].forEach((el,i)=>{
        const k=out(P(t,at.rule+.34+i*.025,at.rule+.59+i*.025));
        const fill=out(P(t,7.337+i*.025,7.59+i*.025));
        set(el,k,0,18*(1-k));el.style.background=`rgba(224,64,255,${.06+.22*fill})`;el.style.borderColor=`rgba(224,64,255,${.18+.62*fill})`;
      });
      g.clearRect(0,0,1080,1920);
      // Light is tied to the material mass; it never becomes a travelling leader.
      const light=g.createRadialGradient(460,820,30,460,820,660);light.addColorStop(0,`rgba(224,64,255,${.025*(1-next)})`);light.addColorStop(1,'rgba(224,64,255,0)');g.fillStyle=light;g.fillRect(0,0,1080,1920);
      points.forEach((q,i)=>{
        // A broad raked sheet collapses collectively, never a single bright emitter or a feedback trail.
        const a=io(P(t,.12+q.h*.42,at.figure-.08+q.h*.12));
        const depth=-300+(1-q.h2)*1050, perspective=880/(880+depth);
        const sx=478+(q.h-.47)*1900*perspective;
        const sy=785+(Math.sin(q.h*5.8+t*.56)*270+(q.h2-.5)*580)*perspective; 
        let x=mix(sx,q.x,a),y=mix(sy,q.y,a);
        const xFund=478+(q.h-.5)*610,yFund=655+q.h2*240;
        x=mix(x,xFund,transfer);y=mix(y,yFund,transfer);
        const idx=i%nDays,dx=100+(idx%5)*154+66,dy=805+Math.floor(idx/5)*72+30;
        x=mix(x,dx+(q.h-.5)*80,next);y=mix(y,dy+(q.h2-.5)*30,next);
        // The point cloud gets out of the way once its exact figure or ANT label is read.
        const opacity=(.22+q.h2*.70)*(1-.97*figureSolid)*(1-.62*transfer)*(1-next);
        if(opacity<.005)return;
        g.fillStyle=`rgba(${q.h3>.92?'237,239,230':'224,64,255'},${opacity})`;
        const r=(1.4+q.h3*1.5)*mix(perspective*(q.h2>.88?1.55:1),1,a);g.fillRect(x,y,r*1.4,r*1.4);
        if(a<.85){g.strokeStyle=`rgba(224,64,255,${opacity*.14})`;g.lineWidth=1;g.beginPath();g.moveTo(x,y);g.lineTo(x+14*(1-a),y+8*(1-a));g.stroke();}
      });
    }
  };
});
