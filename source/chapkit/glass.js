{
let uid=0;
const G={};
G.LIQ='rgba(70,140,230,.38)';G.LIQ2='rgba(70,140,230,.18)';G.WATER='rgba(120,180,240,.22)';
const W='stroke:var(--ink);stroke-width:2.4;fill:none;stroke-linejoin:round;stroke-linecap:round';
G.W=W;
G.t=(x,y,s,o={})=>{let fs=(o.s||15);const col=o.c||'var(--ink)',a=o.a||'middle';s=String(s);
  if(window.MK&&window.FRAC&&s.indexOf('<')<0){const fp=FRAC.parts(MK.norm(s));if(fp){let w=MK.W(fp,fs,o.b);const avail=a==='middle'?2*Math.min(x-6,594-x):a==='end'?x-6:594-x;if(avail>20&&w>avail){fs*=avail/w;w=MK.W(fp,fs,o.b)}
    const x0=a==='middle'?x-w/2:a==='end'?x-w:x;return MK.R(x0,y,fp,fs,col,o.b)}}
  if(window.MK){const rich=MK.rich(s),n=rich?MK.norm(s):s.replace(/<[^>]+>/g,'').replace(/&[a-z]+;/g,'x');const w=MK.wSeg(n,fs,o.b);
    const avail=a==='middle'?2*Math.min(x-6,594-x):a==='end'?x-6:594-x;if(avail>20&&w>avail)fs*=avail/w;
    if(rich){const w2=MK.wSeg(n,fs,o.b),x0=a==='middle'?x-w2/2:a==='end'?x-w2:x;return MK.R(x0,y,[{t:n,c:col,b:o.b}],fs,col)}}
  return `<text x="${x}" y="${y}" text-anchor="${a}" style="fill:${col};font:${o.b?'700 ':''}${fs.toFixed(1)}px Arial,'Helvetica Neue',Helvetica,sans-serif">${s}</text>`};
/* repère d'origine O : axes Ox (vers la droite) et Oy (vers le haut, ou le bas si ydown), vecteurs unitaires i⃗ et j⃗ */
G.rep=(ox,oy,o={})=>{const lx=o.lx==null?90:o.lx,ly=o.ly==null?90:o.ly,yd=o.ydown?1:-1,c=o.c||'var(--ink)',u=o.u||34,cu=o.cu||'var(--acc)';let s='';
  const ax=(x1,y1,x2,y2)=>{const a=Math.atan2(y2-y1,x2-x1),h=8;return`<path d="M${x1} ${y1}L${x2} ${y2}M${(x2-h*Math.cos(a-.4)).toFixed(1)} ${(y2-h*Math.sin(a-.4)).toFixed(1)}L${x2} ${y2}L${(x2-h*Math.cos(a+.4)).toFixed(1)} ${(y2-h*Math.sin(a+.4)).toFixed(1)}" style="fill:none;stroke:${c};stroke-width:1.6;stroke-linecap:round;stroke-linejoin:round"/>`};
  const nx=o.nx||0,ny=o.ny||0;
  if(lx)s+=ax(ox-nx,oy,ox+lx,oy)+G.t(ox+lx-2,oy+(yd<0?18:-8),o.xl||'x',{s:14,b:1,c,a:'end'});
  if(ly)s+=ax(ox,oy-yd*ny,ox,oy+yd*ly)+G.t(ox-8,oy+yd*ly+(yd<0?6:12),o.yl||'y',{s:14,b:1,c,a:'end'});
  if(!o.noO)s+=G.t(ox-7,oy+(yd<0?16:-6),'O',{s:14,b:1,c,a:'end'})+`<circle cx="${ox}" cy="${oy}" r="2.6" style="fill:${c}"/>`;
  if(!o.nou){const A=(x2,y2)=>{const a=Math.atan2(y2-oy,x2-ox),h=7;return`<path d="M${ox} ${oy}L${x2} ${y2}M${(x2-h*Math.cos(a-.45)).toFixed(1)} ${(y2-h*Math.sin(a-.45)).toFixed(1)}L${x2} ${y2}L${(x2-h*Math.cos(a+.45)).toFixed(1)} ${(y2-h*Math.sin(a+.45)).toFixed(1)}" style="fill:none;stroke:${cu};stroke-width:3;stroke-linecap:round;stroke-linejoin:round"/>`};
    if(lx)s+=A(ox+u,oy)+G.t(ox+u/2,oy+(yd<0?18:-8),o.il||'i⃗',{s:13,b:1,c:cu});
    if(ly)s+=A(ox,oy+yd*u)+G.t(ox+(o.jleft?-12:12),oy+yd*u/2+5,o.jl||'j⃗',{s:13,b:1,c:cu,a:o.jleft?'end':'start'})}
  return s};
/* repère de Frenet en M : u⃗_t tangent (angle ang, en radians, sens du mouvement), u⃗_n vers le centre (cx,cy) */
G.frenet=(x,y,ang,cx,cy,o={})=>{const L=o.L||42,c=o.c||'var(--acc)';const tx=Math.cos(ang),ty=Math.sin(ang),d=Math.hypot(cx-x,cy-y)||1,nx=(cx-x)/d,ny=(cy-y)/d;
  const A=(x2,y2)=>{const a=Math.atan2(y2-y,x2-x),h=7;return`<path d="M${x} ${y}L${x2} ${y2}M${(x2-h*Math.cos(a-.45)).toFixed(1)} ${(y2-h*Math.sin(a-.45)).toFixed(1)}L${x2} ${y2}L${(x2-h*Math.cos(a+.45)).toFixed(1)} ${(y2-h*Math.sin(a+.45)).toFixed(1)}" style="fill:none;stroke:${c};stroke-width:3;stroke-linecap:round"/>`};
  return A(x+tx*L,y+ty*L)+G.t(x+tx*(L+16),y+ty*(L+16)+5,'u⃗_t',{s:13,b:1,c})+A(x+nx*L,y+ny*L)+G.t(x+nx*(L+16),y+ny*(L+16)+5,'u⃗_n',{s:13,b:1,c})};
G.clip=(path,inner)=>{const id='c'+(uid++);return`<clipPath id="${id}"><path d="${path}"/></clipPath><g clip-path="url(#${id})">${inner}</g>`};
/* bécher : coin haut-gauche (x,y), largeur w, hauteur h, niveau 0..1 */
G.beaker=(x,y,w,h,lev=0,col=G.LIQ,lab='')=>{const p=`M${x} ${y}V${y+h-8}q0 8 8 8h${w-16}q8 0 8-8V${y}`;const ly=y+h-lev*(h-6);
  return G.clip(`M${x} ${y}V${y+h-8}q0 8 8 8h${w-16}q8 0 8-8V${y}z`,`<rect x="${x}" y="${ly}" width="${w}" height="${h}" style="fill:${col}"/>`)+`<path d="${p}" style="${W}"/><path d="M${x-6} ${y}h8" style="${W}"/>`+(lab?G.t(x+w/2,y+h+20,lab,{s:13,c:'var(--mut)'}):'')};
/* fiole jaugée : centre du fond (cx,by), échelle s, niveau : 0..1 remplit le ballon, 1..1.3 monte dans le col (1.2 = trait) */
G.fiole=(cx,by,s=1,lev=0,col=G.LIQ,lab='',stop=false)=>{const r=42*s,nw=8*s,nh=120*s,top=by-2*r-nh;
  const path=`M${cx-nw} ${top}V${by-2*r+6*s}C${cx-nw} ${by-2*r+18*s} ${cx-r} ${by-r*1.25} ${cx-r} ${by-r*.55}Q${cx-r} ${by} ${cx} ${by}Q${cx+r} ${by} ${cx+r} ${by-r*.55}C${cx+r} ${by-r*1.25} ${cx+nw} ${by-2*r+18*s} ${cx+nw} ${by-2*r+6*s}V${top}`;
  const trait=by-2*r-nh*.55;let ly=lev<=1?by-lev*(2*r-4*s):by-2*r-(lev-1)/.2*(nh*.55);
  return G.clip(path+'z',`<rect x="${cx-r}" y="${ly}" width="${2*r}" height="${by-ly+2}" style="fill:${col}"/>`)+`<path d="${path}" style="${W}"/><line x1="${cx-nw-5}" y1="${trait}" x2="${cx+nw+5}" y2="${trait}" style="stroke:var(--ink);stroke-width:2"/>`+
   (stop?`<rect x="${cx-nw-3}" y="${top-14*s}" width="${2*nw+6}" height="${16*s}" rx="3" style="fill:var(--acc)"/>`:'')+(lab?G.t(cx,by+20,lab,{s:13,c:'var(--mut)'}):'')};
G.fioleTrait=(cx,by,s=1)=>by-84*s-120*s*.55;
/* pipette jaugée : pointe en (cx,tip), longueur L, niveau 0..1 (1 = trait) */
G.pipette=(cx,tip,L=220,lev=0,col=G.LIQ,prop=true)=>{const top=tip-L,b0=tip-L*.62,b1=tip-L*.38,tr=top+L*.15,a=5,B=15;
  const path=`M${cx-a} ${top}V${b0}C${cx-a} ${b0+10} ${cx-B} ${b0+14} ${cx-B} ${b0+26}V${b1-26}C${cx-B} ${b1-14} ${cx-a} ${b1-10} ${cx-a} ${b1}V${tip-18}L${cx-1.5} ${tip}h3L${cx+a} ${tip-18}V${b1}C${cx+a} ${b1-10} ${cx+B} ${b1-14} ${cx+B} ${b1-26}V${b0+26}C${cx+B} ${b0+14} ${cx+a} ${b0+10} ${cx+a} ${b0}V${top}`;
  const ly=tip-lev*(tip-tr);const c2=col.replace(/[\d.]+\)$/,'0.75)');
  return G.clip(path+'z',`<rect x="${cx-16}" y="${ly}" width="32" height="${tip-ly+2}" style="fill:${c2}"/>`)+`<path d="${path}" style="${W};stroke-width:1.8"/><line x1="${cx-11}" y1="${tr}" x2="${cx+11}" y2="${tr}" style="stroke:var(--ink);stroke-width:2.2"/>`+
   (prop?`<ellipse cx="${cx}" cy="${top-18}" rx="15" ry="20" style="fill:var(--acc);opacity:.9"/><rect x="${cx-6}" y="${top-4}" width="12" height="10" style="fill:var(--acc)"/>`:'')};
G.pipTrait=(tip,L=220)=>tip-L+L*.15;
/* flacon : centre du fond, inclinaison en degrés */
G.bottle=(cx,by,lab,col=G.LIQ,tilt=0,lev=.7)=>`<g transform="rotate(${tilt} ${cx} ${by-60})">`+G.clip(`M${cx-34} ${by-90}h68v84q0 6-6 6h-56q-6 0-6-6z`,`<rect x="${cx-40}" y="${by-90+(1-lev)*90}" width="80" height="100" style="fill:${col}"/>`)+
  `<path d="M${cx-34} ${by-90}q0-14 14-20v-16h40v16q14 6 14 20v84q0 6-6 6h-56q-6 0-6-6z" style="${W}"/><rect x="${cx-24}" y="${by-62}" width="48" height="30" rx="3" style="fill:var(--card);stroke:var(--line)"/>${G.t(cx,by-42,lab,{s:11,b:1})}</g>`;
G.pissette=(cx,by,ang=0)=>`<g transform="rotate(${ang} ${cx} ${by-50})"><path d="M${cx-26} ${by-80}h52l6 74q0 6-6 6h-52q-6 0-6-6z" style="${W};fill:${G.WATER}"/><path d="M${cx-6} ${by-80}v-12h12v12M${cx} ${by-92}q0-22 34-30l10-2" style="${W};stroke-width:2"/>${G.t(cx,by-36,'eau',{s:11,c:'var(--mut)'})}</g>`;
G.meter=(x,y,w,h,txt,name)=>`<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="12" style="fill:var(--soft);stroke:var(--ink);stroke-width:2"/><rect x="${x+10}" y="${y+10}" width="${w-20}" height="${h-38}" rx="6" style="fill:var(--card);stroke:var(--ink);stroke-width:1.5"/>${G.t(x+w-18,y+10+(h-38)/2+9,txt,{a:'end',s:26,b:1})}${G.t(x+w/2,y+h-10,name,{s:12,c:'var(--mut)'})}`;
G.electrode=(cx,ty,L=150)=>`<rect x="${cx-6}" y="${ty}" width="12" height="${L}" rx="5" style="fill:var(--ink)"/><circle cx="${cx}" cy="${ty+L}" r="8" style="fill:var(--card);stroke:var(--ink);stroke-width:2"/>`;
G.drop=(x,y,col=G.LIQ)=>`<path d="M${x} ${y-7}q6 8 0 12q-6-4 0-12z" style="fill:${col};stroke:var(--ink);stroke-width:1"/>`;
G.arrow=(x1,y1,x2,y2,c='var(--acc)')=>{const a=Math.atan2(y2-y1,x2-x1),h=11;return`<path d="M${x1} ${y1}L${x2} ${y2}" style="stroke:${c};stroke-width:3;fill:none"/><path d="M${x2} ${y2}L${x2-h*Math.cos(a-.45)} ${y2-h*Math.sin(a-.45)}L${x2-h*Math.cos(a+.45)} ${y2-h*Math.sin(a+.45)}z" style="fill:${c}"/>`};
G.bubble=(x,y,w,txt)=>{let fs=14,fr=false;if(window.MK){const n=MK.norm(txt),P=window.FRAC&&txt.indexOf('<')<0?FRAC.parts(n):null;fr=!!P&&JSON.stringify(P).indexOf('"f":')>=0;const tw=P?MK.W(P,14,true):MK.wSeg(n,14,true);if(tw>w-24)fs=Math.max(8,14*(w-24)/tw)}
  const h=fr?Math.round(2.2*fs+14):34,y0=y+17-h/2,by=fr?y+17+fs*.32:y+17+fs*.36;return`<rect x="${x}" y="${y0}" width="${w}" height="${h}" rx="${h/2}" style="fill:var(--acc)"/>${G.t(x+w/2,by,txt,{s:fs,b:1,c:'#fff'})}`};
G.zoom=(cx,cy,r,inner)=>{const id='z'+(uid++);return`<clipPath id="${id}"><circle cx="${cx}" cy="${cy}" r="${r}"/></clipPath><circle cx="${cx}" cy="${cy}" r="${r}" style="fill:var(--card)"/><g clip-path="url(#${id})">${inner}</g><circle cx="${cx}" cy="${cy}" r="${r}" style="fill:none;stroke:var(--acc);stroke-width:4"/>`};
G.ease=p=>p<.5?2*p*p:1-(-2*p+2)**2/2;
G.seg=(p,a,b)=>Math.max(0,Math.min(1,(p-a)/(b-a)));
G.lerp=(a,b,t)=>a+(b-a)*t;
window.G=G;
}
{
const G=window.G,W=G.W,T=G.t;
/* graphique SVG : boîte (x,y,w,h), plages xr/yr, séries [{pts,c,dots,dash,w}], étiquettes */
G.plot=(x,y,w,h,xr,yr,series,xl='',yl='',o={})=>{const X=v=>x+(v-xr[0])/(xr[1]-xr[0])*w,Y=v=>y+h-(v-yr[0])/(yr[1]-yr[0])*h;let s=`<rect x="${x}" y="${y}" width="${w}" height="${h}" style="fill:var(--card);stroke:var(--line)"/>`;
  const tx=o.tx||[],ty=o.ty||[];tx.forEach(v=>{s+=`<line x1="${X(v)}" y1="${y}" x2="${X(v)}" y2="${y+h}" style="stroke:var(--line)"/>`+T(X(v),y+h+16,String(v).replace('.',','),{s:12,c:'var(--mut)'})});
  ty.forEach(v=>{s+=`<line x1="${x}" y1="${Y(v)}" x2="${x+w}" y2="${Y(v)}" style="stroke:var(--line)"/>`+T(x-6,Y(v)+4,String(v).replace('.',','),{s:12,c:'var(--mut)',a:'end'})});
  s+=T(x+w,y+h+34,xl,{a:'end',b:1,s:13})+T(x,y-8,yl,{a:'start',b:1,s:13});
  series.forEach(se=>{const c=se.c||'var(--acc)';if(!se.dots&&se.pts.length>1)s+=`<path d="M${se.pts.map(p=>X(p[0]).toFixed(1)+' '+Y(p[1]).toFixed(1)).join('L')}" style="fill:none;stroke:${c};stroke-width:${se.w||3};${se.dash?'stroke-dasharray:7 5':''}"/>`;
    if(se.dots)se.pts.forEach(p=>{s+=`<circle cx="${X(p[0])}" cy="${Y(p[1])}" r="6" style="fill:${c}"/>`});if(se.label&&se.pts.length){const p=se.pts[se.pts.length-1];s+=T(X(p[0])-4,Y(p[1])-10,se.label,{a:'end',s:13,b:1,c})}});
  return{svg:s,X,Y}};
G.spectro=(x,y,disp,lam,cuveCol)=>`<rect x="${x}" y="${y}" width="250" height="130" rx="14" style="fill:var(--soft);stroke:var(--ink);stroke-width:2"/><rect x="${x+14}" y="${y+14}" width="130" height="58" rx="6" style="fill:var(--card);stroke:var(--ink);stroke-width:1.5"/>`+T(x+136,y+50,disp,{a:'end',s:24,b:1})+T(x+136,y+66,lam,{a:'end',s:12,c:'var(--mut)'})+
  `<rect x="${x+170}" y="${y+18}" width="60" height="96" rx="6" style="fill:var(--card);stroke:var(--ink);stroke-width:1.5"/><rect x="${x+188}" y="${y+34}" width="24" height="62" style="fill:var(--card);stroke:var(--ink);stroke-width:1.5"/><rect x="${x+190}" y="${y+48}" width="20" height="46" style="fill:${cuveCol||'transparent'}"/>`+T(x+70,y+112,'spectrophotomètre',{s:12,c:'var(--mut)'});
G.tube=(cx,by,lev,col,lab)=>`<path d="M${cx-11} ${by-110}v96q0 13 11 13t11-13v-96" style="${W};stroke-width:2"/>`+G.clip(`M${cx-11} ${by-110}v96q0 13 11 13t11-13v-96z`,`<rect x="${cx-12}" y="${by-lev*100}" width="24" height="120" style="fill:${col}"/>`)+(lab?T(cx,by+20,lab,{s:12,b:1}):'');
G.burette=(cx,ty,lev,col=G.LIQ,L=230)=>{const by=ty+L;let s=`<rect x="${cx-9}" y="${ty}" width="18" height="${L}" rx="3" style="fill:var(--card);stroke:var(--ink);stroke-width:2"/>`;const ly=ty+8+(1-lev)*(L-16);s+=`<rect x="${cx-7}" y="${ly}" width="14" height="${by-ly-2}" style="fill:${col}"/>`;
  for(let i=0;i<=25;i++){const yy=ty+8+i*(L-16)/25;s+=`<line x1="${cx-9}" y1="${yy}" x2="${cx-(i%5?4:1)}" y2="${yy}" style="stroke:var(--ink);stroke-width:1"/>`}
  s+=`<rect x="${cx-16}" y="${by+2}" width="32" height="7" rx="3" style="fill:var(--ink)"/><path d="M${cx-3} ${by}v22l3 8l3-8v-22" style="${W};stroke-width:1.6"/>`;return s};
G.stand=(x,top,arm)=>`<rect x="${x-40}" y="378" width="120" height="8" rx="3" style="fill:var(--ink)"/><line x1="${x}" y1="378" x2="${x}" y2="${top}" style="stroke:var(--ink);stroke-width:5"/><line x1="${x}" y1="${top+40}" x2="${arm}" y2="${top+40}" style="stroke:var(--ink);stroke-width:3"/>`;
G.stirrer=(x,y,w=150)=>`<rect x="${x}" y="${y}" width="${w}" height="20" rx="5" style="fill:var(--soft);stroke:var(--ink);stroke-width:2"/><circle cx="${x+w-16}" cy="${y+10}" r="4" style="fill:var(--acc)"/>`;
G.ions=(x,y,w,h,n,t,seed=1)=>{let s='';for(let i=0;i<n;i++){const a=(i*137.5+seed*31)%360,r=((i*97+seed*13)%100)/100;const px=x+((i*53+seed*17)%w),py=y+((i*71+t*40*(i%2?1:-1)+h*4)%h+h)%h;
  s+=`<circle cx="${px.toFixed(1)}" cy="${(y+((py-y)%h)).toFixed(1)}" r="9" style="fill:${i%2?'var(--mouvement)':'var(--matiere)'}"/>`+T(px,y+((py-y)%h)+4,i%2?'−':'+',{s:13,b:1,c:'#fff'})}return s};
}
