{
/* Première STI2D · Chapitre 11 · Solutions et sécurité au laboratoire */
//@include sti1kit.js
//@use A chapters_seconde/ch02.js
//@use B chapters_stl1/spcl01.js
const NEW=[
 SF('Masse molaire et quantité de matière','<p>La <b>masse molaire</b> M est la masse d’une mole d’entités. Elle relie la masse et la quantité de matière.</p>',['n = m / M','M en g/mol ; M(H₂O) = 18,0 g/mol']),
 SF('Concentrations','<p>La concentration en masse se donne en g/L, la concentration en quantité de matière en mol/L.</p>',[{p:['c_m = ',{f:['m','V']},' ; c = ',{f:['n','V']}]},'c_m = c × M']),
 SF('La dilution conserve le soluté','<p>On prépare une solution par <b>dissolution</b> d’un solide pesé, ou par <b>dilution</b> d’une solution mère : la quantité de soluté prélevée se conserve.</p>',['dilution : c_{mère} × V_{mère} = c_{fille} × V_{fille}','facteur de dilution : F = c_{mère} / c_{fille}'])];
window.CHAP=S1D({n:11,th:'matiere',t:'Solutions et sécurité au laboratoire',cours:[...CRS(A),...NEW,...CRS(B)],tabs:[...RN(A),...RN(B,"b")]});
}
