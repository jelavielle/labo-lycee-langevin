# Skills Claude pour la physique-chimie

M. Lavielle a écrit ces *skills* pour travailler avec Claude, l'IA d'Anthropic. Un skill est un dossier d'instructions (fichier `SKILL.md`, parfois avec des modèles) : il explique à l'IA comment produire un type de document selon des règles précises (programme officiel, mise en page, vérifications). Ils sont partagés pour que les collègues puissent les réutiliser et les adapter.

| Skill | À quoi il sert | Sortie |
|---|---|---|
| `tppc` | Fiche de TP : version élève avec lignes pointillées, version prof corrigée, fiche technicien, capacités exigibles, grille APP à COM, appels façon ECE | LuaLaTeX → 3 PDF |
| `dspc` | DS avec corrigé détaillé et barème vérifié par script, sujet B et version aménagée | LuaLaTeX → PDF sujet et corrigé |
| `differenciationpc` | Différencier une activité : parcours A/B/C, coups de pouce à découper ou en QR codes, bonus, version aménagée (DYS, PAP) | LuaLaTeX → PDF |
| `animpc` | Animations et simulations interactives de physique-chimie (matplotlib, curseurs, boutons) qui tournent dans EduPython | script Python |
| `datapc` | Exploitation de données expérimentales (exports Logger Pro) : régression, incertitudes, écart normalisé | script Python |

Tous les documents sont en noir et blanc, prêts à photocopier. Les règles de fond sont les mêmes partout :

- rester dans le programme ;
- citer les sources ;
- ne jamais inventer de donnée ;
- vérifier les calculs avant de livrer.

## Les utiliser

- **Dans Claude (claude.ai ou application)** : télécharger le `.zip` du skill dans le dossier [`telecharger/`](telecharger/) ou sur la page https://jerlav.forge.apps.education.fr/labo-lycee-langevin/skills/, puis l'importer dans la rubrique des skills des réglages de Claude. Selon le compte, il faut parfois que l'administrateur autorise les skills.
- **Dans Claude Code** : copier le dossier du skill dans `~/.claude/skills/` (pour soi) ou dans `.claude/skills/` d'un projet.

Avant usage, remplacer dans les préambules LaTeX les champs à compléter : `\auteur` et `\etablissement`

## Licence

Contenus sous licence CC BY-SA 4.0 : vous pouvez les réutiliser et les modifier, en citant l'auteur et en partageant vos versions sous la même licence.

## Autres skills utilisés pour fabriquer les sites

- Vidéos Manim : `manimce-best-practices`, https://github.com/adithya-s-k/manim_skill
- Calcul scientifique, tracés, unités et incertitudes : Scientific Agent Skills, https://github.com/K-Dense-AI/scientific-agent-skills
