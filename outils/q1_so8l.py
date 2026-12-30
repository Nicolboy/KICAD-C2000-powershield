"""q1_so8l.py entree sortie : Q1 (SQJ459EP) en PowerPAK SO-8L, 1-2-3 = source, 4 = grille (fiche Vishay 66963 p.1), pistes voisines reprises."""
import sys,pcbnew
b=pcbnew.LoadBoard(sys.argv[1]); m=1e6; V=lambda x,y:pcbnew.VECTOR2I(round(x*m),round(y*m)); T=lambda:list(b.GetTracks())
o=b.FindFootprintByReference('Q1')
n=pcbnew.FootprintLoad('C:/Program Files/KiCad/10.0/share/kicad/footprints/Package_SO.pretty','PowerPAK_SO-8L_Single')
n.SetFPID(pcbnew.LIB_ID('Package_SO','PowerPAK_SO-8L_Single')); n.SetPosition(o.GetPosition()+V(.285,.5)); n.SetOrientation(o.GetOrientation()); n.SetPath(o.GetPath()); n.SetSheetname(o.GetSheetname()); n.SetSheetfile(o.GetSheetfile())
for A,B in((n.Reference(),o.Reference()),(n.Value(),o.Value())):
    A.SetText(B.GetText()); A.SetAttributes(B.GetAttributes()); A.SetVisible(B.IsVisible()); A.SetLayer(B.GetLayer()); A.SetPosition(B.GetPosition()+V(.6 if A.GetText()=="Q1" else 0,0))
net={'1':'VIN_PWR','2':'VIN_PWR','3':'VIN_PWR','4':'GATE','5':'VBUS_OUT'}
b.Add(n)
for p in n.Pads():
    if p.GetNumber() in net:
        p.SetNet(b.FindNet(net[p.GetNumber()]))
        if p.GetNumber()!='4': p.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
b.Delete(o)
P={k:[p for p in n.Pads() if p.GetNumber()==k][0].GetPosition() for k in '1234'}
tab=[p for p in n.Pads() if p.GetNumber()=='5' and p.GetSize(pcbnew.F_Cu).x>3*m][0].GetPosition()
near=lambda q,x,y:abs(q.x/m-x)<.006 and abs(q.y/m-y)<.006
def efface(net,*A):
    k=0
    for t in T():
        if t.GetNetname()!=net: continue
        e=[t.GetPosition()]*2 if t.GetClass()=='PCB_VIA' else [t.GetStart(),t.GetEnd()]
        if any((near(e[0],*a) and near(e[1],*c)) or (near(e[1],*a) and near(e[0],*c)) for a,c in A): b.Delete(t); k+=1
    if k!=len(A): print('ATTENDU',len(A),'EFFACE',k,net)
def piste(net,l,w,*Q):
    for a,c in zip(Q,Q[1:]):
        t=pcbnew.PCB_TRACK(b); t.SetStart(a); t.SetEnd(c); t.SetWidth(round(w*m)); t.SetLayer(l); t.SetNet(b.FindNet(net)); b.Add(t)
def via(net,q):
    v=pcbnew.PCB_VIA(b); v.SetPosition(q); v.SetWidth(round(.6*m)); v.SetDrill(round(.3*m)); v.SetNet(b.FindNet(net)); b.Add(v)
F,B=pcbnew.F_Cu,pcbnew.B_Cu
efface('GATE',((165.985,43.19),(165.985,44.285)),((165.985,44.285),(166,44.3)),((166,44.3),(166,44.3)),((166,44.3),(166,47.15)))
g=pcbnew.VECTOR2I(P['4'].x,round(44.9*m)); via('GATE',g); piste('GATE',F,.25,P['4'],g)
e=V(166,47.15); piste('GATE',B,.25,g,pcbnew.VECTOR2I(g.x-(e.y-g.y),e.y),e)
efface('VIN_PWR',((169.795,43.19),(169.795,47.625)),((169.795,47.625),(169.49,47.93)))
efface('VBUS_OUT',((165.885,37.825),(167.89,39.83)),((165.81,37.9),(165.885,37.825)),((165.985,37.725),(167.255,37.725)),((165.3,37.9),(165.81,37.9)),((165.885,37.825),(165.985,37.725)),((165.3,37.9),(165.3,37.9)),((164.54,38.66),(165.3,37.9)))
v=V(164.9,38.3); via('VBUS_OUT',v); piste('VBUS_OUT',B,.4,V(164.54,38.66),v); piste('VBUS_OUT',F,.4,v,pcbnew.VECTOR2I(v.x+tab.y-v.y,tab.y),tab)
# zones NON remplies ici : hors du dossier projet, le .kicad_dru est ignore. Ensuite : kicad-cli pcb drc --refill-zones --save-board <carte>, puis DRC sans recalcul
pcbnew.SaveBoard(sys.argv[2],b,True)
