/* Moteur de paillasse manipulable générique : Manip(P,def) → {enter,tick}
   def : mission() → M ; init(M) → S ; objs(S,M) → [{id,name,box:[x,y,w,h],pick}] ; draw(S,M,E) → svg ;
   use(h,o,S,M,E) ; click(o,S,M,E) (prioritaire, renvoie true si traité) ; act(a,S,M,E) ; tick(dt,S,M,E) → true si redessin ;
   controls(S,M) → [{label,items:[{t,a}|{t,h}|{inp,ph,u}]}] ; hint(S,M) ; bilan(S,M,E) → {items:[[ok,txt,det]],html} ;
   svgClick(x,y,S,M,E) ; missionHTML(M) ; help (texte d'aide) */
window.Manip=(P,def)=>{
const G=window.G;let M,S;const fr=(x,d)=>Number(x).toFixed(d).replace('.',',').replace('-','−');
const E={fr,SCI:window.SCI,G,
  say(t,k='info'){S.msg=t;S.msgK=k;S.dirty=true;S._dg=null;side()},
  err(t,code){S.log.push({t,code});const dg=S._dg;E.say('⚠ '+(dg?dg+' ':'')+t,'err')},
  cmp(x,r,ok){if(!ok&&isFinite(x)&&isFinite(r)&&window.DIAG){const d=DIAG(x,r);if(d)S._dg=d}return ok},
  ok(t){E.say(t,'ok')},
  has(code){return S.log.some(l=>l.code===code)},
  anim(k,d,o={}){S.anim={k,t:0,d,...o};S.dirty=true},
  ap(k){return S.anim&&(!k||S.anim.k===k)?Math.min(1,S.anim.t/S.anim.d):0},
  inp(k){let v=(S.inputs[k]||'').replace(/\s/g,'').replace(',','.').replace(/[⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺]/g,c=>'0123456789-+'['⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺'.indexOf(c)]).replace(/−/g,'-');v=v.replace(/[×x*·]10\^?\(?([+-]?\d+)\)?$/i,'e$1');return v===''?NaN:parseFloat(v)},
  redraw(){S.dirty=true},side:()=>side()};
function start(){M=def.mission();S=Object.assign({hand:null,log:[],hints:0,anim:null,hold:null,done:false,msg:'',msgK:'info',dirty:true,inputs:{},view:'bench'},def.init(M));side();draw()}
const VIEWS=def.views||[],curV=()=>VIEWS.find(v=>v.id===S.view);
function vtabs(){if(!VIEWS.length)return;const b=q('.vtabs');const L=[{id:'bench',t:'🧪 Paillasse'}].concat(VIEWS);b.innerHTML=L.map(v=>{const t=typeof v.t==='function'?v.t(S,M,E):v.t;return`<button type="button" data-v="${v.id}" class="${S.view===v.id?'on':''}" aria-pressed="${S.view===v.id}">${t}</button>`}).join('')}
function setView(v){S.view=v;vtabs();side();draw()}
const NAMES=()=>{const o={};(def.objs(S,M)||[]).forEach(b=>o[b.id]=b.name);return o};
function click(o){if(S.anim||S.done)return;
  if(def.click&&def.click(o,S,M,E))return draw();
  const N=NAMES(),ob=(def.objs(S,M)||[]).find(b=>b.id===o);
  if(!S.hand){if(ob&&ob.pick){S.hand=o;E.say('Tu prends '+(ob.name||o)+'. Clique maintenant sur ce avec quoi tu veux l’utiliser.')}else if(def.use&&def.use(null,o,S,M,E)!==false){}else E.say('Prends d’abord un objet, puis clique sur '+(ob?ob.name:'ce récipient')+'.');return draw()}
  if(S.hand===o){S.hand=null;E.say('Tu reposes '+(N[o]||o)+'.');return draw()}
  if(!def.use||def.use(S.hand,o,S,M,E)===false)E.say('Cette action n’est pas possible ici.');draw()}
function act(a){if(S.anim||S.done)return;if(a==='__end')return finish();if(a==='__tip'){S.hints++;return E.say('💡 '+(def.hint?def.hint(S,M,E):'Observe bien la paillasse.'))}def.act&&def.act(a,S,M,E);side();draw()}
function finish(){const b=def.bilan(S,M,E);S.done=true;S.hand=null;
  q('.mscroll').innerHTML=`<p class="lab">Bilan de ta manipulation</p><ul class="bil">${b.items.map(([ok,t,d])=>`<li class="${ok?'okk':'bad'}">${ok?'✔':'✘'} ${t}${d?` <small>${d}</small>`:''}</li>`).join('')}</ul>${b.html||''}<p class="small">${S.log.length} remarque(s) pendant la manipulation · ${S.hints} coup(s) de pouce.</p>`;q('.mctrl').innerHTML='';draw()}
/* ----- dessin ----- */
function draw(){const V=curV();if(V){const o=V.draw(S,M,E);svg.innerHTML=`<rect width="600" height="420" style="fill:var(--card)"/>`+(o||`<text x="300" y="205" text-anchor="middle" style="font:15px Arial,sans-serif;fill:var(--mut)">${V.empty||'Pas encore de mesure : retourne sur la paillasse.'}</text>`);S.dirty=false;return}let s=def.draw(S,M,E);const ob=def.objs(S,M)||[];
  if(S.hand){const b=ob.find(x=>x.id===S.hand);if(b&&b.box&&!b.nosel)s+=`<rect x="${b.box[0]}" y="${b.box[1]}" width="${b.box[2]}" height="${b.box[3]}" rx="10" style="fill:none;stroke:var(--acc);stroke-width:3;stroke-dasharray:6 4"/>`}
  s+='<g class="hits">'+ob.filter(b=>b.box).sort((a,b)=>b.box[2]*b.box[3]-a.box[2]*a.box[3]).map(b=>`<rect class="hit" data-o="${b.id}" x="${b.box[0]}" y="${b.box[1]}" width="${b.box[2]}" height="${b.box[3]}" rx="8"><title>${(b.name||b.id).replace(/<[^>]+>/g,'')}</title></rect>`).join('')+'</g>';
  svg.innerHTML=s;S.dirty=false}
/* ----- panneau latéral ----- */
function side(){if(!S)return;vtabs();if(S.done)return;const N=NAMES();
  q('.mscroll').innerHTML=`<div class="mission">${def.missionHTML(M,S)}</div>${(def.objs(S,M,E)||[]).length?`<p class="small">${def.help||'Clique sur un objet pour le prendre, puis sur l’endroit où tu veux l’utiliser. Clique à nouveau dessus pour le reposer.'}</p>
  <p class="hand">En main : <b>${S.hand?(N[S.hand]||S.hand):'rien'}</b></p>`:`<p class="small">${def.help||'Utilise les commandes sous la mission.'}</p>`}<div class="msg ${S.msgK}" aria-live="polite">${S.msg||'À toi de jouer !'}</div>`;
  const C=def.controls?def.controls(S,M,E):[];let h='';
  for(const g of C){if(!g||!g.items||!g.items.length)continue;h+=`<div class="grp"><span>${g.label||''}</span>`+g.items.map(it=>it.inp?`<label class="minp">${it.ph||''} <input type="text" inputmode="decimal" data-i="${it.inp}" value="${(S.inputs[it.inp]||'').replace(/"/g,'')}" style="width:${it.w||90}px"> ${it.u||''}</label>`:it.h?`<button data-h="${it.h}">${it.t}</button>`:`<button data-a="${it.a}"${it.off?' disabled':''}>${it.t}</button>`).join('')+`</div>`}
  const c=q('.mctrl');c.innerHTML=h;
  c.querySelectorAll('[data-i]').forEach(i=>i.oninput=()=>{S.inputs[i.dataset.i]=i.value});
  c.querySelectorAll('[data-a]').forEach(b=>b.onclick=()=>act(b.dataset.a));
  c.querySelectorAll('[data-h]').forEach(b=>{const on=e=>{e.preventDefault();if(S.anim||S.done)return;S.hold=b.dataset.h;b.classList.add('held');try{b.setPointerCapture(e.pointerId)}catch(_){}},off=()=>{if(S.hold===b.dataset.h){S.hold=null;side()}b.classList.remove('held')};
    b.addEventListener('pointerdown',on);b.addEventListener('pointerup',off);b.addEventListener('pointercancel',off);b.addEventListener('lostpointercapture',off);
    b.addEventListener('keydown',e=>{if((e.key===' '||e.key==='Enter')&&!e.repeat)on(e)});b.addEventListener('keyup',e=>{if(e.key===' '||e.key==='Enter')off()})})}
/* ----- boucle ----- */
function tick(dt){if(!S)return;let ch=false;
  if(S.anim){S.anim.t+=dt;ch=true;if(S.anim.t>=S.anim.d){const d=S.anim.done;S.anim=null;d&&d();side()}}
  if(def.tick&&def.tick(dt,S,M,E))ch=true;
  if(ch||S.dirty)draw()}
/* ----- interface ----- */
P.innerHTML=`<div class="stagebox bench${(def.views||[]).length?' hasv':''}">${(def.views||[]).length?'<div class="vtabs" role="group" aria-label="Affichage"></div>':''}<svg viewBox="0 0 600 420" role="img" aria-label="${def.alt||'Paillasse : clique sur le matériel pour manipuler'}"></svg></div>
<div class="side"><p class="kick">${def.kick||'Paillasse virtuelle · à toi de manipuler'}</p><h2>${def.title}</h2><div class="scroll"><div class="mscroll"></div><div class="mctrl bctrl"></div></div>
<div class="ctrl"><button class="m-tip">Coup de pouce</button><button class="m-new">🎲 Nouvelle mission</button><button class="m-end">Terminer : voir le bilan</button></div></div>`;
const q=x=>P.querySelector(x),svg=q('svg');
if(VIEWS.length)q('.vtabs').addEventListener('click',e=>{const b=e.target.closest('[data-v]');if(b)setView(b.dataset.v)});
svg.addEventListener('click',e=>{const V=curV();if(V){if(V.svgClick){const pt=svg.createSVGPoint();pt.x=e.clientX;pt.y=e.clientY;const r=pt.matrixTransform(svg.getScreenCTM().inverse());if(V.svgClick(r.x,r.y,S,M,E)!==false){side();draw()}}return}const t=e.target.closest('[data-o]');if(t&&!(def.svgClick&&S.mode&&S.mode!=='none'))return click(t.dataset.o);
  if(def.svgClick&&!S.done&&!S.anim){const pt=svg.createSVGPoint?svg.createSVGPoint():null;let x,y;if(pt&&svg.getScreenCTM&&svg.getScreenCTM()){pt.x=e.clientX;pt.y=e.clientY;const r=pt.matrixTransform(svg.getScreenCTM().inverse());x=r.x;y=r.y}else{x=e.offsetX;y=e.offsetY}
    if(def.svgClick(x,y,S,M,E)!==false){side();draw()}else if(t)click(t.dataset.o)}});
window.addEventListener('pointerup',()=>{if(S&&S.hold){S.hold=null;P.querySelectorAll('.held').forEach(b=>b.classList.remove('held'));side()}});
q('.m-tip').onclick=()=>act('__tip');q('.m-new').onclick=()=>start();q('.m-end').onclick=()=>act('__end');
start();
const api={get S(){return S},get M(){return M},click,act,tick,setView,svgClick:(x,y)=>{if(def.svgClick(x,y,S,M,E)!==false){side();draw()}},input:(k,v)=>{S.inputs[k]=String(v)},def};
(window.__MANIP=window.__MANIP||[]).push(api);
return{enter(){S&&(S.dirty=true)},tick}};
