#!/bin/bash
# finir.sh carte_remplie export resultat prefixe projet : importe, raccords centre a centre, reperes, DRC
K="/c/Program Files/KiCad/10.0/bin/python.exe"; FA=../fabrication-pcbway; p=$4; F='grep -vE duplicate|swig|memory'
"$K" outils/importe.py $1 $2 $3 ${p}a.kicad_pcb 2>/dev/null | tail -1
"$K" $FA/raccords_reprise.py ${p}a.kicad_pcb ${p}b.kicad_pcb 2>/dev/null | tail -1
"$K" outils/serig.py ${p}b.kicad_pcb ${p}c.kicad_pcb 2>/dev/null | tail -1
"$K" $FA/raccords_stricts.py ${p}c.kicad_pcb 2>/dev/null | tail -1
bash outils/drc.sh ${p}c.kicad_pcb _montage$p $5
python - ../_montage$p/drc.json <<'P'
import json,sys
d=json.load(open(sys.argv[1],encoding='utf8'))
for v in (d['schematic_parity']+d['unconnected_items']+[v for v in d['violations'] if 'silk' not in v['type']])[:14]: print(' ',v['type'],v['description'][:110],[i['description'][:55]+'(%.1f,%.1f)'%(i['pos']['x'],i['pos']['y']) for i in v['items']][:2])
P
