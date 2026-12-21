/* Mécanismes réactionnels animés : atomes, doublets non liants, charges, flèches courbes, passage d'un état au suivant */
const MECA=window.MECA=window.MECA||(()=>{
const cl=x=>Math.max(0,Math.min(1,x)),sg=(p,a,b)=>cl((p-a)/(b-a)),ez=t=>t<.5?2*t*t:1-2*(1-t)*(1-t),lp_=(a,b,k)=>a+(b-a)*k;
const ARC='light-dark(#b0391b,#ff8f70)',INK='var(--ink)';
const rad=l=>{const n=[...String(l).replace(/[₀-₉⁰-⁹⁺⁻′]/g,'')].length;return n<=1?13:5+6*n};
const col=a=>a.c||INK;
const pt=(a,ang,d)=>[a.x+d*Math.cos(ang*Math.PI/180),a.y+d*Math.sin(ang*Math.PI/180)];
const er=(a,ux,uy)=>{const r=rad(a.l);return 1/Math.sqrt((ux/r)**2+(uy/14)**2)};
const f1=v=>v.toFixed(1);
function deco(a,op){if(op<=.01)return'';const r=rad(a.l);let s=`<g style="opacity:${op.toFixed(2)}">`;
  for(const g of a.lp||[]){const[cx,cy]=pt(a,g,r+5),sx=Math.sin(g*Math.PI/180)*7.5,sy=-Math.cos(g*Math.PI/180)*7.5;
    s+=`<line x1="${f1(cx+sx)}" y1="${f1(cy+sy)}" x2="${f1(cx-sx)}" y2="${f1(cy-sy)}" style="stroke:${INK};stroke-width:2.6;stroke-linecap:round"/>`}
  if(a.lac!=null){const[x,y]=pt(a,a.lac,r+8);s+=`<rect x="${f1(x-4)}" y="${f1(y-7.5)}" width="8" height="15" rx="1" transform="rotate(${a.lac+90} ${f1(x)} ${f1(y)})" style="fill:var(--card);stroke:${INK};stroke-width:1.7"/>`}
  if(a.ch){const[x,y]=pt(a,a.chA==null?-40:a.chA,r+9);s+=`<circle cx="${f1(x)}" cy="${f1(y)}" r="9" style="fill:var(--card);stroke:${col(a)};stroke-width:1.6"/><text x="${f1(x)}" y="${f1(y+5)}" style="font-size:15px;font-weight:700;text-anchor:middle;fill:${col(a)}">${a.ch==='-'?'−':a.ch}</text>`}
  if(a.d){const[x,y]=pt(a,a.dA==null?-140:a.dA,r+17);s+=`<text x="${f1(x)}" y="${f1(y+5)}" style="font-size:15px;font-style:italic;font-weight:700;text-anchor:middle;fill:var(--acc-ink)">${a.d}</text>`}
  return s+'</g>'}
function core(a,op){return`<g style="opacity:${op.toFixed(2)}"><ellipse cx="${f1(a.x)}" cy="${f1(a.y)}" rx="${rad(a.l)}" ry="14" style="fill:var(--card)"/><text x="${f1(a.x)}" y="${f1(a.y+7)}" style="font-size:20px;font-weight:700;text-anchor:middle;fill:${col(a)}">${a.l}</text></g>`}
function bond(A,B,o,op){if(op<=.01)return'';const dx=B.x-A.x,dy=B.y-A.y,L=Math.hypot(dx,dy)||1,ux=dx/L,uy=dy/L,ra=er(A,ux,uy)+3,rb=er(B,ux,uy)+3;if(L<=ra+rb)return'';
  const x1=A.x+ux*ra,y1=A.y+uy*ra,x2=B.x-ux*rb,y2=B.y-uy*rb,nx=-uy,ny=ux,st=`stroke:${INK};stroke-width:2.4;stroke-linecap:round`;let s='';
  if(o===2||o===3){const off=o===2?[-3.6,3.6]:[-5,0,5];for(const e of off)s+=`<line x1="${f1(x1+nx*e)}" y1="${f1(y1+ny*e)}" x2="${f1(x2+nx*e)}" y2="${f1(y2+ny*e)}" style="${st}"/>`}
  else if(o==='w')s+=`<path d="M${f1(x1)} ${f1(y1)}L${f1(x2+nx*5)} ${f1(y2+ny*5)}L${f1(x2-nx*5)} ${f1(y2-ny*5)}z" style="fill:${INK}"/>`;
  else if(o==='d')s+=`<line x1="${f1(x1)}" y1="${f1(y1)}" x2="${f1(x2)}" y2="${f1(y2)}" style="${st};stroke-width:5;stroke-dasharray:2 3.5;stroke-linecap:butt"/>`;
  else s+=`<line x1="${f1(x1)}" y1="${f1(y1)}" x2="${f1(x2)}" y2="${f1(y2)}" style="${st}"/>`;
  return`<g style="opacity:${op.toFixed(2)}">${s}</g>`}
const key=b=>[b[0],b[1]].sort().join('~')+'~'+b[2];
/* état S = {a:{id:{l,x,y,lp,ch,chA,d,dA,c}}, b:[[id,id,ordre]]} */
function draw(S,op=1){let s='';for(const b of S.b)s+=bond(S.a[b[0]],S.a[b[1]],b[2],op);for(const id in S.a)s+=core(S.a[id],op)+deco(S.a[id],op);return s}
function morph(A,B,k){if(k<=0)return draw(A);if(k>=1)return draw(B);const P={};
  for(const id of new Set([...Object.keys(A.a),...Object.keys(B.a)])){const a=A.a[id],b=B.a[id];P[id]=a&&b?{...(k<.5?a:b),x:lp_(a.x,b.x,k),y:lp_(a.y,b.y,k)}:(a||b)}
  let s='';const kb=new Map(B.b.map(b=>[key(b),b])),ka=new Map(A.b.map(b=>[key(b),b]));
  for(const[k2,b]of ka)s+=bond(P[b[0]],P[b[1]],b[2],kb.has(k2)?1:1-k);
  for(const[k2,b]of kb)if(!ka.has(k2))s+=bond(P[b[0]],P[b[1]],b[2],k);
  for(const id in P){const a=A.a[id],b=B.a[id];const op=a&&b?1:a?1-k:k;s+=core(P[id],op);
    if(a)s+=deco({...a,x:P[id].x,y:P[id].y},(b?cl(1-2*k):1-k));if(b)s+=deco({...b,x:P[id].x,y:P[id].y},(a?cl(2*k-1):k))}
  return s}
function ends(S,ar){const F=ar.f,Tt=ar.t;let p0,p3;
  if(F.lp){const a=S.a[F.lp];p0=pt(a,F.a,rad(a.l)+6)}else{const a=S.a[F.b[0]],b=S.a[F.b[1]];p0=[(a.x+b.x)/2,(a.y+b.y)/2]}
  if(Tt.at){const a=S.a[Tt.at],dx=p0[0]-a.x,dy=p0[1]-a.y,L=Math.hypot(dx,dy)||1;const r=er(a,dx/L,dy/L)+5;p3=[a.x+dx/L*r,a.y+dy/L*r]}
  else{const a=S.a[Tt.b[0]],b=S.a[Tt.b[1]];p3=[(a.x+b.x)/2,(a.y+b.y)/2]}return[p0,p3]}
function arrow(S,ar,q,op=1){if(q<=0||op<=.01)return'';const[p0,p3]=ends(S,ar),dx=p3[0]-p0[0],dy=p3[1]-p0[1],L=Math.hypot(dx,dy)||1,nx=-dy/L,ny=dx/L,c=ar.c==null?35:ar.c;
  const p1=[p0[0]+dx*.2+nx*c,p0[1]+dy*.2+ny*c],p2=[p0[0]+dx*.8+nx*c,p0[1]+dy*.8+ny*c];
  let s=`<g style="opacity:${op.toFixed(2)}"><path d="M${f1(p0[0])} ${f1(p0[1])}C${f1(p1[0])} ${f1(p1[1])} ${f1(p2[0])} ${f1(p2[1])} ${f1(p3[0])} ${f1(p3[1])}" pathLength="1" style="fill:none;stroke:${ARC};stroke-width:2.8;stroke-linecap:round;stroke-dasharray:${q.toFixed(3)} 2"/>`;
  if(q>.97){let ux=p3[0]-p2[0],uy=p3[1]-p2[1];const l=Math.hypot(ux,uy)||1;ux/=l;uy/=l;const bx=p3[0]-ux*12,by=p3[1]-uy*12;
    s+=`<path d="M${f1(p3[0])} ${f1(p3[1])}L${f1(bx-uy*6)} ${f1(by+ux*6)}L${f1(bx+uy*6)} ${f1(by-ux*6)}z" style="fill:${ARC}"/>`}
  return s+'</g>'}
const title=(t,sub)=>(t?`<text x="300" y="34" style="font-size:18px;font-weight:700;text-anchor:middle;fill:${INK}">${t}</text>`:'')+(sub?`<text x="300" y="58" style="font-size:15px;text-anchor:middle;fill:var(--mut)">${sub}</text>`:'');
function tag(t,op,y=398,c='var(--acc)'){if(op<=.01||!t)return'';const w=Math.min(560,12+t.length*8.2);return`<g style="opacity:${op.toFixed(2)}"><rect x="${300-w/2}" y="${y-22}" width="${w}" height="32" rx="16" style="fill:var(--card);stroke:${c};stroke-width:2"/><text x="300" y="${y}" style="font-size:15px;font-weight:700;text-anchor:middle;fill:${INK}">${t}</text></g>`}
function note(n,op){if(op<=.01)return'';return`<text x="${n.x}" y="${n.y}" style="font-size:${n.s||14}px;font-weight:${n.b?700:400};text-anchor:${n.a||'middle'};fill:${n.c||'var(--mut)'};opacity:${op.toFixed(2)}">${n.t}</text>`}
/* une étape : flèches qui se tracent sur A, puis A devient B */
function scene(o,p){let s=title(o.title,o.sub);const N=(o.arrows||[]).length,k=ez(sg(p,.58,.88)),fade=1-sg(p,.5,.58);
  s+=k>0?morph(o.A,o.B,k):draw(o.A);
  if(fade>0)(o.arrows||[]).forEach((ar,i)=>{const a0=.06+i*(.36/Math.max(1,N));s+=arrow(o.A,ar,sg(p,a0,a0+.18),fade)});
  for(const n of o.notes||[])s+=note(n,n.after?sg(p,.88,.95):n.from!=null?sg(p,n.from,n.from+.08):1);
  if(o.tag)s+=tag(o.tag,sg(p,.88,.95),398,o.tagC);return s}
/* plusieurs étapes à la suite dans une seule diapo */
function play(list,p,o={}){const n=list.length,i=Math.min(n-1,Math.floor(p*n)),q=p*n-i;const st=list[i];
  return scene({...st,title:(o.prefix||'')+st.title,tag:st.tag},Math.min(1,q*1.05))}
/* chaîne d'actes élémentaires : cases en serpentin */
function chain(o,p){let s=title(o.title,o.sub);const pos=[[82,145],[300,145],[518,145],[518,295],[300,295],[82,295]],W=140,H=70;const it=o.items;
  const ap=i=>o.static?1:sg(p,i*.12,i*.12+.09);
  for(let i=0;i<it.length-1;i++){const op=ap(i+1);if(op<=0)continue;const[a,b]=[pos[i],pos[i+1]];let x1,y1,x2,y2;
    if(a[1]===b[1]){const d=b[0]>a[0]?1:-1;x1=a[0]+d*W/2+4;x2=b[0]-d*W/2-6;y1=y2=a[1]}else{x1=x2=a[0];y1=a[1]+H/2+4;y2=b[1]-H/2-6}
    const st=o.steps&&o.steps[i]||{};const mx=(x1+x2)/2,my=(y1+y2)/2,hl=st.hl;
    s+=`<g style="opacity:${op.toFixed(2)}"><line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" style="stroke:${hl?ARC:INK};stroke-width:2.4"/>`;
    const ux=Math.sign(x2-x1),uy=Math.sign(y2-y1);s+=`<path d="M${x2+ux*6} ${y2+uy*6}l${-ux*10-uy*6} ${-uy*10+ux*6}l${uy*12} ${-ux*12}z" style="fill:${hl?ARC:INK}"/>`;
    if(a[1]===b[1])s+=`<circle cx="${mx}" cy="${my-22}" r="11" style="fill:var(--acc)"/><text x="${mx}" y="${my-17}" style="font-size:13px;font-weight:700;text-anchor:middle;fill:#fff">${i+1}</text>`+(st.t?`<text x="${mx}" y="${my+24}" style="font-size:13px;font-weight:700;text-anchor:middle;fill:${st.c||'var(--mut)'}">${st.t}</text>`:'');
    else s+=`<circle cx="${mx+20}" cy="${my}" r="11" style="fill:var(--acc)"/><text x="${mx+20}" y="${my+5}" style="font-size:13px;font-weight:700;text-anchor:middle;fill:#fff">${i+1}</text>`+(st.t?`<text x="${mx-12}" y="${my+5}" style="font-size:13px;font-weight:700;text-anchor:end;fill:${st.c||'var(--mut)'}">${st.t}</text>`:'');
    s+='</g>'}
  it.forEach((t,i)=>{const op=ap(i);if(op<=0)return;const[x,y]=pos[i],inter=o.inter&&o.inter.includes(i),hi=o.hi&&o.hi.includes(i);
    s+=`<g style="opacity:${op.toFixed(2)}"><rect x="${x-W/2}" y="${y-H/2}" width="${W}" height="${H}" rx="12" style="fill:${hi?'var(--acc-soft)':'var(--card)'};stroke:${inter?'var(--acc)':'var(--line)'};stroke-width:${inter?2.2:1.6};${inter?'stroke-dasharray:7 4':''}"/>`;
    const L=t.split('\n');L.forEach((l,j)=>s+=`<text x="${x}" y="${y+5+(j-(L.length-1)/2)*19}" style="font-size:14.5px;font-weight:${j?400:700};text-anchor:middle;fill:${INK}">${l}</text>`);s+='</g>'});
  if(o.foot)s+=tag(o.foot,o.static?1:sg(p,.8,.9),398,o.footC);return s}
const S=(a,b)=>({a,b});
return{draw,morph,arrow,scene,play,chain,tag,note,title,S,sg,ez}})();

/* ===== Estérification (catalyse acide), selon le schéma du cours : notation de Lewis, lacunes, forme carbocation ===== */
const ESTER=window.ESTER||(()=>{const OA='var(--mouvement)';
const up=(base,ch)=>{const a={};for(const k in base)a[k]={...base[k]};for(const k in ch){if(ch[k]===null){delete a[k];continue}a[k]={...(a[k]||{}),...ch[k]}}return a};
const A0={R:{l:'R',x:110,y:230},C:{l:'C',x:190,y:230},O1:{l:'O',x:235,y:160,lp:[-90,0]},O2:{l:'O',x:235,y:300,lp:[90,180]},H2:{l:'H',x:295,y:320},
  Hp:{l:'H',x:335,y:140,ch:'+',chA:-60,lac:180}};
const S0=MECA.S(A0,[['R','C',1],['C','O1',2],['C','O2',1],['O2','H2',1]]);
const A1=up(A0,{Hp:{x:290,y:126,ch:null,lac:null},O1:{ch:'+',chA:-160,lp:[-90]}});
const S1=MECA.S(A1,[['R','C',1],['C','O1',2],['C','O2',1],['O2','H2',1],['O1','Hp',1]]);
const A1m=up(A1,{O1:{ch:null,lp:[-90,0]},C:{ch:'+',chA:-115,lac:90}});
const S1m=MECA.S(A1m,[['R','C',1],['C','O1',1],['C','O2',1],['O2','H2',1],['O1','Hp',1]]);
const A1a=up(A1m,{H3:{l:'H',x:380,y:250},O3:{l:'O',x:440,y:250,lp:[-90,90],c:OA},Rp:{l:'R′',x:505,y:250}});
const S1a=MECA.S(A1a,[...S1m.b,['H3','O3',1],['O3','Rp',1]]);
const A2=up(A1a,{C:{ch:null,lac:null},O1:{x:190,y:150,lp:[-90,0]},Hp:{x:128,y:150},O2:{x:190,y:310,lp:[0,90]},H2:{x:128,y:310},
  O3:{x:272,y:230,ch:'+',chA:118,lp:[0]},H3:{x:318,y:180},Rp:{x:322,y:282}});
const B2=[['R','C',1],['C','O1',1],['O1','Hp',1],['C','O2',1],['O2','H2',1],['C','O3',1],['O3','H3',1],['O3','Rp',1]];
const S2=MECA.S(A2,B2);
const A3=up(A2,{O1:{ch:'+',chA:180,lp:[0]},Hp:{x:148,y:102},H3:{x:232,y:102},O3:{ch:null,lp:[-90,90]},Rp:{x:345,y:230}});
const S3=MECA.S(A3,[...B2.filter(b=>b[1]!=='H3'),['O1','H3',1]]);
const A4=up(A3,{C:{ch:'+',chA:-115,lac:90},O3:{x:240,y:160,lp:[-90,90]},Rp:{x:308,y:160},O2:{x:240,y:300,lp:[180,90]},H2:{x:318,y:300},
  O1:{x:450,y:150,ch:null,lp:[0,180]},Hp:{x:408,y:104},H3:{x:492,y:104}});
const B4=[['R','C',1],['C','O3',1],['O3','Rp',1],['C','O2',1],['O2','H2',1],['O1','Hp',1],['O1','H3',1]];
const S4=MECA.S(A4,B4);
const A5=up(A4,{C:{ch:null,lac:null},O2:{lp:[0,90]},H2:{x:345,y:345,ch:'+',chA:-60,lac:180}});
const S5=MECA.S(A5,[...B4.filter(b=>!(b[0]==='O2'&&b[1]==='H2')).map(b=>b[0]==='C'&&b[1]==='O2'?['C','O2',2]:b)]);
const steps=[
 {title:'Étape 1 · protonation',sub:'un doublet non liant de O se lie à H⁺',A:S0,B:S1,arrows:[{f:{lp:'O1',a:0},t:{at:'Hp'},c:-30}],tag:'l’acide est protoné'},
 {title:'Étape 1 bis · forme carbocation',sub:'écriture mésomère de la même entité',A:S1,B:S1m,arrows:[{f:{b:['C','O1']},t:{at:'O1'},c:-20}],tag:'le carbone porte une lacune : site accepteur'},
 {title:'Étape 2 · addition de l’alcool',sub:'le doublet de O (alcool) comble la lacune du carbone',A:S1a,B:S2,arrows:[{f:{lp:'O3',a:90},t:{at:'C'},c:-60}],tag:'intermédiaire réactionnel tétraédrique'},
 {title:'Étape 3 · prototropie',sub:'un ion H⁺ passe d’un oxygène à l’autre',A:S2,B:S3,arrows:[{f:{lp:'O1',a:0},t:{at:'H3'},c:-40},{f:{b:['O3','H3']},t:{at:'O3'},c:18}],tag:'un bon groupe partant se forme : H₂O'},
 {title:'Étape 4 · départ d’une molécule d’eau',sub:'le doublet de la liaison C−O part avec l’oxygène',A:S3,B:S4,arrows:[{f:{b:['C','O1']},t:{at:'O1'},c:-26}],tag:'carbocation + eau'},
 {title:'Étape 5 · déprotonation',sub:'C=O se reforme, H⁺ est libéré : le catalyseur est régénéré',A:S4,B:S5,arrows:[{f:{lp:'O2',a:180},t:{at:'C'},c:-30},{f:{b:['O2','H2']},t:{at:'O2'},c:24}],tag:'ester + H⁺ (régénéré)'}];
const chainO={title:'Le mécanisme de l’estérification',sub:'5 actes élémentaires',items:['acide\ncarboxylique','acide protoné\n(carbocation)','intermédiaire\ntétraédrique','après\nprototropie','carbocation\n+ eau','ester\n+ eau'],
  steps:[{t:'+ H⁺'},{t:'+ R′−OH'},{t:'prototropie'},{t:'− H₂O'},{t:'− H⁺'}],inter:[1,2,3,4]};
return{S0,S1,S1m,S1a,S2,S3,S4,S5,steps,chain:chainO}})();
window.ESTER=ESTER;

/* ===== Substitutions : une étape (SN2) et deux étapes avec carbocation (SN1) ===== */
const SUBST=window.SUBST||(()=>{const HC='var(--mouvement)';
const T0=MECA.S({Hx:{l:'H',x:92,y:215},O:{l:'O',x:150,y:215,ch:'-',chA:-135,lp:[-90,0,90]},C:{l:'C',x:300,y:215,d:'δ+',dA:-60},Cl:{l:'Cl',x:382,y:215,d:'δ−',dA:-45,lp:[-90,0,90]},
  Ha:{l:'H',x:282,y:150},Hb:{l:'H',x:250,y:268},Hc:{l:'H',x:296,y:286}},[['C','Cl',1],['C','Ha',1],['C','Hb','w'],['C','Hc','d'],['Hx','O',1]]);
const T1=MECA.S({Hx:{l:'H',x:172,y:215},O:{l:'O',x:230,y:215,lp:[-90,90]},C:{l:'C',x:300,y:215},Cl:{l:'Cl',x:470,y:215,ch:'-',chA:-45,lp:[-90,0,90,180]},
  Ha:{l:'H',x:318,y:150},Hb:{l:'H',x:350,y:268},Hc:{l:'H',x:304,y:286}},[['O','C',1],['C','Ha',1],['C','Hb','w'],['C','Hc','d'],['Hx','O',1]]);
const sn2={title:'Une substitution en une seule étape',sub:'HO⁻ + CH₃−Cl → CH₃−OH + Cl⁻',A:T0,B:T1,arrows:[{f:{lp:'O',a:0},t:{at:'C'},c:-38},{f:{b:['C','Cl']},t:{at:'Cl'},c:-30}],tag:'les deux flèches : un seul acte élémentaire'};
const U0=MECA.S({C:{l:'C',x:270,y:215,d:'δ+',dA:-30},Cl:{l:'Cl',x:356,y:215,d:'δ−',dA:-45,lp:[-90,0,90]},M1:{l:'CH₃',x:248,y:145},M2:{l:'CH₃',x:196,y:256},M3:{l:'CH₃',x:282,y:292}},
  [['C','Cl',1],['C','M1',1],['C','M2','w'],['C','M3','d']]);
const U1=MECA.S({C:{l:'C',x:262,y:215,ch:'+',chA:-30,lac:90},Cl:{l:'Cl',x:458,y:170,ch:'-',chA:-45,lp:[-90,0,90,180]},M1:{l:'CH₃',x:262,y:138},M2:{l:'CH₃',x:194,y:258},M3:{l:'CH₃',x:330,y:258}},
  [['C','M1',1],['C','M2',1],['C','M3',1]]);
const U1b=MECA.S({...U1.a,Hx:{l:'H',x:62,y:200},O:{l:'O',x:120,y:200,ch:'-',chA:-135,lp:[-90,0,90]}},[...U1.b,['Hx','O',1]]);
const U2=MECA.S({C:{l:'C',x:262,y:215},Cl:{l:'Cl',x:490,y:140,ch:'-',chA:-45,lp:[-90,0,90,180]},Hx:{l:'H',x:132,y:205},O:{l:'O',x:190,y:205,lp:[-90,90]},
  M1:{l:'CH₃',x:285,y:146},M2:{l:'CH₃',x:330,y:256},M3:{l:'CH₃',x:258,y:292}},[['O','C',1],['C','M1',1],['C','M2','w'],['C','M3','d'],['Hx','O',1]]);
const sn1a={title:'Deux étapes · 1 : la liaison C−Cl se rompt',sub:'(CH₃)₃C−Cl → (CH₃)₃C⁺ + Cl⁻',A:U0,B:U1,arrows:[{f:{b:['C','Cl']},t:{at:'Cl'},c:-32}],tag:'intermédiaire réactionnel : un carbocation plan'};
const sn1b={title:'Deux étapes · 2 : HO⁻ attaque le carbocation',sub:'(CH₃)₃C⁺ + HO⁻ → (CH₃)₃C−OH',A:U1b,B:U2,arrows:[{f:{lp:'O',a:0},t:{at:'C'},c:-36}],tag:'le carbocation, formé puis consommé, n’apparaît pas dans le bilan'};
return{sn2,sn1a,sn1b}})();
window.SUBST=SUBST;

/* ===== Diapos prêtes à l'emploi ===== */
const MECASL=window.MECASL||(()=>{const sc=o=>p=>MECA.scene(o,p),E=ESTER,X=SUBST;
const stepHTML=[
 `<p>L’acide sulfurique est modélisé par H⁺. Un doublet non liant de l’oxygène du groupe C=O (<b>site donneur</b>) se lie à l’ion H⁺, qui porte une lacune (<b>site accepteur</b>).</p><p>L’oxygène porte alors une charge ⊕.</p>`,
 `<p>La charge ⊕ attire le doublet de la double liaison C=O : on peut écrire la même entité sous une autre forme, où le carbone porte la charge ⊕ et une <b>lacune électronique</b>.</p><p>Ce n’est pas un nouvel acte élémentaire, c’est une autre écriture. Elle montre que le carbone est devenu très <b>accepteur</b> : c’est ainsi que H⁺ accélère la réaction.</p>`,
 `<p>Un doublet non liant de l’oxygène de l’alcool R′−OH (site donneur) vient combler la lacune du carbone (site accepteur) : une liaison C−O se forme.</p><p>L’oxygène de l’alcool, en bleu, porte alors la charge ⊕. On obtient un <b>intermédiaire réactionnel</b> tétraédrique.</p>`,
 `<p><b>Prototropie</b> : un ion H⁺ passe de l’oxygène chargé ⊕ à l’oxygène d’un groupe OH.</p><p>Deux flèches : le doublet non liant de cet oxygène capte H⁺, et le doublet de la liaison O−H revient sur l’oxygène de l’alcool, qui perd sa charge.</p><p>Le groupe −OH₂⊕ formé est un bon <b>groupe partant</b>.</p>`,
 `<p>Le doublet de la liaison C−O part avec l’oxygène du groupe −OH₂⊕ : une <b>molécule d’eau</b> est libérée.</p><p>Le carbone retrouve une charge ⊕ et une lacune.</p>`,
 `<p>Un doublet non liant de l’oxygène du groupe OH reforme la double liaison C=O, et le doublet de la liaison O−H revient sur l’oxygène : l’ion <b>H⁺ est libéré</b>.</p><p>On obtient l’ester. H⁺, consommé à l’étape 1, est <b>régénéré</b> : c’est un <b>catalyseur</b>, il n’apparaît pas dans l’équation de la réaction.</p>`];
const esterSteps=E.steps.map((o,i)=>({title:o.title.replace(/^Étape (\d( bis)?) · /,'Étape $1 : ').replace(/^./,c=>c.toUpperCase()),dur:12,html:stepHTML[i],frame:sc(o)}));
const chainFrame=(extra={})=>p=>MECA.chain({...E.chain,...extra},p);
const catFrame=p=>MECA.chain({...E.chain,title:'Le rôle du catalyseur H⁺',sub:'consommé à l’étape 1, régénéré à l’étape 5',steps:E.chain.steps.map((s,i)=>i===0||i===4?{...s,c:'var(--energie)'}:s),hi:[0,5],
  foot:'bilan : R−COOH + R′−OH ⇄ R−COO−R′ + H₂O (H⁺ n’y figure pas)',footC:'var(--energie)'},p);
const siteFrame=p=>{const al=E.S1a.a;const S=MECA.S({...E.S0.a,C:{...E.S0.a.C,d:'δ+',dA:150},O1:{...E.S0.a.O1,d:'δ−',dA:-150},H3:al.H3,O3:al.O3,Rp:al.Rp},[...E.S0.b,['H3','O3',1],['O3','Rp',1]]);
  let s=MECA.title('Sites donneurs et sites accepteurs','acide carboxylique, ion H⁺ et alcool')+MECA.draw(S);
  const k=MECA.sg(p,.15,.3),k2=MECA.sg(p,.45,.6),ring=(x,y,c)=>`<circle cx="${x}" cy="${y}" r="32" style="fill:none;stroke:${c};stroke-width:2.4;stroke-dasharray:6 4"/>`;
  s+=`<g style="opacity:${k}">`+ring(235,160,'var(--mouvement)')+ring(440,250,'var(--mouvement)')+MECA.note({x:445,y:320,t:'donneurs : doublets non liants',c:'var(--mouvement)',b:1},1)+'</g>';
  s+=`<g style="opacity:${k2}">`+ring(190,230,'var(--matiere)')+ring(335,140,'var(--matiere)')+MECA.note({x:170,y:360,t:'accepteurs : C (δ+) et H⁺ (lacune)',c:'var(--matiere)',b:1},1)+'</g>';
  return s+MECA.tag('une flèche courbe va toujours d’un donneur vers un accepteur',MECA.sg(p,.75,.85))};
const allFrame=p=>MECA.play(E.steps,p);
const Q=(title,q,opts,a,why,hints,frame,html)=>({title,kind:'choice',html:html||'',q,opts,a,why,hints,frame});
const stat=(o,p=.45)=>()=>MECA.scene(o,p);
const qEster=[
 Q('Le rôle de H⁺','Quel est le rôle de l’ion H⁺ dans ce mécanisme ?',['C’est un réactif : il est consommé','C’est un catalyseur : consommé à l’étape 1, régénéré à l’étape 5','C’est un produit de la réaction'],1,['Il est bien consommé à l’étape 1… mais regarde l’étape 5.',,'Il est libéré à l’étape 5, mais il avait été consommé à l’étape 1.'],['Compare les étapes 1 et 5.'],catFrame,'<p>Observe où H⁺ apparaît dans la chaîne des actes élémentaires.</p>'),
 Q('Le sens de la flèche','À l’étape 2, la flèche courbe qui forme la liaison C−O part…',['du doublet non liant de l’oxygène de l’alcool vers le carbone','du carbone vers l’oxygène de l’alcool','de l’hydrogène de l’alcool vers le carbone'],0,[,'Une flèche courbe part d’un doublet (site donneur), jamais d’un atome pauvre en électrons.','L’hydrogène n’a pas de doublet non liant.'],['Une flèche part toujours d’un site donneur : un doublet.'],stat(E.steps[2]),'<p>La flèche de l’étape 2 est tracée.</p>'),
 Q('Un intermédiaire ?','Laquelle de ces espèces n’est PAS un intermédiaire réactionnel ?',['L’acide protoné (étape 1)','L’intermédiaire tétraédrique (étape 2)','L’ester (étape 5)'],2,['Il est formé à l’étape 1 puis consommé à l’étape 2 : c’est un intermédiaire.','Il est formé puis consommé : c’est un intermédiaire.'],['Un intermédiaire est formé puis consommé : il n’apparaît pas dans le bilan.'],chainFrame({static:1})),
 Q('D’où vient l’oxygène ?','L’oxygène qui relie les deux chaînes carbonées dans l’ester vient…',['de l’alcool','du groupe OH de l’acide','de l’eau'],0,[,'Le groupe OH de l’acide part avec l’eau à l’étape 4.','L’eau est un produit, elle ne fournit pas d’atome à l’ester.'],['Suis l’oxygène en bleu au fil des étapes.'],()=>MECA.scene(E.steps[5],1),'<p>Dans l’animation, l’oxygène de l’alcool est en bleu.</p>')];
const endE={title:'Bilan',kind:'end',html:'<p>Bravo !</p>',end:`<div class="q"><p class="lab">Tu sais maintenant</p><ul><li>Repérer sites donneurs et accepteurs.</li><li>Tracer et lire une flèche courbe.</li><li>Reconnaître actes élémentaires, intermédiaires et catalyseur.</li><li>Décrire le mécanisme de l’estérification.</li></ul></div>`,frame:chainFrame({static:1})};
/* onglet complet de l'estérification (Terminale spé ch. 12, STL synthèses) */
const esterTab={id:'mecanisme',label:'Mécanisme de l’estérification',type:'slides',kick:'Mécanisme',slides:[
 {title:'Une équation, plusieurs étapes',dur:9,html:`<p>L’équation R−COOH + R′−OH ⇄ R−COO−R′ + H₂O ne dit pas <b>comment</b> les liaisons se font et se défont.</p><p>Le <b>mécanisme réactionnel</b> décrit la suite des <b>actes élémentaires</b> réellement subis par les entités. En catalyse acide, il en compte cinq.</p>`,frame:chainFrame()},
 {title:'Les sites donneurs et accepteurs',dur:9,html:`<p>Un <b>site donneur</b> de doublet est riche en électrons : doublet non liant, liaison multiple, charge −.</p><p>Un <b>site accepteur</b> est pauvre en électrons : atome δ+ (C lié à O, plus électronégatif), charge +.</p>`,frame:siteFrame},
 ...esterSteps,
 {title:'Le mécanisme en entier',dur:24,html:`<p>Revois le mécanisme d’un bout à l’autre, comme dans le schéma du cours. Suis l’oxygène de l’alcool, en bleu : il se retrouve dans l’ester.</p><p>Doublets non liants : une barre ; lacune électronique : un rectangle vide.</p>`,frame:allFrame},
 {title:'Le rôle du catalyseur',dur:9,html:`<p>H⁺ est consommé à l’étape 1 et régénéré à l’étape 5 : il n’apparaît pas dans l’équation.</p><p>Il rend le carbone plus accepteur, donc l’étape 2 plus facile : la réaction est plus <b>rapide</b>, mais l’<b>état final</b> (et donc le rendement) est inchangé.</p>`,frame:catFrame},
 ...qEster,endE]};
/* onglet des notions générales (Terminale spé ch. 5) */
const notionsTab={id:'mecanisme',label:'Mécanisme réactionnel',type:'slides',kick:'Mécanisme',slides:[
 {title:'Équation et mécanisme',dur:9,html:`<p>L’équation de réaction donne le <b>bilan</b>. À l’échelle microscopique, la transformation se fait souvent en plusieurs <b>actes élémentaires</b> : chacun résulte d’un choc efficace entre entités.</p><p>La suite des actes élémentaires est le <b>mécanisme réactionnel</b>. Exemple : l’estérification.</p>`,frame:chainFrame()},
 {title:'Sites donneurs et accepteurs',dur:9,html:`<p>Un <b>site donneur</b> de doublet d’électrons : doublet non liant, liaison multiple, charge −.</p><p>Un <b>site accepteur</b> : atome pauvre en électrons (δ+, lié à un atome plus électronégatif) ou charge +.</p><p>Un acte élémentaire résulte de l’interaction d’un site donneur avec un site accepteur.</p>`,frame:siteFrame},
 {title:'La flèche courbe',dur:12,html:`<p>Une <b>flèche courbe</b> représente le déplacement d’un doublet d’électrons.</p><p>Elle part d’un <b>doublet</b> (non liant ou de liaison) et pointe vers un <b>site accepteur</b> : un atome, ou l’endroit où une liaison se forme.</p><p>Ici, en un seul acte élémentaire, une liaison C−O se forme et la liaison C−Cl se rompt.</p>`,frame:sc(X.sn2)},
 {title:'Un intermédiaire réactionnel',dur:11,html:`<p>Certaines transformations se font en plusieurs étapes. Ici, la liaison C−Cl se rompt d’abord : le doublet part avec le chlore.</p><p>Le <b>carbocation</b> formé est un <b>intermédiaire réactionnel</b> : il est formé lors d’un acte élémentaire, puis consommé lors d’un autre.</p>`,frame:sc(X.sn1a)},
 {title:'L’intermédiaire est consommé',dur:10,html:`<p>Le doublet non liant de HO⁻ (site donneur) attaque le carbone chargé + (site accepteur).</p><p>Bilan : (CH₃)₃C−Cl + HO⁻ → (CH₃)₃C−OH + Cl⁻. L’intermédiaire n’apparaît pas dans l’équation.</p>`,frame:sc(X.sn1b)},
 {title:'Exemple : l’estérification',dur:20,html:`<p>Cinq actes élémentaires, avec quatre intermédiaires réactionnels.</p><p>L’ion H⁺ intervient à la première étape et est libéré à la dernière : c’est un <b>catalyseur</b>. Le détail des étapes est au chapitre 12.</p>`,frame:allFrame},
 {title:'Un catalyseur dans un mécanisme',dur:9,html:`<p>Un <b>catalyseur</b> est consommé lors d’un acte élémentaire et régénéré lors d’un acte ultérieur : il n’apparaît pas dans l’équation de la réaction.</p><p>Il remplace le mécanisme par un autre, plus rapide, sans changer l’état final.</p>`,frame:catFrame},
 Q('Combien d’actes ?','La substitution HO⁻ + CH₃−Cl représentée par deux flèches courbes se fait en…',['un seul acte élémentaire','deux actes élémentaires, un par flèche','deux actes, avec un intermédiaire'],0,[,'Plusieurs flèches peuvent décrire un même acte élémentaire : les doublets se déplacent en même temps.','Aucun intermédiaire n’est formé ici.'],['Une seule étape : la liaison se forme pendant que l’autre se rompt.'],stat(X.sn2,.45),'<p>Les deux flèches de la substitution sont tracées.</p>'),
 Q('Le sens de la flèche','Dans l’attaque de HO⁻ sur le carbone, la flèche part…',['du doublet non liant de l’oxygène vers le carbone','du carbone vers l’oxygène','du chlore vers l’oxygène'],0,[,'Le carbone δ+ est accepteur : la flèche y arrive, elle n’en part pas.','Le chlore n’intervient pas dans cette liaison.'],['La flèche va du donneur vers l’accepteur.'],stat(X.sn2,.3)),
 Q('Intermédiaire ou catalyseur ?','Le carbocation (CH₃)₃C⁺ est…',['un intermédiaire réactionnel : formé puis consommé','un catalyseur : consommé puis régénéré','un réactif'],0,[,'Un catalyseur est d’abord consommé puis régénéré ; le carbocation est d’abord formé puis consommé.','Il n’est pas présent au départ.'],['Est-il présent au début ? à la fin ?'],stat(X.sn1a,1)),
 Q('Le catalyseur','Dans le mécanisme de l’estérification, l’ion H⁺ est…',['un intermédiaire réactionnel','un catalyseur','un produit'],1,['Un intermédiaire est formé puis consommé : H⁺ est consommé puis régénéré.',,'Il est libéré à la fin, mais il avait été consommé au début.'],['Où H⁺ intervient-il, où est-il libéré ?'],catFrame),
 {title:'Bilan',kind:'end',html:'<p>Bravo !</p>',end:`<div class="q"><p class="lab">Tu sais maintenant</p><ul><li>Distinguer équation de réaction et mécanisme.</li><li>Repérer sites donneurs et accepteurs, tracer une flèche courbe.</li><li>Reconnaître un acte élémentaire, un intermédiaire réactionnel, un catalyseur.</li></ul></div>`,frame:chainFrame({static:1})}]};
/* onglet STL SPCL : substitutions (SN2, SN1) + estérification */
const stlTab={id:'mecanim',label:'Mécanismes animés',type:'slides',kick:'Mécanisme',slides:[
 {title:'La flèche courbe',dur:9,html:`<p>Une flèche courbe représente le déplacement d’un doublet d’électrons, d’un <b>site donneur</b> (doublet non liant, liaison, charge −) vers un <b>site accepteur</b> (δ+, charge +).</p>`,frame:siteFrame},
 {title:'SN2 : une seule étape',dur:12,html:`<p>Le nucléophile HO⁻ attaque le carbone du côté opposé au groupe partant Cl : la liaison C−O se forme pendant que la liaison C−Cl se rompt.</p><p>Les trois autres liaisons se retournent comme un parapluie : c’est l’<b>inversion de Walden</b>. Sur un carbone asymétrique, la configuration est inversée.</p>`,frame:sc(X.sn2)},
 {title:'SN1 : étape 1, le carbocation',dur:11,html:`<p>La liaison C−Cl se rompt : le doublet part avec le chlore. Il se forme un <b>carbocation</b>, intermédiaire réactionnel <b>plan</b>.</p><p>Cette étape lente impose la vitesse : v = k [RCl], ordre 1.</p>`,frame:sc(X.sn1a)},
 {title:'SN1 : étape 2, l’attaque',dur:10,html:`<p>Le nucléophile attaque le carbocation plan. Il peut arriver d’un côté ou de l’autre du plan avec la même probabilité.</p><p>Sur un carbone asymétrique, on obtient les deux énantiomères en quantités égales : un <b>mélange racémique</b>.</p>`,frame:sc(X.sn1b)},
 ...esterTab.slides.slice(0,1),...esterSteps,esterTab.slides.find(s=>s.title==='Le rôle du catalyseur'),
 Q('SN1 ou SN2 ?','Une substitution sur un carbone asymétrique donne un seul énantiomère, de configuration inversée. Mécanisme ?',['SN2','SN1'],0,[,'SN1 passe par un carbocation plan et donne un racémique.'],['Inversion de Walden : une seule étape.'],stat(X.sn2,1)),
 Q('Vitesse d’une SN1','Pour une SN1, la vitesse dépend…',['de la seule concentration du dérivé halogéné','des concentrations du dérivé halogéné et du nucléophile','de la seule concentration du nucléophile'],0,[,'C’est le cas d’une SN2 (un seul acte, deux réactifs).','Le nucléophile n’intervient qu’à l’étape rapide.'],['L’étape lente est la rupture de la liaison C−Cl.'],stat(X.sn1a,1)),
 ...qEster.slice(0,2),endE]};
return{esterTab,notionsTab,stlTab,esterSteps,siteFrame,chainFrame,catFrame,allFrame}})();
window.MECASL=MECASL;
