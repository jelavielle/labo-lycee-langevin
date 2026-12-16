import glob,os,re
theme=open('theme.css').read().replace('__FONTS__','../fonts');TY=open('frac.js').read()+'\n'+open('typo.js').read()+'\n'+open('mobile.js').read();css=open('chapkit.css').read();g=open('frac.js').read()+'\n'+open('glass.js').read()+'\n'+open('bench.js').read()+'\n'+open('manip.js').read()+'\n'+open('../outils/mathkit.js').read()+'\n'+open('../outils/mathgraph.js').read();k=open('chapkit.js').read()+'\n'+open('drills.js').read()
FONT='<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Fredoka:wght@600&display=swap" rel="stylesheet">'
for f in sorted(glob.glob('chapters/ch*.js')):
    n=os.path.basename(f)[:-3];src=open(f).read()
    mp='manips/'+n+'.js'
    if os.path.exists(mp):src+='\n'+open(mp).read()
    num=re.search(r"num:(\d+)",src).group(1);title=re.search(r"title:'([^']*)',tabs",src).group(1)
    html=f'''<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Chapitre {num} · {title}</title>{FONT}<style>{theme}{css}</style></head><body>
<noscript>Cette page nécessite JavaScript.</noscript>
<script>{g}</script><script>{k}</script><script>{src}</script><script>addDrills(window.CHAP);Chap(window.CHAP);</script><script>{TY}</script></body></html>'''
    open(f'../site/chapitres/{n}.html','w').write(html);print('built',n)
