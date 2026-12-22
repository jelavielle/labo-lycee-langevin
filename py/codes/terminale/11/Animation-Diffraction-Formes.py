# Créé par lavie, le 19/04/2026 en Python 3.7
# Amélioré le 04/10/2026 : réaction fluide aux curseurs, échelle réelle sur
#   l'écran (en mm, L = 1 m) donc λ agit vraiment sur la figure, vrai triangle,
#   grandeurs propres à chaque forme

# ============================================================
# SIMULATION : Diffraction 2D — Importance de la forme des fentes
# Niveau : Terminale, STL, Prépa
# Environnement : Thonny ou EduPython / Python 3 + matplotlib
# ============================================================
# FORMES DISPONIBLES :
#   1. Fente simple (rectangulaire)
#   2. Double fente (Young)
#   3. Trou circulaire (tache d'Airy)
#   4. Ouverture carrée
#   5. Réseau (N fentes)
#   6. Fente triangulaire
#
# PRINCIPE :
#   La figure de diffraction est la transformée de Fourier 2D
#   de la fonction d'ouverture t(x,y) :  I(u,v) = |TF[t(x,y)]|²
#   Une fréquence spatiale f correspond à l'angle sin(θ) = λ·f,
#   donc à la position y = L·λ·f sur un écran placé à L = 1 m.
#
# FONCTIONNALITÉS :
#   - Sélection de la forme par boutons radio
#   - Sliders : λ, taille de l'ouverture, paramètre spécifique
#   - Affichage côte à côte : ouverture | figure de diffraction | écran
#   - Image en couleur réelle selon λ, positions en mm sur l'écran
#   - Profil horizontal de l'intensité
# ============================================================

import time
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
from matplotlib.widgets import Slider, RadioButtons
from matplotlib.transforms import Bbox
import matplotlib.gridspec as gridspec

# ============================================================
# PARAMÈTRES
# ============================================================

LAMBDA_INIT = 550.0    # nm
N_GRID      = 512      # résolution de la grille (puissance de 2 pour FFT)
L_GRID      = 500.0    # demi-largeur de la zone calculée (µm)
TAILLE_INIT = 100.0    # taille caractéristique de l'ouverture (µm)
L_ECRAN     = 1.0      # distance ouverture → écran (m)
Y_FIG       = 30.0     # demi-largeur affichée de la figure (mm)
Y_ZOOM      = 10.0     # demi-largeur de l'image « écran » (mm)

FORMES = [
    'Fente simple',
    'Double fente',
    'Trou circulaire',
    'Ouverture carrée',
    'Réseau (N fentes)',
    'Fente triangulaire',
]

# ============================================================
# CONVERSION λ → COULEUR RGB
# ============================================================

def lambda_vers_couleur(lam_nm):
    l = lam_nm
    if   380 <= l < 440: r, g, b = (440-l)/(440-380), 0.0, 1.0
    elif 440 <= l < 490: r, g, b = 0.0, (l-440)/(490-440), 1.0
    elif 490 <= l < 510: r, g, b = 0.0, 1.0, (510-l)/(510-490)
    elif 510 <= l < 580: r, g, b = (l-510)/(580-510), 1.0, 0.0
    elif 580 <= l < 645: r, g, b = 1.0, (645-l)/(645-580), 0.0
    elif 645 <= l <= 780: r, g, b = 1.0, 0.0, 0.0
    else:                 r, g, b = 0.5, 0.5, 0.5
    if   380 <= l < 420:  f = 0.3 + 0.7*(l-380)/40
    elif 700 < l <= 780:  f = 0.3 + 0.7*(780-l)/80
    else:                  f = 1.0
    return (r*f, g*f, b*f)

# ============================================================
# GÉNÉRATION DES OUVERTURES
# ============================================================

_x = np.linspace(-L_GRID, L_GRID, N_GRID)
X, Y = np.meshgrid(_x, _x)
DX = _x[1] - _x[0]
# fréquences spatiales (µm⁻¹) après fftshift ; y_écran (mm) = λ(nm) × f(µm⁻¹) pour L = 1 m
FREQ = (np.arange(N_GRID) - N_GRID//2) / (N_GRID * DX)

def creer_ouverture(forme, a, param):
    """Fonction d'ouverture t(x,y) (0 = opaque, 1 = transparent) et
    un booléen « déborde » si l'ouverture sort de la zone calculée."""
    t = np.zeros((N_GRID, N_GRID))
    deborde = False
    if forme == 'Fente simple':                 # largeur a, hauteur H = param × a
        hauteur = min(a * param, L_GRID * 1.8)
        t[(np.abs(X) <= a/2) & (np.abs(Y) <= hauteur/2)] = 1.0
    elif forme == 'Double fente':               # 2 fentes de largeur a/3, distantes de d
        d, b = a * param, a / 3
        hauteur = L_GRID * 1.8
        for xc in (-d/2, d/2):
            t[(np.abs(X - xc) <= b/2) & (np.abs(Y) <= hauteur/2)] = 1.0
        deborde = d/2 + b/2 > L_GRID
    elif forme == 'Trou circulaire':            # disque de diamètre a
        t[X**2 + Y**2 <= (a/2)**2] = 1.0
    elif forme == 'Ouverture carrée':           # carré de côté a
        t[(np.abs(X) <= a/2) & (np.abs(Y) <= a/2)] = 1.0
    elif forme == 'Réseau (N fentes)':          # N fentes de largeur a/3, période a
        n, b = max(2, int(param)), a / 3
        hauteur = L_GRID * 1.8
        for k in range(n):
            xc = (k - (n-1)/2) * a
            t[(np.abs(X - xc) <= b/2) & (np.abs(Y) <= hauteur/2)] = 1.0
        deborde = (n-1)/2 * a + b/2 > L_GRID
    elif forme == 'Fente triangulaire':         # base a (en bas), hauteur h = param × a
        h = a * param
        t[(Y >= -h/2) & (Y <= h/2) & (np.abs(X) <= (a/2) * (0.5 - Y/h))] = 1.0
        deborde = h/2 > L_GRID
    return t, deborde

_cache = {}

def calculer(forme, taille, param):
    """Ouverture + intensité normalisée I = |FFT2D(t)|² (mémorisées)."""
    cle = (forme, taille, param)
    if cle not in _cache:
        t, deborde = creer_ouverture(forme, taille, param)
        I = np.abs(np.fft.fftshift(np.fft.fft2(t)))**2
        I = I / I.max() if I.max() > 0 else I
        if len(_cache) > 30:
            _cache.clear()
        _cache[cle] = (t, I, np.log1p(I * 200) / np.log1p(200), I**0.4, deborde)
    return _cache[cle]

# ============================================================
# DESCRIPTION DES PARAMÈTRES SELON LA FORME
# ============================================================

INFOS_FORMES = {
    'Fente simple'      : {
        'param_label' : 'Rapport H/a (hauteur)',
        'param_min'   : 1.0, 'param_max': 10.0, 'param_step': 0.5,
        'description' : "Fente rectangulaire\nsin(θ) = λ/a\nD = 2Lλ/a",
        'param_init'  : 5.0,
    },
    'Double fente'      : {
        'param_label' : 'Séparation d/a',
        'param_min'   : 1.5, 'param_max': 8.0,  'param_step': 0.5,
        'description' : "Double fente de Young\nFranges : i = Lλ/d\nEnveloppe : diffraction\npar une fente (b = a/3)",
        'param_init'  : 3.0,
    },
    'Trou circulaire'   : {
        'param_label' : '— (pas de param.)',
        'param_min'   : 1.0, 'param_max': 1.0,  'param_step': 1.0,
        'description' : "Tache d'Airy (a = diamètre)\n1er anneau noir :\nsin(θ) = 1,22·λ/a",
        'param_init'  : 1.0,
    },
    'Ouverture carrée'  : {
        'param_label' : '— (pas de param.)',
        'param_min'   : 1.0, 'param_max': 1.0,  'param_step': 1.0,
        'description' : "Carré de côté a\nDiffraction séparable :\nI(u,v) = Ix(u) × Iy(v)",
        'param_init'  : 1.0,
    },
    'Réseau (N fentes)' : {
        'param_label' : 'Nombre N de fentes',
        'param_min'   : 2.0, 'param_max': 12.0, 'param_step': 1.0,
        'description' : "Réseau de pas a\nPics principaux : a·sin(θ) = mλ\nN-2 pics secondaires\nentre deux pics principaux",
        'param_init'  : 4.0,
    },
    'Fente triangulaire': {
        'param_label' : 'Rapport H/a',
        'param_min'   : 0.5, 'param_max': 5.0,  'param_step': 0.5,
        'description' : "Triangle (base a)\nÉtoile à 6 branches :\nchaque côté diffracte\nperpendiculairement à lui",
        'param_init'  : 2.0,
    },
}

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
fig.patch.set_facecolor('#0e0e1a')
titre = fig.suptitle("", fontsize=12, fontweight='bold', color='white')
anim = Animateur(fig)

# Layout : radio | ouverture | diffraction 2D | image couleur | profil + info
gs = gridspec.GridSpec(3, 5, figure=fig, left=0.04, right=0.99, top=0.92, bottom=0.24,
                       wspace=0.35, hspace=0.55)

ax_radio  = fig.add_subplot(gs[:, 0])
ax_ouv    = fig.add_subplot(gs[:2, 1])
ax_diff2d = fig.add_subplot(gs[:2, 2])
ax_img    = fig.add_subplot(gs[:2, 3])
ax_profil = fig.add_subplot(gs[2,  1:4])
ax_info   = fig.add_subplot(gs[:, 4])

ax_sl_lam    = fig.add_axes([0.22, 0.13, 0.50, 0.025])
ax_sl_taille = fig.add_axes([0.22, 0.08, 0.50, 0.025])
ax_sl_param  = fig.add_axes([0.22, 0.03, 0.50, 0.025])

# ============================================================
# DÉCOR FIXE
# ============================================================

def habiller(ax, titre_ax, xlabel, ylabel, fond='black'):
    ax.set_facecolor(fond)
    ax.set_title(titre_ax, fontsize=10, color='white', pad=4)
    ax.tick_params(colors='#aaa', labelsize=7)
    ax.set_xlabel(xlabel, fontsize=8, color='#aaa')
    ax.set_ylabel(ylabel, fontsize=8, color='#aaa')
    for sp in ax.spines.values(): sp.set_edgecolor('#333')

habiller(ax_ouv, "Ouverture t(x,y)", "x (µm)", "y (µm)")
habiller(ax_diff2d, "Figure de diffraction (L = 1 m)", "X sur l'écran (mm)", "Y (mm)")
habiller(ax_img, f"Image écran (zoom ±{Y_ZOOM:.0f} mm)", "X (mm)", "")
habiller(ax_profil, "Profil horizontal de l'intensité (Y = 0)", "X sur l'écran (mm)",
         "I / I₀", fond='#080818')
ax_profil.grid(True, alpha=0.15, color='#444')
ax_profil.set_xlim(-Y_FIG, Y_FIG)
ax_profil.set_ylim(-0.05, 1.12)
ax_profil.axvline(0, color='white', lw=0.8, linestyle='--', alpha=0.4)
ax_diff2d.set_xlim(-Y_FIG, Y_FIG); ax_diff2d.set_ylim(-Y_FIG, Y_FIG)
ax_img.set_xlim(-Y_ZOOM, Y_ZOOM); ax_img.set_ylim(-Y_ZOOM, Y_ZOOM)
ax_img.set_yticks([])

ax_info.axis('off')
ax_info.set_title("Paramètres", fontsize=9, color='#aaa', pad=4)

vide = np.zeros((N_GRID, N_GRID))
im_ouv = ax_ouv.imshow(vide, cmap='gray', aspect='auto', origin='lower', vmin=0, vmax=1,
                       extent=[_x[0], _x[-1], _x[0], _x[-1]])
im_diff = ax_diff2d.imshow(vide, aspect='auto', origin='lower', vmin=0, vmax=1,
                           interpolation='bilinear')
im_ecran = ax_img.imshow(vide, aspect='auto', origin='lower', vmin=0, vmax=0.6,
                         interpolation='bilinear')
anim.ajouter(im_ouv, im_diff, im_ecran)

c_profil, c_info = Calque(anim, ax_profil), Calque(anim, ax_info)

# ============================================================
# ÉTAT ET WIDGETS
# ============================================================

etat = {'forme': FORMES[0]}

ax_radio.set_facecolor('#0d0d20')
ax_radio.set_title("Forme\nde l'ouverture", fontsize=9, color='white', pad=6)
for sp in ax_radio.spines.values(): sp.set_edgecolor('#333')
radio = sans_blit(RadioButtons, ax_radio, FORMES, active=0, activecolor='#f1c40f')
for label in radio.labels:
    label.set_fontsize(9)
    label.set_color('white')
try:
    radio.set_radio_props({'edgecolor': '#aaa', 'facecolor': '#f1c40f'})  # visibles sur fond sombre
except AttributeError:
    pass

for ax_sl in [ax_sl_lam, ax_sl_taille, ax_sl_param]:
    ax_sl.set_facecolor('#0d0d20')
sl_lam = Slider(ax_sl_lam, 'λ (nm)', 380, 780, valinit=LAMBDA_INIT, valstep=5, color='#888')
sl_taille = Slider(ax_sl_taille, 'a (µm)', 20, 300, valinit=TAILLE_INIT, valstep=5,
                   color='#888')
info0 = INFOS_FORMES[FORMES[0]]
sl_param = Slider(ax_sl_param, info0['param_label'], info0['param_min'], info0['param_max'],
                  valinit=info0['param_init'], valstep=info0['param_step'], color='#888')
for sl in [sl_lam, sl_taille, sl_param]:
    sl.label.set_color('white')
    sl.valtext.set_color('white')
    anim.curseur(sl)

ax_spectre = fig.add_axes([0.22, 0.155, 0.50, 0.010])
ax_spectre.axis('off')
lam_r = np.linspace(380, 780, 400)
ax_spectre.imshow(np.array([[lambda_vers_couleur(l) for l in lam_r]]), aspect='auto',
                  extent=[380, 780, 0, 1])

# ============================================================
# TRACÉ (à chaque réglage)
# ============================================================

def grandeurs(forme, lam_nm, a, param):
    """Grandeurs calculées propres à chaque forme (écran à L = 1 m)."""
    lam_um = lam_nm * 1e-3
    L_mm = L_ECRAN * 1000
    g = []
    if forme in ('Fente simple', 'Ouverture carrée'):
        s = lam_um / a
        g += [('sin θ₁ = λ/a', f'{s:.4f}'), ('θ₁', f'{np.degrees(np.arcsin(min(s, 1))):.2f}°'),
              ('Tache centrale D', f'{2*L_mm*s:.1f} mm')]
    elif forme == 'Double fente':
        d = a * param
        g += [('Distance d', f'{d:.0f} µm'), ('Interfrange i', f'{L_mm*lam_um/d:.2f} mm'),
              ('Enveloppe D', f'{2*L_mm*lam_um/(a/3):.1f} mm')]
    elif forme == 'Trou circulaire':
        s = 1.22 * lam_um / a
        g += [('sin θ₁ = 1,22λ/a', f'{s:.4f}'), ('Rayon 1er anneau', f'{L_mm*s:.1f} mm')]
    elif forme == 'Réseau (N fentes)':
        n = int(param)
        g += [('Pas a', f'{a:.0f} µm'), ('Écart des pics', f'{L_mm*lam_um/a:.2f} mm'),
              ('N fentes', f'{n}'), ('Pics secondaires', f'{n-2} entre pics')]
    elif forme == 'Fente triangulaire':
        s = lam_um / a
        g += [('λ/a', f'{s:.4f}'), ('Hauteur H', f'{a*param:.0f} µm')]
    return g

def tout_tracer(val=None):
    forme  = etat['forme']
    lam_nm = sl_lam.val
    taille = sl_taille.val
    param  = sl_param.val
    r, g, b = couleur = lambda_vers_couleur(lam_nm)
    t, I, I_log, I_ecran, deborde = calculer(forme, taille, param)

    # --- Images : la position sur l'écran est proportionnelle à λ ---
    im_ouv.set_data(t)
    df = FREQ[1] - FREQ[0]
    ext = [(FREQ[0] - df/2) * lam_nm, (FREQ[-1] + df/2) * lam_nm] * 2
    im_diff.set_data(I_log)
    im_diff.set_extent(ext)
    im_diff.set_cmap(mcolors.LinearSegmentedColormap.from_list(
        'lum', [(0, 0, 0), (r*0.3, g*0.3, b*0.3), (r, g, b), (1, 1, 1)], N=512))
    im_ecran.set_data(I_ecran)
    im_ecran.set_extent(ext)
    im_ecran.set_cmap(mcolors.LinearSegmentedColormap.from_list(
        'ecran', [(0, 0, 0), (r, g, b)], N=512))

    # --- Profil horizontal ---
    c = c_profil
    c.debut()
    xs, prof = FREQ * lam_nm, I[N_GRID//2, :]
    c.ligne(xs, prof, color=couleur, lw=1.8, zorder=3)
    c.polygone(np.column_stack([np.r_[xs, xs[::-1]], np.r_[prof, np.zeros_like(prof)]]),
               facecolor=couleur, alpha=0.2, zorder=2)
    c.fin()

    # --- Panneau info ---
    info = INFOS_FORMES[forme]
    lignes = [('Forme', forme, '#f1c40f'), None,
              ('λ', f'{lam_nm:.0f} nm', couleur), ('Taille a', f'{taille:.0f} µm', 'white')]
    if info['param_max'] > info['param_min']:
        lignes.append((info['param_label'].split('(')[0].strip(), f'{param:.1f}', '#aaa'))
    lignes += [None, ('Formules :', '', '#f39c12')]
    lignes += [('', l, '#3498db') for l in info['description'].split('\n')]
    lignes += [None, ('Grandeurs (L = 1 m) :', '', '#f39c12')]
    lignes += [(k, v, '#2ecc71') for k, v in grandeurs(forme, lam_nm, taille, param)]
    if deborde:
        lignes += [None, ('', '⚠ Ouverture plus grande que', '#e74c3c'),
                   ('', 'la zone calculée : réduire a', '#e74c3c')]
    c = c_info
    c.debut()
    y_pos = 0.97
    tr = ax_info.transAxes
    for ligne in lignes:
        if ligne is None:
            y_pos -= 0.03
            continue
        label, valeur, coul = ligne
        if label and valeur:
            c.texte(0.02, y_pos, f'{label} =', transform=tr, fontsize=8, color='#aaa', va='top')
            c.texte(0.98, y_pos, valeur, transform=tr, fontsize=8.5, color=coul, va='top',
                    ha='right', fontweight='bold')
        elif label:
            c.texte(0.02, y_pos, label, transform=tr, fontsize=8.5, color=coul, va='top',
                    fontweight='bold')
        else:
            c.texte(0.05, y_pos, valeur, transform=tr, fontsize=8, color=coul, va='top')
        y_pos -= 0.045
    c.fin()

    titre.set_text(f"Diffraction 2D — {forme}  |  λ = {lam_nm:.0f} nm  |  a = {taille:.0f} µm")
    sl_lam.poly.set_facecolor(couleur)

def on_forme(label):
    etat['forme'] = label
    info = INFOS_FORMES[label]
    visible = info['param_max'] > info['param_min']
    if visible:                 # nouveau domaine du curseur « paramètre »
        sl_param.label.set_text(info['param_label'])
        sl_param.valmin, sl_param.valmax = info['param_min'], info['param_max']
        sl_param.valstep = info['param_step']
        sl_param.valinit = info['param_init']
        sl_param.ax.set_xlim(info['param_min'], info['param_max'])
        sl_param.vline.set_xdata([info['param_init']] * 2)
        try:
            sl_param.poly.set_x(info['param_min'])    # la barre part du nouveau minimum
        except AttributeError:
            pass
        sl_param.eventson = False
        sl_param.set_val(info['param_init'])
        sl_param.eventson = True
    for a in (sl_param.ax, sl_param.poly, sl_param._handle, sl_param.valtext):
        a.set_visible(visible)
    tout_tracer()
    anim.tout_redessiner()

radio.on_clicked(on_forme)
sl_lam.on_changed(tout_tracer)
sl_taille.on_changed(tout_tracer)
sl_param.on_changed(tout_tracer)

# ============================================================
# LANCEMENT
# ============================================================

anim.ajouter(titre)
tout_tracer()
anim.lancer(lambda dt: None)      # rien ne bouge seul : seuls les réglages agissent

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. FENTE SIMPLE → TROU CIRCULAIRE : même taille a.
#    La figure passe d'une bande à des anneaux concentriques.
#    Pourquoi ? (symétrie circulaire → figure circulaire)
#
# 2. FENTE SIMPLE : faites varier λ puis a.
#    La tache s'élargit quand λ augmente et quand a diminue (D = 2Lλ/a).
#    Vérifiez la valeur de D sur le profil.
#
# 3. FENTE SIMPLE → CARRÉ : que remarquez-vous ?
#    Le carré donne une figure séparable : I(u,v) = Ix(u)·Iy(v)
#    On voit une croix de diffraction.
#
# 4. DOUBLE FENTE (Young) : augmentez la séparation d.
#    Les franges se resserrent. Pourquoi ? (i = Lλ/d)
#    L'enveloppe reste celle de la diffraction par une seule fente.
#
# 5. RÉSEAU : augmentez N de 2 à 10.
#    Les pics principaux s'affinent, les secondaires apparaissent.
#    Entre deux pics principaux : N-2 pics secondaires.
#
# 6. Changez λ sur le réseau : les pics se déplacent.
#    C'est le principe de séparation des couleurs (spectroscope).
#
# 7. TRIANGLE : on obtient une étoile à 6 branches.
#    Chaque côté du triangle diffracte la lumière perpendiculairement à lui-même.
#    La figure reste pourtant symétrique par rapport à son centre : I(-u,-v) = I(u,v).
