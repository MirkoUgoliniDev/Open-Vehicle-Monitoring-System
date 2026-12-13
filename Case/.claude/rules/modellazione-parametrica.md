---
paths:
  - "OVMS_case.py"
---

# Modellazione parametrica in CadQuery

- **Una sola sorgente**: tutta la geometria nasce da `OVMS_case.py`. Niente modifiche a mano a STEP o STL,
  niente geometria "fissata" in un CAD esterno: si perderebbe alla rigenerazione successiva.
- **Parametri in testa al file**, in maiuscolo, con unità in mm e un commento che dice da dove viene il
  valore (componente del PCB, modello 3D, minuteria, regola di stampa). Niente numeri magici dentro
  `make_base()`/`make_lid()` se il valore dipende dal PCB o dalla minuteria.
- Le quote derivate (`Z_PCB_TOP`, `Z_SPLIT`, `Z_CEIL`, `X_IN0`…) si calcolano dai parametri, non si ricopiano.
- Usa gli helper esistenti (`rrect`, `box`, `cyl_z`, `cyl_x`) e la stessa logica per fondo e coperchio:
  le aperture sui bordi passano tutte da `edge_cutters()`, così fondo e coperchio restano coerenti.
- **Ordine delle operazioni**: prima le unioni (colonne, torrette, blocchi), poi tutti i tagli (fori, aperture,
  incisioni). Un'unione fatta dopo un taglio può richiudere un foro.
- Raccordi e smussi (`fillet`, `chamfer`) solo su solidi semplici e prima dei tagli complessi: se OCC fallisce
  (`BRep_API: command not done`), riduci il raggio o raccorda un pezzo più semplice, non toglierlo in silenzio.
- **Niente pareti o ponti sotto 1,2 mm** e niente fessure sotto 0,4 mm tra due solidi vicini: o si separano
  di almeno 1,5 mm o si uniscono in un solo blocco (come il blocco guide di LED/RESET/BOOT).
- Dopo ogni modifica geometrica: `rigenera-case` → `controllo-collisioni` → `anteprime`.
