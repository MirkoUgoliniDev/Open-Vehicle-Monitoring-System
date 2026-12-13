import cadquery as cq, vtk, sys, math
import importlib.util
spec=importlib.util.spec_from_file_location("oc","../OVMS_case.py"); oc=importlib.util.module_from_spec(spec); spec.loader.exec_module(oc)
OUT=sys.argv[1]
base=cq.importers.importStep('../STEP/OVMS_case_fondo.step').val()
lid=cq.importers.importStep('../STEP/OVMS_case_coperchio.step').val()
plg=cq.importers.importStep('../STEP/OVMS_case_pulsante.step').val()
pcbc=cq.importers.importStep('_pcb_assemblato.step').val()
sols=pcbc.Solids()
pcb_board=max(sols,key=lambda s:s.BoundingBox().xlen*s.BoundingBox().ylen*(1 if s.BoundingBox().zlen<1.7 else 0))
def actor(shape,color,op=1.0,tol=0.08):
    pd=shape.toVtkPolyData(tol,0.3,normals=True)
    m=vtk.vtkPolyDataMapper(); m.SetInputData(pd)
    a=vtk.vtkActor(); a.SetMapper(m)
    p=a.GetProperty(); p.SetColor(*color); p.SetOpacity(op); p.SetSpecular(0.25); p.SetSpecularPower(25)
    p.SetInterpolationToPhong()
    return a
def comp_actors(dz=0):
    acts=[]
    for s in sols:
        bb=s.BoundingBox()
        if (abs(bb.xlen-5.5)<0.05 and abs(bb.zlen-3)<0.05) or (abs(bb.xlen-2.9)<0.05 and abs(bb.zlen-16)<0.05): continue   # viti
        if s is pcb_board: c=(0.05,0.35,0.15)
        elif bb.zlen>8 and bb.xlen>30: c=(0.10,0.30,0.55)   # modem
        else: c=(0.72,0.72,0.74)
        acts.append(actor(s.translate(cq.Vector(0,0,dz)),c,tol=0.15))
    return acts
CASE=(0.16,0.17,0.19); LID=(0.20,0.22,0.25); ORANGE=(0.95,0.45,0.1)
def plungers(dz=0):
    z=oc.Z_PCB_TOP+oc.BTN_TOP+0.1
    return [actor(plg.translate(cq.Vector(x,y,z+dz)),ORANGE) for x,y in oc.BTN.values()]
def render(acts,fname,az,el,zoom=1.0,size=(1600,1200),focal=None,title=None):
    ren=vtk.vtkRenderer(); ren.SetBackground(0.97,0.97,0.98); ren.SetBackground2(0.80,0.84,0.90); ren.GradientBackgroundOn()
    for a in acts: ren.AddActor(a)
    rw=vtk.vtkRenderWindow(); rw.SetOffScreenRendering(1); rw.AddRenderer(ren); rw.SetSize(*size); rw.SetMultiSamples(8)
    lk=vtk.vtkLightKit(); lk.AddLightsToRenderer(ren)
    cam=ren.GetActiveCamera(); ren.ResetCamera()
    c=cam.GetFocalPoint() if focal is None else focal
    cam.SetFocalPoint(*c); cam.SetPosition(c[0]+300*math.cos(math.radians(el))*math.cos(math.radians(az)), c[1]+300*math.cos(math.radians(el))*math.sin(math.radians(az)), c[2]+300*math.sin(math.radians(el)))
    cam.SetViewUp(0,0,1); ren.ResetCamera(); cam.Zoom(zoom)
    if title:
        t=vtk.vtkTextActor(); t.SetInput(title); t.GetTextProperty().SetFontSize(30); t.GetTextProperty().SetColor(0.1,0.1,0.15); t.SetPosition(25,size[1]-55); ren.AddActor2D(t)
    rw.Render()
    w=vtk.vtkWindowToImageFilter(); w.SetInput(rw); w.Update()
    p=vtk.vtkPNGWriter(); p.SetFileName(f'{OUT}/{fname}'); p.SetInputConnection(w.GetOutputPort()); p.Write(); print(fname)
which=sys.argv[2:] or ['1','2','3','4','5','6','7','8']
if '1' in which: render([actor(base,CASE),actor(lid,LID)]+plungers()+comp_actors(),'anteprima_1_chiuso_connettori.png',-25,28,1.25,title='OVMS case - lato connettori (12V, CAN1/CAN2/CAN3, WIFI/GPS/LTE)')
if '2' in which: render([actor(base,CASE),actor(lid,LID)]+plungers()+comp_actors(),'anteprima_2_chiuso_microSD.png',-120,22,1.25,title='OVMS case - lato microSD, feritoie, LED e pulsanti RESET/BOOT')
if '3' in which: render([actor(base,CASE),actor(lid.translate(cq.Vector(0,0,45)),LID)]+plungers(45)+comp_actors(),'anteprima_3_esploso.png',-55,25,1.1,title='Esploso: fondo con torrette e inserti M3, PCB, coperchio con colonne di serraggio')
if '4' in which: render([actor(base,CASE)],'anteprima_4_fondo.png',-60,50,1.25,title='Fondo: torrette per inserti a caldo M3, nervature, appoggi centrali, alette di fissaggio')
if '5' in which: render([actor(lid.rotate((0,0,0),(1,0,0),180),LID)],'anteprima_5_coperchio_interno.png',-60,50,1.25,title='Coperchio (interno): colonne di serraggio, blocco guide LED/RESET/BOOT, gonna di centraggio')
if '6' in which:
    cut=cq.Solid.makeBox(200,200,100,cq.Vector(-50,oc.SMA['GPS (RF1)'],-10))
    render([actor(base.cut(cut),CASE),actor(lid.cut(cut),LID)]+[actor(s.cut(cut),(0.6,0.6,0.62),tol=0.15) for s in sols if s.BoundingBox().ymax>oc.SMA['GPS (RF1)']],'anteprima_6_sezione.png',90,8,1.3,title='Sezione sull asse dell SMA GPS: linea di divisione, battuta, altezze')

if '7' in which:
    cut=cq.Solid.makeBox(200,200,100,cq.Vector(-50,-194.7,-10))
    lp=oc.cyl_z(oc.LED_XY[0],oc.LED_XY[1],3.0,oc.Z_PCB_TOP+oc.LED_H+0.3,oc.Z_TOP).val()
    acts=[actor(base.cut(cut),CASE),actor(lid.cut(cut),LID),actor(lp.cut(cut),(0.75,0.9,1.0),0.75)]
    acts+=[actor(plg.translate(cq.Vector(x,y,oc.Z_PCB_TOP+oc.BTN_TOP+0.1)).cut(cut),ORANGE) for x,y in oc.BTN.values()]
    acts+=[actor(s,(0.05,0.35,0.15) if s is pcb_board else (0.72,0.72,0.74),tol=0.1) for s in sols if s.BoundingBox().ymin<25 and s.BoundingBox().xmin<60]
    render(acts,'anteprima_7_sezione_LED_pulsanti.png',-90,12,3.2,focal=(38,5,20),title='Sezione su LED e pulsanti: LED in fila con RESET e BOOT, foro 3,2 mm per guida di luce da 3 mm')

if '8' in which:
    y0=oc.HOLES[0][1]
    cut=cq.Solid.makeBox(200,200,100,cq.Vector(-50,y0-200,-10))
    acts=[actor(base.cut(cut),CASE),actor(lid.cut(cut),LID)]
    zs=oc.Z_PCB_TOP+oc.COL_SEAT_H
    for x,y in oc.HOLES[:2]:
        scr=oc.cyl_z(x,y,5.5,zs,zs+3).union(oc.cyl_z(x,y,3.0,zs-16,zs)).cut(oc.cyl_z(x,y,2.5,zs+1,zs+3.1)).val()
        acts.append(actor(scr.cut(cut),(0.75,0.75,0.78)))
        ins=oc.cyl_z(x,y,4.6,oc.Z_PCB_BOT-5.7,oc.Z_PCB_BOT).cut(oc.cyl_z(x,y,3.0,0,40)).val()
        acts.append(actor(ins.cut(cut),(0.85,0.65,0.25)))
    acts+=[actor(s.cut(cut),(0.05,0.35,0.15) if s is pcb_board else (0.72,0.72,0.74),tol=0.12) for s in sols if s.BoundingBox().ymax>y0 and s.BoundingBox().ymin<y0+30]
    render(acts,'anteprima_8_sezione_fissaggio.png',-90,6,1.35,title='Sezione sulle viti: colonna del coperchio in battuta sul PCB, vite M3x16 nell inserto del fondo')
