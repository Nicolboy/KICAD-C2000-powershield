"""elec.py carte sortie.json : cuivre brut par net (polygones), isolement primaire/secondaire reel, voisinage analogique/commutation"""
import sys,json,pcbnew,re
b=pcbnew.LoadBoard(sys.argv[1]); m=1e6; CU=[pcbnew.F_Cu,pcbnew.In1_Cu,pcbnew.In2_Cu,pcbnew.B_Cu]; ISO={'U2','U3','U6','U7'}
F=[{p.GetNetname() for p in f.Pads() if p.GetNetname() and not p.GetNetname().startswith('unconn')} for f in b.GetFootprints() if f.GetReference() not in ISO]
P={'GND_PRI'}; n=0
while n!=len(P):
    n=len(P)
    for s in F:
        if s&P: P|=s
S={x for s in F for x in s}-P; print('nets primaires',len(P),'secondaires',len(S),'commun GND' if 'GND' in P else '')
def cuivre(l,N):
    s=pcbnew.SHAPE_POLY_SET()
    for z in b.Zones():
        if not z.GetIsRuleArea() and z.IsOnLayer(l) and z.GetNetname() in N: s.BooleanAdd(z.GetFilledPolysList(l))
    for t in b.GetTracks():
        if t.IsOnLayer(l) and t.GetNetname() in N: t.TransformShapeToPolygon(s,l,0,2000,pcbnew.ERROR_INSIDE)
    for f in b.GetFootprints():
        for p in f.Pads():
            if p.IsOnLayer(l) and p.GetNetname() in N: p.TransformShapeToPolygon(s,l,0,2000,pcbnew.ERROR_INSIDE)
    s.Simplify(); return s
for l in CU:
    p,s=cuivre(l,P),cuivre(l,S); lo,hi=0,8
    if not p.OutlineCount() or not s.OutlineCount(): continue
    for _ in range(9):
        k=(lo+hi)/2; q=pcbnew.SHAPE_POLY_SET(p); q.Inflate(int(k*m),pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS,5000); q.BooleanIntersection(s)
        if q.Area()>1e6: hi=k; c=q.BBox().GetCenter()
        else: lo=k
    print(' ',b.GetLayerName(l),'primaire/secondaire %.2f mm'%lo,'vers (%.0f,%.0f)'%(c.x/m,c.y/m))
AN=re.compile(r'^(ADC|I_|Iin|Iout|Vin_|Vout_|V1|Temp|VREF)',re.I); CO=re.compile(r'PWM|SPI|OLED|SCK|MOSI|CLK|UART|CAN|I2C|SCL|SDA'); T=[t for t in b.GetTracks() if t.GetClass()!='PCB_VIA']; A=[t for t in T if AN.match(t.GetNetname())]; C=[t for t in T if CO.search(t.GetNetname())]; tot=0; par={}; U=set()
import math
for a in A:
    L=a.GetLength()/m; k=max(1,int(L/.25)); la=a.GetLayer(); s,e=a.GetStart(),a.GetEnd(); near=[c for c in C if c.GetLayer()==la and c.HitTest(pcbnew.BOX2I(pcbnew.VECTOR2I(min(s.x,e.x)-900000,min(s.y,e.y)-900000),pcbnew.VECTOR2I(abs(s.x-e.x)+1800000,abs(s.y-e.y)+1800000)),False)]
    for i in range(k):
        q=pcbnew.VECTOR2I(int(s.x+(e.x-s.x)*(i+.5)/k),int(s.y+(e.y-s.y)*(i+.5)/k))
        if any(c.HitTest(q,500000) for c in near): tot+=L/k; U.add(a.m_Uuid.AsString()); par[a.GetNetname()]=par.get(a.GetNetname(),0)+L/k
print('  pistes analogiques %.0f mm, dont %.0f mm a moins de 0,5 mm d une piste numerique ; pires :'%(sum(a.GetLength() for a in A)/m,tot),sorted(((round(v),k) for k,v in par.items()),reverse=True)[:5]); print('  pistes sur In1 (masse) :',sum(1 for t in T if t.GetLayer()==pcbnew.In1_Cu))

if len(sys.argv)>2: open(sys.argv[2],'w').write('\n'.join(U))
