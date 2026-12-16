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
