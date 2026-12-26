import re,glob
ok=set("œŒ’–—…«»éèêëàâäîïôöùûüçÉÈÊÀÂÎÔÙÛÇ°  ")
for f in sorted(glob.glob('ch*.py')):
    for i,l in enumerate(open(f),1):
        if re.search(r'fr\(|titre_haut\(|TITRE|KICK|\("C\d\dV\d"|QUESTION',l): continue
        for m in re.finditer(r'r?(["\'])((?:\\.|(?!\1).)*)\1',l):
            bad=[c for c in m.group(2) if ord(c)>127 and c not in ok]
            if bad: print(f,i,''.join(sorted(set(bad))),'|',m.group(2)[:80])
