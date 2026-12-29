"""retire.py carte drc.json sortie : enleve pistes et vias (hors puissance) cites par une erreur de cuivre du DRC"""
import sys,json,pcbnew
b=pcbnew.LoadBoard(sys.argv[1]); d=json.load(open(sys.argv[2],encoding='utf8')); U={i['uuid'] for v in d['violations'] if v['type'] in('clearance','hole_clearance','track_dangling','via_dangling','shorting_items','tracks_crossing','items_not_allowed','hole_to_hole','copper_edge_clearance') for i in v['items']}; n=0
if len(sys.argv)>4: U|=set(open(sys.argv[4]).read().split())
for t in list(b.GetTracks()):
    if t.m_Uuid.AsString() in U and (t.GetClass()=='PCB_VIA' or t.GetWidth()<800000 or t.GetNetname()=='VBUS_OUT'): b.Delete(t); n+=1
pcbnew.SaveBoard(sys.argv[3],b,True); print(n,'elements retires')
