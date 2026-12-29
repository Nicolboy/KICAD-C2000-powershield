#!/bin/bash
# controle.sh carte nom : DRC sur copie, orphelins, raccords
K="/c/Program Files/KiCad/10.0/bin/python.exe"; bash outils/drc.sh $1 _montage$2; "$K" outils/orphelins.py ../_montage$2/shield.kicad_pcb 2>/dev/null | cut -c1-150 & "$K" ../fabrication-pcbway/raccords_stricts.py ../_montage$2/shield.kicad_pcb 2>/dev/null | tail -5 & wait
python - ../_montage$2/drc.json <<'P'
import json,sys
d=json.load(open(sys.argv[1],encoding='utf8'))
for v in d['schematic_parity']+d['unconnected_items']+d['violations']: print(v['severity'][:3],v['type'],v['description'][-45:],' / '.join(i['description'][:50].replace('\n',' ')+'(%.2f,%.2f)'%(i['pos']['x'],i['pos']['y']) for i in v['items']))
P
