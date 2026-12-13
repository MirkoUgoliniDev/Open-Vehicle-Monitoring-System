# -*- coding: utf-8 -*-
"""
OVMS Mainboard (ESP32-S3 + Waveshare SIM7600G-H) - case parametrico
CadQuery 2.x  ->  esporta STEP + STL di fondo, coperchio e pulsanti.

Sistema di riferimento (mm):
  X/Y = coordinate del PCB con origine nell'angolo in basso a sinistra del
        contorno (KiCad X 108,00 / Y 139,02); Y verso il bordo alto (Edge.Cuts Y 40,5).
  Z   = 0 sotto il fondo del case.
Tutte le posizioni sono ricavate da OVMS_Mainboard.kicad_pcb (rev. 12-12-2026: modem OVMS_Modem su JP1, LED D11 in fila con S1/S2)
e dai modelli 3D dei componenti (vedi LEGGIMI.md).
"""
import cadquery as cq
import math, os, sys

OUT = sys.argv[1] if len(sys.argv) > 1 else "out"
os.makedirs(OUT, exist_ok=True)

# ----------------------------------------------------------------- PCB
PCB_W, PCB_H, PCB_T = 87.05, 117.22, 1.6
PCB_R = 3.0
HOLES = [(4.0, 4.0), (83.05, 4.0), (4.0, 113.22), (83.05, 113.22)]   # H3 H4 H1 H2 (fori 3,1 mm)
SD_NOTCH = [(8.5, 0.0), (10.5, 2.7), (20.5, 2.7), (22.5, 0.0)]      # rientro microSD

# ----------------------------------------------------------------- parametri case
WALL      = 2.5     # spessore pareti
FLOOR     = 2.5     # spessore fondo
TOP       = 2.5     # spessore cielo coperchio
GAP       = 0.5     # gioco PCB-parete lato connettori (destra) e microSD (basso)
GAP_AIR   = 2.0     # gioco lato sinistro e alto: canale d'aria sotto->sopra il PCB
CORNER_R  = 4.0     # raggio spigoli verticali esterni
EDGE_R    = 1.5     # raccordo spigoli superiori coperchio / inferiori fondo
STANDOFF  = 6.0     # altezza torrette (fondo interno -> faccia inferiore PCB)
HEADROOM  = 19.0    # spazio libero sopra il PCB (modem su strip 8,5 mm + U.FL)
SPLIT     = 6.5     # linea di divisione sopra il PCB = asse dei connettori SMA

# inserti a caldo M3 (es. Ruthex RX-M3x5.7 / CNC Kitchen M3x5.7)
INS_D     = 4.0     # foro per l'inserto
INS_DEPTH = 7.0     # profondita foro (inserto 5,7 + 1,3 di sfogo)
BOSS_D    = 8.5     # diametro torretta
# Fissaggio: niente distanziali. Il coperchio ha 4 colonne che scendono in battuta sul PCB;
# una vite M3x16 DIN 912 entra dall'alto, molto incassata, attraversa colonna e PCB e stringe
# nell'inserto del fondo: chiude il case e blocca il PCB tra colonna e torretta.
COL_FOOT_D = 7.0    # piede della colonna che preme sul PCB (entro il keep-out r 3,5 del foro)
COL_SEAT_H = 10.0   # spessore pieno sopra il PCB su cui appoggia la testa (oltre RF2 e J10)
COL_D      = 10.0   # colonna sopra la sede della testa
SCREW_D    = 3.4    # foro passante M3
HEAD_BORE  = 6.6    # alloggio testa DIN 912 M3 (Ø 5,5) + chiave a brugola 2,5
LID_GAP    = 0.2    # luce tra coperchio e fondo sulla linea di divisione: il serraggio va sul PCB
LIP_T, LIP_H, LIP_CLR = 1.2, 3.0, 0.15            # battuta coperchio/fondo

# derivate
Z_PCB_BOT = FLOOR + STANDOFF
Z_PCB_TOP = Z_PCB_BOT + PCB_T
Z_SPLIT   = Z_PCB_TOP + SPLIT
Z_CEIL    = Z_PCB_TOP + HEADROOM
Z_TOP     = Z_CEIL + TOP
X_IN0, X_IN1 = -GAP_AIR, PCB_W + GAP
Y_IN0, Y_IN1 = -GAP, PCB_H + GAP_AIR
X_OUT0, X_OUT1 = X_IN0 - WALL, X_IN1 + WALL
Y_OUT0, Y_OUT1 = Y_IN0 - WALL, Y_IN1 + WALL
OUT_W, OUT_H = X_OUT1 - X_OUT0, Y_OUT1 - Y_OUT0
CX, CY = (X_OUT0 + X_OUT1) / 2, (Y_OUT0 + Y_OUT1) / 2
IN_W, IN_H = X_IN1 - X_IN0, Y_IN1 - Y_IN0
IN_R = max(CORNER_R - WALL, 0.8)

def rrect(w, h, r, z0, z1, cx=CX, cy=CY):
    return (cq.Workplane("XY").workplane(offset=z0).center(cx, cy)
            .rect(w, h).extrude(z1 - z0).edges("|Z").fillet(r))

def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))

def cyl_z(x, y, d, z0, z1):
    return cq.Workplane("XY").workplane(offset=z0).center(x, y).circle(d / 2).extrude(z1 - z0)

def cyl_x(y, z, d, x0, x1):
    return cq.Workplane("YZ").workplane(offset=x0).center(y, z).circle(d / 2).extrude(x1 - x0)

# ----------------------------------------------------------------- aperture sui bordi
# Lato destro (X+): rilevate dai modelli 3D (faccia frontale dei connettori)
RJ = {"CAN3 (J11)": (81.67, 95.87), "CAN2 (J9)": (62.97, 77.17), "CAN1 (J2)": (44.27, 58.47)}
RJ_H = 13.25
RJ_CLR = 0.5
J10_Y, J10_H = (99.54, 109.20), 5.32
J10_CLR = 0.6
SMA = {"WIFI (RF3)": 36.72, "GPS (RF1)": 24.37, "LTE (RF2)": 12.02}  # asse Y
SMA_Z = 6.5          # asse sopra il PCB
SMA_HOLE = 6.9
SMA_CB_D, SMA_CB_DEPTH = 10.5, 1.3    # lamatura esterna per il dado dell'antenna
# Lato inferiore (Y-): microSD J7 (centro X 16,0) e pulsanti S1/S2
SD_X = 16.0
SD_WIN_W = 18.0
SD_WIN_Z0, SD_WIN_Z1 = -1.4, 5.0      # rispetto al piano superiore del PCB
BTN = {"RESET": (39.25, 4.77), "BOOT": (45.75, 4.77)}
BTN_TOP = 1.54                         # altezza attuatore TL3342 sul PCB
# appoggi centrali (lontani >4,5 mm da pin THT e via)
SUPPORTS = [(20.0, 67.0), (73.0, 80.0), (51.0, 96.0)]
# LED RGB di stato D11 (WS2812B-2020, 2 x 2 x 0,84 mm) accanto a S1: guida di luce cilindrica
LED_XY   = (32.75, 4.77)     # D11 sulla linea di S1/S2, passo 6,5 mm
LED_H    = 0.84
LP_BORE  = 3.2      # foro per guida di luce da 3,0 mm (i fori stampati chiudono di 0,1-0,15 mm)
LP_OD_LOW = 4.4     # tubo opaco sotto il blocco guide (parete 0,6, scende fino al LED)
LP_GAP   = 0.45     # luce tra bordo del tubo e faccia del LED

def edge_cutters():
    cs = []
    xw0, xw1 = X_IN1 - LIP_T - 1.0, X_OUT1 + 1.0
    for _, (y0, y1) in RJ.items():
        cs.append(box(xw0, xw1, y0 - RJ_CLR, y1 + RJ_CLR, Z_PCB_TOP - 0.3, Z_PCB_TOP + RJ_H + RJ_CLR))
    # Micro-Fit: apertura prolungata fino alla linea di divisione (niente ponticelli sottili)
    cs.append(box(xw0, xw1, J10_Y[0] - J10_CLR, J10_Y[1] + J10_CLR, Z_PCB_TOP - 0.3, Z_SPLIT + 0.01))
    for _, y in SMA.items():
        cs.append(cyl_x(y, Z_PCB_TOP + SMA_Z, SMA_HOLE, xw0, xw1))
        cs.append(cyl_x(y, Z_PCB_TOP + SMA_Z, SMA_CB_D, X_OUT1 - SMA_CB_DEPTH, X_OUT1 + 1))
    # microSD: finestra per inserire/espellere la scheda (push-push)
    cs.append(box(SD_X - SD_WIN_W / 2, SD_X + SD_WIN_W / 2, Y_OUT0 - 1, Y_IN0 + LIP_T + 1,
                  Z_PCB_TOP + SD_WIN_Z0, Z_PCB_TOP + SD_WIN_Z1)
              .edges("|Y").fillet(1.5))
    return cs

def vent_cutters(z0, z1):
    """Feritoie su lato sinistro e lato alto (lontane dai connettori)."""
    cs = []
    for y in [15 + i * 4.5 for i in range(19)]:          # lato sinistro
        cs.append(box(X_OUT0 - 1, X_IN0 + 1, y - 1.0, y + 1.0, z0, z1).edges("|X").fillet(0.95))
    for x in [14 + i * 4.5 for i in range(13)]:          # lato alto
        cs.append(box(x - 1.0, x + 1.0, Y_IN1 - 1, Y_OUT1 + 1, z0, z1).edges("|Y").fillet(0.95))
    return cs

# ================================================================= FONDO
def make_base():
    outer = rrect(OUT_W, OUT_H, CORNER_R, 0, Z_SPLIT)
    outer = outer.faces("<Z").edges().fillet(EDGE_R)
    inner = rrect(IN_W, IN_H, IN_R, FLOOR, Z_SPLIT + 1, cx=(X_IN0 + X_IN1) / 2, cy=(Y_IN0 + Y_IN1) / 2)
    base = outer.cut(inner)
    # battuta: sede interna per la gonna del coperchio
    reb = rrect(IN_W + 2 * LIP_T, IN_H + 2 * LIP_T, IN_R + LIP_T, Z_SPLIT - LIP_H, Z_SPLIT + 1,
                cx=(X_IN0 + X_IN1) / 2, cy=(Y_IN0 + Y_IN1) / 2)
    base = base.cut(reb)
    # torrette con nervature verso gli angoli
    for (x, y) in HOLES:
        base = base.union(cyl_z(x, y, BOSS_D, FLOOR - 0.01, Z_PCB_BOT))
        sx = -1 if x < PCB_W / 2 else 1
        sy = -1 if y < PCB_H / 2 else 1
        xe = X_IN0 if sx < 0 else X_IN1
        ye = Y_IN0 if sy < 0 else Y_IN1
        rib_h = Z_PCB_BOT - 1.0
        base = base.union(box(min(x, xe), max(x, xe), y - 0.8, y + 0.8, FLOOR - 0.01, rib_h))
        base = base.union(box(x - 0.8, x + 0.8, min(y, ye), max(y, ye), FLOOR - 0.01, rib_h))
    for (x, y) in HOLES:
        base = base.cut(cyl_z(x, y, INS_D, Z_PCB_BOT - INS_DEPTH, Z_PCB_BOT + 1))
        base = base.cut(cyl_z(x, y, INS_D + 0.6, Z_PCB_BOT - 0.6, Z_PCB_BOT + 1))   # invito inserto
    # appoggi centrali sotto il PCB (0,3 mm di luce: limitano la flessione da vibrazioni)
    for (x, y) in SUPPORTS:
        base = base.union(cyl_z(x, y, 7.0, FLOOR - 0.01, FLOOR + 1.5).faces(">Z").chamfer(1.0))
        base = base.union(cyl_z(x, y, 4.5, FLOOR - 0.01, Z_PCB_BOT - 0.3))
    # alette di fissaggio in auto (asole per M4 o fascette)
    for x in (22.0, 65.0):   # alette
        for side in (-1, 1):
            y_edge = Y_OUT0 if side < 0 else Y_OUT1
            ear = (cq.Workplane("XY").center(x, y_edge + side * 5.0).rect(18, 10 + 2 * CORNER_R)
                   .extrude(3.5).edges("|Z").fillet(3.9))
            ear = ear.cut(cq.Workplane("XY").center(x, y_edge + side * 6.0).slot2D(9.0, 4.5, 0).extrude(10))
            base = base.union(ear)
    # aperture connettori e feritoie
    for c in edge_cutters():
        base = base.cut(c)
    for c in vent_cutters(FLOOR + 1.0, Z_PCB_BOT - 0.6):
        base = base.cut(c)
    # incisione sotto il fondo
    txt = (cq.Workplane("XY").workplane(offset=0).center(CX, CY)
           .text("OVMS  ESP32-S3 / 4G", 6, -0.6, kind="bold", halign="center", valign="center")
           .mirror("YZ", basePointVector=(CX, 0, 0)))
    base = base.cut(txt.translate((0, 6, 0.6)))
    txt2 = (cq.Workplane("XY").center(CX, CY).text("4 viti M3x16 DIN 912 dal coperchio negli inserti", 3.2, -0.6,
            halign="center", valign="center").mirror("YZ", basePointVector=(CX, 0, 0)))
    base = base.cut(txt2.translate((0, -6, 0.6)))
    return base

# ================================================================= COPERCHIO
PLG_D, PLG_GUIDE_ID, PLG_GUIDE_OD = 3.6, 4.1, 6.4
PLG_FLANGE_D, PLG_FLANGE_T = 5.0, 1.2
PLG_GUIDE_Z0 = Z_PCB_TOP + 9.0          # fondo dei tubi-guida

def make_lid():
    lid = rrect(OUT_W, OUT_H, CORNER_R, Z_SPLIT + LID_GAP, Z_TOP)
    lid = lid.faces(">Z").edges().fillet(EDGE_R)
    lid = lid.cut(rrect(IN_W, IN_H, IN_R, Z_SPLIT - 1, Z_CEIL,
                        cx=(X_IN0 + X_IN1) / 2, cy=(Y_IN0 + Y_IN1) / 2))
    # gonna di centraggio (entra nella battuta del fondo)
    skirt_o = rrect(IN_W + 2 * (LIP_T - LIP_CLR), IN_H + 2 * (LIP_T - LIP_CLR), IN_R + LIP_T - LIP_CLR,
                    Z_SPLIT - LIP_H + 0.2, Z_SPLIT + 0.01, cx=(X_IN0 + X_IN1) / 2, cy=(Y_IN0 + Y_IN1) / 2)
    skirt_i = rrect(IN_W, IN_H, IN_R, Z_SPLIT - LIP_H, Z_SPLIT + 0.5,
                    cx=(X_IN0 + X_IN1) / 2, cy=(Y_IN0 + Y_IN1) / 2)
    lid = lid.union(skirt_o.cut(skirt_i))
    # colonne di serraggio: piede in battuta sul PCB, testa della vite molto incassata
    z_seat = Z_PCB_TOP + COL_SEAT_H
    for (x, y) in HOLES:
        lid = lid.union(cyl_z(x, y, COL_FOOT_D, Z_PCB_TOP, z_seat + 0.01))
        lid = lid.union(cq.Workplane("XY").workplane(offset=z_seat).center(x, y).circle(COL_FOOT_D / 2)
                        .workplane(offset=1.5).circle(COL_D / 2).loft(combine=True))
        lid = lid.union(cyl_z(x, y, COL_D, z_seat + 1.49, Z_CEIL + 0.01))
    for (x, y) in HOLES:
        lid = lid.cut(cyl_z(x, y, SCREW_D, Z_PCB_TOP - 1, Z_TOP + 1))
        lid = lid.cut(cyl_z(x, y, HEAD_BORE, z_seat, Z_TOP + 1))
        lid = lid.cut(cq.Workplane("XY").workplane(offset=Z_TOP - 0.8).center(x, y).circle(HEAD_BORE / 2)
                      .workplane(offset=0.81).circle(HEAD_BORE / 2 + 0.8).loft(combine=True))   # smusso
    # blocco unico di guide per LED + RESET + BOOT (i tre tubi separati si toccherebbero a passo 6,5)
    lx, ly = LED_XY
    xs = [lx] + [p[0] for p in BTN.values()]
    blk = box(min(xs), max(xs), ly - PLG_GUIDE_OD / 2, ly + PLG_GUIDE_OD / 2, PLG_GUIDE_Z0, Z_CEIL + 0.01)
    for x in xs:
        blk = blk.union(cyl_z(x, ly, PLG_GUIDE_OD, PLG_GUIDE_Z0, Z_CEIL + 0.01))
    lid = lid.union(blk)
    # tubo opaco del LED sotto il blocco, fino a 0,45 mm dalla faccia del LED
    z_lp0 = Z_PCB_TOP + LED_H + LP_GAP
    lid = lid.union(cyl_z(lx, ly, LP_OD_LOW, z_lp0, PLG_GUIDE_Z0 + 0.01))
    lid = lid.cut(cyl_z(lx, ly, LP_BORE, z_lp0 - 1, Z_TOP + 1))
    lid = lid.cut(cq.Workplane("XY").workplane(offset=Z_TOP - 0.4).center(lx, ly).circle(LP_BORE / 2)
                  .workplane(offset=0.41).circle(LP_BORE / 2 + 0.4).loft(combine=True))   # invito
    for name, (x, y) in BTN.items():
        lid = lid.cut(cyl_z(x, y, PLG_GUIDE_ID, PLG_GUIDE_Z0 - 1, Z_TOP + 1))
        lid = lid.cut(cyl_z(x, y, PLG_GUIDE_ID + 2.6, Z_TOP - 0.6, Z_TOP + 1))      # svasatura anti-pressione accidentale
    # aperture e feritoie (alte, effetto camino)
    for c in edge_cutters():
        lid = lid.cut(c)
    for c in vent_cutters(Z_CEIL - 9.0, Z_CEIL - 2.0):
        lid = lid.cut(c)
    # incisioni sul cielo
    def engrave(t, size, x, y, halign="center", rot=0, depth=0.5, kind="regular"):
        w = (cq.Workplane("XY").workplane(offset=Z_TOP).center(x, y)
             .transformed(rotate=(0, 0, rot))
             .text(t, size, -depth, kind=kind, halign=halign, valign="center"))
        return w
    cuts = [engrave("OVMS", 12, 32.0, 72.0, kind="bold", depth=0.6),
            engrave("Open Vehicle Monitoring System", 3.6, 32.0, 61.0),
            engrave("ESP32-S3  |  LTE Cat-4  |  GNSS", 3.0, 32.0, 55.5)]
    lab_x = X_OUT1 - 3.0
    labels = {"12V": 104.37, "CAN3": 88.77, "CAN2": 70.07, "CAN1": 51.37, "WIFI": 36.72, "GPS": 24.37, "LTE": 12.02}
    for t, y in labels.items():
        cuts.append(engrave(t, 3.4, lab_x, y, halign="right", kind="bold"))
        cuts.append(cq.Workplane("XY").workplane(offset=Z_TOP).center(lab_x + 1.4, y)
                    .polygon(3, 2.6).extrude(-0.5))   # freccia verso il connettore
    cuts.append(engrave("LED", 2.4, 32.75, 10.0, kind="bold"))
    cuts.append(engrave("RESET", 2.4, 39.25, 13.6, kind="bold"))
    cuts.append(engrave("BOOT", 2.4, 45.75, 10.0, kind="bold"))
    cuts.append(engrave("microSD", 3.0, SD_X, 3.0, kind="bold"))
    for c in cuts:
        lid = lid.cut(c)
    return lid

# ================================================================= PULSANTI (2 pz)
def make_plunger():
    z_bot = Z_PCB_TOP + BTN_TOP + 0.1        # appoggia sull'attuatore
    z_top = Z_TOP - 0.6                       # filo con il fondo della svasatura
    p = cyl_z(0, 0, PLG_FLANGE_D, 0, PLG_FLANGE_T)
    p = p.union(cyl_z(0, 0, PLG_D, 0, z_top - z_bot))
    p = p.faces(">Z").edges().fillet(0.8)
    return p, z_bot

if __name__ == "__main__":
    base = make_base()
    lid = make_lid()
    plunger, plg_z = make_plunger()
    cq.exporters.export(base, f"{OUT}/OVMS_case_fondo.step")
    cq.exporters.export(lid, f"{OUT}/OVMS_case_coperchio.step")
    cq.exporters.export(plunger, f"{OUT}/OVMS_case_pulsante.step")
    cq.exporters.export(base, f"{OUT}/OVMS_case_fondo.stl", tolerance=0.02, angularTolerance=0.15)
    # coperchio capovolto per la stampa (cielo sul piatto)
    lid_print = lid.rotate((0, 0, 0), (1, 0, 0), 180).translate((0, 0, Z_TOP))
    cq.exporters.export(lid_print, f"{OUT}/OVMS_case_coperchio.stl", tolerance=0.02, angularTolerance=0.15)
    cq.exporters.export(plunger, f"{OUT}/OVMS_case_pulsante_x2.stl", tolerance=0.01, angularTolerance=0.1)
    asm = cq.Assembly(name="OVMS_case")
    asm.add(base, name="fondo", color=cq.Color(0.15, 0.16, 0.18))
    asm.add(lid, name="coperchio", color=cq.Color(0.22, 0.24, 0.27, 0.6))
    for n, (x, y) in BTN.items():
        asm.add(plunger, name="pulsante_" + n, loc=cq.Location((x, y, plg_z)), color=cq.Color(0.9, 0.35, 0.1))
    asm.save(f"{OUT}/OVMS_case_assieme.step")
    bb = base.union(lid).val().BoundingBox()
    print("Ingombro case (senza alette): %.1f x %.1f x %.1f mm" % (OUT_W, OUT_H, Z_TOP))
    print("Ingombro totale: %.1f x %.1f x %.1f" % (bb.xlen, bb.ylen, bb.zlen))
    print("Z PCB top %.2f, split %.2f, ceil %.2f, top %.2f, pulsante L %.2f" % (Z_PCB_TOP, Z_SPLIT, Z_CEIL, Z_TOP, Z_TOP-0.6-plg_z))
