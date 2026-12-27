"""Animations sur mesure pour les vidéos de Seconde, Première spé, STL et STI2D."""
from kvis import *
from kvis import _rect_circuit


def tri_n(s, titres, cols, items):
    """Tri en n colonnes : items = [(texte, indice de colonne)]."""
    n = len(titres)
    xs = np.linspace(-5, 5, n)
    T = [lbl(t, 32, c).move_to([x, 2.1, 0]) for t, c, x in zip(titres, cols, xs)]
    s.play(*[Write(t) for t in T])
    k = [0] * n
    for t, i in items:
        m = etiq_box(t, cols[i], size=28).move_to(ORIGIN)
        s.play(FadeIn(m, scale=0.8), run_time=0.4)
        s.play(m.animate.move_to(T[i].get_center() + DOWN * (0.9 + 0.75 * k[i])), run_time=0.6)
        k[i] += 1
    s.wait(1.0)


# ============ Seconde : chimie ============
def kofler(s):
    bar = VGroup(*[Rectangle(width=0.5, height=0.7, stroke_width=0, fill_color=interpolate_color(ManimColor(BLEU), ManimColor(ROUGE), i / 19), fill_opacity=0.75) for i in range(20)]).arrange(RIGHT, buff=0).shift(UP * 0.3)
    gr = VGroup(*[mt(str(t), size=24).next_to(bar[i].get_corner(DL), DOWN, buff=0.1) for i, t in zip(range(0, 20, 4), range(50, 260, 40))])
    s.play(FadeIn(bar), Write(gr), Write(lbl(r"banc Kofler (en $^\circ$C)", 30).next_to(bar, UP, buff=0.4)))
    pou = grains(30, ((-4.9, -4.2), (0.35, 0.55)), color=WHITE, size=0.08, seed=2)
    s.play(FadeIn(pou))
    s.play(pou.animate.shift(RIGHT * 3.15), run_time=2.2)
    s.play(pou[15:].animate.set_color(TURQ).stretch(1.6, 0).set_opacity(0.6), run_time=0.8)
    f = Arrow(DOWN * 1.9, DOWN * 0.15, buff=0, color=JAUNE).set_x(-1.4)
    s.play(GrowArrow(f), Write(mt(r"T_{\text{fus}}=122\ ^\circ\mathrm{C}", size=40, color=JAUNE).next_to(f, DOWN)))
    L(s, "On déplace la poudre vers le chaud : là où elle fond, on lit sa température de fusion. Ici, l'acide benzoïque.", 2.2)


def concentration(s):
    b1 = becher(1.8, 2.2, lvl=0.55).shift(LEFT * 3.5 + DOWN * 0.4)
    b2 = becher(1.8, 2.2, lvl=0.9).shift(RIGHT * 3.5 + DOWN * 0.4)
    g1 = grains(16, ((-4.2, -2.8), (-1.3, -0.3)), color=JAUNE, size=0.1, seed=1)
    g2 = grains(16, ((2.8, 4.2), (-1.3, 0.4)), color=JAUNE, size=0.1, seed=3)
    s.play(FadeIn(b1), FadeIn(g1), Write(mt(r"m=2\ \mathrm{g},\ V=0{,}1\ \mathrm{L}", size=32).next_to(b1, DOWN)))
    s.play(Write(mt(r"C_m=\frac{m}{V}=20\ \mathrm{g/L}", size=40, color=JAUNE).move_to(UP * 1.9 + LEFT * 3.5)))
    s.play(FadeIn(b2), FadeIn(g2), Write(mt(r"m=2\ \mathrm{g},\ V=0{,}2\ \mathrm{L}", size=32).next_to(b2, DOWN)))
    s.play(Write(mt(r"C_m=10\ \mathrm{g/L}", size=40, color=JAUNE).move_to(UP * 1.9 + RIGHT * 3.5)))
    L(s, "Même masse de soluté dans deux fois plus de solution : la concentration en masse est divisée par deux.", 2.2)


def fiole(h=3.2, lvl=0.0, liq=EAU):
    b = Circle(radius=0.75, color=WHITE, stroke_width=3)
    col = VGroup(Line([-0.15, 0.7, 0], [-0.15, 0.7 + h * 0.55, 0]), Line([0.15, 0.7, 0], [0.15, 0.7 + h * 0.55, 0])).set_stroke(WHITE, 3)
    trait = Line([-0.25, 0.7 + h * 0.4, 0], [0.25, 0.7 + h * 0.4, 0], color=JAUNE, stroke_width=3)
    g = VGroup(b, col, trait)
    if lvl:
        g.add(Circle(radius=0.72, stroke_width=0, fill_color=liq, fill_opacity=0.4))
    return g


def fiole_dissolution(s):
    F = fiole().shift(RIGHT * 2.5 + DOWN * 1.2)
    s.play(Create(F))
    cup = VGroup(Arc(radius=0.45, start_angle=PI, angle=PI, color=WHITE, stroke_width=3)).move_to(RIGHT * 0.2 + UP * 1.6)
    sol = grains(25, ((-0.1, 0.5), (1.4, 1.65)), color=WHITE, size=0.08, seed=4)
    s.play(FadeIn(cup), FadeIn(sol), Write(lbl("1. on pèse le soluté", 30).move_to([-6.6, 2.1, 0], aligned_edge=LEFT)))
    s.play(sol.animate.move_to(F[0].get_center() + DOWN * 0.3).scale(0.7), run_time=1.5)
    s.play(Write(lbl("2. on l'introduit dans la fiole jaugée", 30).move_to([-6.6, 1.2, 0], aligned_edge=LEFT)))
    liq = Circle(radius=0.72, stroke_width=0, fill_color=EAU, fill_opacity=0.4).move_to(F[0])
    s.play(FadeIn(liq), sol.animate.set_opacity(0.0), Write(lbl("3. eau, on agite pour dissoudre", 30).move_to([-6.6, 0.3, 0], aligned_edge=LEFT)))
    col = Rectangle(width=0.28, height=F[2].get_y() - F[0].get_top()[1] + 0.05, stroke_width=0, fill_color=EAU, fill_opacity=0.4).next_to(F[0], UP, buff=-0.05)
    s.play(GrowFromEdge(col, DOWN), Write(lbl("4. on complète jusqu'au trait de jauge", 30).move_to([-6.6, -0.6, 0], aligned_edge=LEFT)), run_time=1.5)
    s.play(Indicate(F[2], color=JAUNE))
    L(s, "Le volume de la solution est alors exactement celui de la fiole : 100,0 mL par exemple.", 2.0)


def dilution_protocole(s):
    B = becher(1.6, 1.8, lvl=0.6, liq=VIOLET, op=0.6).shift(LEFT * 4.5 + DOWN * 1.0)
    F = fiole().shift(RIGHT * 2.5 + DOWN * 1.2)
    pip = VGroup(Line(UP * 1.4, DOWN * 1.0, color=WHITE, stroke_width=3), Line(UP * 1.4, DOWN * 1.0, color=WHITE, stroke_width=3).shift(RIGHT * 0.16)).move_to(LEFT * 4.5 + UP * 1.4)
    s.play(FadeIn(B), Create(F), Write(lbl("solution mère", 28, VIOLET).next_to(B, DOWN)))
    s.play(FadeIn(pip), pip.animate.shift(DOWN * 1.2))
    liqp = Rectangle(width=0.14, height=1.4, stroke_width=0, fill_color=VIOLET, fill_opacity=0.7).move_to(pip).shift(DOWN * 0.3)
    s.play(GrowFromEdge(liqp, DOWN), Write(lbl("on prélève 10,0 mL à la pipette jaugée", 28).move_to([-2.5, 2.3, 0], aligned_edge=LEFT)))
    g = VGroup(pip, liqp)
    s.play(g.animate.move_to(F[1].get_top() + UP * 1.2), run_time=1.5)
    liq = Circle(radius=0.72, stroke_width=0, fill_color=VIOLET, fill_opacity=0.25).move_to(F[0])
    s.play(liqp.animate.stretch_to_fit_height(0.05, about_edge=DOWN).set_opacity(0), FadeIn(liq))
    s.play(FadeOut(pip))
    col = Rectangle(width=0.28, height=F[2].get_y() - F[0].get_top()[1] + 0.05, stroke_width=0, fill_color=VIOLET, fill_opacity=0.25).next_to(F[0], UP, buff=-0.05)
    s.play(GrowFromEdge(col, DOWN), Write(lbl("on complète à l'eau jusqu'au trait (100,0 mL)", 28).move_to([-2.5, 1.7, 0], aligned_edge=LEFT)))
    s.play(Write(mt(r"F=\frac{V_f}{V_0}=\frac{100}{10}=10", size=40, color=JAUNE).move_to([-0.8, -0.6, 0])))
    L(s, "La solution fille est 10 fois moins concentrée : la couleur est plus pâle.", 1.8)


def echelle_atome(s):
    st = Circle(radius=2.4, color=VERT, stroke_width=4).shift(LEFT * 2)
    n = Dot(st.get_center(), radius=0.04, color=ROUGE)
    s.play(Create(st), FadeIn(n))
    s.play(Write(lbl("si l'atome avait la taille d'un stade…", 30, VERT).next_to(st, RIGHT, buff=0.4).shift(UP * 1)))
    s.play(Flash(n, color=ROUGE), Write(lbl("…le noyau serait une bille au centre", 30, ROUGE).next_to(st, RIGHT, buff=0.4).shift(DOWN * 0.2)))
    s.play(Write(mt(r"\frac{r_{\text{atome}}}{r_{\text{noyau}}}\approx 10^5", size=44, color=JAUNE).move_to(RIGHT * 3.3 + DOWN * 1.6)))
    L(s, "L'atome est essentiellement vide, mais presque toute sa masse est concentrée dans le noyau.", 2.0)


def noyau(nz, nn, seed=1):
    rng = np.random.default_rng(seed)
    pts = []
    for i in range(nz + nn):
        r = 0.16 * np.sqrt(i)
        a = i * 2.4
        pts.append(Dot([r * np.cos(a), r * np.sin(a), 0], radius=0.14, color=ROUGE if i < nz else GRIS))
    rng.shuffle(pts)
    return VGroup(*pts)


def isotopes(s):
    A = noyau(6, 6).shift(LEFT * 3.2 + UP * 0.4)
    B = noyau(6, 8, 2).shift(RIGHT * 3.2 + UP * 0.4)
    s.play(FadeIn(A, lag_ratio=0.1), Write(mt(r"{}^{12}_{\ 6}\mathrm{C}", size=52).next_to(A, DOWN, buff=0.5)))
    s.play(FadeIn(B, lag_ratio=0.1), Write(mt(r"{}^{14}_{\ 6}\mathrm{C}", size=52).next_to(B, DOWN, buff=0.5)))
    lg = VGroup(Dot(color=ROUGE), lbl("proton", 28), Dot(color=GRIS), lbl("neutron", 28)).arrange(RIGHT, buff=0.25).to_edge(UP, buff=1.2)
    s.play(FadeIn(lg))
    L(s, "Même nombre de protons (Z = 6) : même élément, le carbone. Nombre de neutrons différent : ce sont des isotopes.", 2.2)


def config_elec(s):
    noy = Dot(radius=0.25, color=ROUGE).shift(LEFT * 3)
    cs = [Circle(radius=r, color=GRIS, stroke_width=2).move_to(noy) for r in (0.8, 1.5, 2.2)]
    s.play(FadeIn(noy), *[Create(c) for c in cs], Write(lbl("Na : 11 électrons", 30).move_to(RIGHT * 3 + UP * 2.0)))
    rep = [2, 8, 1]
    txt = [r"1s^2", r"2s^2\,2p^6", r"3s^1"]
    T = VGroup()
    for c, k, t in zip(cs, rep, txt):
        es = VGroup(*[Dot(c.point_at_angle(TAU * i / k + 0.3), radius=0.09, color=BLEU) for i in range(k)])
        m = mt(t, size=44, color=JAUNE)
        T.add(m)
        T.arrange(RIGHT, buff=0.3).move_to(RIGHT * 3 + UP * 0.6)
        s.play(LaggedStart(*[FadeIn(e, scale=2) for e in es], lag_ratio=0.1), Write(m), run_time=1.3)
    L(s, "Les électrons remplissent les sous-couches dans l'ordre 1s, 2s, 2p, 3s, 3p : 2 dans une s, 6 dans une p.", 2.0)
    s.play(Indicate(T[2], color=TURQ))
    L(s, "Le dernier électron, sur la couche externe, est l'électron de valence.", 1.6)


def familles(s):
    el = [["H", "", "", "", "", "", "", "He"], ["Li", "Be", "B", "C", "N", "O", "F", "Ne"], ["Na", "Mg", "Al", "Si", "P", "S", "Cl", "Ar"]]
    G = {}
    for i, r in enumerate(el):
        for j, e in enumerate(r):
            if e:
                c = Square(side_length=0.9, color=GRIS, stroke_width=2)
                G[(i, j)] = VGroup(c, Text(e, font="DejaVu Sans", font_size=26)).move_to([-3.5 + j * 1.0, 1.2 - i * 1.0, 0])
    s.play(LaggedStart(*[FadeIn(g) for g in G.values()], lag_ratio=0.04), run_time=1.5)
    vals = VGroup(*[mt(str(j + 1), size=30, color=TURQ).move_to([-3.5 + j * 1.0, 2.1, 0]) for j in range(8)])
    s.play(Write(vals), Write(lbl("électrons de valence", 26, TURQ).next_to(vals, RIGHT, buff=0.3)))
    for col, nom, c in [(0, "alcalins", VIOLET), (6, "halogènes", VERT), (7, "gaz nobles", ORANGE)]:
        cells = [G[(i, col)] for i in range(1 if col == 0 else 0, 3) if (i, col) in G]
        side = RIGHT if col == 7 else DOWN
        s.play(*[g[0].animate.set_fill(c, 0.35).set_stroke(c) for g in cells], Write(lbl(nom, 28, c).next_to(VGroup(*cells), side, buff=0.3)), run_time=0.9)
    L(s, "Les éléments d'une même colonne ont le même nombre d'électrons de valence : ils forment une famille aux propriétés voisines.", 2.2)


def octet(s):
    na, cl = atome("Na").scale(1.6).shift(LEFT * 3), atome("Cl").scale(1.6).shift(RIGHT * 3)
    s.play(FadeIn(na), FadeIn(cl))
    e = Dot(na.get_right() + RIGHT * 0.2, color=BLEU, radius=0.12)
    s.play(FadeIn(e))
    s.play(e.animate.move_to(cl.get_left() + LEFT * 0.2), run_time=1.5)
    s.play(Write(mt(r"\mathrm{Na^+}", size=48, color=VIOLET).next_to(na, DOWN, buff=0.4)), Write(mt(r"\mathrm{Cl^-}", size=48, color=VERT).next_to(cl, DOWN, buff=0.4)))
    s.play(Write(lbl("même structure électronique que Ne", 26, VIOLET).next_to(na, DOWN, buff=1.2)), Write(lbl("même structure électronique que Ar", 26, VERT).next_to(cl, DOWN, buff=1.2)))
    L(s, "Les atomes gagnent ou perdent des électrons pour avoir la structure électronique du gaz noble le plus proche : 8 électrons externes (règle de l'octet).", 2.4)


def mole(s):
    G = VGroup(*[VGroup(*[Dot(radius=0.07, color=JAUNE) for _ in range(12)]).arrange_in_grid(3, 4, buff=0.1) for _ in range(6)]).arrange_in_grid(2, 3, buff=0.6).shift(LEFT * 2.5 + UP * 0.3)
    s.play(LaggedStart(*[FadeIn(g, lag_ratio=0.1) for g in G], lag_ratio=0.2), run_time=2)
    s.play(*[Create(SurroundingRectangle(g, color=TURQ, buff=0.1)) for g in G])
    s.play(Write(lbl("des « paquets » d'entités", 30, TURQ).move_to(RIGHT * 3.2 + UP * 1.4)))
    s.play(Write(mt(r"1\ \mathrm{mol}=6{,}02\times10^{23}\ \text{entités}", size=40, color=JAUNE).move_to(RIGHT * 2.5 + DOWN * 0.3)))
    s.play(Write(mt(r"n=\frac{N}{N_A}", size=44).move_to(RIGHT * 3 + DOWN * 1.5)))
    L(s, "Comme on compte les œufs par douzaines, on compte les atomes par moles.", 2.0)


def limitant(s):
    R = VGroup(*[molecule("H2") for _ in range(4)], *[molecule("O2") for _ in range(3)]).arrange_in_grid(2, 4, buff=0.5).shift(LEFT * 3.6 + UP * 0.5)
    s.play(FadeIn(R, lag_ratio=0.1), Write(ce("2 H2 + O2 -> 2 H2O", 44).move_to(DOWN * 1.8)))
    L(s, r"4 molécules de $\ce{H2}$ et 3 de $\ce{O2}$ au départ.", 1.0)
    P = VGroup(*[molecule("H2O") for _ in range(4)]).arrange_in_grid(2, 2, buff=0.5).shift(RIGHT * 3.4 + UP * 0.5)
    h = [m for m in R[:4]]
    o = [m for m in R[4:6]]
    s.play(*[FadeOut(m, target_position=P.get_center()) for m in h + o], FadeIn(P, lag_ratio=0.2), Create(Arrow(LEFT * 1, RIGHT * 1, color=WHITE).shift(UP * 0.5)), run_time=2.5)
    s.play(Indicate(R[6], color=ROUGE), Write(lbl("reste : $\\ce{O2}$ en excès", 28, ROUGE).next_to(R[6], DOWN)))
    L(s, r"Tout le $\ce{H2}$ a été consommé : c'est le réactif limitant. Il reste du $\ce{O2}$.", 2.0)


def trois_transfo(s):
    P = VGroup(Particules("solide", w=2.2, h=1.7, r=0.08, seed=1), Particules("liquide", w=2.2, h=1.7, r=0.08, seed=2)).arrange(DOWN, buff=0.2).move_to(LEFT * 4.5 + DOWN * 0.2)
    s.play(FadeIn(P), Write(lbl("physique", 30, BLEU).next_to(P, UP)))
    C = VGroup(molecule("H2"), molecule("O2"), Arrow(UP * 0.4, DOWN * 0.4, color=WHITE), molecule("H2O")).arrange(DOWN, buff=0.3).move_to(DOWN * 0.2)
    s.play(FadeIn(C), Write(lbl("chimique", 30, VERT).next_to(C, UP).set_y(P.get_top()[1] + 0.35)))
    N1 = noyau(4, 5).move_to(RIGHT * 4.5 + UP * 0.6)
    s.play(FadeIn(N1), Write(lbl("nucléaire", 30, ROUGE).move_to(RIGHT * 4.5).set_y(P.get_top()[1] + 0.35)))
    s.play(N1[:5].animate.shift(LEFT * 0.7 + DOWN * 1.5), N1[5:].animate.shift(RIGHT * 0.7 + DOWN * 1.5), Flash(N1.get_center(), color=JAUNE), run_time=1.5)
    L(s, "Physique : les molécules restent les mêmes. Chimique : les atomes se réarrangent. Nucléaire : ce sont les noyaux qui changent.", 2.4)


# ============ Seconde : son, lumière, électricité ============
def decibels(s):
    lv = [(0, "seuil d'audition", VERT), (30, "chuchotement", VERT), (60, "conversation", VERT), (85, "danger si exposition longue", ORANGE), (100, "concert", ROUGE), (120, "seuil de douleur", ROUGE)]
    bar = Rectangle(width=0.5, height=5, stroke_width=0).set_fill(color=[VERT, ORANGE, ROUGE], opacity=0.8).shift(LEFT * 3 + DOWN * 0.2)
    s.play(FadeIn(bar))
    for d, t, c in lv:
        y = bar.get_bottom()[1] + 5 * d / 130
        m = VGroup(Line([-2.7, y, 0], [-2.3, y, 0], color=WHITE), mt(rf"{d}\ \mathrm{{dB}}", size=30).move_to([-1.5, y, 0]), lbl(t, 28, c).move_to([-0.6, y, 0], aligned_edge=LEFT))
        s.play(FadeIn(m), run_time=0.6)
    L(s, "Le niveau d'intensité sonore se mesure en décibels avec un sonomètre. Au-delà de 85 dB, l'oreille peut être abîmée.", 2.2)


def lentille(s, mode="foyer"):
    ax = Line(LEFT * 6.5, RIGHT * 6.5, color=GRIS, stroke_width=2).shift(DOWN * 0.3)
    O = ax.get_center()
    f = 1.8
    Lt = DoubleArrow(O + DOWN * 2.2, O + UP * 2.3, color=BLEU, buff=0, tip_length=0.25)
    Fp, F = Dot(O + RIGHT * f, color=JAUNE), Dot(O + LEFT * f, color=JAUNE)
    s.play(Create(ax), GrowFromCenter(Lt), FadeIn(F), FadeIn(Fp), Write(mt("F", size=34).next_to(F, DOWN)), Write(mt("F'", size=34).next_to(Fp, DOWN)), Write(mt("O", size=34).next_to(O, DL, buff=0.1)))
    if mode == "foyer":
        R = VGroup()
        for h in (1.5, 0.8, -0.8, -1.5):
            p = O + UP * h
            R.add(VGroup(Line(p + LEFT * 6, p, color=JAUNE), Line(p, p + (Fp.get_center() - p) * 2.2, color=JAUNE)))
        s.play(LaggedStart(*[Create(r) for r in R], lag_ratio=0.2), run_time=2.5)
        L(s, "Des rayons parallèles à l'axe optique convergent au foyer image F' : la distance OF' est la distance focale.", 2.0)
        return
    A = O + LEFT * 4.2
    B = A + UP * 1.2
    obj = Arrow(A, B, buff=0, color=VERT, stroke_width=6)
    s.play(GrowArrow(obj), Write(mt("AB", size=34, color=VERT).next_to(obj, LEFT)))
    xa = 1 / (1 / f - 1 / 4.2)
    Ap = O + RIGHT * xa
    Bp = Ap + DOWN * 1.2 * xa / 4.2
    r1 = VGroup(Line(B, np.array([O[0], B[1], 0]), color=JAUNE), Line(np.array([O[0], B[1], 0]), Bp + (Bp - np.array([O[0], B[1], 0])) * 0.2, color=JAUNE))
    r2 = Line(B, Bp + (Bp - B) * 0.15, color=ORANGE)
    s.play(Create(r1), run_time=1.5)
    L(s, "Le rayon parallèle à l'axe ressort en passant par F'.", 0.6)
    s.play(Create(r2), run_time=1.5)
    L(s, "Le rayon qui passe par le centre O n'est pas dévié.", 0.6)
    img = Arrow(Ap, Bp, buff=0, color=ROUGE, stroke_width=6)
    s.play(GrowArrow(img), Write(mt("A'B'", size=34, color=ROUGE).next_to(img, RIGHT)))
    if mode == "conj":
        s.play(Write(mt(r"\frac{1}{\overline{OA'}}-\frac{1}{\overline{OA}}=\frac{1}{f'}", size=40, color=JAUNE).to_corner(UR, buff=1.0).shift(DOWN * 0.3)))
        L(s, "Les rayons se croisent en B' : l'image est réelle et renversée. La relation de conjugaison donne sa position.", 2.0)
    elif mode == "gamma":
        s.play(Write(mt(r"\gamma=\frac{\overline{A'B'}}{\overline{AB}}=\frac{\overline{OA'}}{\overline{OA}}", size=40, color=JAUNE).to_corner(UR, buff=1.0).shift(DOWN * 0.3)))
        L(s, "Ici l'image est renversée : le grandissement est négatif. Sa valeur absolue compare les tailles.", 2.0)
    elif mode == "photo":
        cap = Rectangle(width=0.25, height=2.4, color=TURQ, fill_color=TURQ, fill_opacity=0.3).move_to(np.array([Ap[0], O[1] - 0.3, 0]))
        s.play(FadeIn(cap), Write(lbl("capteur", 28, TURQ).next_to(cap, UP)), Write(lbl("objectif", 28, BLEU).next_to(Lt, UP)))
        L(s, "Dans un appareil photo, l'objectif joue le rôle de la lentille : on règle sa distance au capteur pour que l'image soit nette.", 2.2)
    else:
        L(s, "Les deux rayons se croisent en B' : on obtient l'image A'B', réelle et renversée.", 2.0)


def noeuds(s):
    N = Dot(ORIGIN + UP * 0.2, radius=0.12, color=WHITE)
    a = Line(LEFT * 5 + UP * 0.2, N.get_center(), color=WHITE)
    b = VMobject(color=WHITE).set_points_as_corners([N.get_center(), RIGHT * 2 + UP * 1.6, RIGHT * 5.5 + UP * 1.6])
    c = VMobject(color=WHITE).set_points_as_corners([N.get_center(), RIGHT * 2 + DOWN * 1.2, RIGHT * 5.5 + DOWN * 1.2])
    s.play(Create(a), Create(b), Create(c), FadeIn(N))
    ch1 = VMobject().set_points_as_corners([a.get_start(), N.get_center(), RIGHT * 2 + UP * 1.6, RIGHT * 5.5 + UP * 1.6])
    ch2 = VMobject().set_points_as_corners([a.get_start(), N.get_center(), RIGHT * 2 + DOWN * 1.2, RIGHT * 5.5 + DOWN * 1.2])
    d1, t1 = courant(s, ch1, n=8, run=0.01)
    d2, t2 = courant(s, ch2, n=4, run=0.01, color=ORANGE)
    s.play(Write(mt(r"I=0{,}30\ \mathrm{A}", size=36).next_to(a, UP)), Write(mt(r"I_1=0{,}20\ \mathrm{A}", size=36, color=JAUNE).move_to(RIGHT * 4 + UP * 2.1)), Write(mt(r"I_2=0{,}10\ \mathrm{A}", size=36, color=ORANGE).move_to(RIGHT * 4 + DOWN * 1.7)),
           t1.animate.set_value(2), t2.animate.set_value(2), run_time=3, rate_func=linear)
    s.play(Write(mt(r"I=I_1+I_2", size=48, color=TURQ).move_to(LEFT * 2.5 + DOWN * 1.6)), t1.animate.set_value(3), t2.animate.set_value(3), run_time=2, rate_func=linear)
    L(s, "Loi des nœuds : l'intensité qui arrive à un nœud est égale à la somme des intensités qui en repartent. Le courant ne se perd pas.", 2.2)
    for d in list(d1) + list(d2):
        d.clear_updaters()


def mailles(s):
    A, B, C, D = _rect_circuit(6.4, 3.4, UP * 0.2)
    pile = pile_sym().move_to((A + B) / 2)
    L1, L2 = lampe_sym(True).move_to(B + RIGHT * 2.1), lampe_sym(True).move_to(B + RIGHT * 4.3)
    fils = VGroup(Line(A, [A[0], pile.get_bottom()[1], 0]), Line([A[0], pile.get_top()[1], 0], B), Line(B, L1.get_left()), Line(L1.get_right(), L2.get_left()), Line(L2.get_right(), C), Line(C, D), Line(D, A)).set_stroke(WHITE, 3)
    s.play(Create(fils), FadeIn(pile), FadeIn(L1), FadeIn(L2))
    def ufl(m, lab, c, side):
        a = m.get_left() + side * 0.6
        b = m.get_right() + side * 0.6
        return VGroup(Arrow(b, a, buff=0, color=c, stroke_width=4, max_tip_length_to_length_ratio=0.2), mt(lab, size=32, color=c).next_to((a + b) / 2, side, buff=0.1))
    u1, u2 = ufl(L1, r"U_1=2{,}5\ \mathrm{V}", JAUNE, UP), ufl(L2, r"U_2=2{,}0\ \mathrm{V}", ORANGE, UP)
    ug = VGroup(Arrow(pile.get_bottom() + LEFT * 0.7, pile.get_top() + LEFT * 0.7, buff=0, color=TURQ, stroke_width=4), mt(r"U_G=4{,}5\ \mathrm{V}", size=32, color=TURQ).next_to(pile, LEFT, buff=0.9))
    s.play(FadeIn(ug), FadeIn(u1), FadeIn(u2))
    s.play(Write(mt(r"U_G=U_1+U_2", size=48, color=TURQ).move_to(DOWN * 2.2)))
    L(s, "Loi des mailles : dans une boucle, la tension du générateur se partage entre les dipôles en série.", 2.0)


def ctn(s):
    ax, lx, ly = s.axes([0, 60, 10], [0, 12, 2], xl=6.5, yl=3.8, xlab=r"\theta\ (^\circ\mathrm{C})", ylab=r"R\ (\mathrm{k}\Omega)", pos=LEFT * 1.5)
    s.play(Create(ax), Write(lx), Write(ly))
    c = ax.plot(lambda t: 10 * np.exp(-0.035 * t), x_range=[0, 60], color=JAUNE, stroke_width=5)
    s.play(Create(c), run_time=1.5)
    s.play(Write(lbl("thermistance (CTN)", 30, JAUNE).move_to(RIGHT * 4.2 + UP * 1.4)))
    L(s, "Capteur : sa résistance dépend d'une grandeur physique. Ici, plus il fait chaud, plus R diminue : on en fait un thermomètre.", 2.2)


def inertie(s):
    sol = Line(LEFT * 6.5, RIGHT * 6.5, color=BLEU).shift(DOWN * 1.2)
    s.play(Create(sol), Write(lbl("glace (frottements négligeables)", 28, BLEU).next_to(sol, DOWN).to_edge(LEFT, buff=0.6)))
    xs = [-5.5 + 1.25 * i for i in range(9)]
    pts = VGroup()
    for x in xs:
        p = Circle(radius=0.25, color=WHITE, fill_color=GRIS, fill_opacity=0.7).move_to([x, -0.95, 0])
        pts.add(p)
    s.play(LaggedStart(*[FadeIn(p) for p in pts], lag_ratio=0.25), run_time=2.5)
    c = pts[4].get_center()
    P = Arrow(c, c + DOWN * 1.2, buff=0, color=JAUNE, stroke_width=6)
    R = Arrow(c, c + UP * 1.2, buff=0, color=TURQ, stroke_width=6)
    s.play(GrowArrow(P), GrowArrow(R), Write(mt(r"\vec P", size=36, color=JAUNE).next_to(P, RIGHT, buff=0.1)), Write(mt(r"\vec R", size=36, color=TURQ).next_to(R, RIGHT, buff=0.1)))
    L(s, "Le poids et la réaction du support se compensent : le palet garde un mouvement rectiligne uniforme.", 2.0)


# ============ Première : chimie ============
def qte_matiere(s):
    C = [("solide", r"n=\frac{m}{M}", ORANGE), ("liquide", r"n=\frac{\rho\, V}{M}", BLEU), ("gaz", r"n=\frac{V}{V_m}", JAUNE)]
    G = VGroup()
    icons = [Square(side_length=1.0, color=ORANGE, fill_color=ORANGE, fill_opacity=0.5), becher(1.2, 1.3, lvl=0.6), Particules("gaz", w=1.6, h=1.3, n=6, r=0.07)]
    for (n, f, c), ic in zip(C, icons):
        G.add(VGroup(ic, lbl(n, 30, c), mt(f, size=42, color=c)).arrange(DOWN, buff=0.35))
    G.arrange(RIGHT, buff=1.6).shift(DOWN * 0.1)
    for g in G:
        s.play(FadeIn(g[0]), Write(g[1]), run_time=0.7)
        s.play(Write(g[2]), run_time=0.8)
    L(s, "Selon l'état de l'espèce, on part d'une masse, d'un volume de liquide ou d'un volume de gaz pour obtenir la quantité de matière.", 2.2)


def titrage(s):
    bur = VGroup(Rectangle(width=0.35, height=3.4, color=WHITE, stroke_width=3), Line(DOWN * 1.7, DOWN * 2.1, color=WHITE, stroke_width=3)).move_to(UP * 1.0 + LEFT * 2)
    liqb = Rectangle(width=0.3, height=3.0, stroke_width=0, fill_color=VIOLET, fill_opacity=0.6).move_to(bur[0]).shift(DOWN * 0.15)
    E = becher(1.8, 1.5, lvl=0.5, liq="#DDDDDD", op=0.25).move_to(LEFT * 2 + DOWN * 2.0)
    s.play(FadeIn(bur), FadeIn(liqb), FadeIn(E), Write(lbl("solution titrante", 28, VIOLET).next_to(bur, RIGHT)), Write(lbl("solution à titrer", 28).next_to(E, RIGHT)))
    vol = DecimalNumber(0, num_decimal_places=0, font_size=40, color=TURQ, unit=r"\ \mathrm{mL}").move_to(RIGHT * 3.5 + UP * 1.6)
    s.play(FadeIn(vol))
    for k in range(5):
        g = Dot(bur[1].get_bottom(), radius=0.06, color=VIOLET)
        s.play(g.animate.move_to(E[1].get_top()), liqb.animate.stretch_to_fit_height(liqb.height - 0.25, about_edge=DOWN).shift(DOWN * 0.0), ChangeDecimalToValue(vol, 2 * (k + 1)), run_time=0.5)
        s.play(Flash(g, color=VIOLET, line_length=0.15), FadeOut(g), run_time=0.3)
    L(s, "Avant l'équivalence, l'espèce titrante est consommée dès qu'elle tombe : la couleur disparaît.", 0.8)
    g = Dot(bur[1].get_bottom(), radius=0.06, color=VIOLET)
    s.play(g.animate.move_to(E[1].get_top()), ChangeDecimalToValue(vol, 11), run_time=0.5)
    s.play(FadeOut(g), E[1].animate.set_fill(VIOLET, 0.35))
    s.play(Write(lbl("équivalence : la couleur persiste", 30, VIOLET).move_to(RIGHT * 3.3 + UP * 0.5)), Write(mt(r"V_E=11\ \mathrm{mL}", size=40, color=JAUNE).move_to(RIGHT * 3.3 + DOWN * 0.5)))
    L(s, "À l'équivalence, les réactifs ont été introduits dans les proportions stœchiométriques.", 2.0)


def redox_transfert(s):
    zn = Rectangle(width=0.6, height=2.2, color=GRIS, fill_color=GRIS, fill_opacity=0.8).shift(LEFT * 1.5 + UP * 0.2)
    b = becher(5, 3, lvl=0.65, liq=BLEU, op=0.3).shift(DOWN * 0.4)
    ions = VGroup(*[mt(r"\mathrm{Cu^{2+}}", size=26, color=BLEU).move_to([x, y, 0]) for x, y in [(0.5, -0.4), (1.5, -1.2), (-0.3, -1.4), (1.8, 0.1), (0.8, -1.7)]])
    s.play(FadeIn(b), FadeIn(zn), FadeIn(ions), Write(lbl("zinc", 28).next_to(zn, UP)))
    e1, e2 = Dot(zn.get_right() + DOWN * 0.3, color=JAUNE), Dot(zn.get_right() + DOWN * 0.6, color=JAUNE)
    s.play(FadeIn(e1), FadeIn(e2))
    s.play(e1.animate.move_to(ions[0].get_left()), e2.animate.move_to(ions[0].get_left() + DOWN * 0.15), run_time=1.5)
    cu = Dot(ions[0].get_center(), radius=0.15, color=ORANGE)
    s.play(FadeOut(e1), FadeOut(e2), ReplacementTransform(ions[0], cu))
    s.play(cu.animate.next_to(zn, RIGHT, buff=0.02).shift(DOWN * 0.5))
    s.play(Write(ce("Zn -> Zn^{2+} + 2 e^-", 36).move_to(LEFT * 4.3 + UP * 1.8)), Write(ce("Cu^{2+} + 2 e^- -> Cu", 36).move_to(RIGHT * 4.0 + UP * 1.8)))
    L(s, "Le zinc (réducteur) cède deux électrons aux ions cuivre (oxydant) : c'est une oxydoréduction. La charge totale se conserve.", 2.4)


def couleur_objet(s):
    S = soleil(0.35).move_to(LEFT * 5.5 + UP * 1.5)
    tomate = Circle(radius=0.8, color=ROUGE, fill_color=ROUGE, fill_opacity=0.8).move_to(DOWN * 0.4)
    s.play(FadeIn(S), FadeIn(tomate))
    cols = [ROUGE, VERT, BLEU]
    inc = VGroup(*[Arrow(S.get_center() + DOWN * 0.15 * k, tomate.get_left() + UP * (0.3 - 0.3 * k), buff=0.45, color=c, stroke_width=4) for k, c in enumerate(cols)])
    s.play(LaggedStart(*[GrowArrow(a) for a in inc], lag_ratio=0.2), Write(lbl("lumière blanche", 28).next_to(S, DOWN)))
    s.play(inc[1].animate.set_opacity(0.15), inc[2].animate.set_opacity(0.15))
    d = Arrow(tomate.get_top(), tomate.get_top() + UR * 1.8, buff=0.05, color=ROUGE, stroke_width=5)
    e = oeil().scale(1.3).next_to(d.get_end(), UR, buff=0.1)
    s.play(GrowArrow(d), FadeIn(e))
    L(s, "La tomate absorbe le vert et le bleu, et diffuse le rouge : elle nous paraît rouge.", 1.4)
    s.play(FadeOut(inc[0]), FadeOut(d), inc[2].animate.set_opacity(0), inc[1].animate.set_opacity(1), tomate.animate.set_fill(BLACK, 1).set_stroke(GRIS))
    L(s, "Éclairée en lumière verte, elle absorbe tout : elle paraît noire.", 1.8)


def spectre_em(s):
    noms = [("radio", GRIS), ("micro-ondes", GRIS), ("IR", ROUGE), ("visible", JAUNE), ("UV", VIOLET), ("X", BLEU), ("gamma", BLEU)]
    B = VGroup(*[Rectangle(width=1.7, height=0.8, color=c, stroke_width=2, fill_color=c, fill_opacity=0.15) for _, c in noms]).arrange(RIGHT, buff=0).shift(UP * 0.4)
    T = VGroup(*[lbl(n, 26, c).move_to(b) for (n, c), b in zip(noms, B)])
    s.play(LaggedStart(*[FadeIn(b) for b in B], lag_ratio=0.1), Write(T))
    vis = VGroup(*[Rectangle(width=1.7 / 7, height=0.8, stroke_width=0, fill_color=c, fill_opacity=0.9) for c in ["#8E24AA", "#3949AB", "#039BE5", "#43A047", "#FDD835", "#FB8C00", "#E53935"][::-1]]).arrange(RIGHT, buff=0).move_to(B[3])
    s.play(FadeIn(vis), T[3].animate.set_color(BLACK))
    a = Arrow(B.get_left() + DOWN * 1.0, B.get_right() + DOWN * 1.0, buff=0, color=WHITE)
    s.play(GrowArrow(a), Write(lbl("longueur d'onde plus courte, énergie plus grande", 28).next_to(a, DOWN)))
    s.play(Write(mt(r"400\ \mathrm{nm}<\lambda_{\text{visible}}<800\ \mathrm{nm}", size=36, color=JAUNE).next_to(B, UP, buff=0.5)))
    L(s, "La lumière visible n'est qu'une petite partie des ondes électromagnétiques, qui se propagent toutes à c dans le vide.", 2.2)


def photon(s):
    def paquet(lam, col, y):
        ax = np.linspace(-1.5, 1.5, 200)
        pts = [[x, y + 0.5 * np.exp(-x * x * 1.5) * np.sin(2 * PI * x / lam), 0] for x in ax]
        return VMobject(color=col, stroke_width=4).set_points_smoothly(pts)
    R, Bl = paquet(0.7, ROUGE, 1.2).shift(LEFT * 4.5), paquet(0.4, BLEU, -0.8).shift(LEFT * 4.5)
    s.play(Create(R), Create(Bl))
    s.play(R.animate.shift(RIGHT * 4), Bl.animate.shift(RIGHT * 4), run_time=2, rate_func=linear)
    s.play(Write(mt(r"E=h\nu=\frac{hc}{\lambda}", size=48, color=JAUNE).move_to(RIGHT * 4.2 + UP * 0.2)))
    s.play(Write(lbl("rouge : $\\lambda$ grande, E faible", 28, ROUGE).next_to(R, DOWN, buff=0.1)), Write(lbl("bleu : $\\lambda$ petite, E grande", 28, BLEU).next_to(Bl, DOWN, buff=0.1)))
    L(s, "La lumière est aussi faite de photons. Chaque photon transporte une énergie d'autant plus grande que sa longueur d'onde est petite.", 2.2)


def tetraedre(s):
    C = atome("C").scale(1.4).shift(LEFT * 2)
    dirs = [UP * 1.7, LEFT * 1.5 + DOWN * 0.9, RIGHT * 0.5 + DOWN * 1.6, RIGHT * 1.6 + DOWN * 0.15]
    H = VGroup(*[atome("H").scale(1.4).move_to(C.get_center() + d) for d in dirs])
    H[3].set_opacity(0.55)
    li = VGroup(*[Line(C.get_center(), h.get_center(), color=WHITE, stroke_width=4) for h in H[:3]], DashedLine(C.get_center(), H[3].get_center(), color=WHITE))
    s.play(Create(li), FadeIn(H[3]), FadeIn(C), FadeIn(H[:3], lag_ratio=0.2))
    s.play(Rotate(VGroup(li, C, H), angle=PI / 6, about_point=C.get_center()), run_time=1.5)
    a = Angle(Line(C.get_center(), H[1].get_center()), Line(C.get_center(), H[2].get_center()), radius=0.5, color=JAUNE)
    s.play(Write(mt(r"109{,}5^\circ", size=42, color=JAUNE).move_to(RIGHT * 2.5 + UP * 1.0)))
    s.play(Write(lbl("géométrie tétraédrique", 32, TURQ).move_to(RIGHT * 2.5)))
    L(s, "Les quatre doublets liants s'écartent au maximum : les atomes d'hydrogène forment un tétraèdre autour du carbone.", 2.2)


def geometries(s):
    def mol2d(centre, autres, angles, dl=0.9):
        c = atome(centre)
        g = VGroup()
        for e, a in zip(autres, angles):
            p = dl * np.array([np.cos(a), np.sin(a), 0])
            g.add(Line(ORIGIN, p, color=WHITE, stroke_width=3), atome(e).move_to(p))
        return VGroup(g, c)
    M = [(mol2d("C", "OO", [PI, 0], 0.85), "linéaire", r"\ce{CO2}"), (mol2d("O", "HH", [PI + 0.66, -0.66]), "coudée", r"\ce{H2O}"),
         (mol2d("N", "HHH", [-PI / 2, PI + 0.6, -0.6]), "pyramidale", r"\ce{NH3}"), (mol2d("C", "HHHH", [PI / 2, PI + 0.4, -0.4, -PI / 2 + 0.2]), "tétraédrique", r"\ce{CH4}")]
    G = VGroup(*[VGroup(m, lbl(n, 28, TURQ), mt(f, size=34)).arrange(DOWN, buff=0.35) for m, n, f in M]).arrange(RIGHT, buff=1.0).shift(UP * 0.2)
    for g in G:
        s.play(FadeIn(g[0], scale=0.6), Write(g[1]), Write(g[2]), run_time=1.0)
    L(s, "Les doublets d'électrons (liants ou non) autour de l'atome central se repoussent : c'est ce qui fixe la forme de la molécule.", 2.2)


def squelette(pts, color=WHITE):
    return VMobject(color=color, stroke_width=5).set_points_as_corners([np.array([x, y, 0]) for x, y in pts])


def isomeres(s):
    A = squelette([(-1.5, -0.25), (-0.5, 0.25), (0.5, -0.25), (1.5, 0.25)]).shift(LEFT * 3.3 + UP * 0.3)
    B = VGroup(squelette([(-1, -0.25), (0, 0.25), (1, -0.25)]), Line([0, 0.25, 0], [0, 1.2, 0], color=WHITE, stroke_width=5)).shift(RIGHT * 3.3)
    s.play(Create(A), Write(lbl("butane", 30, TURQ).next_to(A, DOWN, buff=0.5)))
    s.play(Create(B), Write(lbl("méthylpropane", 30, ORANGE).next_to(B, DOWN, buff=0.5)))
    s.play(Write(ce("C4H10", 48).move_to(DOWN * 2.0)))
    L(s, "Même formule brute, mais des enchaînements d'atomes différents : ce sont des isomères, aux propriétés différentes.", 2.2)


def groupes(s):
    G = [("alcool", r"\ce{-OH}", ROUGE), ("aldéhyde / cétone", r"\ce{C=O}", ORANGE), ("acide carboxylique", r"\ce{-COOH}", VIOLET), ("ester", r"\ce{-COO-}", VERT)]
    for k, (n, f, c) in enumerate(G):
        b = etiq_box(n, c, w=4.0, size=30).move_to([-2.5, 1.8 - 1.1 * k, 0])
        m = mt(f, size=44, color=c).move_to([2.5, 1.8 - 1.1 * k, 0])
        s.play(FadeIn(b, shift=RIGHT * 0.3), Write(m), run_time=0.8)
    L(s, "Le groupe caractéristique détermine la famille de la molécule et le suffixe de son nom : -ol, -al, -one, acide …-oïque.", 2.2)


def spectre_ir(s):
    ax = Axes(x_range=[0, 3600, 500], y_range=[0, 100, 25], x_length=9.5, y_length=3.6, axis_config={"color": GRIS, "include_ticks": False}).shift(DOWN * 0.2)
    lab = VGroup(mt(r"4000", size=26).next_to(ax.c2p(0, 0), DOWN), mt(r"\sigma\ (\mathrm{cm^{-1}})", size=28).next_to(ax.c2p(3600, 0), DOWN), mt(r"T\,(\%)", size=30).next_to(ax.y_axis, UP))
    def T(u):
        sig = 4000 - u
        return 92 - 70 * np.exp(-((sig - 3350) / 160) ** 2) - 60 * np.exp(-((sig - 1715) / 25) ** 2) - 35 * np.exp(-((sig - 2950) / 40) ** 2)
    c = ax.plot(T, x_range=[0, 3500, 5], color=JAUNE, stroke_width=3)
    s.play(Create(ax), Write(lab))
    s.play(Create(c), run_time=2.5)
    for sig, t, col in [(3350, "O–H (large)", ROUGE), (1715, "C=O (fine, intense)", ORANGE)]:
        p = ax.c2p(4000 - sig, 15)
        s.play(Write(lbl(t, 28, col).move_to(p + DOWN * 0.0 + UP * 0.0).shift(DOWN * 0.3)), Flash(ax.c2p(4000 - sig, T(4000 - sig)), color=col))
    L(s, "Chaque type de liaison absorbe à un nombre d'onde caractéristique : les bandes du spectre trahissent les groupes présents.", 2.2)


def retard(s):
    l = Line(LEFT * 6, RIGHT * 6, color=GRIS).shift(DOWN * 0.2)
    M, N = Dot(LEFT * 2.5 + DOWN * 0.2, color=TURQ), Dot(RIGHT * 2.5 + DOWN * 0.2, color=ORANGE)
    s.play(Create(l), FadeIn(M), FadeIn(N), Write(mt("M", size=36, color=TURQ).next_to(M, DOWN)), Write(mt("N", size=36, color=ORANGE).next_to(N, DOWN)))
    x0 = ValueTracker(-6)
    corde = always_redraw(lambda: FunctionGraph(lambda x: -0.2 + 0.9 * np.exp(-((x - x0.get_value()) / 0.5) ** 2), x_range=[-6, 6], color=JAUNE, stroke_width=4))
    s.add(corde)
    hor = DecimalNumber(0, num_decimal_places=0, font_size=36, color=TURQ, unit=r"\ \mathrm{s}").move_to(UP * 2.2)
    s.play(FadeIn(hor))
    s.play(x0.animate.set_value(-2.5), ChangeDecimalToValue(hor, 0), run_time=1.5, rate_func=linear)
    s.play(Flash(M, color=TURQ))
    s.play(x0.animate.set_value(2.5), ChangeDecimalToValue(hor, 2), run_time=2.5, rate_func=linear)
    s.play(Flash(N, color=ORANGE))
    s.play(x0.animate.set_value(7), run_time=1.5, rate_func=linear)
    corde.clear_updaters()
    s.play(Write(mt(r"\tau=\frac{MN}{v}", size=48, color=JAUNE).move_to(DOWN * 1.8)))
    L(s, r"Le point N reproduit le mouvement de M avec un retard $\tau$ : le temps que la perturbation met pour aller de M à N.", 2.2)


def delta_v(s):
    pts = [np.array([-5 + 1.3 * i, -0.8 + 1.6 * i - 0.4 * i * i, 0]) for i in range(5)]
    D = VGroup(*[Dot(p, color=WHITE) for p in pts])
    s.play(LaggedStart(*[FadeIn(d) for d in D], lag_ratio=0.2))
    v2 = Arrow(pts[2], pts[2] + (pts[3] - pts[1]) * 0.6, buff=0, color=BLEU, stroke_width=5)
    v3 = Arrow(pts[3], pts[3] + (pts[4] - pts[2]) * 0.6, buff=0, color=BLEU, stroke_width=5)
    s.play(GrowArrow(v2), GrowArrow(v3), Write(mt(r"\vec v_2", size=34, color=BLEU).next_to(v2.get_end(), UP)), Write(mt(r"\vec v_3", size=34, color=BLEU).next_to(v3.get_end(), UP)))
    o = RIGHT * 3.5 + UP * 1.0
    a = Arrow(o, o + v2.get_vector(), buff=0, color=BLEU, stroke_width=5)
    b = Arrow(o, o + v3.get_vector(), buff=0, color=BLEU, stroke_width=5)
    d = Arrow(a.get_end(), b.get_end(), buff=0, color=JAUNE, stroke_width=6)
    s.play(TransformFromCopy(v2, a), TransformFromCopy(v3, b))
    s.play(GrowArrow(d), Write(mt(r"\Delta\vec v", size=38, color=JAUNE).next_to(d, RIGHT)))
    f = Arrow(pts[3], pts[3] + d.get_vector() * 1.2, buff=0, color=ROUGE, stroke_width=6)
    s.play(GrowArrow(f), Write(mt(r"\sum\vec F", size=36, color=ROUGE).next_to(f, DOWN)))
    L(s, "La variation du vecteur vitesse a la même direction et le même sens que la somme des forces appliquées.", 2.2)


def travail(s):
    sol = Line(LEFT * 6, RIGHT * 6, color=GRIS).shift(DOWN * 1.2)
    A, B = LEFT * 4 + DOWN * 0.7, RIGHT * 2 + DOWN * 0.7
    cai = Square(side_length=0.9, color=ORANGE, fill_color=ORANGE, fill_opacity=0.4).move_to(A + UP * 0.0)
    s.play(Create(sol), FadeIn(cai), Write(mt("A", size=34).next_to(sol.point_from_proportion(1 / 6), DOWN)), Write(mt("B", size=34).next_to(sol.point_from_proportion(4 / 6), DOWN)))
    F = always_redraw(lambda: Arrow(cai.get_center(), cai.get_center() + 2.2 * np.array([np.cos(0.6), np.sin(0.6), 0]), buff=0, color=JAUNE, stroke_width=6))
    s.add(F)
    s.play(cai.animate.move_to(B), run_time=2.5)
    F.clear_updaters()
    s.play(Write(mt(r"\vec F", size=36, color=JAUNE).next_to(F.get_end(), UP, buff=0.15)))
    ang = Angle(Line(cai.get_center(), cai.get_center() + RIGHT), Line(cai.get_center(), F.get_end()), radius=0.7, color=TURQ)
    s.play(Create(ang), Write(mt(r"\alpha", size=34, color=TURQ).next_to(ang, RIGHT, buff=0.1)))
    s.play(Write(mt(r"W_{AB}(\vec F)=\vec F\cdot\overrightarrow{AB}=F\times AB\times\cos\alpha", size=40, color=JAUNE).move_to(UP * 2.0)))
    L(s, "Le travail mesure l'énergie transférée par la force au cours du déplacement. Seule la composante le long du déplacement travaille.", 2.2)


def barres(s, items, unite, leg, mx=None):
    mx = mx or max(v for _, v, _ in items)
    for k, (n, v, c) in enumerate(items):
        y = 1.6 - 1.0 * k
        r = Rectangle(width=max(7.5 * v / mx, 0.1), height=0.55, stroke_width=0, fill_color=c, fill_opacity=0.8).move_to([-2.6, y, 0], aligned_edge=LEFT)
        s.play(Write(lbl(n, 28).move_to([-4.3, y, 0])), GrowFromEdge(r, LEFT), Write(mt(rf"{str(v).replace('.', '{,}')}\ \mathrm{{{unite}}}", size=30).next_to(r, RIGHT)), run_time=0.8)
    L(s, leg, 2.0)


def solide_ionique(s):
    G = VGroup()
    for i in range(6):
        for j in range(4):
            na = (i + j) % 2 == 0
            G.add(Circle(radius=0.22 if na else 0.34, color=VIOLET if na else VERT, fill_color=VIOLET if na else VERT, fill_opacity=0.8).move_to([-3.2 + 0.72 * i, -1.2 + 0.72 * j, 0]))
    s.play(FadeIn(G, lag_ratio=0.03), run_time=1.5)
    s.play(Write(mt(r"\mathrm{Na^+}", size=36, color=VIOLET).move_to(RIGHT * 2.5 + UP * 1.2)), Write(mt(r"\mathrm{Cl^-}", size=36, color=VERT).move_to(RIGHT * 2.5 + UP * 0.3)))
    L(s, "Dans un solide ionique, chaque ion est entouré d'ions de charge opposée : l'attraction électrique assure la cohésion.", 2.0)


def dissolution_ionique(s):
    cr = VGroup(*[Circle(radius=0.2 if (i + j) % 2 == 0 else 0.3, color=VIOLET if (i + j) % 2 == 0 else VERT, fill_color=VIOLET if (i + j) % 2 == 0 else VERT, fill_opacity=0.8).move_to([-4 + 0.6 * i, -1.5 + 0.6 * j, 0]) for i in range(3) for j in range(3)])
    s.play(FadeIn(cr))
    eaux = VGroup(*[molecule("H2O").scale(0.5).move_to([x, y, 0]) for x, y in [(0, 1), (1.5, 0.5), (2.5, -1), (0.8, -1.5), (3, 1.2), (-1.5, 1.3)]])
    s.play(FadeIn(eaux))
    ion = cr[8]
    s.play(ion.animate.move_to([1.5, -0.3, 0]), eaux[1].animate.move_to([1.5, 0.35, 0]).rotate(PI), eaux[2].animate.move_to([2.15, -0.5, 0]).rotate(PI / 2), eaux[3].animate.move_to([0.9, -0.7, 0]), run_time=2)
    L(s, "Les molécules d'eau, polaires, arrachent les ions du cristal et les entourent : les ions sont solvatés et dispersés.", 2.0)
    s.play(Write(ce("NaCl(s) -> Na+(aq) + Cl-(aq)", 40).move_to(UP * 2.1)))
    s.wait(1.2)


def ampoule(s):
    corps = Polygon([-1.2, 1.6, 0], [1.2, 1.6, 0], [0.15, -1.4, 0], [-0.15, -1.4, 0], color=WHITE, stroke_width=3)
    tige = Line([0, -1.4, 0], [0, -2.3, 0], color=WHITE, stroke_width=5)
    rob = Rectangle(width=0.5, height=0.15, color=ORANGE, fill_color=ORANGE, fill_opacity=0.8).move_to([0, -1.85, 0])
    org = Polygon([-1.2, 1.6, 0], [1.2, 1.6, 0], [0.8, 0.4, 0], [-0.8, 0.4, 0], stroke_width=0, fill_color=JAUNE, fill_opacity=0.25)
    aq = Polygon([-0.8, 0.4, 0], [0.8, 0.4, 0], [0.15, -1.4, 0], [-0.15, -1.4, 0], stroke_width=0, fill_color=ORANGE, fill_opacity=0.5)
    s.play(Create(corps), Create(tige), FadeIn(rob), FadeIn(aq))
    s.play(FadeIn(org), Write(lbl("solvant extracteur (cyclohexane)", 28, JAUNE).move_to(RIGHT * 4 + UP * 1.1)), Write(lbl("phase aqueuse", 28, ORANGE).move_to(RIGHT * 3.5 + DOWN * 0.6)))
    s.play(Wiggle(VGroup(corps, org, aq), n_wiggles=6, rotation_angle=0.08), run_time=1.5)
    s.play(org.animate.set_fill(ORANGE, 0.55), aq.animate.set_fill(EAU, 0.25), run_time=1.5)
    L(s, "Le solvant extracteur est non miscible à l'eau, et l'espèce y est plus soluble : elle passe dans la phase organique.", 2.2)


def reflux(s):
    bal = Circle(radius=0.8, color=WHITE, stroke_width=3).shift(DOWN * 1.2)
    liq = Circle(radius=0.75, stroke_width=0, fill_color=ORANGE, fill_opacity=0.35).move_to(bal).shift(DOWN * 0.1)
    chauf = Rectangle(width=2.0, height=0.4, color=ROUGE, fill_color=ROUGE, fill_opacity=0.5).next_to(bal, DOWN, buff=0.1)
    tube_ = Rectangle(width=0.35, height=3.0, color=WHITE, stroke_width=3).next_to(bal, UP, buff=-0.1)
    gaine = Rectangle(width=0.8, height=2.2, color=BLEU, stroke_width=2, fill_color=BLEU, fill_opacity=0.2).move_to(tube_).shift(UP * 0.2)
    s.play(Create(bal), FadeIn(liq), FadeIn(chauf), Create(tube_), FadeIn(gaine))
    s.play(Write(lbl("réfrigérant à eau", 28, BLEU).next_to(gaine, RIGHT)), Write(lbl("chauffe-ballon", 28, ROUGE).next_to(chauf, RIGHT)), Write(lbl("réactifs", 28, ORANGE).next_to(bal, LEFT)))
    vap = VGroup(*[Dot(bal.get_top() + DOWN * 0.3, radius=0.06, color=JAUNE) for _ in range(6)])
    for k in range(2):
        s.play(LaggedStart(*[d.animate(rate_func=linear).move_to(gaine.get_center() + UP * 0.3) for d in vap], lag_ratio=0.2), run_time=1.6)
        s.play(vap.animate.set_color(TURQ).move_to(bal.get_center()), run_time=1.0)
    L(s, "Chauffage à reflux : on accélère la réaction en chauffant, sans perdre de matière, car les vapeurs se condensent et retombent.", 2.2)


def ccm(s):
    pl = Rectangle(width=3.4, height=4.0, color=WHITE, stroke_width=2, fill_color=WHITE, fill_opacity=0.08).shift(DOWN * 0.2)
    dep = DashedLine(pl.get_corner(DL) + UP * 0.6, pl.get_corner(DR) + UP * 0.6, color=GRIS)
    s.play(FadeIn(pl), Create(dep))
    xs = [-1.1, 0, 1.1]
    noms = ["A", "P", "B"]
    S = VGroup(*[Dot([x, dep.get_y(), 0], radius=0.1, color=JAUNE) for x in xs])
    s.play(FadeIn(S), *[Write(mt(n, size=30).next_to([x, pl.get_bottom()[1], 0], DOWN)) for n, x in zip(noms, xs)])
    elu = Rectangle(width=3.38, height=0.01, stroke_width=0, fill_color=EAU, fill_opacity=0.25).align_to(pl, DOWN).set_x(0)
    hA, hB = 2.6, 1.2
    P1, P2 = S[1].copy(), S[1].copy()
    s.play(elu.animate.stretch_to_fit_height(3.6, about_edge=DOWN), S[0].animate.shift(UP * hA), S[2].animate.shift(UP * hB), P1.animate.shift(UP * hA), P2.animate.shift(UP * hB), FadeOut(S[1]), run_time=3)
    s.play(Write(lbl("le produit P contient A et B", 30, JAUNE).move_to(RIGHT * 4.3 + UP * 1.0)))
    L(s, "Chromatographie sur couche mince : chaque espèce migre à sa propre hauteur. Deux taches à la même hauteur : même espèce.", 2.2)


def champ(s):
    q = VGroup(Circle(radius=0.35, color=ROUGE, fill_color=ROUGE, fill_opacity=0.8), mt("+", size=48)).shift(LEFT * 3.2)
    s.play(FadeIn(q))
    V = VGroup()
    for r in (1.0, 1.7):
        for a in np.linspace(0, TAU, 10, endpoint=False):
            p = q.get_center() + r * np.array([np.cos(a), np.sin(a), 0])
            V.add(Arrow(p, p + (0.9 / r) * np.array([np.cos(a), np.sin(a), 0]), buff=0, color=JAUNE, stroke_width=3, max_tip_length_to_length_ratio=0.35))
    s.play(LaggedStart(*[GrowArrow(v) for v in V], lag_ratio=0.03), run_time=2)
    s.play(Write(lbl("champ créé par une charge", 28, JAUNE).next_to(q, DOWN, buff=2.1)))
    p1 = Line(UP * 1.8, DOWN * 1.8, color=ROUGE, stroke_width=8).shift(RIGHT * 2.0)
    p2 = Line(UP * 1.8, DOWN * 1.8, color=BLEU, stroke_width=8).shift(RIGHT * 5.0)
    U = VGroup(*[Arrow([2.2, y, 0], [4.8, y, 0], buff=0, color=JAUNE, stroke_width=3) for y in np.linspace(-1.4, 1.4, 5)])
    s.play(Create(p1), Create(p2), Write(mt("+", size=40, color=ROUGE).next_to(p1, UP)), Write(mt("-", size=40, color=BLEU).next_to(p2, UP)))
    s.play(LaggedStart(*[GrowArrow(u) for u in U], lag_ratio=0.1), Write(lbl("champ uniforme", 28, JAUNE).next_to(VGroup(p1, p2), DOWN)))
    L(s, "Entre deux plaques chargées, le champ électrique a la même valeur, la même direction et le même sens en tout point.", 2.2)


def electrons_fil(s):
    fil = Rectangle(width=11, height=1.0, color=GRIS, stroke_width=2, fill_color=GRIS, fill_opacity=0.1).shift(UP * 0.2)
    s.play(FadeIn(fil))
    rng = np.random.default_rng(3)
    E = VGroup(*[Dot([rng.uniform(-3.8, 5.3), rng.uniform(-0.2, 0.6), 0], radius=0.07, color=BLEU) for _ in range(24)])
    s.play(FadeIn(E))
    s.play(E.animate.shift(LEFT * 1.5), run_time=3, rate_func=linear)
    a1 = Arrow(LEFT * 2 + DOWN * 1.0, RIGHT * 2 + DOWN * 1.0, buff=0, color=JAUNE)
    a2 = Arrow(RIGHT * 2 + UP * 1.4, LEFT * 2 + UP * 1.4, buff=0, color=BLEU)
    s.play(GrowArrow(a1), Write(lbl("sens conventionnel du courant", 28, JAUNE).next_to(a1, DOWN)), GrowArrow(a2), Write(lbl("mouvement des électrons", 28, BLEU).next_to(a2, UP)))
    s.play(Write(mt(r"I=\frac{Q}{\Delta t}", size=44, color=JAUNE).move_to(RIGHT * 4.8 + UP * 2.2)))
    L(s, "Dans un métal, le courant est un déplacement d'électrons, dans le sens opposé au sens conventionnel du courant.", 2.2)


def aire(s):
    sq = Square(side_length=3.6, color=JAUNE).shift(LEFT * 2.5)
    s.play(Create(sq), Write(lbl(r"1 m$^2$", 34, JAUNE).next_to(sq, UP)))
    grid = VGroup(*[Line(sq.get_corner(DL) + RIGHT * 3.6 * k / 10, sq.get_corner(UL) + RIGHT * 3.6 * k / 10, stroke_width=1, color=GRIS) for k in range(1, 10)],
                  *[Line(sq.get_corner(DL) + UP * 3.6 * k / 10, sq.get_corner(DR) + UP * 3.6 * k / 10, stroke_width=1, color=GRIS) for k in range(1, 10)])
    s.play(Create(grid), Write(lbl(r"$10 \times 10 = 100$ dm$^2$", 30).move_to(RIGHT * 3 + UP * 1.0)))
    s.play(Write(mt(r"1\ \mathrm{m^2}=10^4\ \mathrm{cm^2}", size=42, color=JAUNE).move_to(RIGHT * 3 + DOWN * 0.3)))
    L(s, "Pour une aire, chaque changement d'unité multiplie par 100 : on convertit le côté, puis on élève au carré.", 2.0)


def pression_profondeur(s):
    b = becher(4.5, 4.2, lvl=0.85, op=0.3).shift(DOWN * 0.3)
    s.play(FadeIn(b))
    top = b[1].get_top()[1]
    for k, y in enumerate([top - 0.7, top - 1.7, top - 2.7]):
        c = np.array([0.0, y, 0])
        g = VGroup(*[Arrow(c + d * (0.3 + 0.15 * k), c, buff=0, color=JAUNE, stroke_width=4, max_tip_length_to_length_ratio=0.3) for d in (LEFT, RIGHT, UP, DOWN)])
        s.play(FadeIn(Dot(c, radius=0.06)), *[GrowArrow(a) for a in g], run_time=0.8)
    br = DoubleArrow([2.6, top, 0], [2.6, top - 2.7, 0], buff=0, color=TURQ)
    s.play(GrowFromCenter(br), Write(mt("h", size=36, color=TURQ).next_to(br, RIGHT)))
    s.play(Write(mt(r"P_B-P_A=\rho\, g\, (z_A-z_B)", size=40, color=JAUNE).move_to(UP * 2.4)))
    L(s, "Plus on descend dans le liquide, plus la pression augmente : environ +1 bar tous les 10 m dans l'eau.", 2.0)


def tableau_donnees(s):
    rows = [["espèce", r"$T_{\text{fus}}$ ($^\circ$C)", r"$T_{\text{éb}}$ ($^\circ$C)", "soluble dans l'eau"], ["eau", "0", "100", "–"], ["éthanol", "–114", "78", "oui"], ["cyclohexane", "6", "81", "non"]]
    T = VGroup(*[VGroup(*[etiq_box(c, GRIS if i else TURQ, w=2.9, size=26) for c in r]).arrange(RIGHT, buff=0.05) for i, r in enumerate(rows)]).arrange(DOWN, buff=0.05).shift(UP * 0.2)
    s.play(FadeIn(T[0]))
    s.play(LaggedStart(*[FadeIn(r) for r in T[1:]], lag_ratio=0.3))
    s.play(Create(SurroundingRectangle(T[3][3], color=JAUNE)), Create(SurroundingRectangle(T[0][3], color=JAUNE)))
    L(s, "On croise une ligne (l'espèce) et une colonne (la grandeur) : le cyclohexane n'est pas soluble dans l'eau.", 2.0)


# ============ filières ============
def isomerie_ZE(s):
    def alc(z, x):
        c1, c2 = np.array([x - 0.6, 0, 0]), np.array([x + 0.6, 0, 0])
        g = VGroup(Line(c1 + UP * 0.08, c2 + UP * 0.08, stroke_width=4), Line(c1 + DOWN * 0.08, c2 + DOWN * 0.08, stroke_width=4))
        sub = [(c1, UL, "CH_3"), (c1, DL, "H"), (c2, UR if z else DR, "CH_3"), (c2, DR if z else UR, "H")]
        for c, d, t in sub:
            e = c + d * 0.9
            g.add(Line(c, e, stroke_width=4), mt(r"\mathrm{" + t + "}", size=30, color=ORANGE if "CH" in t else WHITE).next_to(e, d, buff=0.05))
        return g
    Z, E = alc(True, -3.3), alc(False, 3.3)
    s.play(Create(Z), Write(lbl("(Z) : du même côté", 30, TURQ).next_to(Z, DOWN, buff=0.8)))
    s.play(Create(E), Write(lbl("(E) : de part et d'autre", 30, TURQ).next_to(E, DOWN, buff=0.8)))
    L(s, "La double liaison C=C empêche la rotation : les deux arrangements sont deux molécules différentes, des isomères Z et E.", 2.2)


def chiral(s):
    def mol(sg):
        c = atome("C").scale(1.2)
        subs = [("H", UP * 1.2), ("O", sg * LEFT * 1.1 + DOWN * 0.6), ("N", sg * RIGHT * 1.1 + DOWN * 0.6), ("Cl", DOWN * 1.3)]
        g = VGroup()
        for e, p in subs:
            g.add(Line(ORIGIN, p, color=WHITE, stroke_width=4), atome(e).scale(1.1).move_to(p))
        return VGroup(g, c)
    A, B = mol(1).shift(LEFT * 3), mol(-1).shift(RIGHT * 3)
    mir = DashedLine(UP * 2.3, DOWN * 2.3, color=BLEU)
    s.play(FadeIn(A), Create(mir), Write(lbl("miroir", 28, BLEU).next_to(mir, UP, buff=0.1)))
    s.play(TransformFromCopy(A, B), run_time=1.5)
    s.play(B.copy().animate.move_to(A).set_opacity(0.5), run_time=1.5)
    L(s, "La molécule et son image dans un miroir ne sont pas superposables, comme nos deux mains : ce sont des énantiomères.", 2.2)


def niveaux_energie(s, hess=False):
    ax = Arrow(LEFT * 6.5 + DOWN * 2.2, LEFT * 6.5 + UP * 2.4, buff=0, color=GRIS)
    s.play(GrowArrow(ax), Write(mt("E", size=36).next_to(ax, UP)))
    def niv(y, t, c, x=-1.5):
        return VGroup(Line([x - 1.4, y, 0], [x + 1.4, y, 0], color=c, stroke_width=5), lbl(t, 28, c).next_to([x + 1.4, y, 0], RIGHT))
    R = niv(0.0, "réactifs", BLEU)
    A = niv(2.0, "atomes séparés", GRIS)
    P = niv(-1.6, "produits", VERT)
    s.play(FadeIn(R))
    a1 = Arrow([-2.2, 0.05, 0], [-2.2, 1.95, 0], buff=0, color=ROUGE)
    s.play(FadeIn(A), GrowArrow(a1), Write(lbl("liaisons rompues : énergie reçue", 26, ROUGE).next_to(a1, LEFT)))
    a2 = Arrow([-0.8, 1.95, 0], [-0.8, -1.55, 0], buff=0, color=VERT)
    s.play(FadeIn(P), GrowArrow(a2), Write(lbl("liaisons formées : énergie libérée", 26, VERT).move_to([2.8, 0.6, 0])))
    d = Arrow([-1.5, 0.0, 0], [-1.5, -1.6, 0], buff=0, color=JAUNE, stroke_width=7)
    s.play(GrowArrow(d), Write(mt(r"\Delta_r H<0", size=40, color=JAUNE).move_to([2.6, -1.0, 0])))
    if hess:
        L(s, "Loi de Hess : l'énergie de réaction ne dépend pas du chemin suivi. On peut passer par des étapes intermédiaires connues.", 2.2)
    else:
        L(s, "Si on libère plus d'énergie en formant les liaisons qu'on n'en dépense pour les casser, la réaction est exothermique.", 2.2)


def q_ks(s):
    ax = Arrow(LEFT * 5.5, RIGHT * 5.5, buff=0, color=GRIS).shift(DOWN * 0.2)
    k = Line(UP * 0.4, DOWN * 0.8, color=JAUNE, stroke_width=5).shift(DOWN * 0.2)
    s.play(GrowArrow(ax), Create(k), Write(mt("K_s", size=40, color=JAUNE).next_to(k, UP)), Write(mt("Q", size=36).next_to(ax, RIGHT)))
    s.play(Write(lbl("$Q < K_s$ : pas de précipité", 30, VERT).move_to(LEFT * 3 + UP * 1.3)), Write(lbl("$Q > K_s$ : précipitation", 30, ROUGE).move_to(RIGHT * 3 + UP * 1.3)))
    t1 = tube(2.0, 0.7, lvl=0.6, liq=EAU).move_to(LEFT * 3 + DOWN * 1.9).scale(0.8)
    t2 = tube(2.0, 0.7, lvl=0.6, liq=EAU).move_to(RIGHT * 3 + DOWN * 1.9).scale(0.8)
    pr = grains(25, ((2.8, 3.2), (-2.6, -2.45)), color=WHITE, size=0.07, seed=5)
    s.play(FadeIn(t1), FadeIn(t2))
    s.play(FadeIn(pr, lag_ratio=0.1))
    L(s, "On calcule le quotient de réaction initial Q : s'il dépasse Ks, le solide se forme jusqu'à ce que Q redevienne égal à Ks.", 2.2)


def rmn(s):
    ax = Line(LEFT * 5.5, RIGHT * 5.5, color=GRIS).shift(DOWN * 1.6)
    s.play(Create(ax), Write(mt(r"\delta\ (\mathrm{ppm})", size=30).next_to(ax, DOWN).shift(RIGHT * 4.5)))
    def massif(x, n, h, c):
        coef = [1] if n == 1 else ([1, 2, 1] if n == 3 else [1, 3, 3, 1])
        g = VGroup(*[Line([x + 0.22 * (i - (len(coef) - 1) / 2), -1.6, 0], [x + 0.22 * (i - (len(coef) - 1) / 2), -1.6 + h * c_ / max(coef), 0], color=JAUNE, stroke_width=4) for i, c_ in enumerate(coef)])
        return g
    M = [(-3.5, 1, 1.0, "1 H, singulet", "OH"), (-0.5, 4, 2.0, "2 H, quadruplet", "CH2"), (3.0, 3, 3.0, "3 H, triplet", "CH3")]
    for x, n, h, t, gpe in M:
        m = massif(x, n, h, None)
        s.play(LaggedStart(*[Create(l) for l in m], lag_ratio=0.1), Write(lbl(t, 26, TURQ).move_to([x, 1.8 if h == 3.0 else -1.6 + h + 0.4, 0])))
    L(s, "Spectre RMN de l'éthanol : la hauteur des courbes d'intégration donne le nombre de protons, la multiplicité le nombre de voisins (n + 1).", 2.4)


def fleche_courbe(s):
    nu = VGroup(mt(r"\mathrm{HO^-}", size=48, color=ROUGE)).move_to(LEFT * 3.5)
    c = VGroup(mt(r"\mathrm{C}^{\delta+}", size=48, color=BLEU), mt(r"-", size=48), mt(r"\mathrm{Cl}^{\delta-}", size=48, color=VERT)).arrange(RIGHT, buff=0.15).move_to(RIGHT * 1.5)
    s.play(Write(nu), Write(c))
    s.play(Write(lbl("site donneur (doublet)", 28, ROUGE).next_to(nu, DOWN, buff=0.5)), Write(lbl("site accepteur", 28, BLEU).next_to(c[0], DOWN, buff=0.5)))
    a = CurvedArrow(nu.get_top() + UP * 0.1, c[0].get_top() + UP * 0.1, angle=-1.2, color=JAUNE, stroke_width=5)
    s.play(Create(a))
    b = CurvedArrow(c[1].get_top() + UP * 0.1, c[2].get_top() + UP * 0.2, angle=-1.5, color=JAUNE, stroke_width=5)
    s.play(Create(b))
    L(s, "Une flèche courbe part toujours d'un doublet d'électrons (site donneur) et pointe vers un site accepteur.", 2.2)


def rotation_couple(s):
    r = Circle(radius=1.8, color=GRIS, stroke_width=4).shift(LEFT * 2)
    ray = Line(r.get_center(), r.get_right(), color=WHITE)
    gr = VGroup(r, ray, Dot(r.get_center()))
    s.play(Create(gr))
    F = always_redraw(lambda: Arrow(ray.get_end(), ray.get_end() + 1.6 * np.array([-np.sin(ray.get_angle()), np.cos(ray.get_angle()), 0]), buff=0, color=JAUNE, stroke_width=6))
    s.add(F)
    s.play(Write(mt(r"\vec F", size=36, color=JAUNE).move_to(LEFT * 0.0 + UP * 1.2)), Write(mt("r", size=36).next_to(ray, DOWN, buff=0.1)))
    s.play(Rotate(VGroup(ray), angle=TAU, about_point=r.get_center()), run_time=3, rate_func=linear)
    F.clear_updaters()
    s.play(Write(mt(r"C=F\times r\ \ (\mathrm{N\cdot m})", size=40, color=JAUNE).move_to(RIGHT * 3.5 + UP * 1.0)), Write(mt(r"P=C\times\omega\ \ (\mathrm{W})", size=40, color=TURQ).move_to(RIGHT * 3.5 + DOWN * 0.2)))
    L(s, "Le couple mesure l'effet de rotation d'une force. La puissance mécanique est le couple multiplié par la vitesse angulaire (en rad/s).", 2.2)


def corrosion(s):
    b = becher(5, 3, lvl=0.6, liq=EAU, op=0.25).shift(DOWN * 0.5)
    fe = Rectangle(width=2.4, height=0.35, color=GRIS, fill_color=GRIS, fill_opacity=0.9).move_to(b[1]).shift(LEFT * 0.6)
    zn = Rectangle(width=0.6, height=0.6, color=BLANC_C, fill_color=BLANC_C, fill_opacity=0.9).next_to(fe, RIGHT, buff=0)
    s.play(FadeIn(b), FadeIn(fe), Write(lbl("acier", 28).next_to(fe, UP)))
    rouille = grains(30, ((-1.8, 0.6), (b[1].get_center()[1] - 0.2, b[1].get_center()[1] + 0.2)), color=MARRON, size=0.1, seed=7)
    s.play(FadeIn(rouille, lag_ratio=0.05), run_time=1.5)
    L(s, "Le fer s'oxyde au contact de l'eau et du dioxygène : il rouille.", 1.0)
    s.play(FadeOut(rouille), FadeIn(zn), Write(lbl("zinc", 28).next_to(zn, UP)))
    es = VGroup(*[Dot(zn.get_left() + UP * 0.1 * k, radius=0.06, color=JAUNE) for k in (-1, 0, 1)])
    s.play(es.animate.shift(LEFT * 1.8), run_time=1.5)
    s.play(zn.animate.scale(0.7), Write(lbl("anode sacrificielle", 28, JAUNE).next_to(b, RIGHT)))
    L(s, "Le zinc, plus réducteur, s'oxyde à la place du fer et lui cède ses électrons : l'acier est protégé.", 2.2)


def stades(s, texte, items):
    """Une suite d'étapes reliées par des flèches."""
    chaine(s, items, ["" for _ in items[1:]], leg=texte)


LVIS = {
    # Seconde
    "S201V2": changements, "S201V4": kofler, "S202V2": P(dissolution, sature=True), "S202V3": concentration, "S202V4": fiole_dissolution, "S202V5": dilution_protocole,
    "S203V2": vitesse_route, "S204V2": poids, "S204V4": inertie, "S205V2": molecules, "S205V4": echelle_atome, "S205V5": isotopes,
    "S206V1": tableau_donnees, "S206V2": P(atome_modele, True), "S206V3": config_elec, "S206V4": familles, "S206V5": octet,
    "S207V2": reaction, "S207V3": mole, "S207V4": reaction, "S207V5": limitant, "S207V6": trois_transfo,
    "S208V2": P(son_vibration, True), "S208V4": frequences, "S208V5": decibels, "S209V2": P(lampe_rayons, ombre=True), "S209V5": cascade(lentille, P(lentille, mode="image")),
    "S210V2": P(circuit, "derivation"), "S210V3": noeuds, "S210V4": mailles, "S210V5": cascade(ohm, ctn),
    # Première spé
    "P101V3": qte_matiere, "P101V4": concentration, "P102V2": reaction, "P102V4": limitant,
    "P103V2": redox_transfert, "P103V4": titrage, "P103V5": titrage, "P104V5": couleur_objet, "P105V3": spectre_em, "P105V4": photon,
    "P106V2": cascade(lampe_rayons, lentille), "P106V4": P(lentille, mode="conj"), "P106V5": P(lentille, mode="gamma"),
    "P107V1": tetraedre, "P107V2": octet, "P107V4": geometries, "P108V2": isomeres, "P108V4": groupes, "P108V5": spectre_ir,
    "P109V2": son_vibration, "P109V4": retard, "P110V2": relativite, "P110V4": delta_v, "P111V2": poids, "P111V3": energie_cin, "P111V4": travail,
    "P112V2": reaction, "P112V3": cascade(reaction, P(tests_tubes, [("#E0F7FA", "#CCCCCC", r"eau de chaux + $\ce{CO2}$", "se trouble")])),
    "P112V4": P(barres, [("bois", 15, MARRON), ("éthanol", 30, BLEU), ("charbon", 32, GRIS), ("essence", 45, ORANGE), ("méthane", 50, JAUNE)], "MJ/kg", "Le pouvoir calorifique est l'énergie libérée par la combustion d'un kilogramme de combustible."),
    "P112V5": P(barres, [("charbon", 1000, GRIS), ("gaz", 450, ORANGE), ("solaire", 40, JAUNE), ("éolien", 12, TURQ), ("nucléaire", 6, VIOLET)], "g/kWh", r"Émissions de $\ce{CO2}$ par kWh électrique produit (ordres de grandeur) : les combustions fossiles dominent."),
    "P113V1": tableau_donnees, "P113V3": solide_ionique, "P113V4": dissolution_ionique, "P113V5": ampoule,
    "P114V3": reflux, "P114V4": ccm, "P114V5": P(barres, [("quantité maximale", 0.050, GRIS), ("quantité obtenue", 0.038, VERT)], "mol", "Rendement = quantité obtenue / quantité maximale = 0,038 / 0,050 = 76 %."),
    "P115V2": gravitation, "P115V4": champ, "P116V2": ohm, "P116V3": electrons_fil,
    "P116V5": P(chaine, [("Générateur", ORANGE), ("Moteur", BLEU), ("Mouvement", JAUNE)], ["électrique", "mécanique"], perte=(1, "effet Joule"), leg="Une partie de l'énergie électrique est dissipée par effet Joule : le rendement est inférieur à 1."),
    "P117V1": aire, "P117V2": masse_volumique, "P117V5": pression_profondeur,
    # Terminale STL, Première STL
    "TLP01V1": isomerie_ZE, "TLP01V2": chiral, "TLP08V1": niveaux_energie, "TLP08V2": P(niveaux_energie, True), "TLS02V1": P(dissolution, sature=True), "TLS02V2": q_ks,
    "TLS03V1": rmn, "TLS04V1": fleche_courbe, "PLP01V2": P(barres, [("mesure 1", 9.78, BLEU), ("mesure 2", 9.83, BLEU), ("mesure 3", 9.80, BLEU), ("référence", 9.81, JAUNE)], "N/kg", r"On compare l'écart à la référence à l'incertitude-type : $z = |x - x_{\text{ref}}|/u(x)$.", mx=10),
    "PLS01V1": P(tri_n, ["Gestes de sécurité", "Chimie verte"], [ROUGE, VERT], [("blouse et lunettes", 0), ("solvants moins toxiques", 1), ("travailler sous hotte", 0), ("moins de déchets", 1), ("lire les pictogrammes", 0), ("économiser l'énergie", 1)]),
    "PLS04V1": P(tests_tubes, ions3), "PLS09V1": P(lentille, mode="photo"),
    "PLS10V1": P(chaine, [("Capteur", TURQ), ("Conditionneur", BLEU), ("Afficheur", JAUNE)], ["signal électrique", "valeur"], leg="Le capteur convertit la grandeur mesurée en signal électrique, que l'on conditionne puis affiche."),
    # STI2D
    "DT05V1": rotation_couple, "DT15V1": trois_transfo, "DT16V1": P(chaine, [("Centrale", ORANGE), ("Ligne haute tension", BLEU), ("Maison", JAUNE)], ["", ""], perte=(1, "pertes par effet Joule"), leg="On transporte l'électricité sous très haute tension : à puissance égale, l'intensité est plus faible, donc moins de pertes."),
    "DP10V1": P(tri_n, ["Métaux", "Polymères", "Céramiques"], [GRIS, VERT, ORANGE], [("acier", 0), ("PVC", 1), ("verre", 2), ("aluminium", 0), ("polyéthylène", 1), ("porcelaine", 2)]),
    "DP12V1": corrosion,
}
