import sys,glob,os
import json
TY=open('../chapkit/frac.js').read()+'\n'+open('../chapkit/typo.js').read()+'\n'+open('../chapkit/mobile.js').read()
CM=json.load(open('chapmap.json'))
css=open('labkit.css').read()+open('../chapkit/theme.css').read().replace('__FONTS__','../fonts')+open('lab2.css').read();kit=open('labkit.js').read();chem=open('chem.js').read()+'\n'+open('mech.js').read()
FONT='<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Fredoka:wght@600&display=swap" rel="stylesheet">'
MS='<script>new MutationObserver(()=>{for(const c of document.querySelectorAll(".stack td:not([data-l])")){let i=0,p=c;while(p=p.previousElementSibling)i+=p.colSpan;const t=c.closest("table");c.dataset.l=t.rows[0].cells[i]?.textContent||""}}).observe(document,{childList:true,subtree:true})</script>'
for f in sorted(glob.glob('labs/*.js')):
    name=os.path.basename(f)[:-3];cfg=open(f).read()
    import re;title=re.search(r"title:'([^']*)'",cfg).group(1).replace('Labo : ','');title=re.sub('<[^>]+>','',title)
    title=title[0].upper()+title[1:]
    html=f'''<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>{FONT}<style>{css}</style>{MS}</head><body>
<script>window.LABCH={json.dumps({'n':CM.get(name,['',''])[0],'th':CM.get(name,['','matiere'])[1]})};</script>
<script>{kit}</script>
<script>{chem}</script>
<script>{cfg}</script>
<script>Lab(window.LABCFG);</script>
<script>{TY}</script>
</body></html>'''
    open(f'../site/labs/{name}.html','w').write(html);print('built',name)
