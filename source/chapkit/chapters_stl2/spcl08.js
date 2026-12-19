{
/* Terminale STL · SPCL · Chapitre 8 · Transmettre et stocker l'information */
//@include stl2kit.js
//@use A chapters_stl1/spcl10.js
//@use F chapters_bts_src/sig06.js
//@use N chapters_bts_src/sig04.js
function pix(p){let s='';const cols=[['#ff0000','R'],['#00c000','V'],['#0050ff','B']];for(let i=0;i<8;i++)for(let j=0;j<5;j++){const x=80+i*30,y=70+j*30;s+=`<rect x="${x}" y="${y}" width="26" height="26" rx="3" style="fill:hsl(${(i*45+j*20)%360},70%,${45+j*5}%)"/>`}
 if(p>.3)cols.forEach(([c,l],k)=>{s+=`<rect x="${380+k*40}" y="90" width="30" height="100" rx="4" style="fill:${c};opacity:${.3+.7*ease(seg(p,.3+k*.1,.6+k*.1))}"/>`+T(395+k*40,210,l,{s:15,b:1})});
 if(p>.7)s+=T(300,280,'un pixel = 3 sous-pixels R, V, B ; 8 bits chacun',{s:16,b:1,c:AI})+T(300,315,'24 bits par pixel : 2²⁴ ≈ 16,7 millions de couleurs',{s:15,b:1});return s}
const NEW=[
 SF('La chaîne de transmission','<p>Une information est <b>codée</b>, transmise sur un <b>canal</b> (câble, fibre, onde radio), puis <b>décodée</b>. Le débit D (bit/s) et l’atténuation limitent la qualité et la distance de transmission.</p>',['D = nombre de bits ÷ durée','atténuation : A = 10 log(P_{e} ÷ P_{s}) en dB']),
 ...STL.sl(F,'cours',2,3,6),
 {title:'Les afficheurs',dur:12,html:'<p>Un écran est une matrice de <b>pixels</b>, chacun formé de trois sous-pixels rouge, vert, bleu (synthèse additive). Chaque intensité est codée sur 8 bits.</p>',frame:pix},
 SF('Stocker l’information','<p>La taille d’un fichier non compressé est le nombre total de bits à mémoriser. La <b>compression</b> réduit la taille (avec ou sans perte).</p>',['image : pixels × 24 bits','son : f_{e} × n × voies × durée','1 octet = 8 bits ; 1 Mo = 10⁶ octets'])];
window.CHAP=ST2({n:8,f:'spcl',th:'ondes',t:'Transmettre et stocker l’information',cours:[...NEW.slice(0,4),...CRS(A),...STL.sl(N,'cours',1,2,4),...NEW.slice(4)],tabs:[TB(A,'can'),TB(A,'exercice'),TB(A,'paillasse',{label:'Thermistance et CAN 🖐'}),TB(F,'paillasse',{id:'liaison',label:'Choisir un support 🖐'})]});
}
