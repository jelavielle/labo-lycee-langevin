# ============================================================
# VERSION EXPLIQUÉE : bandeau d'explications pas à pas en bas de la
# fenêtre (◀ ▶, lecture automatique, flèches du clavier).
# DOSAGE PHMÉTRIQUE
# Titrage acide/base avec courbe de pH rigoureuse
# Bilan de charge : H+ + cations = OH- + anions (bissection)
#
# Systemes disponibles :
#   HCl / NaOH         (fort/fort)
#   CH3COOH / NaOH     (acide faible / base forte)
#   NH3 / HCl          (base faible / acide fort)
#
# pKa modifiable via slider
# Affichage : Ka, pKa, Qr, tableau avancement, methode des tangentes
#
# Niveau : Terminale, CPGE, Licence
# Environnement : Thonny ou EduPython / Python 3 + matplotlib
# Amélioré le 04/10/2026 : animation fluide (décor construit une seule fois)
# ============================================================
# FONCTIONNALITÉS :
#   - Animation fluide (blitting, temps réel)
#   - Courbe pH = f(V), dérivée, lecture du pKa à la demi-équivalence
#   - Méthode des tangentes (bouton)
#   - Tableau d'avancement, Ka et Qr ; schéma burette + erlenmeyer
# ============================================================

import time
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.widgets import Slider, Button, RadioButtons
from matplotlib.transforms import Bbox
import matplotlib.gridspec as gridspec

Ke = 1e-14

# ============================================================
# SYSTEMES DISPONIBLES
# ============================================================

SYSTEMES = {
    'HCl / NaOH'    : {'acid':'fort',   'base':'fort',
                        'pKa_acid':[], 'pKa_base':[],
                        'acid_label':'HCl',    'base_label':'NaOH'},
    'AcOH / NaOH'   : {'acid':'faible', 'base':'fort',
                        'pKa_acid':[4.75], 'pKa_base':[],
                        'acid_label':'AcOH',   'base_label':'NaOH'},
    'NH3 / HCl'     : {'acid':'fort',   'base':'faible',
                        'pKa_acid':[], 'pKa_base':[9.25],
                        'acid_label':'HCl',    'base_label':'NH3'},
}

INIT = 'AcOH / NaOH'

# ============================================================
# CALCUL DU pH — BILAN DE CHARGE (BISSECTION)
# ============================================================

def calc_pH(C_acid, C_base, pKa_acid, pKa_base, type_acid, type_base):
    """
    Bilan de charge : f(h) = H+ + Na+ - OH- - Cl- - A^n- = 0
    C_acid : concentration totale acide sous toutes formes (mol/L)
    C_base : concentration totale base sous toutes formes (mol/L)
    """
    def f(h):
        val = h - Ke / h   # H+ - OH-

        # Cations forts (Na+) et anions forts (Cl-)
        if type_base == 'fort':
            val += C_base   # Na+
        if type_acid == 'fort':
            val -= C_acid   # Cl-

        # Acide polyprotique faible : contribution anionique
        if type_acid == 'faible' and pKa_acid:
            Ka = [10**(-p) for p in sorted(pKa_acid)]
            n  = len(Ka)
            def alpha_i(i):
                num = 1.0
                for j in range(i): num *= Ka[j]
                return num * h**(n - i)
            D = sum(alpha_i(i) for i in range(n + 1))
            for i in range(1, n + 1):
                val -= i * alpha_i(i) / D * C_acid

        # Base polyprotique faible (BH_n -> on la traite comme acide de Ka = Ke/Kb)
        # pKa_base contient les pKa de l acide conjugue BH+, BH2+...
        # ordonnes du plus basique (pKa le plus grand) au moins basique
        if type_base == 'faible' and pKa_base:
            # La base B a un acide conjugue BH+ de pKa donne
            # Comme titrant = acide fort, on a dans la solution :
            # B + acide fort -> BH+ + eau
            # La base totale est C_base (sous toutes formes B + BH+ ...)
            # On traite C_base comme un acide de pKa = pKa_base[0] inverse
            # (la base est l acide conjugue de l acide fort)
            pKa_b = sorted(pKa_base, reverse=True)
            Ka_b  = [10**(-p) for p in pKa_b]
            n     = len(Ka_b)
            def alpha_b(i):
                # forme BH_i^i+ (i protons ajoutes a la base)
                num = 1.0
                for j in range(i): num *= Ka_b[n - 1 - j]
                return num * h**(i)  # simplifie
            # Utilisation de la definition correcte :
            # alpha_BH^+ = Ka / (Ka + h) pour monobase
            # Contribution cationique de BH+
            if n == 1:
                Ka1  = Ka_b[0]
                fBH  = h / (h + Ka1)   # fraction protonee BH+
                val += fBH * C_base     # BH+ est un cation
            elif n == 2:
                Ka1, Ka2 = Ka_b[0], Ka_b[1]
                # Especes : B, BH+, BH2++
                D2   = h**2 + Ka1*h + Ka1*Ka2
                fBH  = Ka1 * h / D2
                fBH2 = h**2 / D2
                val += fBH * C_base + 2 * fBH2 * C_base
        return val

    lo, hi = 1e-16, 10.0
    for _ in range(100):
        mid = (lo + hi) / 2
        if f(lo) * f(mid) < 0:
            hi = mid
        else:
            lo = mid
    return -np.log10(max((lo + hi) / 2, 1e-16))


def pH_melange(V_verse_mL, sys, C_titre, V_titre_mL, C_titrante):
    """pH pour V_verse_mL de titrant verse."""
    V_tot_L = (V_titre_mL + V_verse_mL) / 1000.0
    n_titre  = C_titre * V_titre_mL / 1000.0
    n_titr   = C_titrante * V_verse_mL / 1000.0

    pKa_acid = sys['pKa_acid']
    pKa_base = sys['pKa_base']
    type_acid = sys['acid']
    type_base = sys['base']

    if type_base == 'fort':
        # Titrage de l acide par NaOH
        n_NaOH = n_titr
        if type_acid == 'fort':
            # HCl restant ou NaOH en exces
            n_HCl_rest = max(n_titre - n_NaOH, 0)
            n_NaOH_exc = max(n_NaOH - n_titre, 0)
            C_a = n_HCl_rest / V_tot_L
            C_b = n_NaOH_exc / V_tot_L
            return calc_pH(C_a, C_b, [], [], 'fort', 'fort')
        else:
            # Acide faible polyprotique
            C_A_tot  = n_titre / V_tot_L    # concentration totale acide (toutes formes)
            C_NaOH   = n_NaOH / V_tot_L
            return calc_pH(C_A_tot, C_NaOH, pKa_acid, [], 'faible', 'fort')
    else:
        # Titrage de la base faible par HCl
        n_HCl = n_titr
        C_B_tot = n_titre / V_tot_L
        C_HCl   = n_HCl  / V_tot_L
        return calc_pH(C_HCl, C_B_tot, [], pKa_base, 'fort', 'faible')


def courbe_pH(sys, C_titre, V_titre_mL, C_titrante, n_pts=500):
    """Calcule la courbe de pH avec densification autour des equivalents."""
    n_prot = max(len(sys['pKa_acid']) + len(sys['pKa_base']), 1)
    V_eq1  = C_titre * V_titre_mL / C_titrante
    V_max  = V_eq1 * (n_prot + 0.6)
    # Grille reguliere + points concentres autour de chaque Ve
    V_reg  = np.linspace(0.001, V_max, n_pts)
    V_extra = []
    for k in range(1, n_prot + 1):
        Ve_k = V_eq1 * k
        V_extra.extend(np.linspace(max(Ve_k - 1.0, 0.001),
                                    min(Ve_k + 1.0, V_max), 80))
    V_arr = np.unique(np.concatenate([V_reg, V_extra]))
    pH_arr = np.clip(
        np.array([pH_melange(v, sys, C_titre, V_titre_mL, C_titrante)
                  for v in V_arr]),
        0, 14)
    return V_arr, pH_arr


def pts_equivalents(V_arr, pH_arr, n_prot):
    """Localise les points equivalents par max de |dpH/dV|.
    Pour n_prot=1 : cherche le max global.
    Pour n_prot>1 : divise en n_prot fenetres."""
    dV    = np.diff(V_arr)
    dpH   = np.abs(np.diff(pH_arr))
    deriv = dpH / np.maximum(dV, 1e-10)
    V_eqs = []
    if n_prot == 1:
        idx = int(np.argmax(deriv))
        V_eqs.append(float((V_arr[idx] + V_arr[idx+1]) / 2))
    else:
        step = len(V_arr) // (n_prot + 1)
        for i in range(n_prot):
            i0  = i * step
            i1  = min((i + 1) * step, len(deriv) - 1)
            idx = i0 + int(np.argmax(deriv[i0:i1]))
            V_eqs.append(float((V_arr[idx] + V_arr[idx+1]) / 2))
    return V_eqs


# ============================================================
# INFORMATIONS ANALYTIQUES
# ============================================================

def get_Qr_Ka(V_verse_mL, sys, C_titre, V_titre_mL, C_titrante):
    """Retourne Qr, Ka et pKa pour le premier equilibre."""
    pKa_list = sys['pKa_acid'] or sys['pKa_base']
    if not pKa_list:
        return None, None, None

    pKa1 = pKa_list[0]
    Ka1  = 10**(-pKa1)
    pH   = pH_melange(V_verse_mL, sys, C_titre, V_titre_mL, C_titrante)
    h    = 10**(-pH)

    V_tot_L = (V_titre_mL + V_verse_mL) / 1000.0
    n_titre  = C_titre * V_titre_mL / 1000.0
    n_titr   = C_titrante * V_verse_mL / 1000.0

    if sys['base'] == 'fort':
        C_HA  = max(n_titre - n_titr, 0) / V_tot_L
        C_Ac  = min(n_titr, n_titre)      / V_tot_L
    else:
        C_HA  = min(n_titr, n_titre)      / V_tot_L
        C_Ac  = max(n_titre - n_titr, 0)  / V_tot_L

    if C_HA < 1e-10:
        return None, Ka1, pKa1
    Qr = h * C_Ac / C_HA
    return Qr, Ka1, pKa1


def avancement(V_verse_mL, sys, C_titre, V_titre_mL, C_titrante):
    """Avancement de la reaction (0 a 1 au premier equivalent)."""
    n_titre = C_titre * V_titre_mL / 1000.0
    n_titr  = C_titrante * V_verse_mL / 1000.0
    return min(n_titr / max(n_titre, 1e-12), 1.0)

DUREE_DOSAGE = 18.0      # durée (s) d'un dosage complet à vitesse 1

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
                       top=0.92, bottom=0.30,
                       wspace=0.32, hspace=0.42)

ax_ph     = fig.add_subplot(gs[0, 0:2])
ax_deriv  = fig.add_subplot(gs[1, 0])
ax_tab    = fig.add_subplot(gs[1, 1])
ax_schema = fig.add_subplot(gs[0:2, 2])

for ax in [ax_ph, ax_deriv, ax_tab, ax_schema]:
    ax.set_facecolor('#080818')

# Sliders
ax_sCt  = fig.add_axes([0.30, 0.24, 0.12, 0.022])
ax_sVt  = fig.add_axes([0.30, 0.18, 0.12, 0.022])
ax_sCb  = fig.add_axes([0.30, 0.12, 0.12, 0.022])
ax_spK1 = fig.add_axes([0.50, 0.24, 0.10, 0.022])
ax_sv   = fig.add_axes([0.30, 0.06, 0.12, 0.022])

for a in [ax_sCt, ax_sVt, ax_sCb, ax_spK1, ax_sv]:
    a.set_facecolor('#0d0d20')

sl_Ct  = Slider(ax_sCt,  'C titre (mol/L)',   0.01, 1.0,  valinit=0.10, valstep=0.01, color='#3498db')
sl_Vt  = Slider(ax_sVt,  'V titre (mL)',      5,    50,   valinit=20,   valstep=1,    color='#2ecc71')
sl_Cb  = Slider(ax_sCb,  'C titrant (mol/L)', 0.01, 1.0,  valinit=0.10, valstep=0.01, color='#e74c3c')
sl_pK1 = Slider(ax_spK1, 'pKa',               0,    14,   valinit=4.75, valstep=0.05, color='#f39c12')
sl_v   = Slider(ax_sv,   'Vitesse anim.',     0.2,  5.0,  valinit=1.0,  valstep=0.1,  color='white')

for sl in [sl_Ct, sl_Vt, sl_Cb, sl_pK1, sl_v]:
    sl.label.set_color('white')
    sl.valtext.set_color('white')
    anim.curseur(sl)

ax_radio = fig.add_axes([0.64, 0.04, 0.17, 0.22])
ax_radio.set_facecolor('#0d0d20')
ax_radio.set_title("Systeme", fontsize=8, color='white')
radio = sans_blit(RadioButtons, ax_radio, list(SYSTEMES.keys()),
                  active=list(SYSTEMES.keys()).index(INIT), activecolor='#f1c40f')
for lbl in radio.labels:
    lbl.set_fontsize(7.5)
    lbl.set_color('white')

ax_btn  = fig.add_axes([0.84, 0.18, 0.08, 0.06])
ax_rst  = fig.add_axes([0.84, 0.10, 0.08, 0.06])
ax_tang = fig.add_axes([0.84, 0.03, 0.10, 0.06])
ax_tang.set_facecolor('#0d0d20')
btn      = sans_blit(Button, ax_btn,  'Pause',   color='#1a1a2e', hovercolor='#2a2a4e')
btn_rst  = sans_blit(Button, ax_rst,  'Reset',   color='#1a1a2e', hovercolor='#2a2a4e')
btn_tang = sans_blit(Button, ax_tang, 'Tangentes: OFF', color='#1a1a2e', hovercolor='#2a2a4e')
btn.label.set_color('white')
btn_rst.label.set_color('white')
btn_tang.label.set_color('#aaa')
btn_tang.label.set_fontsize(7.5)

etat = {'sys_nom': INIT, 'V_verse': 0.0, 'pause': False,
        'cache': None, 'tangentes': False, 'el': {}, 'mobiles': [], 'dessine': None}


def sys_courant():
    """Copie du système choisi, avec le pKa du curseur (sans modifier SYSTEMES)."""
    base = SYSTEMES[etat['sys_nom']]
    s = dict(base)
    s['pKa_acid'] = list(base['pKa_acid'])
    s['pKa_base'] = list(base['pKa_base'])
    if s['pKa_acid']: s['pKa_acid'][0] = sl_pK1.val
    if s['pKa_base']: s['pKa_base'][0] = sl_pK1.val
    return s


def recalc():
    sys = sys_courant()
    Ct  = sl_Ct.val; Vt = sl_Vt.val; Cb = sl_Cb.val
    n_prot = max(len(sys['pKa_acid']) + len(sys['pKa_base']), 1)
    V_arr, pH_arr = courbe_pH(sys, Ct, Vt, Cb)
    V_eqs = pts_equivalents(V_arr, pH_arr, n_prot)
    dV = np.diff(V_arr)
    deriv = np.clip(np.abs(np.diff(pH_arr) / np.maximum(dV, 1e-10)), 0, 200)
    etat['cache'] = {'sys': sys, 'Ct': Ct, 'Vt': Vt, 'Cb': Cb,
                     'V_arr': V_arr, 'pH_arr': pH_arr, 'V_eqs': V_eqs,
                     'V_mid': (V_arr[:-1] + V_arr[1:]) / 2, 'deriv': deriv}


# ============================================================
# COURBE pH (décor)
# ============================================================

def style(ax, titre_ax, xlabel, ylabel, taille=8):
    ax.set_facecolor('#080818')
    ax.tick_params(colors='#aaa', labelsize=taille - 1)
    ax.grid(True, alpha=0.15, color='#333')
    for sp in ax.spines.values(): sp.set_edgecolor('#333')
    ax.set_xlabel(xlabel, fontsize=taille, color='#aaa')
    ax.set_ylabel(ylabel, fontsize=taille, color='#aaa')
    ax.set_title(titre_ax, fontsize=taille, color='white', pad=4)


def construire_pH(cache, el):
    ax_ph.cla()
    style(ax_ph, "Courbe de titrage pHmetrique", "Volume titrant verse (mL)", "pH", 9)
    V_arr, pH_arr, V_eqs = cache['V_arr'], cache['pH_arr'], cache['V_eqs']
    V_max = V_arr[-1]
    sys_nom = etat['sys_nom']
    est_mono = sys_nom in ['AcOH / NaOH', 'NH3 / HCl', 'HCl / NaOH']
    a_faible = sys_nom in ['AcOH / NaOH', 'NH3 / HCl']
    ax_ph.set_xlim(0, V_max * 1.05)
    ax_ph.set_ylim(-0.5, 14.5)
    ax_ph.axhspan(0,  2,  alpha=0.05, color='#e74c3c')
    ax_ph.axhspan(12, 14, alpha=0.05, color='#3498db')
    ax_ph.axhline(y=7, color='#444', lw=1.0, linestyle=':', alpha=0.7)
    ax_ph.plot(V_arr, pH_arr, color='#74b9ff', lw=1.5, alpha=0.25)
    el['prog'], = ax_ph.plot([], [], color='#74b9ff', lw=2.8)

    # Points équivalents (dérivée)
    for Ve in V_eqs:
        pH_e = float(np.interp(Ve, V_arr, pH_arr))
        ax_ph.plot([Ve, Ve], [0, pH_e], color='#f1c40f', lw=1.8, linestyle=':', alpha=0.85)
        ax_ph.plot(Ve, pH_e, '*', color='#f1c40f', markersize=14, zorder=6)
        ax_ph.text(Ve + V_max*0.005, 0.3, "Ve=" + f"{Ve:.1f}" + " mL",
                   color='#f1c40f', fontsize=8.5, fontweight='bold')

    # Lecture graphique du pKa à la demi-équivalence
    if a_faible and len(V_eqs) >= 1:
        V_demi = V_eqs[0] / 2.0
        pH_demi = float(np.interp(V_demi, V_arr, pH_arr))
        ax_ph.text(V_demi, -0.35, "Ve/2=" + f"{V_demi:.1f}" + " mL", color='#e67e22',
                   fontsize=8, fontweight='bold', ha='center', va='top')
        ax_ph.plot([V_demi, V_demi], [0, pH_demi], color='#e67e22', lw=1.8, linestyle=':',
                   alpha=0.90)
        ax_ph.plot(V_demi, pH_demi, 's', color='#e67e22', markersize=10, zorder=7,
                   markeredgecolor='white', markeredgewidth=1.2)
        ax_ph.plot([0, V_demi], [pH_demi, pH_demi], color='#e67e22', lw=2.2, linestyle=':',
                   alpha=0.95, zorder=6)
        ax_ph.text(V_demi * 0.45, pH_demi + 0.35, "pKa = " + f"{pH_demi:.2f}",
                   color='#e67e22', fontsize=10, fontweight='bold', ha='left', va='bottom',
                   bbox=dict(boxstyle='round,pad=0.25', facecolor='#0a0a18',
                             edgecolor='#e67e22', alpha=0.92))

    # Méthode des tangentes
    if etat['tangentes'] and est_mono and len(V_eqs) == 1:
        tracer_tangentes(V_arr, pH_arr, V_eqs[0], V_max, a_faible)

    el['pt'], = ax_ph.plot([], [], 'o', color='white', markersize=10, zorder=7)
    el['pt_txt'] = ax_ph.text(0, 0, "", color='white', fontsize=9, fontweight='bold',
                              bbox=dict(boxstyle='round,pad=0.2', facecolor='#0a0a18',
                                        edgecolor='white', alpha=0.9))


def tracer_tangentes(V_arr, pH_arr, Ve_reel, V_max, a_faible):
    """Méthode des tangentes parallèles (dosage d'un monoacide / monobase)."""
    dV_ = np.diff(V_arr)
    der_ = np.abs(np.diff(pH_arr)) / np.maximum(dV_, 1e-10)
    idx_saut = int(np.argmax(der_))
    ia1 = max(int(idx_saut * 0.08), 2)
    ib1 = max(int(idx_saut * 0.50), ia1 + 8)
    xi1, yi1 = V_arr[ia1:ib1], pH_arr[ia1:ib1]
    p1 = np.polyfit(xi1, yi1, 1)
    ia2 = min(int(idx_saut * 1.55), len(V_arr)-10)
    ib2 = min(int(idx_saut * 2.30), len(V_arr)-1)
    ia2 = max(ia2, idx_saut + 5)
    xi2, yi2 = V_arr[ia2:ib2], pH_arr[ia2:ib2]
    p2 = np.polyfit(xi2, yi2, 1)
    pente_moy = (p1[0] + p2[0]) / 2.0
    xc1 = float(np.mean(xi1)); yc1 = float(np.polyval(p1, xc1))
    xc2 = float(np.mean(xi2)); yc2 = float(np.polyval(p2, xc2))
    b1 = yc1 - pente_moy * xc1
    b2 = yc2 - pente_moy * xc2
    b_mid = (b1 + b2) / 2.0

    def trace_droite(pente, b, col, label, lw=2.0, ls='--'):
        x_lo = (-0.5 - b) / pente if abs(pente) > 1e-9 else 0
        x_hi = (14.5 - b) / pente if abs(pente) > 1e-9 else V_max
        xl = max(min(x_lo, x_hi), 0)
        xr = min(max(x_lo, x_hi), V_max*1.05)
        if xl < xr:
            xs2 = np.array([xl, xr])
            ax_ph.plot(xs2, pente*xs2+b, color=col, lw=lw, linestyle=ls, alpha=0.92,
                       label=label, zorder=4)

    trace_droite(pente_moy, b1, '#e74c3c', 'T1 (avant saut)')
    trace_droite(pente_moy, b2, '#2ecc71', 'T2 (apres saut)')
    trace_droite(pente_moy, b_mid, '#f1c40f', 'T_mid (milieu)', lw=2.5)
    x_seg = float(V_arr[idx_saut])
    y1, y2, ym = pente_moy*x_seg + b1, pente_moy*x_seg + b2, pente_moy*x_seg + b_mid
    ax_ph.plot([x_seg, x_seg], [y1, y2], color='white', lw=2.2, alpha=0.80, zorder=5)
    ax_ph.plot(x_seg, y1, 'v', color='#e74c3c', markersize=9, zorder=7)
    ax_ph.plot(x_seg, y2, '^', color='#2ecc71', markersize=9, zorder=7)
    ax_ph.plot(x_seg, ym, 'D', color='white', markersize=9, zorder=7)
    for (yv, col, lbl) in [(b1, '#e74c3c', "T1"), (b2, '#2ecc71', "T2"),
                           (b_mid, '#f1c40f', "T_mid")]:
        ax_ph.text(-V_max*0.01, yv, lbl, color=col, fontsize=8, fontweight='bold',
                   ha='right', va='center')
    ecart = pH_arr - (pente_moy * V_arr + b_mid)
    sc = np.where(np.diff(np.sign(ecart)))[0]
    if len(sc) > 0:
        best = sc[np.argmin(np.abs(sc - idx_saut))]
        x0, e0, x1, e1 = V_arr[best], ecart[best], V_arr[best+1], ecart[best+1]
        if abs(e1 - e0) > 1e-10:
            Ve_t = float(x0 - e0*(x1-x0)/(e1-e0))
            pH_t = float(pente_moy * Ve_t + b_mid)
            ax_ph.plot(Ve_t, pH_t, 'o', color='#f1c40f', markersize=13, zorder=9,
                       markeredgecolor='white', markeredgewidth=1.5)
            ax_ph.plot([Ve_t, Ve_t], [0, pH_t], color='#f1c40f', lw=2.0, linestyle=':', alpha=0.9)
            ax_ph.plot([0, Ve_t], [pH_t, pH_t], color='#f1c40f', lw=1.5, linestyle=':', alpha=0.75)
            ax_ph.text(Ve_t, -0.3, "Veq=" + f"{Ve_t:.2f}" + " mL", color='#f1c40f',
                       fontsize=9, fontweight='bold', ha='center', va='top')
            ax_ph.text(-V_max*0.01, pH_t, f"{pH_t:.2f}", color='#f1c40f', fontsize=8,
                       fontweight='bold', ha='right', va='center')
            ax_ph.text(V_max*0.98, 13.8,
                       "Tangentes :  Veq = " + f"{Ve_t:.2f}" + " mL   pH_eq = " + f"{pH_t:.2f}" +
                       "   [derivee : " + f"{Ve_reel:.2f}" + " mL]",
                       color='#f1c40f', fontsize=9, fontweight='bold', ha='right', va='top',
                       bbox=dict(boxstyle='round,pad=0.3', facecolor='#1a1800',
                                 edgecolor='#f1c40f', alpha=0.9))
            if a_faible:
                pH_pKa2 = float(np.interp(Ve_t / 2.0, V_arr, pH_arr))
                ax_ph.text(V_max*0.98, 12.7, "pKa (tang.) = " + f"{pH_pKa2:.2f}",
                           color='#e67e22', fontsize=8.5, ha='right', va='top',
                           bbox=dict(boxstyle='round,pad=0.2', facecolor='#1a0f00',
                                     edgecolor='#e67e22', alpha=0.9))
    ax_ph.legend(fontsize=8, facecolor='#0d0d20', labelcolor='white', edgecolor='#333',
                 loc='upper left')


def construire_derivee(cache, el):
    ax_deriv.cla()
    style(ax_deriv, "|Derivee dpH/dV| — pic = Veq", "V (mL)", "|dpH/dV|")
    V_mid, deriv = cache['V_mid'], cache['deriv']
    ax_deriv.set_xlim(0, cache['V_arr'][-1] * 1.05)
    ax_deriv.set_ylim(0, deriv.max() * 1.15 if deriv.max() > 0 else 1)
    ax_deriv.plot(V_mid, deriv, color='#e74c3c', lw=1.8, alpha=0.30)
    el['d_prog'], = ax_deriv.plot([], [], color='#e74c3c', lw=2.5)
    d_max = float(deriv.max()) if deriv.max() > 0 else 1.0
    for Ve in cache['V_eqs']:
        idx_Ve = int(np.argmin(np.abs(V_mid - Ve)))
        fen = max(int(len(V_mid) * 0.08), 3)
        i0, i1 = max(idx_Ve - fen, 0), min(idx_Ve + fen, len(V_mid)-1)
        d_pic = float(deriv[i0 + int(np.argmax(deriv[i0:i1+1]))])
        ax_deriv.plot([Ve, Ve], [0, d_pic], color='#f1c40f', lw=1.8, linestyle=':', alpha=0.90)
        ax_deriv.text(Ve, -d_max*0.10, "Ve=" + f"{Ve:.1f}" + " mL", color='#f1c40f',
                      fontsize=8, fontweight='bold', ha='center', va='top')


def construire_tableau():
    ax_tab.cla()
    ax_tab.axis('off')
    ax_tab.set_title("Tableau d avancement   +   Ka / Qr", fontsize=8, color='#f1c40f', pad=4)
    ax_tab.set_xlim(0, 10); ax_tab.set_ylim(-1, 10)
    hdrs = ["", "Reactif 1", "(mmol)", "Reactif 2", "(mmol)", "Produit 1", "(mmol)",
            "Produit 2", "(mmol)"]
    cols_h = ['#aaa','#e74c3c','#e74c3c','#e74c3c','#e74c3c','#2ecc71','#2ecc71','#2ecc71','#2ecc71']
    for xp, h, c in zip(XS_TAB, hdrs, cols_h):
        ax_tab.text(xp, 9.3, h, color=c, fontsize=6.5, fontweight='bold', ha='left', va='center')
    ax_tab.add_patch(patches.Rectangle((0, 4.5), 10, 0.6, facecolor='#222', alpha=0.8))

XS_TAB = [0.0, 1.5, 3.2, 4.8, 6.1, 7.0, 8.0, 8.8, 9.8]


def construire_schema(cache):
    ax_schema.cla()
    ax_schema.set_facecolor('#060612')
    ax_schema.axis('off')
    ax_schema.set_xlim(0, 10)
    ax_schema.set_ylim(0, 14)
    sys = cache['sys']
    V_max = cache['V_arr'][-1]
    titrante_l = sys['base_label'] if sys['base'] == 'fort' else sys['acid_label']
    ax_schema.add_patch(patches.Rectangle((3.7, 6.8), 1.3, 6.2, facecolor='#1a2a3a',
                                          edgecolor='#7fb3d3', lw=1.5, alpha=0.85))
    for i in range(11):
        y_g = 6.9 + i * 0.60
        ax_schema.plot([3.7, 3.9], [y_g, y_g], color='#555', lw=0.8)
        ax_schema.text(3.6, y_g, f"{V_max*i/10:.0f}", ha='right', va='center',
                       color='#777', fontsize=6)
    ax_schema.add_patch(patches.Polygon([[3.7, 6.8],[5.0, 6.8],[4.7, 6.1],[4.0, 6.1]],
                        closed=True, facecolor='#1a2a3a', edgecolor='#7fb3d3', lw=1.2))
    ax_schema.add_patch(patches.Circle((4.35, 6.15), 0.18, facecolor='#f39c12', alpha=0.9))
    ax_schema.text(4.35, 13.2, titrante_l, ha='center', va='top', color='#74b9ff',
                   fontsize=9, fontweight='bold')
    ax_schema.add_patch(patches.Polygon([
        [1.8, 5.5],[2.3, 5.5],[1.3, 2.0],[1.0, 1.3],
        [7.0, 1.3],[6.7, 2.0],[5.7, 5.5],[6.2, 5.5],
        [6.2, 5.9],[1.8, 5.9]], closed=True,
        facecolor='#0d2840', edgecolor='#5d9ec7', lw=1.8, alpha=0.65))
    ax_schema.add_patch(patches.Rectangle((5.6, 1.8), 0.35, 3.2, facecolor='#f39c12',
                                          edgecolor='white', lw=1.0, alpha=0.85, zorder=5))
    ax_schema.add_patch(patches.Rectangle((5.65, 1.75), 0.25, 0.4, facecolor='#888',
                                          alpha=0.9, zorder=5))
    ax_schema.text(6.05, 3.50, "electrode\npH", ha='left', va='center', color='#f39c12',
                   fontsize=7.5, fontweight='bold', zorder=6)
    ax_schema.add_patch(patches.FancyBboxPatch((5.4, 5.5), 2.6, 1.0, boxstyle='round,pad=0.1',
                                               facecolor='#1a2a1a', edgecolor='#2ecc71', lw=1.5))


def construire():
    if etat['cache'] is None:
        recalc()
    cache = etat['cache']
    el = {}
    construire_pH(cache, el)
    construire_derivee(cache, el)
    construire_tableau()
    construire_schema(cache)
    for c in (c_tab, c_schema):           # calques à reprendre (axes effacés)
        for liste in c.res.values():
            anim.retirer(*liste)
            liste.clear()
    mobiles = list(el.values())
    anim.remplacer(etat['mobiles'], mobiles)
    etat['el'], etat['mobiles'], etat['dessine'] = el, mobiles, None


c_tab, c_schema = Calque(anim, ax_tab), Calque(anim, ax_schema)


def col_sol(ph):
    ph = max(0, min(14, ph))
    if   ph < 3:  r, g, b = 210, 30, 30
    elif ph < 5:  r, g, b = 230, 110, 20
    elif ph < 6:  r, g, b = 220, 200, 10
    elif ph < 8:  r, g, b = 20, 180, 20
    elif ph < 10: r, g, b = 20, 100, 210
    else:         r, g, b = 110, 20, 200
    return '#{:02x}{:02x}{:02x}'.format(r, g, b)

# ============================================================
# ANIMATION
# ============================================================

def update(dt):
    cache = etat['cache']
    el = etat['el']
    V_arr, pH_arr = cache['V_arr'], cache['pH_arr']
    V_max = V_arr[-1]
    if not etat['pause']:
        etat['V_verse'] = min(etat['V_verse'] + dt * V_max * sl_v.val / DUREE_DOSAGE, V_max)
    V_cur = etat['V_verse']
    if etat['dessine'] == V_cur:
        return
    etat['dessine'] = V_cur
    pH_cur = float(np.interp(V_cur, V_arr, pH_arr))
    sys = cache['sys']
    Ct, Vt, Cb = cache['Ct'], cache['Vt'], cache['Cb']

    # Courbes
    i = np.searchsorted(V_arr, V_cur, side='right')
    el['prog'].set_data(V_arr[:i], pH_arr[:i])
    j = np.searchsorted(cache['V_mid'], V_cur, side='right')
    el['d_prog'].set_data(cache['V_mid'][:j], cache['deriv'][:j])
    el['pt'].set_data([V_cur], [pH_cur])
    el['pt_txt'].set_position((min(V_cur + V_max*0.01, V_max*0.80), min(pH_cur + 0.5, 13.5)))
    el['pt_txt'].set_text("pH=" + f"{pH_cur:.2f}")

    # Tableau d'avancement
    c = c_tab
    c.debut()
    n_t, n_v = Ct * Vt / 1000.0, Cb * V_cur / 1000.0
    x = min(n_v, n_t)
    if sys['base'] == 'fort':
        a_l, b_l = sys['acid_label'], sys['base_label']
        rows = [("Etat init.", a_l, f"{n_t*1000:.2f}", b_l, f"{n_v*1000:.2f}", "A-", "0", "H2O", "0"),
                ("En cours", a_l, f"{max(n_t-n_v, 0)*1000:.2f}", b_l, f"{max(n_v-n_t, 0)*1000:.2f}",
                 "A-", f"{x*1000:.2f}", "H2O", f"{x*1000:.2f}")]
    else:
        a_l, b_l = sys['acid_label'], sys['base_label']
        rows = [("Etat init.", b_l, f"{n_t*1000:.2f}", a_l, f"{n_v*1000:.2f}", "BH+", "0", "H2O", "0"),
                ("En cours", b_l, f"{max(n_t-n_v, 0)*1000:.2f}", a_l, f"{max(n_v-n_t, 0)*1000:.2f}",
                 "BH+", f"{x*1000:.2f}", "H2O", f"{x*1000:.2f}")]
    y = 8.4
    for row in rows:
        col_r = ['#aaa','#e74c3c','white','#e74c3c','white','#2ecc71','white','#2ecc71','white']
        for xp, val, cr in zip(XS_TAB, row, col_r):
            c.texte(xp, y, val, color=cr, fontsize=7, ha='left', va='center')
        y -= 1.1
    x_av = avancement(V_cur, sys, Ct, Vt, Cb)
    Ve = cache['V_eqs'][0] if cache['V_eqs'] else Cb * Vt / Ct
    c.rectangle(0, 4.5, 10*min(x_av, 1.0), 0.6, facecolor='#f1c40f', alpha=0.85)
    c.texte(5, 4.8, "Avancement : " + f"{x_av:.0%}" + "   Veq1 = " + f"{Ve:.1f}" + " mL",
            ha='center', va='center', color='white', fontsize=7.5, fontweight='bold', zorder=5)
    Qr, Ka, pKa = get_Qr_Ka(V_cur, sys, Ct, Vt, Cb)
    pKa_all = sys['pKa_acid'] or sys['pKa_base']
    y_info = 3.2
    if pKa_all:
        c.texte(5, y_info, "   ".join(["pKa" + str(k+1) + " = " + f"{p:.2f}"
                                       for k, p in enumerate(pKa_all)]),
                ha='center', va='center', color='#f39c12', fontsize=8)
        y_info -= 0.9
    if Ka:
        c.texte(5, y_info, "Ka1 = " + f"{Ka:.2e}" + "   (pKa1 = " + f"{-np.log10(Ka):.2f}" + ")",
                ha='center', va='center', color='#e67e22', fontsize=7.5)
        y_info -= 0.9
    if Qr:
        proche = abs(np.log10(max(Qr, 1e-20)) - np.log10(Ka)) < 0.5
        c.texte(5, y_info, "Qr = " + f"{Qr:.2e}" + "  " +
                ("( Qr ~ Ka : demi-equiv )" if proche else ""),
                ha='center', va='center', color='#2ecc71' if proche else '#aaa', fontsize=7.5)
    c.fin()

    # Schéma
    c = c_schema
    c.debut()
    frac = max(1.0 - V_cur / max(V_max, 0.01), 0.0)
    c.rectangle(3.8, 6.9, 1.1, 6.0 * frac, facecolor='#aed6f1', alpha=0.55)
    if V_cur > 0.01 and frac > 0.01:
        yg = 5.9 - ((V_cur * 3.5) % 1.0) * 1.8
        th = np.linspace(0, 2*np.pi, 16)
        c.polygone(np.column_stack([4.35 + 0.065*np.cos(th), yg + 0.11*np.sin(th)]),
                   facecolor='#aed6f1', alpha=0.85)
    c.texte(4.35, 12.7, f"{V_cur:.1f} / {V_max:.0f} mL", ha='center', va='top',
            color='#aaa', fontsize=7.5)
    cs = col_sol(pH_cur)
    c.polygone([[1.3, 2.0],[6.7, 2.0],[6.2, 3.2],[1.8, 3.2]], facecolor=cs, alpha=0.5, zorder=3)
    c.rectangle(1.0, 1.3, 6.0, 0.7, facecolor=cs, alpha=0.5, zorder=3)
    ang = np.radians(V_cur * 18 % 360)
    th = np.linspace(0, 2*np.pi, 24)
    ex, ey = 0.8*np.cos(th), 0.16*np.sin(th)
    c.polygone(np.column_stack([4.0 + ex*np.cos(ang) - ey*np.sin(ang),
                                1.55 + ex*np.sin(ang) + ey*np.cos(ang)]),
               facecolor='#bdc3c7', alpha=0.8, zorder=4)
    c.texte(6.7, 6.0, f"{pH_cur:.2f}", ha='center', va='center', color='#2ecc71',
            fontsize=13, fontweight='bold', family='monospace')
    c.texte(4.0, 0.7, "pH = " + f"{pH_cur:.2f}", ha='center', va='center', color='white',
            fontsize=11, fontweight='bold',
            bbox=dict(boxstyle='round,pad=0.3', facecolor='#0a0a18', edgecolor=cs, lw=2,
                      alpha=0.95))
    titre_l = sys['acid_label'] if sys['base'] == 'fort' else sys['base_label']
    c.texte(4.0, 3.7, titre_l + "  " + f"{Vt:.0f}" + " mL", ha='center', va='center',
            color=cs, fontsize=9, fontweight='bold')
    c.fin()

    pKa_str = "   ".join(["pKa" + str(k+1) + "=" + f"{p:.2f}" for k, p in enumerate(pKa_all)])
    titre_fig.set_text("Dosage pHmetrique  |  " + sys['acid_label'] + " / " + sys['base_label'] +
                       "  |  V=" + f"{V_cur:.1f}" + " mL  pH=" + f"{pH_cur:.2f}" +
                       ("  |  " + pKa_str if pKa_str else ""))


def on_radio(label):
    etat['sys_nom'] = label
    etat['V_verse'] = 0.0
    s = SYSTEMES[label]
    pKa_all = s['pKa_acid'] or s['pKa_base']
    sl_pK1.eventson = False
    sl_pK1.set_val(pKa_all[0] if pKa_all else 4.75)
    sl_pK1.eventson = True
    etat['cache'] = None
    construire()

def on_btn(event):
    etat['pause'] = not etat['pause']
    btn.label.set_text('Play' if etat['pause'] else 'Pause')
    anim.tout_redessiner()

def on_reset(event):
    etat['V_verse'] = 0.0

def on_slider(val):
    etat['V_verse'] = 0.0
    etat['cache'] = None
    construire()

def on_tang(event):
    etat['tangentes'] = not etat['tangentes']
    btn_tang.label.set_text('Tangentes: ON' if etat['tangentes'] else 'Tangentes: OFF')
    btn_tang.label.set_color('#f1c40f' if etat['tangentes'] else '#aaa')
    construire()

radio.on_clicked(on_radio)
btn.on_clicked(on_btn)
btn_rst.on_clicked(on_reset)
btn_tang.on_clicked(on_tang)
for sl in [sl_Ct, sl_Vt, sl_Cb, sl_pK1]:
    sl.on_changed(on_slider)

construire()
anim.ajouter(titre_fig)
# ============================================================
# ÉTAPES DE L'EXPLICATION
# ============================================================

NOMS = list(SYSTEMES)

def regler(sys=1, V=0.0, tangentes=False):
    radio.set_active(sys)
    for sl, v in ((sl_Ct, 0.10), (sl_Vt, 20), (sl_Cb, 0.10)):
        if sl.val != v:
            sl.set_val(v)
    sl_v.set_val(1.0)
    if etat['tangentes'] != tangentes:
        on_tang(None)
    etat['V_verse'] = V
    etat['pause'] = False

def Ve():
    c = etat['cache']
    return c['V_eqs'][0] if c['V_eqs'] else c['Cb'] * c['Vt'] / c['Ct']

def sur_courbe(V):
    c = etat['cache']
    return ax_ph, V, float(np.interp(V, c['V_arr'], c['pH_arr']))

ETAPES = [
    dict(titre="1. Le titrage pH-métrique",
         texte="On veut déterminer la concentration d'une solution d'acide éthanoïque. On verse "
               "progressivement une solution de soude (Na⁺ + HO⁻) de concentration connue, à la burette, "
               "et on mesure le pH après chaque ajout.",
         eq=r"$\mathrm{CH_3COOH + HO^- \;\rightarrow\; CH_3COO^- + H_2O}$",
         action=lambda: regler(), cible=lambda: (ax_schema, 4.35, 9.0), duree=13),
    dict(titre="2. La réaction support du titrage",
         texte="Elle doit être rapide, totale et unique. Le tableau d'avancement montre que l'acide est "
               "consommé au fur et à mesure que la soude est versée.",
         eq=r"$\tau = 1$ : réaction totale",
         cible=lambda: (ax_tab, 5.0, 7.9), duree=13),
    dict(titre="3. L'équivalence",
         texte="À l'équivalence, les réactifs ont été introduits dans les proportions stœchiométriques : "
               "les deux sont entièrement consommés. Le pH varie alors très brusquement : c'est le saut "
               "de pH.",
         eq=r"$n(\mathrm{acide})_{\mathrm{initial}} = n(\mathrm{HO^-})_{\mathrm{versé}}$",
         action=lambda: regler(V=12.0), cible=lambda: sur_courbe(Ve()), duree=16),
    dict(titre="4. Repérer l'équivalence avec la dérivée",
         texte="La dérivée dpH/dV est maximale à l'équivalence : le volume équivalent VE est l'abscisse "
               "du pic.",
         eq=r"$V_E$ : maximum de $\dfrac{d\mathrm{pH}}{dV}$",
         cible=lambda: (ax_deriv, Ve(), float(etat['cache']['deriv'].max()) * 0.9), duree=13),
    dict(titre="5. La méthode des tangentes",
         texte="On trace deux tangentes à la courbe, parallèles, de part et d'autre du saut, puis la "
               "parallèle équidistante : elle coupe la courbe au point d'équivalence E.",
         eq=r"$E\,(V_E\ ;\ \mathrm{pH}_E)$",
         action=lambda: regler(V=40.0, tangentes=True), cible=lambda: sur_courbe(Ve()), duree=14),
    dict(titre="6. La concentration de l'acide",
         texte="À l'équivalence, Ca × Va = Cb × VE. Avec Va = 20 mL, Cb = 0,10 mol/L et VE = 20 mL, "
               "on trouve Ca = 0,10 mol/L.",
         eq=r"$C_a = \dfrac{C_b\,V_E}{V_a}$",
         cible=lambda: sur_courbe(Ve()), duree=13),
    dict(titre="7. La demi-équivalence",
         texte="Pour V = VE / 2, la moitié de l'acide a réagi : [CH₃COOH] = [CH₃COO⁻]. Alors pH = pKa : "
               "on lit le pKa du couple sur la courbe (ici 4,75).",
         eq=r"$V = \dfrac{V_E}{2} \;\Rightarrow\; \mathrm{pH} = \mathrm{p}K_a$",
         cible=lambda: sur_courbe(Ve() / 2), duree=14),
    dict(titre="8. Titrage d'un acide fort",
         texte="Avec l'acide chlorhydrique (acide fort), il n'y a pas de zone « tampon » au début, le saut "
               "est plus grand et le pH à l'équivalence vaut 7 (solution neutre).",
         eq=r"$\mathrm{pH}_E = 7$",
         action=lambda: regler(sys=0, V=12.0), cible=lambda: sur_courbe(Ve()), duree=15),
]

guide = Guide(anim, ETAPES)
guide.lancer(update)

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. AcOH / NaOH : lisez le pKa à la demi-équivalence (V = Ve/2) : pH = pKa.
#    Le Qr affiché est-il égal à Ka à cet instant ?
# 2. Comparez HCl / NaOH et AcOH / NaOH : pH à l'équivalence ? saut de pH ?
# 3. Activez la méthode des tangentes : le Veq trouvé est-il proche de celui
#    donné par le pic de la dérivée ?
# 4. Diminuez les concentrations : le saut de pH est-il moins net ?
# 5. Vérification à la main : C titre = 0,10 mol/L ; V titre = 20 mL ;
#    C titrant = 0,10 mol/L  ->  Ve = 0,10 x 20 / 0,10 = 20 mL
