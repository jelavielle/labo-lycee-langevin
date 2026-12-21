{/* Seconde ch07 : paillasses tirées des TP 13 et 14 du professeur */
//@include tpkit.js
/* TP14 : stœchiométrie (vinaigre + hydrogénocarbonate de sodium) */
ADD('stoechio','Stœchiométrie',{title:'Trouver le réactif limitant',kick:'Paillasse virtuelle · balance et dégagement de CO₂',
views:[{id:'graph',t:()=>'📈 m(CO₂) = f(m(NaHCO₃))',empty:'Fais au moins 3 essais.',draw:S=>S.pts.length<3?'':plot(80,40,440,290,[0,4],[0,1.6],[{pts:S.pts,dots:1,c:'var(--matiere)'}],'m NaHCO₃ (g)','m CO₂ (g)',{tx:[0,1,2,3,4],ty:[0,.4,.8,1.2,1.6]}).svg}],
mission(){return{na:PICK([.020,.025,.030])}},init(){return{pts:[],m:.5,ans:null}},
missionHTML:M=>`<p><b>Mission :</b> dans 20,0 mL de vinaigre, on ajoute une masse m d’hydrogénocarbonate de sodium NaHCO₃ (M = 84,0 g/mol). Le CO₂ (M = 44,0 g/mol) s’échappe : la perte de masse donne m(CO₂).</p><p>Fais plusieurs essais avec des masses croissantes. À partir de quelle masse l’acide devient-il le réactif limitant ? Déduis-en la quantité d’acide éthanoïque n(acide) dans 20,0 mL de vinaigre.</p><p class="small">CH₃COOH + HCO₃⁻ → CH₃COO⁻ + CO₂ + H₂O</p>`,
objs(){return[]},
draw(S,M){return BECH(150,140,120,150,'#f7f0d8',.5,'vinaigre')+`<rect x="100" y="300" width="220" height="30" rx="6" style="fill:#444"/>`+T(210,322,'balance',{s:13,c:'#fff'})+T(210,110,'m(NaHCO₃) = '+fr(S.m,1)+' g',{s:15,b:1})+LOG(S.pts.map(p=>fr(p[0],1)+' g → '+fr(p[1],2)+' g de CO₂'),400,60,10)},
controls(){return[{label:'Essai',items:[{t:'+ 0,5 g',a:'p'},{t:'− 0,5 g',a:'m'},{t:'Verser et mesurer la perte de masse',a:'go'}]},{label:'Conclusion',items:[{inp:'n',ph:'n(acide) =',u:'mol'},{t:'Valider',a:'n'}]}]},
act(a,S,M,E){if(a==='p'){S.m=Math.min(4,S.m+.5);return true}if(a==='m'){S.m=Math.max(.5,S.m-.5);return true}
 if(a==='go'){const nb=S.m/84,co=Math.min(nb,M.na)*44;S.pts.push([S.m,Math.round(co*100)/100]);S.pts.sort((x,y)=>x[0]-y[0]);return E.say('Perte de masse : '+fr(co,2)+' g de CO₂.')}
 if(a==='n'){if(S.pts.length<4)return E.err('Fais plus d’essais, en dépassant la masse pour laquelle m(CO₂) n’augmente plus.','peu');const v=E.inp('n');S.ans=v;if(!E.cmp(v,M.na,Math.abs(v-M.na)<=M.na*.08))return E.err('Au palier, tout l’acide a réagi : n(acide) = n(CO₂) = m(CO₂) ÷ M(CO₂).','n');return E.ok('n(acide) = '+fr(M.na*1000,1)+' mmol : au-delà de '+fr(M.na*84,1)+' g de NaHCO₃, l’acide est limitant.')}},
hint(){return 'Tant que m(CO₂) augmente, NaHCO₃ est limitant. Le palier montre que l’acide est épuisé.'},
bilan(S,M,E){return{items:[[S.pts.length>=4&&S.pts.some(p=>p[0]/84>M.na),'Essais de part et d’autre du changement de réactif limitant'],[S.ans!=null&&Math.abs(S.ans-M.na)<=M.na*.08,'Quantité d’acide déterminée',fr(M.na*1000,1)+' mmol']]}},
demo:[...Array(7).fill(0).map((x,i)=>[['a','go'],['a','p']]).flat(),['i','n',(S,M)=>String(M.na).replace('.',',')],['a','n']]});

/* TP13 : fusion de l'eau, énergie de changement d'état */
ADD('fusion','Fusion de la glace',{title:'Mesurer l’énergie de fusion de la glace',kick:'Paillasse virtuelle · résistance chauffante et wattmètre',
mission(){return{m:PICK([50,80,100]),P:PICK([40,50,60])}},init(){return{t:0,on:false,ans:null}},
missionHTML:M=>`<p><b>Mission :</b> une masse m = ${M.m} g de glace à 0 °C est chauffée par une résistance de puissance P = ${M.P} W. Mesure la durée nécessaire pour faire fondre toute la glace, puis calcule l’énergie massique de fusion L<sub>fus</sub> = P × Δt ÷ m (en J/g).</p><p class="small">On néglige les pertes thermiques.</p>`,
objs(){return[]},
draw(S,M){const f=Math.min(1,S.t*M.P/(334*M.m));let s=BECH(180,120,180,190,'#cfe8f7',.15+.5*f,'eau')+THERMO(400,90,190,0,-5,25);for(let i=0;i<Math.round(8*(1-f));i++)s+=`<rect x="${200+(i%4)*35}" y="${240-Math.floor(i/4)*35}" width="28" height="28" rx="4" style="fill:#fff;stroke:#9bc"/>`;
 return s+`<rect x="195" y="300" width="150" height="8" style="fill:${S.on?'#e8743b':'#999'}"/>`+T(270,60,'Δt = '+S.t+' s',{s:16,b:1})+T(270,345,f>=1?'toute la glace a fondu':'reste de la glace',{s:13,c:'var(--mut)'})},
controls(){return[{label:'Chauffage',items:[{t:'Allumer / éteindre',a:'on'},{t:'Attendre 30 s',a:'w'},{t:'Attendre 2 min',a:'w4'}]},{label:'Résultat',items:[{inp:'L',ph:'L fus =',u:'J/g'},{t:'Valider',a:'L'}]}]},
act(a,S,M,E){const tf=334*M.m/M.P;if(a==='on'){S.on=!S.on;return true}if(a==='w'||a==='w4'){if(!S.on)return E.say('Allume d’abord le chauffage.');for(let k=0;k<(a==='w'?1:4);k++){if(S.t>=tf)break;S.t+=30}if(S.t>=tf){S.t=Math.round(tf);S.on=false;return E.say('Toute la glace a fondu à Δt = '+S.t+' s : le chauffage est coupé.')}return E.say('La température reste à 0 °C tant qu’il reste de la glace.')}
 if(a==='L'){if(S.t<tf)return E.say('Attends que toute la glace ait fondu.');const v=E.inp('L');S.ans=v;const r=M.P*S.t/M.m;if(!E.cmp(v,r,Math.abs(v-r)<=r*.03))return E.err('L = P × Δt ÷ m, avec P en W, Δt en s et m en g.','L');return E.ok('L fus ≈ '+fr(r,0)+' J/g : c’est l’énergie reçue par 1 g de glace pour fondre, à température constante.')}},
hint(){return 'Relève Δt quand le dernier glaçon disparaît.'},
bilan(S,M,E){const r=M.P*S.t/M.m;return{items:[[S.t>0&&S.t>=334*M.m/M.P-1,'Durée de fusion mesurée'],[S.ans!=null&&Math.abs(S.ans-r)<=r*.03,'Énergie massique de fusion',fr(r,0)+' J/g (tables : 334 J/g)']]}},
demo:[['a','on'],...Array(12).fill(['a','w4']),['i','L',(S,M)=>fr(M.P*S.t/M.m,1)],['a','L']]});
}
