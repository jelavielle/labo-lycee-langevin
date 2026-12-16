{/* Paillasse ch09 : construire une pile Daniell et mesurer sa f.é.m. */
const {t:T,beaker,bottle,meter}=G;const CU='rgba(60,120,230,.45)',ZN='rgba(220,225,230,.5)';
const BK=[{x:170},{x:310}];
const DEF={title:'Construire une pile Daniell',kick:'Paillasse virtuelle · piles',help:'Prends un objet puis clique sur sa destination. Pour câbler : prends un fil, puis clique sur deux bornes. Pour retirer un fil, clique sur sa croix ✕.',
mission(){const cc=PICK([.1,.5,1]),cz=PICK([.1,.5,1]);return{cc,cz,E:1.10+.0296*Math.log10(cc/cz)}},
init(){return{bk:[{s:null,l:null},{s:null,l:null}],pont:false,wires:[],wp:null,ans:{}}},
missionHTML:M=>`<p><b>Mission :</b> réaliser la pile cuivre/zinc avec une solution de sulfate de cuivre ([Cu²⁺] = ${E_(M.cc)} mol/L) et une solution de sulfate de zinc ([Zn²⁺] = ${E_(M.cz)} mol/L), mesurer sa <b>tension à vide</b> et déterminer sa <b>polarité</b>.</p>`,
objs(S){const o=[{id:'fc',name:'le flacon de sulfate de cuivre',box:[16,290,64,94],pick:true},{id:'fz',name:'le flacon de sulfate de zinc',box:[86,290,64,94],pick:true}];
  BK.forEach((b,i)=>o.push({id:'b'+i,name:'le bécher '+(i?'de droite':'de gauche'),box:[b.x,290,90,94]}));
  if(!S.bk.some(b=>b.l==='cu'))o.push({id:'cu',name:'la lame de cuivre',box:[440,300,20,84],pick:true});if(!S.bk.some(b=>b.l==='zn'))o.push({id:'zn',name:'la lame de zinc',box:[470,300,20,84],pick:true});
  if(!S.pont)o.push({id:'pont',name:'le pont salin',box:[500,320,70,64],pick:true});else o.push({id:'pontIn',name:'le pont salin',box:[230,230,140,50]});
  o.push({id:'fil',name:'un fil de connexion',box:[400,388,90,26],pick:true});
  this.terms(S).forEach(t=>o.push({id:t.id,name:t.n,box:[t.x-9,t.y-9,18,18]}));const P=id=>this.terms(S).find(t=>t.id===id);S.wires.forEach((w,i)=>{const a=P(w[0]),b=P(w[1]);if(a&&b)o.push({id:'w'+i,name:'ce fil (retirer)',box:[(a.x+b.x)/2-11,(a.y+b.y)/2-11,22,22],nosel:true})});return o},
terms(S){const t=[{id:'tV',n:'la borne V du voltmètre',x:500,y:96},{id:'tC',n:'la borne COM du voltmètre',x:550,y:96}];S.bk.forEach((b,i)=>{if(b.l)t.push({id:'t'+b.l,n:'la borne de la lame de '+(b.l==='cu'?'cuivre':'zinc'),x:BK[i].x+45,y:232})});return t},
draw(S,M,E){let s=`<rect x="0" y="384" width="600" height="36" style="fill:var(--soft)"/><line x1="0" y1="384" x2="600" y2="384" style="stroke:var(--line);stroke-width:2"/>`;
  s+=bottle(48,384,'Cu²⁺',CU,0,.7)+bottle(118,384,'Zn²⁺',ZN,0,.7);
  S.bk.forEach((b,i)=>{const x=BK[i].x;s+=beaker(x,290,90,94,b.s?.6:0,b.s==='cu'?CU:ZN,'');if(b.l)s+=`<rect x="${x+38}" y="236" width="14" height="120" style="fill:${b.l==='cu'?'#c87533':'#9aa3ad'};stroke:var(--ink);stroke-width:1.2"/>`+T(x+45,404,b.l==='cu'?'Cu':'Zn',{s:12,b:1});
    if(b.dep)s+=`<rect x="${x+38}" y="300" width="14" height="56" style="fill:#7a3e14;opacity:.7"/>`});
  if(!S.bk.some(b=>b.l==='cu'))s+=`<rect x="443" y="300" width="14" height="84" style="fill:#c87533;stroke:var(--ink);stroke-width:1.2"/>`;if(!S.bk.some(b=>b.l==='zn'))s+=`<rect x="473" y="300" width="14" height="84" style="fill:#9aa3ad;stroke:var(--ink);stroke-width:1.2"/>`;
  if(S.pont)s+=`<path d="M235 330V250Q235 236 250 236H350Q365 236 365 250V330" style="fill:none;stroke:#e9e2c8;stroke-width:14"/><path d="M235 330V250Q235 236 250 236H350Q365 236 365 250V330" style="fill:none;stroke:var(--ink);stroke-width:1.2"/>`+T(300,226,'pont salin',{s:11,c:'var(--mut)'});
  else s+=`<path d="M510 384V340Q510 326 524 326H546Q560 326 560 340V384" style="fill:none;stroke:#e9e2c8;stroke-width:12"/><path d="M510 384V340Q510 326 524 326H546Q560 326 560 340V384" style="fill:none;stroke:var(--ink);stroke-width:1"/>`+T(535,404,'pont salin',{s:10,c:'var(--mut)'});
  s+=`<rect x="404" y="392" width="80" height="16" rx="5" style="fill:var(--card);stroke:var(--line)"/><path d="M412 400q20-8 30 0t32 0" style="fill:none;stroke:#d44;stroke-width:2"/>`+T(444,418,'fils',{s:9,c:'var(--mut)'});
  const u=this.U(S,M);s+=meter(450,14,140,72,u==null?'—':E.fr(u,2)+' V','voltmètre');
  const T_=this.terms(S);T_.forEach(t=>{s+=`<circle cx="${t.x}" cy="${t.y}" r="7" style="fill:${t.id==='tV'?'#d33':t.id==='tC'?'#222':'#888'};stroke:var(--ink)"/>`});s+=T(500,112,'V',{s:11,b:1})+T(550,112,'COM',{s:11,b:1});
  const P=id=>T_.find(t=>t.id===id);S.wires.forEach(w=>{const a=P(w[0]),b=P(w[1]);if(a&&b)s+=`<path d="M${a.x} ${a.y}C${a.x} ${a.y-90} ${b.x} ${b.y+90} ${b.x} ${b.y}" style="fill:none;stroke:${w.includes('tC')?'#222':'#d33'};stroke-width:2.5"/>`});S.wires.forEach(w=>{const a=P(w[0]),b=P(w[1]);if(!a||!b)return;const mx=(a.x+b.x)/2,my=(a.y+b.y)/2;s+=`<g><circle cx="${mx}" cy="${my}" r="9" style="fill:#fff;stroke:var(--mouvement);stroke-width:1.8"/><path d="M${mx-4} ${my-4}L${mx+4} ${my+4}M${mx+4} ${my-4}L${mx-4} ${my+4}" style="stroke:var(--mouvement);stroke-width:2.2;stroke-linecap:round"/></g>`});
  if(S.wp){const a=P(S.wp);if(a)s+=`<circle cx="${a.x}" cy="${a.y}" r="11" style="fill:none;stroke:var(--acc);stroke-width:3"/>`}
  return s},
U(S,M){const lamOf=t=>t==='tcu'?'cu':t==='tzn'?'zn':null;let v=null,c=null;S.wires.forEach(w=>{if(w.includes('tV'))v=lamOf(w.find(x=>x!=='tV'));if(w.includes('tC'))c=lamOf(w.find(x=>x!=='tC'))});
  if(!v||!c||v===c)return v||c?0:null;const ok=S.bk.every(b=>b.s&&b.l&&b.s===b.l);if(!S.pont||!ok)return 0;return(v==='cu'?1:-1)*M.E},
use(h,o,S,M,E){if(h===null)return false;
  if((h==='fc'||h==='fz')&&/^b\d$/.test(o)){const b=S.bk[+o[1]];if(b.s)return E.say('Ce bécher contient déjà une solution.');b.s=h==='fc'?'cu':'zn';S.hand=null;return E.say('Solution versée dans le bécher.')}
  if((h==='cu'||h==='zn')&&/^b\d$/.test(o)){const b=S.bk[+o[1]];if(!b.s)return E.say('Verse d’abord une solution dans ce bécher.');if(b.l)return E.say('Il y a déjà une lame dans ce bécher.');b.l=h;S.hand=null;
    if(h==='zn'&&b.s==='cu'){b.dep=true;return E.err('Le zinc plongé dans une solution d’ions cuivre se recouvre de cuivre : transformation directe, sans courant utile. Chaque métal doit plonger dans la solution de son propre ion.','direct')}
    if(h!==b.s)return E.err('Chaque métal doit plonger dans la solution de son ion (Cu dans Cu²⁺, Zn dans Zn²⁺).','mauvaiseSol');return E.ok('Lame de '+(h==='cu'?'cuivre':'zinc')+' dans la solution de ses ions.')}
  if(h==='pont'&&(/^b\d$/.test(o))){if(!S.bk.every(b=>b.s))return E.say('Remplis d’abord les deux béchers.');S.pont=true;S.hand=null;return E.ok('Pont salin posé : il relie les deux solutions et ferme le circuit.')}
  return false},
click(o,S,M,E){if(/^w\d+$/.test(o)&&!S.wp){S.wires.splice(+o.slice(1),1);E.say('Fil retiré.');return true}if(S.hand==='fil'&&/^t/.test(o)){if(!S.wp){S.wp=o;E.say('Clique maintenant sur l’autre borne.');return true}if(S.wp===o){S.wp=null;return true}S.wires=S.wires.filter(w=>!(w.includes(S.wp)&&(S.wp==='tV'||S.wp==='tC'))&&!(w.includes(o)&&(o==='tV'||o==='tC')));S.wires.push([S.wp,o]);S.wp=null;S.hand=null;E.say('Fil branché.');return true}
  if(o==='pontIn'&&!S.hand){S.pont=false;E.say('Pont salin retiré : le circuit est ouvert.');return true}return false},
controls(S){const C=[{label:'Câblage',items:[{t:'Retirer le dernier fil',a:'undo'},{t:'Débrancher tous les fils',a:'unw'}]}];if(this.U(S,{E:1})!=null&&S.wires.length>=2)C.push({label:'Conclusion',items:[{inp:'e',ph:'U =',u:'V'},{t:'pôle + : cuivre',a:'pcu'},{t:'pôle + : zinc',a:'pzn'},{t:'Vérifier U',a:'check'}]});return C},
act(a,S,M,E){if(a==='undo'){S.wires.pop();S.wp=null;return E.say('Dernier fil retiré.')}if(a==='unw'){S.wires=[];S.wp=null;return E.say('Fils débranchés.')}
  if(a==='pcu'||a==='pzn'){S.ans.p=a.slice(1);const u=this.U(S,M);if(!u)return E.say('Mesure d’abord une tension non nulle.');return a==='pcu'?E.ok('Oui : le cuivre est le pôle +. Le voltmètre affiche U > 0 quand sa borne V est reliée au pôle +.'):E.err('Si U > 0, la borne V est reliée au pôle + ; si U < 0, c’est la borne COM.','pol')}
  if(a==='check'){const v=E.inp('e'),u=this.U(S,M);S.ans.e=v;if(!u)return E.err('La tension est nulle : vérifie les béchers, les lames, le pont salin et les fils.','nul');return Math.abs(v-u)<.02?E.ok('Tension lue : '+E.fr(u,2)+' V.'):E.err('Recopie la valeur affichée par le voltmètre.','lect')}},
hint(S){if(!S.bk.every(b=>b.s))return 'Verse la solution de sulfate de cuivre dans un bécher, celle de sulfate de zinc dans l’autre.';if(!S.bk.every(b=>b.l))return 'Plonge la lame de cuivre dans la solution d’ions cuivre, la lame de zinc dans celle d’ions zinc.';
  if(!S.pont)return 'Pose le pont salin entre les deux béchers.';if(S.wires.length<2)return 'Relie chaque lame à une borne du voltmètre (V et COM) avec un fil.';return 'Lis U : si U > 0, la lame reliée à V est le pôle +.'},
bilan(S,M,E){const ok=S.bk.every(b=>b.s&&b.l&&b.s===b.l);return{items:[[ok&&!E.has('direct')&&!E.has('mauvaiseSol'),'Chaque métal dans la solution de son ion'],[S.pont,'Pont salin en place'],[S.wires.length>=2&&this.U(S,M)!=null&&this.U(S,M)!==0,'Voltmètre branché aux deux électrodes'],[S.ans.e!=null&&Math.abs(Math.abs(S.ans.e)-M.E)<.02,'Tension à vide mesurée','U ≈ '+E.fr(M.E,2)+' V'],[S.ans.p==='cu','Polarité : cuivre = pôle +']],
  html:'<p class="small">Au pôle − (zinc) : Zn → Zn²⁺ + 2 e⁻ (oxydation). Au pôle + (cuivre) : Cu²⁺ + 2 e⁻ → Cu (réduction).</p>'}},
demo:[['c','fc'],['c','b0'],['c','fz'],['c','b1'],['c','cu'],['c','b0'],['c','zn'],['c','b1'],['c','pont'],['c','b0'],['c','fil'],['c','tcu'],['c','tV'],['c','fil'],['c','tzn'],['c','tC'],['i','e',(S,M)=>M.E.toFixed(2).replace('.',',')],['a','check'],['a','pcu']]};
function E_(x){return String(x).replace('.',',')}
const C=window.CHAP,i=C.tabs.findIndex(t=>t.type==='exo');C.tabs.splice(i+1,0,{id:'paillasse',label:'Manipuler 🖐',type:'manip',def:DEF});
}
