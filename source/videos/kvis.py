"""Animations sur mesure pour les vidéos du collège (6e à 3e, maths, brevet)."""
from tb import *
import random

MARRON, BLANC_C = "#A0703C", "#DDDDDD"
EAU = BLEU


def L(s, t, w=1.4):
    s.legende(t, wait=w)


def lbl(t, size=32, color=WHITE):
    return tx(t, size, color)


# ============ primitives ============
def becher(w=1.8, h=2.2, lvl=0.6, liq=EAU, op=0.35):
    o = VMobject(color=WHITE, stroke_width=3).set_points_as_corners(
        [[-w / 2, h / 2, 0], [-w / 2, -h / 2, 0], [w / 2, -h / 2, 0], [w / 2, h / 2, 0]])
    g = VGroup(o)
    if lvl > 0:
        r = Rectangle(width=w - 0.08, height=h * lvl, stroke_width=0, fill_color=liq, fill_opacity=op)
        r.align_to(o, DOWN).shift(UP * 0.04)
        g.add(r)
    return g


def tube(h=2.4, w=0.7, lvl=0.5, liq=EAU, op=0.4):
    """Tube à essais : fond arrondi."""
    a = Arc(radius=w / 2, start_angle=PI, angle=PI, color=WHITE, stroke_width=3).shift(DOWN * (h / 2 - w / 2))
    l1 = Line([-w / 2, h / 2, 0], [-w / 2, -h / 2 + w / 2, 0], color=WHITE, stroke_width=3)
    l2 = Line([w / 2, h / 2, 0], [w / 2, -h / 2 + w / 2, 0], color=WHITE, stroke_width=3)
    g = VGroup(l1, l2, a)
    if lvl > 0:
        hh = h * lvl
        liqm = VGroup(Rectangle(width=w - 0.06, height=max(hh - w / 2, 0.01), stroke_width=0, fill_color=liq, fill_opacity=op)
                      .move_to([0, -h / 2 + w / 2 + max(hh - w / 2, 0.01) / 2, 0]),
                      Sector(radius=w / 2 - 0.03, start_angle=PI, angle=PI, stroke_width=0, fill_color=liq, fill_opacity=op)
                      .move_to([0, -h / 2 + w / 4 + 0.01, 0]))
        g.add(liqm)
    return g


def lampe_sym(on=False, r=0.32):
    c = Circle(radius=r, color=WHITE, stroke_width=3, fill_color=JAUNE, fill_opacity=0.85 if on else 0)
    x = VGroup(Line(c.point_at_angle(PI / 4), c.point_at_angle(5 * PI / 4)), Line(c.point_at_angle(3 * PI / 4), c.point_at_angle(7 * PI / 4))).set_stroke(WHITE, 3)
    return VGroup(c, x)


def pile_sym(vert=True):
    a = Line(LEFT * 0.4, RIGHT * 0.4, stroke_width=4)
    b = Line(LEFT * 0.2, RIGHT * 0.2, stroke_width=8).shift(DOWN * 0.18)
    g = VGroup(a, b).set_color(WHITE)
    p = mt("+", size=28).next_to(a, RIGHT, buff=0.1).shift(UP * 0.1)
    g.add(p)
    return g.rotate(-PI / 2) if not vert else g


def appareil(lettre, val=None, color=TURQ):
    c = Circle(radius=0.36, color=color, stroke_width=3, fill_color=BLACK, fill_opacity=1)
    return VGroup(c, mt(r"\mathrm{" + lettre + "}", size=36, color=color).move_to(c))


def etiq_box(t, color=BLEU, w=None, size=30):
    m = lbl(t, size)
    b = RoundedRectangle(width=w or m.width + 0.5, height=m.height + 0.45, corner_radius=0.12, color=color, stroke_width=3, fill_color=color, fill_opacity=0.12)
    return VGroup(b, m.move_to(b))


def oeil():
    e = Ellipse(width=0.7, height=0.4, color=WHITE, stroke_width=3)
    p = Dot(e.get_center() + LEFT * 0.08, radius=0.09, color=BLEU)
    return VGroup(e, p)


def soleil(r=0.45, color=JAUNE):
    c = Circle(radius=r, color=color, fill_color=color, fill_opacity=0.9, stroke_width=0)
    rays = VGroup(*[Line(c.point_at_angle(a) * 1.25, c.point_at_angle(a) * 1.6, color=color, stroke_width=3).shift(c.get_center() * -0.0) for a in np.linspace(0, TAU, 12, endpoint=False)])
    return VGroup(c, rays)


# ============ particules ============
class Particules(VGroup):
    """Boîte de particules animée : mode 'solide', 'liquide' ou 'gaz'."""

    def __init__(self, mode, w=3.0, h=2.6, n=None, color=BLEU, r=0.11, seed=1):
        super().__init__()
        rng = np.random.default_rng(seed)
        self.box = Rectangle(width=w, height=h, color=GRIS, stroke_width=3)
        self.add(self.box)
        self.mode, self.w, self.h, self.r = mode, w, h, r
        if mode == "solide":
            nx, ny = 7, 5
            hx = [(-w / 2 + 0.45 + i * (w - 0.9) / (nx - 1), -h / 2 + 0.35 + j * 0.27) for j in range(ny) for i in range(nx)]
        elif mode == "liquide":
            n = n or 30
            hx = [(rng.uniform(-w / 2 + 0.2, w / 2 - 0.2), rng.uniform(-h / 2 + 0.2, -h / 2 + 1.25)) for _ in range(n)]
        else:
            n = n or 12
            hx = [(rng.uniform(-w / 2 + 0.2, w / 2 - 0.2), rng.uniform(-h / 2 + 0.2, h / 2 - 0.2)) for _ in range(n)]
        self.home = np.array(hx)
        self.pos = self.home.copy()
        sp = {"solide": 0, "liquide": 0.6, "gaz": 2.2}[mode]
        ang = rng.uniform(0, TAU, len(hx))
        self.vel = np.c_[np.cos(ang), np.sin(ang)] * sp
        self.ph = rng.uniform(0, TAU, len(hx))
        self.t = 0
        self.dots = VGroup(*[Dot([x, y, 0], radius=r, color=color) for x, y in hx])
        self.add(self.dots)
        self.dots.add_updater(self._up)

    def _up(self, m, dt):
        self.t += dt
        c = self.box.get_center()[:2]
        if self.mode == "solide":
            p = self.home + 0.035 * np.c_[np.sin(9 * self.t + self.ph), np.cos(11 * self.t + self.ph)]
        else:
            self.pos += self.vel * dt
            ymax = -self.h / 2 + 1.3 if self.mode == "liquide" else self.h / 2 - self.r
            for k in range(len(self.pos)):
                x, y = self.pos[k]
                if abs(x) > self.w / 2 - self.r:
                    self.vel[k, 0] *= -1
                    self.pos[k, 0] = np.sign(x) * (self.w / 2 - self.r)
                if y < -self.h / 2 + self.r or y > ymax:
                    self.vel[k, 1] *= -1
                    self.pos[k, 1] = np.clip(y, -self.h / 2 + self.r, ymax)
            p = self.pos
        for d, q in zip(m, p):
            d.move_to([c[0] + q[0], c[1] + q[1], 0])


def etats3(s, legende=True):
    B = VGroup(*[Particules(m, seed=i) for i, m in enumerate(["solide", "liquide", "gaz"])]).arrange(RIGHT, buff=0.8).shift(UP * 0.3)
    labs = VGroup(*[lbl(t, 34, c).next_to(b, DOWN, buff=0.25) for t, c, b in zip(["Solide", "Liquide", "Gaz"], [BLEU, TURQ, JAUNE], B)])
    for b in B:
        b.box.set_x(b.box.get_x())
    s.play(LaggedStart(*[FadeIn(b) for b in B], lag_ratio=0.3), LaggedStart(*[Write(l) for l in labs], lag_ratio=0.3))
    s.wait(1.5)
    if legende:
        L(s, "Solide : particules serrées et ordonnées, elles vibrent sur place.", 1.6)
        L(s, "Liquide : serrées mais en désordre, elles glissent les unes sur les autres.", 1.6)
        L(s, "Gaz : très espacées, elles bougent vite dans tout l'espace disponible.", 2.0)
    return VGroup(B, labs)


def changements(s):
    S_, L_, G_ = [etiq_box(t, c, w=2.4, size=34) for t, c in [("Solide", BLEU), ("Liquide", TURQ), ("Gaz", JAUNE)]]
    VGroup(S_, L_, G_).arrange(RIGHT, buff=2.2).shift(UP * 0.2)
    s.play(LaggedStart(FadeIn(S_), FadeIn(L_), FadeIn(G_), lag_ratio=0.3))
    fl = [(S_, L_, "fusion", UP, -1), (L_, S_, "solidification", DOWN, -1), (L_, G_, "vaporisation", UP, -1), (G_, L_, "liquéfaction", DOWN, -1)]
    for a, b, t, side, sg in fl:
        dx = 0.6 if a.get_x() < b.get_x() else -0.6
        st, en = a.get_edge_center(side) + RIGHT * dx, b.get_edge_center(side) - RIGHT * dx
        col = ROUGE if side is UP else BLEU
        ar = CurvedArrow(st + side * 0.08, en + side * 0.08, angle=-1.0, color=col, stroke_width=4)
        tl = lbl(t, 28, col).next_to(ar, side, buff=0.1)
        s.play(Create(ar), Write(tl), run_time=1.0)
    L(s, "En chauffant, on va vers la droite ; en refroidissant, vers la gauche.", 1.8)
    L(s, "La masse se conserve : les particules ne changent pas, seule leur organisation change.", 2.0)


# ============ mesures ============
def eprouvette(s, caillou=True):
    H, W = 4.2, 1.0
    o = VMobject(color=WHITE, stroke_width=3).set_points_as_corners([[-W / 2, H / 2, 0], [-W / 2, -H / 2, 0], [W / 2, -H / 2, 0], [W / 2, H / 2, 0]])
    base = Line([-W, -H / 2, 0], [W, -H / 2, 0], color=WHITE, stroke_width=5)
    grad = VGroup()
    for i in range(0, 11):
        y = -H / 2 + 0.3 + i * 0.35
        grad.add(Line([-W / 2, y, 0], [-W / 2 + (0.35 if i % 2 == 0 else 0.2), y, 0], color=GRIS, stroke_width=2))
        if i % 2 == 0:
            grad.add(mt(str(10 * i), size=22, color=GRIS).next_to([-W / 2, y, 0], LEFT, buff=0.12))
    E = VGroup(o, base, grad).shift(LEFT * 1.5)
    y50 = -H / 2 + 0.3 + 5 * 0.35
    liq = Rectangle(width=W - 0.06, height=y50 + H / 2, stroke_width=0, fill_color=EAU, fill_opacity=0.35).align_to(o, DOWN).set_x(E.get_x() + 0.0).shift(RIGHT * 0.0)
    liq.set_x(o.get_x())
    s.play(Create(E), FadeIn(liq))
    L(s, "Une éprouvette graduée en mL. Ici, 50 mL d'eau.", 1.2)
    # zoom sur le ménisque
    z = Circle(radius=1.3, color=JAUNE, stroke_width=3).move_to(RIGHT * 3 + UP * 0.6)
    men = ArcBetweenPoints([-0.9, 0.25, 0], [0.9, 0.25, 0], angle=PI / 3, color=EAU, stroke_width=5).move_to(z.get_center())
    eye = oeil().next_to(z, LEFT, buff=0.15).set_y(men.get_bottom()[1])
    ligne = DashedLine(eye.get_right(), men.get_bottom() + RIGHT * 1.2, color=JAUNE, dash_length=0.12)
    s.play(Create(z), Create(men))
    s.play(FadeIn(eye), Create(ligne))
    L(s, "On lit le bas du ménisque, l'œil bien à sa hauteur.", 1.6)
    s.play(FadeOut(VGroup(z, men, eye, ligne)))
    if caillou:
        c = Polygon([-0.25, -0.1, 0], [0, 0.22, 0], [0.28, 0.05, 0], [0.18, -0.2, 0], color=GRIS, fill_color=GRIS, fill_opacity=0.9).move_to(o.get_top() + UP * 0.6)
        s.play(FadeIn(c))
        s.play(c.animate.move_to(o.get_bottom() + UP * 0.35), run_time=1.0, rate_func=rate_functions.ease_in_quad)
        s.play(liq.animate.stretch_to_fit_height(liq.height + 0.42, about_edge=DOWN), run_time=1.0)
        r = mt(r"V=62-50=12\ \mathrm{mL}", size=42, color=JAUNE).move_to(RIGHT * 3 + UP * 0.5)
        s.play(Write(r))
        L(s, "Le niveau monte de 50 à 62 mL : le caillou a un volume de 12 mL.", 2.0)


def balance(s, etapes=None):
    plat = Rectangle(width=3.2, height=0.25, color=WHITE, stroke_width=3).shift(DOWN * 0.6)
    corps = Rectangle(width=3.6, height=1.2, color=GRIS, stroke_width=3, fill_color=GRIS, fill_opacity=0.15).next_to(plat, DOWN, buff=0.05)
    ecran = Rectangle(width=1.9, height=0.6, color=TURQ, stroke_width=2).move_to(corps).shift(LEFT * 0.6)
    bt = etiq_box("Tare", ORANGE, size=22).move_to(corps).shift(RIGHT * 1.15)
    val = DecimalNumber(0, num_decimal_places=0, font_size=36, color=TURQ, unit=r"\ \mathrm{g}").move_to(ecran)
    s.play(FadeIn(VGroup(plat, corps, ecran, bt)), FadeIn(val))
    b = becher(1.3, 1.4, lvl=0).next_to(plat, UP, buff=0.02)
    s.play(FadeIn(b, shift=DOWN * 0.3), ChangeDecimalToValue(val, 85.0))
    L(s, "On pose le récipient vide : la balance affiche sa masse.", 1.0)
    s.play(Indicate(bt, color=ORANGE), ChangeDecimalToValue(val, 0.0))
    L(s, "On appuie sur « Tare » : l'affichage revient à zéro.", 1.0)
    liq = becher(1.3, 1.4, lvl=0.55).next_to(plat, UP, buff=0.02)[1]
    s.play(FadeIn(liq), ChangeDecimalToValue(val, 25.0), run_time=1.5)
    L(s, "On verse : la balance n'affiche plus que la masse du liquide : 25 g.", 1.8)


# ============ mélanges, dissolution, séparation ============
def grains(n, zone, color=WHITE, size=0.07, seed=3):
    rng = np.random.default_rng(seed)
    (x0, x1), (y0, y1) = zone
    return VGroup(*[Square(side_length=size, stroke_width=0, fill_color=color, fill_opacity=1).move_to([rng.uniform(x0, x1), rng.uniform(y0, y1), 0]) for _ in range(n)])


def dissolution(s, sature=False, pesee=False):
    b = becher(2.4, 2.6, lvl=0.7).shift(DOWN * 0.4 + (LEFT * 2 if pesee else ORIGIN))
    s.play(Create(b[0]), FadeIn(b[1]))
    x, y = b.get_center()[:2]
    tas = grains(40, ((x - 0.3, x + 0.3), (y + 1.7, y + 2.1)), seed=1)
    if pesee:
        m1 = mt(r"m_{\text{eau}}=150\ \mathrm{g}", size=36).move_to(RIGHT * 3 + UP * 1.2)
        m2 = mt(r"m_{\text{sucre}}=10\ \mathrm{g}", size=36).next_to(m1, DOWN, buff=0.3)
        s.play(Write(m1), Write(m2))
    s.play(FadeIn(tas))
    s.play(tas.animate.shift(DOWN * 1.5), run_time=0.9, rate_func=rate_functions.ease_in_quad)
    rng = np.random.default_rng(5)
    zone = b[1].get_center()
    s.play(*[g.animate.move_to(zone + np.array([rng.uniform(-1.05, 1.05), rng.uniform(-0.8, 0.8), 0])).scale(0.6) for g in tas], run_time=2.2)
    s.play(tas.animate.set_opacity(0.0), run_time=1.0)
    L(s, "Le sucre se disperse dans l'eau : on ne le voit plus, mais il est toujours là.", 1.6)
    z = Circle(radius=0.9, color=JAUNE).move_to(b[1].get_center() + RIGHT * 0.4)
    zg = grains(14, ((z.get_x() - 0.6, z.get_x() + 0.6), (z.get_y() - 0.6, z.get_y() + 0.6)), size=0.09, seed=8)
    s.play(Create(z), FadeIn(zg))
    L(s, "À l'échelle des particules : le sucre est réparti dans toute la solution.", 1.6)
    s.play(FadeOut(z), FadeOut(zg))
    if pesee:
        m3 = mt(r"m_{\text{solution}}=150+10=160\ \mathrm{g}", size=36, color=JAUNE).next_to(m2, DOWN, buff=0.5)
        s.play(Write(m3))
        L(s, "La masse se conserve lors d'une dissolution.", 1.8)
    if sature:
        for k in range(3):
            t2 = grains(40, ((x - 0.3, x + 0.3), (y + 1.7, y + 2.1)), seed=10 + k)
            s.play(FadeIn(t2), run_time=0.4)
            s.play(t2.animate.shift(DOWN * 1.5), run_time=0.6)
            if k < 2:
                s.play(t2.animate.set_opacity(0), run_time=0.6)
            else:
                dep = grains(60, ((x - 1.0, x + 1.0), (b.get_bottom()[1] + 0.07, b.get_bottom()[1] + 0.2)), seed=40)
                s.play(ReplacementTransform(t2, dep), run_time=1.2)
        L(s, "Au bout d'un moment, le solide ne se dissout plus : il reste au fond. La solution est saturée.", 2.2)


def melanges(s):
    b1 = becher(2.0, 2.4, lvl=0.7, liq=EAU, op=0.3).shift(LEFT * 4 + DOWN * 0.3)
    b2 = becher(2.0, 2.4, lvl=0.38, liq=EAU, op=0.35).shift(DOWN * 0.3)
    huile = Rectangle(width=1.92, height=0.6, stroke_width=0, fill_color=JAUNE, fill_opacity=0.45).next_to(b2[1], UP, buff=0)
    b3 = becher(2.0, 2.4, lvl=0.7, liq=MARRON, op=0.25).shift(RIGHT * 4 + DOWN * 0.3)
    bou = grains(45, ((3.1, 4.9), (-1.4, -0.1)), color=MARRON, size=0.09, seed=4)
    t = [lbl("eau salée", 30).next_to(b1, DOWN), lbl("eau + huile", 30).next_to(b2, DOWN), lbl("eau boueuse", 30).next_to(b3, DOWN)]
    s.play(FadeIn(b1), Write(t[0]))
    L(s, "Eau salée : on ne distingue qu'une seule phase. Mélange homogène.", 1.4)
    s.play(FadeIn(b2), FadeIn(huile), Write(t[1]))
    s.play(FadeIn(b3), FadeIn(bou), Write(t[2]))
    L(s, "Eau et huile, eau boueuse : on distingue plusieurs constituants. Mélanges hétérogènes.", 1.8)
    br = VGroup(Brace(b1, UP).set_color(TURQ), Brace(VGroup(b2, b3), UP).set_color(ORANGE))
    s.play(FadeIn(br[0]), Write(lbl("homogène", 30, TURQ).next_to(br[0], UP)), FadeIn(br[1]), Write(lbl("hétérogènes", 30, ORANGE).next_to(br[1], UP)))
    s.wait(1.2)


def entonnoir():
    c = VMobject(color=WHITE, stroke_width=3).set_points_as_corners([[-1.1, 0.9, 0], [-0.12, -0.5, 0], [-0.12, -1.2, 0]])
    d = VMobject(color=WHITE, stroke_width=3).set_points_as_corners([[1.1, 0.9, 0], [0.12, -0.5, 0], [0.12, -1.2, 0]])
    f = VMobject(color=GRIS, stroke_width=2).set_points_as_corners([[-1.0, 0.85, 0], [0, -0.45, 0], [1.0, 0.85, 0]])
    return VGroup(c, d, f)


def filtration(s, decantation=False):
    if decantation:
        b = becher(2.0, 2.4, lvl=0.7, liq=MARRON, op=0.25).shift(LEFT * 4 + DOWN * 0.2)
        bou = grains(50, ((-4.9, -3.1), (-1.3, 0.3)), color=MARRON, size=0.09, seed=6)
        s.play(FadeIn(b), FadeIn(bou))
        y0 = b.get_bottom()[1]
        rng = np.random.default_rng(2)
        s.play(*[g.animate.set_y(y0 + rng.uniform(0.07, 0.3)) for g in bou], b[1].animate.set_fill(EAU, 0.3), run_time=2.5)
        L(s, "Décantation : on laisse reposer, les particules lourdes tombent au fond.", 1.6)
    E = entonnoir().shift(UP * 1.2 + RIGHT * (1.5 if decantation else 0))
    B = becher(1.8, 1.6, lvl=0.0).next_to(E, DOWN, buff=0.15)
    s.play(Create(E), Create(B))
    x = E.get_x()
    bou = grains(35, ((x - 0.6, x + 0.6), (1.4, 1.9)), color=MARRON, size=0.09, seed=9)
    liq = Polygon([x - 0.85, 1.95, 0], [x + 0.85, 1.95, 0], [x, 0.85, 0], stroke_width=0, fill_color=MARRON, fill_opacity=0.3)
    s.play(FadeIn(liq), FadeIn(bou))
    L(s, "On verse le mélange sur un filtre en papier.", 0.8)
    gouttes = VGroup(*[Dot([x, E.get_bottom()[1] - 0.1, 0], radius=0.06, color=EAU) for _ in range(8)])
    rempl = Rectangle(width=1.72, height=0.6, stroke_width=0, fill_color=EAU, fill_opacity=0.35).align_to(B, DOWN).set_x(B.get_x()).shift(UP * 0.04)
    s.play(LaggedStart(*[g.animate(rate_func=rate_functions.ease_in_quad).shift(DOWN * 1.1).set_opacity(0) for g in gouttes], lag_ratio=0.25),
           FadeIn(rempl), liq.animate.set_opacity(0.08), bou.animate.shift(DOWN * 0.45).scale(0.8), run_time=3)
    s.play(Write(lbl("filtrat limpide", 28, EAU).next_to(B, RIGHT)), Write(lbl("résidu", 28, MARRON).next_to(E, RIGHT).shift(UP * 0.4)))
    L(s, "Le filtre retient les particules solides : le filtrat est limpide. Il peut encore contenir des espèces dissoutes.", 2.2)


def distillation(s):
    bal = Circle(radius=0.8, color=WHITE, stroke_width=3).shift(LEFT * 4 + DOWN * 0.6)
    col = Rectangle(width=0.35, height=1.3, color=WHITE, stroke_width=3).next_to(bal, UP, buff=-0.1)
    liq = Circle(radius=0.74, stroke_width=0, fill_color=VIOLET, fill_opacity=0.35).move_to(bal).shift(DOWN * 0.15)
    chauf = Rectangle(width=2.0, height=0.4, color=ROUGE, fill_color=ROUGE, fill_opacity=0.5).next_to(bal, DOWN, buff=0.1)
    ref_a, ref_b = col.get_top() + DOWN * 0.15, np.array([1.5, -0.6, 0])
    tuy = Line(ref_a, ref_b, color=WHITE, stroke_width=10)
    gaine = Line(ref_a + (ref_b - ref_a) * 0.25, ref_a + (ref_b - ref_a) * 0.85, color=BLEU, stroke_width=26, stroke_opacity=0.35)
    rec = tube(1.6, 0.7, lvl=0).move_to(ref_b + DOWN * 0.9 + RIGHT * 0.2)
    s.play(Create(bal), FadeIn(liq), Create(col), FadeIn(chauf))
    s.play(Create(tuy), FadeIn(gaine), Create(rec))
    t = [lbl("chauffage", 26, ROUGE).next_to(chauf, DOWN, buff=0.1), lbl("réfrigérant (eau froide)", 26, BLEU).next_to(gaine.get_center(), UP + RIGHT, buff=0.3), lbl("distillat", 26, TURQ).next_to(rec, RIGHT)]
    s.play(Write(t[0]), Write(t[1]))
    L(s, "On chauffe le mélange : le liquide le plus volatil se vaporise le premier.", 1.0)
    vap = VGroup(*[Dot(bal.get_center() + UP * 0.3, radius=0.07, color=JAUNE) for _ in range(10)])
    path = VMobject().set_points_as_corners([bal.get_center() + UP * 0.3, col.get_top() + DOWN * 0.15, ref_b])
    anims = [Succession(Wait(0.25 * i), MoveAlongPath(d, path, run_time=2.4, rate_func=linear)) for i, d in enumerate(vap)]
    s.play(*anims, run_time=2.4 + 2.5)
    s.play(vap.animate.set_color(TURQ).move_to(rec.get_bottom() + UP * 0.3).scale(0.6), run_time=0.8)
    dis = tube(1.6, 0.7, lvl=0.3, liq=TURQ).move_to(rec)
    s.play(FadeOut(vap), FadeIn(dis[-1]), Write(t[2]))
    L(s, "La vapeur se liquéfie dans le réfrigérant : on récupère le distillat.", 2.0)


# ============ mouvements ============
def trajectoires(s):
    a = Dot(LEFT * 6 + UP * 1.2, color=JAUNE, radius=0.12)
    tr = TracedPath(a.get_center, stroke_color=JAUNE, stroke_width=3)
    s.add(tr)
    s.play(FadeIn(a))
    s.play(a.animate.move_to(LEFT * 0.8 + UP * 1.2), run_time=2, rate_func=linear)
    s.play(Write(lbl("rectiligne", 32, JAUNE).next_to(tr, DOWN)))
    c = Circle(radius=1.2).move_to(RIGHT * 3.6 + UP * 0.4)
    b = Dot(c.point_at_angle(0), color=TURQ, radius=0.12)
    tr2 = TracedPath(b.get_center, stroke_color=TURQ, stroke_width=3)
    s.add(tr2)
    s.play(FadeIn(b), Dot(c.get_center(), radius=0.05, color=GRIS).animate.set_opacity(1))
    s.play(MoveAlongPath(b, c), run_time=2.5, rate_func=linear)
    s.play(Write(lbl("circulaire", 32, TURQ).next_to(c, DOWN)))
    L(s, "La trajectoire est la ligne formée par les positions successives de l'objet.", 1.8)


def chrono(s, modes=("uniforme", "accéléré", "ralenti")):
    G = VGroup()
    for k, m in enumerate(modes):
        y = 1.6 - 1.5 * k
        if m == "uniforme":
            xs = [-4.4 + 1.15 * i for i in range(9)]
        elif m == "accéléré":
            xs = [-4.4 + 0.15 * i * i for i in range(9)]
        else:
            xs = [-4.4 + 0.15 * (16 * i - i * i) for i in range(9)]
        col = [BLEU, ROUGE, VERT][k]
        pts = VGroup(*[Dot([x, y, 0], radius=0.09, color=col) for x in xs])
        t = lbl(m, 32, col).move_to([-6.2, y, 0]).align_to(LEFT * 6.9, LEFT)
        s.play(Write(t), LaggedStart(*[FadeIn(p, scale=1.5) for p in pts], lag_ratio=0.25), run_time=2.2)
        G.add(t, pts)
    L(s, "Sur une chronophotographie, les positions sont prises à intervalles de temps égaux.", 1.6)
    L(s, "Écarts égaux : uniforme ; écarts qui grandissent : accéléré ; qui diminuent : ralenti.", 2.2)


def vitesse_route(s, d=120, t=2, unit_d="km", unit_t="h"):
    route = Line(LEFT * 5.5, RIGHT * 5.5, color=GRIS, stroke_width=4).shift(DOWN * 0.3)
    s.play(Create(route), Write(mt(r"0", size=32).next_to(route.get_start(), DOWN)), Write(mt(rf"{d}\ \mathrm{{{unit_d}}}", size=32).next_to(route.get_end(), DOWN)))
    car = VGroup(RoundedRectangle(width=0.9, height=0.4, corner_radius=0.1, color=JAUNE, fill_color=JAUNE, fill_opacity=0.6),
                 Dot(radius=0.09, color=WHITE).shift(LEFT * 0.25 + DOWN * 0.22), Dot(radius=0.09, color=WHITE).shift(RIGHT * 0.25 + DOWN * 0.22)).next_to(route.get_start(), UP, buff=0.05)
    hor = DecimalNumber(0, num_decimal_places=0, font_size=40, color=TURQ, unit=r"\ \mathrm{" + ("min" if unit_t == "h" else unit_t) + "}").move_to(UP * 1.8)
    s.play(FadeIn(car), FadeIn(hor))
    s.play(car.animate.shift(RIGHT * 11), ChangeDecimalToValue(hor, 60 * t if unit_t == "h" else t), run_time=3, rate_func=linear)
    r = mt(rf"v=\frac{{d}}{{t}}=\frac{{{d}\ \mathrm{{{unit_d}}}}}{{{t}\ \mathrm{{{unit_t}}}}}={d // t}\ \mathrm{{{unit_d}/{unit_t}}}", size=44, color=JAUNE).move_to(DOWN * 1.8)
    s.play(Write(r))
    L(s, f"Il parcourt {d} {unit_d} en {t} {unit_t} : sa vitesse moyenne est {d // t} {unit_d}/{unit_t}.", 1.8)


def relativite(s):
    sol = Line(LEFT * 7, RIGHT * 7, color=GRIS).shift(DOWN * 1.0)
    arbre = VGroup(Line(DOWN * 1.0, UP * 0.2, color=MARRON, stroke_width=8), Circle(radius=0.5, color=VERT, fill_color=VERT, fill_opacity=0.6).shift(UP * 0.6)).shift(RIGHT * 3)
    bus = RoundedRectangle(width=3.4, height=1.3, corner_radius=0.15, color=BLEU, fill_color=BLEU, fill_opacity=0.25).move_to(LEFT * 4 + DOWN * 0.3)
    p = Dot(bus.get_center(), color=JAUNE, radius=0.15)
    s.play(Create(sol), FadeIn(arbre), FadeIn(bus), FadeIn(p))
    t1 = lbl("Vu depuis le trottoir", 32, TURQ).to_edge(UP, buff=1.1)
    s.play(Write(t1))
    s.play(bus.animate.shift(RIGHT * 4), p.animate.shift(RIGHT * 4), run_time=2.5)
    L(s, "Par rapport au trottoir, le passager se déplace avec le bus.", 1.0)
    s.play(Transform(t1, lbl("Vu depuis le bus", 32, ORANGE).to_edge(UP, buff=1.1)))
    s.play(arbre.animate.shift(LEFT * 4), sol.animate.shift(LEFT * 0), run_time=2.5)
    L(s, "Par rapport au bus, le passager est immobile… et c'est l'arbre qui semble reculer.", 1.8)


# ============ énergie ============
def chaine(s, boites, fleches, perte=None, leg=None):
    B = VGroup(*[etiq_box(t, c, w=2.8, size=30) for t, c in boites]).arrange(RIGHT, buff=2.2).shift(UP * 0.4)
    largeur(B, 12.8)
    s.play(FadeIn(B[0]))
    for k in range(1, len(B)):
        ar = Arrow(B[k - 1].get_right(), B[k].get_left(), buff=0.1, color=JAUNE, stroke_width=5)
        t = lbl(fleches[k - 1], 26, JAUNE).next_to(ar, UP, buff=0.12)
        if t.width > ar.get_length() + 1.2:
            t.scale_to_fit_width(ar.get_length() + 1.2)
        s.play(GrowArrow(ar), Write(t), FadeIn(B[k]), run_time=1.2)
    if perte:
        k = perte[0]
        ar = Arrow(B[k].get_bottom(), B[k].get_bottom() + DOWN * 1.4, buff=0.1, color=ROUGE, stroke_width=5)
        s.play(GrowArrow(ar), Write(lbl(perte[1], 26, ROUGE).next_to(ar, DOWN, buff=0.1)))
    if leg:
        L(s, leg, 2.0)


def tri(s, titres, items):
    """items = [(texte, 0 ou 1)] rangés dans deux colonnes."""
    cols = [lbl(titres[0], 34, VERT).move_to(LEFT * 3.3 + UP * 2.0), lbl(titres[1], 34, ORANGE).move_to(RIGHT * 3.3 + UP * 2.0)]
    sep = DashedLine(UP * 2.4, DOWN * 2.4, color=GRIS)
    s.play(Write(cols[0]), Write(cols[1]), Create(sep))
    n = [0, 0]
    for t, k in items:
        m = etiq_box(t, [VERT, ORANGE][k], size=28).move_to(ORIGIN + UP * 0.0)
        s.play(FadeIn(m, scale=0.8), run_time=0.5)
        s.play(m.animate.move_to(cols[k].get_center() + DOWN * (0.85 + 0.75 * n[k])), run_time=0.7)
        n[k] += 1
    s.wait(1.0)


# ============ lumière ============
def lampe_rayons(s, ombre=False, voir=False):
    src = soleil(0.35).move_to(LEFT * 5 + UP * 0.3)
    s.play(FadeIn(src))
    if not ombre and not voir:
        R = VGroup(*[Arrow(src.get_center(), src.get_center() + 4.5 * np.array([np.cos(a), np.sin(a), 0]), buff=0.5, color=JAUNE, stroke_width=3) for a in np.linspace(-0.6, 0.6, 7)])
        s.play(LaggedStart(*[GrowArrow(r) for r in R], lag_ratio=0.15), run_time=2)
        L(s, "La lumière se propage en ligne droite : on la représente par des rayons fléchés.", 1.8)
        return
    if ombre:
        obj = Circle(radius=0.6, color=WHITE, fill_color=GRIS, fill_opacity=1).move_to(LEFT * 1 + UP * 0.3)
        ecran = Line(UP * 2.6, DOWN * 2.2, color=WHITE, stroke_width=6).shift(RIGHT * 4)
        s.play(FadeIn(obj), Create(ecran))
        c = src.get_center()
        tang = []
        for sg in (1, -1):
            pt = obj.get_center() + sg * UP * 0.6
            d = (pt - c) / np.linalg.norm(pt - c)
            tang.append(c + d * (4 - c[0]) / d[0])
            s.play(Create(Line(c, tang[-1], color=JAUNE, stroke_width=3)), run_time=0.8)
        zone = Polygon(obj.get_top(), tang[0], tang[1], obj.get_bottom(), stroke_width=0, fill_color=BLACK, fill_opacity=0.75)
        s.play(FadeIn(zone))
        s.play(Write(lbl("ombre portée", 28, GRIS).next_to(ecran, RIGHT, buff=0.1).shift(UP * 0.3)), Write(lbl("ombre propre", 28, GRIS).next_to(obj, DOWN, buff=0.2)))
        L(s, "L'objet opaque arrête la lumière : derrière lui, la zone non éclairée forme l'ombre portée.", 2.0)
    if voir:
        livre = Rectangle(width=0.4, height=1.4, color=ORANGE, fill_color=ORANGE, fill_opacity=0.5).move_to(RIGHT * 1 + DOWN * 1.2)
        e = oeil().scale(1.3).move_to(RIGHT * 5 + UP * 1.0)
        s.play(FadeIn(livre), FadeIn(e))
        r1 = Arrow(src.get_center(), livre.get_left(), buff=0.45, color=JAUNE, stroke_width=4)
        r2 = Arrow(livre.get_top(), e.get_left(), buff=0.1, color=JAUNE, stroke_width=4)
        s.play(GrowArrow(r1))
        L(s, "Source primaire : elle produit sa propre lumière.", 0.8)
        s.play(GrowArrow(r2))
        L(s, "Le livre diffuse la lumière qu'il reçoit : une partie entre dans l'œil, on le voit.", 2.0)


def lumiere_vitesse(s):
    S = soleil(0.5).move_to(LEFT * 5.5)
    T = Circle(radius=0.3, color=BLEU, fill_color=BLEU, fill_opacity=0.9).move_to(RIGHT * 5.5)
    s.play(FadeIn(S), FadeIn(T), Write(lbl("Soleil", 28).next_to(S, DOWN, buff=0.7)), Write(lbl("Terre", 28).next_to(T, DOWN)))
    ph = Dot(S.get_center(), color=JAUNE, radius=0.1)
    hor = DecimalNumber(0, num_decimal_places=0, font_size=40, color=TURQ, unit=r"\ \mathrm{min}").move_to(UP * 1.8)
    s.play(FadeIn(hor))
    s.play(ph.animate.move_to(T.get_left()), ChangeDecimalToValue(hor, 8), run_time=3, rate_func=linear)
    L(s, r"La lumière va à $300\,000$ km/s : elle met environ 8 minutes pour venir du Soleil.", 2.0)


# ============ son ============
def hp():
    return VGroup(Rectangle(width=0.35, height=0.7, color=WHITE, fill_color=GRIS, fill_opacity=0.6),
                  Polygon([0.17, 0.35, 0], [0.75, 0.75, 0], [0.75, -0.75, 0], [0.17, -0.35, 0], color=WHITE, fill_color=GRIS, fill_opacity=0.3))


def ondes_son(s, centre, n=5, color=BLEU, rmax=4.0, run=3.0):
    arcs = VGroup(*[Arc(radius=0.1, start_angle=-0.35, angle=0.7, color=color, stroke_width=4).move_arc_center_to(centre) for _ in range(n)])
    anims = [Succession(Wait(run * i / n), arc.animate(run_time=run * 0.8, rate_func=linear).scale(rmax / 0.1, about_point=centre).set_stroke(opacity=0)) for i, arc in enumerate(arcs)]
    s.add(arcs)
    s.play(*anims, run_time=run * 1.8)
    s.remove(arcs)


def son_vibration(s, vide=False):
    H = hp().move_to(LEFT * 4.5)
    s.play(FadeIn(H))
    s.play(Wiggle(H[1], scale_value=1.05, rotation_angle=0.02, n_wiggles=8), run_time=1.0)
    ore = VGroup(Arc(radius=0.45, start_angle=-PI / 2, angle=PI * 1.3, color=ROSE, stroke_width=5), Arc(radius=0.2, start_angle=-PI / 2, angle=PI, color=ROSE, stroke_width=4)).move_to(RIGHT * 4.5)
    s.play(FadeIn(ore), Write(lbl("oreille", 28, ROSE).next_to(ore, DOWN)))
    ondes_son(s, H.get_right(), color=BLEU, rmax=8.5)
    s.play(Indicate(ore, color=ROSE))
    L(s, "La membrane vibre : elle met en vibration l'air de proche en proche jusqu'à l'oreille.", 1.0)
    if vide:
        cl = VGroup(Arc(radius=1.6, start_angle=0, angle=PI, color=WHITE, stroke_width=3), Line(LEFT * 1.6, RIGHT * 1.6, color=WHITE, stroke_width=5)).move_to(RIGHT * 2.5 + DOWN * 0.2)
        rv = VGroup(Circle(radius=0.3, color=ORANGE, fill_color=ORANGE, fill_opacity=0.6), Line(UP * 0.3, UP * 0.5, color=ORANGE)).move_to(cl.get_center() + DOWN * 0.2)
        s.play(FadeOut(H), FadeOut(ore), *[FadeOut(m) for m in s.mobjects if isinstance(m, Tex) and m.tex_string == "oreille"], Create(cl), FadeIn(rv))
        ondes_son(s, rv.get_right(), n=3, color=ORANGE, rmax=3.0, run=2.0)
        s.play(Write(lbl("on pompe l'air", 30, ROUGE).next_to(cl, DOWN, buff=0.3)))
        air = grains(30, ((1.1, 3.9), (-0.25, 1.1)), color=GRIS, size=0.07, seed=2)
        s.add(air)
        s.play(air.animate.set_opacity(0), run_time=2)
        s.play(Wiggle(rv, n_wiggles=10), run_time=1.5)
        L(s, "Dans le vide, le réveil vibre toujours… mais on ne l'entend plus : le son a besoin d'un milieu.", 2.2)


def orage(s):
    ec = VGroup(*[Line(a, b, color=JAUNE, stroke_width=6) for a, b in [((-5, 2.5, 0), (-5.4, 1.4, 0)), ((-5.4, 1.4, 0), (-4.9, 1.2, 0)), ((-4.9, 1.2, 0), (-5.3, 0.0, 0))]])
    p = Dot(RIGHT * 4.5, color=WHITE)
    s.play(Create(Line(LEFT * 5.3, RIGHT * 4.5, color=GRIS).shift(DOWN * 0.0)), FadeIn(p), Write(lbl("vous", 28).next_to(p, DOWN)))
    s.play(FadeIn(ec), run_time=0.2)
    s.play(FadeOut(ec), run_time=0.4)
    L(s, "On voit l'éclair presque tout de suite…", 0.5)
    hor = DecimalNumber(0, num_decimal_places=0, font_size=40, color=TURQ, unit=r"\ \mathrm{s}").move_to(UP * 1.8)
    snd = Dot(LEFT * 5.3, color=BLEU, radius=0.12)
    s.play(FadeIn(hor), FadeIn(snd))
    s.play(snd.animate.move_to(p), ChangeDecimalToValue(hor, 3), run_time=3, rate_func=linear)
    r = mt(r"d=v\times t=340\times 3\approx 1\,000\ \mathrm{m}", size=44, color=JAUNE).move_to(DOWN * 1.5)
    s.play(Write(r))
    L(s, "…mais le tonnerre arrive 3 s plus tard : l'orage est à environ 1 km.", 1.8)


def frequences(s):
    ax1 = Axes(x_range=[0, 4, 1], y_range=[-1, 1, 1], x_length=5.2, y_length=2, axis_config={"color": GRIS, "include_ticks": False}).move_to(LEFT * 3.4 + UP * 0.4)
    ax2 = ax1.copy().move_to(RIGHT * 3.4 + UP * 0.4)
    g = ax1.plot(lambda t: np.sin(2 * PI * 1 * t), x_range=[0, 4], color=BLEU, stroke_width=4)
    a = ax2.plot(lambda t: np.sin(2 * PI * 3 * t), x_range=[0, 4], color=ROUGE, stroke_width=4)
    s.play(Create(ax1), Create(ax2))
    s.play(Create(g), run_time=1.5)
    s.play(Write(lbl("son grave : fréquence faible", 28, BLEU).next_to(ax1, DOWN)))
    s.play(Create(a), run_time=1.5)
    s.play(Write(lbl("son aigu : fréquence élevée", 28, ROUGE).next_to(ax2, DOWN)))
    L(s, "La fréquence (en hertz, Hz) est le nombre de vibrations par seconde. L'oreille humaine entend de 20 Hz à 20 000 Hz.", 2.2)


def signal(s):
    em = VGroup(Line(DOWN * 0.8, UP * 0.6, color=WHITE, stroke_width=5), Triangle(color=WHITE).scale(0.25).rotate(PI).move_to(UP * 0.7)).move_to(LEFT * 5)
    rc = VGroup(RoundedRectangle(width=0.6, height=1.1, corner_radius=0.1, color=WHITE), Rectangle(width=0.45, height=0.7, color=TURQ, fill_color=TURQ, fill_opacity=0.3)).move_to(RIGHT * 5)
    s.play(FadeIn(em), FadeIn(rc), Write(lbl("émetteur", 28).next_to(em, DOWN)), Write(lbl("récepteur", 28).next_to(rc, DOWN)))
    ondes_son(s, em.get_top() + RIGHT * 0.2, n=5, color=VIOLET, rmax=9.5, run=3.0)
    s.play(Indicate(rc, color=TURQ))
    L(s, "Un signal (sonore, lumineux, radio) transporte une information de l'émetteur au récepteur.", 2.0)


# ============ circuits ============
def _rect_circuit(w=6, h=3.2, c=ORIGIN):
    P = [c + np.array(p) for p in [(-w / 2, -h / 2, 0), (-w / 2, h / 2, 0), (w / 2, h / 2, 0), (w / 2, -h / 2, 0)]]
    return P


def courant(s, chemin, n=10, run=3.0, color=JAUNE):
    dots = VGroup(*[Dot(chemin.point_from_proportion(i / n), radius=0.06, color=color) for i in range(n)])
    tr = ValueTracker(0)
    for i, d in enumerate(dots):
        d.add_updater(lambda m, i=i: m.move_to(chemin.point_from_proportion(((i / n) + tr.get_value()) % 1)))
    s.add(dots)
    s.play(tr.animate.set_value(1), run_time=run, rate_func=linear)
    return dots, tr


def circuit(s, mode="simple"):
    w, h = 6.4, 3.4
    A, B, C, D = _rect_circuit(w, h, UP * 0.2)
    pile = pile_sym().move_to((A + B) / 2)
    gap = 0.35
    fils = VGroup()
    if mode in ("simple", "serie", "amperemetre", "voltmetre"):
        lamps = [lampe_sym(False)]
        if mode == "serie":
            lamps.append(lampe_sym(False))
        xs = np.linspace(B[0], C[0], len(lamps) + 2)[1:-1]
        for L_, x in zip(lamps, xs):
            L_.move_to([x, B[1], 0])
        inter = VGroup(Dot((A + D) / 2 + LEFT * 0.4, radius=0.06), Dot((A + D) / 2 + RIGHT * 0.4, radius=0.06))
        lev = Line(inter[0].get_center(), inter[1].get_center() + UP * 0.45, color=WHITE, stroke_width=4)
        haut = [pile.get_top()[1], B[1]]
        segs = [Line(A, [A[0], pile.get_bottom()[1], 0]), Line([A[0], pile.get_top()[1], 0], B)]
        xb = [B[0]] + sum([[L_.get_left()[0], L_.get_right()[0]] for L_ in lamps], []) + [C[0]]
        app = None
        if mode == "amperemetre":
            app = appareil("A").move_to([C[0], (C[1] + D[1]) / 2, 0])
        for i in range(0, len(xb), 2):
            segs.append(Line([xb[i], B[1], 0], [xb[i + 1], B[1], 0]))
        if app:
            segs += [Line(C, app.get_top()), Line(app.get_bottom(), D)]
        else:
            segs.append(Line(C, D))
        segs += [Line(D, inter[1].get_center()), Line(inter[0].get_center(), A)]
        fils = VGroup(*segs).set_stroke(WHITE, 3)
        s.play(Create(fils), FadeIn(pile), FadeIn(VGroup(*lamps)), FadeIn(inter), Create(lev), *( [FadeIn(app)] if app else []), run_time=2)
        L(s, "Interrupteur ouvert : le circuit est ouvert, aucun courant ne circule.", 1.0)
        lev2 = Line(inter[0].get_center(), inter[1].get_center(), color=WHITE, stroke_width=4)
        s.play(Transform(lev, lev2))
        chemin = VMobject().set_points_as_corners([A, B, C, D, A])
        on = [lampe_sym(True).move_to(L_) for L_ in lamps]
        s.play(*[Transform(L_, o) for L_, o in zip(lamps, on)])
        dots, tr = courant(s, chemin.reverse_points() if False else chemin, run=2.5)
        L(s, "Interrupteur fermé : le circuit est fermé, le courant circule et " + ("les lampes brillent." if mode == "serie" else "la lampe brille."), 1.4)
        if mode == "amperemetre":
            v = mt(r"I=0{,}25\ \mathrm{A}", size=40, color=TURQ).next_to(app, RIGHT, buff=0.3)
            s.play(Write(v), tr.animate.set_value(2), run_time=2, rate_func=linear)
            L(s, "L'ampèremètre se branche en série, dans la boucle : il mesure l'intensité en ampères (A).", 2.0)
        if mode == "voltmetre":
            L_ = lamps[0]
            V = appareil("V", color=ORANGE).move_to(L_.get_center() + DOWN * 1.3)
            b1 = VGroup(Line(L_.get_left() + LEFT * 0.3, [L_.get_left()[0] - 0.3, V.get_y(), 0]), Line([L_.get_left()[0] - 0.3, V.get_y(), 0], V.get_left()),
                        Line(V.get_right(), [L_.get_right()[0] + 0.3, V.get_y(), 0]), Line([L_.get_right()[0] + 0.3, V.get_y(), 0], L_.get_right() + RIGHT * 0.3)).set_stroke(ORANGE, 3)
            s.play(Create(b1), FadeIn(V), tr.animate.set_value(2), run_time=2, rate_func=linear)
            s.play(Write(mt(r"U=4{,}5\ \mathrm{V}", size=40, color=ORANGE).next_to(V, RIGHT, buff=0.3)))
            L(s, "Le voltmètre se branche en dérivation, aux bornes du dipôle : il mesure la tension en volts (V).", 2.0)
        if mode == "serie":
            L(s, "Circuit en série : une seule boucle, le même courant traverse les deux lampes.", 1.2)
            s.play(lamps[1].animate.shift(UP * 0.8).set_opacity(0.4), *[d.animate.set_opacity(0) for d in dots])
            for d in dots:
                d.clear_updaters()
            s.play(Transform(lamps[0], lampe_sym(False).move_to(lamps[0])))
            L(s, "On dévisse une lampe : la boucle est coupée, l'autre lampe s'éteint aussi.", 2.0)
        else:
            for d in dots:
                d.clear_updaters()
    else:  # dérivation
        A, B, C, D = _rect_circuit(w, h, UP * 0.2)
        M1, M2 = (B + C) / 2 + RIGHT * 0.0, (A + D) / 2
        Lp1 = lampe_sym(True).move_to((B + C) / 2)
        Lp2 = lampe_sym(True).move_to((B + C) / 2 + DOWN * h / 2)
        xg, xd = B[0] + 1.6, C[0] - 1.6
        N1, N2 = np.array([xg, B[1], 0]), np.array([xd, B[1], 0])
        N3, N4 = np.array([xg, B[1] - h / 2, 0]), np.array([xd, B[1] - h / 2, 0])
        segs = [Line(A, [A[0], pile.get_bottom()[1], 0]), Line([A[0], pile.get_top()[1], 0], B), Line(B, N1), Line(N1, Lp1.get_left()), Line(Lp1.get_right(), N2), Line(N2, C), Line(C, D), Line(D, A),
                Line(N1, N3), Line(N3, Lp2.get_left()), Line(Lp2.get_right(), N4), Line(N4, N2)]
        fils = VGroup(*segs).set_stroke(WHITE, 3)
        nd = VGroup(Dot(N1, radius=0.08), Dot(N2, radius=0.08))
        s.play(Create(fils), FadeIn(pile), FadeIn(Lp1), FadeIn(Lp2), FadeIn(nd), run_time=2)
        ch1 = VMobject().set_points_as_corners([A, B, N1, N2, C, D, A])
        ch2 = VMobject().set_points_as_corners([N1, N3, N4, N2])
        d1, t1 = courant(s, ch1, run=0.01)
        d2, t2 = courant(s, ch2, n=5, run=0.01)
        s.play(t1.animate.set_value(2), t2.animate.set_value(2), run_time=3, rate_func=linear)
        L(s, "Circuit en dérivation : deux boucles. Chaque lampe est dans sa propre branche.", 1.0)
        for d in list(d1) + list(d2):
            d.clear_updaters()
        s.play(Lp1.animate.shift(UP * 0.8).set_opacity(0.4), FadeOut(d1), FadeOut(d2))
        ch3 = VMobject().set_points_as_corners([A, B, N1, N3, N4, N2, C, D, A])
        d3, t3 = courant(s, ch3, run=2.5)
        L(s, "On dévisse une lampe : l'autre continue de briller. C'est le montage des prises de la maison.", 2.0)
        for d in d3:
            d.clear_updaters()


# ============ atomes et molécules ============
ATC = {"H": (WHITE, 0.22), "O": (ROUGE, 0.34), "C": ("#444444", 0.36), "N": (BLEU, 0.34), "Cu": (ORANGE, 0.36), "Fe": (GRIS, 0.38), "Na": (VIOLET, 0.36), "Cl": (VERT, 0.36)}


def atome(e):
    c, r = ATC[e]
    b = Circle(radius=r, color=WHITE if e == "C" else c, stroke_width=2, fill_color=c, fill_opacity=1)
    return VGroup(b, Text(e, font="DejaVu Sans", font_size=int(r * 60), color=BLACK if e in ("H", "O", "Cu", "Cl") else WHITE).move_to(b))


GEOM = {"H2O": [("O", (0, 0)), ("H", (-0.42, -0.32)), ("H", (0.42, -0.32))],
        "O2": [("O", (-0.3, 0)), ("O", (0.3, 0))], "H2": [("H", (-0.2, 0)), ("H", (0.2, 0))],
        "CO2": [("C", (0, 0)), ("O", (-0.62, 0)), ("O", (0.62, 0))],
        "CH4": [("C", (0, 0)), ("H", (-0.42, 0.32)), ("H", (0.42, 0.32)), ("H", (-0.42, -0.32)), ("H", (0.42, -0.32))],
        "N2": [("N", (-0.3, 0)), ("N", (0.3, 0))]}


def molecule(f):
    g = VGroup()
    for e, (x, y) in sorted(GEOM[f], key=lambda a: a[0] != "H"):
        g.add(atome(e).move_to([x, y, 0]))
    return g


def molecules(s):
    ms = [("H2O", "eau"), ("O2", "dioxygène"), ("CO2", "dioxyde de carbone"), ("CH4", "méthane")]
    G = VGroup(*[VGroup(molecule(f), ce(f, 36), lbl(n, 26, GRIS)).arrange(DOWN, buff=0.3) for f, n in ms]).arrange(RIGHT, buff=1.0).shift(UP * 0.3)
    for g in G:
        s.play(FadeIn(g[0], scale=0.5), Write(g[1]), FadeIn(g[2]), run_time=1.0)
    L(s, "Une molécule est un assemblage d'atomes. Sa formule indique le nombre de chaque atome.", 1.8)
    s.play(Indicate(G[0][1], color=JAUNE))
    L(s, r"$\ce{H2O}$ : 2 atomes d'hydrogène (H) et 1 atome d'oxygène (O).", 1.8)


def reaction(s, equilibre=True):
    R = VGroup(molecule("CH4"), molecule("O2"), molecule("O2")).arrange(RIGHT, buff=0.5).shift(LEFT * 3.6 + UP * 0.5)
    P = VGroup(molecule("CO2"), molecule("H2O"), molecule("H2O")).arrange(RIGHT, buff=0.5).shift(RIGHT * 3.6 + UP * 0.5)
    fl = Arrow(LEFT * 1.0, RIGHT * 1.0, color=WHITE, buff=0).shift(UP * 0.5)
    s.play(FadeIn(R[0]), FadeIn(R[1]), FadeIn(R[2]) if equilibre else Wait(0.1), GrowArrow(fl))
    eq0 = ce("CH4 + O2 -> CO2 + H2O", 44).move_to(DOWN * 1.6)
    s.play(Write(eq0))
    if equilibre:
        L(s, "On compte les atomes : à gauche 4 H et 2 O ; à droite il faut 2 molécules d'eau…", 1.4)
    # atomes qui se réarrangent
    src = [a for m in R for a in m]
    dst = [a for m in P for a in m]
    def key(a):
        return a[1].text
    srcs = sorted(src, key=key)
    dsts = sorted(dst, key=key)
    s.play(*[ReplacementTransform(a.copy(), b) for a, b in zip(srcs, dsts)], R.animate.set_opacity(0.25), run_time=2.5)
    eq1 = ce("CH4 + 2 O2 -> CO2 + 2 H2O", 44).move_to(DOWN * 1.6)
    s.play(TransformMatchingShapes(eq0, eq1))
    L(s, "Les atomes se réarrangent : rien ne se perd, rien ne se crée. Il y a autant d'atomes de chaque sorte des deux côtés.", 2.2)
    cpt = VGroup(lbl("1 C \\quad 4 H \\quad 4 O", 30, TURQ).next_to(R, DOWN, buff=0.4), lbl("1 C \\quad 4 H \\quad 4 O", 30, TURQ).next_to(P, DOWN, buff=0.4))
    s.play(Write(cpt))
    s.wait(1.5)


def atome_modele(s, ion=False):
    noy = VGroup(*[Dot(radius=0.13, color=ROUGE if i % 2 else GRIS).move_to(0.16 * np.array([np.cos(i * 2.4), np.sin(i * 2.4), 0]) * (1 + i % 3) / 2) for i in range(12)]).shift(UP * 0.2)
    orb = [Ellipse(width=4.2, height=1.6, color=GRIS, stroke_width=2).rotate(a).move_to(noy) for a in (0, PI / 3, -PI / 3)]
    s.play(FadeIn(noy, scale=0.3), *[Create(o) for o in orb])
    es = VGroup(*[Dot(o.point_from_proportion(0.3 * k), radius=0.1, color=BLEU) for k, o in enumerate(orb)])
    trk = ValueTracker(0)
    for k, (e, o) in enumerate(zip(es, orb)):
        e.add_updater(lambda m, k=k, o=o: m.move_to(o.point_from_proportion((0.3 * k + trk.get_value() * (1 + 0.2 * k)) % 1)))
    s.add(es)
    s.play(Write(lbl("noyau : protons $(+)$ et neutrons", 28, ROUGE).next_to(noy, DOWN, buff=1.2)), Write(lbl("électrons ($-$)", 28, BLEU).move_to(RIGHT * 3.6 + UP * 1.6)), trk.animate.set_value(1.5), run_time=3, rate_func=linear)
    L(s, "L'atome est électriquement neutre : autant de charges + dans le noyau que d'électrons autour.", 1.0)
    s.play(trk.animate.set_value(3), run_time=3, rate_func=linear)
    if ion:
        e = es[2]
        e.clear_updaters()
        s.play(e.animate.move_to(RIGHT * 6 + UP * 2.5), trk.animate.set_value(4), run_time=2, rate_func=linear)
        q = mt("+", size=60, color=JAUNE).next_to(noy, UR, buff=0.2)
        s.play(Write(q))
        L(s, r"Il perd un électron : il devient un ion positif, par exemple $\ce{Na+}$. S'il en gagne, c'est un ion négatif, comme $\ce{Cl-}$.", 2.0)
    for e in es:
        e.clear_updaters()


def tableau(s):
    el = [["H", "", "", "", "", "", "", "He"], ["Li", "Be", "B", "C", "N", "O", "F", "Ne"], ["Na", "Mg", "Al", "Si", "P", "S", "Cl", "Ar"]]
    G = VGroup()
    for i, r in enumerate(el):
        for j, e in enumerate(r):
            if e:
                c = Square(side_length=0.9, color=BLEU if e in ("C", "H", "O", "N") else GRIS, stroke_width=2, fill_color=BLEU, fill_opacity=0.15 if e in ("C", "H", "O", "N") else 0)
                G.add(VGroup(c, Text(e, font="DejaVu Sans", font_size=26)).move_to([-3.5 + j * 1.0, 1.4 - i * 1.0, 0]))
    s.play(LaggedStart(*[FadeIn(g, scale=0.6) for g in G], lag_ratio=0.05), run_time=2)
    L(s, "Il existe une centaine d'éléments chimiques, rangés dans le tableau périodique. Chacun a un symbole.", 2.0)
    L(s, "Hydrogène, carbone, azote, oxygène : les atomes les plus courants dans le vivant.", 1.6)


# ============ masse volumique, flottaison ============
def masse_volumique(s):
    cubes = [("bois", MARRON, 0.6), ("eau", EAU, 1.0), ("fer", GRIS, 7.9)]
    G = VGroup()
    for k, (n, c, rho) in enumerate(cubes):
        cu = Square(side_length=1.2, color=c, fill_color=c, fill_opacity=0.6)
        G.add(VGroup(cu, lbl(n, 30).next_to(cu, DOWN), mt(rf"1\ \mathrm{{cm^3}} \to {str(rho).replace('.', '{,}')}\ \mathrm{{g}}", size=32).next_to(cu, UP)))
    G.arrange(RIGHT, buff=1.6).shift(DOWN * 0.2)
    for g in G:
        s.play(FadeIn(g[0]), Write(g[1]), Write(g[2]))
    L(s, "Même volume, masses différentes : chaque matière a sa masse volumique.", 1.6)
    f = mt(r"\rho=\frac{m}{V}", size=52, color=JAUNE).to_edge(UP, buff=1.0)
    s.play(Write(f))
    L(s, r"$\rho_{\text{fer}} = 7{,}9\ \mathrm{g/cm^3}$ : un centimètre cube de fer a une masse de 7,9 g.", 1.8)


def flottaison(s):
    b = becher(5.0, 3.2, lvl=0.62, op=0.3).shift(DOWN * 0.3)
    s.play(FadeIn(b))
    surf = b[1].get_top()[1]
    bois = Square(side_length=0.7, color=MARRON, fill_color=MARRON, fill_opacity=0.9).move_to([-1.4, 2.2, 0])
    fer = Square(side_length=0.6, color=GRIS, fill_color=GRIS, fill_opacity=0.9).move_to([1.4, 2.2, 0])
    s.play(FadeIn(bois), FadeIn(fer))
    s.play(bois.animate.move_to([-1.4, surf + 0.1, 0]), fer.animate.move_to([1.4, b.get_bottom()[1] + 0.35, 0]), run_time=2, rate_func=rate_functions.ease_out_bounce)
    s.play(Write(VGroup(lbl("bois", 30, MARRON), lbl(r"$\rho < \rho_{\text{eau}}$", 30, MARRON), lbl("il flotte", 30, MARRON)).arrange(DOWN, buff=0.15).move_to([-4.9, 0.6, 0])),
           Write(VGroup(lbl("fer", 30, WHITE), lbl(r"$\rho > \rho_{\text{eau}}$", 30, WHITE), lbl("il coule", 30, WHITE)).arrange(DOWN, buff=0.15).move_to([4.9, -0.6, 0])))
    L(s, r"Un objet flotte si sa masse volumique est plus petite que celle du liquide ($1\ \mathrm{g/cm^3}$ pour l'eau).", 2.2)


# ============ pH, ions, tests ============
def echelle_ph(s, dilution=False):
    cols = ["#E53935", "#F4511E", "#FB8C00", "#FDD835", "#C0CA33", "#7CB342", "#43A047", "#00897B", "#039BE5", "#1E88E5", "#3949AB", "#5E35B1", "#8E24AA", "#6A1B9A", "#4A148C"]
    bar = VGroup(*[Rectangle(width=0.8, height=0.6, stroke_width=0, fill_color=c, fill_opacity=0.9) for c in cols[:14]]).arrange(RIGHT, buff=0).shift(UP * 0.3)
    nums = VGroup(*[mt(str(i), size=26).next_to(bar[i].get_corner(DL), DOWN, buff=0.12) for i in range(14)] + [mt("14", size=26).next_to(bar[13].get_corner(DR), DOWN, buff=0.12)])
    s.play(FadeIn(bar, lag_ratio=0.1), Write(nums), run_time=1.6)
    br = [Brace(bar[0:7], UP), Brace(bar[7:14], UP)]
    s.play(FadeIn(br[0]), Write(lbl("acide", 30, ROUGE).next_to(br[0], UP)), FadeIn(br[1]), Write(lbl("basique", 30, VIOLET).next_to(br[1], UP)))
    x7 = bar[6].get_right()
    s.play(Create(DashedLine(x7 + UP * 0.6, x7 + DOWN * 0.9, color=WHITE)), Write(lbl("neutre", 28).next_to(x7 + DOWN * 1.2, DOWN, buff=0.05)))
    ex = [("citron", 2.3), ("eau pure", 7), ("savon", 10)]
    for n, p in ex:
        x = bar.get_left()[0] + 0.8 * p
        a = Arrow([x, -1.9, 0], [x, -0.05, 0], buff=0, color=JAUNE, stroke_width=4) if n != "eau pure" else None
        if a:
            s.play(GrowArrow(a), Write(lbl(n, 28, JAUNE).next_to(a, DOWN, buff=0.1)), run_time=0.8)
    L(s, "pH < 7 : solution acide ; pH = 7 : neutre ; pH > 7 : basique. On le mesure au papier pH ou au pH-mètre.", 2.0)
    if dilution:
        cur = Triangle(color=WHITE, fill_color=WHITE, fill_opacity=1).scale(0.18).rotate(PI).next_to([bar.get_left()[0] + 0.8 * 2, 0.6, 0], UP, buff=0.0)
        s.play(FadeIn(cur))
        s.play(cur.animate.set_x(bar.get_left()[0] + 0.8 * 5.5), run_time=2.5)
        L(s, "Si on dilue un acide avec de l'eau, son pH augmente et se rapproche de 7 : il est moins acide.", 2.0)


def dilution_ions(s):
    b1 = becher(1.8, 2.4, lvl=0.4).shift(LEFT * 3.5 + DOWN * 0.3)
    b2 = becher(1.8, 2.4, lvl=0.85).shift(RIGHT * 3.5 + DOWN * 0.3)
    z1, z2 = b1[1], b2[1]
    def ions(z, seed):
        rng = np.random.default_rng(seed)
        c = z.get_center()
        return VGroup(*[mt(r"\mathrm{H^+}", size=22, color=ROUGE).move_to(c + np.array([rng.uniform(-0.7, 0.7), rng.uniform(-z.height / 2 + 0.12, z.height / 2 - 0.12), 0])) for _ in range(10)])
    i1 = ions(z1, 1)
    s.play(FadeIn(b1), FadeIn(i1))
    L(s, r"Une solution acide contient beaucoup d'ions hydrogène $\ce{H+}$.", 1.0)
    s.play(FadeIn(b2), Create(Arrow(LEFT * 1.6, RIGHT * 1.6, color=WHITE)), Write(lbl("+ eau", 28, EAU).move_to(UP * 0.4)))
    s.play(ReplacementTransform(i1.copy(), ions(z2, 2)), run_time=2)
    L(s, "On ajoute de l'eau : les ions sont plus dispersés, la solution est moins acide, son pH se rapproche de 7.", 2.2)


def tests_tubes(s, tests):
    """tests = [(couleur avant, couleur après, réactif, résultat)]"""
    G = VGroup()
    for k, (c0, c1, r, res) in enumerate(tests):
        t = tube(3.0, 0.9, lvl=0.45, liq=c0, op=0.5)
        G.add(VGroup(t, lbl(r, 30).next_to(t, UP, buff=0.3), lbl(res, 30, c1).next_to(t, DOWN, buff=0.3)))
    G.arrange(RIGHT, buff=1.5).shift(DOWN * 0.1)
    largeur(G, 12.5)
    for g in G:
        s.play(Create(g[0][:3]), FadeIn(g[0][3]), Write(g[1]), run_time=0.8)
    for g, (c0, c1, r, res) in zip(G, tests):
        gt = Dot(g[0].get_top() + UP * 0.2, radius=0.08, color=WHITE)
        s.play(gt.animate.move_to(g[0][3].get_top()), run_time=0.5)
        s.play(FadeOut(gt), g[0][3].animate.set_fill(c1, 0.85), Write(g[2]), run_time=0.9)
    s.wait(1.0)


def bulles(s):
    t = tube(3.0, 0.9, lvl=0.6, liq="#B0BEC5", op=0.35).shift(LEFT * 2)
    clou = Rectangle(width=0.12, height=1.0, color=GRIS, fill_color=GRIS, fill_opacity=1).move_to(t.get_bottom() + UP * 0.7)
    s.play(Create(t[:3]), FadeIn(t[3]), FadeIn(clou), Write(VGroup(lbl("acide chlorhydrique", 30), lbl("+ clou en fer", 30)).arrange(DOWN, buff=0.15).next_to(t, LEFT, buff=0.6)))
    rng = np.random.default_rng(3)
    bb = VGroup(*[Circle(radius=0.08, color=WHITE, stroke_width=3).move_to(clou.get_center() + np.array([rng.uniform(-0.1, 0.1), rng.uniform(-0.4, 0.4), 0])) for _ in range(18)])
    s.play(LaggedStart(*[b.animate(rate_func=linear).shift(UP * rng.uniform(0.9, 1.4)).set_opacity(0) for b in bb], lag_ratio=0.1), run_time=3.5)
    L(s, "Des bulles de gaz apparaissent : c'est du dihydrogène.", 1.0)
    fl = VGroup(Triangle(color=ORANGE, fill_color=ORANGE, fill_opacity=0.8).scale(0.25), Line(DOWN * 0.2, DOWN * 0.9, color=MARRON, stroke_width=6)).next_to(t, UP, buff=0.0).shift(RIGHT * 0.0)
    s.play(FadeIn(fl))
    s.play(Flash(fl[0], color=JAUNE, line_length=0.4, num_lines=10), Write(lbl("« pop » !", 40, JAUNE).next_to(t, RIGHT, buff=1.0)))
    L(s, "Test du dihydrogène : une flamme approchée produit une petite détonation.", 1.8)


# ============ forces ============
def force_fleche(s):
    sol = Line(LEFT * 6, RIGHT * 6, color=GRIS).shift(DOWN * 1.2)
    caisse = Square(side_length=1.4, color=ORANGE, fill_color=ORANGE, fill_opacity=0.3).next_to(sol, UP, buff=0).shift(LEFT * 1.5)
    s.play(Create(sol), FadeIn(caisse))
    A = caisse.get_right() + LEFT * 0.0
    p = Dot(A, color=JAUNE)
    s.play(FadeIn(p), Write(lbl("point d'application", 28, JAUNE).next_to(sol, DOWN, buff=0.25).set_x(A[0])), Create(DashedLine(A, [A[0], sol.get_y(), 0], color=JAUNE)))
    d = DashedLine(A + LEFT * 4.5, A + RIGHT * 5, color=GRIS)
    s.play(Create(d), Write(lbl("direction", 26, GRIS).next_to(d.get_end(), UP)))
    f = Arrow(A, A + RIGHT * 3, buff=0, color=JAUNE, stroke_width=7)
    s.play(GrowArrow(f), Write(lbl("sens", 26, JAUNE).next_to(f.get_end(), UP)))
    ec = VGroup(Line(LEFT * 0.5, RIGHT * 0.5, color=WHITE), lbl("1 cm $\\leftrightarrow$ 10 N", 26)).arrange(RIGHT).to_corner(DR, buff=1.2).shift(UP * 0.2)
    s.play(FadeIn(ec), Write(mt(r"F=30\ \mathrm{N}", size=40, color=JAUNE).next_to(f, UP, buff=0.4)))
    L(s, "Une force se représente par une flèche : point d'application, direction, sens et longueur proportionnelle à la valeur.", 2.2)


def actions(s):
    m = VGroup(Rectangle(width=0.7, height=1.2, color=ROUGE, fill_color=ROUGE, fill_opacity=0.6), Rectangle(width=0.7, height=1.2, color=BLEU, fill_color=BLEU, fill_opacity=0.6)).arrange(RIGHT, buff=0).move_to(RIGHT * 1.5 + UP * 0.3)
    clou = VGroup(Line(UP * 0.4, DOWN * 0.4, color=GRIS, stroke_width=6), Line(LEFT * 0.15, RIGHT * 0.15, color=GRIS, stroke_width=6).shift(UP * 0.4)).move_to(RIGHT * 4.5 + UP * 0.3)
    main = VGroup(RoundedRectangle(width=0.9, height=0.6, corner_radius=0.2, color=ROSE, fill_color=ROSE, fill_opacity=0.4)).move_to(LEFT * 6 + UP * 0.3)
    ballon = Circle(radius=0.4, color=WHITE, fill_color=WHITE, fill_opacity=0.3).move_to(LEFT * 4.7 + UP * 0.3)
    s.play(FadeIn(main), FadeIn(ballon), Write(lbl("contact", 30, ROSE).move_to(LEFT * 5 + UP * 1.6)))
    s.play(main.animate.shift(RIGHT * 0.5), run_time=0.4)
    s.play(ballon.animate.shift(RIGHT * 2.0), main.animate.shift(LEFT * 0.3), run_time=0.8)
    s.play(FadeIn(m), FadeIn(clou), Write(lbl("à distance", 30, BLEU).move_to(RIGHT * 3 + UP * 1.6)))
    s.play(clou.animate.next_to(m, RIGHT, buff=0.05), run_time=1.2, rate_func=rate_functions.ease_in_quad)
    L(s, "La main touche le ballon : action de contact. L'aimant attire le clou sans le toucher : action à distance.", 2.0)


def poids(s):
    sup = Line(LEFT * 1.5, RIGHT * 1.5, color=WHITE, stroke_width=6).shift(UP * 2.3)
    def ressort(l):
        n = 10
        pts = [UP * 2.3] + [np.array([0.25 * (1 if i % 2 else -1), 2.3 - l * (i + 0.5) / n, 0]) for i in range(n)] + [np.array([0, 2.3 - l, 0])]
        return VMobject(color=GRIS, stroke_width=3).set_points_as_corners(pts)
    r = ressort(1.2)
    ms = Square(side_length=0.8, color=ORANGE, fill_color=ORANGE, fill_opacity=0.5).next_to(r.get_end(), DOWN, buff=0)
    s.play(Create(sup), Create(r))
    s.play(FadeIn(ms), Transform(r, ressort(2.2)), ms.animate.shift(DOWN * 1.0))
    P = Arrow(ms.get_center(), ms.get_center() + DOWN * 1.6, buff=0, color=JAUNE, stroke_width=7)
    s.play(GrowArrow(P), Write(mt(r"\vec P", size=40, color=JAUNE).next_to(P, RIGHT)))
    s.play(Write(mt(r"m=1\ \mathrm{kg}", size=38).move_to(RIGHT * 3.5 + UP * 1.2)), Write(mt(r"P=m\times g=1\times 9{,}8=9{,}8\ \mathrm{N}", size=38, color=JAUNE).move_to(RIGHT * 3.5 + UP * 0.3)))
    L(s, r"Le dynamomètre mesure le poids en newtons. Sur Terre, $g \approx 9{,}8$ N/kg ; sur la Lune, $g \approx 1{,}6$ N/kg.", 2.2)


def gravitation(s):
    T = Circle(radius=0.8, color=BLEU, fill_color=BLEU, fill_opacity=0.8).move_to(LEFT * 3)
    Lu = Circle(radius=0.3, color=GRIS, fill_color=GRIS, fill_opacity=0.9).move_to(RIGHT * 1.0)
    s.play(FadeIn(T), FadeIn(Lu), Write(lbl("Terre", 28).next_to(T, DOWN)))
    def fl():
        d = np.linalg.norm(Lu.get_center() - T.get_center())
        k = 14.0 / d ** 2
        u = (Lu.get_center() - T.get_center()) / d
        return VGroup(Arrow(T.get_center() + u * 0.8, T.get_center() + u * (0.8 + k), buff=0, color=JAUNE, stroke_width=7, max_tip_length_to_length_ratio=0.3),
                      Arrow(Lu.get_center() - u * 0.3, Lu.get_center() - u * (0.3 + k), buff=0, color=JAUNE, stroke_width=7, max_tip_length_to_length_ratio=0.3))
    F = always_redraw(fl)
    s.play(FadeIn(F))
    L(s, "Deux objets qui ont une masse s'attirent : c'est l'interaction gravitationnelle.", 1.0)
    s.play(Lu.animate.move_to(RIGHT * 4.5), run_time=2.5)
    L(s, "Plus ils sont éloignés, plus l'attraction est faible.", 1.6)
    F.clear_updaters()


# ============ énergie mécanique et électrique ============
def energie_cin(s):
    ax, lx, ly = s.axes([0, 4, 1], [0, 16, 4], xl=6, yl=3.8, xlab="v", ylab="E_c", pos=LEFT * 2.5 + DOWN * 0.1, nums=True)
    s.play(Create(ax), Write(lx), Write(ly))
    c = ax.plot(lambda v: v * v, x_range=[0, 4], color=JAUNE, stroke_width=5)
    s.play(Create(c), run_time=1.5)
    p1, p2 = Dot(ax.c2p(1, 1), color=TURQ), Dot(ax.c2p(2, 4), color=ROUGE)
    s.play(FadeIn(p1), FadeIn(p2))
    s.play(Write(lbl("$v$ doublée", 30, ROUGE).move_to(RIGHT * 3.5 + UP * 1.0)), Write(lbl("$E_c$ multipliée par 4", 30, ROUGE).move_to(RIGHT * 3.5 + UP * 0.3)))
    L(s, "L'énergie cinétique dépend du carré de la vitesse : à vitesse double, énergie quatre fois plus grande… et freinage bien plus long.", 2.4)


def energie_chute(s):
    sol = Line(LEFT * 5, RIGHT * 1, color=GRIS).shift(DOWN * 2.2)
    b = Circle(radius=0.3, color=ORANGE, fill_color=ORANGE, fill_opacity=0.8).move_to(LEFT * 2 + UP * 2.0)
    s.play(Create(sol), FadeIn(b))
    h = ValueTracker(1.0)
    base = RIGHT * 3 + DOWN * 2.2
    def bars():
        x = h.get_value()
        ep = Rectangle(width=0.8, height=max(3.6 * x, 0.01), stroke_width=0, fill_color=BLEU, fill_opacity=0.8).move_to(base + UP * 1.8 * x, aligned_edge=DOWN).align_to(base, DOWN).set_x(base[0])
        ec = Rectangle(width=0.8, height=max(3.6 * (1 - x), 0.01), stroke_width=0, fill_color=ROUGE, fill_opacity=0.8).align_to(base, DOWN).set_x(base[0] + 1.2)
        return VGroup(ep, ec)
    B = always_redraw(bars)
    lb = VGroup(lbl("$E_p$", 30, BLEU).move_to(base + DOWN * 0.35), lbl("$E_c$", 30, ROUGE).move_to(base + DOWN * 0.35 + RIGHT * 1.2))
    s.play(FadeIn(B), Write(lb))
    L(s, "En haut, la balle a de l'énergie de position et presque pas d'énergie cinétique.", 0.8)
    s.play(b.animate.move_to(LEFT * 2 + DOWN * 1.9), h.animate.set_value(0.0), run_time=2.2, rate_func=rate_functions.ease_in_quad)
    L(s, "En tombant, l'énergie de position se convertit en énergie cinétique.", 1.8)
    B.clear_updaters()


def ohm(s):
    ax, lx, ly = s.axes([0, 0.5, 0.1], [0, 12, 2], xl=6.5, yl=4, xlab=r"I\ (\mathrm{A})", ylab=r"U\ (\mathrm{V})", pos=LEFT * 1.5 + DOWN * 0.1)
    gx = VGroup(*[mt(rf"0{{,}}{k}", size=26).next_to(ax.c2p(k / 10, 0), DOWN, buff=0.15) for k in range(1, 6)])
    gy = VGroup(*[mt(str(u), size=26).next_to(ax.c2p(0, u), LEFT, buff=0.15) for u in range(2, 12, 2)])
    s.play(Create(ax), Write(lx), Write(ly), FadeIn(gx), FadeIn(gy))
    pts = [(0.1, 2), (0.2, 4), (0.3, 6), (0.4, 8), (0.5, 10)]
    D = VGroup(*[Dot(ax.c2p(i, u), color=TURQ) for i, u in pts])
    s.play(LaggedStart(*[FadeIn(d, scale=2) for d in D], lag_ratio=0.2))
    c = ax.plot(lambda i: 20 * i, x_range=[0, 0.5], color=JAUNE, stroke_width=4)
    s.play(Create(c))
    s.play(Write(mt(r"U=R\times I", size=44, color=JAUNE).move_to(RIGHT * 4.5 + UP * 1.4)), Write(mt(r"R=\frac{10}{0{,}5}=20\ \Omega", size=40).move_to(RIGHT * 4.5 + UP * 0.2)))
    L(s, "Les points sont alignés sur une droite qui passe par l'origine : U est proportionnelle à I.", 2.0)


def puissance(s):
    apps = [("lampe LED", 10), ("ordinateur", 60), ("four", 2500)]
    mx = 2500
    G = VGroup()
    for k, (n, p) in enumerate(apps):
        w = max(8.0 * np.log10(p) / np.log10(mx), 0.3)
        r = Rectangle(width=w, height=0.6, stroke_width=0, fill_color=[TURQ, BLEU, ROUGE][k], fill_opacity=0.8)
        G.add(VGroup(lbl(n, 28).set_width(2.2) if lbl(n, 28).width > 2.2 else lbl(n, 28), r, mt(rf"{p}\ \mathrm{{W}}", size=30)))
    for k, g in enumerate(G):
        g[0].move_to([-4.8, 1.2 - 1.2 * k, 0])
        g[1].move_to([-3.4, 1.2 - 1.2 * k, 0], aligned_edge=LEFT)
        g[2].next_to(g[1], RIGHT)
        s.play(Write(g[0]), GrowFromEdge(g[1], LEFT), Write(g[2]), run_time=1.0)
    L(s, "La puissance (en watts, W) indique l'énergie consommée chaque seconde. (barres non proportionnelles)", 2.0)


# ============ Univers ============
def annee_lumiere(s):
    l = Line(LEFT * 6, RIGHT * 6, color=GRIS).shift(DOWN * 0.4)
    ph = Dot(l.get_start(), color=JAUNE, radius=0.12)
    s.play(Create(l), FadeIn(ph))
    hor = DecimalNumber(0, num_decimal_places=0, font_size=40, color=TURQ, unit=r"\ \text{jours}").move_to(UP * 1.6)
    s.play(FadeIn(hor))
    s.play(ph.animate.move_to(l.get_end()), ChangeDecimalToValue(hor, 365), run_time=3.5, rate_func=linear)
    br = Brace(l, DOWN)
    s.play(FadeIn(br), Write(lbl(r"1 année-lumière $\approx 9\,500$ milliards de km", 30, JAUNE).next_to(br, DOWN)))
    L(s, "L'année-lumière est une distance : celle que parcourt la lumière en un an. L'étoile la plus proche est à 4,2 al.", 2.2)


def etoile(s):
    e = soleil(1.0, ORANGE).move_to(LEFT * 3)
    s.play(FadeIn(e, scale=0.5))
    eq = VGroup(atome("H"), mt("+", size=40), atome("H"), mt(r"\to", size=44), Circle(radius=0.3, color=JAUNE, fill_color=JAUNE, fill_opacity=0.9)).arrange(RIGHT, buff=0.3).move_to(RIGHT * 2.8 + UP * 0.4)
    s.play(FadeIn(eq[:3]), Write(eq[3]))
    s.play(ReplacementTransform(VGroup(eq[0].copy(), eq[2].copy()), eq[4]), Flash(eq[4], color=JAUNE))
    s.play(Write(lbl("hélium, carbone, oxygène…", 28, JAUNE).next_to(eq, DOWN, buff=0.4)))
    L(s, "Dans les étoiles, des noyaux légers fusionnent : c'est là que se sont formés les éléments qui nous constituent.", 2.2)


# ============ maths ============
def produit_croix(s):
    T = VGroup(*[Rectangle(width=1.6, height=0.9, color=GRIS) for _ in range(4)]).arrange_in_grid(2, 2, buff=0).shift(LEFT * 2)
    v = [mt("3", size=44), mt("5", size=44), mt("6", size=44), mt("x", size=44, color=JAUNE)]
    for c, m in zip(T, v):
        m.move_to(c)
    s.play(Create(T), *[Write(m) for m in v])
    d = Line(v[1].get_center(), v[2].get_center(), color=TURQ, stroke_width=5)
    s.play(Create(d))
    r = mt(r"x=\frac{5\times 6}{3}=10", size=48, color=JAUNE).move_to(RIGHT * 3 + UP * 0.0)
    s.play(Write(r))
    L(s, "On multiplie les deux nombres en diagonale, puis on divise par le troisième.", 1.8)


def conversion(s):
    us = ["km", "hm", "dam", "m", "dm", "cm", "mm"]
    T = VGroup(*[Rectangle(width=1.3, height=0.8, color=GRIS) for _ in us]).arrange(RIGHT, buff=0).shift(UP * 0.8)
    H = VGroup(*[mt(r"\mathrm{" + u + "}", size=32).move_to(c) for u, c in zip(us, T)])
    s.play(Create(T), Write(H))
    D = VGroup(*[Rectangle(width=1.3, height=0.8, color=GRIS) for _ in us]).arrange(RIGHT, buff=0).next_to(T, DOWN, buff=0)
    s.play(Create(D))
    ch = [mt(x, size=40, color=JAUNE).move_to(D[i]) for i, x in [(1, "2"), (2, "5"), (3, "0")]]
    s.play(*[Write(c) for c in ch])
    L(s, "2,5 hm : on place le chiffre des unités dans la colonne hm.", 1.2)
    z = [mt("0", size=40, color=TURQ).move_to(D[i]) for i in (4, 5)]
    s.play(*[Write(c) for c in z])
    r = mt(r"2{,}5\ \mathrm{hm}=250\ \mathrm{m}=25\,000\ \mathrm{cm}", size=42, color=JAUNE).move_to(DOWN * 1.6)
    s.play(Write(r))
    L(s, "Chaque colonne vers la droite multiplie par 10. On complète avec des zéros.", 1.8)


def corps_pur(s):
    def boite(x, melange, seed):
        rng = np.random.default_rng(seed)
        b = Rectangle(width=4.2, height=3.0, color=GRIS).move_to([x, 0.1, 0])
        ms = VGroup()
        for i in range(9):
            m = molecule("H2O").scale(0.7).move_to(b.get_center() + np.array([-1.4 + 1.4 * (i % 3) + rng.uniform(-0.2, 0.2), -0.9 + 0.9 * (i // 3) + rng.uniform(-0.15, 0.15), 0]))
            ms.add(m)
        if melange:
            for k in range(4):
                ms[2 * k + 1].become(VGroup(atome("Na").scale(0.7), atome("Cl").scale(0.7).shift(RIGHT * 0.5)).move_to(ms[2 * k + 1]))
        return VGroup(b, ms)
    A, B = boite(-3.3, False, 1), boite(3.3, True, 2)
    s.play(FadeIn(A), Write(lbl("eau distillée : corps pur", 30, TURQ).next_to(A, DOWN)))
    L(s, "Un corps pur ne contient qu'une seule espèce chimique : ici, uniquement des molécules d'eau.", 1.4)
    s.play(FadeIn(B), Write(lbl("eau salée : mélange", 30, ORANGE).next_to(B, DOWN)))
    L(s, "Un mélange contient plusieurs espèces chimiques : de l'eau et du sel dissous.", 1.8)


def deformation(s):
    sup = Line(UP * 1.0, DOWN * 1.6, color=WHITE, stroke_width=6).shift(LEFT * 5)
    def ressort(l):
        n = 12
        pts = [sup.get_center() + RIGHT * 0] + [np.array([-5 + l * (i + 0.5) / n, 0.25 * (1 if i % 2 else -1) - 0.3, 0]) for i in range(n)] + [np.array([-5 + l, -0.3, 0])]
        pts[0] = np.array([-5, -0.3, 0])
        return VMobject(color=GRIS, stroke_width=3).set_points_as_corners(pts)
    r = ressort(3.0)
    main = RoundedRectangle(width=0.5, height=0.9, corner_radius=0.2, color=ROSE, fill_color=ROSE, fill_opacity=0.4).next_to(r.get_end(), RIGHT, buff=0)
    s.play(Create(sup), Create(r), FadeIn(main))
    s.play(Transform(r, ressort(1.8)), main.animate.shift(LEFT * 1.2), run_time=1.2)
    L(s, "La main pousse le ressort : l'action le déforme.", 1.0)
    s.play(Transform(r, ressort(3.0)), main.animate.shift(RIGHT * 1.2), run_time=0.8)
    b = Dot(RIGHT * 0.5 + UP * 1.5, radius=0.18, color=ORANGE)
    tr = TracedPath(b.get_center, stroke_color=ORANGE, stroke_width=3)
    s.add(tr)
    s.play(FadeIn(b))
    s.play(b.animate.move_to(RIGHT * 2.5 + UP * 1.5), run_time=0.8, rate_func=linear)
    s.play(MoveAlongPath(b, ArcBetweenPoints(RIGHT * 2.5 + UP * 1.5, RIGHT * 5 + DOWN * 1.0, angle=-PI / 3)), run_time=1.2, rate_func=linear)
    L(s, "Une action peut aussi modifier le mouvement d'un objet : changer sa vitesse ou sa direction.", 1.8)


def cascade(*fs):
    """Plusieurs animations à la suite, en effaçant entre elles (le titre est remis)."""
    def run(s):
        for k, f in enumerate(fs):
            if k:
                s.efface()
                s._titre = None
                s.titre_haut(s.TITRE)
            f(s)
    return run


P = lambda f, *a, **k: (lambda s: f(s, *a, **k))
ions3 = [("#81D4FA", BLEU, "ion cuivre + soude", "précipité bleu"), ("#C5E1A5", VERT, "ion fer II + soude", "précipité vert"), ("#FFE082", MARRON, "ion fer III + soude", "précipité rouille")]
tests2 = [("#EEEEEE", BLEU, "sulfate de cuivre anhydre + eau", "devient bleu"), ("#E0F7FA", "#CCCCCC", r"eau de chaux + $\ce{CO2}$", "se trouble")]
VIS = {
    "K601V1": etats3, "K601V2": balance, "K601V3": eprouvette, "K602V1": dissolution, "K602V2": melanges, "K602V3": filtration,
    "K603V1": conversion, "K603V2": vitesse_route, "K603V3": cascade(trajectoires, chrono),
    "K604V1": P(chaine, [("Prise", ORANGE), ("Radiateur", BLEU), ("Chaleur", ROUGE)], ["électrique", "thermique"], leg="Pour se chauffer, on utilise de l'énergie : ici, l'électricité devient chaleur."),
    "K604V2": P(tri, ["Renouvelables", "Non renouvelables"], [("Soleil", 0), ("Pétrole", 1), ("Vent", 0), ("Charbon", 1), ("Eau qui coule", 0), ("Gaz", 1)]),
    "K604V3": P(chaine, [("Pile", ORANGE), ("Lampe", BLEU), ("Lumière", JAUNE)], ["électrique", "lumineuse"], perte=(1, "chaleur (perdue)"), leg="Lampe de poche : l'énergie chimique de la pile devient électrique, puis lumineuse. Une partie part en chaleur."),
    "K605V1": P(lampe_rayons, voir=True), "K605V2": cascade(lampe_rayons, P(lampe_rayons, ombre=True)), "K605V3": P(son_vibration, True),
    "K501V1": etats3, "K501V2": changements, "K502V1": melanges, "K502V2": corps_pur, "K502V3": P(tests_tubes, tests2),
    "K503V1": dissolution, "K503V2": P(dissolution, pesee=True), "K503V3": P(dissolution, sature=True), "K504V1": melanges, "K504V2": P(filtration, True), "K504V3": distillation,
    "K505V2": vitesse_route, "K505V3": chrono,
    "K506V1": P(tri, ["Renouvelables", "Non renouvelables"], [("Soleil", 0), ("Uranium", 1), ("Vent", 0), ("Pétrole", 1)]),
    "K506V2": P(chaine, [("Vent", BLEU), ("Éolienne", TURQ), ("Lampe", JAUNE)], ["mouvement", "électrique"], perte=(1, "chaleur"), leg="L'éolienne convertit l'énergie de mouvement du vent en énergie électrique."),
    "K506V3": P(tri, ["Renouvelables", "Non renouvelables"], [("Biomasse", 0), ("Gaz naturel", 1), ("Géothermie", 0), ("Charbon", 1), ("Barrage", 0)]),
    "K507V1": circuit, "K507V2": P(circuit, "serie"), "K507V3": P(circuit, "derivation"),
    "K508V1": lampe_rayons, "K508V2": P(lampe_rayons, voir=True), "K508V3": cascade(P(lampe_rayons, ombre=True), lumiere_vitesse),
    "K401V1": corps_pur, "K401V2": molecules, "K401V3": etats3, "K402V1": changements, "K402V2": reaction,
    "K403V2": masse_volumique, "K403V3": flottaison, "K404V1": dissolution, "K404V2": echelle_ph, "K404V3": cascade(dilution_ions, P(echelle_ph, True)),
    "K405V1": vitesse_route, "K405V2": relativite, "K405V3": P(vitesse_route, 100, 10, "m", "s"),
    "K406V1": deformation, "K406V2": actions, "K406V3": force_fleche,
    "K407V1": P(circuit, "derivation"), "K407V2": P(circuit, "amperemetre"), "K407V3": P(circuit, "voltmetre"),
    "K408V1": son_vibration, "K408V2": orage, "K408V3": frequences,
    "K301V1": molecules, "K301V2": atome_modele, "K301V3": P(atome_modele, True), "K302V1": echelle_ph, "K302V2": P(tests_tubes, ions3), "K302V3": bulles,
    "K303V1": tableau, "K303V2": etoile, "K303V3": annee_lumiere, "K304V1": force_fleche, "K304V2": poids, "K304V3": gravitation,
    "K305V2": energie_cin, "K305V3": energie_chute, "K306V1": P(circuit, "voltmetre"), "K306V3": ohm, "K307V1": ohm, "K307V2": puissance,
    "K307V3": P(chaine, [("Réseau", ORANGE), ("Four", ROUGE), ("Chaleur", ROUGE)], ["électrique", "thermique"], leg="Un four de 2 500 W qui fonctionne 2 h consomme 5 kWh."),
    "K308V1": orage, "K308V2": signal, "K308V3": frequences, "KM01V2": produit_croix, "KM02V1": conversion,
}
