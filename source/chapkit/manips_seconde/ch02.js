{/* Seconde ch02 : paillasses tirées des TP 4 et 5 du professeur */
//@include tpkit.js
/* TP4 : incertitude et choix de la verrerie */
const VER=[['bécher de 100 mL',5],['éprouvette graduée de 25 mL',.5],['pipette graduée de 10 mL',.1],['pipette jaugée',.03]];
const SIT=[{q:'Prélever exactement 10,0 mL de solution mère pour une dilution.',v:10,ok:3},{q:'Verser environ 50 mL d’eau pour rincer un flacon.',v:50,ok:0},{q:'Mesurer 18 mL d’éthanol pour une recette, à 1 mL près.',v:18,ok:1},{q:'Prélever 7,5 mL de solution, le plus précisément possible.',v:7.5,ok:2}];
ADD('verrerie','Choisir la verrerie',{title:'Choisir la verrerie adaptée à la précision voulue',kick:'Paillasse virtuelle · incertitude de mesure',
mission(){return{ord:SHUF([0,1,2,3]).slice(0,3)}},init(){return{k:0,done:[],u:null}},
missionHTML:M=>`<p><b>Mission :</b> pour chaque situation, choisis la verrerie la plus adaptée : assez précise, sans gaspiller de temps. Pour la dernière, calcule l’incertitude relative u(V)/V.</p><table class="t"><tr><td>bécher</td><td>± 5 mL</td></tr><tr><td>éprouvette 25 mL</td><td>± 0,5 mL</td></tr><tr><td>pipette graduée 10 mL</td><td>± 0,1 mL</td></tr><tr><td>pipette jaugée (10,0 mL)</td><td>± 0,03 mL</td></tr></table>`,
objs(){return[]},
draw(S,M){const sit=SIT[M.ord[Math.min(S.k,2)]];let s=BOX(40,30,520,60,'Situation '+(Math.min(S.k,2)+1)+' / 3',sit.q);
 s+=BECH(60,170,90,120,'#dbeaf7',.5,'bécher')+`<rect x="215" y="120" width="28" height="170" rx="3" style="fill:var(--card);stroke:var(--ink)"/>`+T(229,315,'éprouvette',{s:13,b:1});
 s+=`<rect x="330" y="110" width="10" height="190" style="fill:var(--card);stroke:var(--ink)"/>`+T(335,315,'p. graduée',{s:13,b:1})+`<path d="M440 110 L440 180 Q425 195 440 215 L440 300 M450 110 L450 180 Q465 195 450 215 L450 300" style="fill:none;stroke:var(--ink)"/><line x1="433" y1="150" x2="457" y2="150" style="stroke:#d33;stroke-width:2"/>`+T(445,315,'p. jaugée',{s:13,b:1});
 S.done.forEach((d,i)=>s+=T(40,355+i*0,'',{}));return s+T(300,350,S.done.map((d,i)=>'S'+(i+1)+' ✓ '+d).join('   '),{s:12,c:'var(--mut)'})},
controls(S){return[{label:'Je choisis',items:VER.map((v,i)=>({t:v[0],a:'v'+i}))},{label:'Incertitude (situation 3)',items:[{inp:'u',ph:'u(V)/V =',u:'%'},{t:'Valider',a:'u'}]}]},
act(a,S,M,E){if(a[0]==='v'){if(S.k>2)return E.say('Les trois situations sont traitées.');const sit=SIT[M.ord[S.k]],i=+a[1];if(i!==sit.ok){const u=VER[i][1];return E.err(u>sit.v*.05&&sit.ok>i?'Trop imprécis pour ce besoin : ± '+fr(u,u<1?2:0)+' mL.':'Trop précis (et trop long) pour ce besoin : choisis plus simple.','choix')}
  S.done.push(VER[i][0].split(' ')[0]);S.k++;return E.ok(S.k>2?'Bien choisi. Calcule maintenant l’incertitude relative de la situation 3.':'Bon choix. Situation suivante.')}
 if(a==='u'){if(S.k<3)return E.say('Traite d’abord les trois situations.');const sit=SIT[M.ord[2]],r=VER[sit.ok][1]/sit.v*100,v=E.inp('u');S.u=v;if(!E.cmp(v,r,Math.abs(v-r)<=Math.max(.05,r*.1)))return E.err('u(V)/V = incertitude ÷ volume, en pourcentage.','u');return E.ok('u(V)/V = '+fr(r,r<1?2:1)+' % : '+(r<1?'mesure très précise.':'précision suffisante pour cet usage.'))}},
hint(S,M){return S.k<3?'Volume précis à prélever : pipette. Volume approximatif : bécher ou éprouvette.':'u(V)/V = u(V) ÷ V × 100.'},
bilan(S,M,E){const sit=SIT[M.ord[2]],r=VER[sit.ok][1]/sit.v*100;return{items:[[S.k>=3,'Trois situations traitées'],[!E.has('choix'),'Choix justes du premier coup'],[S.u!=null&&Math.abs(S.u-r)<=Math.max(.05,r*.1),'Incertitude relative calculée',fr(r,2)+' %']]}},
demo:[0,1,2].map(i=>['f',(S,M,B)=>B.act('v'+SIT[M.ord[i]].ok)]).concat([['i','u',(S,M)=>{const sit=SIT[M.ord[2]];return fr(VER[sit.ok][1]/sit.v*100,3)}],['a','u']])});

/* TP5 : dosage par étalonnage, échelle de teintes */
const CM=[0.2,0.4,0.6,0.8,1.0];const col=c=>`rgba(40,90,200,${Math.min(1,.08+c*.85)})`;
ADD('teintes','Échelle de teintes',{title:'Doser une solution avec une échelle de teintes',kick:'Paillasse virtuelle · dilutions et comparaison de couleurs',
mission(){return{C0:PICK([2,5]),Cx:PICK([.3,.5,.7,.9])}},init(){return{made:[],ans:null,vm:{}}},
missionHTML:M=>`<p><b>Mission :</b> à partir d’une solution mère de sulfate de cuivre de concentration C₀ = ${M.C0},0 g/L, prépare une échelle de teintes de 5 tubes (V = 10,0 mL chacun). Compare ensuite la solution inconnue S à l’échelle et donne un encadrement puis une estimation de sa concentration.</p><table class="t"><tr><td>tube</td>${CM.map((c,i)=>`<td>${i+1}</td>`).join('')}</tr><tr><td>C (g/L)</td>${CM.map(c=>`<td>${fr(c,1)}</td>`).join('')}</tr></table>`,
objs(){return[]},
draw(S,M){let s='';CM.forEach((c,i)=>{const ok=S.made.includes(i);s+=TUBE(70+i*70,90,180,ok?col(c):'#fff',ok?.8:0,ok?fr(c,1):'tube '+(i+1))});s+=TUBE(470,90,180,col(M.Cx),.8,'S ?');
 return s+T(300,340,'Volume de solution mère : V₀ = C × V ÷ C₀',{s:13,c:'var(--mut)'})},
controls(S){return[{label:'Préparer le tube suivant',items:[{inp:'v0',ph:'V₀ =',u:'mL'},{t:'Prélever et compléter à 10,0 mL',a:'prep'}]},{label:'Conclusion',items:[{inp:'cx',ph:'C(S) ≈',u:'g/L'},{t:'Valider',a:'cx'}]}]},
act(a,S,M,E){if(a==='prep'){const i=S.made.length;if(i>=5)return E.say('Les 5 tubes sont prêts.');const r=CM[i]*10/M.C0,v=E.inp('v0');if(!E.cmp(v,r,Math.abs(v-r)<=.02))return E.err('Tube '+(i+1)+' : V₀ = C × V ÷ C₀ = '+fr(CM[i],1)+' × 10,0 ÷ '+M.C0+'.','v0');S.made.push(i);return E.ok('Tube '+(i+1)+' prêt ('+fr(CM[i],1)+' g/L).')}
 if(a==='cx'){if(S.made.length<5)return E.say('Termine l’échelle de teintes avant de comparer.');const v=E.inp('cx');S.ans=v;if(!E.cmp(v,M.Cx,Math.abs(v-M.Cx)<=.1))return E.err('S a une teinte entre deux tubes : sa concentration est entre leurs deux valeurs.','cx');return E.ok('C(S) ≈ '+fr(M.Cx,1)+' g/L : la teinte de S est encadrée par les tubes de '+fr(M.Cx-.1,1)+' et '+fr(M.Cx+.1,1)+' g/L.')}},
hint(S,M){return S.made.length<5?'V₀ = C × V ÷ C₀ avec V = 10,0 mL.':'Encadre la teinte de S, puis prends la valeur du milieu.'},
bilan(S,M,E){return{items:[[S.made.length===5,'Échelle de teintes préparée'],[!E.has('v0'),'Volumes de solution mère justes'],[S.ans!=null&&Math.abs(S.ans-M.Cx)<=.1,'Concentration estimée',fr(M.Cx,1)+' g/L']],html:'<p class="small">La précision est limitée par l’écart entre deux tubes de l’échelle.</p>'}},
demo:[...[0,1,2,3,4].map(i=>[['i','v0',(S,M)=>fr(CM[i]*10/M.C0,2)],['a','prep']]).flat(),['i','cx',(S,M)=>fr(M.Cx,1)],['a','cx']]});
}
