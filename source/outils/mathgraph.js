{
const {R,deriv,axes,curve,vec,txt}=MK,{ease,seg,lerp,bubble}=G;
const A='var(--acc)',B='var(--mouvement)',O='#b4560c';
const D=(L,o)=>p=>deriv(L,p,o);
const box=(t,c)=>({t,box:1,c});
const fr=(x,d)=>x.toFixed(d).replace('.',',');
/* ---------- graphes ---------- */
const gExpLn=p=>{const x=330,y=60,w=240,h=240;let s=axes(x,y,w,h,'x','y');const X=u=>x+(u+1)/5*w,Y=v=>y+h-(v+1)/5*h;
  for(let k=-1;k<=3;k++){s+=`<line x1="${X(k)}" y1="${Y(-1)}" x2="${X(k)}" y2="${Y(-1)+5}" style="stroke:var(--ink)"/>`+txt(X(k),Y(-1)+20,String(k).replace('-','−'),12,'var(--ink)');s+=`<line x1="${X(-1)-5}" y1="${Y(k)}" x2="${X(-1)}" y2="${Y(k)}" style="stroke:var(--ink)"/>`+txt(X(-1)-16,Y(k)+4,String(k).replace('-','−'),12,'var(--ink)')}
  s+=`<line x1="${X(-1)}" y1="${Y(-1)}" x2="${X(4)}" y2="${Y(4)}" style="stroke:var(--line);stroke-width:1.5;stroke-dasharray:5 5"/>`;
  let d1='',d2='';for(let i=0;i<=60*p;i++){const u=-1+i/60*2.4;d1+=(i?'L':'M')+X(u)+' '+Y(Math.exp(u))}for(let i=1;i<=60*p;i++){const u=.25+i/60*3.75;d2+=(i>1?'L':'M')+X(u)+' '+Y(Math.log(u))}
  s+=`<path d="${d1}" style="fill:none;stroke:${A};stroke-width:3"/><path d="${d2}" style="fill:none;stroke:${B};stroke-width:3"/>`+R(X(1.3)+6,Y(3.6),'exp',17,A)+R(X(3.2),Y(1.4)-8,'ln',17,B)+R(X(3.1),Y(3.4),'y = x',14,'var(--mut)');
  if(p>.85){const E=Math.E,pt=(u,v,lab,dx,dy,c)=>`<line x1="${X(u)}" y1="${Y(v)}" x2="${X(u)}" y2="${Y(-1)}" style="stroke:var(--mut);stroke-dasharray:3 3"/><line x1="${X(u)}" y1="${Y(v)}" x2="${X(-1)}" y2="${Y(v)}" style="stroke:var(--mut);stroke-dasharray:3 3"/><circle cx="${X(u)}" cy="${Y(v)}" r="5" style="fill:${c}"/>`+R(X(u)+dx,Y(v)+dy,lab,13,'var(--ink)');
   s+=pt(0,1,'(0 ; 1)',8,-8,A)+pt(1,E,'(1 ; e ≈ 2,72)',8,4,A)+pt(1,0,'(1 ; 0)',6,-10,B)+pt(E,1,'(e ; 1)',6,18,B)}
  return s};
const gDecay=(p,lab='t_{1/2}')=>{const x=340,y=70,w=230,h=200;let s=axes(x,y,w,h,'t','N');s+=curve(x,y,w,h,u=>Math.exp(-u),p,A,[0,4],[0,1.1]);
  if(p>.6){const tx=x+Math.log(2)/4*w,ty=y+h-.5/1.1*h;s+=`<path d="M${x} ${ty}H${tx}V${y+h}" style="fill:none;stroke:${O};stroke-width:2;stroke-dasharray:5 4"/>`+R(x-34,ty+5,'N₀/2',14,O)+R(tx-14,y+h+20,lab,15,O)}return s};
const gCharge=(p,y0=0,yl='u',lim='E',tau=true)=>{const x=340,y=70,w=230,h=200;let s=axes(x,y,w,h,'t',yl);const Yl=y+h-1/1.2*h;
  s+=`<line x1="${x}" y1="${Yl}" x2="${x+w}" y2="${Yl}" style="stroke:${O};stroke-width:2;stroke-dasharray:6 5"/>`+R(x+w-30,Yl-8,lim,15,O);
  s+=curve(x,y,w,h,u=>y0+(1-y0)*(1-Math.exp(-u)),p,A,[0,5],[0,1.2]);if(tau&&p>.7){const tx=x+w/5;s+=`<line x1="${x}" y1="${y+h-(y0*1.2/1.2)*0}" x2="${tx}" y2="${Yl}" style="stroke:var(--mut);stroke-width:1.5;stroke-dasharray:4 4"/>`+R(tx-4,y+h+20,'τ',15,'var(--mut)')}return s};
const gCool=p=>{const x=340,y=70,w=230,h=200;let s=axes(x,y,w,h,'t','θ');const Y=v=>y+h-(v-10)/70*h;
  s+=`<line x1="${x}" y1="${Y(20)}" x2="${x+w}" y2="${Y(20)}" style="stroke:${O};stroke-width:2;stroke-dasharray:6 5"/>`+R(x+w-44,Y(20)-8,'θ_{ext}',15,O);
  return s+curve(x,y,w,h,u=>20+60*Math.exp(-u),p,A,[0,5],[10,80])+R(x+6,Y(80)+4,'θ₀',15,A)};
/* ---------- schémas de mécanique ---------- */
const ground=`<rect x="0" y="372" width="600" height="48" style="fill:var(--soft)"/>`;
function projectile(p,show=0){let s=ground;const ox=60,oy=360,sc=26,v0=11,al=55*Math.PI/180,g=9.81;
  s+=`<line x1="${ox}" y1="${oy}" x2="${ox+500}" y2="${oy}" style="stroke:var(--ink);stroke-width:1.5"/><line x1="${ox}" y1="${oy}" x2="${ox}" y2="${oy-300}" style="stroke:var(--ink);stroke-width:1.5"/>`+R(ox+505,oy+5,'x',16)+R(ox-6,oy-306,'y',16)+R(ox-22,oy+20,'O',15);
  const T=2*v0*Math.sin(al)/g,tt=T*p;let d='';for(let i=0;i<=60;i++){const t=tt*i/60;d+=(i?'L':'M')+(ox+v0*Math.cos(al)*t*sc).toFixed(1)+' '+(oy-(v0*Math.sin(al)*t-g*t*t/2)*sc).toFixed(1)}
  if(show>=1)s+=`<path d="${d}" style="fill:none;stroke:${A};stroke-width:2.5;stroke-dasharray:6 5"/>`;
  const bx=ox+v0*Math.cos(al)*tt*sc,by=oy-(v0*Math.sin(al)*tt-g*tt*tt/2)*sc;
  if(show===0)s+=vec(ox,oy,ox+v0*Math.cos(al)*9,oy-v0*Math.sin(al)*9,B,'v⃗₀',6,0)+`<path d="M${ox+40} ${oy}A40 40 0 0 0 ${ox+40*Math.cos(al)} ${oy-40*Math.sin(al)}" style="fill:none;stroke:var(--mut);stroke-width:1.5"/>`+R(ox+44,oy-14,'α',16,'var(--mut)');
  s+=`<circle cx="${bx}" cy="${by}" r="11" style="fill:#d7e85a;stroke:var(--ink);stroke-width:2"/>`+vec(bx,by,bx,by+60,'#e4572e','P⃗',8,0);
  if(show===2){const vx=v0*Math.cos(al),vy=v0*Math.sin(al)-g*tt;s+=vec(bx,by,bx+vx*7,by,B,'',0,0)+vec(bx,by,bx,by-vy*7,B,'',0,0)}
  return s}
function slope(p,fric){let s=ground;const al=25*Math.PI/180,x0=60,y0=372,L=520;const ex=x0+L*Math.cos(al),ey=y0-L*Math.sin(al);
  s+=`<path d="M${x0} ${y0}L${ex} ${y0}L${ex} ${ey}z" style="fill:var(--soft);stroke:var(--ink);stroke-width:2"/>`;
  const d=lerp(400,140,ease(p)),cx=x0+d*Math.cos(al),cy=y0-d*Math.sin(al),nx=-Math.sin(al),ny=-Math.cos(al);
  const bx=cx+nx*22,by=cy+ny*22;s+=`<g transform="rotate(${-25} ${bx} ${by})"><rect x="${bx-30}" y="${by-22}" width="60" height="44" rx="5" style="fill:#7aa6e8;stroke:var(--ink);stroke-width:2"/></g>`;
  s+=vec(bx,by,bx,by+90,'#e4572e','P⃗',8,10)+vec(bx,by,bx+nx*75,by+ny*75,B,'R⃗_{N}',6,0);
  if(fric)s+=vec(bx,by,bx+Math.cos(al)*70,by-Math.sin(al)*70,O,'f⃗',4,-6);
  s+=`<path d="M${x0+70} ${y0}A70 70 0 0 0 ${x0+70*Math.cos(al)} ${y0-70*Math.sin(al)}" style="fill:none;stroke:var(--mut)"/>`+R(x0+76,y0-10,'α',16,'var(--mut)');
  {const dx=-Math.cos(al),dy=Math.sin(al),ox=ex+nx*95,oy=ey+ny*95;const ax=(x2,y2,c,w)=>{const a=Math.atan2(y2-oy,x2-ox),h=8;return`<path d="M${ox} ${oy}L${x2} ${y2}M${x2-h*Math.cos(a-.42)} ${y2-h*Math.sin(a-.42)}L${x2} ${y2}L${x2-h*Math.cos(a+.42)} ${y2-h*Math.sin(a+.42)}" style="fill:none;stroke:${c};stroke-width:${w};stroke-linecap:round"/>`};s+=ax(ox+dx*470,oy+dy*470,'var(--ink)',1.6)+ax(ox+nx*80,oy+ny*80,'var(--ink)',1.6)+ax(ox+dx*36,oy+dy*36,A,3)+ax(ox+nx*34,oy+ny*34,A,3)+R(ox+dx*470-4,oy+dy*470+20,'x',16)+R(ox+nx*80+8,oy+ny*80,'y',16)+R(ox+dx*16-4,oy+dy*16+20,'i⃗',15,A)+R(ox+nx*18+8,oy+ny*18,'j⃗',15,A)+R(ox+6,oy-6,'O',15)}
  return s}
function fall(p,fric){let s=ground+G.rep(60,40,{lx:0,ly:320,ydown:1,yl:'z',jl:'u⃗_z',jleft:1});const t=p*3;const v=fric?9.81*1*(1-Math.exp(-t/1)):9.81*t,y=fric?40+12*(9.81*(t-1+Math.exp(-t))):40+12*4.9*t*t;const by=Math.min(350,y);
  s+=`<circle cx="120" cy="${by}" r="16" style="fill:#d7e85a;stroke:var(--ink);stroke-width:2"/>`+vec(120,by,120,by+70,'#e4572e','P⃗',8,0);if(fric)s+=vec(120,by,120,by-Math.min(70,7*v),O,'f⃗',8,4);return s}
const mini=(svg,x=372,y=8,k=.37)=>`<g transform="translate(${x},${y}) scale(${k})"><rect x="0" y="0" width="600" height="420" rx="20" style="fill:var(--card);stroke:var(--line);stroke-width:3"/>${svg}</g>`;
const rnd=(a,b,d=0)=>{const k=10**d;return Math.round((a+Math.random()*(b-a))*k)/k};const pick=a=>a[Math.floor(Math.random()*a.length)];
const f=(x,d)=>(Math.abs(x)<.5*10**-d?0:x).toFixed(d).replace('.',',').replace('-','−');
const sci=(x,n=2)=>{if(!x)return '0';const e=Math.floor(Math.log10(Math.abs(x))),m=x/10**e;return f(m,n-1)+'×10<sup>'+String(e).replace('-','−')+'</sup>'};
Object.assign(window,{MG:{D,box,fr,A,B,O,gExpLn,gDecay,gCharge,gCool,projectile,slope,fall,ground,mini,rnd,pick,f,sci}});
}
