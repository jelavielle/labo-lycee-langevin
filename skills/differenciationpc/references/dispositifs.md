# Dispositifs de différenciation — détails

## 1. Trois parcours A / B / C

Les trois versions partagent : le titre, les documents (éventuellement allégés en A), l'objectif, et **la tâche commune finale** (formulée à l'identique).

**Parcours A — étayé**
- La démarche est découpée en sous-questions courtes, une seule opération par question.
- Un encadré `methode` rappelle l'outil nécessaire juste avant la question qui l'utilise (formule, conversion, lecture graphique pas à pas).
- Les données utiles sont extraites des documents ou repérées (« Dans le document 2, relève la valeur de… »).
- Tableaux et schémas partiellement pré-remplis, formule littérale donnée à compléter par l'application numérique.
- Une question de vérification guidée (ordre de grandeur, unité, cohérence).
- Puis la tâche commune.

**Parcours B — standard**
- L'activité telle qu'on la donnerait normalement : questions intermédiaires classiques, pas de méthode fournie, mais renvoi possible aux coups de pouce.
- Puis la tâche commune.

**Parcours C — autonome**
- Peu ou pas de questions intermédiaires : on donne les documents et la tâche commune directement, formulée comme une résolution de problème (« Montrer que… », « Le fabricant a-t-il raison ? »).
- La démarche est attendue et évaluée (ANA-RAI, VAL).
- Plus un encadré `bonus` d'extension : critique d'une hypothèse, incertitude, généralisation, lien avec une autre partie du programme.

**Fiche prof — tableau comparatif.** Colonnes A / B / C, lignes : étayage, documents, aides fournies, attendus, durée indicative. Ajouter une ligne « Signes qu'un élève peut changer de parcours » (en cours de séance, un élève de A peut passer en B, etc.).

## 2. Coups de pouce progressifs

Pour chaque question à risque, 2 ou 3 niveaux, du plus léger au plus fort :
1. **Relance** : reformuler la question ou rappeler ce qu'on cherche (« Quelle grandeur te demande-t-on ? Dans quelle unité ? »).
2. **Piste** : indiquer l'outil ou le document utile, sans le faire (« Le document 2 donne la relation entre… »).
3. **Démarrage** : donner le début de la résolution ou la formule littérale, l'élève finit.

Jamais la réponse numérique finale dans un coup de pouce.

**Format cartes** (par défaut) : `\cartepouce{n° question}{n° aide}{texte}`, deux par ligne, à placer en fin de document sous un titre « Coups de pouce — à découper ». Séparer deux cartes d'une même ligne par `\hfill`, et chaque ligne par `\par\medskip`.

**Format QR** (si demandé) : `\qrpouce{n° question}{n° aide}{texte court}`. Le texte encodé doit rester court (moins de 200 caractères), sans formule LaTeX — écrire les formules en texte simple (« v = d / t »). Placer les QR dans la marge de la question ou dans une bande en bas de page.

## 3. Bonus

Encadré `bonus` en fin de version (B et C, éventuellement A pour les élèves de A qui ont fini). Contenu : un vrai prolongement, pas un exercice d'application de plus. Idées : estimer un ordre de grandeur, critiquer une approximation, appliquer à une situation réelle, question de culture scientifique, mini-programme Python (renvoyer vers animPC ou datapC si pertinent).

## 4. Version aménagée (DYS, PAP, PPS)

Activer `\modeamenage` dans un groupe au début de la version. Ensuite, dans le contenu :
- Police sans empattement, corps 13, interligne augmenté, texte aligné à gauche (géré par `\modeamenage`).
- **Une consigne par ligne**, phrases courtes, verbe d'action en début de phrase et en gras (**Relève**, **Calcule**, **Compare**).
- Documents raccourcis à l'essentiel ; données importantes isolées dans un tableau plutôt que noyées dans le texte.
- Éviter la copie : tableaux à compléter, formules à trous, schémas à légender plutôt qu'à reproduire.
- Pas de recto-verso implicite, pas de renvoi « voir page 3 » : chaque information est là où on en a besoin.
- Numérotation simple (1, 2, 3), pas de sous-sous-questions.
- Zones de réponse plus grandes (`\reponse[4]` minimum).
- Partir de la version B (ou A selon l'élève) : l'aménagement porte sur la forme, pas sur l'exigence, sauf indication contraire du PAP/PPS.

Ne jamais inscrire « DYS » ou « PAP » sur la feuille élève : la version porte le même titre que les autres, avec son marqueur de parcours.

## 5. Corrigé

- Tâche commune corrigée en détail : formule littérale, application numérique avec unités, résultat avec chiffres significatifs adaptés, phrase de conclusion.
- Pour chaque parcours, les réponses aux questions qui lui sont propres.
- Barème indicatif par compétence si l'activité est évaluée.
