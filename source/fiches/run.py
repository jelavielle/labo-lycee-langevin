import sys,importlib,os,subprocess
from fichegen import build
mod,niveau,lv=sys.argv[1],sys.argv[2],sys.argv[3]
only=set(sys.argv[4].split(',')) if len(sys.argv)>4 else None
F=importlib.import_module(mod).F
for i,f in enumerate(F,1):
    f.setdefault('n',1);ch=f.get('ch',i);name=f.get('file',f'Fiche-ch{ch:02d}-1')
    if only and name not in only:continue
    ok,err,over=build(f,niveau,f'out/{lv}',name)
    print(name,'OK' if ok else 'FAIL',over[:3]);
    if not ok:print(err)
    else:subprocess.run(['pdftoppm','-png','-r','45',name+'.pdf',name],cwd=f'out/{lv}')
