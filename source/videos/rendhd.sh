#!/bin/sh
# rendhd.sh ch01 ch02 ... : rendu 720p30 dans hd/
for f in "$@"; do
 for S in $(python3 -c "import importlib,sys;sys.path.insert(0,'.');m=importlib.import_module('$f');print(' '.join(v[0] for v in m.VIDEOS))"); do
  manim -qm --disable_caching --progress_bar none $f.py $S >/tmp/hd_$S.txt 2>&1 && cp media/videos/$f/720p30/$S.mp4 hd/$S.mp4 && echo "ok $S" || echo "ECHEC $S"
 done
done
echo FINI
