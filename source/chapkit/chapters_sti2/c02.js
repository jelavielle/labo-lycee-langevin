{
/* Terminale STI2D · Chapitre 2 · Conduction et résistance thermique */
//@include sti2kit.js
//@use A chapters/ch13.js
function mur(p){let s=`<rect x="250" y="60" width="100" height="260" style="fill:var(--soft);stroke:${INK};stroke-width:2"/>`+T(300,345,'paroi d’épaisseur e',{s:14,b:1})+T(130,90,'intérieur T₁',{s:16,b:1,c:C3})+T(470,90,'extérieur T₂',{s:16,b:1,c:C2});
 for(let k=0;k<4;k++){const x=150+((p*400+k*100)%400);s+=`<circle cx="${x}" cy="${130+k*45}" r="7" style="fill:${x<250?C3:x<350?ACC:C2};opacity:.85"/>`}
 if(p>.5)s+=T(300,30,'Φ = (T₁ − T₂) ÷ R_{th}',{s:18,b:1,c:AI});return s}
const NEW=[
 {title:'Conduction à travers une paroi',dur:12,html:'<p>L’énergie thermique traverse spontanément une paroi du corps chaud vers le corps froid. Le <b>flux thermique</b> Φ (en W) est proportionnel à l’écart de température.</p>',frame:mur},
 SF('Résistance thermique','<p>Plus la résistance thermique est grande, plus la paroi isole. Pour une paroi plane :</p>',[{p:['R_{th} = ',{f:['e','λ × S']}]},'λ : conductivité thermique (W·m⁻¹·K⁻¹)','parois en série : R_{th} = R₁ + R₂ + …']),
 SF('Bilan sur une durée','<p>L’énergie perdue pendant Δt se calcule à partir du flux :</p>',['Q = Φ × Δt',{p:['Φ = ',{f:['T₁ − T₂','R_{th}']}]}])];
window.CHAP=S2D({n:2,th:'energie',t:'Conduction et résistance thermique',cours:[...NEW,...CRS(A)],tabs:RN(A)});
}
