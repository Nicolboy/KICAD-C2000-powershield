"""retouche1.py entree sortie : bouts de piste menes jusqu'a un centre, vias d'alimentation rentres dans leur zone, miettes fondues, serigraphie. N'ajoute que des pieces de cuivre ciblees."""
import sys,pcbnew
b=pcbnew.LoadBoard(sys.argv[1]); m=1e6; V=lambda x,y:pcbnew.VECTOR2I(round(x*m),round(y*m)); T=lambda:list(b.GetTracks())
def pad(r):
    r,n=r.split('.'); return [p for p in b.FindFootprintByReference(r).Pads() if p.GetNumber()==n][0].GetPosition()
def bouge(net,x,y,Q):
    k=0
    for t in T():
        if t.GetNetname()!=net: continue
        if t.GetClass()=='PCB_VIA':
            if abs(t.GetPosition().x/m-x)<.006 and abs(t.GetPosition().y/m-y)<.006: t.SetPosition(Q); k+=1
        else:
            for g,s in((t.GetStart,t.SetStart),(t.GetEnd,t.SetEnd)):
                if abs(g().x/m-x)<.006 and abs(g().y/m-y)<.006: s(Q); k+=1
    if not k: print('INTROUVABLE',net,x,y)
def piste(net,*P,w=.5):
    for a,c in zip(P,P[1:]):
        if a==c: continue
        t=pcbnew.PCB_TRACK(b); t.SetStart(a); t.SetEnd(c); t.SetWidth(round(w*m)); t.SetLayer(pcbnew.F_Cu); t.SetNetCode(b.FindNet(net).GetNetCode()); b.Add(t)
def vers_languette(net,dep,x,y,tab):
    d,t=pad(dep),pad(tab); q=pcbnew.VECTOR2I(d.x,t.y-abs(t.x-d.x)); bouge(net,x,y,q); piste(net,q,t)
def efface(net,A,B):
    P=sorted([A,B]); k=0
    for t in T():
        if t.GetNetname()==net and t.GetClass()!='PCB_VIA' and all(abs(u-w)<.006 for p,q in zip(sorted([(t.GetStart().x/m,t.GetStart().y/m),(t.GetEnd().x/m,t.GetEnd().y/m)],key=lambda q:(round(q[0],2),round(q[1],2))),P) for u,w in zip(p,q)): b.Delete(t); k+=1
    if not k: print('NON EFFACE',net,A,B)
R='3V3_ISO_'
vers_languette(R+'ADC_REG','D58.1',96.145,102.945,'U11.4'); vers_languette(R+'LOGIC_REG','D59.1',189.15,87.15,'U12.4'); vers_languette(R+'HV_REG','D57.1',192.647,130.847,'U10.4'); vers_languette(R+'PWM_REG','D60.1',95.70,131.10,'U13.4'); vers_languette('3V3_ISO','D61.1',196.65,87.15,'U1.4')
bouge(R+'LOGIC_REG',191.2,90.9,pad('U12.4')); bouge(R+'HV_REG',194.75,134.6,pad('U10.4')); bouge('3V3_ISO',198.8,90.9,pad('U1.4'))
t=pad('U11.4'); bouge(R+'ADC_REG',98.20,109.65,pcbnew.VECTOR2I(t.x,round(109.65*m))); q=pcbnew.VECTOR2I(t.x,round(106.70*m)); bouge(R+'ADC_REG',98.20,106.70,q); piste(R+'ADC_REG',q,t)
t=pad('U13.4'); q=V(95.35,134.85); piste(R+'PWM_REG',q,pcbnew.VECTOR2I(q.x+(q.y-t.y),t.y),t)
piste('3V3_ESP32',V(87.2,57.4),V(87.2,58.85)); efface('3V3_ESP32',(58.70,58.15),(57.75,59.10)); efface('3V3_ESP32',(58.70,58.17),(58.70,58.15)); c,r=pad('C71.1'),pad('R47.2'); piste('3V3_ESP32',c,pcbnew.VECTOR2I(c.x+r.y-c.y,r.y),r)
t=pad('JP2.1'); piste('5V_C2000',V(105.5,85.2),pcbnew.VECTOR2I(round(105.5*m),t.y+t.x-round(105.5*m)),t); efface('5V_C2000',(108.94,87.58),(108.94,86.21)); c,r=pad('C85.2'),pad('J18.2'); y=round(86.975*m); piste('5V_C2000',c,pcbnew.VECTOR2I(c.x+c.y-y,y),pcbnew.VECTOR2I(r.x-(r.y-y),y),r)
t=pad('R49.1'); q=V(50,41.85); piste('VIN_PWR',q,V(47.95,43.9),pcbnew.VECTOR2I(t.x+round(43.9*m)-t.y,round(43.9*m)),t,w=.25)
for u in T():
    if u.GetNetname()=='GND' and u.GetClass()!='PCB_VIA' and V(114.25,96.1) in(u.GetStart(),u.GetEnd()): b.Delete(u)
# croisement Temp2_MCU
x=121.568; bouge('Temp2_MCU',121.55,98.0,V(x,97.59)); bouge('Temp2_MCU',121.553,97.59,V(x,97.59))
bouge('3V3_ISO_HT',199.3,66.45,pcbnew.VECTOR2I(pad('R67.2').x,round(67.1*m)))
# zones : les vias du bord rentrent dans le cuivre
for z in b.Zones():
    n=z.GetNetname(); o=z.Outline()
    for i in range(o.TotalVertices()):
        p=o.CVertex(i); X,Y=p.x/m,p.y/m
        if n=='3V3_ISO_COM' and abs(X-183)<.01: o.SetVertex(i,V(184.4,Y))
        if n=='3V3_ISO_PWM' and abs(X-139)<.01: X=138.2; o.SetVertex(i,V(X,Y))
        if n=='3V3_ISO_PWM' and abs(Y-152)<.01: o.SetVertex(i,V(X,152.8))
        if n=='3V3_ISO_ADC2' and abs(X-139.5)<.01: o.SetVertex(i,V(138.7,Y))
        if n=='3V3_ISO_HT' and abs(Y-66.5)<.01: o.SetVertex(i,V(X,67.9))
    if n=='3V3_ISO_PWM': # bosse autour du via de C42
        r=pcbnew.SHAPE_POLY_SET(); r.NewOutline()
        for X,Y in((155.2,116.3),(156.6,116.3),(156.6,117.5),(155.2,117.5)): r.Append(round(X*m),round(Y*m))
        o.BooleanAdd(r)
# miettes : les deux bouts fondus en un seul point, de preference un centre de pastille ou de via
fixes={(p.GetPosition().x,p.GetPosition().y) for f in b.GetFootprints() for p in f.Pads()}|{(t.GetPosition().x,t.GetPosition().y) for t in T() if t.GetClass()=='PCB_VIA'}
for t in T():
    if t.GetClass()=='PCB_VIA' or t.GetLength()>=20000 or t.GetNetname()=='Temp2_MCU': continue
    a,c=pcbnew.VECTOR2I(t.GetStart()),pcbnew.VECTOR2I(t.GetEnd()); n,l=t.GetNetname(),t.GetLayer()
    if (c.x,c.y) in fixes: a,c=c,a
    if (c.x,c.y) in fixes: print('miette entre deux centres',n); continue
    b.Delete(t)
    for u in T():
        if u.GetClass()!='PCB_VIA' and u.GetNetname()==n and u.GetLayer()==l:
            if u.GetStart()==c: u.SetStart(a)
            if u.GetEnd()==c: u.SetEnd(a)
# serigraphie : reperes de broche 1 et references decales
for r,dy in(('J3',-1.25),('J13',-1.25),('J19',-1.1),('J21',-1.75)):
    for g in b.FindFootprintByReference(r).GraphicalItems():
        if g.GetLayer()==pcbnew.F_SilkS and g.GetClass()!='PCB_TEXT':
            q=g.GetBoundingBox()
            if g.GetShapeStr()=='Line' and max(q.GetWidth(),q.GetHeight())<1.25*m and abs(g.GetStart().x-g.GetEnd().x)+abs(g.GetStart().y-g.GetEnd().y)>.9*m: g.Move(V(0,dy))
f=lambda r:b.FindFootprintByReference(r).Reference()
f('U7').SetPosition(V(61.35,55.24)); f('D41').SetPosition(V(196,34.75)); f('U1').SetTextAngleDegrees(0); f('U1').SetPosition(V(194.85,89.6))
pcbnew.SaveBoard(sys.argv[2],b,True)
