#!/bin/sh
# Reconstruit tout le site puis le copie à la racine du dépôt (servie par GitHub Pages).
set -e
cd "$(dirname "$0")"
mkdir -p site/chapitres site/premiere site/seconde site/premiere-stl site/terminale-stl site/premiere-sti2d site/terminale-sti2d site/bts site/labs site/ece site/outils
(cd chapkit && python3 home.py && python3 build.py)
(cd labkit && python3 build.py)
(cd ecekit && python3 build.py)
(cd outils && python3 build.py)
(cd labo && python3 build.py)
(cd chapkit && python3 build.py && python3 home.py)
rm -f site/labs/rc-2d.html
rm -rf ../assets && cp -r assets ../assets
cp -r site/index.html site/chapitres site/premiere site/seconde site/premiere-stl site/terminale-stl site/premiere-sti2d site/terminale-sti2d site/bts site/labs site/ece site/outils ..
# Les PDF (docs/) et Pyodide + codes (py/) ne sont gardés qu'une fois, à la racine du dépôt.
mkdir -p ../docs && cp site/docs/lire.html ../docs/
mkdir -p ../py && cp site/py/run.html site/py/index.html ../py/
rm -rf ../labolycee && mkdir -p ../labolycee && cp site/labolycee/*.html ../labolycee/
cp apropos/apropos.html ../apropos.html
cp apropos/mentions-legales.html ../mentions-legales.html
python3 tools/inject_signaler.py .. labo-lycee-langevin
echo "Site reconstruit."
