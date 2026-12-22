{
const esc=s=>String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;');
const num=s=>{let t=String(s).replace(/\s/g,'').replace(',','.').replace(/[⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺]/g,c=>'0123456789-+'['⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺'.indexOf(c)]).replace(/−/g,'-');t=t.replace(/[×x*·]10\^?\(?([+-]?\d+)\)?$/i,'e$1');return parseFloat(t)};
const fr=(x,d)=>x.toFixed(d).replace('.',',');
const store=k=>({get(n,d){try{const v=localStorage.getItem(k+'.'+n);return v==null?d:JSON.parse(v)}catch(e){return d}},set(n,v){try{localStorage.setItem(k+'.'+n,JSON.stringify(v))}catch(e){}}});
window.SCI=(x,n=2)=>{if(!x)return '0';const e=Math.floor(Math.log10(Math.abs(x))+1e-9),m=x/10**e;return (m.toFixed(n-1)).replace('.',',')+'×10'+String(e).split('').map(c=>'⁰¹²³⁴⁵⁶⁷⁸⁹'[c]||(c==='-'?'⁻':c)).join('')};
window.RND=(a,b,d=0)=>{const k=10**d;return Math.round((a+Math.random()*(b-a))*k)/k};window.PICK=a=>a[Math.floor(Math.random()*a.length)];window.FR=(x,d)=>(Math.abs(x)<.5*10**-d?0:x).toFixed(d).replace('.',',').replace('-','−');
window.Chap=function(CH){
  document.documentElement.style.setProperty('--acc',`var(--${CH.theme})`);
  const st=store('chap.'+CH.num);
  document.body.innerHTML=`<div class="app"><header class="top"><a class="home" href="../index.html${CH.level?'#'+CH.level:'#terminale'}">← Chapitres</a><span class="chip num">${CH.chip||CH.num}</span><div class="ttl"><small>${CH.sub||CH.themeName+' · Chapitre '+CH.num}</small><b>${CH.title}</b></div>
  <nav class="tabs" role="tablist">${CH.tabs.map((t,i)=>`<button role="tab" id="tab${i}" aria-selected="${i===0}">${t.label}</button>`).join('')}</nav></header>
  <main id="main">${CH.tabs.map((t,i)=>`<section class="panel${i===0?' on':''}" id="pan${i}" role="tabpanel"></section>`).join('')}</main></div>`;
  let active=0;const players=[];
  CH.tabs.forEach((t,i)=>{const P=document.getElementById('pan'+i);const mk=()=>t.type==='slides'?slides(P,t,i):t.type==='exo'?exo(P,t,i):t.type==='bench'?Bench(P,t):t.type==='manip'?Manip(P,t.def):labs(P,t);try{players[i]=mk()}catch(e){console.error(e);try{localStorage.removeItem('chap.'+CH.num+'.exov'+i);localStorage.removeItem('chap.'+CH.num+'.exo'+i)}catch(_){}P.innerHTML='';try{players[i]=mk()}catch(e2){console.error(e2);P.innerHTML='<p style="padding:20px">Cet onglet n’a pas pu s’afficher. Recharge la page.</p>'}}});
  const go=i=>{active=i;CH.tabs.forEach((_,k)=>{document.getElementById('tab'+k).setAttribute('aria-selected',k===i);document.getElementById('pan'+k).classList.toggle('on',k===i)});players[i]&&players[i].enter&&players[i].enter();try{history.replaceState(null,'','#'+CH.tabs[i].id)}catch(e){}};
  CH.tabs.forEach((_,i)=>document.getElementById('tab'+i).onclick=()=>go(i));
  const h=location.hash.slice(1),hi=CH.tabs.findIndex(t=>t.id===h);if(hi>0)go(hi);
  let last=performance.now();(function loop(now){const dt=Math.min(.05,(now-last)/1000);last=now;try{players[active]&&players[active].tick&&players[active].tick(dt)}catch(e){console.error(e)}requestAnimationFrame(loop)})(last);

  /* ---------- diaporama animé ---------- */
  function slides(P,T,ti){
    P.innerHTML=`<div class="stagebox"><svg viewBox="0 0 600 420" role="img" aria-label="Animation"></svg></div><div class="side"><p class="kick"></p><h2></h2><div class="scroll"></div><div class="bar"><i></i></div>
    <div class="ctrl"><div class="dots">${T.slides.map((_,k)=>`<i data-k="${k}" title="Étape ${k+1}"></i>`).join('')}</div><button class="b-prev" aria-label="Étape précédente">◀</button><button class="b-play">Pause</button><button class="b-next pri">Suivant ▶</button></div></div>`;
    const svg=P.querySelector('svg'),q=s=>P.querySelector(s);let k=0,p=0,play=true;
    function show(n){k=Math.max(0,Math.min(T.slides.length-1,n));p=0;play=true;const S=T.slides[k];q('.kick').textContent=(T.kick||'')+' · étape '+(k+1)+' / '+T.slides.length;q('h2').innerHTML=S.title;q('.scroll').innerHTML=S.html;
      P.querySelectorAll('.dots i').forEach((d,j)=>{d.className=j===k?'on':j<k?'done':''});q('.b-next').textContent=k===T.slides.length-1?'Revoir depuis le début':'Suivant ▶';q('.b-play').textContent='Pause'}
    q('.b-prev').onclick=()=>show(k-1);q('.b-next').onclick=()=>show(k===T.slides.length-1?0:k+1);q('.b-play').onclick=()=>{if(p>=1){p=0;play=true}else play=!play;q('.b-play').textContent=play?'Pause':(p>=1?'Rejouer':'Lecture')};
    P.querySelectorAll('.dots i').forEach(d=>d.onclick=()=>show(+d.dataset.k));
    show(0);
    return{enter(){},tick(dt){const S=T.slides[k];if(play){p=Math.min(1,p+dt/(S.dur||6));if(p>=1){play=false;q('.b-play').textContent='Rejouer'}}svg.innerHTML=S.frame(p);q('.bar i').style.width=(p*100)+'%'}}}

  /* ---------- exercice de laboratoire guidé ---------- */
  function exo(P,T,ti){
    P.innerHTML=`<div class="stagebox"><svg viewBox="0 0 600 420" role="img" aria-label="Paillasse de l’exercice"></svg></div><div class="side"><p class="kick"></p><ul class="steps">${T.stages.map(()=>'<li></li>').join('')}</ul><h2></h2><div class="scroll"></div>
    <div class="ctrl"><button class="b-hint">Coup de pouce</button><button class="b-restart">Recommencer</button>${T.vars?'<button class="b-new ghost" style="margin-right:auto">🎲 Nouvelles valeurs</button>':'<span style="margin-right:auto"></span>'}<button class="b-go pri">Valider</button></div></div>`;
    const svg=P.querySelector('svg'),q=s=>P.querySelector(s);let V=T.vars?(()=>{const G=T.vars(),S=st.get('exov'+ti,null);return S&&typeof S==='object'&&Object.keys(G).every(q=>q in S&&typeof S[q]===typeof G[q])?S:G})():{};const newV=()=>{if(T.vars){V=T.vars();st.set('exov'+ti,V)}};if(T.vars)st.set('exov'+ti,V);(window.__EXOV=window.__EXOV||{})[ti]=()=>V;const val=x=>typeof x==='function'?x(V):x;let k=st.get('exo'+ti,0),solved=false,hints=0,ap=0,anim=false,picked=[],ctx={};
    if(k>=T.stages.length)k=T.stages.length-1;
    function render(){const S=T.stages[k];solved=false;hints=0;ap=0;anim=false;picked=[];
      q('.kick').textContent=(T.kick||'Exercice')+' · étape '+(k+1)+' / '+T.stages.length;q('h2').innerHTML=val(S.title);
      P.querySelectorAll('.steps li').forEach((l,j)=>l.className=j<k?'done':j===k?'cur':'');
      const H0=val(S.html)||'';let body=(k>0&&S.kind!=='end'&&T.consigne!==false&&!/rappel/.test(H0)?`<details class="rappel" open><summary>Rappel de la consigne</summary>${val(T.consigne)||val(T.stages[0].html)||''}</details>`:'')+`<div>${H0}</div>`;
      if(S.kind==='num')body+=`<div class="q"><p class="lab">${val(S.q)}</p><div class="row"><input type="text" inputmode="decimal" class="ans" aria-label="Réponse"><span>${val(S.u)||''}</span></div></div>`;
      if(S.kind==='choice')body+=`<div class="q"><p class="lab">${val(S.q)}</p>${val(S.opts).map((o,j)=>`<label class="opt"><input type="radio" name="c${ti}" value="${j}"><span>${o}</span></label>`).join('')}</div>`;
      if(S.kind==='mat')body+=`<div class="q"><p class="lab">${val(S.q)}</p><div class="mat">${val(S.items).map((it,j)=>`<label><input type="checkbox" value="${j}">${it.icon?`<svg viewBox="0 0 70 70">${it.icon}</svg>`:''}<span>${it.name}</span></label>`).join('')}</div></div>`;
      if(S.kind==='order'){ctx.order=val(S.steps).map((s,j)=>j).sort(()=>Math.random()-.5);body+=`<div class="q"><p class="lab">${val(S.q)}</p><div class="order">${ctx.order.map(j=>`<button data-j="${j}">${val(S.steps)[j]}</button>`).join('')}</div></div>`}
      if(S.kind==='do')body+=`<div class="q"><p class="lab">${S.q||'Regarde la manipulation se dérouler.'}</p></div>`;
      if(S.kind==='end')body+=val(S.end)||'';
      body+=`<p class="fb" aria-live="polite"></p>${(val(S.hints)||[]).map((h,j)=>`<p class="hint" data-h="${j}"><b>Coup de pouce : </b>${h}</p>`).join('')}`;
      q('.scroll').innerHTML=body;q('.scroll').scrollTop=0;
      q('.b-hint').style.display=(val(S.hints)||[]).length?'':'none';q('.b-go').textContent=S.kind==='do'?'Lancer la manipulation':S.kind==='end'?'Terminer':S.kind==='order'?'Continuer':'Valider';q('.b-go').disabled=S.kind==='order';
      if(S.kind==='order')P.querySelectorAll('.order button').forEach(b=>b.onclick=()=>{const j=+b.dataset.j;if(j===picked.length){picked.push(j);b.classList.add('done');b.disabled=true;fb('Bien !',true);if(picked.length===val(S.steps).length)win()}else fb(S.wrong?S.wrong(picked.length,j,V):'Pas encore cette étape : réfléchis à ce qui doit être fait avant.',false)});
      if(S.kind==='end'){win(true)}}
    function fb(t,ok){const e=q('.fb');if(/<\/?(b|sub|sup)>/.test(t)&&!/<(?!\/?(b|sub|sup)>)/.test(t))e.innerHTML=t;else e.textContent=t;e.className='fb '+(ok?'ok':'ko')}
    function win(silent){solved=true;const S=T.stages[k];if(!silent)fb(val(S.ok)||'Bravo, c’est juste !',true);st.set('exo'+ti,Math.max(st.get('exo'+ti,0),k+1));q('.b-go').disabled=false;q('.b-go').textContent=k<T.stages.length-1?'Continuer ▶':'Recommencer l’exercice';P.querySelectorAll('.steps li')[k].className='done'}
    q('.b-hint').onclick=()=>{const hs=P.querySelectorAll('.hint');if(hints<hs.length)hs[hints++].classList.add('on')};
    q('.b-restart').onclick=()=>{k=0;st.set('exo'+ti,0);newV();render()};if(q('.b-new'))q('.b-new').onclick=()=>{k=0;st.set('exo'+ti,0);newV();render()};
    q('.b-go').onclick=()=>{const S=T.stages[k];if(solved){if(k<T.stages.length-1){k++;render()}else{k=0;render()}return}
      if(S.kind==='num'){const v=num(q('.ans').value);if(!isFinite(v)){fb('Écris un nombre (la virgule est acceptée).',false);return}const A=val(S.a);const e=A?(v-A)/A:v;if(A?Math.abs(e)<=S.tol:Math.abs(v)<=(S.atol||1e-9))win();else{fb((S.ko&&S.ko(v,V))||(window.DIAG&&DIAG(v,A,{tol:S.tol,u:val(S.u)}))||('Pas encore : ta valeur est trop '+(e>0?'grande':'petite')+'.'),false);if(hints===0)q('.b-hint').onclick()}}
      if(S.kind==='choice'){const r=P.querySelector(`input[name=c${ti}]:checked`);if(!r){fb('Choisis une réponse.',false);return}if(+r.value===val(S.a))win();else{fb((val(S.why)&&val(S.why)[+r.value])||'Non, relis bien la question.',false)}}
      if(S.kind==='mat'){const sel=[...P.querySelectorAll('.mat input:checked')].map(i=>+i.value);const IT=val(S.items),bad=sel.filter(j=>!IT[j].good),miss=IT.map((it,j)=>it.good&&!sel.includes(j)?j:-1).filter(j=>j>=0);
        if(!bad.length&&!miss.length)win();else fb(bad.length?IT[bad[0]].name+' : '+IT[bad[0]].why:'Il manque encore '+miss.length+' élément(s) indispensable(s).',false)}
      if(S.kind==='do'){anim=true;ap=0;q('.b-go').disabled=true;fb('Manipulation en cours…',true)}
      if(S.kind==='end'){k=0;st.set('exo'+ti,0);newV();render()}};
    render();
    return{enter(){},tick(dt){const S=T.stages[k];if(anim){ap=Math.min(1,ap+dt/(S.dur||6));if(ap>=1){anim=false;win()}}svg.innerHTML=S.frame?S.frame(S.kind==='do'?ap:(solved?1:0),ctx,V):''}}}

  /* ---------- labos ---------- */
  function labs(P,T){P.classList.add('labs');P.style.gridTemplateColumns='1fr';P.innerHTML=`<div class="side" style="overflow:auto"><p class="kick">${T.kick||''}</p><h2>${T.title||'Labos libres'}</h2><p>${T.html||''}</p><div class="cards">${T.items.map(it=>`<a class="lab-card" href="${it.href}"><b>${it.t}</b><small>${it.d}</small><span>${it.cta||"Ouvrir le labo"} →</span></a>`).join('')}</div></div>`;return{}}
};
}
