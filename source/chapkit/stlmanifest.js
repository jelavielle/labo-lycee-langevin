/* Liste les onglets réels des pages STL (après exécution) pour la page d'accueil */
const fs=require('fs');const {JSDOM,VirtualConsole}=require('/home/claude/jt/node_modules/jsdom');const out={};
for(const d of['premiere-stl','terminale-stl','bts','premiere-sti2d','terminale-sti2d','seconde','premiere','chapitres']){const dir=(process.env.SITE||'/home/claude/site')+'/'+d;if(!fs.existsSync(dir))continue;
 for(const f of fs.readdirSync(dir).filter(x=>x.endsWith('.html')).sort()){const vc=new VirtualConsole();const dom=new JSDOM(fs.readFileSync(dir+'/'+f,'utf8'),{runScripts:'dangerously',virtualConsole:vc,url:'https://x.test/a/b.html'});
  const C=dom.window.CHAP;out[d+'/'+f]=C.tabs.map(t=>[t.id,t.label,t.type,t.def&&t.def.title||''])}}
fs.writeFileSync((process.env.SITE||'/home/claude/site')+'/stl-manifest.json',JSON.stringify(out));console.log('manifest',Object.keys(out).length);
