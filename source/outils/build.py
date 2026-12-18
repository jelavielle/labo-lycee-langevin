import os
B='../'
r=lambda p:open(B+p).read()
css=r('chapkit/theme.css').replace('__FONTS__','../fonts')+r('chapkit/chapkit.css')+r('ecekit/ecekit.css')+'.score{font-size:14px;color:var(--mut);margin-right:6px}.score b{color:var(--acc-ink)}.v{position:relative;display:inline-block}.v::after{content:"";position:absolute;left:10%;right:5%;top:-.05em;border-top:1.5px solid currentColor}.v::before{content:"";position:absolute;right:4%;top:-.22em;border:.2em solid transparent;border-left:.32em solid currentColor;border-right:0}'
base=r('chapkit/frac.js')+'\n'+r('chapkit/glass.js')+'\n'+r('ecekit/anim.js')+'\n'+r('outils/gestes.js')+'\n'+r('outils/mathkit.js')+'\n'+r('outils/mathgraph.js')
FONT='<link href="../assets/fonts.css" rel="stylesheet">'
HEAD=lambda t:f'<!DOCTYPE html>\n<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{t}</title>{FONT}<style>{css}</style></head><body><noscript>Cette page nécessite JavaScript.</noscript>'
TY=r('chapkit/frac.js')+'\n'+r('chapkit/typo.js')+'\n'+r('chapkit/mobile.js')
os.makedirs(B+'site/outils',exist_ok=True)
for name,src,title in [('gestes','gestes','Les gestes du laboratoire'),('maths','maths-outils','Maths : les outils'),('maths-meca','maths-meca','Maths : équations et mécanique'),('maths-premiere','maths-premiere','Les maths du physicien · Première spé'),('maths-seconde','maths-seconde','Les maths du physicien · Seconde')]:
    open(B+f'site/outils/{name}.html','w').write(HEAD(title)+f'<script>{base}</script><script>{r("chapkit/diag.js")}{r("chapkit/chapkit.js")}</script><script>{r("outils/pages/"+src+".js")}</script><script>Chap(window.CHAP);</script><script>{TY}</script></body></html>');print('built',name)

def wrap(var,src):return f"const {var}=(()=>{{const SAVE=window.CHAP;\n{r('outils/pages/'+src+'.js')}\nconst R=window.CHAP;window.CHAP=SAVE;return R}})();\n"
mb=wrap('P2S','maths-seconde')+wrap('P1S','maths-premiere')+wrap('PT1','maths-outils')+wrap('PT2','maths-meca')+r('outils/pages/maths-bts.js')
open(B+'site/outils/maths-bts.html','w').write(HEAD('Les maths du technicien · BTS Ciel')+f'<script>{base}</script><script>{r("chapkit/diag.js")}{r("chapkit/chapkit.js")}</script><script>{mb}</script><script>Chap(window.CHAP);</script><script>{TY}</script></body></html>');print('built maths-bts')
icons=r('ecekit/ecekit.js')
open(B+'site/outils/atelier.html','w').write(HEAD('Atelier verrerie')+f'<script>{base}</script><script>{icons}</script><script>{r("outils/atelier.js")}</script><script>{TY}</script></body></html>');print('built atelier')
