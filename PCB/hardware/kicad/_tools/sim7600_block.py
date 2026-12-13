# Simplified 3D model of the SIMCom SIM7600G-H LCC module for the OVMS_Modem board.
# Usage: python sim7600_block.py ../OVMS_Modem/3dmodels/SIM7600G-H_simplified.step  (needs CadQuery 2.x)
# Body 30 x 30 x 2.9 mm, centred on the footprint origin, bottom face on the board (z = 0).
# A small round dimple marks the pin 1 corner (the corner next to pad 1).
import sys, cadquery as cq
L, W, H = 30.0, 30.0, 2.9
body = cq.Workplane("XY").box(L, W, H, centered=(True, True, False)).edges("|Z").fillet(0.3)
# Pin 1 marker: 1 mm dimple, 0.2 mm deep, in the corner next to pad 1 (KiCad X -15, Y +15, which is 3D Y -15)
body = body.faces(">Z").workplane().center(-L/2 + 2.0, -W/2 + 2.0).hole(1.0, 0.2)
cq.exporters.export(body, sys.argv[1])
print("written", sys.argv[1])
