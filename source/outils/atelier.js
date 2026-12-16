{
const {diss}=GESTES,{dil}=ANIM,ICON=window.ECEICON;
const fr=(x,d)=>x.toFixed(d).replace('.',',');
const num=s=>parseFloat(String(s).replace(',','.').replace(/\s/g,''));
const store=k=>({get(n,d){try{const v=localStorage.getItem(k+'.'+n);return v==null?d:JSON.parse(v)}catch(e){return d}},set(n,v){try{localStorage.setItem(k+'.'+n,JSON.stringify(v))}catch(e){}}});
const st=store('atelier');
const PIP=[1,2,5,10,20,25,50],FIO=[50,100,200,250,500];
const vol=v=>fr(v,v<10?2:1)+' mL';
/* étagère : id, nom, icône, type, valeur */
const SH=[...PIP.map(v=>({id:'pj'+v,name:'Pipette jaugée '+vol(v),icon:'pipj',k:'pj',v})),{id:'pg10',name:'Pipette graduée 10 mL',icon:'pipg',k:'pg'},{id:'pg25',name:'Pipette graduée 25 mL',icon:'pipg',k:'pg'},
 ...FIO.map(v=>({id:'fj'+v,name:'Fiole jaugée '+vol(v),icon:'fiole',k:'fj',v})),
 {id:'ep25',name:'Éprouvette graduée 25 mL',icon:'eprouv',k:'ep'},{id:'ep100',name:'Éprouvette graduée 100 mL',icon:'eprouv',k:'ep'},
 {id:'becher',name:'Bécher',icon:'becher',k:'be'},{id:'erlen',name:'Erlenmeyer',icon:'erlen',k:'er'},{id:'propip',name:'Propipette',icon:'propip',k:'pp'},{id:'pissette',name:'Pissette d’eau distillée',icon:'pissette',k:'pi'},
 {id:'balance',name:'Balance',icon:'balance',k:'ba'},{id:'spatule',name:'Spatule',icon:'spatule',k:'sp'},{id:'coupelle',name:'Coupelle de pesée',icon:'verre',k:'co'},{id:'entonnoir',name:'Entonnoir',icon:'entonnoir',k:'en'},{id:'burette',name:'Burette graduée',icon:'burette',k:'bu'}];
const BY=Object.fromEntries(SH.map(x=>[x.id,x]));
const SOL=[{n:'sulfate de cuivre pentahydraté',f:'CuSO₄, 5 H₂O',M:249.7,col:'rgba(40,120,220,.85)',sol:'rgba(60,140,230,.4)',rgb:'60,140,230'},{n:'chlorure de sodium',f:'NaCl',M:58.4,col:'#f4f4f4',sol:'rgba(200,220,240,.35)',rgb:'200,220,240'},{n:'glucose',f:'C₆H₁₂O₆',M:180.2,col:'#f6f1e4',sol:'rgba(220,220,200,.35)',rgb:'220,220,200'},{n:'permanganate de potassium',f:'KMnO₄',M:158.0,col:'rgba(110,20,110,.9)',sol:'rgba(150,40,160,.45)',rgb:'150,40,160'}];
const STEPS={dil:['Verser un peu de solution mère dans un bécher.','Prélever avec la pipette jaugée munie de la propipette, un peu au-dessus du trait.','Ajuster le bas du ménisque sur le trait de jauge.','Vider la pipette dans la fiole jaugée.','Ajouter de l’eau distillée aux trois quarts environ.','Boucher, agiter, puis compléter au trait de jauge.','Boucher et retourner plusieurs fois pour homogénéiser.'],
 diss:['Poser la coupelle sur la balance et appuyer sur TARE.','Peser le solide avec la spatule.','Verser le solide dans la fiole par l’entonnoir.','Rincer la coupelle et l’entonnoir à l’eau distillée, au-dessus de la fiole.','Remplir aux deux tiers d’eau distillée et retirer l’entonnoir.','Boucher, agiter jusqu’à dissolution, puis compléter au trait de jauge.','Boucher et retourner plusieurs fois pour homogénéiser.']};
const rnd=a=>a[Math.floor(Math.random()*a.length)];
function mission(){const r=Math.random();
  if(r<.6){const pairs=[];for(const p of PIP)for(const f of FIO){const F=f/p;if(Number.isInteger(F)&&F>=2&&F<=50)pairs.push([p,f,F])}
    const [p,f,F]=rnd(pairs),C0=rnd([0.100,0.200,0.0500,1.00,0.500]),free=Math.random()<.35;
    return{type:'dil',V0:p,V1:f,F,C0,C1:C0/F,free}}
  const S=rnd(SOL),V=rnd([50,100,200,250]),C=rnd([0.0500,0.100,0.200,0.0200]);return{type:'diss',S,V,C,m:C*V/1000*S.M}}
const sci=x=>{if(x>=.1)return fr(x,x>=1?2:3);const e=Math.floor(Math.log10(x)),m=x/10**e;return fr(m,2)+'×10'+String(e).split('').map(c=>'⁰¹²³⁴⁵⁶⁷⁸⁹'[c]||(c==='-'?'⁻':c)).join('')};

document.documentElement.style.setProperty('--acc','var(--ece)');
document.body.innerHTML=`<div class="app"><header class="top"><a class="home" href="gestes.html">← Gestes du labo</a><span class="chip num">⚗</span><div class="ttl"><small>Boîte à outils · Atelier</small><b>Atelier verrerie</b></div>
<nav class="wins"><span class="score" id="sc"></span><button id="bNew" class="ghost">Nouvelle mission</button></nav></header>
<main class="panel on"><div class="stagebox"><svg viewBox="0 0 600 420" role="img" aria-label="Paillasse"></svg><div class="shelf" hidden></div></div>
<div class="side"><p class="kick" id="kick"></p><ul class="steps"><li></li><li></li><li></li></ul><h2 id="h"></h2><div class="scroll" id="body"></div>
<div class="ctrl"><button class="b-hint" id="bHint">Coup de pouce</button><button class="b-go pri" id="bGo" style="margin-left:auto">Valider</button></div></div></main></div>`;
const $=s=>document.querySelector(s),svg=$('svg'),shelf=$('.shelf');
let M,phase,chosen,picked,errs,hintN,anim=null,frameFn=()=> '',stats=st.get('stats',{done:0,perfect:0,streak:0,best:0});
const showScore=()=>$('#sc').innerHTML=`Missions réussies : <b>${stats.done}</b> · sans faute : <b>${stats.perfect}</b> · série : <b>${stats.streak}</b>`;
const fb=(t,ok)=>{const e=$('#fb');e.innerHTML=t;e.className='fb '+(ok?'ok':'ko')};
const opts=()=>M.type==='dil'?{V0:phase<2&&M.free?'? mL':vol(M.V0),V1:phase<2&&M.free?'? mL':vol(M.V1),F:String(M.F),C0:sci(M.C0)+' mol/L',C1:sci(M.C1)+' mol/L'}:{m:fr(M.m,2)+' g',V:vol(M.V),C:sci(M.C)+' mol/L',n:sci(M.C*M.V/1000)+' mol',col:M.S.col,sol:M.S.sol,rgb:M.S.rgb};
const scene=t=>M.type==='dil'?dil(t,opts()):diss(t,opts());
function task(){return M.type==='dil'?(M.free?`<p>On dispose d’une solution mère S₀ à C₀ = ${sci(M.C0)} mol/L.</p><p><b>Mission :</b> préparer une solution fille à <b>C₁ = ${sci(M.C1)} mol/L</b>. Tu choisis toi-même le volume que tu prépares.</p>`
  :`<p>On dispose d’une solution mère S₀ à C₀ = ${sci(M.C0)} mol/L.</p><p><b>Mission :</b> préparer <b>${vol(M.V1)}</b> de solution fille à C₁ = ${sci(M.C1)} mol/L.</p>`)
  :`<p><b>Mission :</b> préparer <b>${vol(M.V)}</b> de solution de ${M.S.n} (${M.S.f}) à <b>C = ${sci(M.C)} mol/L</b> à partir du solide.</p><p class="small">M(${M.S.f}) = ${fr(M.S.M,1)} g/mol</p>`}
function start(){M=mission();phase=0;chosen=[];picked=[];errs=0;hintN=0;render()}
function render(){const steps=document.querySelectorAll('.steps li');steps.forEach((l,i)=>l.className=i<phase?'done':i===phase?'cur':'');
  $('#kick').textContent=(M.type==='dil'?'Dilution':'Dissolution')+' · étape '+(phase+1)+' / 3';shelf.hidden=phase!==1;svg.style.visibility=phase===1?'hidden':'visible';
  let b=task();const go=$('#bGo');go.disabled=false;
  if(phase===0){if(M.type==='dil'&&M.free){$('#h').textContent='Le facteur de dilution';b+=`<div class="q"><p class="lab">Quel est le facteur de dilution F ?</p><div class="row"><input type="text" inputmode="decimal" class="ans" aria-label="F"></div></div>`}
    else if(M.type==='dil'){$('#h').textContent='Le volume à prélever';b+=`<div class="q"><p class="lab">Quel volume V₀ de solution mère faut-il prélever ?</p><div class="row"><input type="text" inputmode="decimal" class="ans" aria-label="V0"><span>mL</span></div></div>`}
    else{$('#h').textContent='La masse à peser';b+=`<div class="q"><p class="lab">Quelle masse m de solide faut-il peser ?</p><div class="row"><input type="text" inputmode="decimal" class="ans" aria-label="m"><span>g</span></div></div>`}
    go.textContent='Valider';frameFn=()=>scene(0)}
  if(phase===1){$('#h').textContent='Choisis ta verrerie';b+=`<div class="q"><p class="lab">Pose sur la paillasse <b>exactement</b> ce qu’il faut, ni plus ni moins.</p><p class="small" id="mc"></p></div>`;go.textContent='Vérifier mon choix';shelfHTML()}
  if(phase===2){$('#h').textContent='Les gestes, dans l’ordre';const S=STEPS[M.type];const ord=S.map((_,j)=>j).sort(()=>Math.random()-.5);
    b+=`<div class="q"><p class="lab">Clique sur les gestes dans l’ordre : chacun est joué en vidéo.</p><div class="order">${ord.map(j=>`<button data-j="${j}">${S[j].replace('la pipette jaugée','la pipette jaugée de '+(M.V0?vol(M.V0):'')).replace('le solide avec',''+(M.m?fr(M.m,2)+' g de solide':'le solide')+' avec')}</button>`).join('')}</div></div>`;go.textContent='Mission suivante ▶';go.disabled=true;frameFn=()=>scene(.999)}
  if(phase===3){$('#h').textContent='Mission accomplie !';b+=`<div class="q"><p class="lab">${errs?'Réussi avec '+errs+' erreur'+(errs>1?'s':'')+'.':'Sans aucune erreur, bravo !'}</p><p>${M.type==='dil'?'Verrerie : pipette jaugée de '+vol(M.V0)+' et fiole jaugée de '+vol(M.V1)+'.':'Masse pesée : '+fr(M.m,2)+' g dans une fiole jaugée de '+vol(M.V)+'.'}</p></div>`;go.textContent='Mission suivante ▶';frameFn=()=>scene(7.999)}
  b+=`<p class="fb" id="fb" aria-live="polite"></p><div id="hints"></div>`;$('#body').innerHTML=b;
  if(phase===2)document.querySelectorAll('.order button').forEach(bt=>bt.onclick=()=>order(bt));
  $('#bHint').style.display=phase===3?'none':''}
function hint(){const H=phase===0?(M.type==='dil'?(M.free?['F = C₀ / C₁.']:['F = C₀ / C₁ puis V₀ = V₁ / F.','C₀ V₀ = C₁ V₁ (conservation de la quantité de matière).']):['n = C × V (V en L).','m = n × M.']):
  phase===1?(M.type==='dil'?['Il faut une pipette jaugée et une fiole jaugée dont les volumes sont dans le rapport F = '+M.F+'.','Sans oublier : propipette, bécher, pissette.']:['Pour peser : balance, coupelle, spatule. Pour transférer : entonnoir.','Une fiole jaugée de '+vol(M.V)+' et une pissette.']):['Pense à l’ordre logique : prélever ou peser, transférer, ajouter de l’eau, compléter, homogénéiser.'];
  if(hintN<H.length){$('#hints').insertAdjacentHTML('beforeend',`<p class="hint on"><b>Coup de pouce : </b>${H[hintN++]}</p>`)}}
function shelfHTML(){shelf.innerHTML=`<div class="shh"><b>Étagère</b><span class="small">Clique pour poser ou reprendre un objet</span></div><div class="shg">${SH.map(m=>`<button class="it${chosen.includes(m.id)?' on':''}" data-id="${m.id}" aria-pressed="${chosen.includes(m.id)}"><svg viewBox="0 0 70 70" aria-hidden="true">${ICON[m.icon]||''}</svg><span>${m.name}</span></button>`).join('')}</div><div class="bench"><b>Ma paillasse</b><div class="bl"></div></div>`;
  shelf.querySelectorAll('.it').forEach(b=>b.onclick=()=>{const id=b.dataset.id,i=chosen.indexOf(id);if(i<0)chosen.push(id);else chosen.splice(i,1);b.classList.toggle('on',i<0);b.classList.remove('bad');b.setAttribute('aria-pressed',i<0);bench()});bench()}
function bench(){shelf.querySelector('.bl').innerHTML=chosen.length?chosen.map(id=>`<span class="tag"><svg viewBox="0 0 70 70" aria-hidden="true">${ICON[BY[id].icon]}</svg>${BY[id].name}</span>`).join(''):'<span class="small">Rien pour l’instant.</span>';const mc=$('#mc');if(mc)mc.textContent=chosen.length+' objet(s) sur la paillasse.'}
function checkMat(){const C=chosen.map(id=>BY[id]),k=t=>C.filter(x=>x.k===t),msg=[],bad=[];
  const why={pg:'une pipette graduée est moins précise qu’une pipette jaugée pour un volume fixe.',ep:'une éprouvette est trop imprécise pour préparer une solution de concentration précise.',er:'un erlenmeyer n’est pas un récipient de mesure précis.',bu:'la burette sert aux titrages.',
   ba:'pas de pesée dans une dilution.',sp:'pas de solide à prélever dans une dilution.',co:'pas de pesée dans une dilution.',en:'inutile pour une dilution : la pipette se vide directement dans la fiole.',pj:'pas de prélèvement de liquide dans une dissolution.',pp:'pas de pipette, donc pas de propipette.',be:'inutile ici : on pèse directement dans la coupelle.'};
  const flag=(x,t)=>{bad.push(x.id);msg.push(`✗ <b>${x.name}</b> : ${t}`)};
  if(M.type==='dil'){
    for(const x of C)if(['pg','ep','er','bu','ba','sp','co','en'].includes(x.k))flag(x,why[x.k]);
    const P=k('pj'),F=k('fj');
    if(P.length>1)P.slice(1).forEach(x=>flag(x,'une seule pipette jaugée suffit.'));if(F.length>1)F.slice(1).forEach(x=>flag(x,'une seule fiole jaugée suffit.'));
    if(P.length===1&&F.length===1){const r=F[0].v/P[0].v;if(Math.abs(r-M.F)>1e-9){flag(P[0],`avec la fiole de ${vol(F[0].v)}, cette pipette donne un facteur ${fr(r,r%1?1:0)} et non ${M.F}.`)}
      else if(!M.free&&F[0].v!==M.V1)flag(F[0],`la mission demande ${vol(M.V1)} de solution.`)}
    if(!P.length)msg.push('Il manque l’instrument pour prélever <b>précisément</b> la solution mère.');if(!F.length)msg.push('Il manque le récipient où préparer la solution fille à un volume <b>précis</b>.');
    if(!k('pp').length)msg.push('On ne pipette jamais à la bouche : il manque un accessoire.');if(!k('be').length)msg.push('On ne pipette pas directement dans le flacon : il manque un récipient intermédiaire.');if(!k('pi').length)msg.push('Il manque de quoi ajouter l’eau distillée.');
    if(k('be').length>1)k('be').slice(1).forEach(x=>flag(x,'un seul bécher suffit.'))}
  else{for(const x of C)if(['pg','ep','er','bu','pj','pp','be'].includes(x.k))flag(x,why[x.k]);
    const F=k('fj');if(F.length>1)F.slice(1).forEach(x=>flag(x,'une seule fiole jaugée suffit.'));if(F.length===1&&F[0].v!==M.V)flag(F[0],`la mission demande ${vol(M.V)} de solution.`);
    if(!F.length)msg.push('Il manque le récipient de volume précis.');for(const[t,n]of[['ba','pour mesurer la masse'],['co','pour poser le solide pendant la pesée'],['sp','pour prélever le solide'],['en','pour verser le solide dans la fiole sans en perdre'],['pi','pour ajouter l’eau distillée']])if(!k(t).length)msg.push('Il manque un objet '+n+'.')}
  shelf.querySelectorAll('.it').forEach(b=>b.classList.toggle('bad',bad.includes(b.dataset.id)));
  if(!msg.length){fb('Paillasse parfaite !',true);if(M.type==='dil'&&M.free){const P=k('pj')[0],F=k('fj')[0];M.V0=P.v;M.V1=F.v}phase=2;setTimeout(render,700);return}
  errs++;fb(msg.slice(0,3).map(m=>`<span class="why">${m}</span>`).join(''),false)}
function order(bt){const j=+bt.dataset.j;if(anim)return;if(j===picked.length){picked.push(j);bt.classList.add('done');bt.disabled=true;fb('Bien !',true);const ph=j+1;anim={t:0,dur:3.2,ph};
  if(picked.length===STEPS[M.type].length){stats.done++;if(!errs){stats.perfect++;stats.streak++;stats.best=Math.max(stats.best,stats.streak)}else stats.streak=0;st.set('stats',stats);showScore();setTimeout(()=>{phase=3;render()},3400)}}
  else{errs++;fb(j>picked.length?'Pas encore : un geste doit être fait avant celui-ci.':'Déjà fait.',false)}}
$('#bHint').onclick=hint;$('#bNew').onclick=start;
$('#bGo').onclick=()=>{if(phase===0){const v=num(($('.ans')||{}).value);if(!isFinite(v)){fb('Écris un nombre.',false);return}const a=M.type==='dil'?(M.free?M.F:M.V0):M.m;
    if(Math.abs(v-a)/a<=.02){fb('Exact !',true);phase=1;setTimeout(render,600)}else{errs++;fb('Pas encore : ta valeur est trop '+(v>a?'grande':'petite')+'.',false);if(!hintN)hint()}}
  else if(phase===1)checkMat();else if(phase>=2)start()};
showScore();start();window.__AT={get M(){return M},get phase(){return phase}};
let last=performance.now(),shown='';(function loop(now){const dt=Math.min(.05,(now-last)/1000);last=now;let h;
  if(anim){anim.t+=dt;const p=Math.min(1,anim.t/anim.dur);h=scene(anim.ph+p*.999);if(p>=1)anim=null}else h=phase===2?scene(picked.length?picked.length+.999:0):frameFn();
  if(h!==shown&&!(phase===1)){svg.innerHTML=h;shown=h}requestAnimationFrame(loop)})(last);
}
