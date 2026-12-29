#!/bin/bash
# drc.sh carte dossier projet : DRC complet (zones refaites, parite schema) sur une copie voisine du projet
P=${3:-shield}; D=../$2; mkdir -p "$D"; cp *.kicad_sch *.kicad_dru fp-lib-table sym-lib-table *.kicad_pro "$D"/ 2>/dev/null; cp -r lib "$D"/ 2>/dev/null; cp "$1" "$D/$P.kicad_pcb"
"/c/Program Files/KiCad/10.0/bin/kicad-cli.exe" pcb drc --refill-zones --save-board --schematic-parity --format json -o "$D/drc.json" "$D/$P.kicad_pcb" >"$D/drc.log" 2>&1
python - "$D/drc.json" <<'P'
import json,sys,collections
d=json.load(open(sys.argv[1],encoding='utf8'))
print('DRC',dict(collections.Counter((v['severity'][:3]+':'+v['type']) for v in d['violations'])),'| non relies',len(d['unconnected_items']),'| parite',len(d['schematic_parity']))
P
