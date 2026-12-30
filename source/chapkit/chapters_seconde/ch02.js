{
/* Seconde · Chapitre 2 · Solutions aqueuses */
const {t:T,arrow,bubble,ease,seg,lerp,plot,beaker}=G;
const fr=(x,d)=>x.toFixed(d).replace('.',',');
const bk=(x,y,w,h,lev,c)=>`<path d="M${x} ${y} L${x} ${y+h} Q${x} ${y+h+8} ${x+8} ${y+h+8} L${x+w-8} ${y+h+8} Q${x+w} ${y+h+8} ${x+w} ${y+h} L${x+w} ${y}" style="fill:none;stroke:var(--ink);stroke-width:2.5"/><rect x="${x+2}" y="${y+h+6-lev*h}" width="${w-4}" height="${lev*h}" style="fill:${c}"/>`;
const blue=a=>`rgba(40,110,200,${a})`;
/* 1. soluté / solvant / solution */
function dissolution(p){let s='';const k=ease(seg(p,.15,.75));s+=bk(220,130,160,180,.7,blue(.15+.45*k));for(let i=0;i<14;i++){const x0=300+(i%5-2)*12,y0=lerp(80,300,ease(seg(p,0,.3))),xs=lerp(x0,230+(i*37%140),k),ys=lerp(y0,200+(i*53%100),k);if(p>0)s+=`<rect x="${xs-4}" y="${ys-4}" width="8" height="8" style="fill:var(--acc);opacity:${1-.6*k}"/>`}
  s+=T(110,120,'soluté',{s:16,b:1,c:'var(--acc-ink)'})+T(110,142,'(sucre, sel…)',{s:12,c:'var(--mut)'})+T(490,250,'solvant : eau',{s:16,b:1})+T(300,370,k>.9?'solution aqueuse':'',{s:18,b:1,c:'var(--acc-ink)'});return s}
/* 2. concentration en masse */
function cm(p){let s='';s+=bk(100,140,140,160,.6,blue(.3))+T(170,340,'m = 5,0 g dans V = 0,250 L',{s:14,b:1});if(p>.35)s+=T(430,140,'C_{m} = m / V',{s:24,b:1});if(p>.55)s+=T(430,190,'C_{m} = 5,0 g ÷ 0,250 L',{s:16});if(p>.75)s+=T(430,230,'C_{m} = 20 g/L',{s:20,b:1,c:'var(--acc-ink)'});
  if(p>.88)s+=bubble(300,300,280,'à ne pas confondre avec la masse volumique ρ');return s}
/* 3. solubilité, saturation */
function satur(p){let s=bk(220,130,160,180,.7,blue(.5));const added=Math.floor(p*12);const dis=Math.min(added,7);s+=T(300,90,'sel ajouté : '+added*50+' g dans 1 L',{s:15,b:1});
  if(added>7){for(let i=0;i<added-7;i++)s+=`<rect x="${240+i*22}" y="${300}" width="16" height="10" rx="2" style="fill:#fff;stroke:var(--ink)"/>`;s+=T(300,360,'solution saturée : le sel ne se dissout plus',{s:15,b:1,c:'var(--mouvement)'})}
  else s+=T(300,360,'tout se dissout',{s:15,b:1,c:'var(--acc-ink)'});s+=T(510,200,'s(NaCl) ≈ 360 g/L',{s:14,b:1})+T(510,222,'à 20 °C',{s:12,c:'var(--mut)'});return s}
/* 4. dilution */
function dilution(p){let s='';s+=bk(80,150,100,150,.8,blue(.75))+T(130,340,'solution mère',{s:13,b:1})+T(130,360,'C = 20 g/L',{s:12});const k=ease(seg(p,.2,.6));
  s+=`<rect x="${125}" y="${lerp(80,120,k)}" width="10" height="100" style="fill:#fff;stroke:var(--ink)"/>`;if(p>.4)s+=arrow(200,220,300,220,'var(--ink)');
  const k2=ease(seg(p,.5,.95));s+=`<path d="M380 120 L380 230 Q340 250 340 290 Q340 330 420 330 Q500 330 500 290 Q500 250 460 230 L460 120" style="fill:none;stroke:var(--ink);stroke-width:2.5"/>`;s+=`<clipPath id="fio"><path d="M380 120 L380 230 Q340 250 340 290 Q340 330 420 330 Q500 330 500 290 Q500 250 460 230 L460 120Z"/></clipPath><rect x="335" y="${330-180*k2}" width="170" height="${180*k2}" clip-path="url(#fio)" style="fill:${blue(.75/5)}"/>`;
  s+=`<line x1="370" x2="470" y1="150" y2="150" style="stroke:var(--ink);stroke-width:2"/>`+T(420,360,'solution fille',{s:13,b:1})+T(420,380,'C = 4 g/L : F = 5',{s:12});if(p>.85)s+=T(300,40,'la masse de soluté se conserve : C_{mère} V_{mère} = C_{fille} V_{fille}',{s:15,b:1,c:'var(--acc-ink)'});return s}
/* 5. échelle de teintes */
function teintes(p,inc=4.6){let s='';const C=[2,4,6,8,10];C.forEach((c,i)=>{const x=80+i*90;s+=`<rect x="${x}" y="100" width="40" height="160" rx="8" style="fill:${blue(.08+c/12)};stroke:var(--ink)"/>`+T(x+20,290,c+' g/L',{s:13,b:1})});
  if(p>.4){const k=ease(seg(p,.4,.7));s+=`<rect x="${lerp(520,215,k)}" y="${lerp(100,330,k*0)}" width="40" height="160" rx="8" style="fill:${blue(.08+inc/12)};stroke:var(--mouvement);stroke-width:3"/>`+T(lerp(540,235,k),90,'S ?',{s:14,b:1,c:'var(--mouvement)'})}
  if(p>.8)s+=T(300,360,'teinte entre 4 et 6 g/L : C ≈ 5 g/L',{s:16,b:1,c:'var(--acc-ink)'});return s}
/* 6. dosage par étalonnage (masse volumique) */
function etalon(p,Cx=110){const pts=[[0,1.000],[50,1.019],[100,1.038],[150,1.057],[200,1.076]];const ser=[{pts:pts.slice(0,Math.ceil(ease(seg(p,0,.4))*5)),dots:1,c:'var(--acc)'}];if(p>.4)ser.push({pts:[[0,1],[220,1.0836]],c:'var(--acc)',w:2});
  const Pl=plot(90,40,450,300,[0,220],[.99,1.09],ser,'C_m (g/L)','ρ (g/mL)',{tx:[0,50,100,150,200],ty:[1,1.02,1.04,1.06,1.08]});let s=Pl.svg;const r=1+Cx*.00038;
  if(p>.6)s+=`<line x1="${Pl.X(0)}" x2="${Pl.X(Cx)}" y1="${Pl.Y(r)}" y2="${Pl.Y(r)}" style="stroke:var(--mouvement);stroke-dasharray:5 4;stroke-width:2"/>`+T(Pl.X(0)+60,Pl.Y(r)-8,'ρ mesurée',{s:12,b:1,c:'var(--mouvement)'});
  if(p>.75)s+=`<line x1="${Pl.X(Cx)}" x2="${Pl.X(Cx)}" y1="${Pl.Y(r)}" y2="${Pl.Y(.99)}" style="stroke:var(--mouvement);stroke-dasharray:5 4;stroke-width:2"/>`+T(Pl.X(Cx),Pl.Y(.99)+40,'C = '+Cx+' g/L',{s:14,b:1,c:'var(--mouvement)'});return s}

const SL_C=[
 {title:'Solution, soluté, solvant',dur:8,html:`<p>Une <b>solution</b> s’obtient en dissolvant un <b>soluté</b> (solide, liquide ou gaz) dans un <b>solvant</b>. Si le solvant est l’eau, c’est une <b>solution aqueuse</b>.</p>`,frame:dissolution},
 {title:'La concentration en masse',dur:10,html:`<p class="f">C_{m} = \\frac{m_{soluté}}{V_{solution}}</p><p>C<sub>m</sub> en g/L, m en g, V en L.</p><p class="small">Même unité que la masse volumique ρ = m<sub>solution</sub> / V<sub>solution</sub>, mais ce n’est pas la même grandeur.</p>`,frame:cm},
 {title:'Solubilité et saturation',dur:9,html:`<p>La <b>solubilité</b> s est la concentration en masse maximale de soluté que l’on peut dissoudre. Elle dépend de la température.</p><p>Au-delà, la solution est <b>saturée</b> : le soluté en excès reste solide.</p>`,frame:satur},
 {title:'Dissolution et dilution',dur:11,html:`<p><b>Dilution</b> : ajout de solvant à une solution mère, sans ajouter de soluté. On obtient une solution fille moins concentrée.</p><p class="f">F = \\frac{V_{fille}}{V_{mère}} = \\frac{C_{mère}}{C_{fille}}</p><p>La masse de soluté est conservée : C<sub>mère</sub> × V<sub>mère</sub> = C<sub>fille</sub> × V<sub>fille</sub>.</p>`,frame:dilution},
 {title:'L’échelle de teintes',dur:9,html:`<p>On prépare des solutions de concentrations connues (solutions étalons), puis on compare la teinte de la solution inconnue : sa concentration est encadrée.</p>`,frame:p=>teintes(p)},
 {title:'Le dosage par étalonnage',dur:11,html:`<p>On mesure une grandeur (ici la masse volumique) pour des solutions étalons, on trace la <b>courbe d’étalonnage</b>, puis on y reporte la mesure faite sur la solution inconnue.</p>`,frame:p=>etalon(p)}];

/* exercice guidé */
const EXO={kick:'Exercice',vars:()=>({m:PICK([2.5,5,7.5,10,12]),V:PICK([100,200,250,500]),F:PICK([2,4,5,10]),Vf:PICK([50,100,200])}),stages:[
 {title:'Concentration en masse',kind:'num',html:v=>`<p>On dissout m = ${fr(v.m,1)} g de sucre dans de l’eau pour obtenir V = ${v.V} mL de solution.</p>`,q:'Calcule C<sub>m</sub>.',u:'g/L',a:v=>v.m/(v.V/1000),tol:.02,hints:['Convertis V en litres.','C<sub>m</sub> = m / V.'],frame:cm},
 {title:'Masse à peser',kind:'num',html:v=>`<p>On veut préparer ${v.Vf} mL d’une solution à ${fr(v.m/(v.V/1000),0)} g/L.</p>`,q:'Quelle masse de soluté faut-il peser ?',u:'g',a:v=>v.m/(v.V/1000)*v.Vf/1000,tol:.02,hints:['m = C<sub>m</sub> × V, avec V en L.'],frame:dissolution},
 {title:'Facteur de dilution',kind:'num',html:v=>`<p>On veut diluer ${v.F} fois la solution pour en obtenir ${v.Vf} mL.</p>`,q:'Quel volume de solution mère faut-il prélever ?',u:'mL',a:v=>v.Vf/v.F,tol:.01,hints:['V<sub>mère</sub> = V<sub>fille</sub> / F.'],frame:dilution},
 {title:'Concentration fille',kind:'num',html:v=>`<p>Solution mère : ${fr(v.m/(v.V/1000),0)} g/L, diluée ${v.F} fois.</p>`,q:'Concentration de la solution fille ?',u:'g/L',a:v=>v.m/(v.V/1000)/v.F,tol:.01,hints:['C<sub>fille</sub> = C<sub>mère</sub> / F.'],frame:dilution},
 {title:'Échelle de teintes',kind:'choice',html:`<p>La solution S a une teinte comprise entre celles des étalons à 4 et 6 g/L.</p>`,q:'Que peut-on dire de sa concentration ?',opts:['elle est comprise entre 4 et 6 g/L','elle vaut exactement 5 g/L','elle est supérieure à 6 g/L'],a:0,hints:['Une échelle de teintes donne un encadrement.'],frame:p=>teintes(1)},
 {title:'Bilan',kind:'end',html:`<p>C’est terminé.</p>`,end:`<div class="q"><p class="lab">Tu sais maintenant</p><ul><li>Calculer une concentration en masse.</li><li>Préparer une solution par dissolution ou dilution.</li><li>Déterminer une concentration par étalonnage.</li></ul></div><p>Dans <b>Manipuler</b>, réalise une dilution avec la bonne verrerie.</p>`,frame:p=>etalon(1)}]};

window.CHAP={num:2,level:'seconde',chip:'2',theme:'matiere',themeName:'Seconde · Constitution et transformations de la matière',title:'Solutions aqueuses',tabs:[
 {id:'cours',label:'Cours animé',type:'slides',kick:'Cours',slides:SL_C},
 {id:'exercice',label:'Exercice guidé',type:'exo',...EXO},
 {id:'paillasse',label:'Manipuler 🖐',type:'bench',noPH:true,unit:'g/L',c0:[10,20,50,100],sol:'de sirop de menthe',scenarios:[[10,100,10],[5,50,10],[4,100,25],[20,100,5],[5,100,20],[2,100,50],[10,50,5],[5,250,50],[25,250,10],[10,250,25]]}]};
}
