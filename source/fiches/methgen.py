"""Générateur des fiches méthode (A4 paysage, noir et blanc).

Chaque fiche est un dict :
  n, chap (« Chapitre 7 · Mouvement dans un champ uniforme »), titre (« Comment … ? »),
  etapes : liste de (titre, texte) ; un élément ('CHOIX', question, [(cas, outil), …]) insère un aiguillage,
           un élément ('SCHEMA', code TikZ, légende) insère un schéma ;
  exemple : (énoncé, [(numéro d’étape, texte), …], conclusion) ;
  pieges : liste de textes.
"""
import os, re, subprocess

PRE = r'''\documentclass[12pt]{article}
\usepackage[a4paper,landscape,margin=0.9cm,bottom=0.8cm]{geometry}
\usepackage{fontspec}
\IfFileExists{french.ldf}{\usepackage[french]{babel}}{}
\usepackage{amsmath,amssymb}
\usepackage[version=4]{mhchem}
\usepackage{tikz}
\usetikzlibrary{arrows.meta,calc,positioning,decorations.pathreplacing,patterns,decorations.pathmorphing}
\usepackage{enumitem}
\pagestyle{empty}
\thickmuskip=5mu plus 1mu\medmuskip=4mu plus 1mu
\setlength{\parindent}{0pt}
\setlength{\parskip}{0pt}
\newcommand{\V}[1]{\overrightarrow{#1}}
\newcommand{\Num}[1]{\tikz[baseline=(c.base)]\node[circle,draw=black,line width=0.9pt,inner sep=1.2pt,minimum size=1.25em,font=\small\bfseries](c){#1};}
\newcommand{\Etape}[2]{\par\smallskip\noindent\begin{minipage}[t]{1.6em}\vspace{0pt}\Num{\theetape}\end{minipage}\hfill\begin{minipage}[t]{\dimexpr\linewidth-2.1em}\vspace{0pt}{\bfseries #1}\\[1pt]{\small\raggedright #2\par}\end{minipage}\par\stepcounter{etape}}
\newcounter{etape}
\newcommand{\Bloc}[2]{\begin{tikzpicture}\node[draw=black!60,line width=0.8pt,rounded corners=6pt,inner sep=6pt,text width=\dimexpr\linewidth-12pt-1.6pt,align=left](b){#2};
\node[fill=white,draw=black,line width=0.9pt,rounded corners=4pt,inner sep=3pt,font=\small\bfseries\scshape,anchor=west] at ([xshift=10pt]b.north west){#1};\end{tikzpicture}}
\begin{document}
'''

def esc_title(t): return t

def _pc(x):
    if isinstance(x, str): return re.sub(r'(?<!\\)%', r'\\%', x)
    if isinstance(x, (list, tuple)): return type(x)(_pc(y) for y in x)
    if isinstance(x, dict): return {k: (_pc(v) if k != 'etapes' else [e if e[0] == 'SCHEMA' else _pc(e) for e in v]) for k, v in x.items()}
    return x

def tex(F, niveau):
    F = _pc(F)
    s = PRE.replace('[12pt]{article}', '[%dpt]{article}' % F.get('pt', 12))
    s += r'\setcounter{etape}{1}' + '\n'
    # bandeau
    s += r'\noindent{\small\itshape %s · %s}\hfill{\small\itshape Fiche méthode n\textsuperscript{o}\,%s}\\[2pt]' % (niveau, F['chap'], F['n']) + '\n'
    s += r'\begin{tikzpicture}\node[draw=black,line width=1pt,double,double distance=1.3pt,inner sep=6pt,text width=\dimexpr\linewidth-17pt,align=center,font=\Large\bfseries]{%s};\end{tikzpicture}\\[4pt]' % F['titre'] + '\n'
    # colonne gauche : méthode
    gauche = ''
    for e in F['etapes']:
        if e[0] == 'CHOIX':
            q, cas = e[1], e[2]
            per = 2 if len(cas) == 4 else len(cas)
            w = 1.0 / per
            gauche += r'\par\smallskip\noindent\begin{tikzpicture}[x=\linewidth]' + '\n'
            gauche += r'\node[draw=black,line width=0.9pt,rounded corners=3pt,inner sep=3pt,font=\small\bfseries,fill=black!8] (q) at (0.5,0) {%s};' % q + '\n'
            for i, co in enumerate(cas):
                c, o = co[0], r'\textbf{%s}' % co[1] + (r'\\[1pt] %s' % co[2] if len(co) > 2 else '')
                x = w * (i % per + 0.5)
                pos = '(%.3f,-0.62)' % x if i < per else '([yshift=-6pt]c%d.south)' % (i - per)
                gauche += r'\node[draw=black!70,line width=0.8pt,rounded corners=5pt,inner sep=4pt,text width=%.3f\linewidth,align=center,font=\small,anchor=north] (c%d) at %s {%s\\[2pt]$\Downarrow$\\[1pt]%s};' % (w - 0.04, i, pos, c, o) + '\n'
                if i >= per: continue
                gauche += r'\draw[-{Stealth[length=2.5mm]},line width=0.9pt] (q.south) -- (c%d.north);' % i + '\n'
            gauche += r'\end{tikzpicture}\par' + '\n'
        elif e[0] == 'SCHEMA':
            gauche += r'\par\smallskip\begin{center}' + e[1] + (r'\\[-1pt]{\footnotesize\itshape %s}' % e[2] if len(e) > 2 and e[2] else '') + r'\end{center}\par' + '\n'
        else:
            gauche += r'\Etape{%s}{%s}' % (e[0], e[1]) + '\n'
    # colonne droite : exemple
    en, sol, concl = F['exemple']
    droite = r'{\small\raggedright\rule{0pt}{1.7em}%s\par}' % en
    corps = ''
    for k, t in sol:
        corps += r'\par\smallskip\noindent\begin{minipage}[t]{1.6em}\vspace{0pt}\Num{%s}\end{minipage}\hfill\begin{minipage}[t]{\dimexpr\linewidth-2.1em}\vspace{0pt}\small\raggedright %s\par\end{minipage}' % (k, t) + '\n'
    if concl:
        corps += r'\par\medskip\noindent\fbox{\parbox{\dimexpr\linewidth-2\fboxsep-2\fboxrule}{\small %s}}' % concl + '\n'
    s += r'\noindent\begin{minipage}[t]{0.475\linewidth}\vspace{0pt}' + '\n'
    s += r'\Bloc{Ce qu’il faut faire}{\rule{0pt}{0.5em}\par' + gauche + '}' + '\n'
    s += r'\end{minipage}\hfill\begin{minipage}[t]{0.505\linewidth}\vspace{0pt}' + '\n'
    s += r'\Bloc{Exemple corrigé}{' + droite + r'\par\smallskip\hrule\par' + corps + '}' + '\n'
    if F.get('pieges'):
        items = ''.join(r'\item ' + p + '\n' for p in F['pieges'])
        s += r'\par\medskip\noindent\Bloc{Pièges à éviter}{\small\begin{itemize}[leftmargin=1.2em,itemsep=1pt,topsep=1pt,parsep=0pt]' + items + r'\end{itemize}}' + '\n'
    s += r'\end{minipage}\par' + '\n'
    s += r'\vfill\noindent{\scriptsize\itshape %s · M. Lavielle · licence CC BY-SA 4.0}\hfill{\scriptsize\itshape %s}' % (F.get('pied', 'Labo Lycée Langevin'), F['chap']) + '\n'
    s += r'\end{document}' + '\n'
    return s

def build(F, niveau, outdir, name):
    os.makedirs(outdir, exist_ok=True)
    open(f'{outdir}/{name}.tex', 'w').write(tex(F, niveau))
    r = subprocess.run(['xelatex', '-interaction=nonstopmode', '-halt-on-error', name + '.tex'], cwd=outdir, capture_output=True, text=True)
    pdf = f'{outdir}/{name}.pdf'
    ok = os.path.exists(pdf) and r.returncode == 0
    pages = 0
    if ok:
        pages = int(re.search(r'Pages:\s+(\d+)', subprocess.run(['pdfinfo', pdf], capture_output=True, text=True).stdout).group(1))
    over = re.findall(r'Overfull \\[hv]box \(([\d.]+)pt', r.stdout)
    for e in ('aux', 'log'):
        try: os.remove(f'{outdir}/{name}.{e}')
        except OSError: pass
    return ok, pages, over, (r.stdout[-1500:] if not ok else '')
