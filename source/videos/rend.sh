#!/bin/sh
# rend.sh chNN [q]  -> rend toutes les scènes du fichier et copie dans out/
f=$1; q=${2:-m}
mkdir -p out
for S in $(python3 -c "import importlib,sys;sys.path.insert(0,'.');m=importlib.import_module('$f');print(' '.join(v[0] for v in m.VIDEOS))" 2>/dev/null); do
  manim -q$q --disable_caching --progress_bar none --media_dir medl $f.py $S >/tmp/log_$S.txt 2>&1 || { echo "ECHEC $S"; grep -E "Error|error" /tmp/log_$S.txt | tail -5; continue; }
  case $q in l) r=480p15;; m) r=720p30;; h) r=1080p60;; esac; d=medl/videos/$f/$r/; cp $d$S.mp4 out/$S.mp4; echo "ok $S $(ffprobe -v error -show_entries format=duration -of csv=p=0 out/$S.mp4)"
done
