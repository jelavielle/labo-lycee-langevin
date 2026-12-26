import importlib, sys, json, os, shutil
sys.path.insert(0, '/home/claude/v3b')
CH = {1:'Réactions acide-base',2:'Méthodes d’analyse physique',3:'Méthodes d’analyse chimique',4:'Radioactivité',5:'Évolution temporelle d’une transformation',6:'Cinématique du point',7:'Forces et champ uniforme',8:'Lois de Kepler',9:'Évolution spontanée d’un système',10:'Force des acides et des bases',11:'Ondes mécaniques et lumineuses',12:'Structure et optimisation en chimie organique',13:'Thermodynamique',14:'Dynamique d’un système électrique',15:'Lunette astronomique',16:'La lumière : un flux de photons',17:'Mécanique des fluides'}
data = []
for n in range(1, 18):
    f = f'/home/claude/v3b/ch{n:02d}.py'
    if not os.path.exists(f): continue
    m = importlib.import_module(f'ch{n:02d}')
    vids = []
    for sid, t in m.VIDEOS:
        src = f'/home/claude/v3b/hd/{sid}.mp4'
        if os.path.exists(src):
            shutil.copy(src, f'/home/claude/v3b/galerie/v/{sid}.mp4'); vids.append([sid, t])
    if vids: data.append({'n': n, 't': CH[n], 'v': vids})
tpl = open('/home/claude/v3b/gal.tpl.html').read()
open('/home/claude/v3b/galerie/index.html', 'w').write(tpl.replace('__DATA__', json.dumps(data, ensure_ascii=False)))
print(sum(len(c['v']) for c in data), 'vidéos,', len(data), 'chapitres')
