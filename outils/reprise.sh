#!/bin/bash
# reprise.sh dossier_drc prefixe projet budget raff "via in2" : une passe de correction apres DRC
K="/c/Program Files/KiCad/10.0/bin/python.exe"; "$K" outils/retire.py ../$1/$3.kicad_pcb ../$1/drc.json $2r.kicad_pcb $7 2>/dev/null; bash outils/drc.sh $2r.kicad_pcb _montage$2r $3
python outils/exporte.py ../_montage$2r/$3.kicad_pcb $2.txt; outils/routeur.exe $2.txt $2.res $4 $5 $6 > $2.log; tail -3 $2.log | cut -c1-200; bash outils/finir.sh ../_montage$2r/$3.kicad_pcb $2.txt $2.res $2 $3
