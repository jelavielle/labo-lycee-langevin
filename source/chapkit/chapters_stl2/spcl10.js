{
/* Terminale STL · SPCL · Chapitre 10 · Transferts thermiques et pompes à chaleur */
//@include stl2kit.js
//@use A chapters/ch13.js
function pac(p){let s=BK.box(40,60,180,70,'source froide','extérieur, T_{f}',C2,'color-mix(in srgb,'+C2+' 15%,var(--card))')+BK.box(380,60,180,70,'source chaude','maison, T_{c}',C3,'color-mix(in srgb,'+C3+' 15%,var(--card))')+BK.box(210,230,180,80,'pompe à chaleur','compresseur');
 if(p>.25)s+=arrow(130,130,230,240,C2)+T(140,200,'Q_{f}',{s:16,b:1,c:C2});if(p>.45)s+=arrow(300,380,300,312,INK)+T(315,370,'W électrique',{s:15,b:1,a:'start'});if(p>.6)s+=arrow(370,240,470,130,C3)+T(450,200,'Q_{c} = Q_{f} + W',{s:16,b:1,c:C3,a:'start'});
 if(p>.8)s+=T(300,30,'COP = Q_{c} ÷ W > 1',{s:18,b:1,c:AI});return s}
const NEW=[
 {title:'La pompe à chaleur',dur:14,html:'<p>Une <b>pompe à chaleur</b> prélève de l’énergie à une source froide (air extérieur, sol) et la cède à une source chaude (maison), grâce à un travail électrique W. Le premier principe donne Q<sub>c</sub> = Q<sub>f</sub> + W.</p>',frame:pac},
 SF('Coefficient de performance','<p>On évalue une pompe à chaleur par son <b>COP</b> (énergie utile ÷ énergie payée). Il est d’autant plus grand que l’écart de température est faible.</p>',[{p:['COP = ',{f:['Q_{c}','W']}]},{p:['COP_{max} = ',{f:['T_{c}','T_{c} − T_{f}']}],n:'températures en kelvins'},'T_{c} = 308 K, T_{f} = 278 K : COP_{max} ≈ 10 ; réel ≈ 3 à 4']),
 SF('Réfrigérateur et climatiseur','<p>Même machine, utilisée « à l’envers » : l’énergie utile est celle prélevée à la source froide.</p>',[{p:['efficacité = ',{f:['Q_{f}','W']}]}])];
window.CHAP=ST2({n:10,f:'spcl',th:'energie',t:'Transferts thermiques et pompes à chaleur',cours:[...CRS(A),...NEW],tabs:A.tabs.filter(t=>t.id!=='cours'&&t.id!=='labo')});
}
