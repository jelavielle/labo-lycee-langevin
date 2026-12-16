# Labo Lycée Langevin

Labos virtuels et cours animés de physique-chimie pour la **Terminale spécialité**, Lycée Paul Langevin (Beauvais).

Site en ligne : https://jerlav.forge.apps.education.fr/labo-lycee-langevin/

Le site est fait de pages HTML autonomes, sans serveur, sans compte et sans collecte de données : on l'ouvre dans n'importe quel navigateur, sur ordinateur ou téléphone.

## Contenu

| Dossier | Contenu |
|---|---|
| `index.html` | Page d'accueil |
| `chapitres/` | 17 chapitres : cours animé, exercice guidé, paillasse à manipuler, exercices d'entraînement aléatoires |
| `labs/` | Labos virtuels (titrages, spectrophotométrie, condensateur, Kepler, Doppler…) |
| `ece/` | Sujets d'entraînement aux ECE du bac |
| `outils/` | Fiches de maths animées et gestes de laboratoire |
| `source/` | Code source qui génère toutes les pages |

## Reconstruire le site

Il faut seulement Python 3.

```sh
sh source/build.sh
```

Le script régénère toutes les pages à partir de `source/` et les recopie à la racine du dépôt.

## Licences

- Contenus pédagogiques : **CC BY-SA 4.0** (voir `LICENCE-CONTENUS.md`)
- Code : **MIT** (voir `LICENSE`)

Les simulations sont idéalisées : elles servent à comprendre et à s'entraîner, et sont à confronter aux vraies mesures de TP.

## Données personnelles

Le site ne demande aucun compte et ne collecte aucune donnée : pas de formulaire, pas de cookie, pas de statistiques de visite, pas de publicité. Polices et bibliothèques sont hébergées sur le site lui-même (dossier `assets/`), donc la page n'appelle aucun service extérieur. La progression des élèves est gardée uniquement dans le navigateur de leur appareil (stockage local) et n'est jamais envoyée.

Seul l'hébergeur voit passer les connexions, comme pour tout site web.
