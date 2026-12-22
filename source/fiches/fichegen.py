# Générateur de fiches méthode (même mise en page que les fiches de Terminale spé de Dje)
import os,subprocess,re
PRE=r'''% ===================================================================
%  Fiche méthode — %NIVEAU% — physique-chimie
%  Compilation : lualatex   (fichier autonome)
% ===================================================================
\documentclass[11pt]{article}
\usepackage[a4paper,landscape,margin=0.5cm]{geometry}
\IfFileExists{french.ldf}{\usepackage[french]{babel}}{}
\usepackage{amsmath,amssymb}
\usepackage{tikz}
\usetikzlibrary{arrows.meta,shapes.symbols,shapes.geometric,shapes.misc,calc,decorations.pathreplacing}
\IfFileExists{french.ldf}{\usetikzlibrary{babel}}{}
\pagestyle{empty}
\setlength{\parindent}{0pt}
\newcommand{\V}[1]{\overrightarrow{#1}}
\newcommand{\ce}[1]{\ensuremath{\mathrm{#1}}}
\tikzset{
  cadre/.style   ={draw=black!65, line width=1.3pt, rounded corners=14pt},
  titre/.style   ={draw=black, line width=0.9pt, double, double distance=1.4pt, fill=white, font=\large\bfseries\scshape, inner sep=6pt},
  onglet/.style  ={draw=black, line width=1pt, rounded corners=9pt, fill=white, font=\bfseries\scshape, inner sep=5pt},
  num/.style     ={circle, draw=black, line width=1pt, fill=white, font=\bfseries, minimum size=0.62cm, inner sep=0pt},
  txt/.style     ={align=flush left, font=\small},
  ctxt/.style    ={align=flush center, font=\small},
  boite/.style   ={draw=black!70, line width=0.9pt, rounded corners=8pt, fill=white, align=flush center, font=\small, inner sep=5pt},
  fl/.style      ={-{Stealth[length=3mm]}, line width=1.1pt, black!75},
  danger/.style  ={starburst, starburst points=11, starburst point height=0.16cm, fill=black, draw=black, minimum size=0.75cm, inner sep=0pt, text=white, font=\bfseries},
}
\newcommand{\Titre}[1]{\node[titre] at (14,19.0) {#1};}
\newcommand{\Cadre}[5]{\draw[cadre] (#1,#2) rectangle (#3,#4);\if\relax\detokenize{#5}\relax\else\node[onglet] at ({(#1+#3)/2},#4) {#5};\fi}
\newcommand{\Num}[2]{\node[num] at #1 {#2};}
\newcommand{\Attention}[4]{\node[boite, text width=#2] (#4) at #1 {#3};\node[danger] at (#4.north west) {!};\node[fill=white, font=\scriptsize\bfseries, inner sep=1pt] at ($(#4.north)+(0,0.02)$) {ATTENTION !!!};}
\newcommand{\Astuce}[5]{\draw[line width=1.1pt, black!70] #1 ellipse (#2 and #3);\node[font=\bfseries, fill=white, inner sep=2pt] at ($#1+(0,#3)$) {Astuce :};\node[ctxt, text width=#4] at #1 {#5};}
\newcommand{\Pied}[3]{\node[anchor=west, font=\scriptsize\itshape, black!70] at (0,-0.28) {Fiche méthode n\textsuperscript{o}\,#1};\node[anchor=east, font=\scriptsize\itshape, black!70] at (28,-0.28) {#3 -- #2};}
\begin{document}
\centering
\begin{tikzpicture}
\useasboundingbox (0,-0.45) rectangle (28,19.55);
'''
def tex(F,niveau):
    s=PRE.replace('%NIVEAU%',niveau)
    s+=f"%% NOM: {F['nom']}\n\\Titre{{{F['titre']}}}\n\\Cadre{{0}}{{14.3}}{{28}}{{18.35}}{{}}\n"
    for i,(h,b) in enumerate(F['etapes']):
        x=9*i
        s+=f"\\Num{{({x+0.65},17.75)}}{{{i+1}}}\n\\node[txt, anchor=west, text width=8cm] at ({x+1.1},17.75) {{{h}}};\n"
        s+=f"\\node[ctxt, text width=8.4cm] at ({x+4.6},15.85) {{{b}}};\n"
    s+="\\draw[fl] (8.6,16.3) to[bend left=25] (9.4,17.35);\n\\draw[fl] (17.6,16.3) to[bend left=25] (18.4,17.35);\n"
    a1,a2=F['attention']
    s+=f"\\Attention{{(3.85,12.95)}}{{6.6cm}}{{{a1}}}{{at1}}\n\\Attention{{(3.85,10.75)}}{{6.6cm}}{{{a2}}}{{at2}}\n"
    s+=f"\\Astuce{{(14,11.85)}}{{6.0}}{{1.85}}{{10.4cm}}{{{F['astuce']}}}\n"
    kt,kb=F['cle']
    s+=f"\\node[boite, text width=6.4cm, align=flush left] (cle) at (24.3,11.85) {{\\textbf{{{kt}}}\\\\[2pt] {kb}}};\n\\draw[fl] (20.05,11.85) -- (cle.west);\n"
    s+="\\draw[fl] (9.2,10.5) to[bend right=15] (6.8,9.75);\n\\draw[fl] (18.8,10.5) to[bend left=15] (21.2,9.75);\n"
    lo,lt=F['gauche']
    s+=f"\\Cadre{{0}}{{0}}{{13.7}}{{9.4}}{{{lo}}}\n"
    if lt.lstrip().startswith('\\begin{scope}') or lt.lstrip().startswith('\\draw') or lt.lstrip().startswith('\\node') or lt.lstrip().startswith('\\fill'):
        s+=lt+'\n'
    else:
        s+=f"\\node[align=flush left, font=\\normalsize, text width=12.4cm] at (6.85,4.55) {{{lt}}};\n"
    ro,form,ch,a3=F['droite']
    s+=f"\\Cadre{{14.3}}{{0}}{{28}}{{9.4}}{{{ro}}}\n"
    s+=f"\\node[draw=black, line width=1pt, rounded corners=5pt, inner sep=6pt, align=center] at (21.15,7.75) {{{form}}};\n"
    for i,c in enumerate(ch):
        s+=f"\\node[boite, text width=3.6cm] (c{i+1}) at ({16.9+4.25*i},5.0) {{{c}}};\n"
    s+="\\draw[fl] (c1) -- (c2); \\draw[fl] (c2) -- (c3);\n"
    s+=f"\\Attention{{(21.15,1.7)}}{{11.6cm}}{{{a3}}}{{at3}}\n"
    s+=f"\\Pied{{{F['n']}}}{{{F['chap']}}}{{{niveau}}}\n\\end{{tikzpicture}}\n\\end{{document}}\n"
    return s
def build(F,niveau,outdir,name):
    os.makedirs(outdir,exist_ok=True);p=f'{outdir}/{name}.tex';open(p,'w').write(tex(F,niveau))
    r=subprocess.run(['xelatex','-interaction=nonstopmode','-halt-on-error',name+'.tex'],cwd=outdir,capture_output=True,text=True)
    ok=os.path.exists(f'{outdir}/{name}.pdf') and r.returncode==0
    over=re.findall(r'Overfull \\hbox \(([\d.]+)pt',r.stdout)
    for e in ('aux','log'):
        try:os.remove(f'{outdir}/{name}.{e}')
        except: pass
    return ok,(r.stdout[-600:] if not ok else ''),over
