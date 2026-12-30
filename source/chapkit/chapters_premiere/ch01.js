{
/* Première spécialité · Chapitre 1 · La mole */
const {t:T,arrow,bubble,ease,seg,lerp,plot,beaker,fiole,pipette,pissette,zoom}=G;
const fr=(x,d)=>x.toFixed(d).replace('.',',');
const sci=(x,d=2)=>{const e=Math.floor(Math.log10(Math.abs(x))),m=x/10**e;return fr(m,d)+' × 10'+String(e).replace('-','⁻').replace(/\d/g,c=>'⁰¹²³⁴⁵⁶⁷⁸⁹'[c])};
const bench=`<rect x="0" y="384" width="600" height="36" style="fill:var(--soft)"/><line x1="0" y1="384" x2="600" y2="384" style="stroke:var(--line);stroke-width:2"/>`;
const CU='rgba(40,110,220,.55)';
const rnd=(i,k)=>((Math.sin(i*12.9898+k*78.233)*43758.5453)%1+1)%1;
const atom=(x,y,r,el)=>{const c={H:'#f2f2f2',O:'#e4572e',C:'#3a3f47',N:'#3b6fd8',S:'#e3c33b',Cl:'#4caf50',Mg:'#9aa3ad'}[el]||'#bbb';return `<circle cx="${x}" cy="${y}" r="${r}" style="fill:${c};stroke:var(--ink);stroke-width:1.4"/>`+(r>=13?T(x,y+5,el,{s:Math.round(r*.9),b:1,c:el==='H'||el==='S'?'#222':'#fff'}):'')};
const h2o=(x,y,s=1,a=0)=>{const c=Math.cos(a),si=Math.sin(a),pt=(dx,dy)=>[x+(dx*c-dy*si)*s,y+(dx*si+dy*c)*s];const [hx1,hy1]=pt(-15,11),[hx2,hy2]=pt(15,11);return atom(hx1,hy1,8*s,'H')+atom(hx2,hy2,8*s,'H')+atom(x,y,12*s,'O')};

/* 1. du microscopique au macroscopique */
function micro(p){let s=bench;const k=ease(seg(p,.1,.5));
  s+=`<path d="M150 150C150 150 105 215 105 245a45 45 0 0 0 90 0C195 215 150 150 150 150z" style="fill:${G.WATER};stroke:var(--acc);stroke-width:2.5"/>`+T(150,325,'une goutte d’eau',{b:1})+T(150,345,'V ≈ 0,05 mL',{s:13,c:'var(--mut)'});
  if(k>0){s+=`<line x1="168" y1="235" x2="${lerp(168,330,k)}" y2="${lerp(235,200,k)}" style="stroke:var(--mut);stroke-dasharray:4 4"/>`;
    let inner='';for(let i=0;i<14;i++)inner+=h2o(380+rnd(i,1)*180,95+rnd(i,2)*190,.85,rnd(i,3)*6+p*2*(i%2?1:-1));s+=zoom(470,190,Math.max(1,115*k),inner)}
  if(p>.55)s+=T(470,340,'≈ 1,7 × 10²¹ molécules d’eau',{b:1,s:18});
  if(p>.75)s+=bubble(40,30,300,'beaucoup trop pour les compter une à une');return s}
/* 2. la mole : des paquets */
function paquets(p){let s='';const g=ease(seg(p,.15,.55));
  for(let i=0;i<48;i++){const b=Math.floor(i/12),j=i%12;const x0=60+rnd(i,4)*480,y0=50+rnd(i,5)*150;const x1=70+b*125+(j%4)*22+12,y1=70+Math.floor(j/4)*26+12;s+=`<circle cx="${lerp(x0,x1,g)}" cy="${lerp(y0,y1,g)}" r="8" style="fill:var(--acc);opacity:.85"/>`}
  if(g>.9)for(let b=0;b<4;b++)s+=`<rect x="${70+b*125}" y="70" width="96" height="84" rx="10" style="fill:none;stroke:var(--ink);stroke-width:2"/>`+T(118+b*125,180,'1 mol',{b:1});
  if(p>.6)s+=T(300,240,'1 mole = N_{A} = 6,02 × 10²³ entités',{b:1,s:20});
  if(p>.75)s+=T(300,320,'n = N / N_{A}',{b:1,s:30,c:'var(--acc-ink)'});
  if(p>.88)s+=T(300,385,'n en mol · N sans unité · N_{A} en mol⁻¹',{s:14,c:'var(--mut)'});return s}
/* 3. masse molaire moléculaire */
function molaire(p){let s='';const k=ease(seg(p,0,.3));
  s+=h2o(150,150,2.3*Math.max(.2,k));
  if(p>.2)s+=T(150,250,'H₂O',{b:1,s:26});
  if(p>.3)s+=T(290,110,'M(H) = 1,0 g·mol⁻¹',{a:'start',s:17})+T(290,140,'M(O) = 16,0 g·mol⁻¹',{a:'start',s:17});
  if(p>.5)s+=T(290,200,'M(H₂O) = 2 × M(H) + M(O)',{a:'start',s:19,b:1});
  if(p>.68)s+=T(290,240,'= 2 × 1,0 + 16,0',{a:'start',s:19});
  if(p>.82)s+=T(290,285,'= 18,0 g·mol⁻¹',{a:'start',s:22,b:1,c:'var(--acc-ink)'});
  if(p>.9)s+=bubble(40,330,520,'on additionne les masses molaires de tous les atomes');return s}
/* 4. à partir d’une masse */
function balance(m,on=true){let s=`<rect x="90" y="300" width="220" height="84" rx="10" style="fill:var(--soft);stroke:var(--ink);stroke-width:2"/><rect x="110" y="318" width="110" height="40" rx="5" style="fill:var(--card);stroke:var(--ink);stroke-width:1.5"/>`+T(212,345,on?fr(m,2)+' g':'',{s:20,b:1,a:'end'})+`<rect x="235" y="328" width="56" height="20" rx="6" style="fill:var(--card);stroke:var(--ink)"/>`+T(263,343,'TARE',{s:11,b:1})+`<rect x="130" y="286" width="140" height="10" rx="3" style="fill:var(--line);stroke:var(--ink)"/>`;return s}
function masse(p,m=15.4,M=24.3,el='Mg'){let s=bench;const k=ease(seg(p,.05,.45)),mm=m*k;s+=balance(mm);
  s+=`<path d="M150 284q50 14 100 0" style="fill:var(--card);stroke:var(--ink);stroke-width:1.5"/>`;if(k>0)s+=`<path d="M${200-30*k} 282q${30*k} ${-22*k} ${60*k} 0z" style="fill:#c9ced6;stroke:var(--ink)"/>`;
  s+=T(200,265,el==='Mg'?'magnésium en poudre':'',{s:13,c:'var(--mut)'});
  if(p>.5)s+=T(450,110,'n = m / M',{b:1,s:30,c:'var(--acc-ink)'});
  if(p>.65)s+=T(450,190,'n = '+fr(m,1)+' / '+fr(M,1),{s:20});
  if(p>.8)s+=T(450,245,'n = '+fr(m/M,3)+' mol',{s:22,b:1});
  if(p>.9)s+=T(450,300,'m en g · M en g·mol⁻¹',{s:13,c:'var(--mut)'});return s}
/* 5. à partir d’un volume de liquide */
function eprouvette(x,by,V,Vmax,col){const h=230,lv=h*V/Vmax;let s=`<rect x="${x-22}" y="${by-h-20}" width="44" height="${h+20}" rx="4" style="fill:var(--card);stroke:var(--ink);stroke-width:2"/>`;if(V>0)s+=`<rect x="${x-20}" y="${by-lv}" width="40" height="${lv-2}" style="fill:${col}"/>`;for(let i=1;i<=4;i++){const y=by-h*i/4;s+=`<line x1="${x+8}" x2="${x+22}" y1="${y}" y2="${y}" style="stroke:var(--ink)"/>`+T(x+28,y+4,String(Vmax*i/4),{a:'start',s:11})}
  return s+`<rect x="${x-40}" y="${by}" width="80" height="8" rx="3" style="fill:var(--ink)"/>`}
function liquide(p){let s=bench;const k=ease(seg(p,0,.35));s+=eprouvette(130,376,200*k,200,'rgba(240,200,80,.45)')+T(130,108,'éthanol C₂H₆O',{b:1,s:14});
  if(p>.35)s+=T(410,90,'V = 200 mL',{s:18})+T(410,118,'ρ = 0,78 g·mL⁻¹',{s:18})+T(410,146,'M = 46,0 g·mol⁻¹',{s:18});
  if(p>.5)s+=T(410,200,'m = ρ × V = 156 g',{s:20,b:1});
  if(p>.65)s+=T(410,265,'n = \\frac{ρ × V}{M}',{s:28,b:1,c:'var(--acc-ink)'});
  if(p>.82)s+=T(410,340,'n = 156 / 46,0 = 3,4 mol',{s:20,b:1});return s}
/* 6. à partir d’un volume de gaz */
function gaz(p){let s='';const gs=[['H₂','#f2f2f2'],['O₂','#e4572e'],['CO₂','#3a3f47']];
  gs.forEach(([n,c],i)=>{const k=ease(seg(p,i*.15,i*.15+.3));if(k<=0)return;const x=60+i*180,sz=120*k;s+=`<rect x="${x+60-sz/2}" y="${170-sz/2}" width="${sz}" height="${sz}" rx="8" style="fill:${G.WATER};stroke:var(--acc);stroke-width:2"/>`;for(let j=0;j<10*k;j++)s+=`<circle cx="${x+15+rnd(j,i+1)*90}" cy="${125+rnd(j,i+7)*90}" r="5" style="fill:${c};stroke:var(--ink)"/>`;
    s+=T(x+60,260,'1 mol de '+n,{b:1})+T(x+60,282,'24,0 L',{s:14,c:'var(--mut)'})});
  if(p>.6)s+=T(300,330,'n = V_{gaz} / V_{m}',{b:1,s:28,c:'var(--acc-ink)'});
  if(p>.8)s+=T(300,385,'V_{m} = 24,0 L·mol⁻¹ à 20 °C ; 22,4 L·mol⁻¹ à 0 °C',{s:14});return s}
/* 7. concentrations */
function solution(p){let s=bench;s+=fiole(160,376,1.25,1,CU,'',false);let pts='';for(let i=0;i<26;i++)pts+=`<circle cx="${160+(rnd(i,9)-.5)*70}" cy="${318+(rnd(i,10)-.5)*44}" r="4" style="fill:#1d4fa8"/>`;if(p>.1)s+=pts;
  s+=T(160,405,'V solution',{s:13,b:1});if(p>.2)s+=T(222,322,'← soluté dissous : n (ou m)',{a:'start',s:13,b:1});
  if(p>.35)s+=T(440,90,'C = n / V',{s:28,b:1,c:'var(--acc-ink)'})+T(440,140,'en mol·L⁻¹',{s:13,c:'var(--mut)'});
  if(p>.55)s+=T(440,190,'C_{m} = m / V',{s:28,b:1,c:'var(--acc-ink)'})+T(440,235,'en g·L⁻¹',{s:13,c:'var(--mut)'});
  if(p>.75)s+=T(440,285,'C_{m} = C × M',{s:30,b:1})+`<rect x="350" y="250" width="180" height="50" rx="8" style="fill:none;stroke:var(--acc);stroke-width:2.5"/>`;
  if(p>.88)s+=bubble(300,345,270,'ne pas confondre C_{m} et ρ !');return s}
/* 8. dilution */
function dilution(p){let s=bench;const k=ease(seg(p,.1,.45)),k2=ease(seg(p,.45,.8));
  s+=beaker(40,230,110,154,.8,CU,'');for(let i=0;i<24;i++)s+=`<circle cx="${52+rnd(i,2)*86}" cy="${270+rnd(i,3)*100}" r="4" style="fill:#1d4fa8"/>`;s+=T(95,215,'mère : C_{mère}',{b:1,s:14});
  const px=lerp(95,300,k2);s+=pipette(px,lerp(330,250,k)+(k2>0?-60*Math.sin(Math.PI*k2):0),180,k>0?.9*(1-ease(seg(p,.8,.9))):0,CU,true);
  s+=fiole(440,376,1.35,k2>=1?Math.min(1,ease(seg(p,.8,1))):.0,'rgba(40,110,220,.22)','',false);
  if(p>.8)for(let i=0;i<6;i++)s+=`<circle cx="${440+(rnd(i,6)-.5)*76}" cy="${322+(rnd(i,7)-.5)*44}" r="4" style="fill:#1d4fa8"/>`;
  s+=T(440,410,'fille : C_{fille}',{b:1,s:14});
  if(p>.85)s+=bubble(20,20,330,'n_{mère} = n_{fille}  ⇒  C_{mère} V_{mère} = C_{fille} V_{fille}');return s}
const SL_C=[
 {title:'Un nombre gigantesque d’entités',dur:7,html:`<p>Même un tout petit échantillon de matière contient un nombre gigantesque d’entités chimiques (atomes, molécules, ions).</p><p>Pour les compter, le chimiste les regroupe par <b>paquets</b> : c’est la <b>mole</b>.</p>`,frame:micro},
 {title:'La mole et la constante d’Avogadro',dur:8,html:`<p>Une mole est un paquet de <b>N<sub>A</sub> = 6,02 × 10²³</b> entités identiques. N<sub>A</sub> est la constante d’Avogadro.</p><p class="f">n = N / N<sub>A</sub></p><p>n : quantité de matière (mol) ; N : nombre d’entités ; N<sub>A</sub> en mol⁻¹.</p>`,frame:paquets},
 {title:'La masse molaire',dur:8,html:`<p>La <b>masse molaire atomique</b> M(X) est la masse d’une mole d’atomes X (classification périodique, en g·mol⁻¹).</p><p>La <b>masse molaire moléculaire</b> est la somme des masses molaires des atomes de la molécule.</p><p class="small">Un ion a la même masse molaire que l’atome dont il provient : la masse des électrons est négligeable.</p>`,frame:molaire},
 {title:'Quantité de matière et masse',dur:8,html:`<p>On pèse l’échantillon, puis :</p><p class="f">n = m / M</p><p>Exemple : 15,4 g de magnésium, avec M(Mg) = 24,3 g·mol⁻¹.</p>`,frame:p=>masse(p)},
 {title:'Quantité de matière d’un liquide',dur:8,html:`<p>Pour un liquide, on mesure un volume. Sa masse vaut m = ρ × V, donc :</p><p class="f">n = \\frac{ρ × V}{M}</p><p class="small">Attention aux unités : si ρ est en g·mL⁻¹, V doit être en mL.</p>`,frame:liquide},
 {title:'Quantité de matière d’un gaz',dur:8,html:`<p>À température et pression données, une mole de n’importe quel gaz occupe le même volume : le <b>volume molaire</b> V<sub>m</sub>.</p><p class="f">n = V<sub>gaz</sub> / V<sub>m</sub></p><p class="small">V en L et V<sub>m</sub> en L·mol⁻¹.</p>`,frame:gaz},
 {title:'Les concentrations',dur:9,html:`<p><b>Concentration en quantité de matière</b> : C = n / V (mol·L⁻¹).</p><p><b>Concentration en masse</b> : C<sub>m</sub> = m / V (g·L⁻¹).</p><p class="f">C<sub>m</sub> = C × M</p><p class="small">C<sub>m</sub> : masse de soluté par litre de solution ; ρ : masse de solution par litre de solution.</p>`,frame:solution},
 {title:'La dilution',dur:9,html:`<p>Diluer, c’est ajouter du solvant. La quantité de soluté prélevée dans la solution mère se retrouve entièrement dans la solution fille :</p><p class="f">C<sub>mère</sub> × V<sub>mère</sub> = C<sub>fille</sub> × V<sub>fille</sub></p><p>Facteur de dilution : F = C<sub>mère</sub> / C<sub>fille</sub> = V<sub>fille</sub> / V<sub>mère</sub>.</p>`,frame:dilution}];

/* animation : préparer une solution par dissolution */
function diss(step,p){let s=bench;const st=Math.min(5,step);
  if(st<=1)s+=balance(st===0?ease(seg(p,.2,.8))*4.99:4.99);
  if(st<=1){s+=`<path d="M150 284q50 14 100 0" style="fill:var(--card);stroke:var(--ink);stroke-width:1.5"/>`;const k=st===0?ease(seg(p,.2,.8)):1-ease(seg(p,.3,.7));if(k>0)s+=`<path d="M${200-30*k} 282q${30*k} ${-22*k} ${60*k} 0z" style="fill:#2e66c7;stroke:var(--ink)"/>`}
  const lev=st<2?0:st===2?.45*ease(seg(p,.1,.7)):st===3?.45:st===4?lerp(.45,1,ease(seg(p,.1,.85))):1;
  const tilt=st===5?90*(1-Math.cos(p*Math.PI*6)):(st===3?Math.sin(p*Math.PI*8)*12:0);
  s+=`<g transform="rotate(${tilt} 430 ${st===5?245:300})">`+fiole(430,376,1.3,lev,st>=3?(st===3&&p<.6?'rgba(40,110,220,.3)':CU):G.WATER,'100 mL',st===3||st===5)+((st===1&&p>.6)||st===2||(st===3&&p<.5)?`<path d="M410 371q20 ${st===3?-10+16*p:-12} 40 0z" style="fill:#2e66c7;stroke:var(--ink);stroke-width:.8"/>`:'')+`</g>`;
  if(st===1)s+=`<path d="M410 ${150}h40l-14 30v40h-12v-40z" style="fill:var(--card);stroke:var(--ink);stroke-width:1.5"/>`+(p>.3&&p<.75?`<circle cx="430" cy="${200+60*seg(p,.3,.75)}" r="5" style="fill:#2e66c7"/>`:'');
  if(st===2||st===4)s+=pissette(345,250,35);
  if(st===1&&p>.75)s+=pissette(345,170,35);
  const tx=['① peser m = C × V × M dans une coupelle sur la balance tarée','② introduire le solide dans la fiole avec un entonnoir, puis rincer','③ remplir aux deux tiers d’eau distillée','④ boucher et agiter jusqu’à dissolution complète','⑤ compléter jusqu’au trait de jauge (bas du ménisque sur le trait)','⑥ boucher et homogénéiser par retournements'][st];
  return s+bubble(20,20,560,tx)}
const SL_D=[
 {title:'Calculer puis peser la masse',dur:6,html:`<p>Pour préparer V = 100,0 mL de sulfate de cuivre à C = 0,200 mol·L⁻¹ (M = 249,6 g·mol⁻¹) :</p><p class="f">m = C × V × M = 0,200 × 0,1000 × 249,6 = 4,99 g</p><p>On tare la balance avec la coupelle, puis on pèse.</p>`,frame:p=>diss(0,p)},
 {title:'Introduire le solide',dur:6,html:`<p>On verse le solide dans la fiole jaugée à l’aide d’un entonnoir, puis on <b>rince</b> coupelle et entonnoir à l’eau distillée au-dessus de la fiole : aucun grain ne doit être perdu.</p>`,frame:p=>diss(1,p)},
 {title:'Remplir aux deux tiers',dur:5,html:`<p>On ajoute de l’eau distillée jusqu’aux deux tiers environ de la fiole.</p>`,frame:p=>diss(2,p)},
 {title:'Dissoudre',dur:5,html:`<p>On bouche et on agite jusqu’à <b>dissolution complète</b> du solide.</p>`,frame:p=>diss(3,p)},
 {title:'Compléter au trait de jauge',dur:6,html:`<p>On complète avec de l’eau distillée, à la fin goutte à goutte, jusqu’à ce que le <b>bas du ménisque</b> soit sur le trait de jauge.</p>`,frame:p=>diss(4,p)},
 {title:'Homogénéiser',dur:5,html:`<p>On bouche et on retourne plusieurs fois la fiole : la solution a la même concentration partout.</p><p class="small">Seule la verrerie jaugée permet une concentration précise.</p>`,frame:p=>diss(5,p)}];

/* exercice guidé : le sirop du pharmacien */
const EXO={kick:'Exercice',vars:()=>{const m=PICK([20,25,30,34.2]),F=PICK([2,4,5,10]),V1=PICK([50,100]);const C0=m/342/0.1;return{m,F,V1,C0,C1:C0/F,V0:V1/F}},stages:[
 {title:'La masse molaire du saccharose',kind:'num',html:`<p>Un pharmacien prépare un sirop en dissolvant du saccharose C₁₂H₂₂O₁₁ dans de l’eau.</p><p>Données : M(H) = 1,0 ; M(C) = 12,0 ; M(O) = 16,0 g·mol⁻¹.</p>`,q:'Calcule la masse molaire du saccharose.',u:'g·mol⁻¹',a:342,tol:.004,hints:['Compte les atomes de chaque élément.','M = 12 × M(C) + 22 × M(H) + 11 × M(O).'],ok:'M = 12 × 12,0 + 22 × 1,0 + 11 × 16,0 = 342,0 g·mol⁻¹.',frame:p=>molaire(1)},
 {title:'La quantité de saccharose',kind:'num',html:v=>`<p>Il dissout m = ${fr(v.m,1)} g de saccharose (M = 342,0 g·mol⁻¹) pour obtenir V = 100,0 mL de sirop S₀.</p>`,q:'Quelle quantité de matière de saccharose a-t-il dissoute ?',u:'mol',a:v=>v.m/342,tol:.02,hints:['n = m / M.'],frame:(p,c,v)=>masse(1,v.m,342,'')},
 {title:'La concentration du sirop',kind:'num',html:v=>`<p>n = ${fr(v.m/342,4).replace(/0+$/,'')} mol dans V = 100,0 mL.</p>`,q:'Calcule la concentration C₀ du sirop en mol·L⁻¹.',u:'mol·L⁻¹',a:v=>v.C0,tol:.02,hints:['C = n / V, avec V en litres.','V = 100,0 mL = 0,1000 L.'],frame:p=>solution(1)},
 {title:'La concentration en masse',kind:'num',html:v=>`<p>m = ${fr(v.m,1)} g de saccharose dans V = 100,0 mL de sirop.</p>`,q:'Calcule la concentration en masse C<sub>m</sub> du sirop.',u:'g·L⁻¹',a:v=>v.m/.1,tol:.01,hints:['C<sub>m</sub> = m / V, V en litres.','Tu peux vérifier : C<sub>m</sub> = C × M.'],frame:p=>solution(1)},
 {title:'Le facteur de dilution',kind:'num',html:v=>`<p>On veut préparer V₁ = ${v.V1},0 mL d’une solution S₁ de concentration C₁ = ${sci(v.C1,2)} mol·L⁻¹ à partir de S₀ (C₀ = ${sci(v.C0,2)} mol·L⁻¹).</p>`,q:'Calcule le facteur de dilution F.',a:v=>v.F,tol:.02,hints:['F = C₀ / C₁.'],frame:p=>dilution(1)},
 {title:'Le volume à prélever',kind:'num',html:v=>`<p>F = ${v.F} et V₁ = ${v.V1},0 mL.</p>`,q:'Quel volume V₀ de sirop S₀ faut-il prélever ?',u:'mL',a:v=>v.V0,tol:.01,hints:['F = V₁ / V₀, donc V₀ = V₁ / F.'],frame:p=>dilution(.5)},
 {title:'La verrerie',kind:'choice',html:v=>`<p>Il faut prélever V₀ = ${fr(v.V0,1)} mL de S₀ et obtenir V₁ = ${v.V1},0 mL de S₁.</p>`,q:'Quelle verrerie choisir ?',opts:v=>['une éprouvette graduée et un bécher',`une pipette jaugée de ${fr(v.V0,0)} mL et une fiole jaugée de ${v.V1} mL`,'une burette graduée et un erlenmeyer'],a:1,why:['L’éprouvette et le bécher ne sont pas assez précis.','','La burette sert aux titrages et l’erlenmeyer n’a pas de trait de jauge.'],ok:'La verrerie jaugée est la plus précise.',frame:p=>dilution(1)},
 {title:'Bilan',kind:'end',html:`<p>C’est terminé.</p>`,end:`<div class="q"><p class="lab">Tu sais maintenant</p><ul><li>Calculer une masse molaire moléculaire.</li><li>Passer d’une masse à une quantité de matière : n = m / M.</li><li>Calculer C = n / V et C<sub>m</sub> = m / V.</li><li>Préparer une dilution : facteur F, volume à prélever, verrerie jaugée.</li></ul></div><p>Dans <b>Manipuler</b>, réalise toi-même une dilution, comme en TP.</p>`,frame:p=>dilution(1)}]};

window.CHAP={num:1,level:'premiere',chip:'1',theme:'matiere',themeName:'Première spé · Constitution et transformations de la matière',title:'La mole',tabs:[
 {id:'cours',label:'Cours animé',type:'slides',kick:'Cours',slides:SL_C},
 {id:'dissolution',label:'Préparer une solution',type:'slides',kick:'Animation',slides:SL_D},
 {id:'exercice',label:'Exercice guidé',type:'exo',...EXO},
 {id:'paillasse',label:'Manipuler 🖐',type:'bench',noPH:true,sol:'de sulfate de cuivre (II)',scenarios:[[10,100,10],[5,50,10],[4,100,25],[20,100,5],[5,100,20],[2,100,50],[10,50,5],[5,250,50],[25,250,10],[10,250,25]]}]};
}
