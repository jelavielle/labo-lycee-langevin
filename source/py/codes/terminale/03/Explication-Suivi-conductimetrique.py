# Amélioré le 04/10/2026 : animation fluide, unités et conductivités molaires corrigées
# ============================================================
# VERSION EXPLIQUÉE : bandeau d'explications pas à pas en bas de la
# fenêtre (◀ ▶, lecture automatique, flèches du clavier).
# SUIVI CONDUCTIMETRIQUE DE REACTIONS D OXYDO-REDUCTION
# En milieu acide sulfurique H2SO4
#
# Principe physique :
#   Conductivite mesuree : sigma = sum(lambda_i * C_i)
#   Correction de dilution : sigma_corr = sigma * (V0 + V) / V0
#   -> donne des droites parfaites (R2 = 1)
#   -> rupture de droite au point equivalent
#
# Avant Ve : H+ (haute conductivite) consommes -> sigma descend
# Apres Ve  : exces d oxydant apporte peu -> sigma remonte (pente faible)
# Forme en V caracteristique du dosage conductimetrique
#
# Systemes :
#   MnO4- + 5 Fe2+ + 8 H+ -> Mn2+ + 5 Fe3+ + 4 H2O
#   Cr2O7-- + 6 Fe2+ + 14 H+ -> 2 Cr3+ + 6 Fe3+ + 7 H2O
#   Ce4+ + Fe2+ -> Ce3+ + Fe3+
#
# Niveau : Terminale, CPGE, Licence
# Environnement : Thonny ou EduPython / Python 3 + matplotlib
# ============================================================
# FONCTIONNALITÉS :
#   - Animation fluide (blitting, temps réel)
#   - Courbe sigma = f(V) et ses deux droites, point équivalent
#   - Tableau d'avancement, contribution de chaque ion, schéma du montage
#   - 3 systèmes ; sliders concentrations / volume / vitesse ; Pause / Reset
# ============================================================

import time
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.widgets import Slider, Button, RadioButtons
from matplotlib.transforms import Bbox
import matplotlib.gridspec as gridspec

# Conductivites molaires ioniques lambda (S.cm2.mol-1 a 25 C), par mole d'ion
# (pour un ion de charge z : lambda = z x lambda par charge)
LAMBDA = {
    'H+'     : 349.8,
    'OH-'    : 198.6,
    'SO4--'  : 160.0,
    'K+'     : 73.5,
    'Fe2+'   : 107.0,
    'Fe3+'   : 204.0,
    'Mn2+'   : 107.2,
    'MnO4-'  : 61.5,
    'Cr3+'   : 201.0,
    'Cr2O7--': 170.0,
    'Ce4+'   : 280.0,
    'Ce3+'   : 209.4,
}

SYSTEMES = {
    'MnO4- / Fe2+' : {
        'oxydant' : 'MnO4-',  'reducteur': 'Fe2+',
        'n_ox': 1, 'n_red': 5, 'n_H': 8,
        'prod_ox': 'Mn2+',    'prod_red': 'Fe3+',
        'sel_ox' : 'K+',      'n_sel': 1,
        'col_ox' : '#9b59b6', 'col_red': '#27ae60',
        'col_sol_av': '#c8e6c9', 'col_sol_ap': '#ce93d8',
        'reaction': 'MnO4- + 5 Fe2+ + 8 H+ -> Mn2+ + 5 Fe3+ + 4 H2O',
        'E_ox': 1.51, 'E_red': 0.77,
    },
    'Cr2O7-- / Fe2+' : {
        'oxydant' : 'Cr2O7--', 'reducteur': 'Fe2+',
        'n_ox': 1, 'n_red': 6, 'n_H': 14,
        'prod_ox': 'Cr3+',     'prod_red': 'Fe3+',
        'sel_ox' : 'K+',       'n_sel': 2,
        'col_ox' : '#e67e22',  'col_red': '#27ae60',
        'col_sol_av': '#c8e6c9', 'col_sol_ap': '#ffe0b2',
        'reaction': 'Cr2O7-- + 6 Fe2+ + 14 H+ -> 2 Cr3+ + 6 Fe3+ + 7 H2O',
        'E_ox': 1.33, 'E_red': 0.77,
    },
    'Ce4+ / Fe2+' : {
        'oxydant' : 'Ce4+',   'reducteur': 'Fe2+',
        'n_ox': 1, 'n_red': 1, 'n_H': 0,
        'prod_ox': 'Ce3+',    'prod_red': 'Fe3+',
        'sel_ox' : 'SO4--',   'n_sel': 2,
        'col_ox' : '#f1c40f', 'col_red': '#27ae60',
        'col_sol_av': '#c8e6c9', 'col_sol_ap': '#fff9c4',
        'reaction': 'Ce4+ + Fe2+ -> Ce3+ + Fe3+',
        'E_ox': 1.72, 'E_red': 0.77,
    },
}

INIT = 'MnO4- / Fe2+'
DUREE_DOSAGE = 15.0      # durée (s) d'un dosage complet à vitesse 1

# ============================================================
# CALCUL CONDUCTIVITE CORRIGEE (droites parfaites)
# ============================================================

def calc_sigma(V_verse_mL, sys, C_red, V_red_mL, C_ox, C_H2SO4=0.01):
    """
    Conductivite (mS/cm) avec correction de dilution :
    sigma_corr = sigma_brute * (V0+V)/V0 -> droites PARFAITES.
    """
    n_ox  = sys['n_ox']; n_red = sys['n_red']
    V0    = V_red_mL / 1000.0
    Vt    = (V_red_mL + V_verse_mL) / 1000.0

    n_Fe   = C_red * V0
    n_ox_v = C_ox  * V_verse_mL / 1000.0
    n_H0   = C_H2SO4 * 2 * V0
    n_SO4  = C_H2SO4 * V0
    n_sel  = C_ox * sys['n_sel'] * V_verse_mL / 1000.0

    x      = min(n_Fe / n_red, n_ox_v / n_ox)
    n_Fe_r = max(n_Fe   - n_red*x, 0)
    n_ox_r = max(n_ox_v - n_ox *x, 0)
    n_H_r  = max(n_H0   - sys['n_H']*x, 0)
    n_prod_ox  = n_ox  * x
    n_prod_red = n_red * x

    ions = {}
    for ion, n in (('H+', n_H_r), ('SO4--', n_SO4),
                   (sys['reducteur'], n_Fe_r), (sys['prod_red'], n_prod_red),
                   (sys['prod_ox'], n_prod_ox), (sys['oxydant'], n_ox_r),
                   (sys['sel_ox'], n_sel)):
        ions[ion] = ions.get(ion, 0.0) + n      # (Ce4+ : sulfate de l'acide + du sel)

    # lambda (S.cm2/mol) x C (mol/L) donne directement des mS/cm
    sigma_brute = sum(LAMBDA.get(ion, 60.0) * n / Vt for ion, n in ions.items())
    sigma_corr = sigma_brute * Vt / V0
    return sigma_corr, ions, Vt


def courbe_sigma(sys, C_red, V_red_mL, C_ox, n_pts=300):
    """
    Calcule la courbe sigma_corrigee = f(V).
    Ve calcule par intersection des deux droites (valeur exacte).
    """
    n_ox = sys['n_ox']; n_red = sys['n_red']
    Ve_th = C_red * V_red_mL / (C_ox * n_red / n_ox)
    V_max = Ve_th * 2.6
    V_arr = np.linspace(0.001, V_max, n_pts)
    s_arr = np.array([calc_sigma(v, sys, C_red, V_red_mL, C_ox)[0]
                      for v in V_arr])
    mav = V_arr < Ve_th * 0.75
    map_ = V_arr > Ve_th * 1.25
    try:
        p1 = np.polyfit(V_arr[mav], s_arr[mav], 1)
        p2 = np.polyfit(V_arr[map_], s_arr[map_], 1)
        Ve = (p2[1] - p1[1]) / (p1[0] - p2[0])
        if Ve <= 0 or Ve > V_max: Ve = Ve_th
    except Exception:
        Ve = Ve_th
    return V_arr, s_arr, Ve


def hex2rgb(h):
    return [int(h[1:3],16), int(h[3:5],16), int(h[5:7],16)]

def rgb2hex(r):
    return '#{:02x}{:02x}{:02x}'.format(*[min(255,max(0,int(v))) for v in r])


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
# FIGURE
# ============================================================

fig = plt.figure(figsize=(17, 9))
fig.patch.set_facecolor('#0a0a18')
titre_fig = fig.suptitle("", fontsize=11, fontweight='bold', color='white')
anim = Animateur(fig)

gs = gridspec.GridSpec(2, 3, figure=fig,
                       left=0.04, right=0.99,
                       top=0.92, bottom=0.28,
                       wspace=0.32, hspace=0.42)

ax_cond   = fig.add_subplot(gs[0, 0:2])
ax_tab    = fig.add_subplot(gs[1, 0])
ax_info   = fig.add_subplot(gs[1, 1])
ax_schema = fig.add_subplot(gs[0:2, 2])

for ax in [ax_cond, ax_tab, ax_info, ax_schema]:
    ax.set_facecolor('#080818')

# Sliders
ax_sCr  = fig.add_axes([0.28, 0.21, 0.14, 0.022])
ax_sVr  = fig.add_axes([0.28, 0.16, 0.14, 0.022])
ax_sCox = fig.add_axes([0.28, 0.11, 0.14, 0.022])
ax_sv   = fig.add_axes([0.28, 0.06, 0.14, 0.022])

for a in [ax_sCr, ax_sVr, ax_sCox, ax_sv]:
    a.set_facecolor('#0d0d20')

sl_Cr  = Slider(ax_sCr,  'C reducteur (mol/L)', 0.001, 0.020,
                valinit=0.005, valstep=0.001, color='#27ae60')
sl_Vr  = Slider(ax_sVr,  'V reducteur (mL)',    100, 500,
                valinit=200,  valstep=10,    color='#3498db')
sl_Cox = Slider(ax_sCox, 'C oxydant (mol/L)',   0.01, 0.5,
                valinit=0.10, valstep=0.01,  color='#9b59b6')
sl_v   = Slider(ax_sv,   'Vitesse anim.',       0.2,  5.0,
                valinit=1.0,  valstep=0.1,   color='white')

for sl in [sl_Cr, sl_Vr, sl_Cox, sl_v]:
    sl.label.set_color('white')
    sl.valtext.set_color('white')
    anim.curseur(sl)

ax_radio = fig.add_axes([0.50, 0.02, 0.21, 0.24])
ax_radio.set_facecolor('#0d0d20')
ax_radio.set_title("Systeme", fontsize=8, color='white')
radio = sans_blit(RadioButtons, ax_radio, list(SYSTEMES.keys()),
                  active=0, activecolor='#f1c40f')
for lbl in radio.labels:
    lbl.set_fontsize(9); lbl.set_color('white')

ax_btn = fig.add_axes([0.75, 0.15, 0.08, 0.06])
ax_rst = fig.add_axes([0.75, 0.07, 0.08, 0.06])
btn     = sans_blit(Button, ax_btn, 'Pause', color='#1a1a2e', hovercolor='#2a2a4e')
btn_rst = sans_blit(Button, ax_rst, 'Reset', color='#1a1a2e', hovercolor='#2a2a4e')
btn.label.set_color('white'); btn_rst.label.set_color('white')

etat = {'sys_nom': INIT, 'V_verse': 0.0, 'pause': False, 'cache': None,
        'el': {}, 'mobiles': [], 'dessine': None}


def recalc():
    sys = SYSTEMES[etat['sys_nom']]
    Cr  = sl_Cr.val; Vr = sl_Vr.val; Cox = sl_Cox.val
    V_arr, s_arr, Ve = courbe_sigma(sys, Cr, Vr, Cox)
    etat['cache'] = {'sys': sys, 'sys_nom': etat['sys_nom'],
                     'Cr': Cr, 'Vr': Vr, 'Cox': Cox,
                     'V_arr': V_arr, 's_arr': s_arr, 'Ve': Ve}


# ============================================================
# CONSTRUCTION DU DECOR (une fois par réglage)
# ============================================================

def construire_conductivite(cache, el):
    ax_cond.cla()
    ax_cond.set_facecolor('#080818')
    ax_cond.tick_params(colors='#aaa', labelsize=8)
    ax_cond.grid(True, alpha=0.15, color='#333')
    for sp in ax_cond.spines.values(): sp.set_edgecolor('#333')
    ax_cond.set_xlabel("Volume oxydant verse (mL)", fontsize=9, color='#aaa')
    ax_cond.set_ylabel("sigma corrigee (mS.cm-1)", fontsize=9, color='#aaa')
    ax_cond.set_title(
        "Suivi conductimetrique  --  sigma = f(V)  (dilution corrigee -> droites)",
        fontsize=9, color='white', pad=4)

    V_arr = cache['V_arr']; s_arr = cache['s_arr']; Ve = cache['Ve']
    sys   = cache['sys']
    col_ox  = sys['col_ox']; col_red = sys['col_red']
    ax_cond.set_xlim(0, V_arr[-1] * 1.05)
    s_max = s_arr.max()
    cache['s_max'] = s_max
    ax_cond.set_ylim(0, s_max * 1.12)

    mask_av = V_arr < Ve * 0.88
    mask_ap = V_arr > Ve * 1.12
    if mask_av.sum() > 2 and mask_ap.sum() > 2:
        p1 = np.polyfit(V_arr[mask_av], s_arr[mask_av], 1)
        p2 = np.polyfit(V_arr[mask_ap], s_arr[mask_ap], 1)
        x_ext = np.array([0, V_arr[-1]])
        ax_cond.plot(x_ext, np.polyval(p1, x_ext), color=col_red, lw=1.2,
                     linestyle='--', alpha=0.45, label='Droite 1')
        ax_cond.plot(x_ext, np.polyval(p2, x_ext), color=col_ox, lw=1.2,
                     linestyle='--', alpha=0.45, label='Droite 2')

    mask_b = V_arr <= Ve; mask_a = V_arr >= Ve
    ax_cond.plot(V_arr[mask_b], s_arr[mask_b], color=col_red, lw=1.5, alpha=0.28)
    ax_cond.plot(V_arr[mask_a], s_arr[mask_a], color=col_ox,  lw=1.5, alpha=0.28)
    el['prog_av'], = ax_cond.plot([], [], color=col_red, lw=2.8)
    el['prog_ap'], = ax_cond.plot([], [], color=col_ox, lw=2.8)

    s_Ve = float(np.interp(Ve, V_arr, s_arr))
    ax_cond.plot([Ve, Ve], [0, s_Ve], color='#f1c40f', lw=1.8, linestyle=':', alpha=0.90)
    ax_cond.plot([0, Ve], [s_Ve, s_Ve], color='#f1c40f', lw=1.5, linestyle=':', alpha=0.75)
    ax_cond.plot(Ve, s_Ve, '*', color='#f1c40f', markersize=14, zorder=6)
    ax_cond.text(Ve + V_arr[-1]*0.01, s_max*0.04, "Ve=" + f"{Ve:.1f}" + " mL",
                 color='#f1c40f', fontsize=9, fontweight='bold')
    ax_cond.text(V_arr[-1]*0.01, s_Ve + s_max*0.02, f"{s_Ve:.2f}" + " mS/cm",
                 color='#f1c40f', fontsize=8)
    ax_cond.text(Ve*0.4, s_max*0.92, "Consommation " + sys['reducteur'],
                 color=col_red, fontsize=8, ha='center',
                 bbox=dict(boxstyle='round,pad=0.2', facecolor='#0a0a18',
                           edgecolor=col_red, alpha=0.85))
    ax_cond.text(Ve*1.6, s_max*0.92, "Exces " + sys['oxydant'],
                 color=col_ox, fontsize=8, ha='center',
                 bbox=dict(boxstyle='round,pad=0.2', facecolor='#0a0a18',
                           edgecolor=col_ox, alpha=0.85))
    ax_cond.legend(fontsize=7.5, facecolor='#0d0d20', labelcolor='white',
                   edgecolor='#333', loc='upper right')
    el['pt'], = ax_cond.plot([], [], 'o', color='white', markersize=10, zorder=7)
    el['pt_txt'] = ax_cond.text(0, 0, "", color='white', fontsize=8.5, fontweight='bold',
                                bbox=dict(boxstyle='round,pad=0.2', facecolor='#0a0a18',
                                          edgecolor='white', alpha=0.9))


def construire_tableau(cache, el):
    ax_tab.cla()
    ax_tab.axis('off')
    ax_tab.set_title("Tableau d avancement", fontsize=8, color='#f1c40f', pad=4)
    ax_tab.set_xlim(0, 10); ax_tab.set_ylim(-0.5, 10)
    sys = cache['sys']
    xs = [0.0, 2.2, 4.2, 6.2, 8.2]
    hs = ['Etat', sys['reducteur']+'(mmol)', sys['oxydant']+'(mmol)',
          sys['prod_red']+'(mmol)', sys['prod_ox']+'(mmol)']
    cs = ['#aaa', '#27ae60', sys['col_ox'], '#f39c12', '#74b9ff']
    y  = 9.3
    for xp, h, c in zip(xs, hs, cs):
        ax_tab.text(xp, y, h, color=c, fontsize=6.5, fontweight='bold', ha='left', va='center')
    y -= 1.2
    el['tab'] = []
    for label in ("Init.", "Cours"):
        ligne = []
        for k, (xp, c) in enumerate(zip(xs, cs)):
            t = ax_tab.text(xp, y, label if k == 0 else "", color=c, fontsize=7.5,
                            ha='left', va='center')
            ligne.append(t)
        el['tab'].append(ligne)
        y -= 1.4
    ax_tab.add_patch(patches.Rectangle((0, 4.5), 10, 0.55, facecolor='#222', alpha=0.8))
    el['barre'] = patches.Rectangle((0, 4.5), 0, 0.55, facecolor='#f1c40f', alpha=0.85)
    ax_tab.add_patch(el['barre'])
    el['barre_txt'] = ax_tab.text(5, 4.78, "", ha='center', va='center', color='white',
                                  fontsize=7.5, fontweight='bold')
    ax_tab.text(5, 3.2, sys['reaction'], ha='center', color='#aaa', fontsize=7,
                bbox=dict(boxstyle='round,pad=0.2', facecolor='#0d0d20',
                          edgecolor='#555', alpha=0.9))
    ax_tab.text(5, 1.8, "E0(ox/red) = " + f"{sys['E_ox']:.2f}" + " V     " +
                "E0(Fe3+/Fe2+) = " + f"{sys['E_red']:.2f}" + " V",
                ha='center', color='#2ecc71', fontsize=7.5,
                bbox=dict(boxstyle='round,pad=0.2', facecolor='#001a00',
                          edgecolor='#2ecc71', alpha=0.85))
    ax_tab.text(5, 0.6, "DeltaE0 = " + f"{sys['E_ox']-sys['E_red']:.2f}" +
                " V  ->  reaction spontanee et totale",
                ha='center', color='#f1c40f', fontsize=7.5)


def construire_info(cache, el):
    ax_info.cla()
    ax_info.axis('off')
    ax_info.set_title("Ions en solution  --  lambda (S.cm2.mol-1)",
                      fontsize=8, color='#f1c40f', pad=4)
    ax_info.set_xlim(0, 10); ax_info.set_ylim(0, 10)
    sys = cache['sys']
    _, ions, _ = calc_sigma(0.0, sys, cache['Cr'], cache['Vr'], cache['Cox'])
    y = 9.0; pas = 1.25
    ax_info.text(0.2, y, "Ion",     color='#aaa', fontsize=7.5, fontweight='bold')
    ax_info.text(3.2, y, "C (mM)",  color='#aaa', fontsize=7.5, fontweight='bold')
    ax_info.text(5.5, y, "lambda",  color='#aaa', fontsize=7.5, fontweight='bold')
    ax_info.text(7.5, y, "contrib", color='#aaa', fontsize=7.5, fontweight='bold')
    y -= 0.7
    col_map = {
        'H+'             : '#e74c3c',
        'SO4--'          : '#8e44ad',
        sys['reducteur'] : sys['col_red'],
        sys['prod_red']  : '#f39c12',
        sys['prod_ox']   : '#74b9ff',
        sys['oxydant']   : sys['col_ox'],
        sys['sel_ox']    : '#aaa',
    }
    el['ions'] = []
    for ion in ions:
        col = col_map.get(ion, '#aaa')
        ax_info.text(0.2, y, ion, color=col, fontsize=8, fontweight='bold')
        ax_info.text(5.5, y, f"{LAMBDA.get(ion, 60.0):.1f}", color='#aaa', fontsize=7.5)
        tC = ax_info.text(3.2, y, "", color='white', fontsize=7.5)
        tc = ax_info.text(7.5, y, "", color=col, fontsize=7.5, fontweight='bold')
        el['ions'].append((ion, tC, tc))
        y -= pas
    ax_info.add_patch(patches.Rectangle((0, y-0.1), 10, 0.55, facecolor='#1a1800', alpha=0.9))
    el['total'] = ax_info.text(5, y+0.17, "", ha='center', color='#f1c40f', fontsize=9,
                               fontweight='bold')


def construire_schema(cache, el):
    ax_schema.cla()
    ax_schema.set_facecolor('#060612')
    ax_schema.axis('off')
    ax_schema.set_xlim(0, 10)
    ax_schema.set_ylim(0, 14)
    sys   = cache['sys']
    V_max = cache['V_arr'][-1]
    ax_schema.add_patch(patches.Rectangle((3.5, 7.0), 1.4, 6.0, facecolor='#1a2a3a',
                                          edgecolor='#7fb3d3', lw=1.5, alpha=0.85))
    el['burette'] = patches.Rectangle((3.6, 7.1), 1.2, 5.8, facecolor=sys['col_ox'], alpha=0.60)
    ax_schema.add_patch(el['burette'])
    for i in range(11):
        yg = 7.1 + i*0.58
        ax_schema.plot([3.5, 3.7], [yg, yg], color='#555', lw=0.8)
        ax_schema.text(3.4, yg, f"{V_max*i/10:.0f}", ha='right', va='center',
                       color='#777', fontsize=6)
    ax_schema.add_patch(patches.Polygon([[3.5,7.0],[4.9,7.0],[4.6,6.3],[3.8,6.3]],
                        closed=True, facecolor='#1a2a3a', edgecolor='#7fb3d3', lw=1.2))
    ax_schema.add_patch(patches.Circle((4.2, 6.35), 0.18, facecolor='#f39c12', alpha=0.9))
    el['goutte'] = patches.Ellipse((4.2, 6.1), 0.13, 0.22, facecolor=sys['col_ox'], alpha=0.85)
    ax_schema.add_patch(el['goutte'])
    ax_schema.text(4.2, 13.3, sys['oxydant'], ha='center', va='top', color=sys['col_ox'],
                   fontsize=9, fontweight='bold')
    el['vol_txt'] = ax_schema.text(4.2, 12.8, "", ha='center', va='top', color='#aaa',
                                   fontsize=7.5)
    ax_schema.add_patch(patches.Polygon([
        [1.5,5.4],[2.0,5.4],[1.2,1.5],[1.0,1.2],
        [7.5,1.2],[7.3,1.5],[6.5,5.4],[7.0,5.4],[7.0,5.8],[1.5,5.8],
    ], closed=True, facecolor='#0d2840', edgecolor='#5d9ec7', lw=1.8, alpha=0.65))
    el['sol1'] = patches.Polygon([[1.5,2.2],[6.5,2.2],[6.2,3.5],[1.8,3.5]],
                                 closed=True, facecolor='white', alpha=0.55, zorder=3)
    el['sol2'] = patches.Rectangle([1.0,1.2], 6.5, 1.0, facecolor='white', alpha=0.55, zorder=3)
    ax_schema.add_patch(el['sol1']); ax_schema.add_patch(el['sol2'])
    el['agitateur'] = patches.Ellipse((4.0,1.55), 1.8, 0.32, angle=0,
                                      facecolor='#bdc3c7', alpha=0.8, zorder=4)
    ax_schema.add_patch(el['agitateur'])
    for xp in [3.0, 4.6]:
        ax_schema.add_patch(patches.Rectangle((xp, 1.8), 0.22, 2.4, facecolor='#f39c12',
                                              edgecolor='white', lw=1.0, alpha=0.85, zorder=5))
    ax_schema.plot([3.11,3.11,4.60,4.60],[4.2,4.55,4.55,4.2], color='#f39c12', lw=1.5)
    ax_schema.text(5.0, 3.5, "electrode\nconductimetrique", ha='left', va='center',
                   color='#f39c12', fontsize=7.0, zorder=6)
    ax_schema.add_patch(patches.FancyBboxPatch((5.2, 5.55), 3.4, 1.0, boxstyle='round,pad=0.1',
                                               facecolor='#1a2a1a', edgecolor='#2ecc71', lw=1.5))
    el['afficheur'] = ax_schema.text(6.9, 6.05, "", ha='center', va='center', color='#2ecc71',
                                     fontsize=12, fontweight='bold', family='monospace')
    ax_schema.text(8.55, 6.05, "mS/cm", ha='left', va='center', color='#2ecc71', fontsize=7)
    ax_schema.text(4.0, 4.1, sys['reducteur'], ha='center', color=sys['col_red'],
                   fontsize=9, fontweight='bold', zorder=6)
    el['sigma_txt'] = ax_schema.text(4.0, 0.6, "", ha='center', color='white', fontsize=10,
                                     fontweight='bold',
                                     bbox=dict(boxstyle='round,pad=0.3', facecolor='#0a0a18',
                                               edgecolor='#2ecc71', lw=2, alpha=0.95))


def construire():
    if etat['cache'] is None:
        recalc()
    cache = etat['cache']
    el = {}
    construire_conductivite(cache, el)
    construire_tableau(cache, el)
    construire_info(cache, el)
    construire_schema(cache, el)
    mobiles = [el[k] for k in ('prog_av', 'prog_ap', 'pt', 'pt_txt', 'barre', 'barre_txt',
                               'burette', 'goutte', 'vol_txt', 'sol1', 'sol2', 'agitateur',
                               'afficheur', 'sigma_txt', 'total')]
    for ligne in el['tab']:
        mobiles += ligne[1:]
    for (_, tC, tc) in el['ions']:
        mobiles += [tC, tc]
    anim.remplacer(etat['mobiles'], mobiles)
    etat['el'], etat['mobiles'], etat['dessine'] = el, mobiles, None


# ============================================================
# ANIMATION
# ============================================================

def update(dt):
    cache = etat['cache']
    el    = etat['el']
    sys   = cache['sys']
    V_arr, s_arr, Ve = cache['V_arr'], cache['s_arr'], cache['Ve']
    V_max = V_arr[-1]
    if not etat['pause']:
        etat['V_verse'] = min(etat['V_verse'] + dt * V_max * sl_v.val / DUREE_DOSAGE, V_max)
    V_cur = etat['V_verse']
    if etat['dessine'] == V_cur:
        return
    etat['dessine'] = V_cur
    s_cur = float(np.interp(V_cur, V_arr, s_arr))
    s_max = cache['s_max']

    # Courbe
    i = np.searchsorted(V_arr, V_cur, side='right')
    av = V_arr[:i] <= Ve
    el['prog_av'].set_data(V_arr[:i][av], s_arr[:i][av])
    el['prog_ap'].set_data(V_arr[:i][~av], s_arr[:i][~av])
    el['pt'].set_data([V_cur], [s_cur])
    el['pt_txt'].set_position((min(V_cur + V_max*0.01, V_max*0.85),
                               min(s_cur + s_max*0.04, s_max*1.05)))
    el['pt_txt'].set_text(f"{s_cur:.2f}" + " mS/cm")

    # Tableau d'avancement (mmol)
    n_ox = sys['n_ox']; n_red = sys['n_red']
    n_Fe_i  = cache['Cr'] * cache['Vr']
    n_ox_v  = cache['Cox'] * V_cur
    x       = min(n_Fe_i/n_red, n_ox_v/n_ox)
    valeurs = [[f"{n_Fe_i:.2f}", f"{n_ox_v:.2f}", "0", "0"],
               [f"{max(n_Fe_i - n_red*x, 0):.2f}", f"{max(n_ox_v - n_ox*x, 0):.2f}",
                f"{n_red*x:.2f}", f"{n_ox*x:.2f}"]]
    for ligne, vals in zip(el['tab'], valeurs):
        for t, v in zip(ligne[1:], vals):
            t.set_text(v)
    x_frac = min(V_cur / max(Ve, 0.01), 1.0)
    el['barre'].set_width(10 * x_frac)
    el['barre_txt'].set_text("Avancement : " + f"{x_frac:.0%}" + "   Ve = " + f"{Ve:.1f}" + " mL")

    # Ions
    _, ions, Vt = calc_sigma(V_cur, sys, cache['Cr'], cache['Vr'], cache['Cox'])
    total = 0.0
    for ion, tC, tc in el['ions']:
        C_mM = ions.get(ion, 0.0) / Vt * 1000
        cont = LAMBDA.get(ion, 60.0) * C_mM / 1000          # mS/cm
        total += cont
        tC.set_text(f"{C_mM:.2f}")
        tc.set_text(f"{cont:.3f}")
    el['total'].set_text("sigma = " + f"{total:.2f}" + " mS/cm  (sans correction)")

    # Schéma
    frac = max(1.0 - V_cur/max(V_max, 0.01), 0.0)
    el['burette'].set_height(5.8 * frac)
    vis = V_cur > 0.01 and frac > 0.01
    el['goutte'].set_visible(vis)
    if vis:
        el['goutte'].set_center((4.2, 6.1 - ((V_cur*3.5) % 1.0)*1.5))
    el['vol_txt'].set_text(f"{V_cur:.1f} / {V_max:.0f} mL")
    c1, c2 = hex2rgb(sys['col_sol_av']), hex2rgb(sys['col_sol_ap'])
    col_sol = rgb2hex([c1[k]*(1-x_frac) + c2[k]*x_frac for k in range(3)])
    el['sol1'].set_facecolor(col_sol); el['sol2'].set_facecolor(col_sol)
    el['agitateur'].set_angle(V_cur*20 % 360)
    el['afficheur'].set_text(f"{s_cur:.2f}")
    el['sigma_txt'].set_text("sigma = " + f"{s_cur:.2f}" + " mS/cm")

    titre_fig.set_text(
        "Suivi conductimetrique  |  " + etat['sys_nom'] +
        "  |  V=" + f"{V_cur:.1f}" + " mL" +
        "  |  sigma=" + f"{s_cur:.2f}" + " mS/cm" +
        "  |  Ve=" + f"{Ve:.1f}" + " mL"
    )


def on_radio(label):
    etat['sys_nom'] = label; etat['V_verse'] = 0.0; etat['cache'] = None; construire()

def on_btn(event):
    etat['pause'] = not etat['pause']
    btn.label.set_text('Play' if etat['pause'] else 'Pause')
    anim.tout_redessiner()

def on_reset(event):
    etat['V_verse'] = 0.0

def on_slider(val):
    etat['V_verse'] = 0.0; etat['cache'] = None; construire()

radio.on_clicked(on_radio); btn.on_clicked(on_btn)
btn_rst.on_clicked(on_reset)
for sl in [sl_Cr, sl_Vr, sl_Cox]: sl.on_changed(on_slider)

construire()
anim.ajouter(titre_fig)
# ============================================================
# ÉTAPES DE L'EXPLICATION
# ============================================================

def regler(sys=0, depart=0.0):
    """Choisit le système et place le dosage à la fraction « depart » de V_E."""
    if radio.value_selected != list(SYSTEMES)[sys]:
        radio.set_active(sys)
    for sl, v in ((sl_Cr, 0.005), (sl_Vr, 200), (sl_Cox, 0.10)):
        if sl.val != v:
            sl.set_val(v)
    sl_v.set_val(1.0)
    etat['V_verse'] = depart * etat['cache']['Ve']
    etat['pause'] = False

def Ve():
    return etat['cache']['Ve']

def sur_courbe(V):
    c = etat['cache']
    return ax_cond, V, float(np.interp(V, c['V_arr'], c['s_arr']))

ETAPES = [
    dict(titre="1. Suivre un titrage par conductimétrie",
         texte="On titre une solution d'ions fer(II) Fe²⁺ par une solution de permanganate de potassium. "
               "Une cellule conductimétrique plongée dans le bécher mesure la conductivité σ après chaque "
               "ajout. On trace σ = f(V versé).",
         eq=r"$\sigma = \sum_i \lambda_i\,[X_i]$",
         action=lambda: regler(), cible=lambda: (ax_schema, 3.8, 3.0), duree=13),
    dict(titre="2. La réaction support du titrage",
         texte="Elle doit être rapide, totale et unique, et faire apparaître ou disparaître des ions : "
               "sinon la conductivité ne varierait pas. Ici les ions permanganate oxydent les ions fer(II), "
               "en consommant beaucoup d'ions H⁺.",
         eq=r"$\mathrm{MnO_4^- + 5\,Fe^{2+} + 8\,H^+ \rightarrow Mn^{2+} + 5\,Fe^{3+} + 4\,H_2O}$",
         cible=lambda: (ax_tab, 5.0, 3.2), duree=14),
    dict(titre="3. Avant l'équivalence : σ diminue",
         texte="Chaque ion MnO₄⁻ versé réagit immédiatement et consomme 8 ions H⁺. Or les ions H⁺ sont de "
               "loin les plus conducteurs (λ ≈ 350 S·cm²·mol⁻¹) : la conductivité diminue, de façon linéaire.",
         eq=r"$\lambda(\mathrm{H^+}) \gg \lambda(\mathrm{autres\ ions})$",
         action=lambda: regler(depart=0.2), cible=lambda: (ax_info, 1.0, 8.3), duree=14),
    dict(titre="4. Après l'équivalence : σ augmente légèrement",
         texte="Tout le fer(II) a réagi : les ions MnO₄⁻ et K⁺ versés ne réagissent plus et s'accumulent "
               "dans le bécher. Ils sont peu conducteurs : la conductivité augmente un peu, selon une autre "
               "droite. La pente change nettement à l'équivalence.",
         eq=r"$\mathrm{MnO_4^-}$ et $\mathrm{K^+}$ en excès",
         action=lambda: regler(depart=1.3), cible=lambda: sur_courbe(Ve() * 1.9), duree=14),
    dict(titre="5. Le volume équivalent",
         texte="Les points s'alignent sur deux droites. Le volume équivalent VE est l'abscisse du point "
               "d'intersection de ces deux droites (étoile jaune).",
         eq=r"$V_E$ : intersection des deux droites",
         cible=lambda: sur_courbe(Ve()), duree=13),
    dict(titre="6. Exploiter l'équivalence",
         texte="À l'équivalence, les réactifs ont été introduits dans les proportions stœchiométriques "
               "(1 MnO₄⁻ pour 5 Fe²⁺). On en déduit la concentration de la solution titrée.",
         eq=r"$\dfrac{C_{\mathrm{red}}\,V_{\mathrm{red}}}{5} = C_{\mathrm{ox}}\,V_E$",
         cible=lambda: (ax_tab, 5.0, 4.78), duree=14),
    dict(titre="7. L'effet de la dilution",
         texte="Le volume du mélange augmente pendant le titrage, ce qui fait baisser toutes les "
               "concentrations. On travaille avec un grand volume (200 à 300 mL d'eau ajoutée) et on "
               "corrige σ : les deux parties de la courbe deviennent de vraies droites.",
         eq=r"$\sigma_{\mathrm{corr}} = \sigma \times \dfrac{V_0 + V}{V_0}$",
         cible=lambda: (ax_info, 5.0, ax_info.texts[-1].get_position()[1]), duree=15),
    dict(titre="8. Un autre titrage : les ions cérium(IV)",
         texte="Avec Ce⁴⁺, aucun ion H⁺ n'est consommé : avant l'équivalence σ augmente (les ions Fe³⁺ formés "
               "conduisent mieux que les Fe²⁺), puis plus vite après. L'équivalence se repère toujours par "
               "le changement de pente.",
         eq=r"$\mathrm{Ce^{4+} + Fe^{2+} \rightarrow Ce^{3+} + Fe^{3+}}$",
         action=lambda: regler(sys=2), cible=lambda: sur_courbe(Ve()), duree=16),
]

guide = Guide(anim, ETAPES)
guide.lancer(update)

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. Avant l'équivalence, quels ions disparaissent ? Pourquoi la conductivité
#    baisse-t-elle autant alors que des ions Fe3+ apparaissent ?
#    (indice : comparez lambda(H+) aux autres conductivités molaires)
# 2. Après l'équivalence, quels ions s'accumulent ? Pourquoi la pente est-elle
#    positive mais faible ?
# 3. Comparez les trois systèmes : lequel donne la rupture de pente la plus nette ?
# 4. Vérification à la main (MnO4- / Fe2+) : C(Fe2+) = 0,005 mol/L, V = 200 mL,
#    C(MnO4-) = 0,10 mol/L. À l'équivalence n(MnO4-) = n(Fe2+) / 5, donc
#    Ve = 0,005 × 200 / (5 × 0,10) = 2,0 mL.
# 5. Contribution de H+ au départ : C(H+) = 0,020 mol/L,
#    sigma(H+) = lambda × C = 349,8 × 0,020 ≈ 7,0 mS/cm.
