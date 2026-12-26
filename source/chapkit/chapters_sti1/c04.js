{
/* Première STI2D · Chapitre 4 · Circuits électriques en courant continu */
//@include sti1kit.js
//@use A chapters_seconde/ch10.js
//@use B chapters_bts_src/elec01.js
const NEW=[
 SF('Générateur et récepteur','<p>Un <b>générateur</b> fournit de l’énergie électrique au circuit ; un <b>récepteur</b> la reçoit et la convertit. En convention <b>récepteur</b>, tension et courant sont fléchés en sens opposés ; en convention <b>générateur</b>, dans le même sens.</p>',['tension U en volt (V), mesurée en dérivation','intensité I en ampère (A), mesurée en série']),
 SF('Puissance, énergie et effet Joule','<p>Un dipôle reçoit la puissance P = U × I. Dans une résistance, toute l’énergie reçue est convertie en énergie thermique : c’est l’<b>effet Joule</b>.</p>',['P = U × I ; E = P × Δt','effet Joule : P = R × I² = U² / R']),
 SF('Sécurité électrique','<p>Le danger dépend de l’intensité qui traverse le corps et de la durée. Le <b>fusible</b> et le <b>disjoncteur</b> coupent le circuit en cas de surintensité ; le <b>différentiel</b> (30 mA) protège les personnes ; la <b>prise de terre</b> évacue les fuites.</p>',['quelques dizaines de mA à travers le corps peuvent être mortels'])];
window.CHAP=S1D({n:4,th:'energie',t:'Circuits électriques en courant continu',cours:[...CRS(A),...NEW,...CRS(B).filter(s=>!/nœuds|mailles|Ohm/i.test(s.title||''))],tabs:[...RN(A),...RN(B,"b")]});
}
