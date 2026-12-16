{
const {t:T,plot,bubble,arrow}=G,{sig,fr}=ECE,{bench}=ANIM;
let ACH=75e-6,LCH;const LAM=650e-9,D=2.00,K=2*LAM*D;LCH=K/ACH;const aOf=ctx=>ctx.fit&&ctx.fit.fente?ctx.fit.fente.a/LCH*1e6:ACH*1e6;
const nz=a=>((Math.sin(a*1e6*3.1)*43758.5)%1)*.0006;
const Lof=a=>K/a+nz(a);
function scene(a,lab,show){const L=a?K/a:0,w=Math.min(160,L*1500);let s=bench;
 s+=`<rect x="30" y="200" width="90" height="34" rx="6" style="fill:var(--soft);stroke:var(--ink);stroke-width:2"/>`+T(75,256,'laser',{s:12,c:'var(--mut)'});
 s+=`<line x1="120" y1="217" x2="200" y2="217" style="stroke:#e4572e;stroke-width:3"/><rect x="200" y="160" width="10" height="110" style="fill:var(--ink)"/>`+T(205,290,lab||'fente',{s:12,c:'var(--mut)'});
 s+=`<path d="M210 217L520 ${217-w*.55}M210 217L520 ${217+w*.55}" style="stroke:#e4572e;stroke-width:1;opacity:.35"/><line x1="210" y1="217" x2="520" y2="217" style="stroke:#e4572e;stroke-width:1;opacity:.5"/>`;
 s+=`<rect x="520" y="70" width="14" height="300" style="fill:var(--card);stroke:var(--ink);stroke-width:2"/>`;
 for(let k=-3;k<=3;k++){if(!k)continue;const y=217+k*w*.5;if(y>80&&y<360)s+=`<ellipse cx="527" cy="${y}" rx="4" ry="${w*.12}" style="fill:#e4572e;opacity:.45"/>`}
 s+=`<ellipse cx="527" cy="217" rx="6" ry="${Math.max(3,w*.5)}" style="fill:#e4572e;opacity:.9"/>`;
 s+=`<path d="M210 385h310" style="stroke:var(--mut);stroke-width:1.5"/>`+T(365,405,'D = 2,00 m',{s:13,b:1});
 if(show)s+=`<path d="M555 ${217-w*.5}v${w}" style="stroke:var(--acc);stroke-width:2"/><path d="M548 ${217-w*.5}h14M548 ${217+w*.5}h14" style="stroke:var(--acc);stroke-width:2"/>`+T(568,222,'L = '+fr(L*100,1)+' cm',{a:'start',s:13,b:1,c:'var(--acc-ink)'});
 return s}
function graph(ctx,ch){const Dd=(ctx.data.fente||[]).map(r=>[1/(r[0]*1e-6)/1e3,r[1]*100]),f=ctx.fit.fente;const ser=[{pts:Dd,dots:1}];
 if(f)ser.push({pts:[[0,0],[30,f.a*30e3*100]],w:2,dash:1});if(ch&&f){const x=LCH/f.a/1e3;ser.push({pts:[[0,LCH*100],[x,LCH*100],[x,0]],c:'#e4572e',w:2,dash:1})}
 return plot(80,40,470,300,[0,30],[0,8],ser,'1/a (×10³ m⁻¹)','L (cm)',{tx:[0,5,10,15,20,25,30],ty:[0,2,4,6,8]}).svg}
window.SUJET={rand:()=>({a:Math.round(55+Math.random()*40)}),setup:P=>{ACH=P.a*1e-6;LCH=Math.round(K/ACH*1e4)/1e4},id:'cheveu',n:'4',theme:'Diffraction',title:'Mesurer le diamètre d’un cheveu',dur:60,
contexte:`<p>Un cheveu humain a un diamètre compris entre 50 µm et 100 µm : trop petit pour une règle, mais il <b>diffracte</b> la lumière d’un laser comme une fente de même largeur.</p><p><b>Problème :</b> déterminer le diamètre d’un cheveu à l’aide d’une figure de diffraction, après avoir étalonné le dispositif avec des fentes de largeur connue.</p>`,
docs:[{t:'Doc 1 · Diffraction par une fente',html:`<p>L’écart angulaire θ entre le milieu de la tache centrale et la première extinction vérifie <b>θ = λ / a</b> (θ en rad).</p><p>Pour θ petit : tan θ ≈ θ = (L/2) / D, où L est la largeur de la tache centrale et D la distance fente–écran.</p>`},
 {t:'Doc 2 · Théorème de Babinet',html:`<p>Un obstacle fin (un fil, un cheveu) de diamètre a donne la <b>même figure de diffraction</b> qu’une fente de largeur a.</p>`},
 {t:'Doc 3 · Données',html:`<table><tr><td>Laser</td><td>λ = 650 nm (u = 10 nm)</td></tr><tr><td>Distance fente–écran</td><td>D = 2,00 m</td></tr><tr><td>Fentes calibrées</td><td>40, 60, 80, 100, 120 µm</td></tr></table><p>Compatibilité : z = |λ<sub>mes</sub> − λ<sub>constructeur</sub>| / u ; compatible si z ≤ 2.</p>`},
 {t:'Doc 4 · Sécurité',html:`<p>Ne jamais regarder le faisceau directement ni sa réflexion sur une surface brillante. Travailler avec le faisceau à l’horizontale, sous le niveau des yeux.</p>`}],
materiel:[
 {id:'laser',name:'Laser 650 nm',icon:'laser',good:1,hint:'il faut une source monochromatique et directive.'},
 {id:'fentes',name:'Diapositive de fentes calibrées',icon:'fente',good:1,hint:'il faut étalonner avec des largeurs connues.'},
 {id:'cheveu',name:'Cheveu sur un cache',icon:'cheveu',good:1,hint:'c’est l’objet à mesurer.'},
 {id:'ecran',name:'Écran',icon:'ecran',good:1,hint:'il faut observer la figure de diffraction.'},
 {id:'metre',name:'Mètre ruban',icon:'metre',good:1,hint:'il faut mesurer D = 2,00 m.'},
 {id:'regle',name:'Règle graduée',icon:'regle',good:1,hint:'il faut mesurer la largeur L de la tache centrale.'},
 {id:'lampe',name:'Lampe à incandescence',icon:'lampe',why:'lumière blanche et non directive : la figure serait irisée et floue.'},
 {id:'lentille',name:'Lentille convergente',icon:'lentille',why:'inutile : la figure se forme directement sur l’écran lointain.'},
 {id:'spectro',name:'Spectrophotomètre',icon:'spectro',why:'il mesure une absorbance, pas une figure de diffraction.'},
 {id:'chrono',name:'Chronomètre',icon:'chrono',why:'aucune durée à mesurer.'},
 {id:'balance',name:'Balance',icon:'balance',why:'la masse du cheveu ne renseigne pas sur son diamètre.'},
 {id:'sono',name:'Sonomètre',icon:'sonometre',why:'il mesure un niveau sonore.'}],
parts:[
 {comp:'APP',kind:'choice',title:'Sécurité',q:'Quelle règle respecter avec le laser ?',opts:['Le regarder brièvement pour vérifier qu’il fonctionne.','Ne jamais placer l’œil dans l’axe du faisceau ni de ses réflexions.','Porter des lunettes de soleil suffit.','Travailler dans le noir complet.'],a:1,why:['Même brièvement, c’est dangereux pour la rétine.',,'Elles ne protègent pas d’un laser.','Ce n’est pas nécessaire et augmente les risques.'],hints:['Relis le doc 4.'],aide:'On ne place jamais l’œil dans le faisceau ou ses réflexions.',frame:()=>scene(80e-6)},
 {comp:'APP',kind:'choice',title:'La relation utile',q:'Quelle relation lie L, a, λ et D ?',opts:['L = λ D / a','L = 2 λ D / a','L = 2 a D / λ','L = λ a / (2D)'],a:1,why:['N’oublie pas que L/2 correspond à θ.',,'a et λ sont inversés.','Ce n’est pas cohérent avec θ = λ/a.'],hints:['θ = λ/a et θ = (L/2)/D : égalise les deux.'],aide:'λ/a = L/(2D) donc L = 2λD/a.',frame:p=>scene(80e-6,'',true)+(p?bubble(200,30,240,'L = 2 λ D / a'):'')},
 {comp:'ANA',kind:'mat',title:'Choisir le matériel',html:`<p>Pose sur ta paillasse le matériel nécessaire pour étalonner le dispositif puis mesurer le cheveu.</p>`,aide:'Laser, fentes calibrées, cheveu, écran, mètre ruban et règle.'},
 {comp:'ANA',kind:'order',title:'Le protocole',q:'Clique sur les étapes dans l’ordre.',steps:['Placer l’écran à D = 2,00 m de la diapositive (mètre ruban).','Éclairer une fente de largeur a connue avec le laser.','Mesurer la largeur L de la tache centrale sur l’écran.','Recommencer avec les autres fentes calibrées.','Tracer L en fonction de 1/a et modéliser.','Remplacer la fente par le cheveu et mesurer L.'],wrong:(n,j)=>j===5?'On mesure le cheveu après avoir étalonné le dispositif.':j===4?'Il faut d’abord avoir toutes les mesures.':'Pas encore cette étape.',aide:'D → fente → L → autres fentes → courbe → cheveu.',frame:()=>scene(80e-6,'',true)},
 {comp:'ANA',kind:'appel',title:'APPEL n°1',ask:'Présente ton montage et ta démarche (étalonnage puis cheveu).',check:['Je sais justifier la relation L = 2λD/a.','Je sais pourquoi tracer L en fonction de 1/a.','Je respecte les consignes de sécurité.'],resp:'Bonne démarche. Mesure L le plus précisément possible : vise les milieux des premières extinctions.',frame:()=>scene(80e-6,'',true)},
 {comp:'REA',kind:'measure',key:'fente',title:'Étalonnage avec les fentes',html:`<p>Pour chaque fente, mesure la largeur L de la tache centrale.</p>`,param:{label:'Fente placée dans le faisceau',unit:'µm',values:[40,60,80,100,120],show:v=>String(v)},btn:'Mesurer L',cols:['a (µm)','L (m)'],showY:y=>fr(y,4),min:5,
  run:a=>Lof(a*1e-6),xy:r=>[1/(r[0]*1e-6),r[1]],fit:'prop',fitText:f=>`Modèle : L = k × (1/a) avec k = ${sig(f.a,3)} m² · R² = ${fr(f.r2,4)}`,hints:['Mesure les 5 fentes, puis modélise L en fonction de 1/a.'],
  frame:(p,ctx)=>ctx.fit.fente?graph(ctx):scene(((ctx.data.fente||[]).slice(-1)[0]||[80])[0]*1e-6,'fente',true)},
 {comp:'VAL',kind:'num',title:'Vérifier la longueur d’onde',docs:[3],html:`<p>D’après le modèle, k = 2λD.</p>`,q:'Quelle longueur d’onde λ déduis-tu de ton coefficient k ?',u:'nm',a:ctx=>ctx.fit.fente?ctx.fit.fente.a/(2*D)*1e9:650,tol:.04,hints:['λ = k / (2D), puis convertis en nm.'],aide:'λ = k / (2 × 2,00) ≈ 650 nm.',frame:(p,ctx)=>graph(ctx)},
 {comp:'VAL',kind:'choice',title:'Le dispositif est-il fiable ?',docs:[3],html:`<p>Valeur constructeur : λ = 650 nm, u = 10 nm.</p>`,q:'Que conclure de cette vérification ?',opts:['z ≤ 2 : l’étalonnage est cohérent avec la longueur d’onde du laser.','z > 2 : il faut changer de laser.','La vérification est inutile.'],a:0,why:[,'Calcule z = |λ_mes − 650| / 10.','Elle valide la qualité des mesures avant de mesurer le cheveu.'],hints:['z = |λ<sub>mes</sub> − 650| / 10.'],aide:'z est inférieur à 2 : le dispositif est validé.',frame:(p,ctx)=>graph(ctx)},
 {comp:'REA',kind:'do',title:'Placer le cheveu',q:'Remplace la fente par le cheveu.',dur:4,frame:p=>scene(p<.5?80e-6:ACH,p<.5?'fente':'cheveu',p>=.5)+(p>=.8?bubble(150,30,300,'L(cheveu) = '+fr(LCH*100,2)+' cm'):'')},
 {comp:'VAL',kind:'num',title:'Diamètre du cheveu',docs:[1,3],html:()=>`<p>L(cheveu) = ${fr(LCH*100,2)} cm.</p>`,q:'Quel est le diamètre du cheveu ?',u:'µm',a:aOf,tol:.05,hints:()=>['a = k / L, avec L en m. Ou lis 1/a sur la droite pour L = '+fr(LCH*100,2)+' cm.'],aide:ctx=>'a = k / L ≈ '+fr(aOf(ctx),0)+' µm.',frame:(p,ctx)=>graph(ctx,true)},
 {comp:'VAL',kind:'appel',title:'APPEL n°2',ask:'Présente ta droite d’étalonnage et le diamètre du cheveu.',check:['Les points sont alignés avec l’origine.','J’ai vérifié λ.','Mon diamètre est dans l’ordre de grandeur attendu.'],resp:(log,ctx)=>{const f=ctx.fit.fente;return f?'Ta droite (R² = '+fr(f.r2,4)+') donne un diamètre de '+fr(f.a/LCH*1e6,0)+' µm : cohérent avec un cheveu humain. Passe à la conclusion.':'Passe à la conclusion.'},frame:(p,ctx)=>graph(ctx,true)},
 {comp:'COM',kind:'text',title:'Conclure',q:'Réponds au problème posé.',model:ctx=>`<p>L’étalonnage avec cinq fentes calibrées montre que L est proportionnelle à 1/a (L = k/a, k ≈ 2,6×10⁻⁶ m²), ce qui redonne λ ≈ 650 nm, en accord avec le laser. Pour le cheveu, L = ${fr(LCH*100,2)} cm, d’où a = k/L ≈ ${fr(aOf(ctx),0)} µm. Cette valeur est dans l’intervalle attendu (50–100 µm) pour un cheveu humain.</p>`,crit:['La loi vérifiée (L proportionnelle à 1/a)','La validation par λ','Le diamètre avec son unité','La comparaison à l’ordre de grandeur attendu'],frame:(p,ctx)=>graph(ctx,true)},
 {kind:'end',title:'Bilan',html:`<p>Le sujet est terminé.</p>`,frame:(p,ctx)=>graph(ctx,true)}],
bareme:{APP:3,ANA:5,REA:5,VAL:5,COM:2}};
}
