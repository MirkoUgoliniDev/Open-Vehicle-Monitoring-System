import json,math
exec(open('parse.py').read().split('out=[]')[0].replace('s=open(sys.argv[1]).read()','s=open(sys.argv[1] if len(sys.argv)>1 else "../../PCB/hardware/kicad/OVMS_Mainboard/OVMS_Mainboard.kicad_pcb").read()'))
X0,Y0=108.0,139.02
pts=[]
for fp in find(root,'footprint'):
    at=find(fp,'at')[0]; x,y=float(at[1]),float(at[2]); r=float(at[3]) if len(at)>3 else 0
    th=math.radians(-r)
    for pd in find(fp,'pad'):
        if pd[2] in ('thru_hole','np_thru_hole'):
            a=find(pd,'at')[0];px,py=float(a[1]),float(a[2])
            gx=x+px*math.cos(th)-py*math.sin(th); gy=y+px*math.sin(th)+py*math.cos(th)
            pts.append((round(gx-X0,2),round(Y0-gy,2)))
# vias too
for v in find(root,'via'):
    a=find(v,'at')[0]; pts.append((round(float(a[1])-X0,2),round(Y0-float(a[2]),2)))
json.dump(pts,open('tht.json','w'))
print(len(pts))
best=[]
for gx in range(10,80,1):
  for gy in range(15,90,1):
    d=min(math.hypot(gx-a,gy-b) for a,b in pts)
    best.append((d,gx,gy))
best.sort(reverse=True); print(best[:30])
