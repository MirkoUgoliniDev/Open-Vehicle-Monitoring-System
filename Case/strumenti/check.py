import cadquery as cq, json, math, sys
import importlib.util
spec=importlib.util.spec_from_file_location("oc","../OVMS_case.py"); oc=importlib.util.module_from_spec(spec); spec.loader.exec_module(oc)
base=cq.importers.importStep('../STEP/OVMS_case_fondo.step').val()
lid=cq.importers.importStep('../STEP/OVMS_case_coperchio.step').val()
X0,Y0=108.0,139.02
fps=json.load(open('fps.json'))
cache={}
Z=oc.Z_PCB_TOP
def load(fn):
    if fn not in cache: cache[fn]=cq.importers.importStep('models/'+fn)
    return cache[fn]
pcb=(cq.Workplane("XY").workplane(offset=oc.Z_PCB_BOT).polyline([(0,0),(8.5,0),(10.5,2.7),(20.5,2.7),(22.5,0),(oc.PCB_W,0),(oc.PCB_W,oc.PCB_H),(0,oc.PCB_H)]).close().extrude(oc.PCB_T)
     .edges("|Z").edges(cq.selectors.BoxSelector((-1,-1,0),(1,1,50))+cq.selectors.BoxSelector((86,-1,0),(88,1,50))+cq.selectors.BoxSelector((-1,oc.PCB_H-1,0),(1,oc.PCB_H+1,50))+cq.selectors.BoxSelector((86,oc.PCB_H-1,0),(88,oc.PCB_H+1,50))).fillet(3))
for x,y in oc.HOLES: pcb=pcb.cut(oc.cyl_z(x,y,3.1,0,50))
items=[('PCB',pcb.val())]
for o in fps:
    for m in o['models']:
        fn=m[0].split('/')[-1]
        off=[float(v) for v in m[1]] if m[1] else [0,0,0]
        rot=[float(v) for v in m[2]] if m[2] else [0,0,0]
        s=load(fn)
        # KiCad: rotazione del modello con angoli negati (X, Y, Z), poi offset, poi posa del footprint
        s=s.rotate((0,0,0),(1,0,0),-rot[0]).rotate((0,0,0),(0,1,0),-rot[1]).rotate((0,0,0),(0,0,1),-rot[2])
        s=s.translate(cq.Vector(*off)).rotate((0,0,0),(0,0,1),o['rot']).translate(cq.Vector(o['x']-X0,-o['y']+Y0,Z))
        v=s.vals()
        items.append((o['ref']+('_'+fn[:12] if len(o['models'])>1 else ''), v[0] if len(v)==1 else cq.Compound.makeCompound(v)))
lx,ly=oc.LED_XY
items.append(('GUIDA_LUCE',oc.cyl_z(lx,ly,3.0,Z+oc.LED_H+0.3,oc.Z_TOP).val()))
plg,pz=oc.make_plunger()
for n,(x,y) in oc.BTN.items():
    items.append(('PULSANTE_'+n,plg.val().translate(cq.Vector(x,y,pz))))
    items.append(('PULSANTE_'+n+'_su',plg.val().translate(cq.Vector(x,y,pz+0.5))))
# viti M3x16 DIN 912: testa Ø5,5 x 3 sulla sede, gambo Ø3 attraverso PCB nell'inserto
for x,y in oc.HOLES:
    zs=Z+oc.COL_SEAT_H
    items.append(('VITE_testa',oc.cyl_z(x,y,5.5,zs,zs+3).val()))
    items.append(('VITE_gambo',oc.cyl_z(x,y,2.9,zs-16,zs).val()))
bad=0
for name,sh in items:
    for pn,part in (('fondo',base),('coperchio',lid)):
        if name.startswith('VITE') or name=='PCB': continue
        try: v=sh.intersect(part).Volume()
        except Exception as e: v=-1
        if abs(v)>0.01:
            bad+=1; b=sh.intersect(part).BoundingBox()
            print(f'COLLISIONE {name} con {pn}: {v:.2f} mm3  x{b.xmin:.1f}..{b.xmax:.1f} y{b.ymin:.1f}..{b.ymax:.1f} z{b.zmin:.1f}..{b.zmax:.1f}')
# viti: la testa non deve toccare nulla; il gambo deve finire nel foro dell'inserto
for x,y in oc.HOLES:
    zs=Z+oc.COL_SEAT_H
    print('vite in (%.1f,%.1f): punta a z %.2f, fondo foro inserto %.2f, filetto in presa %.2f mm'%(x,y,zs-16,oc.Z_PCB_BOT-oc.INS_DEPTH,oc.Z_PCB_BOT-(zs-16)))
# PCB: il piede della colonna deve appoggiare (contatto) e il PCB non deve compenetrare
for pn,part in (('fondo',base),('coperchio',lid)):
    v=pcb.val().intersect(part).Volume(); print('PCB vs',pn,'compenetrazione %.3f mm3'%v)
print('collisioni:',bad)
mx=max(sh.BoundingBox().zmax for n,sh in items if not n.startswith(('GUIDA','PULS','VITE'))); print('zmax componenti %.2f  (cielo %.2f): margine %.2f'%(mx,oc.Z_CEIL,oc.Z_CEIL-mx))
for n,sh in items:
    if sh.BoundingBox().zmax>mx-3 and not n.startswith(('GUIDA','PULS','VITE')): print('  ',n,round(sh.BoundingBox().zmax-Z,2),'sopra il PCB')
cq.Compound.makeCompound([sh for n,sh in items if not n.startswith(('GUIDA','PULS'))]).exportStep('_pcb_assemblato.step')
