# ============================================================
# VERSION EXPLIQUÉE : bandeau d'explications pas à pas en bas de la
# fenêtre (◀ ▶, lecture automatique, flèches du clavier).
# ANIMATION : Panneau photovoltaïque — photons, caractéristique et rendement
# Niveau : Terminale STI2D (Chap. 4 : énergie lumineuse)
# Environnement : Thonny ou EduPython / Python 3 + numpy + matplotlib
# Créé le 30/10/2026
# ============================================================
# - Énergie d'un photon :  E = h × f = h × c / λ
#   (h = 6,63 × 10⁻³⁴ J·s ; 1 eV = 1,6 × 10⁻¹⁹ J)
#   Le silicium n'absorbe que les photons d'énergie > 1,12 eV (λ < 1 100 nm).
# - Puissance lumineuse reçue :  P_reçue = E × S  (E éclairement en W/m²)
# - Caractéristique I = f(U) : tension à vide U₀, courant de court-circuit I_cc
# - Point de fonctionnement : intersection avec la droite de charge I = U / R
# - Rendement :  η = P_électrique / P_reçue
# ============================================================

import time
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button
from matplotlib.transforms import Bbox

H, C, EV = 6.63e-34, 3.0e8, 1.6e-19
S = 1.3                       # surface du panneau (m²)
ICC_1000, U0_1000, A_D = 6.5, 36.0, 1.9   # modèle à une diode (STC : 1 000 W/m², 25 °C)
N_PH = 40
rng = np.random.default_rng(5)

def fmt(v, n=1):
    return f"{v:,.{n}f}".replace(',', ' ').replace('.', ',')

def courant(U, E):
    icc = ICC_1000 * E / 1000
    u0 = U0_1000 + A_D * np.log(max(E, 1) / 1000)
    i0 = icc / (np.exp(u0 / A_D) - 1)
    return np.clip(icc - i0 * (np.exp(U / A_D) - 1), 0, None), icc, u0

def couleur(lam):
    """Couleur approchée d'une radiation de longueur d'onde lam (nm)."""
    if lam > 700:
        return '#8b1a1a'
    pts = [(380, (0.5, 0, 1)), (440, (0, 0, 1)), (490, (0, 1, 1)), (510, (0, 1, 0)), (580, (1, 1, 0)),
           (645, (1, 0, 0)), (700, (0.8, 0, 0))]
    for (l1, c1), (l2, c2) in zip(pts, pts[1:]):
        if lam <= l2:
            t = (lam - l1) / (l2 - l1)
            return tuple(a + t * (b - a) for a, b in zip(c1, c2))
    return pts[-1][1]

# ============================================================
# MOTEUR D'ANIMATION FLUIDE (blitting)
# Redessiner toute la fenêtre à chaque image est très lent (~200 ms : 5 i/s).
# Ici le décor fixe est dessiné UNE fois et gardé en mémoire ; à chaque image
# on ne redessine que les éléments "mobiles" qui ont changé (et ceux qu'ils
# chevauchent), puis on ne recopie à l'écran que ces petits rectangles.
# Les éléments "lents" (textes qui changent rarement) font partie du décor
# mémorisé : ils ne sont redessinés que lorsqu'ils ont changé.
# Le temps est mesuré en temps réel : la vitesse ne dépend pas de l'ordinateur.
# ============================================================


class Animateur:
    def __init__(self, fig, intervalle=5):
        self.fig, self.canvas = fig, fig.canvas
        self.intervalle = intervalle
        self.mobiles, self.lents = [], []
        self.pret = False      # décor mémorisé à jour ?
        self.ext = {}          # dernière place (en pixels) de chaque élément mobile
        self.signature = None
        self.maj = None
        self.timer = None
        self.n_images = 0
        self._txt = {}         # texte affiché, date, texte demandé
        self._images = {}      # images de textes déjà rendus
        self._brouillon = None
        self.canvas.mpl_connect('draw_event', self._sur_dessin)
        self.canvas.mpl_connect('close_event', self._sur_fermeture)

    def _sur_fermeture(self, event):
        if self.timer is not None:
            self.timer.stop()

    def ajouter(self, *artistes, lent=False):
        liste = self.lents if lent else self.mobiles
        for a in artistes:
            a.set_animated(True)
            liste.append(a)

    def retirer(self, *artistes):
        for a in artistes:
            for liste in (self.mobiles, self.lents):
                if a in liste:
                    liste.remove(a)

    def remplacer(self, anciens, nouveaux, lent=False):
        """Après avoir recréé des éléments : oublie les anciens, suit les nouveaux."""
        self.retirer(*anciens)
        self.ajouter(*nouveaux, lent=lent)
        self.tout_redessiner()

    def curseur(self, s):
        """Slider redessiné par l'animateur (sans redessiner toute la figure)."""
        s.drawon = False
        self.ajouter(s.poly)
        if hasattr(s, '_handle'):
            self.ajouter(s._handle)
        self.ajouter(s.valtext, lent=True)

    def tout_redessiner(self):
        """À appeler quand un élément du décor fixe a changé."""
        self.pret = False
        self.canvas.draw_idle()

    def _limiter_textes(self, t, periode=0.1):
        """Les textes changent au plus 10 fois par seconde (valeurs numériques
        lisibles, et beaucoup moins de rendus de texte, qui sont lents)."""
        for a in self.mobiles + self.lents:
            if type(a) is not mpl.text.Text:
                continue
            voulu = a.get_text()
            demande = getattr(a, '_demande', False)   # texte redemandé par un Calque
            a._demande = False
            suivi = self._txt.get(id(a))
            if suivi is None:
                self._txt[id(a)] = [voulu, t, voulu]
                continue
            if voulu != suivi[0] or demande:   # (retour à la valeur affichée :
                suivi[2] = voulu               #  la valeur en attente est oubliée)
            if suivi[2] != suivi[0] and t - suivi[1] >= periode:
                suivi[0], suivi[1] = suivi[2], t      # on affiche la nouvelle valeur
            if a.get_text() != suivi[0]:
                a.set_text(suivi[0])                  # sinon on garde l'ancienne

    def _dessiner(self, liste):
        r = self.canvas.get_renderer()
        for a in sorted(liste, key=lambda x: x.get_zorder()):
            alpha = a.get_alpha()
            if a.get_visible() and (alpha is None or alpha > 0.01):
                if type(a) is mpl.text.Text:
                    try:
                        self._texte(a, r)
                    except Exception:            # par prudence : rendu normal
                        self.fig.draw_artist(a)
                else:
                    self.fig.draw_artist(a)
            a.stale = False

    def _texte(self, a, r):
        """Dessine un texte en réutilisant son image s'il a déjà été rendu
        (le rendu d'un texte par matplotlib est lent : ~1 ms par ligne)."""
        b = self._boite(a, r)
        if b is None:
            return
        x0, y0 = int(np.floor(b.x0)) - 2, int(np.floor(b.y0)) - 2
        fx = int((b.x0 - np.floor(b.x0)) * 4)     # position au quart de pixel près
        fy = int((b.y0 - np.floor(b.y0)) * 4)
        p = a.get_bbox_patch()
        cle = (a.get_text(), hash(a.get_fontproperties()), str(a.get_color()),
               a.get_alpha(), a.get_rotation(), a.get_ha(), a.get_va(),
               getattr(a, '_multialignment', None), getattr(a, '_linespacing', None),
               fx, fy, r.dpi,
               None if p is None else (str(p.get_facecolor()), str(p.get_edgecolor()),
                                       p.get_linewidth(), str(p.get_boxstyle()),
                                       round(p.get_width(), 2), round(p.get_height(), 2)))
        img = self._images.get(cle)
        if img is None:                 # première fois : rendu dans un tampon à part
            W, H = (int(v) for v in r.get_canvas_width_height())
            if self._brouillon is None or self._brouillon.get_canvas_width_height() != (W, H):
                self._brouillon = type(r)(W, H, r.dpi)
                self._vide = self._brouillon.copy_from_bbox(self.fig.bbox)
            br = self._brouillon
            x1, y1 = int(np.ceil(b.x1)) + 2, int(np.ceil(b.y1)) + 2
            xa, ya, xb, yb = max(x0, 0), max(y0, 0), min(x1, W), min(y1, H)
            if xb <= xa or yb <= ya:
                return
            br.restore_region(self._vide, bbox=(xa, H - yb, xb, H - ya), xy=(0, 0))
            a.draw(br)
            tampon = np.asarray(br.buffer_rgba())
            # (draw_image attend les lignes de bas en haut : on retourne l'image)
            img = (xa - x0, ya - y0, tampon[H - yb:H - ya, xa:xb][::-1].copy())
            if len(self._images) > 1500:              # on oublie les plus anciennes
                for k in list(self._images)[:500]:
                    del self._images[k]
            self._images[cle] = img
        dx, dy, im = img
        gc = r.new_gc()
        r.draw_image(gc, x0 + dx, y0 + dy, im)
        gc.restore()

    @staticmethod
    def _boite_patch(p, r):
        """Encadrement rapide d'un patch par ses points de contrôle."""
        v = p.get_transform().transform(p.get_path().vertices)
        v = v[np.all(np.isfinite(v), axis=1)]
        if len(v) == 0:
            return Bbox.null()
        e = (p.get_linewidth() or 0) * r.dpi / 72
        return Bbox.from_extents(v[:, 0].min() - e, v[:, 1].min() - e,
                                 v[:, 0].max() + e, v[:, 1].max() + e)

    def _boite(self, a, r):
        """Rectangle (en pixels) d'un élément, cadre et flèche compris."""
        if isinstance(a, mpl.collections.Collection):
            return a.axes.bbox               # nuage de points : tout l'axe
        if isinstance(a, mpl.text.Text):
            if not a.get_text():
                return None
            a.update_bbox_position_size(r)   # cadre placé à la position actuelle
        if isinstance(a, mpl.patches.Patch):
            boites = [self._boite_patch(a, r)]
        else:
            boites = [a.get_window_extent(r)]
        if isinstance(a, mpl.text.Text):
            if a.get_bbox_patch() is not None:
                boites.append(self._boite_patch(a.get_bbox_patch(), r))
            fleche = getattr(a, 'arrow_patch', None)
            if fleche is not None:
                boites.append(self._boite_patch(fleche, r))
        boites = [b for b in boites if np.all(np.isfinite(b.get_points()))]
        return Bbox.union(boites) if boites else None

    def _etendue(self, a, r):
        try:
            b = self._boite(a, r)
        except Exception:
            return None
        if b is None:
            return None
        x0, y0, x1, y1 = b.extents        # rectangle (x0, y0, x1, y1) en pixels
        return (int(np.floor(x0)) - 3, int(np.floor(y0)) - 3,
                int(np.ceil(x1)) + 3, int(np.ceil(y1)) + 3)

    @staticmethod
    def _chevauche(a, b):
        return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]

    def _fusion(self, boites):
        """Regroupe les rectangles qui se chevauchent."""
        res = []
        for b in boites:
            encore = True
            while encore:
                encore = False
                for c in res:
                    if self._chevauche(b, c):
                        res.remove(c)
                        b = (min(b[0], c[0]), min(b[1], c[1]),
                             max(b[2], c[2]), max(b[3], c[3]))
                        encore = True
                        break
            res.append(b)
        return res

    def _signature(self):
        s = []
        for a in self.lents:
            if isinstance(a, mpl.text.Text):
                s.append((a.get_text(), a.get_alpha(), str(a.get_color()),
                          a.get_fontweight(), a.get_position(), a.get_visible()))
            else:
                s.append((a.get_alpha(), a.get_visible()))
        return str(s)

    def _sur_dessin(self, event):
        r = event.renderer
        if getattr(self.canvas, '_is_saving', False):    # image enregistrée
            for a in self.lents + self.mobiles:
                alpha = a.get_alpha()
                if a.get_visible() and (alpha is None or alpha > 0.01):
                    a.draw(r)
            self.pret = False          # l'écran sera entièrement redessiné
            return
        self.taille = r.get_canvas_width_height()
        self.fond_decor = self.canvas.copy_from_bbox(self.fig.bbox)
        self._dessiner(self.lents)
        self.fond = self.canvas.copy_from_bbox(self.fig.bbox)
        self.signature = self._signature()
        self._dessiner(self.mobiles)
        self.ext = {id(a): self._etendue(a, r) for a in self.mobiles}
        self.pret = True
        if self.timer is None:
            self.t_prec = time.perf_counter()
            self.timer = self.canvas.new_timer(interval=self.intervalle)
            self.timer.add_callback(self._image)
            self.timer.start()

    def _image(self):
        if self.fig.canvas is not self.canvas:      # fenêtre fermée
            self.timer.stop()
            return
        t = time.perf_counter()
        dt, self.t_prec = min(max(t - self.t_prec, 0.0), 0.1), t
        self.maj(dt)
        self._limiter_textes(t)
        self.n_images += 1
        if not self.pret:
            if not getattr(self.canvas, '_is_saving', False):
                self.canvas.draw_idle()
            return
        r = self.canvas.get_renderer()
        if r.get_canvas_width_height() != self.taille:
            self.tout_redessiner()     # fenêtre redimensionnée ou image enregistrée
            return
        sig = self._signature()
        if sig != self.signature:      # un élément "lent" a changé : nouveau décor
            self.canvas.restore_region(self.fond_decor)
            self._dessiner(self.lents)
            self.fond = self.canvas.copy_from_bbox(self.fig.bbox)
            self.signature = sig
            self._dessiner(self.mobiles)
            self.ext = {id(a): self._etendue(a, r) for a in self.mobiles}
            self.canvas.blit(self.fig.bbox)
            return
        sales = [a for a in self.mobiles if a.stale]
        if not sales:
            return
        # Rectangles à refaire : ancienne et nouvelle place des éléments modifiés
        boites = []
        for a in sales:
            e = self._etendue(a, r)
            boites += [x for x in (e, self.ext.get(id(a))) if x is not None]
            self.ext[id(a)] = e
        boites = self._fusion(boites)
        # + les éléments immobiles qui chevauchent ces rectangles
        a_dessiner = {id(a) for a in sales}
        restants = [(a, self.ext.get(id(a))) for a in self.mobiles
                    if id(a) not in a_dessiner and self.ext.get(id(a)) is not None]
        encore = True
        while encore and restants:
            encore = False
            for a, e in restants:
                if any(self._chevauche(e, b) for b in boites):
                    a_dessiner.add(id(a))
                    boites = self._fusion(boites + [e])
                    encore = True
            restants = [(a, e) for a, e in restants if id(a) not in a_dessiner]
        W, H = (int(v) for v in self.taille)
        finales = []
        for x0, y0, x1, y1 in boites:   # on reste dans la fenêtre
            x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, W), min(y1, H)
            if x1 > x0 and y1 > y0:
                finales.append((x0, y0, x1, y1))
        for x0, y0, x1, y1 in finales:  # restauration partielle (y compté depuis le haut)
            self.canvas.restore_region(self.fond, bbox=(x0, H - y1, x1, H - y0), xy=(0, 0))
        self._dessiner([a for a in self.mobiles if id(a) in a_dessiner])
        for b in finales:
            self.canvas.blit(Bbox.from_extents(*b))

    def lancer(self, maj):
        self.maj = maj
        plt.show()


class Calque:
    """Dessins qui changent avec les réglages, SANS effacer l'axe (pas de cla()) :
    à chaque mise à jour on réutilise les mêmes traits, flèches et textes,
    et l'animateur ne redessine que ce qui a changé.
    Utilisation :  c.debut() ; c.ligne(...) ; c.fleche(...) ; c.texte(...) ; c.fin()"""
    ALIAS = {'lw': 'linewidth', 'ls': 'linestyle', 'ms': 'markersize',
             'mew': 'markeredgewidth', 'mec': 'markeredgecolor', 'c': 'color'}

    def __init__(self, anim, ax):
        self.anim, self.ax = anim, ax
        self.res = {'ligne': [], 'fleche': [], 'texte': [], 'polygone': []}
        self.i = {k: 0 for k in self.res}

    def debut(self):
        self.i = {k: 0 for k in self.res}

    def fin(self):
        """Cache les éléments de la réserve qui n'ont pas servi cette fois."""
        for genre, liste in self.res.items():
            for a in liste[self.i[genre]:]:
                if a.get_visible():
                    a.set_visible(False)

    def _prendre(self, genre, creer):
        liste, k = self.res[genre], self.i[genre]
        self.i[genre] += 1
        if k == len(liste):
            a = creer()
            liste.append(a)
            self.anim.ajouter(a)
        a = liste[k]
        if not a.get_visible():
            a.set_visible(True)
        return a

    @staticmethod
    def _inchange(a, *args, **kw):
        """Vrai si l'élément a déjà exactement ces réglages (rien à refaire)."""
        sig = repr([np.asarray(v).tobytes() if isinstance(v, (list, tuple, np.ndarray))
                    else v for v in args] +
                   sorted((k, id(v) if k == 'transform' else repr(v)) for k, v in kw.items()))
        if getattr(a, '_sig_calque', None) == sig:
            return True
        a._sig_calque = sig
        return False

    def _kw(self, kw):
        return {self.ALIAS.get(k, k): v for k, v in kw.items()}

    def ligne(self, x, y, fmt=None, **kw):
        """Équivalent de ax.plot(x, y, fmt, **kw) (fmt : 'o', 'x', '--', 'o-'...)."""
        a = self._prendre('ligne', lambda: self.ax.plot([], [])[0])
        if self._inchange(a, x, y, fmt, **kw):
            return a
        p = dict(color='white', linewidth=1.5, linestyle='-', alpha=None, marker='None',
                 markersize=6, markeredgewidth=1.0, zorder=2, transform=self.ax.transData,
                 markerfacecolor='auto', markeredgecolor='auto')
        if fmt:
            for m in 'ox^vDs+*.|d':
                if m in fmt:
                    p['marker'] = m
            p['linestyle'] = ('--' if '--' in fmt else ':' if ':' in fmt else
                              '-' if '-' in fmt else 'None')
        p.update(self._kw(kw))
        if 'color' in p and 'markerfacecolor' not in self._kw(kw):
            p['markerfacecolor'] = p['color']
        if 'color' in p and 'markeredgecolor' not in self._kw(kw):
            p['markeredgecolor'] = p['color']
        a.set_data(np.atleast_1d(x), np.atleast_1d(y))
        a.update(p)
        return a

    def hligne(self, y, **kw):
        """Équivalent de ax.axhline(y)."""
        return self.ligne([0, 1], [y, y], transform=self.ax.get_yaxis_transform(), **kw)

    def vligne(self, x, **kw):
        """Équivalent de ax.axvline(x)."""
        return self.ligne([x, x], [0, 1], transform=self.ax.get_xaxis_transform(), **kw)

    def fleche(self, x0, y0, x1, y1, style='->', color='white', lw=1.5, taille=12,
               ls='-', alpha=None, zorder=4):
        """Flèche de (x0, y0) vers (x1, y1) (remplace ax.annotate("", ...))."""
        def creer():
            f = mpl.patches.FancyArrowPatch((0, 0), (1, 1), shrinkA=0, shrinkB=0)
            self.ax.add_patch(f)
            return f
        a = self._prendre('fleche', creer)
        if self._inchange(a, x0, y0, x1, y1, style, color, lw, taille, ls, alpha, zorder):
            return a
        a.set_positions((x0, y0), (x1, y1))
        a.set_arrowstyle(style)
        a.set_mutation_scale(taille)
        a.set_color(color); a.set_linewidth(lw); a.set_linestyle(ls)
        a.set_alpha(alpha); a.set_zorder(zorder)
        return a

    def polygone(self, xy, facecolor='white', edgecolor='none', lw=0.0, alpha=None,
                 zorder=2):
        """Polygone plein (remplace fill_between, Rectangle, Polygon...)."""
        def creer():
            p = mpl.patches.Polygon([[0, 0]], closed=True)
            self.ax.add_patch(p)
            return p
        a = self._prendre('polygone', creer)
        if self._inchange(a, np.asarray(xy, dtype=float), facecolor, edgecolor, lw, alpha,
                          zorder):
            return a
        a.set_xy(np.asarray(xy, dtype=float))
        a.set_facecolor(facecolor); a.set_edgecolor(edgecolor)
        a.set_linewidth(lw); a.set_alpha(alpha); a.set_zorder(zorder)
        return a

    def rectangle(self, x, y, l, h, **kw):
        return self.polygone([[x, y], [x + l, y], [x + l, y + h], [x, y + h]], **kw)

    def texte(self, x, y, s, **kw):
        """Équivalent de ax.text(x, y, s, **kw)."""
        a = self._prendre('texte', lambda: self.ax.text(0, 0, ""))
        if self._inchange(a, x, y, s, **kw):
            return a
        p = dict(color='white', fontsize=mpl.rcParams['font.size'], fontweight='normal',
                 ha='left', va='baseline', rotation=0, alpha=None, zorder=3,
                 transform=self.ax.transData, fontstyle='normal',
                 fontfamily=mpl.rcParams['font.family'])
        kw = dict(kw)
        if 'style' in kw: kw['fontstyle'] = kw.pop('style')
        if 'family' in kw: kw['fontfamily'] = kw.pop('family')
        bbox = kw.pop('bbox', None)
        p.update(self._kw(kw))
        a.set_position((x, y))
        a.set_text(s)
        a._demande = True
        a.update(p)
        a.set_bbox(bbox)
        return a


def sans_blit(widget, *args, **kwargs):
    """Crée un bouton / bouton radio qui redessine toute la figure quand on
    clique (le décor mémorisé reste ainsi à jour)."""
    try:
        return widget(*args, useblit=False, **kwargs)
    except TypeError:                       # anciennes versions de matplotlib
        return widget(*args, **kwargs)

# ============================================================
# VISITE GUIDÉE (version expliquée)
# Un bandeau en bas de la fenêtre présente les étapes de l'explication :
# un titre, un texte, l'équation correspondante. Chaque étape règle
# elle-même l'animation (curseurs, boutons) pour montrer ce qu'elle explique,
# et peut entourer l'endroit à regarder.
#   Boutons : ◀ étape précédente   ▶ étape suivante   lecture automatique
#   Clavier : flèches gauche / droite, barre d'espace (lecture automatique)
# ============================================================

import textwrap


class Guide:
    def __init__(self, anim, etapes, bande=2.0, largeur_texte=112):
        """etapes : liste de dictionnaires
             titre, texte, eq (équation entre $...$, facultative),
             action (fonction appelée en arrivant sur l'étape, facultative),
             cible (fonction renvoyant (axe, x, y) : endroit à entourer, facultative),
             duree (secondes en lecture automatique, 12 par défaut)"""
        self.anim, self.fig, self.etapes = anim, anim.fig, etapes
        self.largeur_texte = largeur_texte
        self.k, self.auto, self.chrono, self.phase = 0, False, 0.0, 0.0
        fig = self.fig
        # 1) On agrandit la fenêtre vers le bas et on remonte tout le contenu
        W, H = fig.get_size_inches()
        H2 = H + bande
        b, f = bande / H2, H / H2
        for ax in fig.axes:
            p = ax.get_position(original=True)
            ax.set_position([p.x0, b + p.y0 * f, p.width, p.height * f])
        for t in fig.texts:
            x, y = t.get_position()
            t.set_position((x, b + y * f))
        fig.set_size_inches(W, H2)
        self._adapter_a_l_ecran(W, H2)
        # 2) Le bandeau d'explication
        ax = fig.add_axes([0.008, 0.01, 0.984, b - 0.02])
        ax.set_facecolor('#11112a'); ax.set_xticks([]); ax.set_yticks([])
        for sp in ax.spines.values():
            sp.set_edgecolor('#f1c40f'); sp.set_linewidth(1.5)
        ax.set_xlim(0, 1); ax.set_ylim(0, 1)
        self.ax = ax
        self.t_num = ax.text(0.008, 0.93, '', color='#aaa', fontsize=9, va='top')
        self.t_titre = ax.text(0.008, 0.80, '', color='#f1c40f', fontsize=13.5,
                               fontweight='bold', va='top')
        self.t_texte = ax.text(0.008, 0.60, '', color='white', fontsize=10.5, va='top',
                               linespacing=1.3)
        self.t_eq = ax.text(0.775, 0.52, '', color='#f9e79f', fontsize=21, ha='center',
                            va='center')
        ax.plot([0.585, 0.585], [0.08, 0.92], color='#333355', lw=1)
        self.points, = ax.plot([], [], 'o', ms=6, ls='none')
        self.point_actif, = ax.plot([], [], 'o', color='#f1c40f', ms=8, ls='none')
        anim.ajouter(self.t_num, self.t_titre, self.t_texte, self.t_eq, lent=True)
        anim.ajouter(self.points, self.point_actif)
        # 3) Boutons
        from matplotlib.widgets import Button
        hb = (b - 0.04) / 3.3
        def bouton(i, txt, rappel):
            axb = fig.add_axes([0.932, 0.018 + i * (hb + 0.006), 0.055, hb])
            bt = sans_blit(Button, axb, txt, color='#2c2c54', hovercolor='#2c2c54')
            bt.label.set_color('white'); bt.label.set_fontsize(10)
            bt.on_clicked(rappel)
            return bt
        self.b_auto = bouton(0, 'lecture auto', lambda e: self.basculer_auto())
        self.b_suiv = bouton(1, 'suivant ▶', lambda e: self.aller(self.k + 1))
        self.b_prec = bouton(2, '◀ précédent', lambda e: self.aller(self.k - 1))
        anim.ajouter(self.b_auto.label, lent=True)
        fig.canvas.mpl_connect('key_press_event', self._clavier)
        # 4) Cercles qui montrent l'endroit à regarder (un par axe, créés à la demande)
        self.cercles = {}
        self.aller(0)

    def _adapter_a_l_ecran(self, W, H):
        """Réduit la résolution si la fenêtre ne tient pas dans l'écran (tout est
        réduit dans les mêmes proportions : rien ne se chevauche)."""
        try:
            fen = self.fig.canvas.manager.window
            hs, ws = fen.winfo_screenheight(), fen.winfo_screenwidth()
            dpi = min(self.fig.dpi, 0.86 * hs / H, 0.98 * ws / W)
            self.fig.set_dpi(dpi)
            self.fig.set_size_inches(W, H, forward=True)
        except Exception:
            pass

    def _clavier(self, event):
        if event.key == 'right':
            self.aller(self.k + 1)
        elif event.key == 'left':
            self.aller(self.k - 1)
        elif event.key == ' ':
            self.basculer_auto()

    def basculer_auto(self):
        self.auto = not self.auto
        self.chrono = 0.0
        self.b_auto.label.set_text('pause' if self.auto else 'lecture auto')

    def aller(self, k):
        k = max(0, min(k, len(self.etapes) - 1))
        self.k, self.chrono = k, 0.0
        e = self.etapes[k]
        n = len(self.etapes)
        self.t_num.set_text(f'Étape {k + 1} / {n}')
        self.t_titre.set_text(e.get('titre', ''))
        texte = '\n'.join(textwrap.fill(par, self.largeur_texte)
                          for par in e.get('texte', '').split('\n'))
        self.t_texte.set_text(texte)
        eq = e.get('eq', '')
        self.t_eq.set_text(eq)
        self.t_eq.set_fontsize(max(14, 21 - max(0, len(eq) - 55) / 10))   # longue : plus petite
        xs = 0.008 + np.arange(n) * 0.016
        self.points.set_data(xs + 0.004, [0.06] * n)
        self.points.set_color('#555577')
        self.point_actif.set_data([xs[k] + 0.004], [0.06])
        if e.get('action'):
            e['action']()

    def _cercle(self, ax):
        ancien = self.cercles.get(ax)
        if ancien is not None and ancien not in ax.get_lines():   # l'axe a été effacé (cla)
            self.anim.retirer(ancien)
            del self.cercles[ax]
            self.anim.tout_redessiner()          # efface la trace de l'ancien cercle
        if ax not in self.cercles:
            c, = ax.plot([], [], 'o', mfc='none', mec='#f1c40f', mew=3, ms=40, zorder=50,
                         scalex=False, scaley=False)
            self.anim.ajouter(c)
            self.cercles[ax] = c
        return self.cercles[ax]

    def envelopper(self, maj):
        """Fonction d'animation complète : animation + lecture auto + cercle de repère."""
        def maj_guidee(dt):
            maj(dt)
            if self.auto:
                self.chrono += dt
                if self.chrono > self.etapes[self.k].get('duree', 12):
                    if self.k < len(self.etapes) - 1:
                        self.aller(self.k + 1)
                    else:
                        self.basculer_auto()
            self.phase = (self.phase + dt) % 1.2
            cible = self.etapes[self.k].get('cible')
            vise = cible() if cible else None
            for ax, c in list(self.cercles.items()):
                if c not in ax.get_lines():          # axe effacé (cla) : on oublie ce cercle
                    self.anim.retirer(c)
                    del self.cercles[ax]
                    self.anim.tout_redessiner()
                elif vise is None or vise[0] is not ax:
                    if len(c.get_xdata()):
                        c.set_data([], [])
            if vise is not None:
                ax, x, y = vise[:3]
                if len(vise) > 3 and vise[3] == 'axes':      # position en fraction de l'axe
                    x, y = ax.transData.inverted().transform(ax.transAxes.transform((x, y)))
                c = self._cercle(ax)
                c.set_data([x], [y])
                c.set_markersize(34 + 10 * abs(np.sin(np.pi * self.phase / 1.2)))
        return maj_guidee

    def lancer(self, maj):
        self.anim.lancer(self.envelopper(maj))


# ============================================================
# FIGURE ET AXES
# ============================================================

fig = plt.figure(figsize=(16, 9))
fig.patch.set_facecolor('#0a0a18')
titre = fig.suptitle("Panneau photovoltaïque : de la lumière à l'électricité", fontsize=13, fontweight='bold',
                     color='white')
anim = Animateur(fig)

ax = fig.add_axes([0.05, 0.57, 0.38, 0.33])
ax_p = fig.add_axes([0.05, 0.19, 0.38, 0.30])
ax_s = fig.add_axes([0.46, 0.19, 0.22, 0.71])
ax_i = fig.add_axes([0.71, 0.05, 0.28, 0.87])
for a, xl, yl in ((ax, "U (V)", "I (A)"), (ax_p, "U (V)", "P = U × I (W)")):
    a.set_facecolor('#080818'); a.tick_params(colors='#aaa', labelsize=8)
    a.grid(True, alpha=0.15, color='#444')
    for sp in a.spines.values(): sp.set_edgecolor('#333')
    a.set_xlabel(xl, fontsize=9, color='#aaa', labelpad=1); a.set_ylabel(yl, fontsize=9, color='#aaa')
    a.set_xlim(0, 40)
ax.set_ylim(0, 7.5); ax_p.set_ylim(0, 220)
ax.set_title("Caractéristique I = f(U) et droite de charge", fontsize=10, color='white', pad=4)
for a in (ax_s, ax_i):
    a.set_facecolor('#0d0d20'); a.set_xticks([]); a.set_yticks([])
    for sp in a.spines.values(): sp.set_edgecolor('#333')
    a.set_xlim(0, 1); a.set_ylim(0, 1)
courbe, = ax.plot([], [], color='#3498db', lw=2.5)
courbe_p, = ax_p.plot([], [], color='#f1c40f', lw=2.5)
ph_vis, = ax_s.plot([], [], 'o', color='#f9e79f', ms=5, ls='none')
ph_ir, = ax_s.plot([], [], 'o', color='#c0392b', ms=5, ls='none')
elec, = ax_s.plot([], [], 'o', color='#5dade2', ms=5, ls='none')
anim.ajouter(courbe, courbe_p, ph_vis, ph_ir, elec)
c, c_p, c_s, c_i = Calque(anim, ax), Calque(anim, ax_p), Calque(anim, ax_s), Calque(anim, ax_i)

# ============================================================
# WIDGETS
# ============================================================

def curseur(rect, nom, a, b, v0, pas, col):
    x = fig.add_axes(rect); x.set_facecolor('#0d0d20')
    s = Slider(x, nom, a, b, valinit=v0, valstep=pas, color=col)
    s.label.set_color('white'); s.valtext.set_color('white'); s.label.set_fontsize(9)
    anim.curseur(s)
    return s

sl_E = curseur([0.13, 0.08, 0.20, 0.022], 'éclairement (W/m²)', 100, 1000, 1000, 10, '#f1c40f')
sl_R = curseur([0.13, 0.04, 0.20, 0.022], 'charge R (Ω)', 0.5, 30, 10, 0.1, '#e67e22')
sl_l = curseur([0.46, 0.08, 0.20, 0.022], 'λ du photon (nm)', 350, 1400, 550, 5, '#a569bd')

etat = {'ph': rng.uniform(0, 1, N_PH), 'x': rng.uniform(0.12, 0.88, N_PH),
        'ir': rng.uniform(0, 1, N_PH) < 0.25, 's': rng.uniform(0, 1, 24), 'big': 0.0}
U_ = np.linspace(0, 40, 400)

def chemin(s):
    """Position le long du circuit : panneau (droite) → bas → gauche → panneau."""
    s = s % 1.0
    pts = np.array([(0.88, 0.40), (0.88, 0.08), (0.12, 0.08), (0.12, 0.40)])
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
    d = s * L[-1]
    k = min(np.searchsorted(L, d, side='right') - 1, 2)
    t = (d - L[k]) / (L[k + 1] - L[k])
    return pts[k] + t * (pts[k + 1] - pts[k])

# ============================================================
# TRACÉS
# ============================================================

def update(dt):
    E, R, lam = sl_E.val, sl_R.val, sl_l.val
    I_, icc, u0 = courant(U_, E)
    P_ = U_ * I_
    courbe.set_data(U_, I_)
    courbe_p.set_data(U_, P_)
    # point de fonctionnement : I(U) = U / R
    d = I_ - U_ / R
    k = np.argmax(d < 0)
    Uf = np.interp(0, [d[k], d[k - 1]], [U_[k], U_[k - 1]]) if k > 0 else 0.0
    If = Uf / R
    Pf = Uf * If
    km = np.argmax(P_)
    Um, Im, Pm = U_[km], I_[km], P_[km]
    Prec = E * S
    eta = Pf / Prec

    c.debut()
    c.ligne([0, 40], [0, 40 / R], '--', color='#e67e22', lw=1.5)
    c.ligne([Uf], [If], 'o', color='white', ms=9)
    c.ligne([Um], [Im], 'D', color='#2ecc71', ms=7)
    c.texte(u0, 0.25, " U₀", color='#3498db', fontsize=9, fontweight='bold')
    c.texte(0.5, icc + 0.15, "I_cc", color='#3498db', fontsize=9, fontweight='bold')
    c.texte(39, 7.2, "droite de charge I = U / R", color='#e67e22', fontsize=8.5, ha='right', va='top')
    c.texte(Uf + 0.6, If + 0.3, "point de fonctionnement", color='white', fontsize=8.5)
    c.fin()
    c_p.debut()
    c_p.vligne(Uf, color='white', lw=0.8, ls=':')
    c_p.ligne([Uf], [Pf], 'o', color='white', ms=9)
    c_p.ligne([Um], [Pm], 'D', color='#2ecc71', ms=7)
    c_p.texte(Um, Pm + 8, f"P_max = {fmt(Pm, 0)} W", color='#2ecc71', fontsize=9, ha='center', fontweight='bold')
    c_p.texte(Uf + 0.6, Pf * 0.5, f"P = {fmt(Pf, 0)} W", color='white', fontsize=9)
    c_p.fin()

    # --- Scène : photons, panneau, circuit
    n = int(round(N_PH * E / 1000))
    etat['ph'] = (etat['ph'] + dt * 0.7) % 1
    ph = etat['ph']
    y = 0.95 - ph * 0.85
    vis = (~etat['ir']) & (y > 0.44)
    ir = etat['ir']
    actifs = np.arange(N_PH) < n
    yv = np.where(vis & actifs, y, np.nan)
    yi = np.where(ir & actifs, y, np.nan)
    ph_vis.set_data(etat['x'], yv)
    ph_ir.set_data(etat['x'], yi)
    etat['s'] = (etat['s'] + dt * 0.08 * If / 3) % 1
    pts = np.array([chemin(s) for s in etat['s']])
    elec.set_data(pts[:, 0], pts[:, 1])
    etat['big'] = (etat['big'] + dt * 0.35) % 1
    yb = 0.95 - etat['big'] * 0.85
    Eph = H * C / (lam * 1e-9)
    absorbe = Eph / EV > 1.12
    if absorbe and yb < 0.44:
        yb = np.nan

    c_s.debut()
    c_s.rectangle(0.1, 0.40, 0.8, 0.05, facecolor='#1f3a5f', edgecolor='#85c1e9', lw=1.5)
    for xg in np.linspace(0.2, 0.8, 7):
        c_s.ligne([xg, xg], [0.40, 0.45], '-', color='#85c1e9', lw=0.5)
    c_s.rectangle(0.40, 0.05, 0.20, 0.06, facecolor='#2c3e50', edgecolor='#e67e22', lw=1.5)
    c_s.ligne([0.88, 0.88, 0.60], [0.40, 0.08, 0.08], '-', color='#aab7b8', lw=1.5)
    c_s.ligne([0.40, 0.12, 0.12], [0.08, 0.08, 0.40], '-', color='#aab7b8', lw=1.5)
    c_s.texte(0.5, 0.135, f"R = {fmt(R, 1)} Ω", color='#e67e22', fontsize=9, ha='center')
    c_s.texte(0.5, 0.36, f"panneau S = {fmt(S, 1)} m²", color='#85c1e9', fontsize=9, ha='center')
    c_s.texte(0.5, 0.25, f"I = {fmt(If, 2)} A", color='#5dade2', fontsize=11, ha='center', fontweight='bold')
    c_s.texte(0.5, 0.98, "photons visibles (jaunes) absorbés", color='#f9e79f', fontsize=8.5, ha='center', va='top')
    c_s.texte(0.5, 0.945, "infrarouges lointains (rouges) non absorbés", color='#c0392b', fontsize=8.5, ha='center',
              va='top')
    c_s.ligne([0.72], [yb], marker='*', color=couleur(lam), ms=20, mec='white', mew=0.8, ls='none')
    c_s.fin()

    # --- Panneau d'informations
    c_i.debut()
    T = ax_i.transAxes
    lignes = [
        ("Énergie d'un photon", '#f1c40f', 11, 'bold', False),
        (r"$E = h\,f = \dfrac{h\,c}{\lambda}$", 'white', 14, 'normal', True),
        (f"λ = {fmt(lam, 0)} nm → E = {fmt(Eph * 1e19, 2)} × 10⁻¹⁹ J = {fmt(Eph / EV, 2)} eV", '#a569bd', 10,
         'normal', False),
        ("absorbé par le silicium (E > 1,12 eV)" if absorbe else "NON absorbé : E < 1,12 eV",
         '#2ecc71' if absorbe else '#e74c3c', 10, 'bold', False),
        ("", None, 0, '', False),
        ("Bilan de puissance", '#f1c40f', 11, 'bold', False),
        (f"P_reçue = E × S = {fmt(E, 0)} × {fmt(S, 1)} = {fmt(Prec, 0)} W", 'white', 10, 'normal', False),
        (f"U₀ = {fmt(u0, 1)} V    I_cc = {fmt(icc, 2)} A", '#3498db', 10, 'normal', False),
        (f"fonctionnement : U = {fmt(Uf, 1)} V, I = {fmt(If, 2)} A", 'white', 10, 'normal', False),
        (f"P_élec = U × I = {fmt(Pf, 0)} W", 'white', 10, 'bold', False),
        (r"$\eta = \dfrac{P_{élec}}{E \times S} = %s\ \%%$" % fmt(100 * eta, 1), '#2ecc71', 14, 'normal', True),
        ("", None, 0, '', False),
        ("Puissance maximale", '#2ecc71', 11, 'bold', False),
        (f"P_max = {fmt(Pm, 0)} W pour U = {fmt(Um, 1)} V, I = {fmt(Im, 2)} A", '#2ecc71', 10, 'normal', False),
        (f"charge optimale : R = U / I = {fmt(Um / max(Im, 1e-6), 1)} Ω", '#2ecc71', 10, 'normal', False),
        (f"à 1 000 W/m², P_max est la puissance crête", '#ccc', 9.5, 'normal', False),
    ]
    y = 0.97
    for txt, col, taille, poids, maths in lignes:
        if not txt:
            y -= 0.02
            continue
        c_i.texte(0.04, y, txt, transform=T, color=col, fontsize=taille, fontweight=poids, va='top')
        y -= 0.085 if maths else 0.046
    c_i.fin()

# ============================================================
# LANCEMENT
# ============================================================

anim.ajouter(titre)
# ============================================================
# ÉTAPES DE L'EXPLICATION
# ============================================================

def regler(E=1000, R=10, lam=550):
    for s, v in ((sl_E, E), (sl_R, R), (sl_l, lam)):
        if s.val != v:
            s.set_val(v)

ETAPES = [
    dict(titre="1. La lumière est faite de photons",
         texte="Chaque photon transporte un grain d'énergie qui dépend de sa longueur d'onde : plus λ est petite, "
               "plus le photon est énergétique.",
         eq=r"$E = \dfrac{h\,c}{\lambda} = \dfrac{6{,}63 \times 10^{-34} \times 3{,}0 \times 10^8}{550 \times 10^{-9}} = 3{,}6 \times 10^{-19}\ \mathrm{J}$",
         action=lambda: regler(), cible=lambda: (ax_i, 0.5, 0.80, 'axes'), duree=13),
    dict(titre="2. Tous les photons ne sont pas absorbés",
         texte="Le silicium n'absorbe un photon que si son énergie dépasse 1,12 eV. Un photon infrarouge de "
               "1 250 nm traverse le panneau sans produire d'électricité.",
         eq=r"$E = 0{,}99\ \mathrm{eV} < 1{,}12\ \mathrm{eV}$",
         action=lambda: regler(lam=1250), cible=lambda: (ax_s, 0.72, 0.42), duree=12),
    dict(titre="3. La puissance lumineuse reçue",
         texte="Le panneau de 1,3 m² reçoit un éclairement de 1 000 W/m² (plein soleil). La puissance reçue est le "
               "produit de l'éclairement par la surface.",
         eq=r"$P_{reçue} = E \times S = 1\,000 \times 1{,}3 = 1\,300\ \mathrm{W}$",
         action=lambda: regler(), cible=lambda: (ax_i, 0.5, 0.62, 'axes'), duree=12),
    dict(titre="4. La caractéristique du panneau",
         texte="La courbe I = f(U) se lit à ses extrémités : la tension à vide U₀ (I = 0) et le courant de "
               "court-circuit I_cc (U = 0).",
         eq=r"$U_0 = 36\ \mathrm{V} \qquad I_{cc} = 6{,}5\ \mathrm{A}$",
         cible=lambda: (ax, 36, 0.3), duree=12),
    dict(titre="5. Le point de fonctionnement",
         texte="Branché sur une résistance de 10 Ω, le panneau fonctionne à l'intersection de sa caractéristique et "
               "de la droite de charge I = U / R.",
         eq=r"$U = 34{,}6\ \mathrm{V} \qquad I = 3{,}46\ \mathrm{A} \qquad P = U \times I = 119\ \mathrm{W}$",
         cible=lambda: (ax, 34.6, 3.46), duree=13),
    dict(titre="6. Le rendement",
         texte="Le rendement compare la puissance électrique fournie à la puissance lumineuse reçue.",
         eq=r"$\eta = \dfrac{P_{élec}}{E \times S} = \dfrac{119}{1\,300} = 9{,}2\ \%$",
         cible=lambda: (ax_i, 0.3, 0.46, 'axes'), duree=11),
    dict(titre="7. Chercher la puissance maximale",
         texte="Avec une charge de 5 Ω, le point de fonctionnement atteint le sommet de la courbe P(U) : c'est la "
               "puissance crête du panneau.",
         eq=r"$P_{crête} = 187\ \mathrm{W} \qquad \eta = \dfrac{187}{1\,300} = 14{,}4\ \%$",
         action=lambda: regler(R=5), cible=lambda: (ax_p, 30.6, 187), duree=13),
    dict(titre="8. L'influence de l'éclairement",
         texte="Par temps couvert (400 W/m²), le courant de court-circuit est proportionnel à l'éclairement : il "
               "chute, et la puissance avec lui.",
         eq=r"$I_{cc} \propto E$",
         action=lambda: regler(E=400, R=5), cible=lambda: (ax, 2, 2.6), duree=12),
]

guide = Guide(anim, ETAPES)
guide.lancer(update)

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. Calculez l'énergie d'un photon de 550 nm en J puis en eV.
# 2. À partir de quelle longueur d'onde le silicium n'absorbe-t-il plus ?
# 3. Cherchez la charge R qui donne la puissance maximale.
# 4. Comment évoluent I_cc et U₀ quand l'éclairement diminue ?
