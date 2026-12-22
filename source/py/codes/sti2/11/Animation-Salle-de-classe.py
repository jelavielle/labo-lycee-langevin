# ============================================================
# PERTES THERMIQUES D UNE SALLE DE CLASSE
# Programme STI2D / Terminale
#
# Physique :
#   Flux thermique : Phi = lambda/e * S * DeltaT  (W)
#   Resistance thermique : R = e/lambda  (m2.K/W)
#   Phi = DeltaT / R * S
#
# Materiaux : conductivite thermique lambda (W/m.K)
# Loi de Fourier : Phi = lambda * S * (T_int - T_ext) / e
#
# Niveau : Terminale STI2D, BTS
# ============================================================

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import matplotlib.gridspec as gridspec
from matplotlib.widgets import Slider, Button, RadioButtons
from matplotlib.animation import FuncAnimation
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import matplotlib.colors as mcolors
import matplotlib.cm as cm

# ============================================================
# MATERIAUX (lambda en W/m.K)
# ============================================================

MATERIAUX = {
    'Brique'          : 0.72,
    'Beton'           : 1.75,
    'Pierre'          : 1.70,
    'Bois'            : 0.15,
    'Laine de verre'  : 0.039,
    'Polystyrene'     : 0.035,
    'Parpaing creux'  : 0.23,
    'Platre'          : 0.35,
    'Verre simple'    : 1.00,
    'Double vitrage'  : 0.25,
    'Porte bois'      : 0.15,
    'Porte metal'     : 50.0,
}

INIT_MUR     = 'Brique'
INIT_PLAFOND = 'Beton'
INIT_PORTE   = 'Porte bois'
INIT_VITRAGE = 'Verre simple'

# ============================================================
# CALCUL DES FLUX THERMIQUES
# ============================================================

def calc_flux(params):
    """
    Calcule les flux thermiques de chaque paroi.
    Phi_i = (lambda_i / e_i) * S_i * DeltaT
    """
    L, l, h     = params['L'], params['l'], params['h']
    T_int       = params['T_int']
    T_ext       = params['T_ext']
    DeltaT      = T_int - T_ext

    e_mur      = params['e_mur']
    e_plafond  = params['e_plafond']
    e_porte    = params['e_porte']
    e_vitrage  = params['e_vitrage']
    e_sol      = params['e_sol']

    lbd_mur    = MATERIAUX[params['mat_mur']]
    lbd_plaf   = MATERIAUX[params['mat_plafond']]
    lbd_porte  = MATERIAUX[params['mat_porte']]
    lbd_vitr   = MATERIAUX[params['mat_vitrage']]

    N_fenetres = params['N_fenetres']
    S_fenetre  = params['S_fenetre']
    N_portes   = params['N_portes']
    S_porte    = params['S_porte']

    # Surfaces brutes
    S_plafond  = L * l
    S_sol      = L * l
    S_mur_lg   = 2 * L * h    # deux murs longueur
    S_mur_lt   = 2 * l * h    # deux murs largeur
    S_mur_tot  = S_mur_lg + S_mur_lt

    S_fenetres_tot = N_fenetres * S_fenetre
    S_portes_tot   = N_portes   * S_porte

    # Surfaces nettes murs (on soustrait fenetres et portes du mur largeur)
    S_mur_net  = S_mur_tot - S_fenetres_tot - S_portes_tot
    S_mur_net  = max(S_mur_net, 0)

    # Resistances thermiques surfaciques (m2.K/W)
    R_mur    = e_mur    / lbd_mur
    R_plaf   = e_plafond/ lbd_plaf
    R_porte  = e_porte  / lbd_porte
    R_vitr   = e_vitrage/ lbd_vitr
    R_sol    = e_sol    / 0.72   # sol = dalle beton par defaut

    # Flux (W) : Phi = S * DeltaT / R
    def phi(S, R):
        if R < 1e-9 or S <= 0: return 0.0
        return S * DeltaT / R

    flux = {
        'Murs'     : phi(S_mur_net,      R_mur),
        'Plafond'  : phi(S_plafond,      R_plaf),
        'Sol'      : phi(S_sol,          R_sol),
        'Fenetres' : phi(S_fenetres_tot, R_vitr),
        'Portes'   : phi(S_portes_tot,   R_porte),
    }

    # Apports internes : occupants (metabolisme ~ 80W/personne)
    Q_occupants = params['N_eleves'] * 80.0   # W

    # Bilan global
    flux_total = sum(flux.values())
    bilan      = flux_total - Q_occupants   # puissance a fournir

    # Infos supplementaires
    infos = {
        'S_mur_net'   : S_mur_net,
        'S_fenetres'  : S_fenetres_tot,
        'S_portes'    : S_portes_tot,
        'S_plafond'   : S_plafond,
        'S_sol'       : S_sol,
        'R_mur'       : R_mur,
        'R_plaf'      : R_plaf,
        'R_porte'     : R_porte,
        'R_vitr'      : R_vitr,
        'Q_occupants' : Q_occupants,
        'flux_total'  : flux_total,
        'bilan'       : bilan,
        'DeltaT'      : DeltaT,
    }
    return flux, infos


# ============================================================
# PARAMETRES PAR DEFAUT
# ============================================================

params = {
    'L': 9.0, 'l': 6.0, 'h': 2.8,
    'T_int': 20.0, 'T_ext': 0.0,
    'e_mur': 0.20, 'e_plafond': 0.20,
    'e_porte': 0.04, 'e_vitrage': 0.006, 'e_sol': 0.15,
    'mat_mur': INIT_MUR, 'mat_plafond': INIT_PLAFOND,
    'mat_porte': INIT_PORTE, 'mat_vitrage': INIT_VITRAGE,
    'N_fenetres': 4, 'S_fenetre': 1.5,
    'N_portes': 1, 'S_porte': 2.0,
    'N_eleves': 28,
}

COULEURS = {
    'Murs'     : '#e67e22',
    'Plafond'  : '#e74c3c',
    'Sol'      : '#95a5a6',
    'Fenetres' : '#3498db',
    'Portes'   : '#8e44ad',
    'Occupants': '#2ecc71',
}

# ============================================================
# FIGURE PRINCIPALE
# ============================================================

fig = plt.figure(figsize=(18, 10))
fig.patch.set_facecolor('#0a0a18')
titre_fig = fig.suptitle("Pertes Thermiques — Salle de classe  STI2D",
                          fontsize=13, fontweight='bold', color='white')

gs = gridspec.GridSpec(2, 3, figure=fig,
                       left=0.03, right=0.99,
                       top=0.92, bottom=0.28,
                       wspace=0.30, hspace=0.40)

ax_3d    = fig.add_subplot(gs[0:2, 0], projection='3d')  # vue 3D
ax_barre = fig.add_subplot(gs[0, 1])    # graphe barres flux
ax_camem = fig.add_subplot(gs[0, 2])    # camembert repartition
ax_bilan = fig.add_subplot(gs[1, 1])    # bilan thermique
ax_info  = fig.add_subplot(gs[1, 2])    # infos / formules

for ax in [ax_barre, ax_camem, ax_bilan, ax_info]:
    ax.set_facecolor('#080818')

# ============================================================
# SLIDERS
# ============================================================

def make_slider(ax_pos, label, vmin, vmax, vinit, step, col):
    ax_s = fig.add_axes(ax_pos)
    ax_s.set_facecolor('#0d0d20')
    sl = Slider(ax_s, label, vmin, vmax, valinit=vinit, valstep=step, color=col)
    sl.label.set_color('white')
    sl.valtext.set_color('white')
    sl.label.set_fontsize(7.5)
    sl.valtext.set_fontsize(7.5)
    # Label a gauche, compact
    sl.label.set_position((-0.02, 0.5))
    sl.label.set_ha('right')
    # Valeur a droite, hors de la barre
    sl.valtext.set_position((1.02, 0.5))
    sl.valtext.set_ha('left')
    return sl

# Ligne 1 : dimensions
# Sliders : label a gauche, barre petite, valeur a droite
# 4 colonnes sur 0.03->0.36, barre tres courte pour laisser place aux labels
#   structure par colonne : [label_x, barre_x, barre_w]
# On utilise un layout fixe avec des axes etroits

BH = 0.018  # hauteur barre
BW = 0.045  # largeur barre (reduite)
# Colonnes : chaque colonne = label(implicite dans slider) + barre
# x de debut de barre par colonne
XB = [0.055, 0.145, 0.235, 0.325]
Y1, Y2, Y3 = 0.195, 0.155, 0.115

sl_L  = make_slider([XB[0], Y1, BW, BH], 'L(m)',  4,   20,  9.0, 0.5, '#3498db')
sl_l  = make_slider([XB[1], Y1, BW, BH], 'l(m)',  3,   12,  6.0, 0.5, '#3498db')
sl_h  = make_slider([XB[2], Y1, BW, BH], 'h(m)',  2,    4,  2.8, 0.1, '#74b9ff')
sl_Ne = make_slider([XB[3], Y1, BW, BH], 'Elev.', 0,   40, 28,   1,  '#2ecc71')

sl_Ti = make_slider([XB[0], Y2, BW, BH], 'Ti(C)', 15,  30, 20.0, 0.5,'#e74c3c')
sl_Te = make_slider([XB[1], Y2, BW, BH], 'Te(C)',-20,  20,  0.0, 1.0,'#74b9ff')
sl_em = make_slider([XB[2], Y2, BW, BH], 'e.mur', 0.05,0.50,0.20,0.01,'#e67e22')
sl_ep = make_slider([XB[3], Y2, BW, BH], 'e.plaf',0.05,0.50,0.20,0.01,'#e74c3c')

sl_ev = make_slider([XB[0], Y3, BW, BH], 'e.vit', 0.004,0.02,0.006,0.001,'#3498db')
sl_Nf = make_slider([XB[1], Y3, BW, BH], 'N.fen', 0,  10,  4,   1, '#3498db')
sl_Sf = make_slider([XB[2], Y3, BW, BH], 'S.fen', 0.5, 4,  1.5, 0.1,'#74b9ff')
sl_Np = make_slider([XB[3], Y3, BW, BH], 'N.por', 1,   4,  1,   1, '#8e44ad')

# Radio boutons materiaux
def make_radio(ax_pos, title, options, init):
    ax_r = fig.add_axes(ax_pos)
    ax_r.set_facecolor('#0d0d20')
    ax_r.set_title(title, fontsize=7.5, color='white', pad=2)
    rb = RadioButtons(ax_r, options, active=options.index(init), activecolor='#f1c40f')
    for lbl in rb.labels:
        lbl.set_fontsize(7.0); lbl.set_color('white')
    return rb

mat_mur_opts  = ['Brique','Beton','Laine de verre','Polystyrene','Parpaing creux']
mat_plaf_opts = ['Beton','Bois','Laine de verre','Polystyrene']
mat_vitr_opts = ['Verre simple','Double vitrage']
mat_port_opts = ['Porte bois','Porte metal']

rb_mur  = make_radio([0.37, 0.01, 0.10, 0.20], 'Materiau mur',     mat_mur_opts,  INIT_MUR)
rb_plaf = make_radio([0.48, 0.01, 0.10, 0.20], 'Materiau plafond', mat_plaf_opts, INIT_PLAFOND)
rb_vitr = make_radio([0.59, 0.01, 0.08, 0.20], 'Vitrage',          mat_vitr_opts, INIT_VITRAGE)
rb_port = make_radio([0.68, 0.01, 0.08, 0.20], 'Porte',            mat_port_opts, INIT_PORTE)

# Bouton recalc
ax_btn = fig.add_axes([0.80, 0.10, 0.08, 0.06])
btn = Button(ax_btn, 'Recalculer', color='#1a3a1a', hovercolor='#2a5a2a')
btn.label.set_color('#2ecc71'); btn.label.set_fontsize(9)

etat = {'params': dict(params)}


def lire_params():
    etat['params'].update({
        'L': sl_L.val, 'l': sl_l.val, 'h': sl_h.val,
        'T_int': sl_Ti.val, 'T_ext': sl_Te.val,
        'N_eleves': int(sl_Ne.val),
        'e_mur': sl_em.val, 'e_plafond': sl_ep.val,
        'e_vitrage': sl_ev.val,
        'N_fenetres': int(sl_Nf.val), 'S_fenetre': sl_Sf.val,
        'N_portes': int(sl_Np.val),
        'mat_mur': rb_mur.value_selected,
        'mat_plafond': rb_plaf.value_selected,
        'mat_vitrage': rb_vitr.value_selected,
        'mat_porte': rb_port.value_selected,
    })


# ============================================================
# VUE 3D DE LA SALLE
# ============================================================

def dessiner_3d(flux, infos, p):
    ax = ax_3d
    ax.cla()
    ax.set_facecolor('#060612')
    ax.xaxis.pane.fill = False
    ax.yaxis.pane.fill = False
    ax.zaxis.pane.fill = False
    ax.xaxis.pane.set_edgecolor('#333')
    ax.yaxis.pane.set_edgecolor('#333')
    ax.zaxis.pane.set_edgecolor('#333')
    ax.tick_params(colors='#aaa', labelsize=7)
    ax.xaxis.label.set_color('#aaa'); ax.yaxis.label.set_color('#aaa')
    ax.zaxis.label.set_color('#aaa')

    L = p['L']; l = p['l']; h = p['h']
    flux_max = max(flux.values(), default=1.0)

    # Normalisation couleur selon intensite de flux
    norm_c = mcolors.Normalize(vmin=0, vmax=flux_max)
    cmap   = cm.get_cmap('YlOrRd')

    def col_face(phi):
        return cmap(norm_c(phi))

    # Sommets
    v = np.array([
        [0,0,0],[L,0,0],[L,l,0],[0,l,0],  # bas
        [0,0,h],[L,0,h],[L,l,h],[0,l,h],  # haut
    ])

    def face_poly(pts, phi, alpha=0.70):
        fc = col_face(phi)
        poly = Poly3DCollection([pts], facecolors=[fc],
                                edgecolors='#555', linewidths=0.8, alpha=alpha)
        ax.add_collection3d(poly)

    # Sol
    face_poly([v[0],v[1],v[2],v[3]], flux['Sol'], alpha=0.55)
    # Plafond
    face_poly([v[4],v[5],v[6],v[7]], flux['Plafond'], alpha=0.70)
    # Mur y=0 (facade fenetres/portes)
    face_poly([v[0],v[1],v[5],v[4]], flux['Murs'], alpha=0.70)
    # Mur x=L
    face_poly([v[1],v[2],v[6],v[5]], flux['Murs'], alpha=0.70)
    # Mur y=l
    face_poly([v[2],v[3],v[7],v[6]], flux['Murs'], alpha=0.70)
    # Mur x=0
    face_poly([v[3],v[0],v[4],v[7]], flux['Murs'], alpha=0.70)

    # Fenetres (mur y=0, en haut)
    Nf = p['N_fenetres']; Sf = p['S_fenetre']
    wf = min(np.sqrt(Sf), L/(Nf+1)*0.85) if Nf > 0 else 0
    hf = Sf / wf if wf > 0.01 else 0
    for k in range(Nf):
        xf0 = L*(k+1)/(Nf+1) - wf/2
        zf0 = h - hf - 0.20
        vf  = np.array([
            [xf0, -0.01, max(zf0,0)],
            [xf0+wf,-0.01,max(zf0,0)],
            [xf0+wf,-0.01,min(zf0+hf,h)],
            [xf0,-0.01, min(zf0+hf,h)],
        ])
        face_poly(vf, flux['Fenetres'], alpha=0.60)

    # Portes (mur x=0, en bas)
    Np = p['N_portes']; Sp = p['S_porte']
    wp = min(1.0, l/(Np+1)*0.80) if Np > 0 else 0
    hp = Sp / wp if wp > 0.01 else 0
    for k in range(Np):
        yp0 = l*(k+1)/(Np+1) - wp/2
        vp  = np.array([
            [-0.01, yp0,   0],
            [-0.01, yp0+wp,0],
            [-0.01, yp0+wp,min(hp,h)],
            [-0.01, yp0,   min(hp,h)],
        ])
        face_poly(vp, flux['Portes'], alpha=0.80)

    # Eleves (points)
    Ne = p['N_eleves']
    if Ne > 0:
        cols_e = max(int(np.ceil(np.sqrt(Ne * L / l))), 1)
        rows_e = int(np.ceil(Ne / cols_e))
        for k in range(Ne):
            xi = L * 0.15 + (L*0.70) * (k % cols_e) / max(cols_e-1, 1)
            yi = l * 0.20 + (l*0.60) * (k // cols_e) / max(rows_e-1, 1)
            ax.scatter(xi, yi, 0.85, c='#ff6b6b', s=60, marker='o',
                       edgecolors='white', linewidths=0.5, zorder=5)

    # Fleches de flux sur chaque face (longueur proportionnelle au flux)
    phi_max = max(flux.values(), default=1.0)
    scale_f = 0.8 / phi_max if phi_max > 0 else 1.0
    # Sol -> bas
    if flux['Sol'] > 0:
        ax.quiver(L/2, l/2, 0, 0, 0, -flux['Sol']*scale_f*0.5,
                  color='#95a5a6', lw=1.5, alpha=0.7)
    # Plafond -> haut
    if flux['Plafond'] > 0:
        ax.quiver(L/2, l/2, h, 0, 0, flux['Plafond']*scale_f*0.5,
                  color='#e74c3c', lw=1.5, alpha=0.7)

    ax.set_xlim(0, L); ax.set_ylim(0, l); ax.set_zlim(0, h)
    ax.set_xlabel("L (m)", fontsize=8)
    ax.set_ylabel("l (m)", fontsize=8)
    ax.set_zlabel("h (m)", fontsize=8)
    ax.set_title("Vue 3D de la salle\n" +
                 f"{L:.1f}m x {l:.1f}m x {h:.1f}m",
                 fontsize=8.5, color='white', pad=3)
    ax.view_init(elev=22, azim=-50)

    # Colorbar
    sm = cm.ScalarMappable(cmap=cmap, norm=norm_c)
    sm.set_array([])
    try:
        ax._cb.remove()
    except:
        pass
    cb = fig.colorbar(sm, ax=ax, shrink=0.45, aspect=15, pad=0.05)
    cb.set_label("Flux (W)", fontsize=7.5, color='white')
    cb.ax.yaxis.set_tick_params(color='white', labelsize=7)
    plt.setp(cb.ax.yaxis.get_ticklabels(), color='white')


# ============================================================
# GRAPHE BARRES
# ============================================================

def dessiner_barres(flux, infos):
    ax = ax_barre
    ax.cla(); ax.set_facecolor('#080818')
    ax.tick_params(colors='#aaa', labelsize=8)
    ax.grid(True, alpha=0.15, color='#333', axis='y')
    for sp in ax.spines.values(): sp.set_edgecolor('#333')
    ax.set_title("Flux thermiques par paroi (W)", fontsize=8.5,
                  color='white', pad=4)
    ax.set_ylabel("Phi (W)", fontsize=8, color='#aaa')

    noms   = list(flux.keys())
    valeurs= list(flux.values())
    cols   = [COULEURS[n] for n in noms]

    bars = ax.bar(noms, valeurs, color=cols, alpha=0.85,
                  edgecolor='white', linewidth=0.8)
    for bar, val in zip(bars, valeurs):
        ax.text(bar.get_x()+bar.get_width()/2, bar.get_height()+20,
                f"{val:.0f} W",
                ha='center', va='bottom', color='white',
                fontsize=8, fontweight='bold')

    # Apports occupants
    ax.axhline(y=infos['Q_occupants'], color='#2ecc71', lw=2.0,
               linestyle='--', alpha=0.85, label='Apports occupants')
    ax.text(len(noms)-0.5, infos['Q_occupants']+30,
            f"Occupants: {infos['Q_occupants']:.0f} W",
            color='#2ecc71', fontsize=7.5)
    ax.set_ylim(0, max(valeurs+[infos['Q_occupants']])*1.20)
    ax.set_xticklabels(noms, rotation=15, ha='right', fontsize=8)


# ============================================================
# CAMEMBERT
# ============================================================

def dessiner_camembert(flux):
    ax = ax_camem
    ax.cla(); ax.set_facecolor('#080818')
    ax.set_title("Repartition des pertes (%)", fontsize=8.5,
                  color='white', pad=4)

    noms    = [k for k,v in flux.items() if v > 0]
    valeurs = [v for v in flux.values() if v > 0]
    cols    = [COULEURS[n] for n in noms]

    if not valeurs:
        ax.text(0.5, 0.5, "DeltaT = 0", ha='center', color='#aaa')
        return

    wedges, texts, autotexts = ax.pie(
        valeurs, labels=noms, colors=cols,
        autopct='%1.1f%%', startangle=140,
        pctdistance=0.78,
        wedgeprops=dict(edgecolor='#111', linewidth=1.2))
    for t in texts:
        t.set_color('white'); t.set_fontsize(8)
    for at in autotexts:
        at.set_color('white'); at.set_fontsize(7.5); at.set_fontweight('bold')


# ============================================================
# BILAN THERMIQUE
# ============================================================

def dessiner_bilan(flux, infos):
    ax = ax_bilan
    ax.cla(); ax.set_facecolor('#080818'); ax.axis('off')
    ax.set_xlim(0,10); ax.set_ylim(0,10)
    ax.set_title("Bilan thermique", fontsize=8.5, color='white', pad=4)

    phi_tot = infos['flux_total']
    Q_occ   = infos['Q_occupants']
    bilan   = phi_tot - Q_occ
    DeltaT  = infos['DeltaT']

    # Barre flux total
    ax.add_patch(mpatches.Rectangle((0.3,7.5),9.4,0.80,
        facecolor='#333',alpha=0.8))
    if phi_tot > 0:
        frac = min(phi_tot / max(phi_tot, 1), 1.0)
        ax.add_patch(mpatches.Rectangle((0.3,7.5),9.4*frac,0.80,
            facecolor='#e74c3c',alpha=0.85))
    ax.text(5,7.90,"Pertes totales : " + f"{phi_tot:.0f} W",
            ha='center',va='center',color='white',fontsize=9,fontweight='bold')

    # Barre apports
    ax.add_patch(mpatches.Rectangle((0.3,6.3),9.4,0.80,
        facecolor='#333',alpha=0.8))
    frac_occ = min(Q_occ/max(phi_tot,1),1.0)
    ax.add_patch(mpatches.Rectangle((0.3,6.3),9.4*frac_occ,0.80,
        facecolor='#2ecc71',alpha=0.85))
    ax.text(5,6.70,"Apports occupants : " + f"{Q_occ:.0f} W",
            ha='center',va='center',color='white',fontsize=9,fontweight='bold')

    # Bilan net
    col_bilan = '#e74c3c' if bilan > 0 else '#2ecc71'
    msg = ("Deficit : " + f"{bilan:.0f} W  => CHAUFFAGE necessaire"
           if bilan > 0 else
           "Surplus : " + f"{-bilan:.0f} W  => sans chauffage")
    ax.add_patch(mpatches.FancyBboxPatch(
        (0.2,4.8),9.6,1.0,boxstyle='round,pad=0.1',
        facecolor='#0d0d20',edgecolor=col_bilan,lw=2.0))
    ax.text(5,5.30,msg,ha='center',va='center',
            color=col_bilan,fontsize=9,fontweight='bold')

    # Tableau des resistances
    lignes = [
        ("Paroi",       "R (m2.K/W)", "Phi (W)", "S (m2)"),
        ("Murs",        f"{infos['R_mur']:.3f}",
                        f"{flux_courant.get('Murs',0):.0f}",
                        f"{infos['S_mur_net']:.1f}"),
        ("Plafond",     f"{infos['R_plaf']:.3f}",
                        f"{flux_courant.get('Plafond',0):.0f}",
                        f"{infos['S_plafond']:.1f}"),
        ("Fenetres",    f"{infos['R_vitr']:.3f}",
                        f"{flux_courant.get('Fenetres',0):.0f}",
                        f"{infos['S_fenetres']:.1f}"),
        ("Portes",      f"{infos['R_porte']:.3f}",
                        f"{flux_courant.get('Portes',0):.0f}",
                        f"{infos['S_portes']:.1f}"),
        ("Sol",         "0.208",
                        f"{flux_courant.get('Sol',0):.0f}",
                        f"{infos['S_sol']:.1f}"),
    ]
    xs   = [0.3, 3.5, 6.5, 8.5]
    cols_t = ['#aaa','#74b9ff','#f1c40f','#aaa']
    y = 4.2; pas = 0.62
    for k, ligne in enumerate(lignes):
        fw = 'bold' if k==0 else 'normal'
        for xp, val, c in zip(xs, ligne, cols_t):
            ax.text(xp, y, val, color=c if k>0 else 'white',
                    fontsize=7.5 if k>0 else 8,
                    fontweight=fw, va='center', ha='left')
        y -= pas

    ax.text(5, 0.45,
            "DeltaT = T_int - T_ext = " + f"{DeltaT:.1f}" + " K",
            ha='center', color='#f1c40f', fontsize=9, fontweight='bold',
            bbox=dict(boxstyle='round,pad=0.2',facecolor='#1a1800',
                      edgecolor='#f1c40f',alpha=0.9))


# ============================================================
# PANNEAU FORMULES
# ============================================================

def dessiner_info(infos):
    ax = ax_info
    ax.cla(); ax.set_facecolor('#080818'); ax.axis('off')
    ax.set_xlim(0,10); ax.set_ylim(0,10)
    ax.set_title("Loi de Fourier — Formules", fontsize=8.5,
                  color='white', pad=4)

    formules = [
        ("Flux thermique :", '#f1c40f',  9.5),
        ("Phi = lambda/e * S * DeltaT", '#74b9ff', 8.9),
        ("R = e / lambda  (m2.K/W)", '#e67e22', 8.2),
        ("Phi = S * DeltaT / R  (W)", '#2ecc71', 7.5),
    ]
    for txt, col, y in formules:
        ax.text(5, y, txt, ha='center', va='center',
                color=col, fontsize=9,
                fontweight='bold' if ':' in txt else 'normal',
                bbox=dict(boxstyle='round,pad=0.2',
                          facecolor='#0d0d25' if ':' not in txt else 'none',
                          edgecolor=col if ':' not in txt else 'none',
                          alpha=0.85) if ':' not in txt else None)

    # Variables
    vars_txt = [
        ("lambda", "conductivite thermique (W/m.K)"),
        ("e",      "epaisseur de paroi (m)"),
        ("S",      "surface de la paroi (m2)"),
        ("DeltaT", "ecart de temperature (K)"),
        ("R",      "resistance thermique (m2.K/W)"),
    ]
    y = 6.8; pas = 0.62
    for var, desc in vars_txt:
        ax.text(0.3, y, var, color='#f1c40f', fontsize=8.5,
                fontweight='bold', va='center')
        ax.text(2.0, y, ": " + desc, color='#aaa', fontsize=8, va='center')
        y -= pas

    # Conductivites des materiaux selectionnes
    ax.text(5, 3.0, "Materiaux selectionnes :",
            ha='center', color='white', fontsize=8.5, fontweight='bold')
    p = etat['params']
    mats = [
        ("Mur",     p['mat_mur'],     MATERIAUX[p['mat_mur']]),
        ("Plafond", p['mat_plafond'], MATERIAUX[p['mat_plafond']]),
        ("Vitrage", p['mat_vitrage'], MATERIAUX[p['mat_vitrage']]),
        ("Porte",   p['mat_porte'],   MATERIAUX[p['mat_porte']]),
    ]
    y = 2.4; pas = 0.60
    for label, mat, lbd in mats:
        ax.text(0.3, y, label + " : " + mat,
                color='#aaa', fontsize=8, va='center')
        ax.text(9.7, y, "lambda=" + f"{lbd:.3f}" + " W/m.K",
                color='#f39c12', fontsize=8, va='center', ha='right')
        y -= pas


# ============================================================
# MISE A JOUR GLOBALE
# ============================================================

flux_courant = {}

def mettre_a_jour(event=None):
    lire_params()
    p = etat['params']
    flux, infos = calc_flux(p)
    global flux_courant
    flux_courant = flux

    dessiner_3d(flux, infos, p)
    dessiner_barres(flux, infos)
    dessiner_camembert(flux)
    dessiner_bilan(flux, infos)
    dessiner_info(infos)

    phi_tot = infos['flux_total']
    DeltaT  = infos['DeltaT']
    titre_fig.set_text(
        "Pertes Thermiques — Salle de classe  STI2D  |  " +
        f"{p['L']:.1f}x{p['l']:.1f}x{p['h']:.1f} m  |  " +
        f"DeltaT={DeltaT:.0f} K  |  " +
        f"Phi_total={phi_tot:.0f} W"
    )
    fig.canvas.draw_idle()


# Callbacks
btn.on_clicked(mettre_a_jour)
for sl in [sl_L, sl_l, sl_h, sl_Ti, sl_Te, sl_Ne,
           sl_em, sl_ep, sl_ev, sl_Nf, sl_Sf, sl_Np]:
    sl.on_changed(mettre_a_jour)
for rb in [rb_mur, rb_plaf, rb_vitr, rb_port]:
    rb.on_clicked(mettre_a_jour)

# Premier affichage
mettre_a_jour()
plt.show()