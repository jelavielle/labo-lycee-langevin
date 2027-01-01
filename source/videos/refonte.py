"""Vidéos redessinées : triangle des changements d'état, isomérie Z/E (demande du 31/12/2026)."""
from kvis import *


def _fl(a, b, col):
    return Arrow(a, b, buff=0, color=col, stroke_width=5, max_tip_length_to_length_ratio=0.09)


def triangle(s, exemples=False, fin="La masse se conserve, mais le volume peut changer."):
    G = Particules("gaz", w=2.5, h=1.7, n=9, seed=3).move_to([0, 1.45, 0])
    S_ = Particules("solide", w=2.5, h=1.7, seed=1).move_to([-4.6, -1.35, 0])
    L_ = Particules("liquide", w=2.5, h=1.7, n=26, seed=2).move_to([4.6, -1.35, 0])
    noms = [lbl("Solide", 36).next_to(S_, DOWN, buff=0.15), lbl("Liquide", 36).next_to(L_, DOWN, buff=0.15), lbl("Gaz", 36).next_to(G, UP, buff=0.12)]
    L(s, "La matière existe sous trois états : solide, liquide et gaz.", 0)
    for b, n in zip((S_, L_, G), noms):
        s.play(FadeIn(b), Write(n), run_time=0.8)
    s.wait(0.6)
    c, f = ORANGE, BLEU
    # (départ, arrivée, nom, couleur, position du nom, bord aligné)
    A = {"fusion": ([-3.1, -1.15, 0], [3.1, -1.15, 0], c, [0, -0.85, 0], ORIGIN),
         "solidification": ([3.1, -1.65, 0], [-3.1, -1.65, 0], f, [0, -1.98, 0], ORIGIN),
         "vaporisation": ([4.3, -0.35, 0], [1.6, 1.55, 0], c, [3.25, 0.85, 0], LEFT),
         "liquéfaction": ([1.4, 1.05, 0], [3.45, -0.4, 0], f, [2.05, 0.1, 0], RIGHT),
         "sublimation": ([-4.3, -0.35, 0], [-1.6, 1.55, 0], c, [-3.25, 0.85, 0], RIGHT),
         "condensation": ([-1.4, 1.05, 0], [-3.45, -0.4, 0], f, [-2.05, 0.1, 0], LEFT)}
    g = {}
    for k, (a, b, col, p, al) in A.items():
        t = lbl(k, 32, col).move_to(p)
        if al is not ORIGIN:
            t.move_to(p, aligned_edge=al)
        g[k] = VGroup(_fl(a, b, col), t)

    def duo(a, b, leg):
        L(s, leg, 0)
        s.play(GrowArrow(g[a][0]), Write(g[a][1]), run_time=0.9)
        s.wait(0.8)
        s.play(GrowArrow(g[b][0]), Write(g[b][1]), run_time=0.9)
        s.wait(1.4)
    duo("fusion", "solidification", "De solide à liquide, c'est la fusion. Dans l'autre sens, c'est la solidification.")
    duo("vaporisation", "liquéfaction", "De liquide à gaz, c'est la vaporisation. Dans l'autre sens, c'est la liquéfaction.")
    duo("sublimation", "condensation", "De solide à gaz directement, c'est la sublimation. Dans l'autre sens, c'est la condensation.")
    L(s, "Flèches orange : il faut chauffer. Flèches bleues : il faut refroidir.", 2.2)
    if exemples:
        for k, leg in (("fusion", "Un glaçon qui fond : c'est une fusion."),
                       ("liquéfaction", "De la buée sur un miroir : c'est une liquéfaction."),
                       ("condensation", "Du givre sur une vitre : c'est une condensation, la vapeur d'eau devient directement solide.")):
            s.play(*[m.animate.set_opacity(1 if n == k else 0.2) for n, m in g.items()], run_time=0.5)
            L(s, leg, 1.8)
        s.play(*[m.animate.set_opacity(1) for m in g.values()], run_time=0.5)
    L(s, fin, 2.2)


def melange_puis_etats(s):
    """S201V2 : corps pur et mélange, puis le triangle."""
    D = VGroup()
    pts = [(-0.75, 0.55), (0, 0.8), (0.75, 0.5), (-0.95, -0.15), (-0.3, 0.15), (0.35, 0.05), (0.95, -0.2), (-0.6, -0.75), (0.05, -0.6), (0.6, -0.8)]
    for x, col2 in ((-3.3, BLEU), (3.3, ORANGE)):
        D.add(VGroup(Circle(radius=1.35, color=GRIS, stroke_width=3), *[Dot([a, b, 0], radius=0.14, color=col2 if i % 3 == 0 else BLEU) for i, (a, b) in enumerate(pts)]).move_to([x, 0.7, 0]))
    for d, n, t in zip(D, ("Corps pur", "Mélange"), ("une seule espèce chimique", "plusieurs espèces chimiques")):
        a = lbl(n, 42, JAUNE).next_to(d, DOWN, buff=0.3)
        s.play(FadeIn(d), Write(a), run_time=0.9)
        s.play(FadeIn(lbl(t, 34).next_to(a, DOWN, buff=0.2)))
        s.wait(1.0)
    s.wait(1.0)
    s.efface()
    s.titre_haut("Les changements d'état")
    triangle(s, fin="Pendant un changement d'état, la masse se conserve.")


def _alcene(z, x=0.0, y=0.0, k=1.0):
    c1, c2 = np.array([-0.6, 0, 0]), np.array([0.6, 0, 0])
    g = VGroup(Line(c1 + UP * 0.08, c2 + UP * 0.08, stroke_width=5), Line(c1 + DOWN * 0.08, c2 + DOWN * 0.08, stroke_width=5))
    for c, d, t in ((c1, UL, "CH_3"), (c1, DL, "H"), (c2, UR if z else DR, "CH_3"), (c2, DR if z else UR, "H")):
        e = c + d * 0.75
        g.add(Line(c, e, stroke_width=5), mt(r"\mathrm{" + t + "}", size=40, color=ORANGE if "CH" in t else WHITE).next_to(e, d, buff=0.06))
    return g.scale(k).move_to([x, y, 0])


def isomerie_ZE(s):
    # 1. isomères
    s.titre_haut("Des isomères")
    L(s, "Des isomères sont des molécules différentes qui ont la même formule brute.", 1.6)
    B = VGroup()
    for x, f, n in ((-3.4, "CH2=CH-CH2-CH3", "but-1-ène"), (3.4, "CH3-CH=CH-CH3", "but-2-ène")):
        B.add(VGroup(ce(f, 46), lbl(n, 38, BLEU)).arrange(DOWN, buff=0.35).move_to([x, 1.0, 0]))
        s.play(FadeIn(B[-1]))
        s.wait(0.6)
    s.play(Write(tx(r"$\ce{C4H8}$ pour les deux", 50, JAUNE).move_to([0, -1.0, 0])))
    s.wait(2.0)
    s.efface()
    # 2. stéréoisomères
    s.titre_haut("Des stéréoisomères")
    s.colonne([tx("Même formule brute"), tx("Mêmes liaisons entre les atomes"), tx("Disposition différente dans l'espace", color=JAUNE)], size=40, wait=0.9)
    s.wait(1.0)
    s.efface()
    # 3. rotation bloquée
    s.titre_haut("La double liaison bloque la rotation")
    ph = ValueTracker(0)

    def bloc(x, n):
        def f():
            t = ph.get_value()
            a = t * 1.0 if n == 1 else 0.14 * np.sin(6 * t)
            g = VGroup()
            for k in ((0,) if n == 1 else (-0.1, 0.1)):
                g.add(Line([x - 0.8, 0.6 + k, 0], [x + 0.8, 0.6 + k, 0], stroke_width=6))
            for sx in (-1, 1):
                for sy, c in ((1, ORANGE), (-1, GRIS)):
                    h = sy * 1.05 * (np.cos(a) if sx == 1 else 1)
                    g.add(Line([x + sx * 0.8, 0.6, 0], [x + sx * 1.75, 0.6 + h, 0], stroke_width=6), Dot([x + sx * 1.75, 0.6 + h, 0], radius=0.2, color=c))
                g.add(Dot([x + sx * 0.8, 0.6, 0], radius=0.16))
            return g
        return always_redraw(f)
    b1, b2 = bloc(-3.4, 1), bloc(3.4, 2)
    s.play(FadeIn(b1), Write(lbl("Liaison simple : ça tourne", 36, VERT).move_to([-3.4, -1.3, 0])))
    s.play(ph.animate.set_value(TAU), run_time=2.6, rate_func=linear)
    s.play(FadeIn(b2), Write(lbl("Liaison double : c'est bloqué", 36, ROUGE).move_to([3.4, -1.3, 0])))
    s.play(ph.animate.set_value(2 * TAU), run_time=2.6, rate_func=linear)
    L(s, "Les groupes ne peuvent pas passer d'un côté à l'autre d'une double liaison.", 2.2)
    b1.clear_updaters(), b2.clear_updaters()
    s.efface()
    # 4. Z et E
    s.titre_haut("Le but-2-ène a deux formes")
    for z, x, n, t in ((True, -3.4, "Isomère Z", "groupes du même côté"), (False, 3.4, "Isomère E", "groupes de part et d'autre")):
        m = _alcene(z, x, 0.9)
        ax = DashedLine([x - 2.1, 0.9, 0], [x + 2.1, 0.9, 0], color=BLEU, dash_length=0.12, stroke_width=2)
        s.play(FadeIn(m), run_time=0.8)
        s.play(Create(ax), Write(lbl(n, 44, JAUNE).move_to([x, -1.2, 0])), FadeIn(lbl(t, 34).move_to([x, -1.8, 0])))
        s.wait(1.4)
    L(s, "Ce sont deux molécules différentes : des stéréoisomères.", 2.2)
    s.efface()
    # 5. règle générale
    s.titre_haut("Le groupe prioritaire")
    m = _alcene(True, 0, 0.9, 1.25)
    s.play(FadeIn(m))
    L(s, "Sur chaque carbone, on cherche le groupe dont l'atome lié a le plus grand numéro atomique.", 2.2)
    s.play(*[Create(SurroundingRectangle(m[i], color=JAUNE, buff=0.12, corner_radius=0.08)) for i in (3, 7)], Write(tx(r"C : numéro 6 \qquad H : numéro 1", 40).move_to([0, -1.5, 0])))
    L(s, r"Ici, $\ce{CH3}$ passe avant H sur chaque carbone. Les deux groupes $\ce{CH3}$ sont du même côté : c'est l'isomère Z.", 2.6)
