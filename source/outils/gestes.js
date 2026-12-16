{
const {t:T,beaker,fiole,pipette,bottle,pissette,meter,electrode,drop,arrow,bubble,zoom,ease,seg,lerp,burette,stand}=G;
const BL='rgba(40,120,220,.85)',BL2='rgba(60,140,230,.4)',WT=G.WATER;
const bench=`<rect x="0" y="384" width="600" height="36" style="fill:var(--soft)"/><line x1="0" y1="384" x2="600" y2="384" style="stroke:var(--line);stroke-width:2"/>`;
const fr=(x,d)=>x.toFixed(d).replace('.',',');
function balance(x,disp){return`<rect x="${x}" y="330" width="170" height="54" rx="8" style="fill:var(--soft);stroke:var(--ink);stroke-width:2.4"/><rect x="${x+20}" y="318" width="130" height="12" rx="3" style="fill:var(--ink)"/><rect x="${x+12}" y="342" width="90" height="30" rx="4" style="fill:var(--card);stroke:var(--ink);stroke-width:1.5"/>`+T(x+96,364,disp,{a:'end',s:18,b:1})+`<rect x="${x+112}" y="346" width="46" height="22" rx="5" style="fill:var(--acc)"/>`+T(x+135,361,'TARE',{s:11,b:1,c:'#fff'})}
function coupelle(cx,y,heap,tilt=0,c=BL){let s=`<g transform="rotate(${tilt} ${cx} ${y})"><path d="M${cx-38} ${y-8}q38 26 76 0q-38 8 -76 0z" style="fill:var(--soft);stroke:var(--ink);stroke-width:2.2;stroke-linejoin:round"/>`;if(heap>0)s+=`<path d="M${cx-24*heap} ${y-2}q${24*heap} ${-22*heap} ${48*heap} 0z" style="fill:${c}"/>`;return s+'</g>'}
const funnel=(cx,ty)=>`<path d="M${cx-34} ${ty}h68l-28 30v22h-12v-22z" style="fill:var(--card);stroke:var(--ink);stroke-width:2.2;stroke-linejoin:round"/>`;
const spatula=(x,y,load,c=BL)=>`<path d="M${x} ${y}l70 -50" style="stroke:var(--ink);stroke-width:4;stroke-linecap:round"/><ellipse cx="${x}" cy="${y}" rx="12" ry="6" style="fill:var(--soft);stroke:var(--ink);stroke-width:2"/>`+(load?`<ellipse cx="${x}" cy="${y-3}" rx="8" ry="4" style="fill:${c}"/>`:'');
const menisque=(cx,cy,my,col)=>zoom(cx,cy,70,`<rect x="${cx-16}" y="${cy+my-4.5}" width="32" height="120" style="fill:${col}"/><path d="M${cx-16} ${cy+my-4.5}q16 9 32 0" style="fill:var(--card)"/><path d="M${cx-16} ${cy+my-4.5}q16 9 32 0" style="fill:none;stroke:#555;stroke-width:1.4"/><line x1="${cx-34}" y1="${cy}" x2="${cx+34}" y2="${cy}" style="stroke:var(--ink);stroke-width:3"/><line x1="${cx-16}" y1="${cy-70}" x2="${cx-16}" y2="${cy+70}" style="stroke:var(--ink);stroke-width:2.5"/><line x1="${cx+16}" y1="${cy-70}" x2="${cx+16}" y2="${cy+70}" style="stroke:var(--ink);stroke-width:2.5"/>`);

/* ===== dissolution : t de 0 à 8 ===== */
function diss(t,o={}){const m=o.m||'2,50 g',V=o.V||'100,0 mL',ph=Math.min(7,Math.floor(t)),f=Math.min(1,t-ph);let s=bench;const SB=o.col||BL,SS=o.sol||BL2,rgb=o.rgb||'60,140,230';
  const mv=parseFloat(m.replace(',','.'));
  /* balance */
  let disp='—';if(ph===1)disp=f<.5?'31,47 g':'0,00 g';if(ph===2)disp=fr(mv*ease(seg(f,.1,.9)),2)+' g';if(ph>=3)disp=ph===3&&f<.3?fr(mv,2)+' g':'0,00 g';
  s+=balance(40,ph===0?'0,00 g':disp);
  /* coupelle */
  const heap=ph<2?0:ph===2?ease(seg(f,.1,.9)):ph===3?1-seg(f,.35,.8):0;
  let cx=125,cy=316,tilt=0;
  if(ph===3){cx=lerp(125,415,ease(seg(f,0,.3)));cy=lerp(316,128,ease(seg(f,0,.3)));tilt=-55*ease(seg(f,.3,.45))*(1-ease(seg(f,.85,1)))}
  if(ph===4){cx=415;cy=128;tilt=-55}
  if(ph<5)s+=coupelle(cx,cy,heap,tilt,SB);
  if(ph===3&&f>.38&&f<.82)for(let k=0;k<6;k++)s+=`<circle cx="${452+((k*7)%10)}" cy="${150+((f*200+k*12)%40)}" r="3" style="fill:${SB}"/>`;
  if(ph===2)s+=spatula(lerp(260,135,ease(seg(f,0,.25)))-0,lerp(250,300,ease(seg(f,0,.25))),f<.85,SB);
  /* fiole */
  let lev=ph<4?0:ph===4?.08*seg(f,.3,.9):ph===5?lerp(.08,.72,seg(f,.15,.9)):ph===6?(f<.45?.72:lerp(.72,1.2,seg(f,.5,.92))):1.2;
  const dissolved=ph>6||(ph===6&&f>.4)||(ph===5&&false);const col=ph<6?WT:ph===6?(f<.45?`rgba(${rgb},${.15+.25*seg(f,0,.4)})`:SS):SS;
  const stop=(ph===6&&f<.4)||ph===7,rot=ph===7?180*(1-Math.cos(4*Math.PI*seg(f,.05,.95)))/2:ph===6&&f<.4?10*Math.sin(f*70):0;
  s+=`<g transform="rotate(${rot} 460 300)">`+fiole(460,390,1,lev,col,'fiole jaugée '+V,stop);
  if(ph>=3&&ph<=5&&!(ph===6))s+=`<g style="opacity:${ph===5?1-seg(f,0,.15):1}">${funnel(460,150)}</g>`;
  if((ph===4||ph===5)&&ph<6)s+=`<ellipse cx="460" cy="372" rx="${ph===4?26:18*(1-seg(f,.2,.9))+4}" ry="5" style="fill:${BL};opacity:${ph===5?1-seg(f,.2,.9):1}"/>`;
  if(ph===3&&f>.5)s+=`<ellipse cx="460" cy="372" rx="${26*seg(f,.5,.85)}" ry="5" style="fill:${SB}"/>`;
  s+='</g>';
  /* pissette */
  if(ph===4){s+=pissette(330,170,-20);if(f>.2&&f<.85)s+=`<path d="M368 72Q410 80 430 132" style="stroke:${WT};stroke-width:5;fill:none"/>`}
  if(ph===5){s+=pissette(340,150,0);if(f>.15&&f<.9)s+=`<path d="M384 26Q440 40 460 180" style="stroke:${WT};stroke-width:5;fill:none"/>`;if(f>.85)s+=bubble(30,40,240,'environ 2/3 de la fiole')}
  if(ph===6&&f<.4)s+=bubble(30,40,280,'boucher et agiter : le solide se dissout');
  if(ph===6&&f>=.45){s+=pissette(360,150,0);if(f<.92)s+=drop(460,lerp(180,226,(f*8)%1),WT);if(f>.6)s+=menisque(300,110,lerp(14,0,seg(f,.6,.92)),SS)+T(300,200,'bas du ménisque sur le trait',{s:13,b:1,c:'var(--acc-ink)'})}
  if(ph===0){s+=bubble(150,60,320,'Préparer V = '+V+' à C = '+(o.C||'0,100 mol/L'));if(f>.3)s+=bubble(150,104,320,'n = C × V = '+(o.n||'1,00×10⁻² mol'));if(f>.6)s+=bubble(150,148,320,(o.M?'m = n × M = '+m:'m = n × M = '+m))}
  if(ph===1)s+=bubble(30,40,300,f<.5?'poser la coupelle sur la balance':'appuyer sur TARE : 0,00 g');
  if(ph===2)s+=bubble(30,40,300,'prélever le solide à la spatule');
  if(ph===3)s+=bubble(30,40,300,'verser dans la fiole par l’entonnoir');
  if(ph===4)s+=bubble(30,40,330,'rincer coupelle et entonnoir à l’eau');
  if(ph===7&&f>.9)s+=bubble(330,40,250,'Solution prête !');
  return s}

/* ===== remplir une burette : t de 0 à 6 ===== */
function bur(t){const ph=Math.min(5,Math.floor(t)),f=Math.min(1,t-ph);let s=bench+stand(170,30,280);
  let lev=0,col=WT;
  if(ph===0){lev=f<.6?.5*seg(f,.1,.4):.5*(1-seg(f,.6,.95));col=WT}
  if(ph===1){lev=f<.6?.5*seg(f,.1,.4):.5*(1-seg(f,.6,.95));col='rgba(230,170,60,.45)'}
  if(ph>=2){col='rgba(230,170,60,.45)';lev=ph===2?1.04*ease(seg(f,.15,.85)):ph===3?1.04-.02*seg(f,.3,.7):ph===4?lerp(1.02,1,seg(f,.2,.8)):1}
  s+=burette(280,30,lev,col,280);
  if(ph<=2)s+=funnel(280,8);
  if(ph===0){s+=pissette(400,140,-30);if(f>.1&&f<.45)s+=`<path d="M392 44Q330 10 290 14" style="stroke:${WT};stroke-width:5;fill:none"/>`;s+=bubble(330,180,250,'rincer à l’eau distillée')}
  if(ph===1){s+=bottle(450,384,'solution titrante','rgba(230,170,60,.5)',f>.1&&f<.45?-60:0,.7);s+=bubble(300,180,290,'rincer avec la solution titrante')}
  if(ph===0||ph===1){if(f>.6)for(let k=0;k<4;k++)s+=drop(280,330+((f*300+k*20)%40),ph?'rgba(230,170,60,.7)':WT)}
  s+=beaker(240,320,80,64,ph<=1?.3*f+(ph===1?.3:0):ph===3?.2+.1*f:.3,'rgba(200,200,200,.35)','déchets');
  if(ph===2){s+=bottle(450,384,'solution titrante','rgba(230,170,60,.5)',f>.1&&f<.85?-62:0,.7-.3*f);s+=bubble(300,180,290,'remplir au-dessus du zéro')}
  if(ph===3){s+=zoom(470,250,70,`<rect x="455" y="180" width="30" height="140" style="fill:rgba(230,170,60,.45)"/><circle cx="470" cy="${lerp(300,200,seg(f,.3,.8))}" r="9" style="fill:var(--card);stroke:var(--ink);stroke-width:1.5;opacity:${1-seg(f,.7,.85)}"/><line x1="452" y1="180" x2="452" y2="320" style="stroke:var(--ink);stroke-width:2.5"/><line x1="488" y1="180" x2="488" y2="320" style="stroke:var(--ink);stroke-width:2.5"/>`)+bubble(330,40,250,'chasser la bulle d’air');if(f>.2&&f<.7)s+=drop(280,lerp(320,350,(f*10)%1),'rgba(230,170,60,.7)')}
  if(ph===4){s+=menisque(470,120,lerp(-16,0,seg(f,.2,.8)),'rgba(230,170,60,.45)')+T(470,212,'zéro : bas du ménisque',{s:13,b:1,c:'var(--acc-ink)'})+`<circle cx="400" cy="38" r="12" style="fill:var(--card);stroke:var(--ink);stroke-width:2"/><circle cx="404" cy="38" r="4" style="fill:var(--ink)"/>`+T(400,70,'œil à hauteur',{s:12,c:'var(--mut)'});if(f>.2&&f<.8)s+=drop(280,lerp(320,350,(f*10)%1),'rgba(230,170,60,.7)')}
  if(ph===5)s+=bubble(330,60,240,'Burette prête !');
  return s}
window.GESTES={diss,bur,bench,balance,coupelle,funnel};
}
