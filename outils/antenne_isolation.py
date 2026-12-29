"""antenne_isolation.py carte_remplie : cuivre sous l'antenne ESP32 et distance minimale primaire (GND_PRI) / secondaire (GND), par couche"""
import sys,pcbnew
b=pcbnew.LoadBoard(sys.argv[1]); m=1e6; CU=[pcbnew.F_Cu,pcbnew.In1_Cu,pcbnew.In2_Cu,pcbnew.B_Cu]
def cuivre(l,filtre):
    s=pcbnew.SHAPE_POLY_SET()
    for z in b.Zones():
        if not z.GetIsRuleArea() and z.IsOnLayer(l) and filtre(z.GetNetname()): s.BooleanAdd(z.GetFilledPolysList(l))
    for t in b.GetTracks():
        if t.IsOnLayer(l) and filtre(t.GetNetname()): t.TransformShapeToPolygon(s,l,0,2000,pcbnew.ERROR_INSIDE)
    for f in b.GetFootprints():
        for p in f.Pads():
            if p.IsOnLayer(l) and filtre(p.GetNetname()) and p.GetAttribute()!=pcbnew.PAD_ATTRIB_NPTH: p.TransformShapeToPolygon(s,l,0,2000,pcbnew.ERROR_INSIDE)
    s.Simplify(); return s
def rect(x0,y0,x1,y1):
    r=pcbnew.SHAPE_POLY_SET(); r.NewOutline()
    for x,y in((x0,y0),(x1,y0),(x1,y1),(x0,y1)): r.Append(int(x*m),int(y*m))
    return r
for l in CU:
    c=cuivre(l,lambda n:True); L=[]
    for nom,z in(('sous antenne',rect(45.5,147.7,63.7,154.0)),('zone degagee',rect(39,147.7,78.8,157))):
        q=pcbnew.SHAPE_POLY_SET(c); q.BooleanIntersection(z); L.append('%s %.2f mm2'%(nom,q.Area()/m/m))
    p,s=cuivre(l,lambda n:n=='GND_PRI'),cuivre(l,lambda n:n=='GND'); d=None
    if p.OutlineCount() and s.OutlineCount():
        lo,hi=0,20
        for _ in range(12):
            k=(lo+hi)/2; q=pcbnew.SHAPE_POLY_SET(p); q.Inflate(int(k*m),pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS,5000); q.BooleanIntersection(s)
            if q.Area()>1e6: hi=k
            else: lo=k
        d=lo
    print(b.GetLayerName(l),':',' ; '.join(L),'; GND/GND_PRI',None if d is None else '%.2f mm'%d)
