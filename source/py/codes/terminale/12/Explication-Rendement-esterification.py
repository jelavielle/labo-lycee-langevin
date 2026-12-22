# ============================================================
# VERSION EXPLIQUÉE : bandeau d'explications pas à pas en bas de la
# fenêtre (◀ ▶, lecture automatique, flèches du clavier).
# ANIMATION : Optimiser le rendement d'une estérification
# Niveau : Terminale spécialité (chapitre 12)
# Environnement : Thonny ou EduPython / Python 3 + numpy + matplotlib
# Créé le 04/10/2026
# ============================================================
# RÉACTION :   acide  +  alcool  ⇌  ester  +  eau        (K ≈ 4)
#
#   Qr = n(ester) × n(eau) / ( n(acide) × n(alcool) )
#   Le système évolue dans le sens direct tant que Qr < K,
#   et s'arrête (équilibre) quand Qr = K.
#
#   Rendement :  η = n(ester) obtenu / n(ester) maximal (réaction totale)
#
# DEUX FAÇONS D'AUGMENTER LE RENDEMENT (cours) :
#   1. Introduire un réactif en EXCÈS : le dénominateur de Qr est plus grand,
#      il faut former plus d'ester pour que Qr atteigne K.
#   2. ÉLIMINER un produit au fur et à mesure (montage Dean-Stark : l'eau
#      est retirée) : le numérateur de Qr reste petit, Qr < K tout le temps,
#      la réaction continue jusqu'à épuisement du réactif limitant.
#
# MODÈLE (pour le professeur) :
#   vitesse = k × [ n(acide)·n(alcool) − n(ester)·n(eau) / K ]
#   (le temps est accéléré : quelques secondes au lieu de quelques heures)
# ============================================================

import time
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button, RadioButtons
from matplotlib.transforms import Bbox

# ============================================================
# PARAMÈTRES
# ============================================================

N_ACIDE_INIT  = 1.0     # quantité initiale d'acide (mol)
N_ALCOOL_INIT = 1.0     # quantité initiale d'alcool (mol)
K_INIT        = 4.0     # constante d'équilibre
VITESSE       = 0.35    # constante de vitesse du modèle
RETRAIT_EAU   = 1.2     # vitesse à laquelle le Dean-Stark retire l'eau
DUREE         = 30.0    # durée affichée (s)
REFLUX, DEAN  = 'Chauffage à reflux simple', 'Dean-Stark : on retire l\'eau'
COUL = {'acide': '#e74c3c', 'alcool': '#3498db', 'ester': '#2ecc71', 'eau': '#5dade2'}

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
titre = fig.suptitle("Optimiser le rendement d'une estérification :  "
                     "acide + alcool ⇌ ester + eau", fontsize=13, fontweight='bold',
                     color='white')
anim = Animateur(fig)

ax_bar   = fig.add_axes([0.04, 0.30, 0.25, 0.60])
ax_eta   = fig.add_axes([0.35, 0.62, 0.36, 0.28])
ax_Q     = fig.add_axes([0.35, 0.30, 0.36, 0.24])
ax_info  = fig.add_axes([0.75, 0.53, 0.24, 0.37])
ax_exces = fig.add_axes([0.785, 0.30, 0.195, 0.16])

def habiller(ax, titre_ax):
    ax.set_facecolor('#080818')
    ax.set_title(titre_ax, fontsize=10, color='white', pad=4)
    ax.tick_params(colors='#aaa', labelsize=8)
    ax.grid(True, alpha=0.15, color='#444')
    for sp in ax.spines.values(): sp.set_edgecolor('#333')

# --- Quantités de matière (diagramme en bâtons)
habiller(ax_bar, "Quantités de matière dans le ballon")
NOMS_BAR = ['acide', 'alcool', 'ester', 'eau', 'eau\nretirée']
ax_bar.set_xlim(-0.6, 4.6); ax_bar.set_ylim(0, 7)
ax_bar.set_xticks(range(5)); ax_bar.set_xticklabels(NOMS_BAR, color='white', fontsize=9)
ax_bar.set_ylabel("n (mol)", fontsize=9, color='#aaa')
ax_bar.axvline(3.5, color='#555', lw=1, ls=':')
ax_bar.plot([0.3, 0.9], [6.6, 6.6], color='white', lw=1.5, ls='--')
ax_bar.text(1.0, 6.6, "n(ester) maximal (réaction totale)", color='#ccc', fontsize=8,
            va='center')
c_bar = Calque(anim, ax_bar)

# --- Rendement au cours du temps
habiller(ax_eta, "Rendement η = n(ester) / n(ester) maximal")
ax_eta.set_xlim(0, DUREE); ax_eta.set_ylim(0, 105)
ax_eta.set_ylabel("η (%)", fontsize=9, color='#aaa')
ax_eta.tick_params(labelbottom=False)
ax_eta.axhline(100, color='#777', lw=1, ls=':')
courbe_prec, = ax_eta.plot([], [], color='#777', lw=1.5, ls='--', label='essai précédent')
courbe_eta, = ax_eta.plot([], [], color=COUL['ester'], lw=2.4, label='essai en cours')
ax_eta.legend(fontsize=8, facecolor='#0d0d20', labelcolor='white', edgecolor='#333',
              loc='lower right')
anim.ajouter(courbe_prec, courbe_eta)
c_eta = Calque(anim, ax_eta)

# --- Quotient de réaction au cours du temps
habiller(ax_Q, "Le quotient de réaction Qr évolue vers K")
ax_Q.set_xlim(0, DUREE); ax_Q.set_yscale('log'); ax_Q.set_ylim(1e-3, 1e2)
ax_Q.set_xlabel("t (s, temps accéléré)", fontsize=9, color='#aaa')
ax_Q.set_ylabel("Qr (échelle log)", fontsize=9, color='#aaa')
courbe_Q, = ax_Q.plot([], [], color='#f1c40f', lw=2.2)
anim.ajouter(courbe_Q)
c_Q = Calque(anim, ax_Q)

# --- Informations
ax_info.set_facecolor('#0d0d20')
ax_info.set_xticks([]); ax_info.set_yticks([])
for sp in ax_info.spines.values(): sp.set_edgecolor('#333')
c_info = Calque(anim, ax_info)

# --- Rendement à l'équilibre selon l'excès d'alcool
habiller(ax_exces, "η à l'équilibre selon l'excès d'alcool")
ax_exces.set_xlim(0, 5); ax_exces.set_ylim(0, 100)
ax_exces.set_xlabel("n(alcool) / n(acide)", fontsize=8, color='#aaa')
ax_exces.set_ylabel("η éq (%)", fontsize=8, color='#aaa')
c_exc = Calque(anim, ax_exces)

# ============================================================
# WIDGETS
# ============================================================

ax_s1 = fig.add_axes([0.13, 0.17, 0.25, 0.025])
ax_s2 = fig.add_axes([0.13, 0.12, 0.25, 0.025])
ax_s3 = fig.add_axes([0.13, 0.07, 0.25, 0.025])
for a in (ax_s1, ax_s2, ax_s3):
    a.set_facecolor('#0d0d20')
sl_acide = Slider(ax_s1, 'n(acide) initiale (mol)', 0.5, 5, valinit=N_ACIDE_INIT, valstep=0.5,
                  color=COUL['acide'])
sl_alcool = Slider(ax_s2, 'n(alcool) initiale (mol)', 0.5, 5, valinit=N_ALCOOL_INIT,
                   valstep=0.5, color=COUL['alcool'])
sl_K = Slider(ax_s3, 'Constante d\'équilibre K', 0.5, 10, valinit=K_INIT, valstep=0.5,
              color='#e67e22')
for sl in (sl_acide, sl_alcool, sl_K):
    sl.label.set_color('white'); sl.valtext.set_color('white')
    anim.curseur(sl)

ax_radio = fig.add_axes([0.45, 0.06, 0.22, 0.13])
ax_radio.set_facecolor('#0d0d20')
ax_radio.set_title("Montage", fontsize=9, color='white', pad=3, loc='left')
for sp in ax_radio.spines.values(): sp.set_edgecolor('#333')
radio = sans_blit(RadioButtons, ax_radio, [REFLUX, DEAN], active=0, activecolor='#f1c40f')
for lbl in radio.labels:
    lbl.set_color('white'); lbl.set_fontsize(9)
try:
    radio.set_radio_props({'edgecolor': '#aaa', 'facecolor': '#f1c40f'})
except AttributeError:
    pass

ax_b1 = fig.add_axes([0.71, 0.13, 0.13, 0.06])
ax_b2 = fig.add_axes([0.85, 0.13, 0.13, 0.06])
ax_b3 = fig.add_axes([0.71, 0.05, 0.13, 0.06])
btn_relancer = sans_blit(Button, ax_b1, 'Relancer', color='#1f4e79', hovercolor='#2e6da4')
btn_ajout = sans_blit(Button, ax_b2, '+ 1 mol d\'alcool', color='#1f4e79', hovercolor='#2e6da4')
btn_pause = sans_blit(Button, ax_b3, 'Pause', color='#333344', hovercolor='#444466')
for b in (btn_relancer, btn_ajout, btn_pause):
    b.label.set_color('white'); b.label.set_fontsize(10)
anim.ajouter(btn_pause.label, lent=True)
fig.text(0.85, 0.08, "(pendant la réaction :\n l'équilibre est déplacé)", color='#888',
         fontsize=8, va='center')

# ============================================================
# CALCULS
# ============================================================

etat = {'pause': False, 'dean': False, 'precedent': None}

def xi_equilibre(a, b, K):
    """Avancement à l'équilibre (départ sans produits) : x² / ((a−x)(b−x)) = K,
    trouvé par dichotomie entre 0 et min(a, b)."""
    bas, haut = 0.0, min(a, b)
    for _ in range(60):
        x = (bas + haut) / 2
        if x * x < K * (a - x) * (b - x):
            bas = x
        else:
            haut = x
    return (bas + haut) / 2

def relancer(event=None):
    if etat.get('temps') and len(etat['temps']) > 5:
        etat['precedent'] = (list(etat['temps']), list(etat['eta']))
    a, b = sl_acide.val, sl_alcool.val
    etat.update(t=0.0, n={'acide': a, 'alcool': b, 'ester': 0.0, 'eau': 0.0},
                eau_retiree=0.0, alcool_total=b, temps=[0.0], eta=[0.0], Q=[],
                tQ=[])

def Qr():
    n = etat['n']
    den = n['acide'] * n['alcool']
    return n['ester'] * n['eau'] / den if den > 1e-12 else np.inf

def n_max():
    """Quantité d'ester maximale (réaction totale) : réactif limitant."""
    return min(sl_acide.val, etat['alcool_total'])

def avancer(dt):
    n, K = etat['n'], sl_K.val
    pas = 20
    h = dt / pas
    for _ in range(pas):
        v = VITESSE * (n['acide'] * n['alcool'] - n['ester'] * n['eau'] / K)
        dx = v * h
        dx = min(dx, n['acide'], n['alcool']) if dx > 0 else max(dx, -n['ester'], -n['eau'])
        n['acide'] -= dx; n['alcool'] -= dx; n['ester'] += dx; n['eau'] += dx
        if etat['dean']:                     # le Dean-Stark retire l'eau formée
            r = RETRAIT_EAU * n['eau'] * h
            n['eau'] -= r
            etat['eau_retiree'] += r
    etat['t'] += dt

# ============================================================
# TRACÉS
# ============================================================

def tracer_barres():
    c = c_bar
    c.debut()
    n = etat['n']
    valeurs = [n['acide'], n['alcool'], n['ester'], n['eau'], etat['eau_retiree']]
    couleurs = [COUL['acide'], COUL['alcool'], COUL['ester'], COUL['eau'], COUL['eau']]
    for k, (v, col) in enumerate(zip(valeurs, couleurs)):
        c.rectangle(k - 0.35, 0, 0.7, v, facecolor=col, alpha=0.9 if k < 4 else 0.45)
        c.texte(k, v + 0.08, f'{v:.2f}', ha='center', color='white', fontsize=9)
    nm = n_max()
    c.ligne([1.55, 2.45], [nm, nm], color='white', lw=1.5, ls='--')
    c.fin()

def tracer_info():
    c = c_info
    c.debut()
    T = ax_info.transAxes
    q, K = Qr(), sl_K.val
    nm = n_max()
    eta = 100 * etat['n']['ester'] / nm if nm > 0 else 0
    if q < K * 0.98:
        etat_txt, coul = "Qr < K : la réaction avance\ndans le sens direct", '#2ecc71'
    elif q > K * 1.02:
        etat_txt, coul = "Qr > K : la réaction recule\n(sens indirect)", '#e74c3c'
    else:
        etat_txt, coul = "Qr = K : équilibre atteint,\nplus d'évolution", '#f1c40f'
    lignes = [
        ("Qr = n(ester)·n(eau) / (n(acide)·n(alcool))", '#ccc', 9, 'normal'),
        (f"Qr = {q:.3g}        K = {K:g}", 'white', 11, 'bold'),
        (etat_txt, coul, 10, 'bold'),
        ("", None, 0, ''),
        (f"Avancement  x = {etat['n']['ester']:.2f} mol", 'white', 10, 'normal'),
        (f"x maximal (réactif limitant) = {nm:.2f} mol", 'white', 10, 'normal'),
        (f"Rendement  η = {eta:.0f} %", COUL['ester'], 12, 'bold'),
    ]
    if etat['dean']:
        lignes.append(("Eau retirée : Qr reste < K,\nla réaction va jusqu'au bout", '#5dade2',
                       9, 'normal'))
    y = 0.95
    for txt, col, taille, poids in lignes:
        if not txt:
            y -= 0.05
            continue
        c.texte(0.04, y, txt, transform=T, color=col, fontsize=taille, fontweight=poids,
                va='top')
        y -= 0.13 if '\n' in txt else 0.095
    c.fin()

def tracer_exces():
    cle = (sl_acide.val, sl_alcool.val, sl_K.val)
    if etat.get('cle_exces') == cle:        # rien n'a changé : inutile de recalculer
        return
    etat['cle_exces'] = cle
    c = c_exc
    c.debut()
    a, K = sl_acide.val, sl_K.val
    r = np.linspace(0.1, 5, 60)
    eta = [100 * xi_equilibre(a, a * ri, K) / min(a, a * ri) for ri in r]
    c.ligne(r, eta, color='#e67e22', lw=1.8)
    rc = sl_alcool.val / a
    ec = 100 * xi_equilibre(a, sl_alcool.val, K) / min(a, sl_alcool.val)
    c.ligne([rc], [ec], 'o', color='white', ms=7)
    c.texte(min(rc + 0.15, 3.6), max(ec - 18, 5), f'{ec:.0f} %', color='white', fontsize=8.5)
    c.fin()

def tracer_courbes():
    courbe_eta.set_data(etat['temps'], etat['eta'])
    courbe_Q.set_data(etat['tQ'], etat['Q'])
    if etat['precedent'] is not None:
        courbe_prec.set_data(*etat['precedent'])
    K = sl_K.val
    c_Q.debut()
    c_Q.hligne(K, color='#e74c3c', lw=1.8, ls='--')
    c_Q.texte(DUREE * 0.98, K * 1.4, f'K = {K:g}', color='#e74c3c', fontsize=9, ha='right',
              fontweight='bold')
    c_Q.fin()
    # Rendement attendu à l'équilibre (reflux, sans ajout)
    c_eta.debut()
    a, b = sl_acide.val, sl_alcool.val
    if not etat['dean'] and etat['alcool_total'] == b:
        eq = 100 * xi_equilibre(a, b, K) / min(a, b)
        c_eta.hligne(eq, color=COUL['ester'], lw=1, ls=':')
        c_eta.texte(0.5, eq + 2.5, f'rendement à l\'équilibre : {eq:.0f} %',
                    color=COUL['ester'], fontsize=8.5)
    c_eta.fin()

def update(dt):
    if not etat['pause']:
        avancer(dt)
        t = etat['t']
        if t <= DUREE:
            nm = n_max()
            etat['temps'].append(t)
            etat['eta'].append(100 * etat['n']['ester'] / nm if nm > 0 else 0)
            q = Qr()
            if 0 < q < np.inf:
                etat['tQ'].append(t); etat['Q'].append(q)
    tracer_barres()
    tracer_info()
    tracer_courbes()
    tracer_exces()

# ============================================================
# ÉVÉNEMENTS
# ============================================================

def on_initial(val):
    relancer()

def on_radio(label):
    etat['dean'] = (label == DEAN)

def ajouter_alcool(event):
    etat['n']['alcool'] += 1.0
    etat['alcool_total'] += 1.0

def on_pause(event):
    etat['pause'] = not etat['pause']
    btn_pause.label.set_text('Reprendre' if etat['pause'] else 'Pause')

sl_acide.on_changed(on_initial)
sl_alcool.on_changed(on_initial)
radio.on_clicked(on_radio)
btn_relancer.on_clicked(relancer)
btn_ajout.on_clicked(ajouter_alcool)
btn_pause.on_clicked(on_pause)

# ============================================================
# LANCEMENT
# ============================================================

relancer()
# ============================================================
# ÉTAPES DE L'EXPLICATION
# ============================================================

def regler(acide=1.0, alcool=1.0, K=4.0, dean=0):
    sl_K.set_val(K)
    radio.set_active(dean)
    sl_acide.set_val(acide); sl_alcool.set_val(alcool)
    relancer()

ETAPES = [
    dict(titre="1. Une transformation non totale",
         texte="L'acide et l'alcool réagissent pour former un ester et de l'eau, mais l'ester et l'eau "
               "réagissent aussi pour redonner l'acide et l'alcool. Le système évolue vers un état "
               "d'équilibre où réactifs et produits coexistent.",
         eq=r"$\mathrm{acide + alcool \rightleftharpoons ester + eau}$",
         action=lambda: regler(), cible=lambda: (ax_bar, 2.0, 0.8), duree=13),
    dict(titre="2. Qr évolue jusqu'à K",
         texte="Au départ il n'y a pas de produits : Qr = 0 < K, la réaction avance dans le sens direct. "
               "Elle s'arrête quand Qr atteint la constante d'équilibre K = 4.",
         eq=r"$Q_r = \dfrac{n_{\mathrm{ester}}\;n_{\mathrm{eau}}}{n_{\mathrm{acide}}\;n_{\mathrm{alcool}}}$",
         cible=lambda: (ax_Q, 14.0, 4.0), duree=13),
    dict(titre="3. Un rendement limité",
         texte="Avec 1 mol d'acide et 1 mol d'alcool, l'équilibre est atteint pour 0,67 mol d'ester : le "
               "rendement plafonne à 67 %.",
         eq=r"$\eta = \dfrac{n_{\mathrm{ester}}}{n_{\mathrm{max}}} = 67\ \%$",
         cible=lambda: (ax_eta, 20.0, 67.0), duree=13),
    dict(titre="4. Premier levier : un réactif en excès",
         texte="On relance avec 3 mol d'alcool (en excès). Le dénominateur de Qr est plus grand : il faut "
               "former plus d'ester pour que Qr atteigne K. Le rendement monte à 90 % (petit graphique : "
               "rendement selon l'excès).",
         eq=r"$n_{\mathrm{alcool}} \nearrow \;\Rightarrow\; \eta \nearrow$",
         action=lambda: regler(alcool=3.0), cible=lambda: (ax_exces, 3.0, 90.0), duree=15),
    dict(titre="5. Ajouter un réactif à l'équilibre",
         texte="À l'équilibre (1 mol + 1 mol), on ajoute 1 mol d'alcool : Qr devient inférieur à K et la "
               "réaction repart dans le sens direct, jusqu'à un nouvel équilibre.",
         eq=r"$Q_r < K \;\Rightarrow\;$ sens direct",
         action=lambda: (regler(), setattr(guide, 'ajout_fait', False)),
         cible=lambda: (ax_Q, min(etat['t'], 28.0), 2.0), duree=18),
    dict(titre="6. Second levier : éliminer un produit (Dean-Stark)",
         texte="Le montage Dean-Stark retire l'eau au fur et à mesure qu'elle se forme. Le numérateur de "
               "Qr reste petit, Qr ne peut pas atteindre K : la réaction continue jusqu'à épuisement du "
               "réactif limitant. Le rendement tend vers 100 %.",
         eq=r"$n_{\mathrm{eau}} \searrow \;\Rightarrow\; Q_r < K$",
         action=lambda: regler(dean=1), cible=lambda: (ax_eta, 25.0, 90.0), duree=18),
]

guide = Guide(anim, ETAPES)

def maj_avec_ajout(dt):
    """Étape 5 : on ajoute l'alcool une fois l'équilibre atteint (après 9 s)."""
    update(dt)
    if guide.k == 4 and not getattr(guide, 'ajout_fait', True) and etat['t'] > 9:
        ajouter_alcool(None)
        guide.ajout_fait = True

guide.lancer(maj_avec_ajout)

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. 1 mol d'acide + 1 mol d'alcool, K = 4 : le rendement plafonne à 67 %.
#    Vérifiez que Qr atteint K à l'équilibre.
# 2. Relancez avec 3 mol d'alcool (excès) : le rendement monte à 90 %.
#    Le petit graphique montre η à l'équilibre selon l'excès d'alcool.
#    Pourquoi ? Plus d'alcool → dénominateur de Qr plus grand → il faut
#    former plus d'ester pour que Qr atteigne K.
# 3. Choisissez « Dean-Stark » puis relancez (1 mol + 1 mol) :
#    l'eau est retirée, Qr reste inférieur à K, le rendement tend vers 100 %.
# 4. À l'équilibre (reflux simple), cliquez sur « + 1 mol d'alcool » :
#    Qr chute sous K, la réaction repart dans le sens direct.
# 5. Pourquoi est-il intéressant de mettre en excès le réactif le moins cher ?
