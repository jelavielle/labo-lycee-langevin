{/* Seconde ch04 : paillasses tirées des TP 8, 9 et 10 du professeur */
//@include tpkit.js
/* TP8 : le curling, forces et interactions */
const FS=[['poids',1],['réaction normale de la glace',1],['frottements de la glace',1],['force de poussée du joueur',0],['force de la vitesse',0],['action de l’air (négligeable)',0]];
ADD('curling','Forces sur une pierre de curling',{title:'Inventaire des forces : la pierre de curling',kick:'Paillasse virtuelle · diagramme objet-interactions',
mission(){return{}},init(){return{sel:[],ok:false,q:null}},
missionHTML:()=>`<p><b>Mission :</b> la pierre vient d’être lâchée et glisse sur la glace. Fais l’inventaire des forces qui s’exercent sur elle (sélectionne-les), puis valide. Explique ensuite pourquoi elle ralentit.</p>`,
objs(){return[]},
draw(S){let s=`<rect x="0" y="260" width="600" height="40" style="fill:#e6f2fb"/><ellipse cx="300" cy="245" rx="60" ry="18" style="fill:#888"/><rect x="250" y="215" width="100" height="30" rx="8" style="fill:#aaa"/><rect x="285" y="200" width="30" height="16" rx="4" style="fill:#c33"/>`;
 const V={poids:[300,240,300,330,'P⃗'],'réaction normale de la glace':[300,240,300,150,'R⃗'],'frottements de la glace':[300,252,210,252,'f⃗']};
 S.sel.forEach(k=>{const v=V[FS[k][0]];if(v)s+=`<line x1="${v[0]}" y1="${v[1]}" x2="${v[2]}" y2="${v[3]}" style="stroke:#d33;stroke-width:3"/><circle cx="${v[2]}" cy="${v[3]}" r="5" style="fill:#d33"/>`+T(v[2]+18,v[3],v[4],{s:15,b:1,c:'#d33'})});
 s+=`<path d="M420 230 h80" style="stroke:var(--mut);stroke-width:2;stroke-dasharray:5 4"/><path d="M500 230 l-10 -6 v12 z" style="fill:var(--mut)"/>`+T(460,215,'sens du mouvement',{s:12,c:'var(--mut)'});return s+T(300,60,'forces choisies : '+(S.sel.map(k=>FS[k][0]).join(', ')||'aucune'),{s:13})},
controls(S){return[{label:'Ajouter / retirer une force',items:FS.map((f,i)=>({t:(S.sel.includes(i)?'✓ ':'')+f[0],a:'s'+i}))},{label:'Valider',items:[{t:'Valider l’inventaire',a:'val'}]},{label:'La pierre ralentit car…',items:[{t:'les forces ne se compensent pas',a:'q1'},{t:'la force du joueur s’épuise',a:'q2'}]}]},
act(a,S,M,E){if(a[0]==='s'){const i=+a.slice(1);S.sel=S.sel.includes(i)?S.sel.filter(x=>x!==i):[...S.sel,i];return true}
 if(a==='val'){const want=FS.map((f,i)=>f[1]?i:-1).filter(i=>i>=0);const ok=want.every(i=>S.sel.includes(i))&&S.sel.every(i=>FS[i][1]);if(!ok){const bad=S.sel.find(i=>!FS[i][1]);return E.err(bad!=null?'« '+FS[bad][0]+' » : une force est exercée par un objet en contact ou à distance. Une fois lâchée, la pierre n’est plus en contact avec le joueur.':'Il manque une force : pense aux actions de contact de la glace.','inv')}S.ok=true;return E.ok('Inventaire juste : poids, réaction de la glace et frottements.')}
 if(a==='q1'||a==='q2'){S.q=a;if(a==='q2')return E.err('Une force n’est pas « stockée » dans l’objet : rien ne pousse la pierre après le lâcher.','q');return E.ok('Exact : P⃗ et R⃗ se compensent, mais les frottements ne sont pas compensés : la vitesse diminue.')}},
hint(){return 'Liste les objets qui touchent la pierre, puis ajoute la Terre (action à distance).'},
bilan(S,M,E){return{items:[[S.ok,'Inventaire des forces complet'],[!E.has('inv'),'Sans force imaginaire'],[S.q==='q1','Lien forces / variation de vitesse']]}},
demo:[['a','s0'],['a','s1'],['a','s2'],['a','val'],['a','q1']]});

/* TP9 : actions réciproques */
ADD('reciproque','Actions réciproques',{title:'Vérifier le principe des actions réciproques',kick:'Paillasse virtuelle · deux dynamomètres',
mission(){return{}},init(){return{F:0,pts:[]}},
missionHTML:()=>`<p><b>Mission :</b> deux dynamomètres A et B sont accrochés l’un à l’autre. Tire de plus en plus fort et relève les deux valeurs à chaque fois. Que peux-tu dire de F<sub>A/B</sub> et F<sub>B/A</sub> ?</p>`,
views:[{id:'graph',t:()=>'📈 F(B/A) = f(F(A/B))',empty:'Note au moins 3 mesures.',draw:S=>S.pts.length<3?'':plot(80,40,440,290,[0,10],[0,10],[{pts:S.pts,dots:1,c:'var(--mouvement)'}],'F A/B (N)','F B/A (N)',{tx:[0,2,4,6,8,10],ty:[0,2,4,6,8,10]}).svg}],
objs(){return[]},
draw(S){const e=S.F*9;const dyn=(x,lab)=>`<rect x="${x}" y="170" width="120" height="30" rx="6" style="fill:var(--card);stroke:var(--ink)"/>`+T(x+60,160,lab,{s:14,b:1})+T(x+60,190,fr(S.F,1)+' N',{s:14,b:1,c:'var(--acc)'});
 return `<rect x="20" y="140" width="20" height="90" style="fill:#888"/>`+`<line x1="40" y1="185" x2="${120-e/2}" y2="185" style="stroke:var(--ink);stroke-width:2"/>`+dyn(120-e/2,'A')+`<line x1="${240-e/2}" y1="185" x2="${300+e/2}" y2="185" style="stroke:var(--ink);stroke-width:2"/>`+dyn(300+e/2,'B')+`<line x1="${420+e/2}" y1="185" x2="560" y2="185" style="stroke:var(--ink);stroke-width:2"/>`+T(560,215,'main',{s:13})+LOG(S.pts.map(p=>'A/B : '+fr(p[0],1)+' N ; B/A : '+fr(p[1],1)+' N'),300,270,4)},
controls(S){return[{label:'Tirer',items:[{t:'Tirer plus fort (+1,5 N)',a:'up'},{t:'Relâcher',a:'down'},{t:'Noter les deux valeurs',a:'note'}]},{label:'Conclusion',items:[{t:'F A/B = F B/A',a:'eq'},{t:'F A/B > F B/A',a:'gt'}]}]},
act(a,S,M,E){if(a==='up'){S.F=Math.min(9,S.F+1.5);return true}if(a==='down'){S.F=0;return true}if(a==='note'){if(!S.F)return E.say('Tire d’abord sur le dynamomètre.');S.pts.push([S.F,S.F]);return true}
 if(a==='eq'||a==='gt'){if(S.pts.length<3)return E.err('Fais au moins trois mesures avant de conclure.','peu');S.c=a;if(a!=='eq')return E.err('Regarde tes relevés : les deux valeurs sont toujours égales.','c');return E.ok('Principe des actions réciproques : F⃗(A/B) = −F⃗(B/A) : même valeur, même direction, sens opposés.')}},
hint(){return 'Fais plusieurs mesures pour des forces différentes.'},
bilan(S,M,E){return{items:[[S.pts.length>=3,'Plusieurs mesures relevées'],[S.c==='eq','Conclusion juste','mêmes valeurs, sens opposés']]}},
demo:[['a','up'],['a','note'],['a','up'],['a','note'],['a','up'],['a','note'],['a','eq']]});

/* TP10 : principe d'inertie */
const MV=[{q:'Un palet sur une table à coussin d’air, lancé puis laissé libre.',d:'rectiligne uniforme',c:true},{q:'Une balle lâchée sans vitesse.',d:'rectiligne accéléré',c:false},{q:'Une valise posée dans un train qui roule à vitesse constante (référentiel terrestre).',d:'rectiligne uniforme',c:true},{q:'Une voiture qui freine en ligne droite.',d:'rectiligne ralenti',c:false}];
ADD('inertie','Principe d’inertie',{title:'Appliquer le principe d’inertie',kick:'Paillasse virtuelle · chronophotographies',
mission(){return{ord:SHUF([0,1,2,3])}},init(){return{k:0,st:0}},
missionHTML:()=>`<p><b>Mission :</b> pour chaque mouvement, décris le mouvement à partir de la chronophotographie, puis dis si les forces qui s’exercent sur l’objet se compensent.</p><p class="small">Principe d’inertie : si les forces se compensent, l’objet est immobile ou en mouvement rectiligne uniforme, et réciproquement.</p>`,
objs(){return[]},
draw(S,M){if(S.k>3)return T(300,200,'Les quatre situations sont traitées.',{s:18,b:1});const m=MV[M.ord[S.k]];let s=BOX(30,20,540,50,'Situation '+(S.k+1)+' / 4',m.q);const steps=m.d.includes('uniforme')?[0,1,2,3,4,5,6,7].map(i=>i*55):m.d.includes('accéléré')?[0,1,2,3,4,5,6].map(i=>i*i*10):[0,1,2,3,4,5,6].map(i=>(12*i-i*i)*7);
 const vert=m.d.includes('accéléré');steps.forEach(d=>s+=`<circle cx="${vert?300:80+d}" cy="${vert?100+d*.5:200}" r="8" style="fill:var(--mouvement)"/>`);return s},
controls(){return[{label:'Le mouvement est…',items:['rectiligne uniforme','rectiligne accéléré','rectiligne ralenti'].map(d=>({t:d,a:'d_'+d}))},{label:'Les forces…',items:[{t:'se compensent',a:'c1'},{t:'ne se compensent pas',a:'c0'}]}]},
act(a,S,M,E){if(S.k>3)return E.say('Terminé.');const m=MV[M.ord[S.k]];if(a.startsWith('d_')){if(a.slice(2)!==m.d)return E.err('Regarde l’écart entre deux positions successives.','d');S.st=1;return E.ok('Exact. Les forces se compensent-elles ?')}
 if(a==='c1'||a==='c0'){if(!S.st)return E.say('Décris d’abord le mouvement.');if((a==='c1')!==m.c)return E.err('Applique le principe d’inertie au mouvement que tu viens de décrire.','c');S.k++;S.st=0;return E.ok(S.k>3?'Bravo, les quatre situations sont justes.':'Exact. Situation suivante.')}},
hint(){return 'Mouvement rectiligne uniforme ou immobilité ⇔ forces qui se compensent.'},
bilan(S,M,E){return{items:[[S.k>3,'Quatre situations traitées'],[!E.has('c'),'Principe d’inertie bien appliqué'],[!E.has('d'),'Mouvements bien décrits']]}},
demo:[0,1,2,3].map(i=>[['f',(S,M,B)=>B.act('d_'+MV[M.ord[i]].d)],['f',(S,M,B)=>B.act(MV[M.ord[i]].c?'c1':'c0')]]).flat()});
}
