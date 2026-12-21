{/* Seconde ch09 : partie « lentilles » reprise de la Première (sans la relation de conjugaison) + banc d'optique niveau Seconde */
const SAVE=window.CHAP;
//@include chapters_premiere/ch06.js
const L=window.CHAP;window.CHAP=SAVE;
const lensSlides=L.tabs.find(t=>t.id==='cours').slides.filter(s=>!/Conjugaison/.test(s.title));
const C=window.CHAP;const ci=C.tabs.findIndex(t=>t.id==='cours');
C.tabs.splice(ci+1,0,{id:'lentilles',label:'Les lentilles',type:'slides',kick:'Cours',slides:lensSlides});
const {t:T,ease,seg,lerp}=G;const fr=(x,d)=>x.toFixed(d).replace('.',',');
const DEFL={title:'Banc d’optique : distance focale et grandissement',kick:'Paillasse virtuelle · lentille convergente',
mission(){return{f:PICK([8,10,12.5,15,20])}},
init(){return{step:0,obj:'loin',OA:-60,E:30,ans:{}}},
missionHTML:M=>`<p><b>Mission 1 :</b> vise un objet très éloigné (le paysage par la fenêtre). Déplace l’écran jusqu’à une image <b>nette</b> : la distance lentille-écran est alors la distance focale f′.</p><p><b>Mission 2 :</b> utilise maintenant l’objet lumineux (lettre F de 2,0 cm). Place l’objet et l’écran pour obtenir une image nette <b>de même taille</b> que l’objet, renversée : mesure le grandissement.</p>`,
objs(){return[]},
img(S,M){if(S.obj==='loin')return{OAp:M.f,g:0};const OAp=1/(1/M.f+1/S.OA);return{OAp,g:OAp/S.OA}},
draw(S,M,E){const sc=4.2,o=250,ay=190;const {OAp,g}=DEFL.img(S,M);const blur=OAp>0?Math.min(50,Math.abs(S.E-OAp)*2.4):50;let s=`<rect x="0" y="320" width="600" height="18" rx="4" style="fill:var(--soft);stroke:var(--line)"/>`;
  for(let c=-80;c<=80;c+=10)s+=`<line x1="${o+c*sc}" x2="${o+c*sc}" y1="320" y2="${c%20?327:332}" style="stroke:var(--ink)"/>`+(c%20?'':T(o+c*sc,350,String(c),{s:10,c:'var(--mut)'}));s+=T(590,366,'cm',{s:10,c:'var(--mut)'});
  s+=`<line x1="${o}" x2="${o}" y1="${ay-90}" y2="${ay+90}" style="stroke:var(--acc);stroke-width:3"/><path d="M${o-8} ${ay-80} L${o} ${ay-92} L${o+8} ${ay-80} M${o-8} ${ay+80} L${o} ${ay+92} L${o+8} ${ay+80}" style="fill:none;stroke:var(--acc);stroke-width:3"/>`+T(o,ay-100,'lentille',{s:12,b:1});
  if(S.obj==='loin')s+=T(40,ay,'⟵ paysage',{s:14,b:1})+`<path d="M10 ${ay-40} L50 ${ay-70} L80 ${ay-35} L110 ${ay-60} L140 ${ay-40}" style="fill:none;stroke:var(--matiere);stroke-width:3"/>`;
  else{const x=o+S.OA*sc;s+=`<rect x="${x-10}" y="${ay-30}" width="20" height="60" style="fill:#333"/>`+T(x,ay-22,'F',{s:16,b:1,c:'#ffe27a'})+T(x,ay+50,'objet',{s:12})}
  const ex=o+S.E*sc;s+=`<rect x="${ex}" y="${ay-80}" width="8" height="160" style="fill:#eee;stroke:var(--ink)"/>`+T(ex+4,ay-90,'écran',{s:12,b:1});
  s+=`<rect x="440" y="20" width="150" height="130" rx="8" style="fill:#fff;stroke:var(--ink)"/>`+T(515,40,'sur l’écran',{s:12,c:'var(--mut)'});s+=`<defs><filter id="bl"><feGaussianBlur stdDeviation="${(blur/6).toFixed(1)}"/></filter></defs>`;
  if(OAp>0){if(S.obj==='loin')s+=`<g filter="url(#bl)"><path d="M460 110 L490 130 L515 100 L545 125 L575 110" style="fill:none;stroke:var(--matiere);stroke-width:3" transform="rotate(180 515 115)"/></g>`;
   else{const h=Math.min(60,Math.abs(g)*30);s+=`<g filter="url(#bl)" transform="translate(515 95) scale(${(h/30).toFixed(2)}) rotate(180)"><text x="0" y="10" style="font:bold 30px Arial;fill:#d4a800;text-anchor:middle">F</text></g>`}}
  s+=T(250,40,'OA = '+(S.obj==='loin'?'très loin':fr(-S.OA,1)+' cm'),{s:14,b:1})+T(250,62,'OA′ = '+fr(S.E,1)+' cm',{s:14,b:1});if(S.ans.f)s+=T(250,300,'f′ trouvée : '+fr(M.f,1)+' cm',{s:13,b:1,c:'var(--matiere)'});return s},
controls(S,M){return[{label:'Écran',items:[{t:'← 1 cm',a:'e-1'},{t:'← 0,5',a:'e-.5'},{t:'0,5 →',a:'e.5'},{t:'1 cm →',a:'e1'}]},{label:'Objet',items:[{t:S.obj==='loin'?'Prendre la lettre F':'Viser le paysage',a:'obj'},{t:'← 1 cm',a:'o-1'},{t:'1 cm →',a:'o1'}]},{label:'Résultats',items:[{inp:'f',ph:'f′ =',u:'cm'},{t:'Valider f′',a:'vf'},{inp:'g',ph:'γ =',u:''},{t:'Valider γ',a:'vg'}]}]},
act(a,S,M,E){if(a[0]==='e'){S.E=Math.max(2,Math.min(80,Math.round((S.E+parseFloat(a.slice(1)))*10)/10));return true}if(a==='obj'){S.obj=S.obj==='loin'?'F':'loin';return true}
  if(a[0]==='o'){S.OA=Math.max(-80,Math.min(-2,S.OA+parseFloat(a.slice(1))));return true}
  if(a==='vf'){if(S.obj!=='loin')return E.say('Pour trouver f′, vise d’abord un objet très éloigné.');if(Math.abs(S.E-M.f)>.6)return E.err('L’image n’est pas nette : déplace l’écran.','net');const f=E.inp('f');if(!E.cmp(f,M.f,!(Math.abs(f-M.f)>.6)))return E.err('Lis la distance lentille-écran sur la règle.','f');S.ans.f=true;return E.ok('Bravo : f′ = '+fr(M.f,1)+' cm. Passe à la mission 2 avec la lettre F.')}
  if(a==='vg'){if(S.obj==='loin')return E.say('Prends la lettre F comme objet.');const {OAp,g}=DEFL.img(S,M);if(OAp<=0||Math.abs(S.E-OAp)>.8)return E.err('L’image n’est pas nette sur l’écran.','net2');if(Math.abs(Math.abs(g)-1)>.06)return E.err('L’image n’a pas la même taille que l’objet : déplace l’objet (puis l’écran).','taille');const gi=E.inp('g');if(!E.cmp(gi,g,!(Math.abs(gi-g)>.08)))return E.err('γ = A′B′ / AB, négatif car l’image est renversée.','g');S.ans.g=true;return E.ok('Bravo : γ ≈ −1 lorsque l’objet est à 2f′ de la lentille.')}},
hint(S,M){if(!S.ans.f)return S.obj==='loin'?'Déplace l’écran jusqu’à ce que le paysage soit net.':'Clique sur « Viser le paysage ».';return 'Image de même taille : essaie OA = 2 × f′, puis cherche l’image nette.'},
bilan(S,M,E){return{items:[[!!S.ans.f,'Distance focale mesurée','f′ = '+fr(M.f,1)+' cm'],[!!S.ans.g,'Image de même taille obtenue','γ = −1, objet à 2f′']],html:'<p class="small">Une image réelle est toujours renversée : le grandissement est négatif.</p>'}},
demo:[['f',(S,M)=>{S.E=M.f}],['i','f',(S,M)=>fr(M.f,1)],['a','vf'],['a','obj'],['f',(S,M)=>{S.OA=-2*M.f;S.E=2*M.f}],['i','g',()=>'-1'],['a','vg']]};
const pi=C.tabs.findIndex(t=>t.id==='paillasse');C.tabs.splice(pi+1,0,{id:'banc',label:'Banc d’optique 🖐',type:'manip',def:DEFL});
}
{/* Seconde ch09 : spectres d'étoiles (TP 20 du professeur) */
//@include tpkit.js
const RAIES={H:[410,434,486,656],He:[447,502,588,668],Na:[589,590],Ca:[393,397,423],Fe:[438,496,527]};
const X=l=>60+(l-380)/(720-380)*480,hue=l=>l<440?270-(l-380)*1.2:l<490?200-(l-440)*1.4:l<580?130-(l-490)*.95:l<645?45-(l-580)*.6:0;
const band=(y,lines,lab,abs)=>{let s=abs?'':`<rect x="${X(380)}" y="${y}" width="${X(720)-X(380)}" height="34" style="fill:#111"/>`;if(abs)for(let l=380;l<720;l+=4)s+=`<rect x="${X(l)}" y="${y}" width="${480/85+.5}" height="34" style="fill:${abs?`hsl(${hue(l)},85%,55%)`:'#111'}"/>`;lines.forEach(l=>s+=`<rect x="${X(l)-1.5}" y="${y}" width="3" height="34" style="fill:${abs?'#111':`hsl(${hue(l)},90%,60%)`}"/>`);return s+T(52,y+22,lab,{s:13,b:1,a:'end'})};
ADD('etoiles','Spectres d’étoiles',{title:'Identifier les éléments présents dans une étoile',kick:'Paillasse virtuelle · spectroscope',
mission(){const el=SHUF(Object.keys(RAIES)).slice(0,PICK([2,3]));return{el}},init(){return{ch:[],ans:null}},
missionHTML:()=>`<p><b>Mission :</b> le spectre de la lumière d’une étoile présente des raies noires. Compare-les aux spectres d’émission des éléments de référence et sélectionne les éléments présents dans l’atmosphère de l’étoile.</p><p class="small">Une raie d’absorption et une raie d’émission d’un même élément ont la même longueur d’onde.</p>`,
objs(){return[]},
draw(S,M){const st=[].concat(...M.el.map(e=>RAIES[e]));let s=band(30,st,'étoile',1);Object.keys(RAIES).forEach((e,i)=>s+=band(95+i*48,RAIES[e],e+(S.ch.includes(e)?' ✓':''),0));for(let l=400;l<=700;l+=50)s+=T(X(l),350,l+' nm',{s:11,c:'var(--mut)'});return s},
controls(){return[{label:'Éléments présents',items:Object.keys(RAIES).map(e=>({t:e,a:'e_'+e}))},{label:'Valider',items:[{t:'Valider ma sélection',a:'ok'}]}]},
act(a,S,M,E){if(a.startsWith('e_')){const e=a.slice(2);S.ch=S.ch.includes(e)?S.ch.filter(x=>x!==e):[...S.ch,e];return true}
 if(a==='ok'){const good=M.el.every(e=>S.ch.includes(e))&&S.ch.every(e=>M.el.includes(e));S.ans=good;if(!good)return E.err('Un élément est présent si toutes ses raies se retrouvent dans le spectre de l’étoile.','sel');return E.ok('L’atmosphère de l’étoile contient : '+M.el.join(', ')+'.')}},
hint(){return 'Aligne chaque raie noire avec les raies colorées des spectres de référence.'},
bilan(S,M,E){return{items:[[!!S.ans,'Éléments identifiés',M.el.join(', ')],[!E.has('sel'),'Du premier coup']]}},
demo:[['f',(S,M,B)=>{M.el.forEach(e=>B.act('e_'+e));B.act('ok')}]]});
}
