"""exporte.py carte_remplie sortie.txt : ecrit la carte pour routeur.exe"""
import sys,json,subprocess,os
carte,out=sys.argv[1:3]; ici=os.path.dirname(os.path.abspath(__file__)); KP=r"C:\Program Files\KiCad\10.0\bin\python.exe"
subprocess.run([KP,ici+"/plan.py",carte,out+".json"],stderr=subprocess.DEVNULL,stdout=subprocess.DEVNULL); d=json.load(open(out+".json"))
nets=sorted({p["net"] for p in d["pads"] if p["net"] and not p["net"].startswith("unconnected")}); I={n:i for i,n in enumerate(nets)}; nb={n:sum(1 for p in d["pads"] if p["net"]==n) for n in nets}
import fnmatch,glob
NS=json.load(open(glob.glob("*.kicad_pro")[0] if len(glob.glob("*.kicad_pro"))==1 else "shield.kicad_pro",encoding="utf-8"))["net_settings"]; CL={c["name"]:c["clearance"] for c in NS["classes"]}
def ecart(n): return max([CL.get("Default",.2),.2]+[CL.get(q["netclass"],0) for q in NS["netclass_patterns"] if fnmatch.fnmatchcase(n,q["pattern"])])
import re
def genre(n): return 1 if re.match(r'(ADC|I_|Iin|Iout|Vin_|Vout_|V1|Temp|VREF)',n,re.I) else 2 if re.search(r'PWM|SPI|OLED|SCK|MOSI|CLK|UART|CAN|I2C|SCL|SDA',n) else 0
def larg(n):
    if n in("VIN_PWR","5V_ISO","5V_NUM"): return 1.
    if n=="VBUS_OUT": return .4
    if n.startswith(("3V3","5V","VREG","GND")) or n in("Vin","VOUT","VCC"): return .5
    return .25
pz={n:set() for n in nets}
for z in d["zone"]:
    if not z["rule"] and z["fill"] and z["net"] in pz: pz[z["net"]].add(z["L"])
e=d["edge"]; X=[v for q in e for v in(q[0],q[2])]; Y=[v for q in e for v in(q[1],q[3])]; x0,y0,x1,y1=min(X),min(Y),max(X),max(Y); L=["carte\t%.2f\t%.2f\t%.2f\t%.2f"%(x0,y0,x1,y1)]
for n in nets: L.append("net\t%s\t%.2f\t%d\t%d\t%d\t%d\t%.3f\t%d"%(n,larg(n),n=="GND",n=="GND_PRI",int(bool(pz[n]) and n in("GND","GND_PRI")),-1 if nb[n]<2 else 0 if pz[n] else 1 if larg(n)>.25 else 2,ecart(n)+.015,genre(n)))
for p in d["pads"]:
    if not p["L"]:
        if p["h"]: L.append("obst\t15\t0\t%.4f\t%.4f\t%.4f\t%.4f\t%.4f\t%.2f"%(p["x"],p["y"],p["x"],p["y"],p["h"]/2,.3))
        continue
    m=sum(1<<l for l in p["L"]); hx,hy=(p["bb"][2]-p["bb"][0])/2,(p["bb"][3]-p["bb"][1])/2; cx,cy=(p["bb"][2]+p["bb"][0])/2,(p["bb"][3]+p["bb"][1])/2
    g=("0\t%.4f\t%.4f\t%.4f\t%.4f\t%.4f"%(cx,cy,cx,cy,hx)) if p["shape"]==0 else ("1\t%.4f\t%.4f\t%.4f\t%.4f\t0"%(cx,cy,hx,hy))
    if p["net"] in I: L.append("pad\t%d\t%d\t%d\t%s"%(I[p["net"]],m,int(not p["h"]),g))
    else: L.append("obst\t%d\t%s\t%s"%(15 if p["h"] else m,g,"1.6" if p["r"][0]=="H" and p["h"]>2 else ".3" if p["h"] else ".2"))
for a in ((x0-5,y0-5,x0,y1+5),(x1,y0-5,x1+5,y1+5),(x0-5,y0-5,x1+5,y0),(x0-5,y1,x1+5,y1+5)): L.append("obst\t15\t1\t%.3f\t%.3f\t%.3f\t%.3f\t0\t.52"%((a[0]+a[2])/2,(a[1]+a[3])/2,(a[2]-a[0])/2,(a[3]-a[1])/2))
for z in d["ex"]: # zones d'exclusion portees par une empreinte : trous interdits seulement
    for o in z: X=[q[0] for q in o[0]]; Y=[q[1] for q in o[0]]; L.append("obst\t0\t1\t%.3f\t%.3f\t%.3f\t%.3f\t0\t0.02"%((min(X)+max(X))/2,(min(Y)+max(Y))/2,(max(X)-min(X))/2,(max(Y)-min(Y))/2))
vu=set()
for z in d["zone"]:
    if z["rule"]:
        if z["u"] in vu: continue
        vu.add(z["u"]); o=z["out"][0][0]; X=[q[0] for q in o]; Y=[q[1] for q in o]; L.append("obst\t15\t1\t%.3f\t%.3f\t%.3f\t%.3f\t0\t0.005"%((min(X)+max(X))/2,(min(Y)+max(Y))/2,(max(X)-min(X))/2,(max(Y)-min(Y))/2)); continue
    if z["net"] not in I: continue
    masse=z["net"] in("GND","GND_PRI"); souple=masse and z["L"]!=1; c=0 if masse else 1.5 if z["L"]==2 else 4
    for o in z["fill"]: L.append("zone\t%d\t%d\t%.1f\t%d\t%s"%(I[z["net"]],z["L"],c,0 if souple else 1,"\t".join(" ".join("%.4f %.4f"%tuple(q) for q in r) for r in o)))
for t in d["trk"]:
    if t["net"] in I: L.append("seg\t%d\t%d\t%.5f\t%.5f\t%.5f\t%.5f\t%.3f\t%d\t%s"%(I[t["net"]],t["L"],*t["a"],*t["b"],t["w"],int(t["w"]>=.8),t["u"]))
for v in d["via"]:
    if v["net"] in I: L.append("via\t%d\t%.5f\t%.5f\t%.3f\t%d\t%s"%(I[v["net"]],v["x"],v["y"],v["d"],0,v["u"]))
open(out,"w",encoding="utf-8").write("\n".join(L)+"\n"); print(len(nets),"nets,",len(L),"lignes")
