# Incertitudes (programme de physique-chimie français)

Conventions du lycée/prépa. `u(X)` = incertitude-type ; `U(X)` = incertitude élargie.

## 1. Incertitude de type A (répétabilité)

Pour n mesures indépendantes d'une même grandeur, de moyenne x̄ et d'écart-type
expérimental s (échantillon, diviseur n−1) :

    u_A(x) = s / √n           (incertitude-type sur la moyenne)

```python
import numpy as np
x = np.array([...])
xbar = x.mean()
s    = x.std(ddof=1)          # ddof=1 => écart-type expérimental
uA   = s / np.sqrt(len(x))
```

## 2. Incertitude de type B (instrument, une seule mesure)

Évaluée à partir des caractéristiques de l'appareil, en supposant une loi uniforme :

- Résolution / graduation de largeur a :        u_B = a / (2√3)
  (souvent écrit u_B = (résolution)/√12, identique)
- Tolérance constructeur ± t :                  u_B = t / √3
- Verrerie de classe (± Δ donné) :              u_B = Δ / √3

## 3. Composition (incertitude-type composée)

Sources indépendantes :  u = √( u_A² + u_B² + ... )

## 4. Incertitude élargie

    U = k · u           avec k = 2 (niveau de confiance ≈ 95 %) par défaut.

## 5. Écriture correcte d'un résultat

- L'incertitude s'écrit avec **1 (parfois 2) chiffre(s) significatif(s)**.
- La valeur mesurée est **arrondie au même rang** que l'incertitude.
- Toujours l'unité.  Ex :  g = (9,79 ± 0,04) m/s²  (U, k = 2).

```python
import math
def arrondir_resultat(x, u):
    """Renvoie (x_arrondi, u_arrondi) au rang du 1er chiffre signif. de u."""
    if u <= 0 or not math.isfinite(u):
        return x, u
    rang = math.floor(math.log10(abs(u)))          # ex: u=0.043 -> rang=-2
    u_r  = round(u, -rang)
    x_r  = round(x, -rang)
    return x_r, u_r
```

## 6. Incertitude relative

    u(X)/X   (souvent en %). Utile pour comparer la précision de plusieurs grandeurs.

## 7. Propagation (grandeur calculée)

Pour Y = f(a, b, ...) avec sources indépendantes :

- Somme/différence  Y = a ± b :      u(Y) = √( u(a)² + u(b)² )
- Produit/quotient  Y = a·b ou a/b : u(Y)/|Y| = √( (u(a)/a)² + (u(b)/b)² )
- Puissance         Y = aⁿ :         u(Y)/|Y| = |n| · u(a)/|a|
- Cas général :     u(Y)² = Σ (∂f/∂xᵢ)² · u(xᵢ)²   (dérivées partielles)

## 8. Incertitude sur les paramètres d'un ajustement

`numpy.polyfit(x, y, 1, cov=True)` renvoie la matrice de covariance ; les
incertitudes-types des coefficients sont les racines de sa diagonale :

```python
coeffs, cov = np.polyfit(x, y, 1, cov=True)
pente, ordo = coeffs
u_pente = np.sqrt(cov[0, 0])
u_ordo  = np.sqrt(cov[1, 1])
```

Pour un modèle non linéaire, `scipy.optimize.curve_fit` renvoie `popt, pcov` ;
`u(paramètre_i) = sqrt(pcov[i, i])`.

## 9. Comparaison à une valeur de référence — écart normalisé

    E_N = | x_mesuré − x_référence | / √( u(x_mesuré)² + u(x_référence)² )

- E_N ≤ 2  → résultats **compatibles** (à k = 2).
- E_N > 2  → écart significatif : chercher une erreur systématique.

```python
def ecart_normalise(x, u_x, xref, u_ref=0.0):
    import numpy as np
    return abs(x - xref) / np.sqrt(u_x**2 + u_ref**2)
```
