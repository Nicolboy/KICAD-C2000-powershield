"""schema_shield.py : H1 devient un trou sans cuivre (antenne ESP32), D43 porte sa vraie valeur. usb_pd.kicad_sch"""
import re
p='usb_pd.kicad_sch'; s=open(p,encoding='utf8',newline='').read()
def bloc(s,a):
    n=0;i=a;q=False
    while 1:
        c=s[i]
        if c=='"' and s[i-1]!='\\': q=not q
        if not q: n+=(c=='(')-(c==')')
        i+=1
        if n==0: return s[a:i]
a=s.rfind('\n\t(symbol',0,s.index('"Reference" "H1"'))+2; o=bloc(s,a); n=o.replace('Mechanical:MountingHole_Pad','Mechanical:MountingHole').replace('MountingHole_3.2mm_M3_Pad_Via','MountingHole_3.2mm_M3').replace('Mounting Hole with connection','Mounting Hole without connection')
n=re.sub(r'\r\n\t\t\(pin "1"\r\n\t\t\t\(uuid "[^"]*"\)\r\n\t\t\)','',n); s=s.replace(o,n)
L=open(r'C:\Program Files\KiCad\10.0\share\kicad\symbols\Mechanical.kicad_sym',encoding='utf8').read().replace('\r\n','\n'); y=bloc(L,L.index('(symbol "MountingHole"')).replace('(symbol "MountingHole"','(symbol "Mechanical:MountingHole"')
y='\n'.join(('\t'+l if k else l) for k,l in enumerate(y.split('\n'))).replace('\n','\r\n')
i=s.index('(symbol "Mechanical:MountingHole_Pad"'); s=s[:i]+y+'\r\n\t\t'+s[i:]
for m in re.finditer(r'\n\t\((global_label|symbol|wire|label)\b',s):
    b=bloc(s,m.start()+2)
    if re.search(r'\((at|xy) 177\.8 28\.70',b): print('RACCORD H1 retire :',b[:60].replace('\r\n',' ')); s=s.replace('\r\n\t'+b,'')
a=s.rfind('\n\t(symbol',0,s.index('"Reference" "D43"'))+2; o=bloc(s,a); print(re.findall(r'"Value" "([^"]*)"',o)); s=s.replace(o,re.sub(r'"Value" "[^"]*"','"Value" "ESDA25L"',o)); open(p,'w',encoding='utf8',newline='').write(s)
