function open(i){const c=D[i];win.style.setProperty('--acc',`var(--${c.th})`);
 const E=s=>String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;'),T={apprendre:[],methodes:[],labo:[],simu:[],explic:[],entrainer:[]};
 const add=(t,tag,lab,url,off)=>T[t].push({tag,lab,url,off});
 const dl=d=>`docs/lire.html?f=${encodeURIComponent(d[1].replace(/^docs\//,''))}&t=${encodeURIComponent(d[0]==='Cours'?'Cours · chapitre '+c.n+' · '+c.t:d[0])}`;
 const lock=d=>d[2]&&new Date()<new Date(d[2].length>10?d[2]:d[2]+'T00:00:00')?'disponible le '+new Date(d[2].slice(0,10)+'T12:00:00').toLocaleDateString('fr-FR',{day:'numeric',month:'long'})+(d[2].length>10?' à '+(+d[2].slice(11,13))+' h'+(d[2].slice(14,16)!=='00'?d[2].slice(14,16):''):''):'';
 if(typeof vidn==='function'&&vidn(c))add('apprendre','Vidéo',`Rappels et cours en ${vidn(c)} vidéo${vidn(c)>1?'s':''}`,`videos/index.html#${VK[LV]}-${vidid(c)}`);
 if(typeof fln==='function'&&fln(c))add('apprendre','Flashcards',`Réviser l’essentiel en ${fln(c)} cartes`,`flash/index.html#${LV}-${vidid(c)}`);
 (c.docs||[]).forEach(d=>{const L=d[0],o=lock(d);let m;
  if(L==='Cours')add('apprendre','Cours','Cours du chapitre (PDF)',dl(d),o);
  else if(m=L.match(/^Fiche méthode ([\d.]+) : (?:Comment )?(.*?) ?\??$/))add('methodes','Fiche '+m[1],m[2].charAt(0).toUpperCase()+m[2].slice(1),dl(d),o);
  else if(m=L.match(/^Fiche(?: de cours)? : (.*)$/))add('apprendre','Fiche de cours',m[1],dl(d),o);
  else if(m=L.match(/^TP ?: ?(.*)$/))add('labo','TP',m[1],dl(d),o);
  else if(/^(DS|TD|Contrôle|Interro|Évaluation)/.test(L))add('entrainer',L.split(/[ ·]/)[0],L,dl(d),o);
  else add('apprendre','PDF',L,dl(d),o)});
 (c.acts||[]).forEach(x=>{if(x[0]==='manip')add('labo','Paillasse',x[1].replace('Paillasse : ',''),x[2]);else if(x[0]==='anim')add('labo','Animation',x[1].replace('Animation : ',''),x[2]);else add('entrainer','Exercice',x[1].replace('Entraîne-toi : ',''),x[2])});
 (c.labs||[]).forEach(l=>add('labo','Labo libre',l[0],l[1]));
 (c.py||[]).forEach(d=>{const m=d[0].match(/^(Animation|Explication|Programme) : (.*)$/)||[0,'Programme',d[0]];m[1]==='Explication'?add('explic','Explication',m[2],d[1]):add('simu',m[1],m[2],d[1])});
 (c.ece||[]).forEach(l=>add('entrainer','ECE',l[0],l[1]));
 const NOM={apprendre:'Apprendre',methodes:'Méthodes',labo:'Labo',simu:'Python · simu',explic:'Python · explications',entrainer:'S’entraîner'},K=Object.keys(T).filter(k=>T[k].length);
 let cur=null;try{cur=localStorage.getItem('onglet')}catch(e){}if(!K.includes(cur))cur=K[0];
 const tab=k=>{cur=k;try{localStorage.setItem('onglet',k)}catch(e){}win.querySelectorAll('.tab').forEach(b=>b.setAttribute('aria-selected',b.dataset.k===k));
  win.querySelector('.its').innerHTML=T[k].map(x=>x.off?`<span class="it off"><span class="tag">${E(x.tag)}</span><span class="lb">${E(x.lab)}<small>${x.off}</small></span></span>`:`<a class="it" href="${x.url}"><span class="tag">${E(x.tag)}</span><span class="lb">${E(x.lab)}</span></a>`).join('')};
 win.innerHTML=`<div class="head"><span class="n num">${c.n}</span><div><div class="th">${LN[LV]}${c.fam?' · '+c.fam.toUpperCase():''}${LV==='bts'||!TH[c.th]?'':' · '+TH[c.th]} · Chapitre ${c.n}</div><h2 id="wt">${c.t}</h2></div><button class="x" aria-label="Fermer">✕</button></div>`+
 (c.page?`<a class="item big" href="${c.page}">Cours animé <span>→</span></a>`:`<p class="soon">Cours animé et exercice de labo guidé : bientôt disponibles.</p>`)+
 (K.length?`<div class="tabs" role="tablist">${K.map(k=>`<button class="tab" role="tab" data-k="${k}">${NOM[k]} <b>${T[k].length}</b></button>`).join('')}</div><div class="its"></div>`:'');
 if(K.length){win.querySelectorAll('.tab').forEach(b=>b.onclick=()=>tab(b.dataset.k));tab(cur)}
 win.querySelector('.x').onclick=close;ov.classList.add('on');win.querySelector('a,button').focus()}
