{
/* Écriture d'équations en SVG : ^{...} exposant, _{...} indice, {f:[num,den]} fraction, {t:'..',c:'couleur',box:1} morceau coloré */
const CW=.55;
const tok=s=>{const o=[];String(s).replace(/([\^_])\{([^}]*)\}|[^\^_]+|[\^_]/g,(m,k,v)=>{o.push(k?{k,v}:{v:m});return m});return o};
const est=(s,fs)=>tok(s).reduce((w,x)=>w+[...x.v].length*fs*CW*(x.k?.72:1),0);
const esc=t=>t.replace(/&(?!\w+;)/g,'&amp;').replace(/</g,'&lt;');
function spans(s,fs){let h='',dy=0;for(const t of tok(s)){let d=0;if(t.k==='^')d=-fs*.42;if(t.k==='_')d=fs*.28;const sh=d-dy;dy=d;h+=`<tspan dy="${sh.toFixed(1)}"${t.k?` style="font-size:${(fs*.72).toFixed(1)}px"`:''}>${esc(t.v)}</tspan>`}if(dy)h+=`<tspan dy="${(-dy).toFixed(1)}">\u200b</tspan>`;return h}
const FONT=(fs,b)=>`font:${b?'700 ':''}${fs}px Arial,'Helvetica Neue',Helvetica,sans-serif;white-space:pre`;
let cache={},MS=null;try{document.fonts&&document.fonts.ready.then(()=>{cache={}});document.fonts&&document.fonts.addEventListener&&document.fonts.addEventListener('loadingdone',()=>{cache={}})}catch(e){}
function wS(s,fs,b){const k=fs+'|'+(b?'b':'')+s;if(cache[k]!=null)return cache[k];let w=0;
  try{if(!MS||!MS.isConnected){cache={};const NS='http://www.w3.org/2000/svg',sv=document.createElementNS(NS,'svg');sv.setAttribute('style','position:absolute;left:-9999px;top:0;width:10px;height:10px;visibility:hidden');sv.setAttribute('aria-hidden','true');MS=document.createElementNS(NS,'text');sv.appendChild(MS);document.body.appendChild(sv)}
    MS.setAttribute('style',FONT(fs,b));MS.innerHTML=spans(s,fs);w=MS.getComputedTextLength();if(!(w>0)&&String(s).trim())throw 0}catch(e){w=est(s,fs)}
  return cache[k]=w}
function txt(x,y,s,fs,col,b){return`<text x="${x}" y="${y}" style="${FONT(fs,b)};fill:${col}">${spans(s,fs)}</text>`}
/* nuclides écrits en exposants/indices Unicode : ¹³¹₅₃I */
const SUPD='⁰¹²³⁴⁵⁶⁷⁸⁹',SUBD='₀₁₂₃₄₅₆₇₈₉';
const NUC=/([⁰¹²³⁴⁵⁶⁷⁸⁹]+)([₋₊]?[₀₁₂₃₄₅₆₇₈₉]+)([A-Z][a-z]?|[a-zαβγνp](?![a-z]))/;
const SPLIT=/(.\u20D7|[⁰¹²³⁴⁵⁶⁷⁸⁹]+[₋₊]?[₀₁₂₃₄₅₆₇₈₉]+(?:[A-Z][a-z]?|[a-zαβγνp](?![a-z])))/;
const nucParts=t=>{const m=t.match(NUC);return{A:[...m[1]].map(c=>SUPD.indexOf(c)).join(''),Z:[...m[2]].map(c=>c==='₋'?'−':c==='₊'?'+':SUBD.indexOf(c)).join(''),X:m[3]}};
const isNuc=t=>NUC.test(t)&&t.match(NUC)[0]===t;
function nucSVG(cx,y,t,fs,col,b){const {A,Z,X}=nucParts(t),f2=fs*.62,wn=Math.max(wS(A,f2),wS(Z,f2));
  return{s:txt(cx+wn-wS(A,f2),y-fs*.42,A,f2,col,b)+txt(cx+wn-wS(Z,f2),y+fs*.24,Z,f2,col,b)+txt(cx+wn+fs*.06,y,X,fs,col,b),w:wn+fs*.06+wS(X,fs)}}
/* écriture « à la main » : X_Y → X_{Y} */
const norm=s=>String(s).replace(/([^\s_{(])_([^\s{}(),;:=+−/·]+)/g,'$1_{$2}');
const rich=s=>/_|\^\{|\u20D7/.test(s)||NUC.test(s);
/* morceau de texte pouvant contenir des vecteurs : lettre suivie de U+20D7 */
function seg(x,y,s,fs,col,b){let out='',cx=x;for(const part of String(s).split(SPLIT)){if(!part)continue;
  if(isNuc(part)){const g=nucSVG(cx,y,part,fs,col,b);out+=g.s;cx+=g.w;continue}
  if(part.length===2&&part[1]==='\u20D7'){const L=part[0],w=wS(L,fs,b);out+=txt(cx,y,L,fs,col,b);const ay=y-fs*.86,x1=cx+w*.1,x2=cx+w*.95;out+=`<path d="M${x1.toFixed(1)} ${ay.toFixed(1)}H${x2.toFixed(1)}M${(x2-4).toFixed(1)} ${(ay-3).toFixed(1)}L${x2.toFixed(1)} ${ay.toFixed(1)}L${(x2-4).toFixed(1)} ${(ay+3).toFixed(1)}" style="fill:none;stroke:${col};stroke-width:1.5;stroke-linecap:round"/>`;cx+=w}
  else{out+=txt(cx,y,part,fs,col,b);cx+=wS(part,fs,b)}}return{s:out,w:cx-x}}
const wSeg=(s,fs,b)=>String(s).split(SPLIT).reduce((w,p)=>{if(!p)return w;if(isNuc(p)){const {A,Z,X}=nucParts(p);return w+Math.max(wS(A,fs*.62,b),wS(Z,fs*.62,b))+fs*.06+wS(X,fs,b)}return w+wS(p.length===2&&p[1]==='\u20D7'?p[0]:p,fs,b)},0);
const FP=s=>window.FRAC&&(String(s).indexOf('/')+String(s).indexOf('\\frac')>-2||String(s).indexOf('√(')>=0)?FRAC.parts(s):null;
const hasF=p=>JSON.stringify(p).includes('"f"');
function W(parts,fs,b){return(Array.isArray(parts)?parts:[parts]).reduce((w,p)=>w+(typeof p==='string'?(FP(p)?W(FP(p),fs,b):wSeg(p,fs,b)):p.f?Math.max(W(p.f[0],fs*.85,b),W(p.f[1],fs*.85,b))+fs*.54:p.q?W(p.q,fs,b)+fs*.86:wSeg(p.t,fs,p.b||b)),0)}
function R(x,y,parts,fs=24,col='var(--ink)',b){let s='',cx=x;for(const p of(Array.isArray(parts)?parts:[parts])){
  if(typeof p==='string'){const fp=FP(p);if(fp){s+=R(cx,y,fp,fs,col,b);cx+=W(fp,fs,b);continue}const g=seg(cx,y,p,fs,col,b);s+=g.s;cx+=g.w}
  else if(p.f){cx+=fs*.12;const up=JSON.stringify(p.f[0]).includes('_{')?fs*.16:0;const f2=fs*.85,wn=W(p.f[0],f2,b),wd=W(p.f[1],f2,b),w=Math.max(wn,wd)+fs*.3;const c=p.c||col;
    s+=R(cx+(w-wn)/2,y-fs*.5-up,p.f[0],f2,c,b)+R(cx+(w-wd)/2,y+fs*.75,p.f[1],f2,c,b)+`<line x1="${cx+2}" y1="${y-fs*.32}" x2="${cx+w-2}" y2="${y-fs*.32}" style="stroke:${c};stroke-width:1.8"/>`;cx+=w+fs*.12}
  else if(p.q){const c=p.c||col,fr=hasF(p.q),t=y-(fr?fs*1.62:fs*1.02),bt=y+(fr?fs*1.0:fs*.28),wi=W(p.q,fs,b),x0=cx+fs*.06,xs=x0+fs*.56,h=bt-t;
    s+=`<path d="M${x0.toFixed(1)} ${(bt-h*.42).toFixed(1)}L${(x0+fs*.13).toFixed(1)} ${(bt-h*.5).toFixed(1)}L${(x0+fs*.3).toFixed(1)} ${bt.toFixed(1)}L${xs.toFixed(1)} ${t.toFixed(1)}H${(xs+wi+fs*.18).toFixed(1)}" style="fill:none;stroke:${c};stroke-width:1.8;stroke-linejoin:round;stroke-linecap:round"/>`+R(xs+fs*.1,y,p.q,fs,c,b);cx+=wi+fs*.86}
  else{const w=wSeg(p.t,fs,p.b||b);if(p.box)s+=`<rect x="${cx-4}" y="${y-fs*.95}" width="${w+8}" height="${fs*1.3}" rx="6" style="fill:color-mix(in srgb,${p.c||'var(--acc)'} 18%,transparent);stroke:${p.c||'var(--acc)'};stroke-width:1.5"/>`;s+=seg(cx,y,p.t,fs,p.box?'var(--ink)':(p.c||col),p.box?1:(p.b||b)).s;cx+=w}}
  return s}
/* Dérivation animée : lignes qui apparaissent l'une après l'autre ; L=[{p:parts,n:'note',h:hauteur}] */
const LH=(p,fs)=>{const j=JSON.stringify(typeof p==='string'?(FP(p)||p):p);return j.includes('"q"')&&j.includes('"f"')?fs*3.1:j.includes('"f"')?fs*2.75:fs*2.15};
function deriv(L,p,o={}){const x=o.x||40,y0=o.y||70,n=L.length;let fs=o.fs||24;let s='',y=y0;const k=p*n;
  {const av=o.avoid;for(let it=0;it<3;it++){let yy=y0,worst=1;L.forEach(l=>{const hh=l.h||LH(l.p,fs);
      const lim=av&&yy+fs*.5>av[1]&&yy-fs*1.1<av[3]?av[0]-12:590;let w=W(l.p,fs);if(l.n)w+=24+wSeg(norm((l.arrow===false?'':'← ')+l.n),fs*.6,1);
      if(x+w>lim)worst=Math.min(worst,(lim-x)/w);yy+=hh});const lastH=L.length?(L[L.length-1].h||LH(L[L.length-1].p,fs)):0;if(yy-lastH>(o.ymax||395))worst=Math.min(worst,((o.ymax||395)-y0)/(yy-lastH-y0));if(worst>=.995)break;fs*=Math.max(.5,worst*.99)}}
  L.forEach((l,i)=>{const a=Math.max(0,Math.min(1,(k-i)*1.6));const hh=l.h||LH(l.p,fs);
    if(a>0){const cur=i===Math.min(n-1,Math.floor(k));s+=`<g style="opacity:${a.toFixed(2)}" transform="translate(${(1-a)*16},0)">`;
      if(cur&&o.mark!==false)s+=`<rect x="${x-14}" y="${y-fs*1.05}" width="6" height="${fs*1.4}" rx="3" style="fill:var(--acc)"/>`;
      s+=R(x,y,l.p,fs);if(l.n)s+=txt(o.nx||x+W(l.p,fs)+24,y-2,(l.arrow===false?'':'← ')+l.n,fs*.6,'var(--acc-ink)',1);s+='</g>'}
    y+=hh});return s}
/* repère simple pour tracer une courbe */
function axes(x,y,w,h,xl,yl){return`<line x1="${x}" y1="${y+h}" x2="${x+w}" y2="${y+h}" style="stroke:var(--ink);stroke-width:1.8"/><line x1="${x}" y1="${y+h}" x2="${x}" y2="${y}" style="stroke:var(--ink);stroke-width:1.8"/><path d="M${x+w} ${y+h}l-8 -4v8zM${x} ${y}l-4 8h8z" style="fill:var(--ink)"/>`+txt(x+w-10,y+h+22,xl,15,'var(--ink)')+txt(x+8,y+10,yl,15,'var(--ink)')}
function curve(x,y,w,h,fn,p=1,c='var(--acc)',xr=[0,1],yr=[0,1],dash=false){let d='';const N=80;for(let i=0;i<=N*p;i++){const u=xr[0]+(xr[1]-xr[0])*i/N,v=fn(u);d+=(i?'L':'M')+(x+i/N*w).toFixed(1)+' '+(y+h-(v-yr[0])/(yr[1]-yr[0])*h).toFixed(1)}return`<path d="${d}" style="fill:none;stroke:${c};stroke-width:3;${dash?'stroke-dasharray:6 5':''}"/>`}
const vec=(x1,y1,x2,y2,c='var(--acc)',lab='',lx=0,ly=0)=>{const a=Math.atan2(y2-y1,x2-x1),h=12;return`<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" style="stroke:${c};stroke-width:3.5"/><path d="M${x2} ${y2}L${x2-h*Math.cos(a-.4)} ${y2-h*Math.sin(a-.4)}L${x2-h*Math.cos(a+.4)} ${y2-h*Math.sin(a+.4)}z" style="fill:${c}"/>`+(lab?R(x2+lx,y2+ly,lab,18,c):'')};
window.MK={R,W,deriv,axes,curve,vec,txt,norm,rich,wSeg};
}
