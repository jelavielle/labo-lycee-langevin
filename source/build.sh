#!/bin/sh
# Reconstruit tout le site puis le copie à la racine du dépôt (servie par GitHub Pages).
set -e
cd "$(dirname "$0")"
mkdir -p site/chapitres site/labs site/ece site/outils
(cd chapkit && python3 home.py && python3 build.py)
(cd labkit && python3 build.py)
(cd ecekit && python3 build.py)
(cd outils && python3 build.py)
(cd labo && python3 build.py)
(cd chapkit && python3 build.py)
rm -f site/labs/rc-2d.html
rm -rf ../assets && cp -r assets ../assets
cp -r site/index.html site/chapitres site/labs site/ece site/outils ..
echo "Site reconstruit."
