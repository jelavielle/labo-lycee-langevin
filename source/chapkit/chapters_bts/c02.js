{
/* BTS Ciel · Chapitre 2 · Systèmes électriques en régime continu (plan du cours C2 de Dje) */
//@include btskit.js
//@use E1 chapters_bts_src/elec01.js
//@use E2 chapters_bts_src/elec02.js
//@use E5 chapters_bts_src/elec05.js
//@use E7 chapters_bts_src/elec07.js
const D=MG.D,box=MG.box;const S1=i=>STL.sl(E1,'cours',i)[0],S2=i=>STL.sl(E2,'cours',i)[0];
function conv(p){let s=T(150,40,'convention récepteur',{s:16,b:1})+T(450,40,'convention générateur',{s:16,b:1});
  s+=BK.wire([[60,150],[110,150]])+BK.R(140,150,'D')+BK.wire([[170,150],[240,150]])+BK.I(85,150,'r','I')+BK.U(170,190,110,190,'U',C2,-1);
  s+=BK.wire([[360,150],[410,150]])+BK.R(440,150,'D')+BK.wire([[470,150],[540,150]])+BK.I(505,150,'r','I')+BK.U(410,190,470,190,'U',C2,-1);
  if(p>.35)s+=T(150,250,'flèches de U et I opposées',{s:14,c:MUT})+T(450,250,'flèches de U et I dans le même sens',{s:14,c:MUT});
  if(p>.6)s+=T(300,310,'P = U × I calculée dans la convention choisie',{s:16,b:1})+T(300,345,'P > 0 en convention récepteur : le dipôle reçoit de l’énergie',{s:15,b:1,c:AI})+T(300,375,'P > 0 en convention générateur : le dipôle fournit de l’énergie',{s:15,b:1,c:AI});return s}
const SL=[
 {...S1(0),title:'Tension et intensité électriques'},
 {...S1(1),title:'Le courant électrique'},
 {title:'Mesurer U, I et R',dur:13,html:`<p><b>Voltmètre</b> en dérivation, borne V/COM ; <b>ampèremètre</b> en série, borne A ou mA ; <b>ohmmètre</b> sur un dipôle <b>isolé du circuit et hors tension</b>.</p><p>Choisir le calibre le plus adapté et, en continu, le mode DC.</p>`,frame:STL.sl(E7,'cours',0)[0].frame},
 S1(2),S1(3),
 {title:'Conventions générateur et récepteur',dur:13,html:`<p>Pour un dipôle, on oriente U et I selon une <b>convention</b>. Le signe de P = U × I dit alors si le dipôle reçoit ou fournit de l’énergie.</p>`,frame:conv},
 S1(4),S1(5),
 {title:'Le quadripôle « pont diviseur »',dur:14,html:`<p>Un <b>quadripôle</b> a deux bornes d’entrée et deux bornes de sortie. Le pont diviseur est reconnaissable : deux résistances <b>en série</b> (même courant), la sortie prise aux bornes de l’une, <b>à vide</b>.</p><p class="f">U_{S} = E × \\frac{R₂}{R₁ + R₂}</p>`,frame:S1(6).frame},
 {title:'Isoler R₂ dans le pont diviseur',dur:14,html:`<p>Méthode : multiplier par (R₁ + R₂), développer, regrouper les termes en R₂, factoriser.</p>`,frame:D([{p:['U_{S} (R₁ + R₂) = E R₂']},{p:['U_{S} R₁ + U_{S} R₂ = E R₂'],n:'on développe'},{p:['U_{S} R₁ = (E − U_{S}) R₂'],n:'on regroupe'},{p:[box('R₂ = U_S R₁ / (E − U_S)',ACC)]}],{fs:20,x:30})},
 {...S1(7),title:'Puissance et énergie'},
 S1(8),
 {...S2(0),title:'Modèle de Thévenin d’un générateur'},S2(1),S2(2),S2(3),
 {...STL.sl(E5,'cours',2)[0],title:'Capacité d’une batterie'}];

window.CHAP={num:2,level:'bts',drill:'bts-c02',chip:'2',theme:'energie',themeName:'BTS Ciel',title:'Systèmes électriques en régime continu',tabs:[
 {id:'cours',label:'Cours animé',type:'slides',kick:'Cours',slides:SL},
 STL.tab(E1,'courant'),
 STL.tab(E1,'exercice'),
 STL.tab(E1,'paillasse',{id:'led',label:'Manipuler : la LED 🖐'}),
 STL.tab(E2,'paillasse',{id:'pile',label:'Manipuler : la pile 🖐'})]};
}
