# Créé par lavie, le JJ/MM/AAAA en Python 3.7
# ============================================================
# SQUELETTE D'ANALYSE DE DONNÉES — MODÈLE À ADAPTER
# Exemple support : loi d'Ohm  U = R·I  (régression linéaire, pente = R)
# Import Logger Pro (locale FR) + barres d'erreur + incertitude sur la pente
#   + comparaison à une valeur de référence (écart normalisé).
# Style : clair et imprimable (compte rendu de TP).
# Niveau : Première, Terminale
# Environnement : EduPython / Python 3 + numpy + matplotlib (scipy optionnel)
# ============================================================

import sys
import math
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt

# ---- Finition (rendu propre imprimable) --------------------
mpl.rcParams.update({
    'figure.dpi'          : 110,
    'savefig.dpi'         : 200,
    'font.family'         : 'DejaVu Sans',
    'font.size'           : 11,
    'axes.titleweight'    : 'bold',
    'axes.spines.top'     : False,
    'axes.spines.right'   : False,
    'lines.solid_capstyle': 'round',
})
ACCENT, MESURE, ERREUR = '#7000e0', '#2c3e50', '#e5288f'

# ============================================================
# IMPORT LOGGER PRO (numpy seul, décimales à la virgule)
# ============================================================

def lire_loggerpro_np(chemin):
    lignes = [l.strip() for l in open(chemin, encoding='utf-8', errors='replace')
              if l.strip()]
    sep = '\t' if '\t' in lignes[0] else (';' if ';' in lignes[0] else ',')
    entete = lignes[0].split(sep)
    data = []
    for l in lignes[1:]:
        vals = []
        for x in l.split(sep):
            x = x.replace(',', '.').strip()
            vals.append(float(x) if x else np.nan)
        data.append(vals)
    return entete, np.array(data, dtype=float)

# ============================================================
# DONNÉES
# ============================================================
# python squelette_analyse.py mesures.csv   -> lit le fichier
# sinon : jeu de démonstration (résistance ~ 100 Ω).

if len(sys.argv) > 1:
    entete, data = lire_loggerpro_np(sys.argv[1])
    I = data[:, 0]      # 1re colonne : intensité (A)  -- à adapter
    U = data[:, 1]      # 2e colonne  : tension (V)
else:
    I = np.array([0.010, 0.020, 0.031, 0.040, 0.052, 0.060, 0.071, 0.080])   # A
    U = np.array([1.05, 1.98, 3.10, 3.95, 5.20, 6.05, 7.10, 7.95])           # V

u_I = np.full_like(I, 0.001)    # incertitude-type ammètre
u_U = np.full_like(U, 0.05)     # incertitude-type voltmètre

# ============================================================
# RÉGRESSION LINÉAIRE  U = pente·I + ordo   (pente = R)
# ============================================================

coeffs, cov = np.polyfit(I, U, 1, cov=True)
pente, ordo = coeffs
u_pente = math.sqrt(cov[0, 0])
u_ordo  = math.sqrt(cov[1, 1])

residus = U - (pente*I + ordo)
R2 = 1 - np.sum(residus**2) / np.sum((U - U.mean())**2)

k = 2
U_pente = k * u_pente

# ============================================================
# ÉCRITURE DU RÉSULTAT
# ============================================================

def arrondir_resultat(x, u):
    if u <= 0 or not math.isfinite(u):
        return x, u
    rang = math.floor(math.log10(abs(u)))
    return round(x, -rang), round(u, -rang)

R_val, R_u = arrondir_resultat(pente, U_pente)

print("=" * 50)
print("RÉGRESSION LINÉAIRE  U = R·I")
print(f"  pente R   = {pente:.4g} Ω")
print(f"  u(R)      = {u_pente:.2g} Ω   |  U(R) = k·u = {U_pente:.2g} Ω (k=2)")
print(f"  R²        = {R2:.5f}")
print(f"  Résultat  : R = ({R_val} ± {R_u}) Ω  (k = 2)")

R_ref, u_ref = 100.0, 0.05 * 100.0 / math.sqrt(3)
E_N = abs(pente - R_ref) / math.sqrt(u_pente**2 + u_ref**2)
print(f"  Écart normalisé E_N = {E_N:.2f}  -> "
      + ("compatible" if E_N <= 2 else "NON compatible") + " avec 100 Ω")
print("=" * 50)

# ============================================================
# TRACÉ (clair, imprimable pour compte rendu)
# ============================================================

fig, ax = plt.subplots(figsize=(9, 6))
fig.patch.set_facecolor('white')

I_fit = np.linspace(I.min(), I.max(), 100)
ax.plot(I_fit, pente*I_fit + ordo, '-', color=ACCENT, lw=2, zorder=2,
        label=f"Modèle : U = {pente:.1f}·I + {ordo:.2f}\nR² = {R2:.4f}")
ax.errorbar(I, U, xerr=u_I, yerr=u_U, fmt='o', color=MESURE,
            ecolor=ERREUR, elinewidth=1.2, capsize=3, ms=5, zorder=3,
            label="Mesures")

ax.set_xlabel("Intensité I (A)")
ax.set_ylabel("Tension U (V)")
ax.set_title("Loi d'Ohm — régression linéaire")
ax.grid(True, alpha=0.25, lw=0.8)
ax.legend(frameon=False)
fig.tight_layout()
plt.show()

# ============================================================
# PISTES D'EXPLORATION
# ============================================================
# 1. La droite passe-t-elle par l'origine ? Que vaut l'ordonnée à l'origine ?
# 2. Changez les incertitudes u_U, u_I : comment évolue U(R) ?
# 3. E_N ≤ 2 : le résistor est-il conforme à sa valeur marquée ?
# 4. Adaptez à un ajustement non linéaire (scipy.optimize.curve_fit dans un
#    try/except ImportError ; repli en linéarisant si scipy est absent).
