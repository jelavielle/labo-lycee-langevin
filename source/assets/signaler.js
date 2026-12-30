/* Bouton « Signaler · Idée » (même formulaire que les pages de chapitre), pour les pages qui ne l’ont pas encore. */
(()=>{if(window.__fbk)return;window.__fbk=1;
const FORM='1FAIpQLSdv4dDvmPHNFAtK_H8oAXQJ0jc849ZnyDM_UanmmylR-W45ag',E={type:'1462053584',page:'52660220',ctx:'255039047',msg:'511612492'};
const LV={chapitres:'Terminale spécialité',premiere:'Première spécialité',seconde:'Seconde','premiere-stl':'Première STL','terminale-stl':'Terminale STL','premiere-sti2d':'Première STI2D','terminale-sti2d':'Terminale STI2D',bts:'BTS Ciel',flash:'Flashcards',videos:'Vidéos animées',skills:'Skills',c6:'Sixième',c5:'Cinquième',c4:'Quatrième',c3:'Troisième',dnb:'Brevet',ece:'ECE',labs:'Labos libres',outils:'Outils maths',docs:'Documents PDF'};
const css=`.fbbtn{position:fixed;left:66px;bottom:12px;z-index:60;height:46px;padding:0 14px;border-radius:23px;border:1.5px solid var(--line,#c9ced8);background:var(--card,#fff);color:var(--ink,#1d2433);font-weight:700;font-size:14px;line-height:1;font-family:inherit;box-shadow:0 4px 14px -4px rgb(0 0 0/.35);cursor:pointer;display:flex;align-items:center;gap:7px}
.fbbtn svg{width:18px;height:18px}
.fbwrap{position:fixed;inset:0;z-index:80;background:rgb(0 0 0/.45);display:grid;place-items:center;padding:12px}
.fbwrap[hidden]{display:none}
.fbbox{width:min(520px,100%);max-height:calc(100vh - 24px);overflow:auto;background:var(--card,#fff);color:var(--ink,#1d2433);border:1px solid var(--line,#c9ced8);border-radius:18px;padding:18px 18px 14px;box-shadow:0 20px 50px -10px rgb(0 0 0/.5)}
.fbbox h2{margin:0 0 4px;font-size:19px}.fbbox p.fbi{margin:0 0 12px;color:var(--mut,#8a93a3);font-size:13.5px;line-height:1.45}
.fbtabs{display:flex;gap:6px;margin:0 0 10px}.fbtabs button{flex:1;min-height:40px;border:1.5px solid var(--line,#c9ced8);border-radius:12px;background:var(--soft,rgba(128,128,128,.16));color:var(--ink,#1d2433);font-weight:700;cursor:pointer;font-family:inherit}
.fbtabs button[aria-pressed=true]{background:var(--acc,#0f766e);border-color:var(--acc,#0f766e);color:#fff}
.fbbox textarea{width:100%;box-sizing:border-box;min-height:140px;resize:vertical;border:1.5px solid var(--line,#c9ced8);border-radius:10px;background:var(--card,#fff);color:var(--ink,#1d2433);padding:10px;font:inherit;font-size:15px}
.fbact{display:flex;flex-wrap:wrap;gap:8px;margin-top:12px}.fbact button{min-height:42px;padding:0 16px;border-radius:12px;border:1.5px solid var(--line,#c9ced8);background:var(--soft,rgba(128,128,128,.16));color:var(--ink,#1d2433);font-weight:700;cursor:pointer;font-family:inherit}
.fbact .go{background:var(--acc,#0f766e);border-color:var(--acc,#0f766e);color:#fff}.fbact button:disabled{opacity:.6;cursor:default}
.fbnote{font-size:12.5px;color:var(--mut,#8a93a3);margin-top:10px;line-height:1.45}.fbmsg{font-size:13.5px;margin-top:8px;font-weight:700;min-height:1.2em}@media (max-width:700px),(max-height:520px){.fbbtn{width:46px;padding:0;display:grid;place-items:center}.fbbtn span{display:none}.mob-zoom.has{left:120px!important}}`;
const ui=()=>{if(document.querySelector('.fbbtn'))return;try{if(window.top!==window)return}catch(_){return}
 const st=document.createElement('style');st.textContent=css;document.head.appendChild(st);
 const b=document.createElement('button');b.type='button';b.className='fbbtn';b.title='Signaler une erreur ou proposer une idée';
 b.innerHTML='<svg viewBox="0 0 24 24" aria-hidden="true" style="fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/><path d="M12 7v4M12 14h.01"/></svg><span>Signaler · Idée</span>';
 const w=document.createElement('div');w.className='fbwrap';w.hidden=true;w.setAttribute('role','dialog');w.setAttribute('aria-modal','true');w.setAttribute('aria-label','Signaler une erreur ou faire une suggestion');
 w.innerHTML=`<div class="fbbox"><h2>Une erreur ? Une idée ?</h2><p class="fbi">Écris ton message : il est envoyé directement au professeur. La page où tu te trouves est ajoutée automatiquement, tu n’as rien d’autre à indiquer.</p>
 <div class="fbtabs"><button type="button" data-m="Erreur" aria-pressed="true">Signaler une erreur</button><button type="button" data-m="Suggestion" aria-pressed="false">Suggestion, idée, info</button></div>
 <form><textarea id="fb-tx" required placeholder="Ce qui ne va pas : quelle fiche, quelle étape, ce que tu as vu…"></textarea>
 <div class="fbact"><button type="submit" class="go">Envoyer</button><button type="button" data-c="close">Fermer</button></div>
 <p class="fbmsg" aria-live="polite"></p><p class="fbnote">Message anonyme : n’écris pas d’informations personnelles (nom complet, adresse, téléphone).</p></form></div>`;
 const $=s=>w.querySelector(s);let mode='Erreur';
 const PH={Erreur:'Ce qui ne va pas : quelle fiche, quelle étape, ce que tu as vu…',Suggestion:'Une animation à ajouter, un exercice, un lien utile, une remarque…'};
 w.querySelectorAll('.fbtabs button').forEach(t=>t.onclick=()=>{mode=t.dataset.m;w.querySelectorAll('.fbtabs button').forEach(x=>x.setAttribute('aria-pressed',x===t));$('#fb-tx').placeholder=PH[mode];$('#fb-tx').focus()});
 const ctx=()=>{const seg=(location.pathname.split('/').filter(Boolean).slice(-2,-1)[0])||'';const tab=((document.querySelector('[role=tab][aria-selected=true]')||{}).textContent||'').trim();
  const step=(((document.querySelector('.panel.on')||document.body||{}).innerText||'').match(/étape\s*\d+\s*\/\s*\d+/i)||[''])[0];
  return [LV[seg]||'Accueil',(document.title||'').replace(/\s*·\s*Labo Lycée Langevin.*$/,''),tab,step].filter(Boolean).join(' · ')+' · '+(innerWidth<700?'téléphone':'ordinateur')};
 const close=()=>{w.hidden=true;b.focus()};
 b.onclick=()=>{w.hidden=false;$('.fbmsg').textContent='';$('#fb-tx').focus()};
 $('[data-c=close]').onclick=close;w.addEventListener('click',e=>{if(e.target===w)close()});
 document.addEventListener('keydown',e=>{if(e.key==='Escape'&&!w.hidden)close()});
 $('form').onsubmit=async e=>{e.preventDefault();const tx=$('#fb-tx').value.trim();if(!tx)return;const go=$('.go');go.disabled=true;$('.fbmsg').textContent='Envoi…';
  const f=new URLSearchParams();f.set('entry.'+E.type,mode);f.set('entry.'+E.page,location.href.split('?')[0]);let c='';try{c=ctx()}catch(_){c=document.title||''}f.set('entry.'+E.ctx,c);f.set('entry.'+E.msg,tx);
  try{await fetch('https://docs.google.com/forms/d/e/'+FORM+'/formResponse',{method:'POST',mode:'no-cors',body:f});$('#fb-tx').value='';$('.fbmsg').textContent='Merci ! Ton message a bien été envoyé.'}
  catch(err){$('.fbmsg').textContent='Envoi impossible (pas de connexion ?). Réessaie plus tard.'}
  go.disabled=false};
 if(!document.querySelector('.palbtn'))b.style.left='12px';document.body.append(w,b)};
if(document.body)ui();else document.addEventListener('DOMContentLoaded',ui);
})();
