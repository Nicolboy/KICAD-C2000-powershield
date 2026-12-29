#!/bin/bash
# variantes.sh export prefixe budget raffinage "via In2" ... : variantes en parallele (4 au plus)
e=$1; p=$2; b=$3; r=$4; shift 4; for v in "$@"; do set -- $v; outils/routeur.exe $e ${p}_$1_$2.res $b $r $1 $2 > ${p}_$1_$2.log & done; wait
for f in ${p}_*.log; do echo "$f : $(grep -E '^fin' $f | cut -c1-260) / $(grep raff $f | tail -1)"; done
