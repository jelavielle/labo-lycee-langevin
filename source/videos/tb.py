"""Boîte à outils commune aux vidéos « style 3Blue1Brown » — Terminale spé."""
from manim import *
import numpy as np

config.background_color = "#0e1117"
BLEU, JAUNE, TURQ, ROUGE = "#58C4DD", "#FFFF00", "#5CD0B3", "#FC6255"
VERT, ROSE, ORANGE, VIOLET, GRIS = "#83C167", "#F27BB3", "#FF9F43", "#B189F5", "#888888"

TPL = TexTemplate()
TPL.add_to_preamble(r"\usepackage[version=4]{mhchem}\usepackage{amssymb}\usepackage[T1]{fontenc}")


def nf(x, d=1):
    """Nombre écrit à la française pour LaTeX (virgule décimale)."""
    return (f"%.{d}f" % x).replace(".", "{,}")


def fr(t, size=34, color=WHITE, **k):
    """Texte simple (police sans empattement)."""
    return Text(t, font="DejaVu Sans", font_size=size, color=color, **k)


def tx(s, size=38, color=WHITE, **k):
    """Texte avec maths : Tex("La période $T$ ...")."""
    import re
    s = re.sub(r"(?<!\\)%", r"\\%", s).replace("−", r"\textminus{}").replace("′", "'")
    return Tex(s, font_size=size, color=color, tex_template=TPL, **k)


def mt(*s, size=44, color=WHITE, **k):
    return MathTex(*s, font_size=size, color=color, tex_template=TPL, **k)


def ce(s, size=44, color=WHITE):
    """Équation chimique avec mhchem : ce('CH3COOH + H2O <=> CH3COO- + H3O+')."""
    return Tex(r"\ce{" + s + "}", font_size=size, color=color, tex_template=TPL)


def largeur(m, w=12.5):
    if m.width > w:
        m.scale_to_fit_width(w)
    return m


class Lecon(Scene):
    """Scène de base : ouverture, légendes, dérivations pas à pas, bilan."""
    CHAP = 0
    KICK = ""
    TITRE = ""
    QUESTION = None

    def setup(self):
        self._leg = None

    # ---------- ouverture ----------
    def ouverture(self):
        k = fr(f"Chapitre {self.CHAP} · {self.KICK}", 26, GRIS)
        t = largeur(fr(self.TITRE, 50), 12)
        g = VGroup(k, t).arrange(DOWN, buff=0.35)
        if self.QUESTION:
            q = largeur(tx(self.QUESTION, 36, BLEU), 12).next_to(g, DOWN, buff=0.6)
            g.add(q)
        g.move_to(ORIGIN)
        self.play(FadeIn(k, shift=DOWN * 0.2), Write(t), run_time=1.6)
        if self.QUESTION:
            self.play(FadeIn(g[-1], shift=UP * 0.2))
        self.wait(1.6)
        self.play(FadeOut(g))

    # ---------- légende en bas d'écran ----------
    def legende(self, s, size=36, wait=1.2):
        new = largeur(tx(s, size), 13).to_edge(DOWN, buff=0.35)
        if self._leg is None:
            self.play(FadeIn(new, shift=UP * 0.15))
        else:
            self.play(ReplacementTransform(self._leg, new))
        self._leg = new
        if wait:
            self.wait(max(wait, min(4.5, 0.035 * len(s))))  # temps de lecture
        return new

    def sans_legende(self):
        if self._leg is not None:
            self.play(FadeOut(self._leg))
            self._leg = None

    def efface(self, *garder):
        mobs = [m for m in self.mobjects if m not in garder]
        if mobs:
            self.play(*[FadeOut(m) for m in mobs])
        self._leg = None

    def titre_haut(self, s, color=JAUNE):
        t = largeur(fr(s, 34, color)).to_edge(UP, buff=0.35)
        old = getattr(self, "_titre", None)
        if old is not None and old in self.mobjects:
            self.play(FadeOut(old, shift=UP * 0.2), FadeIn(t, shift=DOWN * 0.2))
        else:
            self.play(FadeIn(t, shift=DOWN * 0.2))
        self._titre = t
        return t

    # ---------- dérivation : une ligne qui se transforme ----------
    def derivation(self, etapes, pos=ORIGIN, size=54, wait=1.6):
        """etapes = [(tex, légende), ...] ; chaque ligne se transforme en la suivante."""
        cur = None
        for tex, leg in etapes:
            m = largeur(mt(tex, size=size), 12.5).move_to(pos)
            if cur is None:
                self.play(Write(m), run_time=1.4)
            else:
                self.play(TransformMatchingShapes(cur, m), run_time=1.3)
            cur = m
            if leg:
                self.legende(leg, wait=0)
            self.wait(max(wait, min(4.5, 0.035 * len(leg or ""))))
        return cur

    # ---------- colonne de lignes écrites l'une après l'autre ----------
    def colonne(self, lignes, top=UP * 2.3, buff=0.5, size=40, wait=1.0, align=LEFT):
        """lignes = [mobject ou chaîne LaTeX maths, ...]"""
        g = VGroup()
        for l in lignes:
            m = l if isinstance(l, Mobject) else mt(l, size=size)
            g.add(m)
        g.arrange(DOWN, buff=buff, aligned_edge=align)
        largeur(g, 12.5)
        g.next_to(top, DOWN, buff=0).set_x(0)
        for m in g:
            self.play(Write(m) if not isinstance(m, Text) else FadeIn(m), run_time=1.1)
            self.wait(max(wait, 1.5))
        return g

    def boite(self, m, color=JAUNE):
        b = SurroundingRectangle(m, color=color, buff=0.2, corner_radius=0.08)
        self.play(Create(b))
        return b

    # ---------- bilan ----------
    def bilan(self, items, titre="À retenir"):
        self.efface()
        t = fr(titre, 40, JAUNE).to_edge(UP, buff=0.5)
        L = VGroup(*[it if isinstance(it, Mobject) else mt(it, size=40) for it in items])
        L.arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        largeur(L, 12)
        if L.height > 5.6:
            L.scale_to_fit_height(5.6)
        L.next_to(t, DOWN, buff=0.6).set_x(0)
        puces = VGroup(*[Dot(color=TURQ, radius=0.06).next_to(m, LEFT, buff=0.3) for m in L])
        self.play(Write(t))
        for p, m in zip(puces, L):
            self.play(FadeIn(p), Write(m), run_time=1.0)
            self.wait(0.6)
        self.wait(2.5)
        self.play(*[FadeOut(x) for x in self.mobjects])

    # ---------- utilitaires graphiques ----------
    def axes(self, xr, yr, xl=8.5, yl=4.3, xlab="x", ylab="y", pos=UP * 0.1, ticks=False, nums=False):
        cfg = {"color": GRIS, "include_ticks": ticks}
        ax = Axes(x_range=xr, y_range=yr, x_length=xl, y_length=yl, axis_config=cfg,
                  x_axis_config={"include_numbers": nums}, y_axis_config={"include_numbers": nums}).move_to(pos)
        lx = mt(xlab, size=34).next_to(ax.x_axis, RIGHT, buff=0.2)
        ly = mt(ylab, size=34).next_to(ax.y_axis, UP, buff=0.2)
        return ax, lx, ly

    def fleche_vec(self, a, b, color=JAUNE, lab=None, side=UP, size=40):
        ar = Arrow(a, b, buff=0, color=color, stroke_width=6, max_tip_length_to_length_ratio=0.18)
        if lab:
            l = mt(lab, size=size, color=color).next_to(ar.get_center(), side, buff=0.2)
            return VGroup(ar, l)
        return ar


class Auto(Lecon):
    """Vidéo décrite par une liste d'étapes (SPEC) :
    ("t", titre) · ("l", légende) · ("d", [(tex, légende), ...]) · ("c", [lignes], {options colonne})
    ("g", {xr, yr, xl, yl, f: [(fonction, couleur, étiquette)], leg, nums}) · ("e",) efface
    ("x", fonction(scène)) animation sur mesure · ("b", [items]) bilan final"""
    SPEC = []
    AVANT = []          # étapes montrées avant l'animation (définitions, protocole)
    TITRE_ANIM = None   # titre affiché pendant l'animation, sinon TITRE

    def construct(self):
        self.ouverture()
        spec = list(self.SPEC)
        n = type(self).__name__
        if not n.startswith("K"):
            try:
                from lvis import LVIS
            except ImportError:
                LVIS = {}
            if n in LVIS:
                avant = list(self.AVANT) + [("e",)] if self.AVANT else []
                spec = avant + [("t", self.TITRE_ANIM or self.TITRE), ("x", LVIS[n]), ("e",)] + spec
        for st in spec:
            k = st[0]
            if k == "t":
                self.titre_haut(st[1])
            elif k == "l":
                self.legende(st[1])
            elif k == "d":
                self.derivation(st[1], **(st[2] if len(st) > 2 else {}))
            elif k == "c":
                self.colonne(st[1], **(st[2] if len(st) > 2 else {}))
                self.wait(0.8)
            elif k == "e":
                self.efface()
            elif k == "x":
                st[1](self)
            elif k == "g":
                o = st[1]
                ax, lx, ly = self.axes(o["xr"], o["yr"], xlab=o.get("xl", "x"), ylab=o.get("yl", "y"), nums=o.get("nums", False))
                self.play(Create(ax), Write(lx), Write(ly))
                for f, col, lab in o["f"]:
                    c = ax.plot(f, x_range=o.get("dom", [o["xr"][0], o["xr"][1]]), color=col, stroke_width=5)
                    self.play(Create(c), run_time=1.6)
                    if lab:
                        d0, d1 = o.get("dom", o["xr"])[:2]
                        xp = d0 + o.get("labx", 0.85) * (d1 - d0)
                        self.play(Write(mt(lab, size=34, color=col).next_to(ax.c2p(xp, f(xp)), UP, buff=0.18)))
                if o.get("leg"):
                    self.legende(o["leg"])
            elif k == "b":
                self.bilan(st[1])
