/* Typographie « comme à la main » : indices, exposants, vecteurs et nuclides dans le HTML et le SVG */
(()=>{
const SUPD='⁰¹²³⁴⁵⁶⁷⁸⁹',SUBD='₀₁₂₃₄₅₆₇₈₉';
const NUC=/([⁰¹²³⁴⁵⁶⁷⁸⁹]+)([₋₊]?[₀₁₂₃₄₅₆₇₈₉]+)([A-Z][a-z]?|[a-zαβγνp](?![a-z]))/g;
const SUB=/([^\s_{(<>])_(\{[^}]*\}|[^\s{}(),;:=+−/·<>'"]+)/g,SUP=/\^\{([^}]*)\}/g,VEC=/(.)⃗/g;
const need=s=>s.indexOf('_')>=0||s.indexOf('⃗')>=0||s.indexOf('^{')>=0||/[⁰¹²³⁴⁵⁶⁷⁸⁹][₋₊₀₁₂₃₄₅₆₇₈₉]/.test(s);
const esc=s=>s.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
const nucH=(m,a,z,x)=>`<span class="nuc"><span class="az"><span>${[...a].map(c=>SUPD.indexOf(c)).join('')}</span><span>${[...z].map(c=>c==='₋'?'−':c==='₊'?'+':SUBD.indexOf(c)).join('')}</span></span>${x}</span>`;
const htmlify=s=>esc(s).replace(NUC,nucH).replace(VEC,'<span class="v">$1</span>').replace(SUB,(m,b,t)=>b+'<sub>'+t.replace(/^\{|\}$/g,'')+'</sub>').replace(SUP,'<sup>$1</sup>');
const SKIP=new Set(['SCRIPT','STYLE','TEXTAREA','INPUT','CODE','PRE','OPTION']);
function fixHTML(root){const w=document.createTreeWalker(root,NodeFilter.SHOW_TEXT,{acceptNode:n=>{const p=n.parentNode;if(!p||SKIP.has(p.nodeName)||p.closest&&p.closest('svg'))return NodeFilter.FILTER_REJECT;return need(n.nodeValue)?NodeFilter.FILTER_ACCEPT:NodeFilter.FILTER_SKIP}});
  const L=[];while(w.nextNode())L.push(w.currentNode);
  for(const n of L){const t=document.createElement('template');t.innerHTML=htmlify(n.nodeValue);n.parentNode.replaceChild(t.content,n)}}
/* SVG : reconstruit les <text> simples avec des tspans et dessine les flèches de vecteurs */
const NS='http://www.w3.org/2000/svg';
function fixText(el){const src=el.textContent;if(el.__typo===src||!need(src)||el.querySelector('tspan'))return;
  const fs=parseFloat(getComputedStyle(el).fontSize)||15;let s=src.replace(SUB,(m,b,t)=>b+'\u0001'+t.replace(/^\{|\}$/g,'')+'\u0002').replace(SUP,'\u0003$1\u0002');
  s=s.replace(NUC,(m,a,z,x)=>'\u0003'+[...a].map(c=>SUPD.indexOf(c)).join('')+'\u0002'+'\u0001'+[...z].map(c=>c==='₋'?'−':c==='₊'?'+':SUBD.indexOf(c)).join('')+'\u0002'+x);
  while(el.firstChild)el.removeChild(el.firstChild);let mode=0,dy=0,idx=0;const vec=[];let buf='';
  const flush=()=>{if(!buf)return;const t=document.createElementNS(NS,'tspan');const target=mode===1?fs*.3:mode===2?-fs*.42:0;t.setAttribute('dy',(target-dy).toFixed(1));dy=target;if(mode)t.style.fontSize=(fs*.7).toFixed(1)+'px';t.textContent=buf;el.appendChild(t);buf=''};
  for(let i=0;i<s.length;i++){const c=s[i];if(c==='\u0001'||c==='\u0003'){flush();mode=c==='\u0001'?1:2;continue}if(c==='\u0002'){flush();mode=0;continue}
    if(s[i+1]==='⃗'){vec.push(idx);buf+=c;idx++;i++;continue}buf+=c;idx++}
  flush();if(dy){const t=document.createElementNS(NS,'tspan');t.setAttribute('dy',(-dy).toFixed(1));t.textContent='​';el.appendChild(t)}
  el.__typo=el.textContent;
  if(vec.length&&el.parentNode){const old=el.__arrows||[];old.forEach(a=>a.remove());el.__arrows=[];const col=getComputedStyle(el).fill;
    for(const i of vec){try{const r=el.getExtentOfChar(i);const y=r.y-1,x1=r.x+r.width*.1,x2=r.x+r.width*.95;const p=document.createElementNS(NS,'path');
      p.setAttribute('d',`M${x1} ${y}H${x2}M${x2-4} ${y-3}L${x2} ${y}L${x2-4} ${y+3}`);p.setAttribute('style',`fill:none;stroke:${col};stroke-width:1.4;stroke-linecap:round`);if(el.getAttribute('transform'))p.setAttribute('transform',el.getAttribute('transform'));
      el.parentNode.insertBefore(p,el.nextSibling);el.__arrows.push(p)}catch(e){}}}}
function fitText(el){if(!IS_LAB)return;const key=el.textContent;if(el.__fit===key)return;el.__fit=key;const svg=el.ownerSVGElement;if(!svg||!svg.viewBox||!svg.viewBox.baseVal||!svg.viewBox.baseVal.width||el.getAttribute('transform'))return;
  try{const vb=svg.viewBox.baseVal,b=el.getBBox();if(!b.width)return;const L=vb.x+3,Rr=vb.x+vb.width-3;if(b.x>=L&&b.x+b.width<=Rr)return;
    const an=getComputedStyle(el).textAnchor||'start';const avail=an==='middle'?2*Math.min(b.x+b.width/2-L,Rr-b.x-b.width/2):an==='end'?b.x+b.width-L:Rr-b.x;
    if(avail<=10)return;const k=Math.max(.55,avail/b.width);const fs=parseFloat(getComputedStyle(el).fontSize)||14;el.style.fontSize=(fs*k).toFixed(1)+'px'}catch(e){}}
const IS_LAB=!!document.querySelector('.lab3')||/\/labs\//.test(location.pathname);
function fixSVG(root){(root.nodeName==='text'?[root]:root.querySelectorAll?[...root.querySelectorAll('text')]:[]).forEach(t=>{if(t.closest('g[data-mk]'))return;if(fracSVG(t))return;fixText(t);fitText(t)})}
const BAD='input,button,select,textarea,svg,canvas,video,iframe';
function fixFrac(root){if(!window.FRAC)return;const set=new Set();const w=document.createTreeWalker(root,NodeFilter.SHOW_TEXT,{acceptNode:n=>{const p=n.parentNode;if(!p||SKIP.has(p.nodeName)||p.closest&&(p.closest('svg')||p.closest('.fr')||p.closest('.sq')))return NodeFilter.FILTER_REJECT;const v=n.nodeValue;return v.indexOf('/')>=0||v.indexOf('\\frac')>=0||v.indexOf('√(')>=0?NodeFilter.FILTER_ACCEPT:NodeFilter.FILTER_SKIP}});
  while(w.nextNode()){let p=w.currentNode.parentNode;if(p.nodeName==='SUB'||p.nodeName==='SUP')continue;if(/^(B|I|EM|STRONG|SPAN)$/.test(p.nodeName)&&p.parentNode&&p.parentNode.nodeType===1&&!p.parentNode.querySelector(BAD))p=p.parentNode;set.add(p)}
  for(const p of set){if(!p.isConnected||p===document.body||p.querySelector(BAD))continue;const o=p.innerHTML,n=FRAC.html(o);if(n!==o)p.innerHTML=n}}
function fracSVG(el){if(!window.FRAC||!window.MK||el.__frac||el.querySelector('tspan'))return false;const src=el.textContent;if(src.indexOf('/')<0&&src.indexOf('\\frac')<0&&src.indexOf('√(')<0)return false;
  const P=FRAC.parts(MK.norm(src));if(!P)return false;el.__frac=1;
  try{const cs=getComputedStyle(el),fs=parseFloat(cs.fontSize)||15,b=+cs.fontWeight>=600,an=cs.textAnchor||'start',col=cs.fill&&cs.fill!=='none'?cs.fill:'currentColor';
    const x=parseFloat(el.getAttribute('x'))||0,y=parseFloat(el.getAttribute('y'))||0,w=MK.W(P,fs);const x0=an==='middle'?x-w/2:an==='end'?x-w:x;
    const g=document.createElementNS(NS,'g');if(el.getAttribute('transform'))g.setAttribute('transform',el.getAttribute('transform'));if(b)g.setAttribute('font-weight','700');g.innerHTML=MK.R(x0,y,P,fs,col);el.replaceWith(g);return true}catch(e){return false}}
let pending=false;const queue=new Set();
const run=()=>{pending=false;for(const n of queue){if(!n.isConnected)continue;if(n.closest&&n.closest('svg')||n.nodeName==='svg')fixSVG(n);else{fixHTML(n);fixFrac(n);if(n.querySelectorAll)n.querySelectorAll('svg').forEach(fixSVG)}}queue.clear()};
const mo=new MutationObserver(ms=>{for(const m of ms){const t=m.type==='characterData'?m.target.parentNode:m.target;if(t)queue.add(t)}if(!pending){pending=true;Promise.resolve().then(run)}});
const start=()=>{queue.add(document.body);run();mo.observe(document.body,{childList:true,subtree:true,characterData:true})};
if(document.body)start();else document.addEventListener('DOMContentLoaded',start);
window.TYPO={htmlify,fixHTML,fixSVG,fixFrac};
})();
/* Garde-contraste : quel que soit la palette, un texte posé sur un fond clair passe en noir, sur un fond sombre en blanc */
(()=>{
let cx=null;const CC=new Map();const ctx=()=>{if(!cx){const cv=document.createElement('canvas');cv.width=cv.height=1;cx=cv.getContext('2d',{willReadFrequently:true})}return cx};
function rgba(s){if(!s||s==='none'||s==='transparent')return[0,0,0,0];if(/url\(/.test(s))return null;let v=CC.get(s);if(v)return v;const cx=ctx();if(!cx)return null;
  cx.clearRect(0,0,1,1);cx.fillStyle='#000';cx.fillStyle=s;cx.fillRect(0,0,1,1);const d=cx.getImageData(0,0,1,1).data;v=[d[0],d[1],d[2],d[3]/255];if(CC.size>500)CC.clear();CC.set(s,v);return v}
const lin=c=>(c/=255)<=.03928?c/12.92:((c+.055)/1.055)**2.4,L=c=>.2126*lin(c[0])+.7152*lin(c[1])+.0722*lin(c[2]);
const ratio=(a,b)=>{const x=L(a),y=L(b);return(Math.max(x,y)+.05)/(Math.min(x,y)+.05)};
const over=(top,a,bot)=>[0,1,2].map(i=>top[i]*a+bot[i]*(1-a));
const BLACK=[17,17,17],WHITE=[255,255,255],MIN=3;
function svgAlpha(e,svg){let a=1;for(let n=e;n&&n!==svg;n=n.parentNode){if(n.nodeType!==1)break;const o=parseFloat(getComputedStyle(n).opacity);if(!isNaN(o))a*=o}return a}
/* couleur de fond composée au point (x,y), sous l'élément el (null si inconnue : dégradé, image…) */
function bgAt(x,y,el){const svg=el.ownerSVGElement||el.closest&&el.closest('svg');if(!document.elementsFromPoint)return null;const list=document.elementsFromPoint(x,y);if(!list.length)return null;
  const layers=[];let below=!svg;
  for(const e of list){
    if(svg&&e===svg){below=true;continue}
    if(svg&&!below){if(!svg.contains(e))continue;if(e===el||el.contains(e)||e.closest('text'))continue;
      if(!(el.compareDocumentPosition(e)&Node.DOCUMENT_POSITION_PRECEDING)||e.contains(el))continue;
      const t=e.nodeName;if(t==='image'||t==='foreignObject'||t==='use')return null;if(!/^(rect|circle|ellipse|path|polygon|polyline)$/.test(t))continue;
      const cs=getComputedStyle(e);const c=rgba(cs.fill);if(c===null)return null;if(!c[3])continue;
      const a=c[3]*(parseFloat(cs.fillOpacity)||0)*svgAlpha(e,svg);if(a>.02)layers.push([c,a]);if(a>.97)break;continue}
    if(!svg&&(e===el||el.contains(e)))continue;
    if(!svg&&!e.contains(el))continue;
    const cs=getComputedStyle(e);if(cs.backgroundImage&&cs.backgroundImage!=='none')return null;const c=rgba(cs.backgroundColor);if(c===null)return null;
    if(c[3]>.02)layers.push([c,c[3]]);if(c[3]>.97)break}
  let col=rgba(getComputedStyle(document.body).backgroundColor)||[255,255,255,1];col=col.slice(0,3);
  for(let i=layers.length-1;i>=0;i--)col=over(layers[i][0],layers[i][1],col);return col}
const pick=bg=>ratio(BLACK,bg)>=ratio(WHITE,bg)?BLACK:WHITE;
const css=c=>`rgb(${c.map(Math.round).join(',')})`;
function undo(el,prop){if(el.dataset&&el.dataset.cg!==undefined){const o=el.dataset.cg;if(o)el.style.setProperty(prop,o);else el.style.removeProperty(prop);delete el.dataset.cg}}
function checkSVGText(t){if(t.__cg===GEN)return;const r=t.getBoundingClientRect();if(!r.width||!r.height)return;
  const x=r.left+r.width/2,y=r.top+r.height/2;if(x<0||y<0||x>innerWidth||y>innerHeight)return;
  undo(t,'fill');const cs=getComputedStyle(t);const tc=rgba(cs.fill);t.__cg=GEN;if(!tc||tc[3]<.5)return;
  const bg=bgAt(x,y,t);if(!bg||ratio(tc,bg)>=MIN)return;const n=pick(bg);t.dataset.cg=t.style.getPropertyValue('fill');t.style.setProperty('fill',css(n),'important');
  if(cs.stroke&&cs.stroke!=='none'&&parseFloat(cs.strokeWidth)>0)t.style.setProperty('stroke',css(bg),'important');
  (t.__arrows||[]).forEach(p=>p.style.stroke=css(n))}
const SKIPH=new Set(['SCRIPT','STYLE','INPUT','TEXTAREA','SELECT','OPTION','svg','CANVAS','VIDEO','IFRAME','IMG']);
function checkHTML(e){if(e.__cg===GEN)return;const hasTxt=[...e.childNodes].some(n=>n.nodeType===3&&n.nodeValue.trim());if(!hasTxt)return;
  const r=e.getBoundingClientRect();if(!r.width||!r.height)return;e.__cg=GEN;undo(e,'color');const cs=getComputedStyle(e);if(cs.visibility==='hidden')return;const tc=rgba(cs.color);if(!tc||tc[3]<.5)return;
  let bg=null,layers=[];for(let n=e;n&&n.nodeType===1;n=n.parentElement){const s=getComputedStyle(n);if(s.backgroundImage&&s.backgroundImage!=='none'){layers=null;break}const c=rgba(s.backgroundColor);if(c===null){layers=null;break}if(c[3]>.02)layers.push([c,c[3]]);if(c[3]>.97)break}
  if(!layers)return;bg=[255,255,255];if(!layers.length||layers[layers.length-1][1]<=.97){const b=rgba(getComputedStyle(document.documentElement).backgroundColor);if(b&&b[3]>.5)bg=b.slice(0,3)}
  for(let i=layers.length-1;i>=0;i--)bg=over(layers[i][0],layers[i][1],bg);
  if(ratio(tc,bg)>=MIN)return;e.dataset.cg=e.style.getPropertyValue('color');e.style.setProperty('color',css(pick(bg)),'important')}
let GEN=1;
function sweep(root){root=root||document.body;if(!root||!root.isConnected&&root!==document.body)return;
  const texts=root.nodeName==='text'?[root]:root.querySelectorAll?root.querySelectorAll('text'):[];for(const t of texts)try{checkSVGText(t)}catch(e){}
  if(root.closest&&root.closest('svg'))return;
  const w=document.createTreeWalker(root,NodeFilter.SHOW_ELEMENT,{acceptNode:n=>SKIPH.has(n.nodeName)?NodeFilter.FILTER_REJECT:NodeFilter.FILTER_ACCEPT});
  let n=root.nodeType===1&&!SKIPH.has(root.nodeName)?root:w.nextNode();for(;n;n=w.nextNode())try{checkHTML(n)}catch(e){}}
const q=new Set();let pend=false;
const flush=()=>{pend=false;const L=[...q];q.clear();for(const n of L)if(n.isConnected)sweep(n)};
const mo=new MutationObserver(ms=>{for(const m of ms){let t=m.type==='characterData'?m.target.parentNode:m.target;if(!t)continue;if(t.closest){const tx=t.closest('text');if(tx)t=tx;else if(t.nodeType===1&&t.closest('svg'))t=t.closest('svg')}q.add(t)}
  if(!pend){pend=true;Promise.resolve().then(()=>Promise.resolve()).then(flush)}});
const regen=()=>{GEN++;document.querySelectorAll('[data-cg]').forEach(e=>{undo(e,e.closest('svg')?'fill':'color');e.style.removeProperty('stroke')});requestAnimationFrame(()=>sweep())};
const start=()=>{sweep();mo.observe(document.body,{childList:true,subtree:true,characterData:true});
  new MutationObserver(regen).observe(document.documentElement,{attributes:true,attributeFilter:['data-pal','data-theme','class','style']});
  try{matchMedia('(prefers-color-scheme: dark)').addEventListener('change',regen)}catch(e){}
  let tm=0;const later=()=>{clearTimeout(tm);tm=setTimeout(()=>sweep(),120)};
  addEventListener('click',later,true);addEventListener('keyup',later,true);addEventListener('resize',later);addEventListener('scroll',later,true);
  if(!/jsdom/i.test(navigator.userAgent||''))setInterval(()=>{if(!document.hidden)sweep()},1500)};
if(document.body)start();else document.addEventListener('DOMContentLoaded',start);
window.CONTRASTE={sweep,regen,ratio,rgba};
})();
