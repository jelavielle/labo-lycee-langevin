{/* Première ch07 : polarité, déviation d'un filet de liquide (TP 9) */
//@include tpkit.js
const LQ=[['eau',1],['éthanol',1],['cyclohexane',0],['propanone',1],['heptane',0]];
ADD('filet','Polarité d’un liquide',{title:'Un filet de liquide est-il dévié par une règle chargée ?',kick:'Paillasse virtuelle · burette et règle électrisée',
mission(){return{ord:SHUF([0,1,2,3,4]).slice(0,4)}},init(){return{k:0,ch:false,seen:false,ans:[]}},
missionHTML:()=>`<p><b>Mission :</b> électrise une règle en la frottant, approche-la d’un mince filet de liquide qui coule d’une burette. Si le filet est dévié, les molécules sont polaires. Teste quatre liquides et conclus.</p>`,
objs(){return[]},
draw(S,M){if(S.k>3)return T(300,200,'Les quatre liquides sont classés.',{s:18,b:1});const l=LQ[M.ord[S.k]];const dv=S.seen&&S.ch&&l[1]?40:0;let s=`<rect x="285" y="20" width="30" height="120" style="fill:var(--card);stroke:var(--ink)"/>`+T(300,160,l[0],{s:14,b:1});
 s+=`<path d="M300 170 Q${300+dv*.5} 250 ${300+dv} 330" style="fill:none;stroke:#5aa0e0;stroke-width:3"/>`;if(S.seen)s+=`<rect x="360" y="230" width="150" height="18" rx="4" style="fill:${S.ch?'#e8d36a':'#ddd'};stroke:var(--ink)"/>`+(S.ch?T(435,270,'+ + + + +',{s:14,b:1,c:'#c33'}):'');return s},
controls(){return[{label:'Règle',items:[{t:'Frotter la règle (l’électriser)',a:'ch'},{t:'Approcher la règle du filet',a:'go'}]},{label:'Les molécules sont…',items:[{t:'polaires',a:'p1'},{t:'apolaires',a:'p0'}]}]},
act(a,S,M,E){if(S.k>3)return E.say('Terminé.');const l=LQ[M.ord[S.k]];if(a==='ch'){S.ch=true;return E.say('La règle est chargée.')}if(a==='go'){S.seen=true;if(!S.ch)return E.err('Une règle non chargée n’attire rien : frotte-la d’abord.','ch');return E.say(l[1]?'Le filet est dévié vers la règle.':'Le filet n’est pas dévié.')}
 if(!S.seen||!S.ch)return E.say('Fais d’abord le test avec la règle chargée.');if((a==='p1')!==!!l[1])return E.err('Le filet est-il dévié ?','p');S.k++;S.seen=false;S.ch=false;return E.ok(l[0]+' : molécules '+(l[1]?'polaires (liaisons polarisées, barycentres des charges distincts).':'apolaires.'))},
hint(){return 'Dévié : polaire. Non dévié : apolaire.'},
bilan(S,M,E){return{items:[[S.k>3,'Quatre liquides testés'],[!E.has('p'),'Classement juste du premier coup']]}},
demo:[0,1,2,3].map(i=>[['a','ch'],['a','go'],['f',(S,M,B)=>B.act(LQ[M.ord[i]][1]?'p1':'p0')]]).flat()});
}
