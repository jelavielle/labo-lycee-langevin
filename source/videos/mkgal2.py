import sys, os, json, shutil
sys.path.insert(0, '/home/claude/v3b')
from playlists import LEVELS, COLLEGE, TIT
out = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/v3b/galerie'
copy = '--nocopy' not in sys.argv
SRC = {'--college': COLLEGE, '--tout': LEVELS + COLLEGE}
LV = next((SRC[a] for a in sys.argv if a in SRC), LEVELS)
os.makedirs(out + '/v', exist_ok=True)
data, n = [], 0
for k, name, pg, chs in LV:
    L = []
    for cid, lab, t, vids in chs:
        v = [[i, TIT[i]] for i in vids if os.path.exists(f'/home/claude/v3b/hd/{i}.mp4')]
        if v: L.append({'id': cid, 'l': lab, 't': t, 'v': v})
    if L: data.append({'k': k, 'n': name, 'ch': L})
used = sorted({i for x in data for c in x['ch'] for i, _ in c['v']})
if copy:
    for i in used: shutil.copy(f'/home/claude/v3b/hd/{i}.mp4', f'{out}/v/{i}.mp4')
html = open('/home/claude/v3b/gal2.tpl.html').read().replace('__DATA__', json.dumps(data, ensure_ascii=False))
if '--college' in sys.argv:
    html = html.replace('Labo Lycée Langevin', 'Labo Collège').replace('du lycée (Seconde, Première et Terminale spécialité, STL, STI2D)', 'du collège (6e, 5e, 4e, 3e, panneau maths et brevet)').replace('>Terminale spé<', '>6e<')
if '--tout' in sys.argv:
    html = html.replace('du lycée (Seconde, Première et Terminale spécialité, STL, STI2D)', 'du lycée et du collège')
open(out + '/index.html', 'w').write(html)
json.dump({x['k']: {c['id']: len(c['v']) for c in x['ch']} for x in data}, open(out + '/counts.json', 'w'))
print(len(used), 'fichiers vidéo ;', ', '.join(f"{x['n']} {sum(len(c['v']) for c in x['ch'])}" for x in data))
