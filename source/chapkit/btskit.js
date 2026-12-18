/* BTS Ciel : composants, oscilloscope, Bode, spectre (inclus dans chaque chapitre BTS) */
const {t:T,ease,seg,arrow,lerp}=G;const plot=(...a)=>G.plot(...a).svg;
const fr=(x,d)=>(Math.abs(x)<.5*10**-d?0:Number(x)).toFixed(d).replace('.',',').replace('-','−');
const INK='var(--ink)',ACC='var(--acc)',AI='var(--acc-ink)',MUT='var(--mut)',C1='var(--c1,#e8a21c)',C2='var(--c2,#2f7fd8)',C3='var(--c3,#d8452f)';
const sci=(x,n=3)=>{if(!x)return '0';const e=Math.floor(Math.log10(Math.abs(x))),m=x/10**e;if(e>=-2&&e<=3)return fr(x,Math.max(0,n-1-e));return fr(m,n-1)+'×10'+String(e).replace('-','⁻').replace(/\d/g,d=>'⁰¹²³⁴⁵⁶⁷⁸⁹'[d])};
const eng=(x,u,n=3)=>{if(!x)return '0 '+u;const P=[[1e9,'G'],[1e6,'M'],[1e3,'k'],[1,''],[1e-3,'m'],[1e-6,'µ'],[1e-9,'n'],[1e-12,'p']];const a=Math.abs(x);const [k,p]=P.find(([k])=>a>=k*.9999)||P[P.length-1];const v=x/k;return fr(v,Math.max(0,n-1-Math.floor(Math.log10(Math.abs(v)+1e-12))))+' '+p+u};
const BK={
 wire(pts,c=INK,w=2.2){return`<path d="M${pts.map(p=>p.join(' ')).join('L')}" style="fill:none;stroke:${c};stroke-width:${w};stroke-linejoin:round"/>`},
 dot(x,y,c=INK){return`<circle cx="${x}" cy="${y}" r="4.5" style="fill:${c}"/>`},
 /* dipôles centrés en (x,y), longueur 60 ; v=true : vertical */
 R(x,y,lab='R',v=false,c=INK,fill='var(--card)'){const r=v?`<rect x="${x-9}" y="${y-22}" width="18" height="44" rx="2" style="fill:${fill};stroke:${c};stroke-width:2.2"/><path d="M${x} ${y-30}V${y-22}M${x} ${y+22}V${y+30}" style="stroke:${c};stroke-width:2.2"/>`:`<rect x="${x-22}" y="${y-9}" width="44" height="18" rx="2" style="fill:${fill};stroke:${c};stroke-width:2.2"/><path d="M${x-30} ${y}H${x-22}M${x+22} ${y}H${x+30}" style="stroke:${c};stroke-width:2.2"/>`;return r+(lab?(v?T(x-16,y+5,lab,{s:15,b:1,a:'end'}):T(x,y-16,lab,{s:15,b:1})):'')},
 C(x,y,lab='C',v=false,c=INK){const r=v?`<path d="M${x} ${y-30}V${y-5}M${x} ${y+5}V${y+30}M${x-16} ${y-5}H${x+16}M${x-16} ${y+5}H${x+16}" style="stroke:${c};stroke-width:2.4;fill:none"/>`:`<path d="M${x-30} ${y}H${x-5}M${x+5} ${y}H${x+30}M${x-5} ${y-16}V${y+16}M${x+5} ${y-16}V${y+16}" style="stroke:${c};stroke-width:2.4;fill:none"/>`;return r+(lab?(v?T(x-22,y+5,lab,{s:15,b:1,a:'end'}):T(x,y-22,lab,{s:15,b:1})):'')},
 L(x,y,lab='L',v=false,c=INK){let d='';if(v){d=`M${x} ${y-30}V${y-20}`;for(let i=0;i<4;i++)d+=`A6 5 0 0 1 ${x} ${y-20+(i+1)*10}`;d+=`V${y+30}`}else{d=`M${x-30} ${y}H${x-20}`;for(let i=0;i<4;i++)d+=`A5 6 0 0 1 ${x-20+(i+1)*10} ${y}`;d+=`H${x+30}`}return`<path d="${d}" style="fill:none;stroke:${c};stroke-width:2.4"/>`+(lab?(v?T(x-14,y+5,lab,{s:15,b:1,a:'end'}):T(x,y-14,lab,{s:15,b:1})):'')},
 gen(x,y,lab='E',kind='dc',c=INK){let s=`<circle cx="${x}" cy="${y}" r="20" style="fill:var(--card);stroke:${c};stroke-width:2.2"/><path d="M${x} ${y-30}V${y-20}M${x} ${y+20}V${y+30}" style="stroke:${c};stroke-width:2.2"/>`;
  if(kind==='ac'){let d='';for(let i=0;i<=20;i++){const u=-12+i*1.2;d+=(i?'L':'M')+(x+u)+' '+(y-7*Math.sin(u/12*Math.PI))}s+=`<path d="${d}" style="fill:none;stroke:${c};stroke-width:2"/>`}else if(kind==='sq'){s+=`<path d="M${x-12} ${y+6}H${x-6}V${y-6}H${x+2}V${y+6}H${x+10}V${y-6}H${x+13}" style="fill:none;stroke:${c};stroke-width:2"/>`}else s+=`<path d="M${x} ${y-13}V${y+13}" style="stroke:${c};stroke-width:2"/>`+T(x+9,y-8,'+',{s:13,b:1});
  return s+(lab?T(x-28,y+5,lab,{s:15,b:1,a:'end'}):'')},
 led(x,y,on=0,v=true,c=INK){const col=on?'#e33':'var(--card)';let s=v?`<path d="M${x} ${y-30}V${y-10}M${x} ${y+10}V${y+30}" style="stroke:${c};stroke-width:2.2"/><path d="M${x-12} ${y-10}H${x+12}L${x} ${y+10}z" style="fill:${col};stroke:${c};stroke-width:2"/><path d="M${x-12} ${y+10}H${x+12}" style="stroke:${c};stroke-width:2.4"/>`:'';
  if(on)s+=`<circle cx="${x}" cy="${y}" r="${20+6*on}" style="fill:#f44;opacity:${.12+.25*on}"/>`;return s+`<path d="M${x+16} ${y-4}l12 -10M${x+18} ${y+6}l12 -10" style="stroke:${c};stroke-width:1.6"/>`},
 gnd(x,y,c=INK){return`<path d="M${x} ${y}V${y+10}M${x-14} ${y+10}H${x+14}M${x-9} ${y+15}H${x+9}M${x-4} ${y+20}H${x+4}" style="stroke:${c};stroke-width:2.2"/>`},
 /* flèche de tension (convention, pointe vers le +) */
 U(x1,y1,x2,y2,lab,c=C2,side=1){const mx=(x1+x2)/2,my=(y1+y2)/2,dx=x2-x1,dy=y2-y1,n=Math.hypot(dx,dy)||1;return arrow(x1,y1,x2,y2,c)+T(mx+side*(-dy/n)*20+(dy?0:0),my+side*(dx/n)*(-20)+5,lab,{s:15,b:1,c,a:dy?(side>0?'start':'end'):'middle'})},
 I(x,y,dir,lab,c=C3){const a={r:0,l:Math.PI,u:-Math.PI/2,d:Math.PI/2}[dir];const h=9;return`<path d="M${x+h*Math.cos(a)} ${y+h*Math.sin(a)}L${x-h*Math.cos(a-.6)} ${y-h*Math.sin(a-.6)}L${x-h*Math.cos(a+.6)} ${y-h*Math.sin(a+.6)}z" style="fill:${c}"/>`+T(x+(dir==='u'||dir==='d'?14:0),y+(dir==='u'||dir==='d'?5:-12),lab,{s:15,b:1,c,a:dir==='u'||dir==='d'?'start':'middle'})},
 box(x,y,w,h,t1,t2,c=ACC,fill='var(--acc-soft)'){return`<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="12" style="fill:${fill};stroke:${c};stroke-width:2"/>`+T(x+w/2,y+h/2+(t2?-4:5),t1,{s:14,b:1})+(t2?T(x+w/2,y+h/2+16,t2,{s:12,c:MUT}):'')},
 chain(B,y,p,w=100,gap=18,x0){const n=B.length,W=n*w+(n-1)*gap,X=x0!==undefined?x0:(600-W)/2;let s='';B.forEach((b,i)=>{if(p<i/(n+1))return;const x=X+i*(w+gap);s+=BK.box(x,y,w,64,b[0],b[1],b[2]||ACC,b[3]);if(i)s+=arrow(x-gap,y+32,x-2,y+32,INK)});return s},
 /* écran d'oscilloscope : tr=[{f:t=>V, vd:V par div, c, off:div}] ; td : s par div */
 osc(x,y,w,h,tr,td,p=1,o={}){const nx=10,ny=8,dx=w/nx,dy=h/ny;let s=`<rect x="${x-8}" y="${y-8}" width="${w+16}" height="${h+16}" rx="10" style="fill:#1b2430"/><rect x="${x}" y="${y}" width="${w}" height="${h}" style="fill:#0f1a14"/>`;
  for(let i=1;i<nx;i++)s+=`<line x1="${x+i*dx}" y1="${y}" x2="${x+i*dx}" y2="${y+h}" style="stroke:#2f4a3a;stroke-width:${i===5?1.6:1}"/>`;for(let j=1;j<ny;j++)s+=`<line x1="${x}" y1="${y+j*dy}" x2="${x+w}" y2="${y+j*dy}" style="stroke:#2f4a3a;stroke-width:${j===4?1.6:1}"/>`;
  const id='cl'+Math.random().toString(36).slice(2,8);s+=`<clipPath id="${id}"><rect x="${x}" y="${y}" width="${w}" height="${h}"/></clipPath><g clip-path="url(#${id})">`;
  tr.forEach(q=>{const N=Math.max(2,Math.round(400*p));let d='';for(let i=0;i<=N;i++){const t=i/400*nx*td+(o.t0||0);const v=q.f(t);const yy=y+h/2-(v/q.vd+(q.off||0))*dy;d+=(i?'L':'M')+(x+i/400*w).toFixed(1)+' '+Math.max(y-40,Math.min(y+h+40,yy)).toFixed(1)}s+=`<path d="${d}" style="fill:none;stroke:${q.c||'#ffd54a'};stroke-width:2.4"/>`;
   const yz=y+h/2-(q.off||0)*dy;s+=`<path d="M${x-8} ${yz-6}L${x} ${yz}L${x-8} ${yz+6}z" style="fill:${q.c||'#ffd54a'}"/>`});
  s+='</g>';if(o.lab!==false){s+=T(x,y+h+28,tr.map((q,i)=>'CH'+(i+1)+' : '+eng(q.vd,'V')+' par div').join('   '),{s:13,b:1,a:'start',c:INK})+T(x+w,y+h+28,eng(td,'s')+' par div',{s:13,b:1,a:'end',c:INK})}return s},
 /* diagramme de Bode en gain (fn : f → G en dB) */
 bode(x,y,w,h,f0,f1,g0,g1,fn,p=1,o={}){const L0=Math.log10(f0),L1=Math.log10(f1),X=f=>x+(Math.log10(f)-L0)/(L1-L0)*w,Y=g=>y+h-(g-g0)/(g1-g0)*h;let s=`<rect x="${x}" y="${y}" width="${w}" height="${h}" style="fill:var(--card);stroke:var(--line)"/>`;
  for(let e=Math.ceil(L0);e<=L1;e++){for(let k=1;k<10;k++){const f=k*10**e;if(f<f0||f>f1)continue;s+=`<line x1="${X(f)}" y1="${y}" x2="${X(f)}" y2="${y+h}" style="stroke:var(--line);stroke-width:${k===1?1.4:.6}"/>`}const f=10**e;s+=T(X(f),y+h+16,eng(f,'Hz',1).replace(',0',''),{s:12,c:MUT})}
  for(let g=Math.ceil(g0/(o.gs||10))*(o.gs||10);g<=g1;g+=(o.gs||10)){s+=`<line x1="${x}" y1="${Y(g)}" x2="${x+w}" y2="${Y(g)}" style="stroke:var(--line)"/>`+T(x-6,Y(g)+4,String(g).replace('-','−'),{s:12,c:MUT,a:'end'})}
  s+=T(x+w,y+h+34,o.xl||'f (échelle log)',{s:13,b:1,a:'end'})+T(x,y-8,o.yl||'G (dB)',{s:13,b:1,a:'start'});
  const id='cb'+Math.random().toString(36).slice(2,8);s+=`<clipPath id="${id}"><rect x="${x}" y="${y}" width="${w}" height="${h}"/></clipPath><g clip-path="url(#${id})">`;
  (Array.isArray(fn)?fn:[fn]).forEach((F,k)=>{const N=Math.max(2,Math.round(200*p));let d='';for(let i=0;i<=N;i++){const f=10**(L0+i/200*(L1-L0));d+=(i?'L':'M')+X(f).toFixed(1)+' '+Y(F(f)).toFixed(1)}s+=`<path d="${d}" style="fill:none;stroke:${(o.cs||[ACC,C1,C2])[k]};stroke-width:${o.dash&&k?2:3};${o.dash&&k?'stroke-dasharray:6 5':''}"/>`});
  if(o.pts)o.pts.forEach(([f,g])=>{s+=`<circle cx="${X(f)}" cy="${Y(g)}" r="5" style="fill:${C3}"/>`});
  return s+'</g>'},
 bx(x,w,f0,f1,f){return x+(Math.log10(f)-Math.log10(f0))/(Math.log10(f1)-Math.log10(f0))*w},
 /* spectre d'amplitude : lines=[[f,A]] */
 spec(x,y,w,h,lines,fmax,amax,p=1,o={}){const X=f=>x+f/fmax*w,Y=a=>y+h-a/amax*h;let s=`<line x1="${x}" y1="${y+h}" x2="${x+w}" y2="${y+h}" style="stroke:${INK};stroke-width:1.6"/><line x1="${x}" y1="${y+h}" x2="${x}" y2="${y}" style="stroke:${INK};stroke-width:1.6"/>`+T(x+w,y+h+34,o.xl||'f',{s:13,b:1,a:'end'})+T(x,y-8,o.yl||'amplitude',{s:13,b:1,a:'start'});
  (o.tx||[]).forEach(f=>{s+=T(X(f),y+h+16,o.txl?o.txl(f):String(f),{s:12,c:MUT})});
  lines.forEach(([f,a],i)=>{if(p<i/lines.length)return;s+=`<line x1="${X(f)}" y1="${y+h}" x2="${X(f)}" y2="${Y(a)}" style="stroke:${o.c||ACC};stroke-width:6;stroke-linecap:round"/>`});return s},
 /* plaque d'essai stylisée */
 board(x,y,w,h){let s=`<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="10" style="fill:#f4efe4;stroke:#c9bfa8;stroke-width:2"/>`;for(let i=0;i<w/14-1;i++)for(let j=0;j<h/14-1;j++)if(j%6)s+=`<rect x="${x+10+i*14}" y="${y+10+j*14}" width="4" height="4" style="fill:#cfc5ae"/>`;return s},
 /* multimètre compact */
 dmm(x,y,val,unit,mode='V',c='#f2c94c'){return`<rect x="${x}" y="${y}" width="120" height="150" rx="14" style="fill:${c};stroke:${INK};stroke-width:2"/><rect x="${x+12}" y="${y+14}" width="96" height="44" rx="4" style="fill:#cfe3c8;stroke:${INK}"/>`+T(x+100,y+46,val,{s:22,b:1,c:'#222',a:'end'})+T(x+60,y+80,unit,{s:14,b:1,c:'#222'})+`<circle cx="${x+60}" cy="${y+112}" r="20" style="fill:#333"/>`+T(x+60,y+117,mode,{s:13,b:1,c:'#fff'})}
};
/* sinusoïde, carré, triangle */
const SIG={sin:(A,f,ph=0,o=0)=>t=>o+A*Math.sin(2*Math.PI*f*t+ph),sq:(A,f,a=.5,lo=0)=>t=>{const u=((t*f)%1+1)%1;return u<a?A:lo},tri:(A,f)=>t=>{const u=((t*f)%1+1)%1;return A*(u<.5?4*u-1:3-4*u)}};
