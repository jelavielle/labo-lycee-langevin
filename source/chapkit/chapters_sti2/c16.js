{
/* Terminale STI2D · Chapitre 16 · Transport d'électricité */
//@include sti2kit.js
//@use A chapters_premiere/ch16.js
function ligne(p){let s=BK.box(30,150,120,70,'centrale','production',C3)+BK.box(450,150,120,70,'ville','consommation',C2);
 s+=`<line x1="150" y1="185" x2="450" y2="185" style="stroke:${INK};stroke-width:4"/>`;const U=p<.5?'20 kV':'400 kV',I=p<.5?'grand I':'petit I';
 for(let k=0;k<6;k++){const x=150+((p*900+k*50)%300);s+=`<circle cx="${x}" cy="185" r="${p<.5?7:4}" style="fill:${ACC}"/>`}
 s+=T(300,140,'ligne : U = '+U+', '+I,{s:16,b:1})+T(300,250,'pertes P_{J} = R × I²',{s:16,b:1,c:p<.5?C3:AI});
 if(p>.6)s+=T(300,320,'à puissance égale, élever U divise I et réduit fortement les pertes',{s:14,b:1,c:AI});return s}
const NEW=[
 {title:'Pourquoi la haute tension ?',dur:13,html:'<p>Les câbles ont une résistance R : ils dissipent P<sub>J</sub> = R I² par effet Joule. Pour transporter la même puissance P = U I, on élève la tension pour diminuer l’intensité.</p>',frame:ligne},
 SF('Le transformateur','<p>Un transformateur modifie la valeur efficace d’une tension alternative. Le rapport de transformation dépend des nombres de spires :</p>',[{p:[{f:['U₂','U₁']},' = ',{f:['N₂','N₁']},' = m']},{p:['η = ',{f:['P₂','P₁']}],n:'souvent supérieur à 95 %'}]),
 SF('Le réseau électrique','<p>Production (≈ 20 kV) → élévation (400 kV) → transport → abaissement → distribution (230 V). Le réseau doit équilibrer en permanence production et consommation.</p>',['P = U × I (régime continu ou valeurs efficaces, charge résistive)']),
 SF('Sécurité électrique','<p>Le danger dépend de l’intensité traversant le corps. Le <b>disjoncteur différentiel</b> coupe le circuit en cas de fuite (30 mA) ; la <b>prise de terre</b> évacue les courants de défaut.</p>',['I > 30 mA : risque grave','fusible et disjoncteur : contre les surintensités'])];
window.CHAP=S2D({n:16,th:'energie',t:'Transport d’électricité',cours:[...NEW,...STL.sl(A,'cours',0,1)],tabs:RN(A)});
}
