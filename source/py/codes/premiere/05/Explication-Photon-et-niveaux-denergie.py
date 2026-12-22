# ============================================================
# VERSION EXPLIQUÉE : bandeau d'explications pas à pas en bas de la
# fenêtre (◀ ▶, lecture automatique, flèches du clavier).
# ANIMATION : Le photon — niveaux d'énergie, émission et absorption
# Niveau : Première spécialité (Chap. 5 : modèles de la lumière)
# Environnement : Thonny ou EduPython / Python 3 + numpy + matplotlib
# Créé le 30/10/2026
# ============================================================
# - Modèle ondulatoire : λ = c / ν   (c = 3,00 × 10⁸ m/s)
# - Modèle particulaire : la lumière est un flux de photons d'énergie
#       E = h ν = h c / λ      (h = 6,63 × 10⁻³⁴ J·s ; 1 eV = 1,60 × 10⁻¹⁹ J)
# - L'énergie d'un atome est quantifiée (niveaux E_n). Pour l'hydrogène :
#       E_n = −13,6 / n²  (eV)
# - Émission : l'atome passe d'un niveau E_p à un niveau inférieur E_n en
#   émettant un photon d'énergie ΔE = E_p − E_n.
# - Absorption : un photon n'est absorbé que si son énergie correspond
#   exactement à l'écart entre deux niveaux.
# - Spectres de raies : chaque élément a ses raies, comme une empreinte.
# ============================================================

import time
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button, RadioButtons
from matplotlib.transforms import Bbox

H, C, EV = 6.63e-34, 3.00e8, 1.60e-19
NIV = 6

def E(n):
    return -13.6 / n**2

def couleur_lambda(lam):
    """Couleur approximative d'une radiation de longueur d'onde lam (nm)."""
    if lam < 380 or lam > 780:
        return (0.45, 0.45, 0.45)
    pts = [(380, (0.4, 0, 0.6)), (440, (0, 0, 1)), (490, (0, 1, 1)), (510, (0, 1, 0)), (580, (1, 1, 0)),
           (645, (1, 0, 0)), (780, (0.5, 0, 0))]
    for (l0, c0), (l1, c1) in zip(pts, pts[1:]):
        if l0 <= lam <= l1:
            u = (lam - l0) / (l1 - l0)
            return tuple((1 - u) * a + u * b for a, b in zip(c0, c1))
    return (1, 1, 1)

def lam_transition(p, n):
    dE = (E(p) - E(n)) * EV
    return H * C / dE * 1e9

def fmt(v, n=2):
    return f"{v:.{n}f}".replace('.', ',')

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
titre = fig.suptitle("Le photon : quantification de l'énergie de l'atome", fontsize=13, fontweight='bold',
                     color='white')
anim = Animateur(fig)

ax_n = fig.add_axes([0.04, 0.26, 0.30, 0.66])
ax_p = fig.add_axes([0.37, 0.50, 0.27, 0.42])
ax_s = fig.add_axes([0.05, 0.08, 0.59, 0.10])
ax_i = fig.add_axes([0.67, 0.05, 0.32, 0.87])
ax_n.set_facecolor('#080818')
ax_n.tick_params(colors='#aaa', labelsize=8)
for sp in ax_n.spines.values(): sp.set_edgecolor('#333')
ax_n.set_xlim(0, 10); ax_n.set_ylim(-14.5, 0.8)
ax_n.set_xticks([])
ax_n.set_ylabel("énergie E (eV)", fontsize=9, color='#aaa')
ax_n.set_title("Niveaux d'énergie de l'atome d'hydrogène", fontsize=10, color='white', pad=4)
for n in range(1, NIV + 1):
    ax_n.plot([1, 9], [E(n), E(n)], color='#5d6d7e', lw=1.5)
    ax_n.text(9.1, E(n), f"n = {n}" if n < 5 else '', color='#aaa', fontsize=8, va='center')
ax_n.plot([1, 9], [0, 0], color='#5d6d7e', lw=1, ls='--')
ax_n.text(9.1, 0.2, 'ionisé', color='#aaa', fontsize=8)
ax_p.set_facecolor('#05050f'); ax_p.set_xticks([]); ax_p.set_yticks([])
ax_p.set_xlim(0, 10); ax_p.set_ylim(-3, 3)
for sp in ax_p.spines.values(): sp.set_edgecolor('#333')
ax_p.set_title("Le photon", fontsize=10, color='white', pad=4)
ax_s.set_facecolor('#000'); ax_s.set_yticks([])
ax_s.set_xlim(380, 780); ax_s.set_ylim(0, 1)
ax_s.tick_params(colors='#aaa', labelsize=8)
ax_s.set_xlabel("λ (nm)", fontsize=9, color='#aaa', labelpad=1)
ax_s.set_title("Spectre observé", fontsize=10, color='white', pad=4)
ax_i.set_facecolor('#0d0d20'); ax_i.set_xticks([]); ax_i.set_yticks([])
for sp in ax_i.spines.values(): sp.set_edgecolor('#333')
ax_i.set_xlim(0, 1); ax_i.set_ylim(0, 1)
c_n, c_p, c_s, c_i = (Calque(anim, a) for a in (ax_n, ax_p, ax_s, ax_i))

# ============================================================
# WIDGETS
# ============================================================

ax_r = fig.add_axes([0.37, 0.27, 0.12, 0.12]); ax_r.set_facecolor('#0d0d20')
for sp in ax_r.spines.values(): sp.set_edgecolor('#333')
radio = sans_blit(RadioButtons, ax_r, ['Émission', 'Absorption'], active=0, activecolor='#f1c40f')
for lbl in radio.labels:
    lbl.set_color('white'); lbl.set_fontsize(10)
try:
    radio.set_radio_props({'edgecolor': '#aaa', 'facecolor': '#f1c40f'})
except AttributeError:
    pass
a1 = fig.add_axes([0.40, 0.22, 0.20, 0.022]); a1.set_facecolor('#0d0d20')
sl_l = Slider(a1, 'λ du photon (nm)', 380, 780, valinit=656, valstep=1, color='#e74c3c')
sl_l.label.set_color('white'); sl_l.valtext.set_color('white'); sl_l.label.set_fontsize(8.5)
anim.curseur(sl_l)
axb = fig.add_axes([0.50, 0.30, 0.12, 0.05])
btn = sans_blit(Button, axb, 'Exciter / envoyer', color='#1f4e79', hovercolor='#1f4e79')
btn.label.set_color('white')

rng = np.random.default_rng(5)
etat = {'mode': 'Émission', 't': 0.0, 'p': 3, 'n': 2, 'raies': set(), 'absorbe': None, 'niveau': 1}

def nouvel_evenement(event=None):
    etat['t'] = 0.0
    if etat['mode'] == 'Émission':
        n = 2 if rng.random() < 0.75 else 1
        p = int(rng.integers(n + 1, NIV + 1))
        etat['p'], etat['n'] = p, n
    else:
        lam = sl_l.val
        etat['absorbe'] = None
        for p in range(3, NIV + 1):
            if abs(lam_transition(p, 2) - lam) < 2.0:
                etat['absorbe'] = p

# ============================================================
# TRACÉS
# ============================================================

def update(dt):
    etat['t'] += dt
    t = etat['t']
    mode = etat['mode']
    if t > 4.0:
        nouvel_evenement()
        t = 0.0
    c = c_n
    c.debut()
    c_p.debut()
    if mode == 'Émission':
        p, n = etat['p'], etat['n']
        lam = lam_transition(p, n)
        col = couleur_lambda(lam)
        u = np.clip((t - 0.8) / 0.6, 0, 1)
        y = E(p) + (E(n) - E(p)) * u
        c.ligne([5], [y], 'o', color='#f1c40f', ms=12, mec='white', zorder=6)
        if t > 0.8:
            c.fleche(4.0, E(p), 4.0, E(n), color=col, lw=2.5, taille=14)
            c.texte(3.7, (E(p) + E(n)) / 2, f"ΔE = {fmt(E(p) - E(n))} eV", color=col, fontsize=9, ha='right',
                    va='center')
        if t > 1.4:
            xph = 1 + (t - 1.4) * 3.2
            xs = np.linspace(xph - 1.2, xph + 1.2, 120)
            env = np.exp(-((xs - xph) / 0.6)**2)
            c_p.ligne(xs, 2.0 * env * np.sin(2 * np.pi * (xs - xph) * 4 * 656 / max(lam, 1)), color=col, lw=2.2)
            if lam <= 780 and lam >= 380:
                etat['raies'].add((p, n))
        txt_ev = f"transition n = {p} → n = {n} : émission d'un photon"
    else:
        lam = sl_l.val
        col = couleur_lambda(lam)
        pa = etat['absorbe']
        xph = 1 + t * 3.0
        if xph < 5 or pa is None:
            xs = np.linspace(xph - 1.2, xph + 1.2, 120)
            env = np.exp(-((xs - xph) / 0.6)**2)
            c_p.ligne(xs, 2.0 * env * np.sin(2 * np.pi * (xs - xph) * 4 * 656 / lam), color=col, lw=2.2)
        yel = E(2)
        if pa is not None and xph >= 5:
            u = np.clip((xph - 5) / 1.5, 0, 1)
            yel = E(2) + (E(pa) - E(2)) * u
            c.fleche(4.0, E(2), 4.0, E(pa), color=col, lw=2.5, taille=14)
        c.ligne([5], [yel], 'o', color='#f1c40f', ms=12, mec='white', zorder=6)
        c_p.ligne([5], [0], 'o', color='#566573', ms=30, alpha=0.5)
        c_p.texte(5, -2.5, 'atome (niveau n = 2)', color='#aaa', fontsize=8.5, ha='center')
        txt_ev = (f"photon ABSORBÉ : l'atome passe de n = 2 à n = {pa}" if pa else
                  "photon NON absorbé : son énergie ne correspond à aucun écart entre niveaux")
    c.fin()
    c_p.texte(0.2, 2.6, txt_ev, color='white', fontsize=9.5, va='top')
    c_p.fin()

    # --- Spectre
    c = c_s
    c.debut()
    if mode == 'Émission':
        for p, n in etat['raies']:
            l_ = lam_transition(p, n)
            c.rectangle(l_ - 1.5, 0, 3, 1, facecolor=couleur_lambda(l_))
        c.texte(385, 0.85, 'spectre de raies d\'émission', color='#aaa', fontsize=8, va='top')
    else:
        for k in range(80):
            l0 = 380 + k * 5
            c.rectangle(l0, 0, 5.2, 1, facecolor=couleur_lambda(l0 + 2.5))
        for p in range(3, NIV + 1):
            l_ = lam_transition(p, 2)
            c.rectangle(l_ - 1.5, 0, 3, 1, facecolor='black')
        c.vligne(sl_l.val, color='white', lw=1.5, ls='--')
        c.texte(385, 0.85, "spectre d'absorption (raies noires)", color='black', fontsize=8, va='top')
    c.fin()

    # --- Panneau
    c = c_i
    c.debut()
    T = ax_i.transAxes
    Eph = H * C / (lam * 1e-9)
    nu = C / (lam * 1e-9)
    lignes = [
        ("Double modèle de la lumière", '#f1c40f', 11, 'bold', False),
        (r"$\lambda = \dfrac{c}{\nu} \qquad E = h\,\nu = \dfrac{h\,c}{\lambda}$", 'white', 14, 'normal', True),
        (f"λ = {lam:.0f} nm   ν = {nu / 1e14:.2f} × 10¹⁴ Hz".replace('.', ','), 'white', 10, 'normal', False),
        (f"E = {Eph * 1e19:.2f} × 10⁻¹⁹ J = {Eph / EV:.2f} eV".replace('.', ','), 'white', 10.5, 'bold', False),
        ("", None, 0, '', False),
        ("Quantification de l'énergie", '#f1c40f', 11, 'bold', False),
        (r"$E_n = -\dfrac{13{,}6}{n^2}\ \mathrm{eV}$  (hydrogène)", 'white', 13, 'normal', True),
        ("L'atome ne peut avoir que certaines énergies.", '#ccc', 9.5, 'normal', False),
        ("", None, 0, '', False),
        ("Émission ou absorption d'un photon", '#f1c40f', 11, 'bold', False),
        (r"$|\Delta E| = E_p - E_n = h\,\nu = \dfrac{h\,c}{\lambda}$", 'white', 13, 'normal', True),
        ("Seuls les photons d'énergie égale à un écart entre", '#ccc', 9.5, 'normal', False),
        ("niveaux sont émis ou absorbés : spectre de RAIES,", '#ccc', 9.5, 'normal', False),
        ("caractéristique de l'élément chimique.", '#ccc', 9.5, 'normal', False),
        ("Raies visibles de H : 656, 486, 434, 410 nm (vers n = 2).", '#aaa', 9, 'normal', False),
    ]
    y = 0.97
    for txt, col_, taille, poids, maths in lignes:
        if not txt:
            y -= 0.02
            continue
        c.texte(0.05, y, txt, transform=T, color=col_, fontsize=taille, fontweight=poids, va='top')
        y -= 0.085 if maths else 0.045
    c.fin()

# ============================================================
# ÉVÉNEMENTS
# ============================================================

def on_mode(label):
    etat['mode'] = label
    etat['raies'] = set()
    nouvel_evenement()

radio.on_clicked(on_mode)
btn.on_clicked(nouvel_evenement)
sl_l.on_changed(lambda v: nouvel_evenement() if etat['mode'] == 'Absorption' else None)

# ============================================================
# LANCEMENT
# ============================================================

anim.ajouter(titre)
# ============================================================
# ÉTAPES DE L'EXPLICATION
# ============================================================

def emettre(p, n):
    if etat['mode'] != 'Émission':
        radio.set_active(0)
    etat['p'], etat['n'], etat['t'] = p, n, 0.0

def absorber(lam):
    if etat['mode'] != 'Absorption':
        radio.set_active(1)
    if sl_l.val != lam:
        sl_l.set_val(lam)
    nouvel_evenement()

ETAPES = [
    dict(titre="1. La lumière : une onde",
         texte="Dans le modèle ondulatoire, une radiation lumineuse est caractérisée par sa longueur d'onde λ (ou sa "
               "fréquence ν). Le visible s'étend de 400 à 800 nm environ.",
         eq=r"$\lambda = \dfrac{c}{\nu} \qquad c = 3{,}00 \times 10^{8}\ \mathrm{m/s}$",
         action=lambda: emettre(3, 2), cible=lambda: (ax_s, 0.5, 0.5, 'axes'), duree=11),
    dict(titre="2. La lumière : des photons",
         texte="Dans le modèle particulaire, la lumière est un flux de photons, des « grains » d'énergie sans masse. "
               "Plus la longueur d'onde est courte, plus le photon est énergétique.",
         eq=r"$E = h\,\nu = \dfrac{h\,c}{\lambda} \qquad h = 6{,}63 \times 10^{-34}\ \mathrm{J\,s}$",
         cible=lambda: (ax_i, 0.4, 0.86, 'axes'), duree=12),
    dict(titre="3. L'énergie de l'atome est quantifiée",
         texte="L'atome ne peut posséder que certaines valeurs d'énergie : ses niveaux d'énergie. Le niveau le plus "
               "bas (n = 1) est l'état fondamental ; les autres sont des états excités.",
         eq=r"$E_n = -\dfrac{13{,}6}{n^2}\ \mathrm{eV}$",
         cible=lambda: (ax_n, 5, -13.6), duree=12),
    dict(titre="4. L'émission d'un photon",
         texte="Un atome excité (n = 3) se désexcite vers n = 2 : il émet un photon dont l'énergie est exactement "
               "l'écart entre les deux niveaux. C'est la raie rouge de l'hydrogène.",
         eq=r"$\Delta E = E_3 - E_2 = 1{,}89\ \mathrm{eV} \;\Rightarrow\; \lambda = \dfrac{hc}{\Delta E} = 656\ \mathrm{nm}$",
         action=lambda: emettre(3, 2), cible=lambda: (ax_n, 4, -2.5), duree=13),
    dict(titre="5. Un spectre de raies",
         texte="Les différentes transitions vers n = 2 donnent les raies visibles de l'hydrogène : 656, 486, 434 et "
               "410 nm. L'ensemble forme le spectre de raies d'émission.",
         eq=r"$\mathrm{raies} : 656,\ 486,\ 434,\ 410\ \mathrm{nm}$",
         action=lambda: emettre(4, 2), cible=lambda: (ax_s, 0.6, 0.5, 'axes'), duree=13),
    dict(titre="6. L'absorption",
         texte="Un photon de 486 nm a exactement l'énergie de l'écart entre n = 2 et n = 4 : il est absorbé, l'atome "
               "passe au niveau 4.",
         eq=r"$E_{photon} = E_4 - E_2 = 2{,}55\ \mathrm{eV}$",
         action=lambda: absorber(486), cible=lambda: (ax_n, 4, -1.5), duree=12),
    dict(titre="7. Un photon non absorbé",
         texte="Un photon de 600 nm n'a pas une énergie égale à un écart entre niveaux : il traverse le gaz sans être "
               "absorbé.",
         eq=r"$E_{photon} \neq E_p - E_n \;\Rightarrow\; \mathrm{pas\ d'absorption}$",
         action=lambda: absorber(600), cible=lambda: (ax_p, 5, 0), duree=11),
    dict(titre="8. Le spectre d'absorption",
         texte="Éclairé en lumière blanche, le gaz absorbe les mêmes radiations qu'il sait émettre : des raies noires "
               "apparaissent aux mêmes longueurs d'onde. C'est l'empreinte de l'élément.",
         eq=r"$\mathrm{raies\ d'absorption} = \mathrm{raies\ d'émission}$",
         action=lambda: absorber(656), cible=lambda: (ax_s, 0.7, 0.5, 'axes'), duree=12),
]

guide = Guide(anim, ETAPES)
guide.lancer(update)

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. Calculez l'énergie (en eV) d'un photon de longueur d'onde 656 nm.
# 2. Quelle transition de l'hydrogène correspond à la raie rouge ?
# 3. Absorption : envoyez des photons de 600 nm, puis de 486 nm. Lesquels
#    sont absorbés ? Pourquoi ?
# 4. Pourquoi les transitions vers n = 1 ne donnent-elles pas de raies
#    visibles ? (ultraviolet)
