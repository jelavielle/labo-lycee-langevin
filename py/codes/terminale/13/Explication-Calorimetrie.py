# ============================================================
# VERSION EXPLIQUÉE : bandeau d'explications pas à pas en bas de la
# fenêtre (◀ ▶, lecture automatique, flèches du clavier).
# ANIMATION : Calorimétrie — méthode des mélanges (TP 16 virtuel)
# Niveau : Terminale spécialité (chapitre 13)
# Environnement : Thonny ou EduPython / Python 3 + numpy + matplotlib
# Créé le 04/10/2026
# ============================================================
# Système {contenu du calorimètre + calorimètre}, supposé isolé :
# la somme des énergies reçues est nulle (ΔU = Q = 0). Pour un corps
# incompressible :  ΔU = m·c·ΔT  (ou C·ΔT avec C la capacité thermique).
#
# PARTIE 1 — capacité thermique C_calo du calorimètre :
#   eau froide m1 à T1 dans le calorimètre, on verse l'eau chaude m2 à T2.
#   m1·c_eau·(T3 − T1) + m2·c_eau·(T3 − T2) + C_calo·(T3 − T1) = 0
#   → C_calo = − c_eau·( m1(T3 − T1) + m2(T3 − T2) ) / (T3 − T1)
#
# PARTIE 2 — capacité thermique massique d'un métal :
#   métal m2 à T2 (température ambiante) dans le calorimètre, on verse
#   l'eau chaude m1 à T1.
#   m1·c_eau·(T3 − T1) + C_calo·(T3 − T2) + m2·c_métal·(T3 − T2) = 0
#   → c_métal = − ( m1·c_eau·(T3 − T1) + C_calo·(T3 − T2) ) / ( m2·(T3 − T2) )
#
# La capacité thermique du calorimètre est tirée au hasard (entre 100 et
# 200 J/K) : comme en TP, il faut la mesurer.
# ============================================================

import time
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button, RadioButtons
from matplotlib.transforms import Bbox

# ============================================================
# DONNÉES
# ============================================================

C_EAU = 4180.0                       # J·K⁻¹·kg⁻¹
METAUX = {'Aluminium': 897, 'Cuivre': 385, 'Plomb': 129, 'Fer': 449}
T_AMB = 20.0                         # température de la salle (°C)
DUREE = 60.0                         # durée du graphique (s)
PARTIE1, PARTIE2 = '1. Capacité du calorimètre', '2. Capacité massique d\'un métal'
rng = np.random.default_rng()
C_CALO_VRAIE = float(rng.integers(100, 201))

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
titre = fig.suptitle("Calorimétrie : la méthode des mélanges", fontsize=13,
                     fontweight='bold', color='white')
anim = Animateur(fig)

ax_s = fig.add_axes([0.02, 0.30, 0.30, 0.62])
ax_T = fig.add_axes([0.37, 0.55, 0.33, 0.36])
ax_i = fig.add_axes([0.73, 0.30, 0.26, 0.61])

ax_s.set_xlim(0, 10); ax_s.set_ylim(0, 12); ax_s.axis('off')
ax_s.set_title("Le calorimètre (vue en coupe)", fontsize=10, color='white', pad=4)
# Calorimètre : double paroi
ax_s.add_patch(mpl.patches.Rectangle((1.5, 1.0), 6.0, 7.0, facecolor='#7f8c8d', zorder=1))
ax_s.add_patch(mpl.patches.Rectangle((2.0, 1.5), 5.0, 6.5, facecolor='#111', zorder=2))
ax_s.add_patch(mpl.patches.Rectangle((2.2, 1.7), 4.6, 6.3, facecolor='#d5d8dc', zorder=2))
ax_s.add_patch(mpl.patches.Rectangle((2.35, 1.85), 4.3, 6.15, facecolor='#0b0b16', zorder=2))
ax_s.text(4.5, 0.5, "double paroi sous vide", color='#aaa', fontsize=8, ha='center')
c_s = Calque(anim, ax_s)

ax_T.set_facecolor('#080818')
ax_T.set_title("Température lue sur le thermomètre", fontsize=10, color='white', pad=4)
ax_T.set_xlim(0, DUREE); ax_T.set_ylim(10, 90)
ax_T.set_xlabel("t (s)", fontsize=9, color='#aaa')
ax_T.set_ylabel("θ (°C)", fontsize=9, color='#aaa')
ax_T.tick_params(colors='#aaa', labelsize=8)
ax_T.grid(True, alpha=0.15, color='#444')
for sp in ax_T.spines.values(): sp.set_edgecolor('#333')
courbe, = ax_T.plot([], [], color='#e67e22', lw=2.4)
anim.ajouter(courbe)
c_T = Calque(anim, ax_T)

ax_i.set_facecolor('#0d0d20')
ax_i.set_xticks([]); ax_i.set_yticks([])
for sp in ax_i.spines.values(): sp.set_edgecolor('#333')
c_i = Calque(anim, ax_i)

# ============================================================
# WIDGETS
# ============================================================

axs = [fig.add_axes([0.45, y, 0.22, 0.022]) for y in (0.43, 0.39, 0.35, 0.31, 0.27)]
for a in axs:
    a.set_facecolor('#0d0d20')
sl_m1 = Slider(axs[0], 'm1 (g)', 100, 300, valinit=200, valstep=10, color='#5dade2')
sl_T1 = Slider(axs[1], 'θ1 (°C)', 10, 80, valinit=20, valstep=0.5, color='#5dade2')
sl_m2 = Slider(axs[2], 'm2 (g)', 50, 300, valinit=200, valstep=10, color='#e74c3c')
sl_T2 = Slider(axs[3], 'θ2 (°C)', 10, 80, valinit=65, valstep=0.5, color='#e74c3c')
sl_fuite = Slider(axs[4], 'Pertes thermiques', 0, 10, valinit=0, valstep=0.5, color='#888')
for sl in (sl_m1, sl_T1, sl_m2, sl_T2, sl_fuite):
    sl.label.set_color('white'); sl.valtext.set_color('white')
    anim.curseur(sl)

def creer_radio(rect, titre_r, options):
    ax = fig.add_axes(rect)
    ax.set_facecolor('#0d0d20')
    ax.set_title(titre_r, fontsize=9, color='white', pad=3, loc='left')
    for sp in ax.spines.values(): sp.set_edgecolor('#333')
    r = sans_blit(RadioButtons, ax, options, active=0, activecolor='#f1c40f')
    for lbl in r.labels:
        lbl.set_color('white'); lbl.set_fontsize(9)
    try:
        r.set_radio_props({'edgecolor': '#aaa', 'facecolor': '#f1c40f'})
    except AttributeError:
        pass
    return r

radio_partie = creer_radio([0.02, 0.10, 0.20, 0.11], "Expérience", [PARTIE1, PARTIE2])
radio_metal = creer_radio([0.23, 0.04, 0.12, 0.17], "Métal (partie 2)", list(METAUX))

ax_b1 = fig.add_axes([0.40, 0.10, 0.10, 0.06])
ax_b2 = fig.add_axes([0.52, 0.10, 0.10, 0.06])
ax_b3 = fig.add_axes([0.64, 0.10, 0.10, 0.06])
ax_b4 = fig.add_axes([0.76, 0.10, 0.12, 0.06])
btn_verser = sans_blit(Button, ax_b1, 'Verser', color='#922b21', hovercolor='#b03a2e')
btn_rel = sans_blit(Button, ax_b2, 'Recommencer', color='#1f4e79', hovercolor='#2e6da4')
btn_lire = sans_blit(Button, ax_b3, 'Relever θ3', color='#1e8449', hovercolor='#27ae60')
btn_rev = sans_blit(Button, ax_b4, 'Révéler C_calo', color='#333344', hovercolor='#444466')
for b in (btn_verser, btn_rel, btn_lire, btn_rev):
    b.label.set_color('white')
fig.text(0.40, 0.04, "Réglez les masses et températures, cliquez sur « Verser », attendez que "
         "la température soit stable, puis « Relever θ3 ».", color='#888', fontsize=9)

# ============================================================
# SIMULATION : eau, calorimètre et métal échangent de l'énergie
# ============================================================

etat = {'partie': PARTIE1, 'metal': 'Aluminium', 'revele': False, 'C_mesure': None}

def recommencer(event=None):
    p1 = etat['partie'] == PARTIE1
    etat.update(t=0.0, verse=False, a_verser=0.0, tt=[], TT=[], T3=None,
                m_eau=sl_m1.val / 1000 if p1 else 0.0,
                T_eau=sl_T1.val if p1 else sl_T2.val,
                T_calo=sl_T1.val if p1 else sl_T2.val,
                T_met=sl_T2.val)

def verser(event=None):
    if not etat['verse']:
        etat['verse'] = True
        etat['a_verser'] = (sl_m2.val if etat['partie'] == PARTIE1 else sl_m1.val) / 1000

def avancer(dt):
    p1 = etat['partie'] == PARTIE1
    n = 20
    h = dt / n
    T_verse = sl_T2.val if p1 else sl_T1.val
    for _ in range(n):
        # Versement (environ 2 s) : mélange immédiat avec l'eau déjà présente
        if etat['a_verser'] > 0:
            dm = min(etat['a_verser'], 0.12 * h)
            m = etat['m_eau']
            etat['T_eau'] = (m * etat['T_eau'] + dm * T_verse) / (m + dm)
            etat['m_eau'] += dm
            etat['a_verser'] -= dm
        Ce = etat['m_eau'] * C_EAU
        if Ce <= 0:
            continue
        # Échanges thermiques (puissances en W)
        P_calo = 12.0 * (etat['T_eau'] - etat['T_calo'])
        P_met = 0.0
        if not p1:
            m_met = sl_m2.val / 1000
            P_met = 8.0 * (etat['T_eau'] - etat['T_met'])
            etat['T_met'] += P_met * h / (m_met * METAUX[etat['metal']])
        P_fuite = 0.4 * sl_fuite.val * (etat['T_eau'] - T_AMB)
        etat['T_calo'] += P_calo * h / C_CALO_VRAIE
        etat['T_eau'] -= (P_calo + P_met + P_fuite) * h / Ce
    etat['t'] += dt

# ============================================================
# TRACÉS
# ============================================================

def couleur(T):
    f = np.clip((T - 10) / 70, 0, 1)
    return (0.2 + 0.75 * f, 0.4 + 0.1 * (1 - f), 0.9 - 0.7 * f)

def update(dt):
    p1 = etat['partie'] == PARTIE1
    if etat['verse'] or not p1:
        if etat['verse']:
            avancer(dt)
            if etat['t'] <= DUREE:
                etat['tt'].append(etat['t']); etat['TT'].append(etat['T_eau'])
    courbe.set_data(etat['tt'], etat['TT'])
    stable = (len(etat['TT']) > 30 and etat['a_verser'] <= 0 and
              abs(etat['TT'][-1] - etat['TT'][-30]) < 0.03)

    # --- Calorimètre
    c = c_s
    c.debut()
    h_eau = 5.6 * etat['m_eau'] / 0.6
    if h_eau > 0:
        c.rectangle(2.35, 1.85, 4.3, h_eau, facecolor=couleur(etat['T_eau']), alpha=0.85,
                    zorder=3)
    if not p1:                                       # bloc de métal
        c.rectangle(3.6, 1.95, 1.8, 1.2, facecolor='#b7950b' if etat['metal'] == 'Cuivre'
                    else '#aab7b8', edgecolor='white', lw=1, zorder=4)
        c.texte(4.5, 2.55, etat['metal'], color='black', fontsize=8, ha='center', va='center',
                zorder=5)
    # Thermomètre
    c.ligne([6.0, 6.0], [1.9, 10.2], color='white', lw=3, zorder=5)
    c.texte(6.0, 10.6, f"{etat['T_eau']:.1f} °C", color='#2ecc71', fontsize=13, ha='center',
            family='monospace', fontweight='bold',
            bbox=dict(boxstyle='round,pad=0.3', facecolor='black', edgecolor='#2ecc71'))
    if etat['a_verser'] > 0:                        # filet d'eau versée
        T_v = sl_T2.val if p1 else sl_T1.val
        c.rectangle(3.4, 1.85 + h_eau, 0.25, 10.5 - h_eau, facecolor=couleur(T_v), alpha=0.8,
                    zorder=3)
    if not etat['verse']:
        T_v = sl_T2.val if p1 else sl_T1.val
        m_v = sl_m2.val if p1 else sl_m1.val
        c.texte(2.0, 10.6, f"à verser :\n{m_v:.0f} g à {T_v:.1f} °C", color=couleur(T_v),
                fontsize=9, ha='center')
    c.fin()

    # --- Graphique
    c = c_T
    c.debut()
    if etat['T3'] is not None:
        c.hligne(etat['T3'], color='#2ecc71', lw=1, ls='--')
        c.texte(DUREE * 0.98, etat['T3'] + 1.5, f"θ3 = {etat['T3']:.1f} °C", color='#2ecc71',
                fontsize=9, ha='right')
    if stable:
        c.texte(DUREE * 0.02, 85, "température stable : relevez θ3", color='#2ecc71',
                fontsize=9, va='top')
    c.fin()
    tracer_bilan()

def tracer_bilan():
    c = c_i
    c.debut()
    T = ax_i.transAxes
    p1 = etat['partie'] == PARTIE1
    m1, T1, m2, T2 = sl_m1.val / 1000, sl_T1.val, sl_m2.val / 1000, sl_T2.val
    lignes = [("Bilan d'énergie (système isolé)", '#f1c40f', 10.5, 'bold')]
    if p1:
        lignes += [("m1·c_eau·(θ3−θ1) + m2·c_eau·(θ3−θ2)", '#ccc', 9, 'normal'),
                   ("   + C_calo·(θ3−θ1) = 0", '#ccc', 9, 'normal')]
    else:
        lignes += [("m1·c_eau·(θ3−θ1) + C_calo·(θ3−θ2)", '#ccc', 9, 'normal'),
                   ("   + m2·c_métal·(θ3−θ2) = 0", '#ccc', 9, 'normal')]
    lignes.append(("", None, 0, ''))
    T3 = etat['T3']
    if T3 is None:
        lignes.append(("θ3 pas encore relevé.", '#888', 9.5, 'normal'))
    elif p1:
        Q1 = m1 * C_EAU * (T3 - T1)
        Q2 = m2 * C_EAU * (T3 - T2)
        C = -(Q1 + Q2) / (T3 - T1) if abs(T3 - T1) > 1e-6 else float('nan')
        etat['C_mesure'] = C
        lignes += [(f"θ3 = {T3:.1f} °C", '#2ecc71', 10, 'bold'),
                   (f"eau froide reçoit : {Q1:+.0f} J", '#5dade2', 9.5, 'normal'),
                   (f"eau chaude reçoit : {Q2:+.0f} J", '#e74c3c', 9.5, 'normal'),
                   (f"calorimètre reçoit : {-(Q1 + Q2):+.0f} J", '#aaa', 9.5, 'normal'),
                   ("", None, 0, ''),
                   ("C_calo = −c_eau·(m1(θ3−θ1) + m2(θ3−θ2))", '#ccc', 9, 'normal'),
                   ("          / (θ3 − θ1)", '#ccc', 9, 'normal'),
                   (f"C_calo = {C:.0f} J/K", '#f1c40f', 11, 'bold'),
                   (f"masse en eau : m_c = C_calo / c_eau = {1000 * C / C_EAU:.0f} g", '#ccc',
                    9, 'normal')]
    else:
        C = etat['C_mesure'] if etat['C_mesure'] else C_CALO_VRAIE
        Qe = m1 * C_EAU * (T3 - T1)
        cm = -(Qe + C * (T3 - T2)) / (m2 * (T3 - T2)) if abs(T3 - T2) > 1e-6 else float('nan')
        lignes += [(f"θ3 = {T3:.1f} °C", '#2ecc71', 10, 'bold'),
                   (f"C_calo = {C:.0f} J/K " + ("(mesurée en partie 1)" if etat['C_mesure']
                                                 else "(valeur de référence)"), '#ccc', 9, 'normal'),
                   (f"eau chaude reçoit : {Qe:+.0f} J", '#e74c3c', 9.5, 'normal'),
                   ("c_métal = −(m1·c_eau·(θ3−θ1) + C_calo·(θ3−θ2))", '#ccc', 9, 'normal'),
                   ("          / (m2·(θ3−θ2))", '#ccc', 9, 'normal'),
                   (f"c_métal = {cm:.0f} J·K⁻¹·kg⁻¹", '#f1c40f', 11, 'bold'),
                   (f"valeur des tables ({etat['metal']}) : {METAUX[etat['metal']]}", '#aaa', 9.5,
                    'normal')]
    if etat['revele']:
        lignes += [("", None, 0, ''),
                   (f"Valeur vraie : C_calo = {C_CALO_VRAIE:.0f} J/K", '#e67e22', 10, 'bold')]
    y = 0.96
    for txt, col, taille, poids in lignes:
        if not txt:
            y -= 0.03
            continue
        c.texte(0.04, y, txt, transform=T, color=col, fontsize=taille, fontweight=poids,
                va='top')
        y -= 0.058
    c.fin()

# ============================================================
# ÉVÉNEMENTS
# ============================================================

def relever(event):
    if etat['verse']:
        etat['T3'] = round(etat['T_eau'], 1)

def reveler(event):
    etat['revele'] = not etat['revele']

def on_partie(label):
    etat['partie'] = label
    if label == PARTIE2:                 # réglages du TP : eau chaude sur métal froid
        sl_T1.set_val(65); sl_T2.set_val(T_AMB)
    else:
        sl_T1.set_val(T_AMB); sl_T2.set_val(65)
    recommencer()

def on_metal(label):
    etat['metal'] = label
    recommencer()

def on_reglage(val):
    if not etat['verse']:
        recommencer()

for sl in (sl_m1, sl_T1, sl_m2, sl_T2):
    sl.on_changed(on_reglage)
radio_partie.on_clicked(on_partie)
radio_metal.on_clicked(on_metal)
btn_verser.on_clicked(verser)
btn_rel.on_clicked(recommencer)
btn_lire.on_clicked(relever)
btn_rev.on_clicked(reveler)

# ============================================================
# LANCEMENT
# ============================================================

recommencer()
anim.ajouter(titre)
# ============================================================
# ÉTAPES DE L'EXPLICATION
# ============================================================

def partie1(fuite=0, verse=False):
    radio_partie.set_active(0)
    sl_m1.set_val(200); sl_T1.set_val(20); sl_m2.set_val(200); sl_T2.set_val(65)
    sl_fuite.set_val(fuite)
    recommencer()
    if verse:
        verser()

def partie2():
    radio_partie.set_active(1)
    radio_metal.set_active(0)
    sl_m1.set_val(200); sl_m2.set_val(200)
    recommencer()
    verser()

ETAPES = [
    dict(titre="1. Un système isolé",
         texte="Le calorimètre est une enceinte à double paroi (vide entre les parois) : il n'échange "
               "presque pas d'énergie avec l'extérieur. Pour le système {contenu + calorimètre}, la somme "
               "des énergies reçues est nulle.",
         eq=r"$\sum Q_i = 0$",
         action=lambda: partie1(), cible=lambda: (ax_s, 4.5, 4.0), duree=12),
    dict(titre="2. Énergie reçue par un corps",
         texte="On verse 200 g d'eau à 65 °C sur 200 g d'eau à 20 °C. Pour un corps incompressible, "
               "l'énergie reçue est proportionnelle à sa variation de température : elle est négative "
               "pour l'eau chaude (elle cède de l'énergie).",
         eq=r"$Q = m\,c\,\Delta\theta$",
         action=lambda: partie1(verse=True), cible=lambda: (ax_s, 3.5, 7.0), duree=14),
    dict(titre="3. L'équilibre thermique",
         texte="La température devient la même partout : θ3. Sans calorimètre, on aurait 42,5 °C (moyenne) ; "
               "on trouve moins, car le calorimètre a lui aussi absorbé de l'énergie.",
         eq=r"$m_1 c\,(\theta_3-\theta_1) + m_2 c\,(\theta_3-\theta_2) + C\,(\theta_3-\theta_1) = 0$",
         cible=lambda: (ax_T, 50.0, etat['T_eau']), duree=18),
    dict(titre="4. La capacité thermique du calorimètre",
         texte="On relève θ3 et on isole C dans le bilan. (Le bouton « Révéler C_calo » donne la valeur "
               "vraie, tirée au hasard, pour vérifier.)",
         eq=r"$C = -\dfrac{c\,[\,m_1(\theta_3-\theta_1)+m_2(\theta_3-\theta_2)\,]}{\theta_3-\theta_1}$",
         action=lambda: relever(None), cible=lambda: (ax_i, 0.5, 0.42), duree=15),
    dict(titre="5. Un calorimètre imparfait",
         texte="Avec des pertes thermiques, la température redescend lentement après le mélange : il faut "
               "relever θ3 dès qu'elle est stable, sinon on surestime la capacité du calorimètre.",
         eq=r"$\sum Q_i = Q_{\mathrm{pertes}} < 0$",
         action=lambda: partie1(fuite=6, verse=True), cible=lambda: (ax_T, 50.0, etat['T_eau']),
         duree=16),
    dict(titre="6. Capacité thermique massique d'un métal",
         texte="On verse 200 g d'eau chaude sur un bloc d'aluminium à température ambiante. L'eau cède "
               "de l'énergie au métal et au calorimètre. On relève θ3 et on en déduit c_métal, à "
               "comparer à la valeur des tables (897 J·K⁻¹·kg⁻¹).",
         eq=r"$c_{\mathrm{métal}} = -\dfrac{m_1 c\,(\theta_3-\theta_1) + C\,(\theta_3-\theta_2)}{m_2\,(\theta_3-\theta_2)}$",
         action=partie2, cible=lambda: (ax_s, 4.5, 2.5), duree=22),
    dict(titre="7. Le résultat",
         texte="On relève θ3 : la valeur obtenue est proche de celle des tables. L'écart vient de la "
               "précision de la mesure de θ3 et de celle de C.",
         eq=r"$c_{\mathrm{Al}} \approx 9 \times 10^2\ \mathrm{J\,K^{-1}\,kg^{-1}}$",
         action=lambda: relever(None), cible=lambda: (ax_i, 0.5, 0.45), duree=14),
]

guide = Guide(anim, ETAPES)
guide.lancer(update)

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. Partie 1 : m1 = m2 = 200 g, θ1 = 20 °C, θ2 = 65 °C. Sans calorimètre,
#    on attendrait θ3 = 42,5 °C (moyenne). Pourquoi θ3 est-il plus bas ?
#    Calculez C_calo, puis vérifiez avec « Révéler C_calo ».
# 2. Mettez des pertes thermiques : la température redescend lentement.
#    Quand faut-il relever θ3 ? Quelle erreur commet-on sur C_calo ?
# 3. Partie 2 : mesurez la capacité thermique massique de l'aluminium, puis
#    celle du plomb. Comparez avec les valeurs des tables.
