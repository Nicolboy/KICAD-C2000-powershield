"""place_shield.py entree sortie : tous les CMS sur le dessus, antenne ESP32 degagee, zones d'alimentation de droite en In2."""
import sys,pcbnew
from math import hypot
b=pcbnew.LoadBoard(sys.argv[1]); m=1000000; V=lambda x,y:pcbnew.VECTOR2I(round(x*m),round(y*m)); F=lambda r:b.FindFootprintByReference(r)
def LS(l):
    s=pcbnew.LSET()
    for x in l: s.AddLayer(x)
    return s
def centre(f):
    P=[p.GetPosition() for p in f.Pads()]; return sum(p.x for p in P)/len(P),sum(p.y for p in P)/len(P)
# 1. dessous -> dessus, chaque pastille au plus pres de sa position d'origine
n=0
for f in list(b.GetFootprints()):
    if not f.IsFlipped(): continue
    old=[(p.GetNumber(),p.GetPosition().x,p.GetPosition().y) for p in f.Pads()]; c0=centre(f); f.Flip(f.GetPosition(),pcbnew.FLIP_DIRECTION_LEFT_RIGHT); best=None; w=3 if f.GetValue()=='BAT54S' else 1
    for a in(0,90,180,270):
        f.SetOrientationDegrees(a); c=centre(f); dx,dy=c0[0]-c[0],c0[1]-c[1]
        s=sum((w*w*9 if w==3 and k=='3' else 1)*hypot(q.GetPosition().x+dx-x,q.GetPosition().y+dy-y) for q,(k,x,y) in zip(f.Pads(),old))
        if best is None or s<best[0]-1: best=(s,a,dx,dy)
    f.SetOrientationDegrees(best[1]); f.Move(pcbnew.VECTOR2I(round(best[2]),round(best[3]))) if False else None
    c=centre(f); f.Move(pcbnew.VECTOR2I(round(c0[0]-c[0]),round(c0[1]-c[1]))); n+=1
print('retournes',n)
def dep(rs,dx,dy):
    for r in rs.split(): F(r).Move(V(dx,dy))
def va(r,x,y,a=None):
    f=F(r)
    if a is not None: f.SetOrientationDegrees(a)
    f.SetPosition(V(x,y))
# 2. regulateurs
dep('D58 U11 C77 C78 R61 R62 TP11',-45.6,13.0); dep('D60 U13 C81 C82 R65 R66 TP13',-46,0.3)
dep('D59 U12 C79 C80',21.7,-43.7); va('TP12',189.4,104.6); va('R63',193.6,103.6); va('R64',193.6,106.2)
va('D61',198.8,84.3,0); dep('U1 C38 C39',0,42.9); va('R67',200.2,79.8,180); va('TP6',200.4,104.4)
# 3. pieces qui ne peuvent pas rester sous un connecteur
va('C34',131,113.4); va('C29',131.3,71.4); va('C35',156.7,71.4); va('C42',156.8,113.4); va('C43',182.1,71.4); va('C30',182.2,113.4); va('C37',207.6,71.4); va('C40',207.6,113.4)
va('C83',181.8,66.5); va('C74',200.8,39.0); va('TP14',149.9,70.5); va('TP7',111.5,154); va('TP8',115.7,154); va('TP11',119.9,154); va('TP13',124.1,154); va('D43',163.0,38.4); va('D41',196.0,30.5)
for r in 'R34 R36 R38 R20'.split(): F(r).Move(V(-.36,0))
for rs,bord in(('R1 R3 R6 R7 R19 R21 R26',126.05),('R14 R17',151.74)):
    for r in rs.split():
        f=F(r); q=f.GetCourtyard(0).BBox().GetRight()/m
        if q>bord: f.Move(V(bord-q,0))
dep('D20 C19',-.06,0); dep('D16 C14 R16',-.22,0)
g=[f for f in b.GetFootprints() if f.GetReference()=='G***'][0]; g.Flip(g.GetPosition(),pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
F('D43').SetValue('ESDA25L')
# 5. pistes : on ne garde que la puissance primaire du dessus
garde={'VIN_PWR','U2_VINF','U2_GNDF','U3_VINF','U3_GNDF','VBUS_OUT'}; k=0
for t in list(b.GetTracks()):
    if t.GetNetname() in garde and t.GetClass()=='PCB_TRACK' and t.GetLayer()==pcbnew.F_Cu and min(t.GetStart().x,t.GetEnd().x)>(100 if t.GetNetname()=='VBUS_OUT' else 72)*m: k+=1; continue
    b.Delete(t)
print('pistes gardees',k)
# 6. zones
IN2={'3V3_ISO_ADC1','3V3_ISO_ADC2','3V3_ISO_COM','3V3_ISO_GPIO','3V3_ISO_PWM','3V3_ISO_HT','5V_ISO_SW'}
for z in b.Zones():
    if not z.GetIsRuleArea() and z.GetNetname() in IN2: z.SetLayer(pcbnew.In2_Cu)
    if not z.GetIsRuleArea() and z.GetNetname()=='GND': z.SetLayerSet(LS([pcbnew.In1_Cu,pcbnew.B_Cu,pcbnew.F_Cu]))
def zone(net,lay,pts,pr):
    z=pcbnew.ZONE(b); b.Add(z); z.SetLayer(lay); z.SetNetCode(b.FindNet(net).GetNetCode()); z.SetAssignedPriority(pr); z.SetLocalClearance(300000); z.SetMinThickness(250000); z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL); z.SetThermalReliefGap(300000); z.SetThermalReliefSpokeWidth(500000)
    o=z.Outline(); o.NewOutline()
    for x,y in pts: o.Append(round(x*m),round(y*m))
for z in list(b.Zones()):
    if z.GetNetname()=='3V3_ISO_ADC2' and z.GetAssignedPriority()==10: b.Delete(z)
    elif z.GetNetname()=='5V_ISO_SW':
        r=pcbnew.SHAPE_POLY_SET(); r.NewOutline()
        for x,y in((80.5,58),(114,58),(114,156.4),(80.5,156.4)): r.Append(round(x*m),round(y*m))
        z.Outline().BooleanAdd(r)
# cuivre de refroidissement sous la languette de chaque regulateur
for u in 'U1 U10 U11 U12 U13'.split():
    T=[p for p in F(u).Pads() if p.GetNumber()=='4'][0]; x,y=T.GetPosition().x/m,T.GetPosition().y/m
    zone(T.GetNetname(),pcbnew.F_Cu,[(x-3.9,y-1.9),(x+3.9,y-1.9),(x+3.9,y+1.9),(x-3.9,y+1.9)],30)
z=pcbnew.ZONE(b); z.SetIsRuleArea(True); z.SetDoNotAllowTracks(True); z.SetDoNotAllowVias(True); z.SetDoNotAllowZoneFills(True); z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False); z.SetZoneName('antenne ESP32')
z.SetLayerSet(LS([pcbnew.F_Cu,pcbnew.In1_Cu,pcbnew.In2_Cu,pcbnew.B_Cu])); o=z.Outline(); o.NewOutline()
for x,y in((38.9,147.6),(78.9,147.6),(78.9,157.1),(38.9,157.1)): o.Append(round(x*m),round(y*m))
b.Add(z)
# H1 sans cuivre, a cote de l'antenne
h=F('H1'); q=pcbnew.FootprintLoad(r'C:\Program Files\KiCad\10.0\share\kicad\footprints\MountingHole.pretty','MountingHole_3.2mm_M3'); q.SetFPID(pcbnew.LIB_ID('MountingHole','MountingHole_3.2mm_M3'))
q.SetField('Description','Mounting Hole without connection'); q.SetReference('H1'); q.SetValue(h.GetValue()); q.SetPath(h.GetPath()); q.SetSheetname(h.GetSheetname()); q.SetSheetfile(h.GetSheetfile()); q.SetPosition(h.GetPosition()); q.Reference().SetVisible(h.Reference().IsVisible()); q.Value().SetVisible(False); b.Delete(h); b.Add(q)
pcbnew.SaveBoard(sys.argv[2],b,True)
# controle des chevauchements
L=[]
for f in b.GetFootprints():
    c=f.GetCourtyard(f.GetLayer())
    if c.OutlineCount() and f.GetReference()!='U4': L.append((f,c))
for i,(f,c) in enumerate(L):
    for h,d in L[:i]:
        if f.GetLayer()==h.GetLayer():
            q=pcbnew.SHAPE_POLY_SET(c); q.BooleanIntersection(d)
            if q.Area()/1e12>.001: bb=q.BBox(); print('CHEVAUCHE',f.GetReference(),h.GetReference(),'%.2f x %.2f'%(bb.GetWidth()/m,bb.GetHeight()/m))
print('dessous restant',[f.GetReference() for f in b.GetFootprints() if f.IsFlipped()])
