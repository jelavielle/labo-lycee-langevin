{
const {t:T,beaker,fiole,pipette,bottle,pissette,meter,electrode,drop,arrow,bubble,zoom,ease,seg,lerp}=G;
const L1=G.LIQ,L2=G.LIQ2;
const fr=(x,d)=>x.toFixed(d).replace('.',',');
const bench=`<rect x="0" y="384" width="600" height="36" style="fill:var(--soft)"/><line x1="0" y1="384" x2="600" y2="384" style="stroke:var(--line);stroke-width:2"/>`;
/* ===== scène de dilution : t de 0 à 8 ===== */
function dil(t,o={}){const V0=o.V0||'10,0 mL',V1=o.V1||'100,0 mL',ph=Math.min(7,Math.floor(t)),f=Math.min(1,t-ph);let s=bench;
  /* flacon */
  const tilt=ph===1?75*ease(seg(f,0,.25))*(1-ease(seg(f,.75,1))):0,lift=ph===1?-90*ease(seg(f,0,.2))*(1-ease(seg(f,.8,1))):0;
  s+=`<g transform="translate(0,${lift})">`+bottle(80,384,'S₀ mère',L1,tilt,ph>=2?.55:.7)+`</g>`;
  if(ph===1&&f>.25&&f<.78)s+=`<path d="M147 ${302+lift+0}Q170 ${270} 205 300" style="stroke:${L1};stroke-width:6;fill:none;opacity:.9"/>`;
  /* bécher */
  let bl=ph<1?0:ph===1?.55*seg(f,.25,.75):ph===2?.55-.1*seg(f,.4,.95):ph===3?.45+.02*seg(f,.1,.9):.47;
  s+=beaker(170,250,90,110,bl,L1,'bécher de S₀');
  /* fiole */
  let fl=ph<4?0:ph===4?.12*seg(f,.65,.95):ph===5?lerp(.12,.75,seg(f,.2,.9)):ph===6?(f<.4?.75:lerp(.75,1.2,seg(f,.45,.92))):1.2;
  const stop=(ph===6&&f<.38)||ph===7,rot=ph===7?180*(1-Math.cos(4*Math.PI*seg(f,.05,.95)))/2:ph===6&&f<.38?8*Math.sin(f*60):0;
  s+=`<g transform="rotate(${rot} 470 300)">`+fiole(470,390,1,fl,ph>=5?L2:L1,'fiole jaugée '+V1,stop)+`</g>`;
  /* pipette */
  if(ph>=2&&ph<=4){let x=215,tip=150,lev=0;
    if(ph===2){tip=lerp(150,345,ease(seg(f,0,.35)));lev=1.06*seg(f,.42,.95)}
    if(ph===3){tip=345;lev=lerp(1.06,1,seg(f,.15,.85))}
    if(ph===4){tip=345-95*ease(seg(f,0,.22));x=lerp(215,470,ease(seg(f,.22,.48)));if(f>.48)tip=lerp(250,290,ease(seg(f,.48,.6)));lev=1-seg(f,.65,.95)}
    s+=pipette(x,tip,220,lev,L1,true);if(ph===3&&f>.2&&f<.85&&(f*20%2)<1)s+=drop(x,tip+14);
    if(ph===3){const tr=G.pipTrait(tip,220),my=lerp(-24,-5,seg(f,.15,.85));s+=zoom(330,120,72,`<rect x="300" y="40" width="60" height="170" style="fill:var(--card)"/><rect x="312" y="${120+my}" width="36" height="120" style="fill:${L1}"/><path d="M312 ${120+my}q18 10 36 0" style="fill:var(--card)"/><path d="M312 ${120+my}q18 10 36 0" style="fill:none;stroke:color-mix(in srgb,${L1} 60%,#000);stroke-width:1.6"/><line x1="296" y1="120" x2="364" y2="120" style="stroke:var(--ink);stroke-width:3"/><line x1="312" y1="40" x2="312" y2="210" style="stroke:var(--ink);stroke-width:2.5"/><line x1="348" y1="40" x2="348" y2="210" style="stroke:var(--ink);stroke-width:2.5"/>`)+T(330,212,'bas du ménisque sur le trait',{s:13,b:1,c:'var(--acc-ink)'})}}
  /* pissette */
  if(ph===5||(ph===6&&f>=.4)){s+=pissette(380,150,0);const k=ph===5?seg(f,.1,.9):seg(f,.45,.92);if(k>0&&k<1)s+=ph===5?`<path d="M424 26Q460 60 470 180" style="stroke:${G.WATER};stroke-width:5;fill:none;stroke-dasharray:2 0"/>`:drop(470,lerp(180,230,(f*8)%1),G.WATER)}
  if(ph===6&&f>.6){const my=lerp(14,-4.5,seg(f,.6,.92));s+=zoom(330,110,70,`<rect x="314" y="${110+my}" width="32" height="120" style="fill:${L2}"/><path d="M314 ${110+my}q16 9 32 0" style="fill:var(--card)"/><path d="M314 ${110+my}q16 9 32 0" style="fill:none;stroke:color-mix(in srgb,${L2} 60%,#000);stroke-width:1.6"/><line x1="296" y1="110" x2="364" y2="110" style="stroke:var(--ink);stroke-width:3"/><line x1="314" y1="40" x2="314" y2="180" style="stroke:var(--ink);stroke-width:2.5"/><line x1="346" y1="40" x2="346" y2="180" style="stroke:var(--ink);stroke-width:2.5"/>`)}
  /* calcul */
  if(ph===0){s+=bubble(150,60,300,'Solution mère : C₀ = '+(o.C0||'0,10 mol/L'));if(f>.3)s+=bubble(150,104,300,'Solution fille : C₁ = '+(o.C1||'0,010 mol/L'));if(f>.55)s+=bubble(150,148,300,'F = C₀ / C₁ = '+(o.F||'10'));if(f>.75)s+=bubble(150,192,300,'V₀ = V₁ / F = '+V0)}
  if(ph===7&&f>.9)s+=bubble(330,40,250,'Solution fille prête !');
  return s}

/* ===== scène pH : t de 0 à 6 ===== */
const SOLS=[['tampon 7',60,'7,00'],['tampon 4',150,'4,00'],['eau de rinçage',240,'']];
function phs(t,o={}){const ph=Math.min(5,Math.floor(t)),f=Math.min(1,t-ph);let s=bench;
  if(ph===5){/* graphique */const X=v=>90+v*120,Y=v=>360-v*75;s='<rect x="0" y="0" width="600" height="420" style="fill:var(--card)"/>';
    for(let i=0;i<=4;i++)s+=`<line x1="${X(i)}" y1="${Y(0)}" x2="${X(i)}" y2="${Y(4.4)}" style="stroke:var(--line)"/>`+T(X(i),Y(0)+22,String(i),{s:13,c:'var(--mut)'});
    for(let i=0;i<=4;i++)s+=`<line x1="${X(0)}" y1="${Y(i)}" x2="${X(4)}" y2="${Y(i)}" style="stroke:var(--line)"/>`+T(X(0)-14,Y(i)+5,String(i),{s:13,c:'var(--mut)'});
    s+=T(X(4)+10,Y(0)+40,'−log C',{a:'end',b:1})+T(X(0),Y(4.4)-10,'pH',{a:'start',b:1});
    const A=[[1,1],[2,2],[3,3]],B=[[1,2.88],[2,3.39],[3,3.91]];A.forEach((p,i)=>{if(f>.1+i*.08)s+=`<circle cx="${X(p[0])}" cy="${Y(p[1])}" r="7" style="fill:var(--acc)"/>`});
    if(f>.38)s+=`<line x1="${X(0)}" y1="${Y(0)}" x2="${X(lerp(0,4,seg(f,.38,.55)))}" y2="${Y(lerp(0,4,seg(f,.38,.55)))}" style="stroke:var(--acc);stroke-width:3"/>`+T(X(3.6),Y(3.9),'acide fort : pH = −log C',{a:'end',b:1,c:'var(--acc-ink)'});
    B.forEach((p,i)=>{if(f>.6+i*.06)s+=`<rect x="${X(p[0])-6}" y="${Y(p[1])-6}" width="12" height="12" style="fill:var(--ink)"/>`});
    if(f>.82)s+=`<line x1="${X(1)}" y1="${Y(2.88)}" x2="${X(3.6)}" y2="${Y(2.88+.515*2.6)}" style="stroke:var(--ink);stroke-width:2.5;stroke-dasharray:7 5"/>`+T(X(3.9),Y(4.25),'acide faible : pente ≈ 0,5',{a:'end',b:1});
    return s}
  s+=meter(390,30,190,104,o.disp||'—','pH-mètre');
  /* positions de l’électrode */
  let ex=250,ey=100,disp='—',rinse=false,paper=false;
  const down=(x,a,b)=>{ex=x;ey=lerp(80,255,ease(seg(f,a,b)))};
  if(ph===0){rinse=f<.3;if(f>=.3){down(60,.3,.55);if(f>.6)disp=fr(lerp(6.6,7.0,seg(f,.6,.85)),2)}}
  if(ph===1){rinse=f<.3;if(f>=.3){down(150,.3,.55);if(f>.6)disp=fr(lerp(4.6,4.0,seg(f,.6,.85)),2)}}
  if(ph===2){ex=240;ey=110;rinse=f<.5;paper=f>=.5}
  if(ph===3){down(440,0,.3);disp=f>.35?fr(1.0+0.6*Math.exp(-6*seg(f,.35,1))+(f<.95?0.02*Math.sin(f*40):0),2):'—'}
  if(ph===4){const k=Math.min(2,Math.floor(f*3)),g=f*3-k;ex=[380,470,560][k];ey=lerp(80,255,ease(seg(g,0,.4)))*1;disp=g>.45?fr(k+1,2):'—'}
  /* béchers */
  SOLS.forEach(([n,x])=>{s+=beaker(x-35,280,70,90,.6,n==='eau de rinçage'?G.WATER:'rgba(230,180,60,.3)',n)});
  if(ph>=3&&ph!==4)s+=beaker(400,280,80,90,.6,L1,'HCl 0,10 mol/L');
  if(ph===4)[['10⁻¹',380],['10⁻²',470],['10⁻³',560]].forEach(([c,x],i)=>{s+=beaker(x-32,280,64,90,.6,`rgba(70,140,230,${.38-i*.1})`,'C = '+c)});
  if(ph===4){const k=Math.min(2,Math.floor(f*3));s+=`<rect x="20" y="40" width="200" height="${30+28*(k+1)}" rx="10" style="fill:var(--card);stroke:var(--line)"/>`+T(120,64,'C (mol/L)    pH',{b:1,s:14});for(let i=0;i<=k;i++)if(i<k||f*3-k>.45)s+=T(120,92+28*i,['1,0×10⁻¹','1,0×10⁻²','1,0×10⁻³'][i]+'    '+fr(i+1,2),{s:14})}
  s+=`<path d="M${ex} ${ey}Q${ex} 40 390 70" style="stroke:var(--ink);stroke-width:2;fill:none"/>`+electrode(ex,ey,90);
  if(rinse){s+=pissette(ex+80,ey+40,-20);for(let i=0;i<3;i++)s+=drop(ex+4,ey+100+((f*300+i*20)%60),G.WATER)}
  if(paper)s+=`<rect x="${ex+8}" y="${ey+60}" width="40" height="34" rx="4" style="fill:var(--card);stroke:var(--mut)"/>`+T(ex+70,ey+82,'papier doux',{s:12,c:'var(--mut)',a:'start'});
  s=s.replace(meter(390,30,190,104,o.disp||'—','pH-mètre'),meter(390,30,190,104,disp,'pH-mètre'));
  if(ph<=1&&f>.88)s+=bubble(380,150,210,'Étalonnage '+(ph+1)+'/2 validé');
  return s}

window.ANIM={dil,phs,bench};
}
