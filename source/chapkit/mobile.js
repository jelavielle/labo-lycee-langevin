/* Confort sur téléphone et tablette : figure collée en haut, navigation toujours visible,
   mise en page côte à côte en paysage, bouton pour agrandir la figure. */
(function(){
if(window.__MOB)return;window.__MOB=1;
const PORT='(max-width:900px) and (orientation:portrait), (max-width:600px)';
const LAND='(orientation:landscape) and (max-height:520px)';
const st=document.createElement('style');
st.textContent=`
@media ${PORT}{
 .top{gap:8px;padding:8px 10px}.top .ttl b{font-size:17px}
 .tabs,.wins{flex-wrap:wrap;overflow:visible;gap:4px}
 .tabs button{padding:7px 10px;font-size:13.5px}
 .panel.on{padding:8px;gap:8px}
 .panel.on>.stagebox:not(:has(.shelf:not([hidden]))){position:sticky;top:0;z-index:6;align-self:start;max-height:46vh;border-radius:12px;box-shadow:0 6px 16px -6px rgb(0 0 0/.35)}
 .side{padding:12px 14px}
 .side .ctrl:has(.b-next,.b-go){position:sticky;bottom:0;z-index:4;background:var(--card);margin:0 -14px -12px;padding:10px 14px;border-radius:0 0 18px 18px;box-shadow:0 -8px 12px -10px rgb(0 0 0/.35)}
 .lab3{padding:8px;gap:8px}
 .lab3 .col1{position:sticky;top:0;z-index:6;background:var(--bg);padding-bottom:4px}
 .lab3 .col1 .fig{max-height:44vh;box-shadow:0 6px 16px -6px rgb(0 0 0/.35)}
 .lab3 .col1 .legend{display:none}
}
@media ${LAND}{
 .app{height:auto;min-height:100vh}
 .top{padding:3px 8px;gap:6px;flex-wrap:nowrap}.top .home{font-size:0!important;padding:4px 8px}.top .home::before{content:'←';font-size:20px}.top .ttl small{display:none}.top .ttl b{font-size:15px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:30vw}
 .top .chip{min-width:32px;height:32px;font-size:17px}.top .home{padding:4px 6px;font-size:14px}
 .tabs,.wins{flex-wrap:nowrap;overflow-x:auto;scrollbar-width:none}.tabs::-webkit-scrollbar,.wins::-webkit-scrollbar{display:none}.tabs button,.wins button{padding:5px 9px;font-size:13px;min-height:34px}
 .panel.on{grid-template-columns:minmax(0,1.4fr) minmax(0,1fr);height:auto;padding:6px;gap:6px}
 .panel.on>.stagebox:not(:has(.shelf:not([hidden]))){aspect-ratio:auto;position:sticky;top:4px;align-self:start;height:calc(100vh - 58px);height:calc(100dvh - 58px)}
 .side .ctrl:has(.b-next,.b-go){position:sticky;bottom:0;z-index:4;background:var(--card);margin:0 -12px -8px;padding:8px 12px;box-shadow:0 -8px 12px -10px rgb(0 0 0/.35)}
 .side .scroll{overflow:visible}
 .side{padding:8px 12px;border-radius:12px}.side h2{font-size:19px}
 .lab3{grid-template-columns:minmax(0,1.25fr) minmax(0,1fr);min-height:0}
 .lab3 .col1{grid-column:1;grid-row:1;position:sticky;top:0;align-self:start;z-index:6;background:var(--bg)}
 .lab3 .col1 .fig{aspect-ratio:540/400!important;max-height:calc(100dvh - 60px)}
 .lab3 .col1 .legend{display:none}
 .lab3 .col2{grid-column:1;grid-row:2}
 .lab3 .col3{grid-column:2;grid-row:1/span 2}
}
.mob-zoom{display:none;position:fixed;right:10px;top:10px;z-index:60;border:0;border-radius:22px;padding:8px 12px;min-height:40px;font:700 13px Arial,'Helvetica Neue',Helvetica,sans-serif;opacity:.92;background:var(--acc,#0f7f81);color:#fff;box-shadow:0 6px 18px rgb(0 0 0/.3);cursor:pointer}
@media ${PORT}{.mob-zoom.has{display:block}}
@media ${LAND}{.mob-zoom.has{display:block;top:auto;bottom:10px;right:auto;left:10px}}
.mob-big{position:fixed!important;inset:0!important;z-index:55!important;max-height:none!important;width:100vw!important;height:100vh!important;height:100dvh!important;aspect-ratio:auto!important;border-radius:0!important;margin:0!important;background:var(--card,#fff)!important}
.mob-big.mob-rot{inset:auto!important;top:50%!important;left:50%!important;width:100vh!important;width:100dvh!important;height:100vw!important;transform:translate(-50%,-50%) rotate(90deg)}
.mob-big>svg,.mob-big svg.figsvg{position:absolute;inset:0;width:100%!important;height:100%!important}
body.mob-lock{overflow:hidden}
.mob-tip{position:fixed;left:50%;bottom:14px;transform:translateX(-50%);z-index:61;background:rgba(20,24,30,.85);color:#fff;font:13px Arial,sans-serif;padding:6px 12px;border-radius:16px;pointer-events:none}
`;
document.head.appendChild(st);
const btn=document.createElement('button');btn.className='mob-zoom';btn.type='button';btn.textContent='⤢ Agrandir';btn.setAttribute('aria-label','Agrandir la figure');
let big=null,tip=null;
const visible=e=>e&&e.offsetParent!==null&&e.getClientRects().length>0;
function target(){const c=[...document.querySelectorAll('.panel.on>.stagebox, .lab3 .col1 .fig, .stagebox')];return c.find(visible)}
function close(){if(!big)return;big.classList.remove('mob-big','mob-rot');big=null;document.body.classList.remove('mob-lock');btn.textContent='⤢ Agrandir';if(tip){tip.remove();tip=null}dispatchEvent(new Event('resize'))}
function open(){const t=target();if(!t)return;big=t;t.classList.add('mob-big');if(innerHeight>innerWidth)t.classList.add('mob-rot');document.body.classList.add('mob-lock');btn.textContent='✕ Réduire';
 if(t.classList.contains('mob-rot')){tip=document.createElement('div');tip.className='mob-tip';tip.textContent='Tourne ton téléphone pour lire la figure';document.body.appendChild(tip);setTimeout(()=>{if(tip){tip.remove();tip=null}},3500)}
 dispatchEvent(new Event('resize'))}
btn.addEventListener('click',()=>big?close():open());
addEventListener('keydown',e=>{if(e.key==='Escape')close()});
addEventListener('orientationchange',()=>{if(big){const t=big;close();setTimeout(()=>{big=null;open()},250)}});
document.addEventListener('click',e=>{if(e.target.closest('.tabs button,.wins button'))close()},true);
function check(){btn.classList.toggle('has',!!target()||!!big)}
function init(){document.body.appendChild(btn);check();new MutationObserver(()=>{clearTimeout(init.t);init.t=setTimeout(check,150)}).observe(document.body,{attributes:true,attributeFilter:['class','hidden'],subtree:true})}
document.readyState==='loading'?document.addEventListener('DOMContentLoaded',init):init();
})();

/* Palettes de couleurs au choix, mémorisées sur l'appareil (aucune donnée envoyée). */
(function(){
if(window.__PAL)return;window.__PAL=1;
const P=[['auto','Automatique','clair ou sombre selon l’appareil',['#fbfaf7','#e4572e','#2e6fdb','#141416']],
 ['classique','Blanc et corail','le thème d’origine',['#fbfaf7','#e4572e','#2e6fdb','#e89a1c']],
 ['peche','Nuit et pêche','mode sombre',['#121012','#ffe7da','#e5735a','#d98c3f']],
 ['ocean','Bleu océan','bleu profond, soleil et turquoise',['#0d2136','#eef6ff','#d99a1e','#14a58e']],
 ['foret','Forêt et bois','bois clair et verts',['#ede4d0','#a4552c','#2f7a4c','#4c7d2c']],
 ['tableau','Tableau et craie','vert de tableau, craies de couleur',['#1b3128','#f4f2e8','#d9606f','#c79a1d']],
 ['lavande','Lavande','pastel doux',['#f5f2fb','#cf4a7a','#6556c9','#259a8c']],
 ['contraste','Contraste élevé','noir sur blanc, pour mieux lire',['#ffffff','#000000','#b3261e','#0b4fbf']],
 ['dalto','Daltonisme rouge-vert','deutéranopie, protanopie : bleu, orange, rose',['#fbfaf6','#0072b2','#e69f00','#cc79a7']],
 ['daltonuit','Daltonisme rouge-vert, sombre','mêmes couleurs sur fond sombre',['#101317','#56b4e9','#e69f00','#d38ab8']],
 ['tritan','Daltonisme bleu-jaune','tritanopie : rouge, sarcelle, magenta',['#fbf8f8','#b2182b','#00706a','#c51b7d']],
 ['mono','Sans couleur','nuances de gris (achromatopsie)',['#fafafa','#000000','#6b6b6b','#cfcfcf']]];
const KEY='llPalette';let cur='auto';try{cur=localStorage.getItem(KEY)||'auto'}catch(e){}
const apply=k=>{cur=k;if(k==='auto')delete document.documentElement.dataset.pal;else document.documentElement.dataset.pal=k;try{localStorage.setItem(KEY,k)}catch(e){}};
apply(P.some(p=>p[0]===cur)?cur:'auto');
const ui=()=>{if(document.querySelector('.palbtn'))return;
 const b=document.createElement('button');b.className='palbtn';b.type='button';b.title='Couleurs du site';b.setAttribute('aria-label','Choisir les couleurs du site');b.setAttribute('aria-expanded','false');
 b.innerHTML='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3a9 9 0 1 0 0 18c1.1 0 1.6-.8 1.6-1.6 0-.9-.7-1.4-.7-2.2 0-1 .8-1.6 1.8-1.6h2.1A4.2 4.2 0 0 0 21 11.4C21 6.8 17 3 12 3z" style="fill:none;stroke:currentColor;stroke-width:1.8"/><circle cx="7.5" cy="11" r="1.5" style="fill:#e4572e"/><circle cx="10.5" cy="7" r="1.5" style="fill:#e89a1c"/><circle cx="15" cy="7.5" r="1.5" style="fill:#139f94"/><circle cx="17" cy="11.5" r="1.5" style="fill:#2e6fdb"/></svg>';
 const box=document.createElement('div');box.className='palbox';box.hidden=true;box.setAttribute('role','dialog');box.setAttribute('aria-label','Couleurs du site');
 const draw=()=>{box.innerHTML='<p>Couleurs du site</p>'+P.map(p=>`<button type="button" class="pal" data-k="${p[0]}" aria-pressed="${p[0]===cur}"><span class="sw">${p[3].map(c=>`<i style="background:${c}"></i>`).join('')}</span><span>${p[1]}<small>${p[2]}</small></span></button>`).join('');
  box.querySelectorAll('button.pal').forEach(x=>x.onclick=()=>{apply(x.dataset.k);draw();box.querySelector(`[data-k="${cur}"]`).focus()})};
 b.onclick=()=>{box.hidden=!box.hidden;b.setAttribute('aria-expanded',String(!box.hidden));if(!box.hidden){draw();box.querySelector('[aria-pressed=true]').focus()}};
 document.addEventListener('keydown',e=>{if(e.key==='Escape'&&!box.hidden){box.hidden=true;b.setAttribute('aria-expanded','false');b.focus()}});
 document.addEventListener('click',e=>{if(!box.hidden&&!box.contains(e.target)&&!b.contains(e.target)){box.hidden=true;b.setAttribute('aria-expanded','false')}});
 document.body.append(box,b)};
if(document.body)ui();else document.addEventListener('DOMContentLoaded',ui);
})();
/* --- Signaler une erreur / faire une suggestion (par courriel, aucun service extérieur) --- */
(()=>{if(window.__fbk)return;window.__fbk=1;
const TO=['jelavielle','gmail.com'].join('@');
const LV={chapitres:'Terminale spécialité',premiere:'Première spécialité',seconde:'Seconde','premiere-stl':'Première STL','terminale-stl':'Terminale STL','terminale-sti2d':'Terminale STI2D',bts:'BTS Ciel',ece:'ECE',labs:'Labos libres',outils:'Outils maths',docs:'Documents PDF'};
const css=`.fbbtn{position:fixed;left:66px;bottom:12px;z-index:60;height:46px;padding:0 14px;border-radius:23px;border:1.5px solid var(--line);background:var(--card);color:var(--ink);font-weight:700;font-size:14px;line-height:1;font-family:inherit;box-shadow:0 4px 14px -4px rgb(0 0 0/.35);cursor:pointer;display:flex;align-items:center;gap:7px}
.fbbtn svg{width:18px;height:18px}
.fbwrap{position:fixed;inset:0;z-index:80;background:rgb(0 0 0/.45);display:grid;place-items:center;padding:12px}
.fbwrap[hidden]{display:none}
.fbbox{width:min(560px,100%);max-height:calc(100vh - 24px);overflow:auto;background:var(--card);color:var(--ink);border:1px solid var(--line);border-radius:18px;padding:18px 18px 14px;box-shadow:0 20px 50px -10px rgb(0 0 0/.5)}
.fbbox h2{margin:0 0 4px;font-size:19px}.fbbox p.fbi{margin:0 0 12px;color:var(--mut);font-size:13.5px;line-height:1.45}
.fbtabs{display:flex;gap:6px;margin:0 0 12px}.fbtabs button{flex:1;min-height:40px;border:1.5px solid var(--line);border-radius:12px;background:var(--soft);color:var(--ink);font-weight:700;cursor:pointer}
.fbtabs button[aria-pressed=true]{background:var(--acc,#0f766e);border-color:var(--acc,#0f766e);color:#fff}
.fbbox label{display:block;font-size:13px;font-weight:700;margin:8px 0 3px}
.fbbox input,.fbbox textarea,.fbbox select{width:100%;box-sizing:border-box;border:1.5px solid var(--line);border-radius:10px;background:var(--card);color:var(--ink);padding:9px 10px;font:inherit;font-size:15px}
.fbbox textarea{min-height:110px;resize:vertical}
.fbrow{display:grid;grid-template-columns:1fr 1fr;gap:10px}@media(max-width:520px){.fbrow{grid-template-columns:1fr}}
.fbact{display:flex;flex-wrap:wrap;gap:8px;margin-top:14px}.fbact button,.fbact a{min-height:42px;padding:0 14px;border-radius:12px;border:1.5px solid var(--line);background:var(--soft);color:var(--ink);font-weight:700;cursor:pointer;text-decoration:none;display:inline-flex;align-items:center}
.fbact .go{background:var(--acc,#0f766e);border-color:var(--acc,#0f766e);color:#fff}
.fbnote{font-size:12.5px;color:var(--mut);margin-top:10px;line-height:1.45}.fbmsg{font-size:13px;margin-top:8px;font-weight:700}`;
const ui=()=>{if(document.querySelector('.fbbtn'))return;
 const st=document.createElement('style');st.textContent=css;document.head.appendChild(st);
 const b=document.createElement('button');b.type='button';b.className='fbbtn';b.title='Signaler une erreur ou proposer une idée';
 b.innerHTML='<svg viewBox="0 0 24 24" aria-hidden="true" style="fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/><path d="M12 7v4M12 14h.01"/></svg><span>Signaler · Idée</span>';
 const w=document.createElement('div');w.className='fbwrap';w.hidden=true;w.setAttribute('role','dialog');w.setAttribute('aria-modal','true');w.setAttribute('aria-label','Signaler une erreur ou faire une suggestion');
 const seg=(location.pathname.split('/').filter(Boolean).slice(-2,-1)[0])||'';const lv=LV[seg]||'';
 const tab=(document.querySelector('[role=tab][aria-selected=true]')||{}).textContent||'';
 const chap=(document.title||'').replace(/\s*·\s*Labo Lycée Langevin.*$/,'');
 w.innerHTML=`<div class="fbbox"><h2>Une erreur ? Une idée ?</h2><p class="fbi">Ton message part par courriel vers le professeur, depuis ta propre messagerie. Rien n'est envoyé tant que tu ne cliques pas sur « Envoyer » dans ta messagerie.</p>
 <div class="fbtabs"><button type="button" data-m="bug" aria-pressed="true">Signaler une erreur</button><button type="button" data-m="idee" aria-pressed="false">Suggestion, idée, info</button></div>
 <form>
 <div data-for="bug"><div class="fbrow"><div><label for="fb-lv">Niveau</label><input id="fb-lv" value=""></div><div><label for="fb-ch">Chapitre</label><input id="fb-ch" value=""></div></div>
 <div class="fbrow"><div><label for="fb-ti">Titre (onglet, animation, TP, fiche…)</label><input id="fb-ti" value=""></div><div><label for="fb-nu">Numéro de la fiche ou de l'étape</label><input id="fb-nu" placeholder="ex. fiche 2, étape 3/7"></div></div>
 <label for="fb-er">L'erreur ou le bug</label><textarea id="fb-er" placeholder="Ce qui ne va pas, ce que tu attendais, sur quel appareil (ordinateur, téléphone)…" required></textarea></div>
 <div data-for="idee" hidden><label for="fb-id">Ton idée ou ton information</label><textarea id="fb-id" placeholder="Une animation à ajouter, un exercice, un lien utile, une remarque…"></textarea></div>
 <label for="fb-qui">Prénom et classe (facultatif)</label><input id="fb-qui" placeholder="facultatif">
 <div class="fbact"><button type="submit" class="go">Ouvrir ma messagerie</button><button type="button" data-c="copy">Copier le message</button><button type="button" data-c="close">Fermer</button></div>
 <p class="fbmsg" aria-live="polite"></p>
 <p class="fbnote">Si ta messagerie ne s'ouvre pas (au lycée, sur une tablette…), clique sur « Copier le message » puis colle-le dans un courriel à <b>${TO}</b>. N'indique pas de données personnelles inutiles.</p></form></div>`;
 const $=s=>w.querySelector(s);$('#fb-lv').value=lv;$('#fb-ch').value=chap;$('#fb-ti').value=tab.trim();
 let mode='bug';
 w.querySelectorAll('.fbtabs button').forEach(t=>t.onclick=()=>{mode=t.dataset.m;w.querySelectorAll('.fbtabs button').forEach(x=>x.setAttribute('aria-pressed',x===t));w.querySelectorAll('[data-for]').forEach(x=>x.hidden=x.dataset.for!==mode);$('#fb-er').required=mode==='bug';$('#fb-id').required=mode==='idee'});
 const build=()=>{const q=$('#fb-qui').value.trim(),url=location.href.split('#')[0]+(location.hash||'');
  if(mode==='bug'){const s=`[Labo Langevin] Erreur · ${$('#fb-lv').value} · ${$('#fb-ch').value}`.slice(0,150);
   return [s,`Type : erreur ou bug\nNiveau : ${$('#fb-lv').value}\nChapitre : ${$('#fb-ch').value}\nTitre : ${$('#fb-ti').value}\nNuméro de fiche ou étape : ${$('#fb-nu').value}\n\nErreur :\n${$('#fb-er').value}\n\nPage : ${url}\nDe : ${q||'(anonyme)'}\nNavigateur : ${navigator.userAgent}`]}
  return [`[Labo Langevin] Suggestion · ${lv||'site'}`,`Type : suggestion\nPage : ${url}\n\n${$('#fb-id').value}\n\nDe : ${q||'(anonyme)'}`]};
 const open=()=>{w.hidden=false;$('#fb-er').focus()},close=()=>{w.hidden=true;b.focus()};
 b.onclick=()=>{const t=(document.querySelector('[role=tab][aria-selected=true]')||{}).textContent;if(t&&!$('#fb-ti').value)$('#fb-ti').value=t.trim();open()};
 $('[data-c=close]').onclick=close;w.addEventListener('click',e=>{if(e.target===w)close()});
 document.addEventListener('keydown',e=>{if(e.key==='Escape'&&!w.hidden)close()});
 $('form').onsubmit=e=>{e.preventDefault();const [s,t]=build();location.href='mailto:'+TO+'?subject='+encodeURIComponent(s)+'&body='+encodeURIComponent(t);$('.fbmsg').textContent='Ta messagerie devrait s’ouvrir avec le message prêt : il ne reste qu’à cliquer sur Envoyer. Merci !'};
 $('[data-c=copy]').onclick=async()=>{const [s,t]=build(),all='À : '+TO+'\nObjet : '+s+'\n\n'+t;try{await navigator.clipboard.writeText(all);$('.fbmsg').textContent='Message copié : colle-le dans un courriel à '+TO+'.'}catch(e){$('.fbmsg').textContent='Copie impossible : sélectionne le texte à la main.'}};
 document.body.append(w,b)};
if(document.body)ui();else document.addEventListener('DOMContentLoaded',ui);
})();
