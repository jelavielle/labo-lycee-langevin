# ============================================================
# VERSION EXPLIQUÉE : bandeau d'explications pas à pas en bas de la
# fenêtre (◀ ▶, lecture automatique, flèches du clavier).
# ANIMATION : Bilan radiatif de la Terre — albédo et effet de serre
# Niveau : Terminale spécialité (chapitre 13)
# Environnement : Thonny ou EduPython / Python 3 + numpy + matplotlib
# Créé le 04/10/2026
# ============================================================
# Bilan par m² de surface terrestre (moyenne sur toute la Terre) :
#   puissance solaire absorbée :  (1 − A)·F_S / 4
#   (F_S : constante solaire ; A : albédo ; le facteur 4 vient du rapport
#    entre la surface de la Terre 4πR² et le disque éclairé πR²)
#   puissance rayonnée par le sol :  σ·T⁴   (loi de Stefan-Boltzmann)
#
# Sans effet de serre, à l'équilibre :  T_eq = ( (1 − A)·F_S / (4σ) )^(1/4)
#   → 255 K ≈ −18 °C pour la Terre (A = 0,30, F_S = 1361 W/m²)
#
# EFFET DE SERRE (modèle à une couche) : l'atmosphère absorbe une fraction ε
#   du rayonnement infrarouge du sol et en renvoie la moitié vers le sol.
#   Ce qui part vers l'espace : (1 − ε/2)·σ·T⁴
#   → T = T_eq × (1 / (1 − ε/2))^(1/4)  ;  ε ≈ 0,78 donne ≈ 288 K = +15 °C
#
# La température évolue vers l'équilibre :  C·dT/dt = P_absorbée − P_perdue
# (C : capacité thermique de la surface et des océans, ordre de grandeur)
# ============================================================

import time
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, RadioButtons
from matplotlib.transforms import Bbox

# ============================================================
# DONNÉES
# ============================================================

SIGMA = 5.67e-8
C_THERM = 15.0               # capacité thermique (W·an·m⁻²·K⁻¹, ordre de grandeur)
ANS_PAR_S = 1.5              # années simulées par seconde
FENETRE = 30.0               # années montrées sur le graphique
PRESETS = {                  # (F_S en W/m², albédo, ε)
    'Terre sans effet de serre': (1361, 0.30, 0.0),
    'Terre actuelle': (1361, 0.30, 0.78),
    'Terre englacée': (1361, 0.60, 0.78),
    'Lune': (1361, 0.12, 0.0),
    'Mars': (586, 0.25, 0.10),
}

def T_equilibre(F, A, eps):
    return ((1 - A) * F / (4 * SIGMA * (1 - eps / 2)))**0.25

def couleur_T(T):
    """Bleu (froid) → vert → rouge (chaud) selon la température."""
    f = np.clip((T - 200) / 120, 0, 1)
    return mpl.colormaps['coolwarm'](f) if hasattr(mpl, 'colormaps') else plt.cm.coolwarm(f)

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
fig.patch.set_facecolor('#05050f')
titre = fig.suptitle("Bilan radiatif de la Terre : albédo et effet de serre",
                     fontsize=13, fontweight='bold', color='white')
anim = Animateur(fig)

ax_sc = fig.add_axes([0.01, 0.30, 0.50, 0.62])
ax_T = fig.add_axes([0.56, 0.62, 0.42, 0.29])
ax_i = fig.add_axes([0.56, 0.24, 0.42, 0.31])

ax_sc.set_xlim(0, 10); ax_sc.set_ylim(0, 7.5)
ax_sc.set_aspect('equal'); ax_sc.axis('off')
ax_sc.add_patch(mpl.patches.Circle((-0.4, 3.4), 1.6, facecolor='#f9e400', edgecolor='#f39c12',
                                   lw=3, zorder=2))
ax_sc.text(0.15, 1.4, 'Soleil', color='#f9e400', fontsize=10, ha='center')
X_T, Y_T, R_T = 6.4, 3.2, 1.45
atmo = mpl.patches.Circle((X_T, Y_T), R_T + 0.55, facecolor='#85c1e9', edgecolor='none',
                          alpha=0.0, zorder=2)
terre = mpl.patches.Circle((X_T, Y_T), R_T, facecolor='#2e86c1', edgecolor='white', lw=1.5,
                           zorder=3)
ax_sc.add_patch(atmo); ax_sc.add_patch(terre)
anim.ajouter(atmo, terre)
c_sc = Calque(anim, ax_sc)

ax_T.set_facecolor('#080818')
ax_T.set_title("Température moyenne du sol", fontsize=10, color='white', pad=4)
ax_T.set_xlim(-FENETRE, 0); ax_T.set_ylim(-100, 60)
ax_T.set_xlabel("temps (années ; 0 = maintenant)", fontsize=9, color='#aaa')
ax_T.set_ylabel("T (°C)", fontsize=9, color='#aaa')
ax_T.tick_params(colors='#aaa', labelsize=8)
ax_T.grid(True, alpha=0.15, color='#444')
for sp in ax_T.spines.values(): sp.set_edgecolor('#333')
ax_T.axhline(15, color='#2ecc71', lw=0.8, ls=':')
ax_T.text(-FENETRE + 0.5, 17, 'Terre réelle : +15 °C', color='#2ecc71', fontsize=8)
courbe_T, = ax_T.plot([], [], color='#e67e22', lw=2.4)
anim.ajouter(courbe_T)
c_T = Calque(anim, ax_T)

ax_i.set_facecolor('#0d0d20')
ax_i.set_xticks([]); ax_i.set_yticks([])
for sp in ax_i.spines.values(): sp.set_edgecolor('#333')
c_i = Calque(anim, ax_i)

# ============================================================
# WIDGETS
# ============================================================

axs = [fig.add_axes([0.14, y, 0.30, 0.025]) for y in (0.20, 0.15, 0.10)]
for a in axs:
    a.set_facecolor('#0d0d20')
sl_F = Slider(axs[0], 'Constante solaire F_S (W/m²)', 400, 2000, valinit=1361, valstep=1,
              color='#f9e400')
sl_A = Slider(axs[1], 'Albédo A', 0.0, 0.9, valinit=0.30, valstep=0.01, color='#d6eaf8')
sl_e = Slider(axs[2], 'Effet de serre ε', 0.0, 1.0, valinit=0.0, valstep=0.01, color='#85c1e9')
for sl in (sl_F, sl_A, sl_e):
    sl.label.set_color('white'); sl.valtext.set_color('white')
    anim.curseur(sl)

ax_r = fig.add_axes([0.56, 0.03, 0.20, 0.17])
ax_r.set_facecolor('#0d0d20')
ax_r.set_title("Situations", fontsize=9, color='white', pad=3, loc='left')
for sp in ax_r.spines.values(): sp.set_edgecolor('#333')
radio = sans_blit(RadioButtons, ax_r, list(PRESETS), active=0, activecolor='#f1c40f')
for lbl in radio.labels:
    lbl.set_color('white'); lbl.set_fontsize(9)
try:
    radio.set_radio_props({'edgecolor': '#aaa', 'facecolor': '#f1c40f'})
except AttributeError:
    pass
fig.text(0.78, 0.13, "Albédos : neige 0,80 · nuages 0,60\ndésert 0,35 · forêt 0,15 · "
         "océan 0,06\nTerre (moyenne) 0,30", color='#999', fontsize=8.5, va='center')

# ============================================================
# SIMULATION
# ============================================================

etat = {'T': 255.0, 't': 0.0, 'hist_t': [], 'hist_T': []}

def update(dt):
    F, A, eps = sl_F.val, sl_A.val, sl_e.val
    T = etat['T']
    P_abs = (1 - A) * F / 4
    P_sol = SIGMA * T**4
    P_espace = (1 - eps / 2) * P_sol
    P_retour = eps / 2 * P_sol
    # Évolution de la température (petits pas pour la stabilité)
    ans = dt * ANS_PAR_S
    for _ in range(10):
        T += (P_abs - (1 - eps / 2) * SIGMA * T**4) / C_THERM * ans / 10
    etat['T'] = T
    etat['t'] += ans
    etat['hist_t'].append(etat['t']); etat['hist_T'].append(T - 273.15)
    while etat['hist_t'] and etat['hist_t'][0] < etat['t'] - FENETRE - 1:
        etat['hist_t'].pop(0); etat['hist_T'].pop(0)
    courbe_T.set_data(np.array(etat['hist_t']) - etat['t'], etat['hist_T'])
    Teq0 = T_equilibre(F, A, 0.0)
    Teq = T_equilibre(F, A, eps)

    # --- Schéma : flèches de puissance (largeur proportionnelle)
    terre.set_facecolor(couleur_T(T))
    atmo.set_alpha(0.45 * eps)
    c = c_sc
    c.debut()
    def trait(P):
        lw = min(max(0.045 * P, 0.6), 16)        # épaisseur proportionnelle à la puissance
        return dict(lw=lw, taille=12 + 1.6 * lw, style='-|>')
    P_inc = F / 4
    c.fleche(1.4, 3.6, X_T - R_T - 0.1, 3.6, color='#f9e400', **trait(P_inc))
    c.texte(1.35, 4.35, f'reçu : F_S/4 = {P_inc:.0f} W/m²', color='#f9e400', fontsize=9)
    if A > 0:
        c.fleche(X_T - R_T - 0.1, 3.9, 2.6, 5.9, color='#ecf0f1', **trait(A * P_inc))
        c.texte(1.3, 6.15, f'réfléchi : A·F_S/4 = {A * P_inc:.0f} W/m²', color='#ecf0f1',
                fontsize=9)
    c.fleche(X_T + 0.6, Y_T + R_T, X_T + 1.2, 7.2, color='#e74c3c', **trait(P_espace))
    c.texte(X_T + 1.35, 6.9, f'infrarouge vers l\'espace\n(1 − ε/2)·σT⁴ = {P_espace:.0f} W/m²',
            color='#e74c3c', fontsize=9, va='top')
    if eps > 0.01:
        c.fleche(X_T + R_T + 0.5, Y_T + 0.9, X_T + R_T - 0.05, Y_T + 0.3, color='#f5b7b1',
                 **trait(P_retour))
        c.texte(X_T + R_T + 0.55, Y_T + 0.25, f'renvoyé vers le sol\nε/2·σT⁴ = {P_retour:.0f} W/m²',
                color='#f5b7b1', fontsize=8.5, va='top')
        c.texte(X_T, Y_T - R_T - 1.35, 'anneau bleu : atmosphère (gaz à effet de serre)',
                color='#85c1e9', fontsize=8, ha='center', va='top')
    c.texte(X_T, Y_T - 0.1, f'{T - 273.15:+.0f} °C', color='white', fontsize=14,
            fontweight='bold', ha='center', va='center', zorder=6)
    c.texte(X_T, Y_T - 0.6, f'({T:.0f} K)', color='white', fontsize=9, ha='center', va='center',
            zorder=6)
    c.texte(X_T, Y_T - R_T - 0.75, f'absorbé : (1 − A)·F_S/4 = {P_abs:.0f} W/m²',
            color='#f39c12', fontsize=9, ha='center', va='top')
    c.fin()

    # --- Graphique : températures d'équilibre
    c = c_T
    c.debut()
    c.hligne(Teq - 273.15, color='#e67e22', lw=1, ls='--')
    c.texte(-0.3, Teq - 273.15 + 3, f'équilibre : {Teq - 273.15:+.0f} °C', color='#e67e22',
            fontsize=8.5, ha='right')
    if eps > 0.01:
        c.hligne(Teq0 - 273.15, color='#85c1e9', lw=1, ls=':')
        c.texte(-0.3, Teq0 - 273.15 - 7, f'sans effet de serre : {Teq0 - 273.15:+.0f} °C',
                color='#85c1e9', fontsize=8.5, ha='right')
    c.fin()

    # --- Bilan chiffré
    c = c_i
    c.debut()
    Tr = ax_i.transAxes
    ecart = P_abs - P_espace
    lignes = [
        ("Bilan par m² de surface terrestre", '#f1c40f', 10.5, 'bold'),
        (f"absorbé  : (1 − A)·F_S / 4 = (1 − {A:.2f}) × {F:.0f} / 4 = {P_abs:.0f} W/m²",
         '#f39c12', 9.5, 'normal'),
        (f"perdu    : (1 − ε/2)·σ·T⁴ = {P_espace:.0f} W/m²", '#e74c3c', 9.5, 'normal'),
        ((f"absorbé > perdu : la Terre se réchauffe (+{ecart:.0f} W/m²)" if ecart > 0.5 else
          f"absorbé < perdu : la Terre se refroidit ({ecart:.0f} W/m²)" if ecart < -0.5 else
          "absorbé = perdu : ÉQUILIBRE, la température ne varie plus"),
         '#2ecc71' if abs(ecart) <= 0.5 else 'white', 10, 'bold'),
        ("", None, 0, ''),
        ("Température d'équilibre sans effet de serre :", '#85c1e9', 9.5, 'normal'),
        (f"T_eq = ((1 − A)·F_S / (4σ))^(1/4) = {Teq0:.1f} K = {Teq0 - 273.15:+.1f} °C",
         '#85c1e9', 9.5, 'bold'),
        (f"avec l'effet de serre (ε = {eps:.2f}) : {Teq:.1f} K = {Teq - 273.15:+.1f} °C",
         '#e67e22', 9.5, 'bold'),
    ]
    y = 0.94
    for txt, col, taille, poids in lignes:
        if not txt:
            y -= 0.04
            continue
        c.texte(0.03, y, txt, transform=Tr, color=col, fontsize=taille, fontweight=poids,
                va='top', family='monospace' if txt.startswith(('absorbé  ', 'perdu')) else
                'sans-serif')
        y -= 0.115
    c.fin()

# ============================================================
# ÉVÉNEMENTS
# ============================================================

def on_preset(label):
    F, A, eps = PRESETS[label]
    for sl, v in ((sl_F, F), (sl_A, A), (sl_e, eps)):
        sl.set_val(v)

radio.on_clicked(on_preset)

# ============================================================
# LANCEMENT
# ============================================================

anim.ajouter(titre)
# ============================================================
# ÉTAPES DE L'EXPLICATION
# ============================================================

def situation(k, T_depart=None):
    radio.set_active(k)
    if T_depart is not None:
        etat['T'] = T_depart

ETAPES = [
    dict(titre="1. La Terre reçoit l'énergie du Soleil",
         texte="La Terre intercepte le rayonnement solaire sur un disque de surface πR², mais elle a une "
               "surface 4πR². En moyenne, chaque m² de Terre reçoit donc le quart de la constante "
               "solaire F_S = 1361 W/m², soit 340 W/m².",
         eq=r"$P_{\mathrm{reçue}} = \dfrac{F_S}{4}$",
         action=lambda: situation(0, T_depart=220.0), cible=lambda: (ax_sc, 3.0, 3.6), duree=13),
    dict(titre="2. L'albédo : une partie est réfléchie",
         texte="L'albédo A est la fraction du rayonnement réfléchie vers l'espace (nuages, glaces...). "
               "Pour la Terre, A = 0,30 : seule la fraction (1 − A) est absorbée par le sol.",
         eq=r"$P_{\mathrm{abs}} = (1 - A)\,\dfrac{F_S}{4}$",
         cible=lambda: (ax_sc, 3.5, 5.2), duree=13),
    dict(titre="3. La Terre rayonne dans l'infrarouge",
         texte="Comme tout corps, la Terre émet un rayonnement qui dépend de sa température : c'est la "
               "loi de Stefan-Boltzmann. Plus elle est chaude, plus elle rayonne (T à la puissance 4 !).",
         eq=r"$P_{\mathrm{émise}} = \sigma\,T^4$",
         cible=lambda: (ax_sc, X_T + 1.0, 6.3), duree=13),
    dict(titre="4. La température d'équilibre",
         texte="Partie à 220 K, la Terre se réchauffe tant qu'elle absorbe plus qu'elle n'émet. "
               "L'équilibre est atteint quand puissance absorbée = puissance émise : T_eq = 255 K, "
               "soit −18 °C. C'est bien trop froid !",
         eq=r"$T_{eq} = \left(\dfrac{(1-A)\,F_S}{4\,\sigma}\right)^{1/4} \approx 255\ \mathrm{K}$",
         cible=lambda: (ax_T, -2.0, -18.0), duree=15),
    dict(titre="5. L'effet de serre",
         texte="L'atmosphère (CO₂, H₂O, CH₄...) absorbe une partie de l'infrarouge émis par le sol et en "
               "renvoie une partie vers le sol. La Terre se réchauffe jusqu'à environ +15 °C : l'effet "
               "de serre naturel vaut environ 33 °C.",
         eq=r"$T = T_{eq}\left(\dfrac{1}{1 - \varepsilon/2}\right)^{1/4} \approx 288\ \mathrm{K}$",
         action=lambda: situation(1), cible=lambda: (ax_T, -2.0, 15.0), duree=16),
    dict(titre="6. Si l'albédo augmente",
         texte="Une Terre couverte de glace (A = 0,60) réfléchit beaucoup plus : elle absorbe moins et se "
               "refroidit fortement. Inversement, la fonte des glaces diminue l'albédo et accentue le "
               "réchauffement.",
         eq=r"$A \nearrow \;\Rightarrow\; T \searrow$",
         action=lambda: situation(2), cible=lambda: (ax_T, -2.0, -20.0), duree=16),
    dict(titre="7. La Lune et Mars",
         texte="Sans atmosphère (ε = 0), la Lune a une température d'équilibre d'environ −3 °C (moyenne). "
               "Mars, plus loin du Soleil, reçoit 2,3 fois moins d'énergie et a une atmosphère très "
               "ténue : environ −60 °C.",
         eq=r"$F_{S,\mathrm{Mars}} \approx 586\ \mathrm{W\,m^{-2}}$",
         action=lambda: situation(4), cible=lambda: (ax_T, -2.0, -60.0), duree=16),
]

guide = Guide(anim, ETAPES)
guide.lancer(update)

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. « Terre sans effet de serre » : la température tend vers 255 K = −18 °C.
#    Vérifiez la formule T_eq = ((1 − A)·F_S / (4σ))^(1/4).
# 2. « Terre actuelle » : l'atmosphère renvoie une partie de l'infrarouge
#    vers le sol → +15 °C. L'effet de serre naturel vaut donc environ 33 °C.
# 3. Augmentez l'albédo (plus de glace, de nuages) : la Terre se refroidit.
#    Diminuez-le (fonte des glaces) : elle se réchauffe.
#    (Pourquoi la fonte des glaces accélère-t-elle le réchauffement ?)
# 4. Augmentez ε de 0,78 à 0,80 (plus de CO₂) : de combien la température
#    d'équilibre augmente-t-elle ?
# 5. Lune et Mars : pourquoi sont-elles si froides ?
