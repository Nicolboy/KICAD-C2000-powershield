"""textes.py entree sortie : textes du shield deplaces hors des pieces, etiquettes courtes pour les points de test"""
import sys,pcbnew
b=pcbnew.LoadBoard(sys.argv[1]); m=1e6; V=lambda x,y:pcbnew.VECTOR2I(round(x*m),round(y*m))
for d in list(b.GetDrawings()):
    if d.GetClass()!='PCB_TEXT': continue
    t=d.GetText()
    if t.startswith('Power Shield'): d.SetText('Power Shield C2000\nV0.2 montage main'); d.Move(V(0,4.4))
    elif t.startswith('USBC-PD'): d.Move(V(0,3.9))
    elif 'F28P551' in t: d.SetText('C2000 F28P55x'); d.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER); d.SetTextSize(V(1.4,1.4)); d.SetPosition(V(96,88.2)); q=d.GetBoundingBox(); d.Move(V(96-q.GetCenter().x/m,88.2-q.GetCenter().y/m))
    elif t.startswith('20V USB'): d.Move(V(0,2.0))
    elif t=='OLED': d.Move(V(0,2.05))
E={'TP9':('VBUS',0,2.7),'TP14':('VREF',0,-2.5),'TP4':('5V_ISO',0,-2.5),'TP7':('SDA',0,-2.7),'TP8':('SCL',0,-2.7),'TP11':('3V3\nADC',0,-3.3),'TP13':('3V3\nPWM',0,-3.3),'TP12':('3V3 LOG',0,2.6),'TP6':('3V3 HT',0,2.6),'TP10':('3V3 HV',0,2.6)}
for r,(t,dx,dy) in E.items():
    f=b.FindFootprintByReference(r); f.Value().SetVisible(False); p=f.GetPosition(); x=pcbnew.PCB_TEXT(b); x.SetText(t); x.SetLayer(pcbnew.F_SilkS); x.SetTextSize(V(.8,.8)); x.SetTextThickness(120000); x.SetPosition(V(p.x/m+dx,p.y/m+dy)); b.Add(x); q=x.GetBoundingBox(); x.Move(V(p.x/m+dx-q.GetCenter().x/m,p.y/m+dy-q.GetCenter().y/m))
pcbnew.SaveBoard(sys.argv[2],b,True)
