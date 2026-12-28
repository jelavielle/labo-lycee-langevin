# Les quatre types d'activités et leur différenciation

Utiliser ce fichier quand on demande une tâche complexe, une situation-problème, une résolution de problème ou une modélisation expérimentale, en particulier dans une banque « un de chaque par chapitre ».

## Définitions
- **TC — Tâche complexe** : une question de synthèse, plusieurs documents, aucune question intermédiaire.
- **SP — Situation-problème didactique** : elle part d'une conception erronée fréquente. Trois temps : prédiction individuelle écrite (sans aide), confrontation (expérience ou calcul), reformulation et généralisation. Ne pas trancher pendant la mise en commun des prédictions.
- **RP — Résolution de problème** : question ouverte ancrée dans le réel, données manquantes à estimer, en excès, ou choix à faire par l'élève (dilution, prise d'essai…). Les hypothèses argumentées sont valorisées.
- **ME — Modélisation expérimentale** : mesures (réelles ou simulées signalées), ajustement en Python (renvoyer vers datapC), interprétation des paramètres, **domaine de validité**, utilisation prédictive.

## Schéma de différenciation par défaut
| Type | Feuille standard | Version étayée \parcours{A} | Cartes coups de pouce | Bonus |
|---|---|---|---|---|
| TC | oui | oui (sous-questions, encadrés `methode`) | 3-4 | oui |
| SP | oui (déjà par étapes) | non | 3, distribuées seulement à l'étape « J'explique » | oui |
| RP | oui | oui (hypothèses fixées, calcul guidé) | 3 | oui |
| ME | oui | non | 3 (dont une carte Python) | oui |

La version étayée renvoie aux documents de la feuille commune (« Utilisez les documents 1 à 3 de la feuille commune ») : on n'imprime les documents qu'une fois.

Pour les cartes de TC et RP, utiliser `\cartepoucel{Tâche}{n}{…}` ou `\cartepoucel{Problème}{n}{…}` plutôt qu'un faux numéro de question.

## Organisation d'un chapitre dans une banque
1. Page de tête : notions, ordre conseillé des quatre activités, tableau (activité, différenciation, durée), puis une fiche prof courte par activité (`\fprof{TYPE}{enjeu et résultat attendu}{différenciation}`).
2. TC standard, TC étayée, SP, RP standard, RP étayée, ME — chacune sur une nouvelle page.
3. Page de cartes coups de pouce du chapitre.
4. Corrigés du chapitre (y compris bonus).

`\fprof` est à définir dans le document : `\newcommand{\fprof}[3]{\par\medskip\textbf{#1 —} #2\par\textit{Différenciation :} #3\par}`.

## Choix des contenus
- Varier les supports d'un chapitre à l'autre et au sein d'un chapitre (documents, manipulation, données d'agences, notice, sujet de bac, données historiques, vidéo, Arduino).
- Vérifier toutes les valeurs numériques par un calcul (Python) avant de rédiger les corrigés, et vérifier les sources par recherche web.
- Pour une ME, préférer des données réelles tabulées ; à défaut, simuler à partir d'un modèle physique crédible (avec léger bruit et écarts réalistes) et l'écrire.
