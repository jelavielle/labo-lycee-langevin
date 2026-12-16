css=open('common.css').read();body=open('body.html').read();eng=open('engine.js').read()
FONT='<link href="../assets/fonts.css" rel="stylesheet">'
def page(title,version,overlay,legend,extra_css,libs,view):
    b=body.replace('{{VERSION}}',version).replace('{{OVERLAY}}',overlay).replace('{{LEGEND}}',legend)
    return f'''<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>{FONT}
<style>
{css}{extra_css}
</style><script>new MutationObserver(()=>{{for(const c of document.querySelectorAll('.stack td:not([data-l])')){{let i=0,p=c;while(p=p.previousElementSibling)i+=p.colSpan;c.dataset.l=c.closest('table').rows[0].cells[i]?.textContent||''}}}}).observe(document,{{childList:true,subtree:true}})</script></head><body>
{b}
{libs}
<script>
{eng}
</script>
<script>
{view}
</script>
</body></html>'''
open('../site/labs/rc-2d.html','w').write(page('Labo RC en 2D','version 2D','','Les petits points sont des électrons : ils se déplacent dans le sens opposé au courant i. Clique sur l’interrupteur K pour le basculer.','','',open('view2d.js').read()))
ov='<div class="ov" id="ov"><button id="bOpen">Ouvrir le manuel</button><button id="bLab" hidden>Aller au poste de labo</button><button id="bBook" hidden>Revenir au manuel</button></div>'
xcss='.ov{position:absolute;left:12px;top:12px;display:flex;gap:8px;flex-wrap:wrap}.ov button{box-shadow:0 2px 8px rgba(0,0,0,.15)}.ov button[hidden]{display:none}#view canvas{cursor:grab}'
libs='<script src="../assets/three.min.js"></script>\n<script src="../assets/OrbitControls.js"></script>'
open('../site/labs/rc-3d.html','w').write(page('Labo RC en 3D','version 3D',ov,'Fais tourner la vue au doigt ou à la souris, zoome avec la molette. Clique sur le levier de l’interrupteur K pour le basculer. Les petites sphères sombres sont des électrons.',xcss,libs,open('view3d.js').read()))
