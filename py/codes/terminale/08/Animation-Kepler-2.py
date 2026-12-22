# ============================================================
# KEPLER — 2eme LOI : Loi des aires (loi des surfaces egales)
# La droite planete-etoile balaie des aires egales en temps egaux
# Niveau : Terminale, STL, Prepa
# Environnement : Thonny ou EduPython / Python 3 + matplotlib
# Amélioré le 04/10/2026 : animation fluide ; mouvement calculé avec la
#   vraie constante des aires ; aires MESURÉES (intégration) et non imposées
# ============================================================
#
# ENONCE :
#   Le rayon vecteur (segment etoile-planete) balaie des aires
#   egales pendant des durees egales.
#   => La planete va VITE au perihelie et LENTEMENT a l'aphelie.
#
# CONSEQUENCE :
#   r² * (dθ/dt) = C = constante  (C = sqrt(GM * p), p = a(1-e²))
#   dA/dt = C / 2 = constante
#   Vitesse lineaire : v = sqrt(GM(2/r - 1/a))  (loi de vis-viva)
#   Unites : UA et annees, GM(Soleil) = 4 pi² UA³/an²
#
# FONCTIONNALITES :
#   - Animation fluide (blitting, temps réel)
#   - Choix de l'astre par boutons radio
#   - Secteurs balayés pendant des durées égales (1/20 de période)
#   - Aire de chaque secteur mesurée et comparée à C.Δt/2
#   - Graphique vitesse v(theta), panneau numérique
# ============================================================

import time
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.widgets import RadioButtons, Button, Slider
from matplotlib.transforms import Bbox
import matplotlib.gridspec as gridspec

# ============================================================
# DONNEES DES ASTRES
# Demi-grand axe en UA, excentricite, couleur, type
# ============================================================

ASTRES = {
    'Mercure'       : {'a': 0.387, 'e': 0.206, 'col': '#b0b0b0', 'type': 'planete'},
    'Venus'         : {'a': 0.723, 'e': 0.007, 'col': '#e8c96e', 'type': 'planete'},
    'Terre'         : {'a': 1.000, 'e': 0.017, 'col': '#3498db', 'type': 'planete'},
    'Mars'          : {'a': 1.524, 'e': 0.093, 'col': '#c0392b', 'type': 'planete'},
    'Jupiter'       : {'a': 5.203, 'e': 0.049, 'col': '#e67e22', 'type': 'planete'},
    'Saturne'       : {'a': 9.537, 'e': 0.057, 'col': '#f1c40f', 'type': 'planete'},
    'Comete Halley' : {'a': 17.83, 'e': 0.967, 'col': '#74b9ff', 'type': 'comete'},
    'Comete Hale-Bopp': {'a': 186.5,'e': 0.995, 'col': '#a8e6cf', 'type': 'comete'},
    'Comete Encke'  : {'a': 2.217, 'e': 0.848, 'col': '#dfe6e9', 'type': 'comete'},
}

ASTRE_INIT = 'Terre'
GM         = 4 * np.pi**2   # UA³/an²
N_SECTEURS = 20             # un secteur = 1/20 de la période
N_MAX_SEC  = 4              # nombre max de secteurs gardés par zone
DUREE_ORBITE = 8.0          # durée (s) d'une orbite à vitesse 1

COUL_ZONE = {'peri': '#2ecc71', 'aphe': '#e74c3c', 'inter': '#9b59b6'}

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
# FIGURE
# ============================================================

fig = plt.figure(figsize=(17, 9))
fig.patch.set_facecolor('#0a0a18')
titre = fig.suptitle("", fontsize=12, fontweight='bold', color='white')
anim = Animateur(fig)

gs = gridspec.GridSpec(2, 3, figure=fig,
                       left=0.03, right=0.99,
                       top=0.92, bottom=0.18,
                       wspace=0.30, hspace=0.35)

ax_orb  = fig.add_subplot(gs[:, 0:2])   # orbite (grande)
ax_vit  = fig.add_subplot(gs[0, 2])     # graphe vitesse
ax_info = fig.add_subplot(gs[1, 2])     # panneau numerique

# Radio boutons
ax_radio = fig.add_axes([0.03, 0.01, 0.15, 0.16])
ax_radio.set_facecolor('#0d0d20')
ax_radio.set_title("Astre", fontsize=9, color='white')
radio = sans_blit(RadioButtons, ax_radio, list(ASTRES.keys()),
                  active=list(ASTRES.keys()).index(ASTRE_INIT),
                  activecolor='#f1c40f')
for lbl in radio.labels:
    lbl.set_fontsize(8)
    lbl.set_color('white')

# Bouton pause
ax_btn = fig.add_axes([0.20, 0.04, 0.08, 0.06])
btn = sans_blit(Button, ax_btn, 'Pause', color='#1a1a2e', hovercolor='#2a2a4e')
btn.label.set_color('white')

# Slider vitesse animation
ax_sl_vit = fig.add_axes([0.32, 0.06, 0.30, 0.025])
ax_sl_vit.set_facecolor('#0d0d20')
sl_vit = Slider(ax_sl_vit, 'Vitesse anim.', 0.1, 5.0,
                valinit=1.0, valstep=0.1, color='#2ecc71')
sl_vit.label.set_color('white')
sl_vit.valtext.set_color('white')
anim.curseur(sl_vit)

etat = {
    'astre' : ASTRE_INIT,
    'angle' : 0.0,
    'pause' : False,
    'secteurs'       : [],     # secteurs terminés (dict poly/aire/zone)
    'theta_sec_debut': 0.0,    # début du secteur en cours
    't_secteur'      : 0.0,    # durée (ans) écoulée dans le secteur en cours
    'd'  : None, 'el': {}, 'mobiles': [],
}

# ============================================================
# CALCULS
# ============================================================

def get_data(astre):
    d = ASTRES[astre]
    a = d['a']; e = d['e']
    b     = a * np.sqrt(1 - e**2)
    c     = a * e
    p     = a * (1 - e**2)
    r_min = a * (1 - e)
    r_max = a * (1 + e)
    v_peri = np.sqrt(GM * (2/r_min - 1/a))
    v_aphe = np.sqrt(GM * (2/r_max - 1/a))
    T      = a**1.5                 # periode en annees (3eme loi)
    C      = np.sqrt(GM * p)        # constante des aires r² dθ/dt (UA²/an)
    return {**d, 'b': b, 'c': c, 'p': p, 'C': C,
            'r_min': r_min, 'r_max': r_max,
            'v_peri': v_peri, 'v_aphe': v_aphe, 'T': T,
            'dt_sec': T / N_SECTEURS}

def r_theta(theta, d):
    return d['p'] / (1 + d['e'] * np.cos(theta))

def xy_theta(theta, d):
    r = r_theta(theta, d)
    return r * np.cos(theta), r * np.sin(theta)

def vitesse_lin(theta, d):
    r = r_theta(theta, d)
    return np.sqrt(GM * (2/r - 1/d['a']))

def aire_secteur(theta_deb, theta_fin, d, n_pts=200):
    """Aire balayée = (1/2) intégrale de r² dθ (méthode des trapèzes)."""
    th = np.linspace(theta_deb, theta_fin, n_pts)
    r2 = r_theta(th, d)**2
    return 0.5 * float(np.sum((r2[1:] + r2[:-1]) * np.diff(th)) / 2)

def polygone(theta_deb, theta_fin, d, n_pts=50):
    th = np.linspace(theta_deb, theta_fin, n_pts)
    x, y = xy_theta(th, d)
    return np.vstack([[0, 0], np.column_stack([x, y]), [0, 0]])

def zone_secteur(theta_moy):
    t = theta_moy % (2 * np.pi)
    if t < np.pi * 0.4 or t > np.pi * 1.6:
        return 'peri'
    elif np.pi * 0.6 < t < np.pi * 1.4:
        return 'aphe'
    return 'inter'

# ============================================================
# DECOR (une fois par astre)
# ============================================================

def construire():
    d = get_data(etat['astre'])
    etat['d'] = d
    el = {}
    a = d['a']; b = d['b']; c = d['c']; col = d['col']

    ax_orb.cla()
    ax_orb.set_facecolor('#060612')
    ax_orb.set_aspect('equal')
    x_max = min(a + c, a * 0.6 + 2) * 1.3 if d['e'] > 0.8 else (a + c) * 1.3
    y_max = b * 1.4 if d['e'] < 0.8 else b * 3
    y_lim = max(b, y_max/2) * 1.1
    ax_orb.set_xlim(-(a + c + 1), x_max)
    ax_orb.set_ylim(-y_lim, y_lim)
    ax_orb.set_xlabel("x (UA)", fontsize=9, color='#aaa')
    ax_orb.set_ylabel("y (UA)", fontsize=9, color='#aaa')
    ax_orb.set_title(f"2eme loi de Kepler — Loi des aires ({etat['astre']})",
                     fontsize=10, color='white', pad=5)
    ax_orb.tick_params(colors='#aaa', labelsize=8)
    ax_orb.grid(True, alpha=0.08, color='#333')
    for sp in ax_orb.spines.values():
        sp.set_edgecolor('#333')
    rng = np.random.RandomState(7)
    ax_orb.scatter(rng.uniform(-(a+c+1), x_max, 150), rng.uniform(-y_lim, y_lim, 150),
                   s=rng.uniform(0.3, 2.0, 150), color='white', alpha=0.3, zorder=0)
    th = np.linspace(0, 2*np.pi, 600)
    x_ell, y_ell = xy_theta(th, d)
    ax_orb.plot(x_ell, y_ell, color=col, lw=1.5, alpha=0.4, zorder=2)
    ax_orb.plot(0, 0, 'o', color='#f1c40f', markersize=20, zorder=6)
    ax_orb.text(0, -b*0.18, 'Soleil', ha='center', color='#f1c40f', fontsize=8)
    ax_orb.plot(d['r_min'], 0, '^', color='#2ecc71', markersize=8, zorder=5)
    ax_orb.text(d['r_min'], b*0.12, 'Peri.', ha='center', color='#2ecc71', fontsize=8)
    ax_orb.plot(-d['r_max'], 0, 'v', color='#e74c3c', markersize=8, zorder=5)
    ax_orb.text(-d['r_max'], b*0.12, 'Aphe.', ha='center', color='#e74c3c', fontsize=8)
    for z, lab in (('peri', 'Aires au perihelie'), ('aphe', 'Aires a l aphelie'),
                   ('inter', 'Aires intermediaires')):
        ax_orb.fill([], [], color=COUL_ZONE[z], alpha=0.5, label=lab)
    ax_orb.legend(loc='lower right', fontsize=8, facecolor='#0d0d20',
                  labelcolor='white', edgecolor='#333')

    # Éléments animés de l'orbite
    el['courant'] = plt.Polygon([[0, 0]], closed=True, facecolor='white', alpha=0.15,
                                edgecolor='white', lw=0.8, zorder=3)
    ax_orb.add_patch(el['courant'])
    el['secteurs'] = []
    for _ in range(3 * N_MAX_SEC):
        poly = plt.Polygon([[0, 0]], closed=True, alpha=0.35, lw=1.0, zorder=3,
                           visible=False)
        ax_orb.add_patch(poly)
        txt = ax_orb.text(0, 0, "", ha='center', va='center', fontsize=7,
                          fontweight='bold', zorder=8)
        el['secteurs'].append((poly, txt))
    el['rayon'], = ax_orb.plot([], [], color='white', lw=1.8, alpha=0.8, zorder=4)
    taille = 14 if d['type'] == 'planete' else 8
    forme  = 'o' if d['type'] == 'planete' else '*'
    el['astre'], = ax_orb.plot([], [], forme, color=col, markersize=taille, zorder=7)
    el['v_txt'] = ax_orb.text(0.02, 0.97, "", transform=ax_orb.transAxes,
                              color='white', fontsize=9, va='top',
                              bbox=dict(boxstyle='round,pad=0.3', facecolor='#111',
                                        edgecolor='#555', alpha=0.85))
    el['aires_txt'] = ax_orb.text(0.02, 0.07, "", transform=ax_orb.transAxes,
                                  color='#f1c40f', fontsize=8, va='bottom',
                                  bbox=dict(boxstyle='round,pad=0.3', facecolor='#1a1800',
                                            edgecolor='#f1c40f', alpha=0.85))
    el['aires_txt'].set_visible(False)

    # Graphe v(θ)
    ax_vit.cla()
    ax_vit.set_facecolor('#080818')
    ax_vit.set_title("Vitesse v(θ)", fontsize=9, color='white', pad=4)
    ax_vit.set_xlabel("Angle θ (deg)", fontsize=8, color='#aaa')
    ax_vit.set_ylabel("v (UA/an)", fontsize=8, color='#aaa')
    ax_vit.tick_params(colors='#aaa', labelsize=7)
    ax_vit.grid(True, alpha=0.15, color='#333')
    for sp in ax_vit.spines.values():
        sp.set_edgecolor('#333')
    th = np.linspace(0, 2*np.pi, 400)
    ax_vit.plot(np.degrees(th), vitesse_lin(th, d), color=col, lw=2)
    ax_vit.axhline(y=d['v_peri'], color='#2ecc71', lw=1, linestyle='--', alpha=0.7,
                   label=f"v_peri = {d['v_peri']:.2f}")
    ax_vit.axhline(y=d['v_aphe'], color='#e74c3c', lw=1, linestyle='--', alpha=0.7,
                   label=f"v_aphe = {d['v_aphe']:.2f}")
    el['v_pt'], = ax_vit.plot([], [], 'o', color='white', markersize=8, zorder=5)
    ax_vit.legend(fontsize=7, facecolor='#0d0d20', labelcolor='white', edgecolor='#333')
    ax_vit.set_xlim(0, 360)

    # Panneau info
    ax_info.cla()
    ax_info.axis('off')
    ax_info.set_title("Grandeurs orbitales", fontsize=9, color='#f1c40f', pad=4)
    def lig(y, label, val, col='white'):
        ax_info.text(0.03, y, label, transform=ax_info.transAxes,
                     fontsize=8.5, color='#aaa', va='center')
        ax_info.text(0.75, y, val, transform=ax_info.transAxes,
                     fontsize=9, color=col, va='center', fontweight='bold', ha='right')
    y = 0.92; pas = 0.10
    lig(y, "Demi-grand axe a", f"{d['a']:.3f} UA", '#3498db'); y -= pas
    lig(y, "Excentricite e",   f"{d['e']:.3f}",     '#f39c12'); y -= pas
    lig(y, "Perihelie r_min",  f"{d['r_min']:.3f} UA", '#2ecc71'); y -= pas
    lig(y, "Aphelie  r_max",   f"{d['r_max']:.3f} UA", '#e74c3c'); y -= pas
    lig(y, "Periode T",        f"{d['T']:.2f} ans",    'white');   y -= pas
    lig(y, "v au perihelie",   f"{d['v_peri']:.2f} UA/an", '#2ecc71'); y -= pas
    lig(y, "v a l aphelie",    f"{d['v_aphe']:.2f} UA/an", '#e74c3c'); y -= pas
    rap = d['v_peri']/d['v_aphe'] if d['v_aphe'] > 0 else 0
    lig(y, "v_peri / v_aphe",  f"{rap:.2f}",   '#f1c40f'); y -= pas
    typ = "Planete" if d['type'] == 'planete' else "Comete"
    ax_info.text(0.03, 0.05, typ, transform=ax_info.transAxes,
                 fontsize=10, color='#f39c12', fontweight='bold')

    titre.set_text(
        f"2eme loi de Kepler — Loi des aires  |  {etat['astre']}  |  "
        f"e = {d['e']:.3f}  T = {d['T']:.2f} ans"
    )
    mobiles = [el['courant'], el['rayon'], el['astre'], el['v_txt'], el['v_pt'],
               el['aires_txt']]
    for poly, txt in el['secteurs']:
        mobiles += [poly, txt]
    anim.remplacer(etat['mobiles'], mobiles)
    etat['el'], etat['mobiles'] = el, mobiles
    afficher_secteurs()

def afficher_secteurs():
    """Remplit le réservoir de polygones avec les secteurs terminés."""
    el, d = etat['el'], etat['d']
    for k, (poly, txt) in enumerate(el['secteurs']):
        if k < len(etat['secteurs']):
            s = etat['secteurs'][k]
            c = COUL_ZONE[s['zone']]
            poly.set_xy(s['poly']); poly.set_facecolor(c); poly.set_edgecolor(c)
            poly.set_visible(True)
            cx, cy = s['poly'][:, 0].mean(), s['poly'][:, 1].mean()
            txt.set_position((cx, cy)); txt.set_color(c)
            txt.set_text(f"{s['aire']:.3f}")
            txt.set_visible(True)
        elif poly.get_visible():
            poly.set_visible(False); txt.set_visible(False)
    if etat['secteurs']:
        aires = [s['aire'] for s in etat['secteurs']]
        el['aires_txt'].set_text(
            f"Duree de chaque secteur = T/{N_SECTEURS} = {d['dt_sec']:.3f} an\n"
            f"Aires mesurees : de {min(aires):.4f} a {max(aires):.4f} UA²\n"
            f"Theorie : C.Δt/2 = {0.5 * d['C'] * d['dt_sec']:.4f} UA²  => aires EGALES")
        el['aires_txt'].set_visible(True)

# ============================================================
# ANIMATION
# ============================================================

def update(dt):
    d, el = etat['d'], etat['el']
    if not etat['pause']:
        # Temps simulé (années) : une orbite dure DUREE_ORBITE / vitesse secondes
        dt_an = dt * d['T'] * sl_vit.val / DUREE_ORBITE
        reste = dt_an
        while reste > 0:
            # Sous-pas : on ne termine jamais un secteur au milieu d'un pas
            pas = min(reste, d['dt_sec'] - etat['t_secteur'])
            # Intégration de dθ/dt = C / r² en petits pas (précis au périhélie)
            n = max(1, int(np.ceil(d['C'] / r_theta(etat['angle'], d)**2 * pas / 0.01)))
            for _ in range(n):
                etat['angle'] += d['C'] / r_theta(etat['angle'], d)**2 * pas / n
            etat['t_secteur'] += pas
            reste -= pas
            if etat['t_secteur'] >= d['dt_sec'] - 1e-12:   # secteur terminé
                t0, t1 = etat['theta_sec_debut'], etat['angle']
                etat['secteurs'].append({'poly': polygone(t0, t1, d),
                                         'aire': aire_secteur(t0, t1, d),
                                         'zone': zone_secteur((t0 + t1) / 2)})
                for z in ('peri', 'aphe', 'inter'):           # N_MAX_SEC par zone
                    dans_z = [s for s in etat['secteurs'] if s['zone'] == z]
                    if len(dans_z) > N_MAX_SEC:
                        etat['secteurs'] = [s for s in etat['secteurs']
                                            if s is not dans_z[0]]
                etat['theta_sec_debut'] = etat['angle']
                etat['t_secteur'] = 0.0
                afficher_secteurs()
    th = etat['angle']
    xp, yp = xy_theta(th, d)
    el['rayon'].set_data([0, xp], [0, yp])
    el['astre'].set_data([xp], [yp])
    el['courant'].set_xy(polygone(etat['theta_sec_debut'], th, d, 30))
    v_cur = vitesse_lin(th, d)
    el['v_txt'].set_text(f"v = {v_cur:.2f} UA/an  ({v_cur*4.74:.1f} km/s)")
    el['v_pt'].set_data([np.degrees(th % (2*np.pi))], [v_cur])

def on_radio(label):
    etat['astre']           = label
    etat['angle']           = 0.0
    etat['secteurs']        = []
    etat['t_secteur']       = 0.0
    etat['theta_sec_debut'] = 0.0
    construire()

def on_btn(event):
    etat['pause'] = not etat['pause']
    btn.label.set_text('Play' if etat['pause'] else 'Pause')
    anim.tout_redessiner()

radio.on_clicked(on_radio)
btn.on_clicked(on_btn)

construire()
anim.lancer(update)

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. TERRE vs MERCURE : Mercure est bien plus excentrique.
#    Le rapport v_peri/v_aphe est beaucoup plus grand pour Mercure.
#    Observez les secteurs verts (perihelie) et rouges (aphelie) :
#    ils ont la MEME aire malgre des formes tres differentes.
#
# 2. JUPITER vs SATURNE : orbites quasi-circulaires (e faible).
#    La vitesse est presque constante tout au long de l'orbite.
#
# 3. COMETE DE HALLEY (e=0.967) :
#    v_peri / v_aphe = (1+e)/(1-e) ~ 60 !
#    La comete fonce au perihelie et rampe a l'aphelie.
#    C'est pourquoi elle reste 75 ans loin du Soleil et seulement
#    quelques mois dans la region interne du systeme solaire.
#
# 4. Verifiez la loi des aires : les aires mesurees (encadre jaune) sont
#    egales entre elles et egales a C.Δt/2.
#
# 5. A la main (Terre) : C = racine(GM.p) avec GM = 4π² et p ≈ 1 UA
#    -> C ≈ 6,28 UA²/an ; un secteur dure T/20 = 0,05 an
#    -> aire = C.Δt/2 ≈ 6,28 x 0,05 / 2 ≈ 0,157 UA²  (≈ π.a.b/20)
