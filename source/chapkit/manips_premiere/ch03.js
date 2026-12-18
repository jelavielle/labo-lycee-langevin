{/* Paillasse Première ch03 : titrage colorimétrique du diiode (Bétadine) par le thiosulfate */
const {t:T,beaker,burette,stirrer,drop}=G;const fr=(x,d)=>x.toFixed(d).replace('.',',');
const BX=300,BT=40;
const DEF={title:'Titrer le diiode de la Bétadine',kick:'Paillasse virtuelle · titrage colorimétrique',
mission(){const c=PICK([3.2,3.6,4.0,4.4,4.8])*1e-3;return{c,ct:1e-2,V0:10,VE:2*c*10/1e-2}},
init(){return{V:0,emp:false,noted:null,ans:{},over:false}},
missionHTML:M=>`<p><b>Mission :</b> le bécher contient <b>V₀ = 10,0 mL</b> de Bétadine diluée (diiode I₂, brun-jaune). La burette contient du thiosulfate de sodium à <b>c = 1,00 × 10⁻² mol·L⁻¹</b>.</p><p>I₂ + 2 S₂O₃²⁻ → 2 I⁻ + S₄O₆²⁻</p><p>Repère l’équivalence le plus précisément possible (pense à l’empois d’amidon près de la fin), note V<sub>E</sub>, puis calcule la concentration en diiode.</p>`,
objs(){return[]},
col(S,M){const f=Math.max(0,1-S.V/M.VE);if(S.emp)return f>0?`rgba(40,60,170,${Math.min(.9,.25+f*6)})`:'rgba(230,240,250,.5)';return `rgba(150,90,20,${Math.min(.85,f*1.1)+.03})`},
draw(S,M,E){let s=`<rect x="${BX-4}" y="20" width="8" height="370" style="fill:#999"/>`;s=`<rect x="210" y="20" width="10" height="380" style="fill:#aaa"/><rect x="210" y="70" width="${BX-210}" height="8" style="fill:#aaa"/>`+burette(BX,BT,Math.max(.05,1-S.V/25),'rgba(220,230,245,.6)');
  if(E.ap('drop'))s+=drop(BX,300+60*E.ap('drop'),'rgba(220,230,245,.9)');s+=stirrer(BX-75,382)+beaker(BX-45,300,90,80,.55+S.V/100,DEF.col(S,M),'');
  s+=`<rect x="420" y="60" width="160" height="60" rx="8" style="fill:#111"/>`+T(500,98,'V = '+fr(S.V,1)+' mL',{s:20,b:1,c:'#7fffb0'});
  if(S.emp)s+=T(500,150,'empois d’amidon ajouté',{s:13,b:1,c:'var(--acc-ink)'});if(S.noted!=null)s+=T(500,175,'V_E noté : '+fr(S.noted,1)+' mL',{s:13,b:1});return s},
controls(S,M){return[{label:'Burette',items:[{t:'Verser 1 mL',a:'v1'},{t:'Verser 0,5 mL',a:'v05'},{t:'Une goutte (0,1 mL)',a:'v01'}]},{label:'Bécher',items:[{t:'Ajouter l’empois d’amidon',a:'emp'},{t:'Noter l’équivalence',a:'note'}]},{label:'Résultat',items:[{inp:'c',ph:'[I₂] =',u:'× 10⁻³ mol/L'},{t:'Vérifier',a:'check'},{t:'Recommencer le titrage',a:'reset'}]}]},
act(a,S,M,E){const st={v1:1,v05:.5,v01:.1}[a];if(st!=null){if(S.V>=25)return E.say('La burette est vide.');const was=S.V<M.VE;S.V=Math.round((S.V+st)*10)/10;E.anim('drop',.35);if(was&&S.V>=M.VE){S.cross=st;}if(S.V>M.VE+.6)S.over=true;return true}
  if(a==='emp'){if(S.emp)return E.say('Déjà ajouté.');S.emp=true;if(S.V<M.VE*.6)E.say('L’empois est ajouté tôt : on le met plutôt quand la solution devient jaune pâle.');return true}
  if(a==='note'){if(S.V<M.VE)return E.err('La couleur du diiode est encore là : l’équivalence n’est pas atteinte.','early');S.noted=S.V;if(S.V-M.VE>.15||S.cross>.15)return E.err('Équivalence dépassée de trop : verse goutte à goutte près de la fin. Recommence pour être précis.','prec');return E.ok('Équivalence notée : V_E = '+fr(S.V,1)+' mL.')}
  if(a==='reset'){Object.assign(S,{V:0,emp:false,noted:null,over:false,cross:0});return E.say('Nouveau bécher de Bétadine diluée.')}
  if(a==='check'){if(S.noted==null)return E.say('Note d’abord l’équivalence.');const c=E.inp('c'),ref=1e-2*S.noted/2/10*1e3;S.ans.c=c;S.ans.ok=E.cmp(c,ref,Math.abs(c-ref)<=.03*ref)&&Math.abs(S.noted-M.VE)<=.15;return S.ans.ok?E.ok('Bravo : [I₂] = c × V_E / (2 V₀) ≈ '+fr(ref,2)+' × 10⁻³ mol/L.'):E.err(E.cmp(c,ref,Math.abs(c-ref)<=.03*ref)?'Calcul juste, mais V_E est imprécis : refais le titrage goutte à goutte.':'À l’équivalence : n(I₂) = n(S₂O₃²⁻) / 2, donc [I₂] = c V_E / (2 V₀).','calc')}},
hint(S,M){if(S.V<M.VE*.6)return 'Verse par 1 mL tant que la teinte brune reste nette.';if(!S.emp)return 'La solution pâlit : ajoute l’empois d’amidon, la solution devient bleu foncé.';if(S.noted==null)return 'Verse goutte à goutte : l’équivalence est atteinte quand le bleu disparaît.';return '[I₂] = c × V_E / (2 V₀).'},
bilan(S,M,E){return{items:[[S.emp,'Empois d’amidon utilisé'],[S.noted!=null&&Math.abs(S.noted-M.VE)<=.15,'Équivalence repérée à la goutte près','V_E = '+fr(M.VE,1)+' mL'],[!!S.ans.ok,'Concentration calculée','[I₂] = '+fr(M.c*1e3,2)+' × 10⁻³ mol/L']],html:'<p class="small">L’empois d’amidon rend visible la moindre trace de diiode (bleu foncé).</p>'}},
demo:[['f',(S,M)=>{S.V=Math.floor(M.VE*10-3)/10}],['a','emp'],['a','v01'],['a','v01'],['a','v01'],['a','v01'],['f',(S,M)=>{S.V=Math.ceil(M.VE*10-1e-9)/10;S.cross=.1}],['a','note'],['i','c',(S,M)=>(1e-2*S.noted/20*1e3).toFixed(3).replace('.',',')],['a','check']]};
const C=window.CHAP,i=C.tabs.findIndex(t=>t.type==='exo');C.tabs.splice(i+1,0,{id:'paillasse',label:'Manipuler 🖐',type:'manip',def:DEF});
}
