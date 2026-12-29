"""importe.py carte export.txt resultat.res sortie : remet les pistes du routeur dans la carte"""
import sys,pcbnew
b=pcbnew.LoadBoard(sys.argv[1]); N={p.GetNetname():p.GetNetCode() for f in b.GetFootprints() for p in f.Pads()}; U=lambda v:round(float(v)*1e6); V=lambda x,y:pcbnew.VECTOR2I(U(x),U(y)); LAY=[pcbnew.F_Cu,pcbnew.In1_Cu,pcbnew.In2_Cu,pcbnew.B_Cu]; mob=set()
for l in open(sys.argv[2],encoding="utf-8"):
    t=l.rstrip("\n").split("\t")
    if t[0]=="seg" and t[8]=="0": mob.add(t[9])
    if t[0]=="via" and t[5]=="0": mob.add(t[6])
R=[l.rstrip("\n").split("\t") for l in open(sys.argv[3],encoding="utf-8")]; sup={t[1] for t in R if t[0]=='del'}; R=[t for t in R if t[0]!='del']; garde={t[-1] for t in R if t[-1]}
for t in list(b.GetTracks()):
    u=t.m_Uuid.AsString()
    if u in mob and u not in garde or u in sup: b.Delete(t)
k=0
for t in R:
    if t[-1]: continue
    k+=1
    if t[0]=="via": v=pcbnew.PCB_VIA(b); v.SetPosition(V(t[2],t[3])); v.SetWidth(U(t[4])); v.SetDrill(300000); v.SetNetCode(N[t[1]]); b.Add(v)
    else: s=pcbnew.PCB_TRACK(b); s.SetStart(V(t[3],t[4])); s.SetEnd(V(t[5],t[6])); s.SetWidth(U(t[7])); s.SetLayer(LAY[int(t[2])]); s.SetNetCode(N[t[1]]); b.Add(s)
pcbnew.SaveBoard(sys.argv[4],b,True); print(k,"elements ajoutes")
