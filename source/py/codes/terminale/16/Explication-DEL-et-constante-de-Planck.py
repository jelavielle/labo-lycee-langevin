# ============================================================
# VERSION EXPLIQUÉE : bandeau d'explications pas à pas en bas de la
# fenêtre (◀ ▶, lecture automatique, flèches du clavier).
# ANIMATION : Diode électroluminescente (DEL) et constante de Planck
# Niveau : Terminale spécialité (chapitre 16 : interaction lumière-matière)
# Environnement : Thonny ou EduPython / Python 3 + numpy + matplotlib
# Créé le 04/10/2026
# ============================================================
# Dans une DEL, un électron passe de la bande de conduction à la bande de
# valence et émet un photon dont l'énergie est égale au « gap » Eg :
#     E_photon = h·ν = h·c / λ = Eg
# La DEL ne s'allume que si la tension à ses bornes atteint la tension
# seuil U_seuil, telle que  e·U_seuil ≈ Eg  (chaque électron doit recevoir
# au moins l'énergie d'un photon).
#
# TP « constante de Planck » : on mesure U_seuil pour des DEL de couleurs
# différentes et on trace e·U_seuil en fonction de ν = c/λ :
# on obtient une droite de pente h.
#
# MODÈLE (pour le professeur) : DEL idéalisée, e·U_seuil = h·c/λ exactement ;
#   au-delà du seuil la DEL se comporte comme une petite résistance (10 Ω).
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

H, C, E = 6.626e-34, 2.998e8, 1.602e-19
DELS = {'Infrarouge (940 nm)': 940, 'Rouge (630 nm)': 630, 'Orange (605 nm)': 605,
        'Jaune (590 nm)': 590, 'Verte (525 nm)': 525, 'Bleue (470 nm)': 470,
        'Violette (405 nm)': 405}
R_PROT = 100.0                        # résistance de protection (Ω)
R_DEL = 10.0                          # résistance de la DEL au-delà du seuil (Ω)
U_T = 0.04                            # « arrondi » du coude (V)

def lam2rgb(l):
    if l > 780:
        return (0.35, 0.05, 0.05)                           # infrarouge : invisible
    if   380 <= l < 440: r, g, b = (440 - l) / 60, 0.0, 1.0
    elif 440 <= l < 490: r, g, b = 0.0, (l - 440) / 50, 1.0
    elif 490 <= l < 510: r, g, b = 0.0, 1.0, (510 - l) / 20
    elif 510 <= l < 580: r, g, b = (l - 510) / 70, 1.0, 0.0
    elif 580 <= l < 645: r, g, b = 1.0, (645 - l) / 65, 0.0
    else:                r, g, b = 1.0, 0.0, 0.0
    f = 0.3 + 0.7 * (l - 380) / 40 if l < 420 else 1.0
    return (r * f, g * f, b * f)

def U_seuil(lam_nm):
    return H * C / (lam_nm * 1e-9) / E

def I_del(U_del, lam_nm):
    """Intensité (A) dans la DEL sous la tension U_del (V)."""
    x = (np.asarray(U_del) - U_seuil(lam_nm)) / U_T
    return U_T / R_DEL * np.logaddexp(0, x)

def point_fonct(U_gen, lam_nm):
    """Tension aux bornes de la DEL dans le circuit générateur + résistance + DEL."""
    bas, haut = 0.0, U_gen
    for _ in range(60):
        u = (bas + haut) / 2
        if I_del(u, lam_nm) < (U_gen - u) / R_PROT:
            bas = u
        else:
            haut = u
    u = (bas + haut) / 2
    return u, float(I_del(u, lam_nm))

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
titre = fig.suptitle("La DEL : de l'électricité à la lumière — mesurer la constante de Planck",
                     fontsize=13, fontweight='bold', color='white')
anim = Animateur(fig)

ax_c = fig.add_axes([0.02, 0.55, 0.30, 0.37])
ax_bd = fig.add_axes([0.02, 0.22, 0.30, 0.28])
ax_IU = fig.add_axes([0.38, 0.58, 0.30, 0.33])
ax_h = fig.add_axes([0.38, 0.13, 0.30, 0.34])
ax_i = fig.add_axes([0.73, 0.30, 0.26, 0.61])

# --- Circuit
ax_c.set_xlim(0, 10); ax_c.set_ylim(0, 7); ax_c.axis('off')
ax_c.set_title("Montage", fontsize=10, color='white', pad=4)
FIL = dict(color='#bbb', lw=2, zorder=1)
ax_c.plot([1, 1, 9, 9, 1], [1, 5.5, 5.5, 1, 1], **FIL)
ax_c.add_patch(mpl.patches.Circle((1, 3.2), 0.55, facecolor='#0a0a18', edgecolor='white',
                                  lw=2, zorder=3))
ax_c.text(1, 3.2, 'G', color='white', fontsize=11, ha='center', va='center', zorder=4)
ax_c.add_patch(mpl.patches.Rectangle((4.0, 5.2), 1.6, 0.6, facecolor='#0a0a18',
                                     edgecolor='white', lw=2, zorder=3))
ax_c.text(4.8, 6.1, f'R = {R_PROT:.0f} Ω', color='#ccc', fontsize=8.5, ha='center')
ax_c.add_patch(mpl.patches.Polygon([[8.55, 3.7], [9.45, 3.7], [9.0, 2.9]], facecolor='#ddd',
                                   zorder=3))
ax_c.plot([8.55, 9.45], [2.9, 2.9], color='#ddd', lw=2.5, zorder=3)
ax_c.text(7.2, 1.4, 'DEL', color='#ccc', fontsize=9, ha='center')
c_c = Calque(anim, ax_c)

# --- Diagramme de bandes
ax_bd.set_xlim(0, 10); ax_bd.set_ylim(0, 6); ax_bd.axis('off')
ax_bd.set_title("Dans le semi-conducteur : niveaux d'énergie", fontsize=10, color='white',
                pad=4)
c_bd = Calque(anim, ax_bd)
electrons, = ax_bd.plot([], [], 'o', color='#5dade2', ms=7, zorder=5)
anim.ajouter(electrons)

# --- Caractéristiques I(U)
ax_IU.set_facecolor('#080818')
ax_IU.set_title("Caractéristique de la DEL : I = f(U_DEL)", fontsize=10, color='white', pad=4)
ax_IU.set_xlim(0, 4); ax_IU.set_ylim(0, 30)
ax_IU.set_xlabel("U_DEL (V)", fontsize=9, color='#aaa')
ax_IU.set_ylabel("I (mA)", fontsize=9, color='#aaa')
ax_IU.tick_params(colors='#aaa', labelsize=8)
ax_IU.grid(True, alpha=0.15, color='#444')
for sp in ax_IU.spines.values(): sp.set_edgecolor('#333')
uu = np.linspace(0, 4, 300)
for nom, lam in DELS.items():
    ax_IU.plot(uu, 1000 * I_del(uu, lam), color=lam2rgb(lam), lw=1, alpha=0.3)
courbe_IU, = ax_IU.plot([], [], lw=2.6)
anim.ajouter(courbe_IU)
c_IU = Calque(anim, ax_IU)

# --- TP Planck
ax_h.set_facecolor('#080818')
ax_h.set_title("TP : énergie e·U_seuil en fonction de la fréquence ν", fontsize=10,
               color='white', pad=4)
ax_h.set_xlim(0, 8e14); ax_h.set_ylim(0, 6e-19)
ax_h.set_xlabel("ν = c / λ (Hz)", fontsize=9, color='#aaa')
ax_h.set_ylabel("e·U_seuil (J)", fontsize=9, color='#aaa')
ax_h.tick_params(colors='#aaa', labelsize=8)
ax_h.grid(True, alpha=0.15, color='#444')
for sp in ax_h.spines.values(): sp.set_edgecolor('#333')
c_h = Calque(anim, ax_h)

ax_i.set_facecolor('#0d0d20'); ax_i.set_xticks([]); ax_i.set_yticks([])
for sp in ax_i.spines.values(): sp.set_edgecolor('#333')
c_i = Calque(anim, ax_i)

# ============================================================
# WIDGETS
# ============================================================

ax_sl = fig.add_axes([0.10, 0.14, 0.22, 0.022])
ax_sl.set_facecolor('#0d0d20')
sl_U = Slider(ax_sl, 'Générateur U (V)', 0, 5, valinit=1.5, valstep=0.01, color='#e67e22')
sl_U.label.set_color('white'); sl_U.valtext.set_color('white')
anim.curseur(sl_U)

ax_r = fig.add_axes([0.73, 0.03, 0.14, 0.24])
ax_r.set_facecolor('#0d0d20')
ax_r.set_title("DEL", fontsize=9, color='white', pad=3, loc='left')
for sp in ax_r.spines.values(): sp.set_edgecolor('#333')
radio = sans_blit(RadioButtons, ax_r, list(DELS), active=1, activecolor='#f1c40f')
for lbl, lam in zip(radio.labels, DELS.values()):
    lbl.set_color(lam2rgb(lam) if lam < 800 else '#c0392b'); lbl.set_fontsize(9)
try:
    radio.set_radio_props({'edgecolor': '#aaa', 'facecolor': '#f1c40f'})
except AttributeError:
    pass

boutons = []
for k, (txt, coul) in enumerate([('Relever U_seuil', '#1e8449'), ('Effacer', '#333344')]):
    axb = fig.add_axes([0.88, 0.17 - 0.08 * k, 0.11, 0.06])
    b = sans_blit(Button, axb, txt, color=coul, hovercolor=coul)
    b.label.set_color('white')
    boutons.append(b)
fig.text(0.02, 0.07, "Augmentez U jusqu'à ce que la DEL s'allume à peine, puis « Relever "
         "U_seuil ».\nRecommencez avec chaque couleur.", color='#888', fontsize=9)

etat = {'del': 'Rouge (630 nm)', 'mesures': {}, 'phase': 0.0}

# ============================================================
# TRACÉS
# ============================================================

def update(dt):
    lam = DELS[etat['del']]
    U = sl_U.val
    u_del, I = point_fonct(U, lam)
    us = U_seuil(lam)
    col = lam2rgb(lam)
    eclat = min(I / 0.02, 1.0)                       # éclat de 0 à 1 (20 mA = plein)
    etat['phase'] = (etat['phase'] + dt * (0.3 + 3 * eclat)) % 1.0

    # --- Circuit et DEL qui brille
    c = c_c
    c.debut()
    if eclat > 0.005 and lam < 800:
        for r, a in ((1.4, 0.15), (1.0, 0.25), (0.65, 0.45)):
            c.polygone(np.column_stack([9.0 + r * np.cos(np.linspace(0, 2 * np.pi, 40)),
                                        3.3 + r * np.sin(np.linspace(0, 2 * np.pi, 40))]),
                       facecolor=col, alpha=a * eclat, zorder=2)
    c.texte(1.0, 6.1, f'U = {U:.2f} V', color='#e67e22', fontsize=10, ha='center',
            fontweight='bold')
    c.texte(7.4, 3.3, f'U_DEL\n= {u_del:.2f} V', color='#2ecc71', fontsize=9, ha='center',
            va='center', family='monospace')
    c.texte(4.8, 4.6, f'I = {1000 * I:.1f} mA', color='#2ecc71', fontsize=9.5, ha='center',
            family='monospace', fontweight='bold')
    if lam > 800 and eclat > 0.005:
        c.texte(9.0, 4.6, 'invisible !', color='#c0392b', fontsize=8.5, ha='center')
    c.fin()

    # --- Bandes d'énergie et photons
    c = c_bd
    c.debut()
    gap = us                                          # en eV
    yv, yc = 1.0, 1.0 + 1.1 * gap
    c.rectangle(0.5, 0.2, 9.0, yv - 0.2, facecolor='#1f618d', alpha=0.7)
    c.rectangle(0.5, yc, 9.0, 5.8 - yc, facecolor='#784212', alpha=0.7)
    c.texte(0.6, 0.45, 'bande de valence', color='white', fontsize=8)
    c.texte(0.6, yc + 0.2, 'bande de conduction', color='white', fontsize=8)
    c.fleche(1.5, yv, 1.5, yc, style='<->', color='white', lw=1.2, taille=8)
    c.texte(1.65, (yv + yc) / 2, f'Eg = {gap:.2f} eV', color='white', fontsize=9, va='center')
    if eclat > 0.005:
        n = 1 + int(3 * eclat)
        xs, ys = [], []
        for k in range(n):
            ph = (etat['phase'] + k / n) % 1.0
            x = 4.0 + 1.3 * k
            xs.append(x); ys.append(yc - (yc - yv) * min(ph * 1.6, 1.0))
            if ph > 0.6:                              # photon émis : petite onde
                t = np.linspace(0, 1, 40)
                c.ligne(x + 0.3 + 2.0 * t * (ph - 0.6) / 0.4,
                        (yv + yc) / 2 + 0.15 * np.sin(2 * np.pi * 6 * t), color=col, lw=1.6)
        electrons.set_data(xs, ys)
        c.texte(9.4, (yv + yc) / 2 + 0.4, f'photon\nλ = {lam} nm', color=col if lam < 800 else
                '#c0392b', fontsize=8.5, ha='right')
    else:
        electrons.set_data([], [])
        c.texte(5.0, (yv + yc) / 2, 'U trop faible : pas assez d\'énergie\npour franchir le gap',
                color='#888', fontsize=8.5, ha='center', va='center')
    c.fin()

    # --- Caractéristique
    courbe_IU.set_data(uu, 1000 * I_del(uu, lam))
    courbe_IU.set_color(col if lam < 800 else '#c0392b')
    c = c_IU
    c.debut()
    c.ligne([u_del], [1000 * I], 'o', color='white', ms=9, zorder=5)
    c.vligne(us, color='#888', lw=1, ls=':')
    c.texte(us + 0.03, 27, f'seuil\n{us:.2f} V', color='#ccc', fontsize=8.5, va='top')
    c.fin()

    # --- Points du TP et droite
    c = c_h
    c.debut()
    mes = etat['mesures']
    nus = np.array([C / (l * 1e-9) for l, u in mes.values()]) if mes else np.array([])
    Es = np.array([E * u for l, u in mes.values()]) if mes else np.array([])
    for (l, u), nu, en in zip(mes.values(), nus, Es):
        c.ligne([nu], [en], 'o', color=lam2rgb(l) if l < 800 else '#c0392b', ms=9,
                mec='white', zorder=5)
    for (l, u), nu, en in zip(mes.values(), nus, Es):
        c.texte(nu, en + 0.25e-19, f'{u:.2f} V', color='#ccc', fontsize=7.5, ha='center')
    pente = None
    if len(mes) >= 2:
        pente = (nus * Es).sum() / (nus**2).sum()       # droite passant par l'origine
        c.ligne([0, 8e14], [0, pente * 8e14], color='white', lw=1.2, ls='--')
        c.texte(0.3e14, 5.5e-19, f'pente = {pente:.3e} J·s', color='white', fontsize=9.5,
                fontweight='bold')
    c.fin()

    # --- Informations
    c = c_i
    c.debut()
    T = ax_i.transAxes
    E_ph = H * C / (lam * 1e-9)
    lignes = [(etat['del'], col if lam < 800 else '#c0392b', 11, 'bold'),
              (f"ν = c / λ = {C / (lam * 1e-9):.3e} Hz", 'white', 9.5, 'normal'),
              (f"E_photon = h·c / λ = {E_ph:.3e} J", 'white', 9.5, 'normal'),
              (f"         = {E_ph / E:.2f} eV", 'white', 9.5, 'normal'),
              (f"U_seuil = E_photon / e = {us:.2f} V", '#2ecc71', 10, 'bold'),
              ("", None, 0, ''),
              ("Bilan d'énergie", '#f1c40f', 10.5, 'bold'),
              ("Chaque électron qui traverse la DEL", '#ccc', 9, 'normal'),
              ("reçoit l'énergie e·U_DEL ; il émet", '#ccc', 9, 'normal'),
              ("un photon d'énergie Eg = h·ν.", '#ccc', 9, 'normal'),
              ("DEL : électricité → lumière", '#ccc', 9, 'normal'),
              ("(l'inverse d'une cellule photovoltaïque)", '#999', 8.5, 'normal'),
              ("", None, 0, ''),
              ("TP : constante de Planck", '#f1c40f', 10.5, 'bold'),
              (f"{len(mes)} DEL mesurée(s)", 'white', 9.5, 'normal')]
    if pente:
        lignes += [(f"pente mesurée : h = {pente:.3e} J·s", '#2ecc71', 10, 'bold'),
                   ("valeur de référence : h = 6,63e-34 J·s", '#999', 9, 'normal')]
    y = 0.97
    for txt, colr, taille, poids in lignes:
        if not txt:
            y -= 0.02
            continue
        c.texte(0.05, y, txt, transform=T, color=colr, fontsize=taille, fontweight=poids,
                va='top')
        y -= 0.052
    c.fin()

# ============================================================
# ÉVÉNEMENTS
# ============================================================

def on_del(label):
    etat['del'] = label

def relever(event):
    """On relève, comme en TP, la tension U_DEL lue quand la DEL vient de s'allumer
    (si la DEL brille fort, la valeur relevée est un peu trop grande)."""
    lam = DELS[etat['del']]
    u_del, I = point_fonct(sl_U.val, lam)
    if I < 1e-4:
        return                                         # la DEL est éteinte : rien à relever
    etat['mesures'][etat['del']] = (lam, round(u_del, 2))

def effacer(event):
    etat['mesures'] = {}

radio.on_clicked(on_del)
boutons[0].on_clicked(relever)
boutons[1].on_clicked(effacer)

# ============================================================
# LANCEMENT
# ============================================================

anim.ajouter(titre)
# ============================================================
# ÉTAPES DE L'EXPLICATION
# ============================================================

NOMS = list(DELS)

def choisir(nom, U):
    radio.set_active(NOMS.index(nom))
    sl_U.set_val(U)

def mesurer_toutes():
    etat['mesures'] = {}
    for nom, lam in DELS.items():
        if lam > 800:
            continue
        radio.set_active(NOMS.index(nom))
        sl_U.set_val(round(U_seuil(lam) + 0.08, 2))
        relever(None)
    choisir('Verte (525 nm)', 2.5)

ETAPES = [
    dict(titre="1. De l'électricité à la lumière",
         texte="Une DEL convertit de l'énergie électrique en lumière : c'est l'inverse d'une cellule "
               "photovoltaïque. La lumière est émise sous forme de photons, dont l'énergie dépend de la "
               "couleur (de la longueur d'onde).",
         eq=r"$E_{\mathrm{photon}} = h\,\nu = \dfrac{h\,c}{\lambda}$",
         action=lambda: choisir('Rouge (630 nm)', 1.5), cible=lambda: (ax_c, 9.0, 3.3), duree=13),
    dict(titre="2. Le gap du semi-conducteur",
         texte="Dans le semi-conducteur, un électron passe de la bande de conduction à la bande de valence "
               "et émet un photon. L'énergie du photon est égale à l'écart entre les deux bandes : le gap Eg.",
         eq=r"$E_{\mathrm{photon}} = E_g$",
         action=lambda: choisir('Rouge (630 nm)', 2.4), cible=lambda: (ax_bd, 1.5, 2.1), duree=14),
    dict(titre="3. La tension seuil",
         texte="La DEL rouge reste éteinte sous 1,97 V : chaque électron doit recevoir au moins l'énergie "
               "d'un photon, e·U ≥ Eg. Au-delà du seuil, le courant augmente très vite.",
         eq=r"$e\,U_{\mathrm{seuil}} \approx E_g = \dfrac{h\,c}{\lambda}$",
         action=lambda: choisir('Rouge (630 nm)', 2.4), cible=lambda: (ax_IU, 1.97, 3.0), duree=14),
    dict(titre="4. Une DEL bleue a besoin d'une tension plus grande",
         texte="Un photon bleu (470 nm) transporte plus d'énergie qu'un photon rouge : le gap est plus "
               "grand, la tension seuil aussi (2,64 V). Avec 2,4 V la DEL bleue reste éteinte.",
         eq=r"$\lambda \searrow \;\Rightarrow\; E_g \nearrow \;\Rightarrow\; U_{\mathrm{seuil}} \nearrow$",
         action=lambda: choisir('Bleue (470 nm)', 2.4), cible=lambda: (ax_IU, 2.64, 3.0), duree=14),
    dict(titre="5. Le TP : mesurer la constante de Planck",
         texte="Pour chaque DEL, on relève la tension seuil, on calcule l'énergie e·U_seuil et la fréquence "
               "ν = c / λ. Les points sont alignés sur une droite passant par l'origine.",
         eq=r"$e\,U_{\mathrm{seuil}} = h\,\nu$",
         action=mesurer_toutes, cible=lambda: (ax_h, 5.7e14, 3.8e-19), duree=15),
    dict(titre="6. La pente est la constante de Planck",
         texte="Le coefficient directeur de la droite est la constante de Planck h. On trouve une valeur "
               "proche de la valeur de référence (la tension seuil est difficile à repérer précisément).",
         eq=r"$h = 6{,}63 \times 10^{-34}\ \mathrm{J\,s}$",
         cible=lambda: (ax_h, 1.5e14, 5.5e-19), duree=13),
    dict(titre="7. La DEL infrarouge",
         texte="La DEL infrarouge (940 nm) a le plus petit seuil (1,32 V)... mais on ne voit rien : "
               "l'infrarouge est invisible pour l'œil. On l'utilise dans les télécommandes (visible avec "
               "l'appareil photo d'un téléphone).",
         eq=r"$\lambda = 940\ \mathrm{nm} \;\Rightarrow\; U_{\mathrm{seuil}} = 1{,}32\ \mathrm{V}$",
         action=lambda: choisir('Infrarouge (940 nm)', 1.6), cible=lambda: (ax_c, 9.0, 3.3), duree=13),
]

guide = Guide(anim, ETAPES)
guide.lancer(update)

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. DEL rouge : à partir de quelle tension s'allume-t-elle ? Et la bleue ?
#    Pourquoi faut-il une tension plus grande pour une lumière bleue ?
# 2. Relevez le seuil de chaque DEL, puis observez le graphique e·U_seuil = f(ν) :
#    les points sont alignés et la pente vaut h (constante de Planck).
# 3. La DEL infrarouge s'allume à la plus faible tension... mais on ne voit rien !
#    (elle est utilisée dans les télécommandes : regardez-la avec un téléphone)
