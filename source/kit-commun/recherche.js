(function(){const q=document.getElementById('q'),R=document.getElementById('res');if(!q)return;
 const N=s=>String(s).normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase(),E=s=>String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;');
 const I=[];for(const l in DATA)DATA[l].forEach((c,i)=>{const w=`${LN[l]} · ch. ${c.fam?c.fam.toUpperCase()+' ':''}${c.n}`;
  I.push({t:c.t,w,k:'Chapitre',l,i});
  (c.docs||[]).forEach(d=>I.push({t:d[0]==='Cours'?'Cours · '+c.t:d[0],w,k:/^Fiche méthode/.test(d[0])?'Fiche méthode':/^Fiche/.test(d[0])?'Fiche de cours':/^TP/.test(d[0])?'TP':/^(DS|TD)/.test(d[0])?'DS':'PDF',u:`docs/lire.html?f=${encodeURIComponent(d[1].replace(/^docs\//,''))}&t=${encodeURIComponent(d[0])}`}));
  (c.acts||[]).forEach(x=>I.push({t:x[1],w,k:x[0]==='manip'?'Paillasse':x[0]==='anim'?'Animation':'Exercice',u:x[2]}));
  (c.labs||[]).forEach(x=>I.push({t:x[0],w,k:'Labo',u:x[1]}));(c.py||[]).forEach(x=>I.push({t:x[0],w,k:'Python',u:x[1]}));(c.ece||[]).forEach(x=>I.push({t:x[0],w,k:'ECE',u:x[1]}))});
 I.forEach(x=>x.n=N(x.t+' '+x.w));
 q.oninput=()=>{const m=N(q.value).split(/\s+/).filter(x=>x.length>1);if(!m.length){R.innerHTML='';R.hidden=true;return}
  const r=I.filter(x=>m.every(y=>x.n.includes(y))).slice(0,40);R.hidden=false;
  R.innerHTML=r.length?r.map((x,j)=>`<a class="rs" href="${x.u||'#'}" data-j="${j}"><span class="tag">${x.k}</span><span class="lb">${E(x.t)}<small>${E(x.w)}</small></span></a>`).join(''):'<p class="soon">Aucun résultat.</p>';
  R.querySelectorAll('a.rs').forEach(a=>{const x=r[+a.dataset.j];if(x.k==='Chapitre')a.onclick=e=>{e.preventDefault();render(x.l);open(x.i)}})};
 document.addEventListener('keydown',e=>{if(e.key==='Escape'&&!R.hidden){R.hidden=true}})})();
