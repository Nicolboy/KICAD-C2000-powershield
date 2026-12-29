#!/bin/bash
# chrono.sh "nom de l'etape" commande... : execute, mesure, ajoute une ligne a rapport/chrono.tsv
n="$1"; shift; d=$(date '+%F %T'); a=$(date +%s.%N); "$@"; r=$?; b=$(date +%s.%N)
mkdir -p rapport; printf '%s\t%s\t%.1f\t%s\n' "$d" "$n" "$(echo "$b $a" | awk '{print $1-$2}')" "$([ $r = 0 ] && echo ok || echo "code $r")" >> rapport/chrono.tsv; exit $r
