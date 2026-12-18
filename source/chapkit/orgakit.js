/* ORGA : molécules organiques simples, nom (règles IUPAC du lycée) et formule topologique (SVG).
   Molécule : {n, br:[{at,len,el}], g:{t,at}|null, flip, es:{n1,n2}|null}
   g.t : 'OH' alcool, 'CO' cétone, 'CHO' aldéhyde, 'COOH' acide, 'NH2' amine, 'CONH2' amide, 'X' halogène (via br el) */
window.ORGA=(()=>{
const ST=['méth','éth','prop','but','pent','hex','hept','oct'];
const AL=['méthyle','éthyle','propyle','butyle','pentyle'];
const FAM={OH:'alcool',CO:'cétone',CHO:'aldéhyde',COOH:'acide carboxylique',NH2:'amine',CONH2:'amide',ES:'ester',X:'halogénoalcane',H:'alcane'};
const PICKR=a=>a[Math.floor(Math.random()*a.length)];
const cmp=(a,b)=>{for(let i=0;i<Math.max(a.length,b.length);i++){if((a[i]||99)!==(b[i]||99))return(a[i]||99)-(b[i]||99)}return 0};
const MULT=['','','di','tri','tétra'];
function pref(b){return b.el?(b.el==='Cl'?'chloro':'bromo'):(b.len===1?'méthyl':'éthyl')}
/* nom ; dir forcé (1 ou −1) pour fabriquer des erreurs de numérotation */
function name(m,force){if(m.es){const a=ST[m.es.n1-1]+'anoate',b=AL[m.es.n2-1];return a+(b[0]==='é'?' d’':' de ')+b}
  const n=m.n,loc=(k,d)=>d>0?k:n+1-k;const dirs=[1,-1].map(d=>{const g=m.g&&m.g.t!=='X'?[loc(m.g.at,d)]:[];const p=m.br.map(b=>loc(b.at,d)).sort((x,y)=>x-y);return{d,g,p}});
  let D;if(force)D=dirs.find(x=>x.d===force);else{dirs.sort((x,y)=>cmp(x.g,y.g)||cmp(x.p,y.p)||cmp(alphaLoc(m,x.d),alphaLoc(m,y.d)));D=dirs[0]}
  const groups={};m.br.forEach(b=>{const k=pref(b);(groups[k]=groups[k]||[]).push(loc(b.at,D.d))});
  const P=Object.keys(groups).sort((x,y)=>x.localeCompare(y,'fr')).map(k=>groups[k].sort((x,y)=>x-y).join(',')+'-'+MULT[groups[k].length]+k).join('-');
  const st=ST[n-1],t=m.g?m.g.t:'H',gl=m.g?loc(m.g.at,D.d):0;let core;
  if(t==='H'||t==='X')core=st+'ane';
  else if(t==='OH')core=n<=2&&!m.br.length?st+'anol':st+'an-'+gl+'-ol';
  else if(t==='NH2')core=n<=2&&!m.br.length?st+'anamine':st+'an-'+gl+'-amine';
  else if(t==='CO')core=n===3&&!m.br.length?'propanone':st+'an-'+gl+'-one';
  else if(t==='CHO')core=st+'anal';
  else if(t==='CONH2')core=st+'anamide';
  else if(t==='COOH')core=st+'anoïque';
  const full=(P?P+(/^[aeiouyé]/.test(core)?'':''):'')+core;return t==='COOH'?'acide '+full:full}
function alphaLoc(m,d){const n=m.n;return m.br.map(b=>[pref(b),d>0?b.at:n+1-b.at]).sort((x,y)=>x[0].localeCompare(y[0],'fr')).map(x=>x[1])}
/* générateur : options {fam:[...], maxBr} */
function gen(o={}){const fams=o.fam||['H','OH','CO','CHO','COOH','NH2','X','ES','CONH2'];const t=PICKR(fams);
  if(t==='ES')return{es:{n1:PICKR([1,2,2,3,4]),n2:PICKR([1,2,3,4])},flip:Math.random()<.5,br:[]};
  let n,g=null;const br=[];
  if(t==='CHO'||t==='COOH'||t==='CONH2'){n=PICKR([2,3,4,5,5,6]);g={t,at:1}}
  else if(t==='CO'){n=PICKR([3,4,5,5,6]);g={t,at:2+Math.floor(Math.random()*(n-2))}}
  else if(t==='OH'||t==='NH2'){n=PICKR([3,4,4,5,5,6]);g={t,at:1+Math.floor(Math.random()*(n<4?2:3))}}
  else{n=PICKR([4,5,5,6,6])}
  if(t==='X'){br.push({at:1+Math.floor(Math.random()*n),len:0,el:PICKR(['Cl','Br'])});g={t:'X',at:br[0].at}}
  const maxB=o.maxBr===undefined?2:o.maxBr;const nb=t==='H'?1+Math.floor(Math.random()*maxB):Math.floor(Math.random()*(maxB+1));
  for(let i=0;i<nb;i++){const eth=n>=5&&Math.random()<.25;const lo=eth?3:2,hi=eth?n-2:n-1;if(hi<lo)continue;const at=lo+Math.floor(Math.random()*(hi-lo+1));
    if(g&&g.at===at&&g.t!=='OH'&&g.t!=='NH2'&&g.t!=='X')continue;if(g&&(g.t==='CHO'||g.t==='COOH'||g.t==='CONH2')&&at===1)continue;if(br.filter(b=>b.at===at).length>=2)continue;
    if(g&&g.t==='CO'&&at===g.at)continue;
    const used=(at===1||at===n?1:2)+br.filter(b=>b.at===at).length+(g&&g.at===at&&g.t!=='X'?(g.t==='CO'?2:1):0);if(used+1>4)continue;
    br.push({at,len:eth?2:1})}
  if(t==='H'&&!br.length)br.push({at:2,len:1});
  /* la chaîne principale doit rester la plus longue : éthyl seulement si chaque côté a ≥ 2 C */
  const m={n,br,g,flip:Math.random()<.5};return m}
/* dessin topologique */
function draw(m,x0,y0,o={}){const dx=o.dx||46,dy=o.dy||22,sc=o.s||1,col=o.c||'var(--ink)',hc=o.hc||'var(--matiere)',fs=Math.max(15,16*sc);let s='';
  const L=(a,b,c=col,w=3)=>`<line x1="${a[0].toFixed(1)}" y1="${a[1].toFixed(1)}" x2="${b[0].toFixed(1)}" y2="${b[1].toFixed(1)}" style="stroke:${c};stroke-width:${w*sc};stroke-linecap:round"/>`;
  const lab=(p,t)=>`<text x="${p[0].toFixed(1)}" y="${(p[1]+fs*.36).toFixed(1)}" text-anchor="middle" style="font:bold ${fs}px Arial;fill:${hc}">${t}</text>`;
  const dbl=(a,b,c)=>{const ddx=b[0]-a[0],ddy=b[1]-a[1],l=Math.hypot(ddx,ddy),nx=-ddy/l*3.2*sc,ny=ddx/l*3.2*sc;return L([a[0]+nx,a[1]+ny],[b[0]+nx,b[1]+ny],c)+L([a[0]-nx,a[1]-ny],[b[0]-nx,b[1]-ny],c)};
  const shorten=(a,b,r)=>{const ddx=b[0]-a[0],ddy=b[1]-a[1],l=Math.hypot(ddx,ddy);return[b[0]-ddx/l*r,b[1]-ddy/l*r]};
  if(m.es){const N=m.es.n1+1+m.es.n2;const P=i=>[x0+i*dx*sc,y0+(i%2?-dy:dy)*sc];const idx=[];for(let i=0;i<N;i++)idx.push(m.flip?N-1-i:i);
    /* ordre : chaîne acide (C1 = carbonyle, côté O), O, chaîne alkyle */
    const atoms=[];for(let k=m.es.n1;k>=1;k--)atoms.push('C'+k);atoms.push('O');for(let k=1;k<=m.es.n2;k++)atoms.push('R'+k);
    const pos=atoms.map((a,i)=>P(idx[i]));for(let i=0;i<N-1;i++){let a=pos[i],b=pos[i+1];if(atoms[i]==='O')a=shorten(b,a,fs*.7);if(atoms[i+1]==='O')b=shorten(a,b,fs*.7);s+=L(a,b)}
    const io=atoms.indexOf('O');s+=lab(pos[io],'O');const c1=pos[io-1],up=(idx[io-1]%2)?-1:1;const q=[c1[0],c1[1]+up*36*sc];s+=dbl(c1,shorten(c1,q,fs*.8),hc)+lab(q,'O');return s}
  const n=m.n;const P=i=>[x0+i*dx*sc,y0+(i%2?-dy:dy)*sc];const di=k=>m.flip?n-k:k-1;const V=k=>P(di(k));const out=k=>(di(k)%2)?-1:1;
  const tg=m.g&&m.g.t;const nb=n+((tg==='COOH'||tg==='CONH2')?0:0);
  for(let k=1;k<n;k++){let a=V(k),b=V(k+1);s+=L(a,b)}
  if(n===1){s+=`<circle cx="${V(1)[0]}" cy="${V(1)[1]}" r="${3*sc}" style="fill:${col}"/>`}
  m.br.forEach((b,bi)=>{const v=V(b.at),u=out(b.at),same=m.br.filter(c=>c.at===b.at);const side=same.length>1?(same.indexOf(b)?1:-1)*.5:0;
    if(b.el){const q=[v[0]+side*dx*sc,v[1]+u*36*sc];s+=L(v,shorten(v,q,fs*.7),hc)+lab(q,b.el);return}
    const q=[v[0]+side*dx*sc,v[1]+u*34*sc];s+=L(v,q);if(b.len===2){const r=[q[0]+30*sc,q[1]+u*20*sc];s+=L(q,r)}});
  if(m.g&&tg!=='X'){const k=m.g.at,v=V(k),u=out(k);
    if(tg==='OH'||tg==='NH2'){const q=[v[0],v[1]+u*36*sc];s+=L(v,shorten(v,q,fs*.75),hc)+lab(q,tg==='OH'?'OH':'NH₂')}
    if(tg==='CO'||tg==='CHO'||tg==='COOH'||tg==='CONH2'){const q=[v[0],v[1]+u*36*sc];s+=dbl(v,shorten(v,q,fs*.8),hc)+lab(q,'O');
      if(tg==='COOH'||tg==='CONH2'){const nx=m.flip?v[0]+dx*sc*.9:v[0]-dx*sc*.9;const r=[nx,v[1]-u*dy*sc*.0+(-u)*0];const r2=[nx,v[1]+(-u)*dy*sc*.9];s+=L(v,shorten(v,r2,fs*.8),hc)+lab(r2,tg==='COOH'?'OH':'NH₂')}
      if(tg==='CHO'&&o.h){const nx=m.flip?v[0]+dx*sc*.8:v[0]-dx*sc*.8;const r2=[nx,v[1]-u*dy*sc*.9];s+=L(v,shorten(v,r2,fs*.6),col,2)+lab(r2,'H')}}}
  if(o.num){const nm=name(m);const d=numDir(m);for(let k=1;k<=n;k++){const v=V(k),u=out(k);const L2=d>0?k:n+1-k;s+=`<text x="${v[0].toFixed(1)}" y="${(v[1]-u*16*sc+5).toFixed(1)}" text-anchor="middle" style="font:bold ${12*sc}px Arial;fill:var(--acc-ink)">${L2}</text>`}}
  return s}
function numDir(m){if(m.es)return 1;const a=name(m,1),b=name(m,-1);return name(m)===a?1:-1}
function width(m,o={}){const dx=o.dx||46,sc=o.s||1;const N=m.es?m.es.n1+1+m.es.n2:m.n;return(N-1)*dx*sc}
function fam(m){return FAM[m.es?'ES':m.g?m.g.t:'H']}
/* noms erronés plausibles (pour les choix multiples) */
function wrong(m){const ok=name(m),W=new Set();
  if(!m.es){const r=name(m,1),q=name(m,-1);[r,q].forEach(x=>{if(x!==ok)W.add(x)});
    W.add(name({...m,n:m.n+1,br:m.br.filter(b=>b.at!==2||b.len!==1).map(b=>b)})); if(m.br.length)W.add(name({...m,br:m.br.slice(1)}));
    const sw={OH:'CO',CO:'OH',CHO:'CO',COOH:'CHO',NH2:'OH',CONH2:'COOH'};if(m.g&&sw[m.g.t]){let g2={t:sw[m.g.t],at:m.g.at};if(g2.t==='CO'&&(g2.at===1||g2.at===m.n))g2.at=2;if(['CHO','COOH','CONH2'].includes(g2.t))g2.at=1;if(!(g2.t==='CO'&&m.n<3))W.add(name({...m,g:g2}))}}
  else{const e=m.es;W.add(name({es:{n1:e.n2,n2:e.n1}}));W.add(name({es:{n1:e.n1+1,n2:Math.max(1,e.n2-1)}}));W.add(name({es:{n1:Math.max(1,e.n1-1),n2:e.n2+1}}));
    W.add('acide '+ST[e.n1-1]+'anoïque');}
  W.delete(ok);return[...W].filter(x=>x&&!x.includes('undefined'))}
/* variante de structure erronée (pour « du nom à la formule ») */
function wrongMols(m){const L=[];if(m.es){L.push({es:{n1:m.es.n2,n2:m.es.n1},flip:m.flip});L.push({es:{n1:m.es.n1+1,n2:Math.max(1,m.es.n2-1)},flip:!m.flip})}
  else{if(m.g&&m.g.t!=='CHO'&&m.g.t!=='COOH'&&m.g.t!=='CONH2'){const at=m.g.at===2?3:2;if(at<=m.n&&!(m.g.t==='CO'&&at>=m.n))L.push({...m,g:{...m.g,at},flip:!m.flip})}
    if(m.br.length){const b=m.br[0],at=b.at===2?3:2;if(at<m.n)L.push({...m,br:[{...b,at},...m.br.slice(1)]})}
    L.push({...m,n:m.n+1,flip:!m.flip});L.push({...m,n:Math.max(3,m.n-1),br:m.br.filter(b=>b.at<Math.max(3,m.n-1))})}
  const ok=name(m);return L.filter(x=>{try{return name(x)!==ok}catch(e){return false}})}
function box(m,o={}){const dx=(o.dx||46)*(o.s||1);let a=-14,b=width(m,o)+14;const t=m.g&&m.g.t;if(t==='COOH'||t==='CONH2'){if(m.flip)b+=dx*.9+16;else a-=dx*.9+16}if(m.br&&m.br.some(x=>x.len===2))b+=30*(o.s||1);return[a,b]}
/* dessine la molécule centrée sur cx */
function at(m,cx,y,o={}){const[a,b]=box(m,o);return draw(m,cx-(a+b)/2,y,o)}
return{gen,name,draw,at,box,width,fam,wrong,wrongMols,numDir,ST,FAM}})();
