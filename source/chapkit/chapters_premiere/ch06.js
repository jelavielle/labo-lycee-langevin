{
/* Première spécialité · Chapitre 6 · Lentilles minces */
const {t:T,arrow,bubble,ease,seg,lerp}=G;
const fr=(x,d)=>x.toFixed(d).replace('.',',');
const OX=330,AY=230,SC=24;/* 1 cm = 24 px ; axe à y = 230 ; lentille en x = 330 */
const X=cm=>OX+cm*SC,Yc=cm=>AY-cm*SC;
const R='var(--energie)',BL='var(--mouvement)',GR='var(--ondes)';
const axe=()=>`<line x1="10" x2="590" y1="${AY}" y2="${AY}" style="stroke:var(--ink);stroke-width:1.5"/>`+T(585,AY-8,'Δ',{s:14,b:1,a:'end'});
const lensConv=(h=150,x=OX)=>`<line x1="${x}" x2="${x}" y1="${AY-h/2}" y2="${AY+h/2}" style="stroke:var(--ink);stroke-width:3"/><path d="M${x-9} ${AY-h/2+12}L${x} ${AY-h/2}L${x+9} ${AY-h/2+12}M${x-9} ${AY+h/2-12}L${x} ${AY+h/2}L${x+9} ${AY+h/2-12}" style="fill:none;stroke:var(--ink);stroke-width:3"/>`;
const lensDiv=(h=150,x=OX)=>`<line x1="${x}" x2="${x}" y1="${AY-h/2}" y2="${AY+h/2}" style="stroke:var(--ink);stroke-width:3"/><path d="M${x-9} ${AY-h/2-10}L${x} ${AY-h/2}L${x+9} ${AY-h/2-10}M${x-9} ${AY+h/2+10}L${x} ${AY+h/2}L${x+9} ${AY+h/2+10}" style="fill:none;stroke:var(--ink);stroke-width:3"/>`;
const pt=(x,lab,dy=18)=>`<line x1="${x}" x2="${x}" y1="${AY-5}" y2="${AY+5}" style="stroke:var(--ink);stroke-width:2"/>`+T(x,AY+dy,lab,{s:14,b:1});
const ray=(pts,col,k=1,dash=false)=>{let L=0;const seg2=[];for(let i=1;i<pts.length;i++){const l=Math.hypot(pts[i][0]-pts[i-1][0],pts[i][1]-pts[i-1][1]);seg2.push(l);L+=l}let rem=L*k,d=`M${pts[0][0]} ${pts[0][1]}`;for(let i=1;i<pts.length&&rem>0;i++){const f=Math.min(1,rem/seg2[i-1]);d+=`L${lerp(pts[i-1][0],pts[i][0],f)} ${lerp(pts[i-1][1],pts[i][1],f)}`;rem-=seg2[i-1]}return `<path d="${d}" style="fill:none;stroke:${col};stroke-width:2.5;${dash?'stroke-dasharray:6 5':''}"/>`};
const objArrow=(xa,hcm,col='var(--ink)',lab='')=>{const y=Yc(hcm);return `<line x1="${xa}" x2="${xa}" y1="${AY}" y2="${y}" style="stroke:${col};stroke-width:3.5"/><path d="M${xa-7} ${y+(hcm>0?10:-10)}L${xa} ${y}L${xa+7} ${y+(hcm>0?10:-10)}" style="fill:none;stroke:${col};stroke-width:3.5"/>`+(lab?T(xa,y+(hcm>0?-8:22),lab,{s:14,b:1,c:col}):'')};
const conj=(OA,f)=>1/(1/f+1/OA);
/* 1. convergente / divergente */
function deux(p){let s='';const k=ease(seg(p,.1,.8));
  [[150,1,'convergente'],[450,-1,'divergente']].forEach(([cx,sg,n])=>{s+=`<line x1="${cx-130}" x2="${cx+130}" y1="${AY}" y2="${AY}" style="stroke:var(--line)"/>`;
    s+=sg>0?lensConv(140,cx):lensDiv(140,cx);
    for(let i=-2;i<=2;i++){if(!i)continue;const y=AY+i*25;const fx=cx+70*sg;const ex=sg>0?[cx+130,AY+(i*25)*(1-130/70)]:[cx+130,y+(y-AY)*(130/70)];s+=ray([[cx-130,y],[cx,y],ex],'var(--energie)',k)}
    s+=T(cx,AY+105,'lentille '+n,{b:1,s:16})+T(cx,AY+125,sg>0?'bords minces':'bords épais',{s:13,c:'var(--mut)'})});
  if(p>.8)s+=bubble(110,20,380,'un faisceau parallèle converge, ou diverge');return s}
/* 2. centre, foyers */
function foyers(p,f=4){let s=axe()+lensConv(260);s+=pt(OX,'O',-10)+pt(X(f),'F′')+pt(X(-f),'F');const k1=ease(seg(p,.1,.4)),k2=ease(seg(p,.35,.65)),k3=ease(seg(p,.6,.9));
  s+=ray([[20,Yc(3)],[OX,Yc(3)],[X(f),AY],[590,AY+(590-X(f))*(3*SC)/(f*SC)]],R,k1);
  {const y0=Yc(1.6),sl=(AY-y0)/(OX-X(-12));s+=ray([[X(-12),y0],[OX,AY],[590,AY+sl*(590-OX)]],BL,k2)}
  {const sl=(Yc(-2)-AY)/(OX-X(-f)),y0=AY+sl*(X(-12)-X(-f));s+=ray([[X(-12),y0],[X(-f),AY],[OX,Yc(-2)],[590,Yc(-2)]],GR,k3)}
  if(p>.3)s+=T(470,40,'parallèle → passe par F′',{s:13,b:1,c:R});if(p>.55)s+=T(470,62,'par O → non dévié',{s:13,b:1,c:BL});if(p>.85)s+=T(470,84,'par F → ressort parallèle',{s:13,b:1,c:GR});return s}
/* 3. vergence */
function vergence(p){let s='';[[2,'+'],[4,'+'],[8,'+']].forEach(([f],i)=>{const y=80+i*110,k=ease(seg(p,i*.2,i*.2+.4));s+=`<line x1="30" x2="580" y1="${y}" y2="${y}" style="stroke:var(--line)"/><line x1="200" x2="200" y1="${y-40}" y2="${y+40}" style="stroke:var(--ink);stroke-width:3"/>`;
    for(const d of[-25,25])s+=ray([[30,y+d],[200,y+d],[200+f*30,y],[200+f*30+60,y-d*60/(f*30)]],R,k);s+=T(440,y-28,'f′ = '+f+' cm → C = '+fr(100/f,1)+' δ',{s:15,b:1})});
  if(p>.8)s+=bubble(70,370,460,'plus la lentille est convergente, plus f′ est petite et C grande');return s}
/* 4-5. construction de l’image */
function image(p,OA=-6,f=2,AB=1.5,show=3){let s=axe()+lensConv(300);const OAp=conj(OA,f),g=OAp/OA,ApBp=g*AB;
  s+=pt(X(f),'F′')+pt(X(-f),'F')+pt(OX,'O',-8)+objArrow(X(OA),AB,'var(--ink)','B')+T(X(OA),AY+20,'A',{s:14,b:1});
  const xB=X(OA),yB=Yc(AB),k1=ease(seg(p,0,.3)),k2=ease(seg(p,.25,.55)),k3=ease(seg(p,.5,.8));const real=OAp>0;
  const far=x=>x;const xe=590;
  /* rayon 1 */
  const s1=(Yc(0)-Yc(AB))/(X(f)-OX);s+=ray([[xB,yB],[OX,yB],[xe,yB+s1*(xe-OX)]],R,k1);
  /* rayon 2 */
  const s2=(AY-yB)/(OX-xB);s+=ray([[xB,yB],[xe,yB+s2*(xe-xB)]],BL,k2);
  /* rayon 3 */
  if(show>2&&Math.abs(OA+f)>.05){const s3=(AY-yB)/(X(-f)-xB);const yL=yB+s3*(OX-xB);if(Math.abs(yL-AY)<160)s+=ray([[xB,yB],[OX,yL],[xe,yL]],GR,k3)}
  if(!real&&p>.8){s+=ray([[OX,yB],[X(OAp),Yc(ApBp)]],R,1,true)+ray([[xB,yB],[X(OAp),Yc(ApBp)]],BL,1,true)}
  if(p>.85&&Math.abs(OAp)<40)s+=objArrow(X(OAp),ApBp,'var(--acc)','B′')+T(X(OAp),AY+(ApBp>0?20:-10),'A′',{s:14,b:1,c:'var(--acc)'});
  return s}
function deplacement(p){const OA=lerp(-11,-1.2,ease(seg(p,0,.9))),f=2.5,OAp=conj(OA,f);let s=image(1,OA,f,1.2,2);
  const real=OAp>0;s+=`<rect x="20" y="330" width="560" height="70" rx="12" style="fill:var(--card);stroke:var(--line)"/>`;
  s+=T(40,358,'OA = '+fr(OA,1)+' cm',{a:'start',s:15,b:1})+T(40,385,Math.abs(OA+f)<.15?'objet dans le plan focal : image à l’infini':real?('image réelle, renversée, '+(Math.abs(OAp/OA)>1?'agrandie':'rétrécie')):'image virtuelle, droite, agrandie : effet loupe',{a:'start',s:15,c:'var(--acc-ink)',b:1});return s}
function conjug(p){return MK.deriv([{p:'\\frac{1}{OA′} − \\frac{1}{OA} = \\frac{1}{f′}',n:'relation de conjugaison (valeurs algébriques)'},{p:'γ = \\frac{A′B′}{AB} = \\frac{OA′}{OA}',n:'grandissement'},{p:'OA = −6 cm, f′ = 2 cm ⇒ OA′ = 3 cm',n:'exemple'},{p:'γ = \\frac{3}{−6} = −0,5',n:'renversée, deux fois plus petite'}],p,{fs:22,x:30,y:80})}
/* 7. l’œil */
function oeil(p){let s='';const cx=330;s+=`<ellipse cx="${cx+60}" cy="${AY}" rx="120" ry="110" style="fill:none;stroke:var(--ink);stroke-width:2"/>`+lensConv(110,cx)+`<path d="M${cx+175} ${AY-60}q12 60 0 120" style="fill:none;stroke:var(--energie);stroke-width:4"/>`;
  s+=T(cx,AY-75,'cristallin',{s:13,b:1})+T(cx+175,AY+85,'rétine',{s:13,b:1,c:'var(--energie)'});const k=ease(seg(p,.1,.7));
  for(const d of[-30,0,30])s+=ray([[30,AY-50+d*.2],[cx,AY+d],[cx+170,AY+40]],'var(--mouvement)',k);
  s+=objArrow(60,2.2,'var(--ink)','objet');if(p>.7)s+=bubble(40,30,520,'modèle de l’œil : lentille (cristallin) + écran (rétine) ; l’image se forme renversée sur la rétine');return s}
const SL_C=[
 {title:'Lentilles convergentes et divergentes',dur:7,html:`<p>Une lentille est un milieu transparent qui dévie la lumière par réfraction. Elle est <b>mince</b> si son épaisseur est faible devant son diamètre.</p><p><b>Convergente</b> (bords minces) : un faisceau parallèle converge. <b>Divergente</b> (bords épais) : il diverge.</p>`,frame:deux},
 {title:'Centre optique et foyers',dur:10,html:`<ul><li>Par le <b>centre optique O</b> : rayon non dévié.</li><li>Parallèle à l’<b>axe optique</b> Δ : il émerge en passant par le <b>foyer image F′</b>.</li><li>Par le <b>foyer objet F</b> (symétrique de F′) : il émerge parallèle à l’axe.</li></ul>`,frame:p=>foyers(p)},
 {title:'Distance focale et vergence',dur:8,html:`<p>Distance focale : f′ = OF′ (en m), positive pour une lentille convergente.</p><p class="f">C = \\frac{1}{f′}</p><p>C en dioptries (δ = m⁻¹), f′ en m.</p><p class="small">L’image d’un objet très éloigné se forme dans le plan focal image.</p>`,frame:vergence},
 {title:'Construire l’image d’un objet',dur:10,html:`<p>Depuis le point B de l’objet AB, on trace deux (ou trois) rayons particuliers : parallèle à l’axe, par O, par F.</p><p>B′ est à leur intersection ; A′ est sur l’axe, à la verticale de B′.</p>`,frame:p=>image(p)},
 {title:'Réelle ou virtuelle ?',dur:12,html:`<p>Quand on rapproche l’objet de la lentille :</p><ul><li>objet avant F : image <b>réelle</b>, renversée, recueillie sur un écran ;</li><li>objet dans le plan focal : image à l’infini ;</li><li>objet entre F et O : image <b>virtuelle</b>, droite, agrandie : c’est la <b>loupe</b>.</li></ul>`,frame:deplacement},
 {title:'Conjugaison et grandissement',dur:10,html:`<p class="f">\\frac{1}{OA′} − \\frac{1}{OA} = \\frac{1}{f′}</p><p class="f">γ = \\frac{A′B′}{AB} = \\frac{OA′}{OA}</p><p>Les distances sont algébriques : positives dans le sens de la lumière. γ &lt; 0 : image renversée ; |γ| &gt; 1 : image agrandie.</p>`,frame:conjug},
 {title:'Le modèle de l’œil',dur:8,html:`<p>L’œil se modélise par une lentille convergente (le <b>cristallin</b>) et un écran (la <b>rétine</b>).</p><p>Pour voir net des objets à différentes distances, le cristallin se déforme : c’est l’<b>accommodation</b>.</p>`,frame:oeil}];

/* exercice guidé */
const EXO={kick:'Exercice',vars:()=>{const f=PICK([2,2.5,3,4,5]),OA=-PICK([6,8,10,12,15]),AB=PICK([1,1.5,2]);const OAp=conj(OA,f);return{f,OA,AB,OAp,g:OAp/OA}},stages:[
 {title:'La vergence',kind:'num',html:v=>`<p>Une lentille convergente a une distance focale f′ = ${fr(v.f,1)} cm.</p>`,q:'Quelle est sa vergence ?',u:'δ',a:v=>100/v.f,tol:.01,hints:['C = 1 / f′, avec f′ en mètres.'],frame:p=>foyers(1)},
 {title:'La position de l’image',kind:'num',html:v=>`<p>Un objet AB est placé à OA = ${v.OA} cm de la lentille (f′ = ${fr(v.f,1)} cm).</p>`,q:'Calcule OA′.',u:'cm',a:v=>v.OAp,tol:.02,hints:['1/OA′ = 1/f′ + 1/OA.','Attention : OA est négative.'],frame:(p,c,v)=>image(p?1:.6,v.OA/2.5,v.f/2.5,v.AB)},
 {title:'Le grandissement',kind:'num',html:v=>`<p>OA = ${v.OA} cm et OA′ = ${fr(v.OAp,2)} cm.</p>`,q:'Calcule le grandissement γ.',a:v=>v.g,tol:.02,hints:['γ = OA′ / OA.'],frame:(p,c,v)=>image(1,v.OA/2.5,v.f/2.5,v.AB)},
 {title:'La taille de l’image',kind:'num',html:v=>`<p>L’objet mesure AB = ${fr(v.AB,1)} cm ; γ = ${fr(v.g,3)}.</p>`,q:'Quelle est la hauteur A′B′ de l’image (valeur algébrique) ?',u:'cm',a:v=>v.g*v.AB,tol:.02,hints:['A′B′ = γ × AB.'],frame:(p,c,v)=>image(1,v.OA/2.5,v.f/2.5,v.AB)},
 {title:'La nature de l’image',kind:'choice',html:v=>`<p>OA′ = ${fr(v.OAp,2)} cm ; γ = ${fr(v.g,3)}.</p>`,q:'L’image est :',opts:['réelle, renversée, plus petite','réelle, renversée, plus grande','virtuelle, droite, plus grande'],a:v=>v.g>-1?0:1,hints:['OA′ > 0 : réelle ; γ < 0 : renversée ; |γ| compare les tailles.'],frame:(p,c,v)=>image(1,v.OA/2.5,v.f/2.5,v.AB)},
 {title:'La loupe',kind:'choice',html:`<p>On veut utiliser la lentille comme loupe.</p>`,q:'Où faut-il placer l’objet ?',opts:['avant le foyer objet F','entre F et la lentille','exactement en F'],a:1,why:['L’image serait réelle et renversée.','','L’image serait rejetée à l’infini.'],frame:p=>deplacement(.95)},
 {title:'Bilan',kind:'end',html:`<p>C’est terminé.</p>`,end:`<div class="q"><p class="lab">Tu sais maintenant</p><ul><li>Calculer une vergence.</li><li>Construire l’image d’un objet.</li><li>Utiliser la relation de conjugaison et le grandissement.</li><li>Prévoir la nature de l’image.</li></ul></div><p>Dans <b>Manipuler</b>, cherche toi-même l’image nette sur le banc d’optique.</p>`,frame:p=>image(1)}]};

/* paillasse : banc d’optique */
const DEF={title:'Banc d’optique : trouver l’image nette',kick:'Paillasse virtuelle : lentille convergente',
mission(){return{f:PICK([8,10,12.5,15,20])}},
init(){return{OA:-30,E:40,meas:[],ans:{}}},
missionHTML:M=>`<p><b>Mission :</b> la distance focale de cette lentille est inconnue. Place l’objet, déplace l’écran jusqu’à obtenir une image <b>nette</b>, note OA et OA′ pour au moins deux positions, puis déduis-en f′ par la relation de conjugaison.</p>`,
objs(){return[]},
draw(S,M,E){const sc=4,o=300,ay=200;const OAp=1/(1/M.f+1/S.OA);const blur=OAp>0?Math.min(60,Math.abs(S.E-OAp)*2.2):60;let s=`<rect x="0" y="330" width="600" height="20" rx="4" style="fill:var(--soft);stroke:var(--line)"/>`;
  for(let c=-60;c<=70;c+=10)s+=`<line x1="${o+c*sc}" x2="${o+c*sc}" y1="330" y2="340" style="stroke:var(--ink)"/>`+T(o+c*sc,365,String(c),{s:10,c:'var(--mut)'});s+=T(560,390,'(cm)',{s:10,c:'var(--mut)'});
  s+=`<line x1="20" x2="590" y1="${ay}" y2="${ay}" style="stroke:var(--line);stroke-dasharray:4 4"/>`;
  const xo=o+S.OA*sc;s+=`<rect x="${xo-12}" y="${ay-40}" width="24" height="80" rx="4" style="fill:#fff6d6;stroke:var(--ink)"/>`+T(xo+3,ay+6,'F',{s:22,b:1,c:'#c08a00'})+T(xo,ay+60,'objet',{s:11})+`<line x1="${xo}" x2="${xo}" y1="${ay+40}" y2="330" style="stroke:var(--ink)"/>`;
  s+=`<ellipse cx="${o}" cy="${ay}" rx="7" ry="60" style="fill:rgba(170,210,240,.5);stroke:var(--ink);stroke-width:2"/><line x1="${o}" x2="${o}" y1="${ay+60}" y2="330" style="stroke:var(--ink)"/>`+T(o,ay-70,'lentille',{s:11});
  const xe=o+S.E*sc;s+=`<rect x="${xe}" y="${ay-70}" width="10" height="140" style="fill:#fafafa;stroke:var(--ink)"/><line x1="${xe+5}" x2="${xe+5}" y1="${ay+70}" y2="330" style="stroke:var(--ink)"/>`+T(xe+5,ay-80,'écran',{s:11});
  const g=OAp>0?OAp/S.OA:0;const H=Math.max(-55,Math.min(55,g*30));if(OAp>0){s+=`<defs><filter id="bl"><feGaussianBlur stdDeviation="${(blur/6).toFixed(1)}"/></filter></defs><g filter="url(#bl)" opacity="${Math.max(.25,1-blur/80)}">`+T(xe-14,ay+4,'F',{s:Math.max(10,Math.abs(H)*.9),b:1,c:'#c08a00'}).replace('<text','<text transform="rotate(180 '+(xe-14)+' '+ay+')"')+'</g>'}
  s+=T(300,30,'OA = '+fr(S.OA,1)+' cm   ·   OA′ = '+fr(S.E,1)+' cm',{s:15,b:1})+T(300,52,blur<3?'image nette !':'image floue',{s:13,b:1,c:blur<3?'var(--acc-ink)':'var(--mut)'});
  if(S.meas.length)s+=T(300,80,'mesures : '+S.meas.map(m=>'('+fr(m[0],0)+' ; '+fr(m[1],1)+')').join('  '),{s:12});return s},
controls(S,M){return[{label:'Objet',items:[{t:'← 5 cm',a:'o-'},{t:'5 cm →',a:'o+'}]},{label:'Écran',items:[{t:'← 5',a:'e5-'},{t:'← 0,5',a:'e-'},{t:'0,5 →',a:'e+'},{t:'5 →',a:'e5+'}]},{label:'Mesures',items:[{t:'Noter OA et OA′',a:'note'},{inp:'f',ph:'f′ =',u:'cm'},{t:'Vérifier f′',a:'check'}]}]},
act(a,S,M,E){const OAp=1/(1/M.f+1/S.OA);
  if(a==='o-'||a==='o+'){S.OA=Math.max(-60,Math.min(-5,S.OA+(a==='o+'?5:-5)));return E.say('Objet en OA = '+fr(S.OA,0)+' cm.'+(S.OA>=-M.f?' Attention : l’objet est trop près, aucune image réelle.':''))}
  if(a[0]==='e'){const d=a.startsWith('e5')?5:.5;S.E=Math.max(1,Math.min(70,Math.round((S.E+(a.endsWith('+')?d:-d))*2)/2));return true}
  if(a==='note'){if(OAp<=0||Math.abs(S.E-OAp)>.6)return E.err('L’image n’est pas nette : déplace l’écran jusqu’à ce qu’elle le soit.','flou');S.meas.push([S.OA,S.E]);return E.ok('Mesure notée : OA = '+fr(S.OA,0)+' cm, OA′ = '+fr(S.E,1)+' cm.')}
  if(a==='check'){const v=E.inp('f');S.ans.f=v;if(S.meas.length<2)return E.say('Note d’abord au moins deux couples (OA ; OA′) nets.');return E.cmp(v,M.f,Math.abs(v-M.f)<=.06*M.f)?E.ok('Exact : f′ = '+fr(M.f,1)+' cm.'):E.err('1/f′ = 1/OA′ − 1/OA, avec OA négative.','f')}},
hint(S,M){if(S.meas.length<1)return 'Place l’objet loin de la lentille (vers −40 cm), puis déplace l’écran jusqu’à l’image nette.';if(S.meas.length<2)return 'Change la position de l’objet et retrouve l’image nette.';return 'Calcule 1/OA′ − 1/OA pour une mesure : c’est 1/f′.'},
bilan(S,M,E){return{items:[[S.meas.length>=2,'Au moins deux images nettes mesurées'],[!E.has('flou'),'Pas de mesure sur une image floue'],[S.ans.f!=null&&Math.abs(S.ans.f-M.f)<=.06*M.f,'Distance focale trouvée','f′ = '+fr(M.f,1)+' cm']],html:'<p class="small">L’image nette se forme en OA′ tel que 1/OA′ − 1/OA = 1/f′.</p>'}},
demo:[['f',(S,M)=>{S.OA=-40;S.E=Math.round(1/(1/M.f-1/40)*2)/2}],['f',(S,M)=>{S.E=1/(1/M.f-1/40)}],['a','note'],['f',(S,M)=>{S.OA=-30;S.E=1/(1/M.f-1/30)}],['a','note'],['i','f',(S,M)=>String(M.f).replace('.',',')],['a','check']]};

window.CHAP={num:6,level:'premiere',chip:'6',theme:'ondes',themeName:'Première spé · Ondes et signaux',title:'Lentilles minces',tabs:[
 {id:'cours',label:'Cours animé',type:'slides',kick:'Cours',slides:SL_C},
 {id:'exercice',label:'Exercice guidé',type:'exo',...EXO},
 {id:'paillasse',label:'Manipuler 🖐',type:'manip',def:DEF}]};
}
