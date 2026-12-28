# Import de données Logger Pro (Vernier)

## Formats produits par Logger Pro

- **Copier-coller** depuis le tableur Logger Pro → texte **tabulé** (`\t`), une ligne
  d'en-tête avec le nom des colonnes, souvent l'unité entre parenthèses,
  ex : `Temps (s)`, `Position (m)`, `Tension (V)`.
- **Fichier > Exporter comme > .csv / .txt** → selon la config, séparateur
  point-virgule `;` (courant en locale FR pour ne pas confondre avec la virgule
  décimale) ou tabulation, parfois virgule.
- **Décimales : la VIRGULE** en français (`1,25` et non `1.25`). C'est le piège
  numéro 1. Toujours prévoir `decimal=','`.
- Peut contenir plusieurs séries (« Essai 1 », « Essai 2 »…) côte à côte, et des
  cellules vides quand les colonnes n'ont pas la même longueur.

## Import robuste (pandas)

```python
import pandas as pd

def lire_loggerpro(chemin):
    """Lit un export Logger Pro (tabulé/;/, en locale FR) et renvoie un DataFrame
    à colonnes numériques. Sépare le nom de la grandeur et l'unité."""
    # Détection simple du séparateur sur la 1re ligne utile
    with open(chemin, encoding='utf-8', errors='replace') as f:
        tete = f.readline()
    if '\t' in tete:      sep = '\t'
    elif ';' in tete:     sep = ';'
    else:                 sep = ','

    df = pd.read_csv(chemin, sep=sep, decimal=',', engine='python',
                     skip_blank_lines=True)
    # Conversion forcée en numérique (les cellules vides -> NaN)
    for c in df.columns:
        df[c] = pd.to_numeric(
            df[c].astype(str).str.replace(',', '.', regex=False),
            errors='coerce')
    return df.dropna(how='all')

def grandeur_unite(nom_colonne):
    """'Temps (s)' -> ('Temps', 's')."""
    import re
    m = re.match(r'^(.*?)\s*\(([^)]*)\)\s*$', nom_colonne)
    return (m.group(1).strip(), m.group(2).strip()) if m else (nom_colonne, '')
```

## Sans pandas (numpy seul, si EduPython minimal)

```python
import numpy as np

def lire_loggerpro_np(chemin, sep=None):
    lignes = [l.strip() for l in open(chemin, encoding='utf-8', errors='replace')
              if l.strip()]
    if sep is None:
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
```

## Points de vigilance

- Vérifier l'unité de temps (s vs ms) et convertir si besoin.
- Retirer les points aberrants du début/fin d'acquisition (déclenchement).
- Pour un ajustement, restreindre au domaine physique pertinent (ex : régime
  linéaire d'un dosage, décroissance exponentielle après le maximum…).
