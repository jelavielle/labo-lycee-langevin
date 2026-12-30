"""Anonymisation des PDF de la version générique : remplace le nom de l'auteur par ses initiales
et l'en-tête « Lycée Paul Langevin » par « Laboratoire PC Lycée »."""
import pymupdf,sys,re
NOM=re.compile(r'^(Lavielle|LAVIELLE)[.,;:)»]*$')
PRE={'Jérémy':'J.','JÉRÉMY':'J.','M.':'M.','J.':'J.'}
def anonymise(path,out=None,site='Laboratoire PC Lycée'):
    doc=pymupdf.open(path);n=0
    for page in doc:
        W=page.get_text('words')  # x0,y0,x1,y1,mot,bloc,ligne,n
        reds=[]
        for i,w in enumerate(W):
            if NOM.match(w[4]):
                r=pymupdf.Rect(w[:4]);lab='L.'+w[4][8:]
                if i>0 and W[i-1][4] in PRE and W[i-1][5:7]==w[5:7]:
                    r|=pymupdf.Rect(W[i-1][:4]);lab=PRE[W[i-1][4]]+' '+lab
                elif i+1<len(W) and W[i+1][4] in('Jérémy','JÉRÉMY') and W[i+1][5:7]==w[5:7]:
                    r|=pymupdf.Rect(W[i+1][:4]);lab='J. L.'
                reds.append((r,lab))
            elif w[4] in('Jérémy','JÉRÉMY') and not (i+1<len(W) and NOM.match(W[i+1][4])) and not (i>0 and NOM.match(W[i-1][4])):
                reds.append((pymupdf.Rect(w[:4]),'J.'))
        for i,w in enumerate(W):
            if w[4].rstrip('.,;:)') in ('Langevin','LANGEVIN'):
                r=pymupdf.Rect(w[:4]);j=i
                for k in (1,2):  # « Lycée Paul » ou « Paul » avant, sur la même ligne
                    if i-k>=0 and W[i-k][5:7]==w[5:7] and W[i-k][4] in ('Paul','PAUL','Lycée','lycée','LYCÉE','PAUL-','Lycee'):
                        r|=pymupdf.Rect(W[i-k][:4]);j=i-k
                lab=site if j<i-1 or (j==i-1 and W[j][4] in('Lycée','lycée','LYCÉE')) else site
                reds.append((r,lab))
            elif w[4].endswith('Langevin') or w[4].endswith('angevin'):
                reds.append((pymupdf.Rect(w[:4]),site))
        for r,lab in reds:
            r=pymupdf.Rect(r.x0-0.3,r.y0-0.3,r.x1+0.3,r.y1+0.3)
            page.add_redact_annot(r,text=lab,fontname='helv',fontsize=max(5,min(13,r.height*0.70)),align=pymupdf.TEXT_ALIGN_LEFT,fill=False,text_color=(0,0,0))
            n+=1
        if reds: page.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE,graphics=pymupdf.PDF_REDACT_LINE_ART_NONE)
    m=doc.metadata or {}
    if re.search('avielle|Langevin',''.join(str(v) for v in m.values())):
        doc.set_metadata({k:(re.sub(r'J[ée]r[ée]my\s+Lavielle|Lavielle','J. L.',v) if isinstance(v,str) else v) for k,v in m.items()});n+=1
    if n: doc.save(out or path+'.tmp',garbage=3,deflate=True)
    doc.close();return n
if __name__=='__main__':
    for p in sys.argv[1:]:print(p,anonymise(p,'/tmp/red/'+p.split('/')[-1]))
