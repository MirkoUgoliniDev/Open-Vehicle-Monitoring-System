---
paths:
  - "OVMS_case.py"
  - "strumenti/**"
---

# Allineamento con il PCB KiCad

- **Fonte di verità**: `..\PCB\hardware\kicad\OVMS_Mainboard\OVMS_Mainboard.kicad_pcb` e i suoi
  modelli in `OVMS.3dshapes\`. Non usare posizioni prese da documenti, handoff o messaggi senza
  rileggerle dal file del PCB.
- Conversione coordinate: **X = X_kicad − 108,00**, **Y = 139,02 − Y_kicad** (origine in basso a
  sinistra del contorno). Se il contorno `Edge.Cuts` cambia origine, aggiorna la conversione in `check.py`,
  `render.py`, `tht.py` e in `CLAUDE.md`.
- Le aperture si ricavano dalla **faccia frontale del modello 3D** del connettore (sezione del solido vicino
  al bordo), con gioco di +0,5 mm per lato. Il courtyard del footprint non basta: spesso include pin e pioli.
- I modelli 3D si posizionano come fa KiCad: rotazione del modello con angoli **negati** (X, Y, Z), poi
  `offset`, poi rotazione e posizione del footprint, con z = 0 sulla faccia superiore del PCB.
- Quando nel PCB cambia un componente sul bordo, un foro di fissaggio, il LED, i pulsanti o il modem,
  rigenera `strumenti/fps.json` con `parse.py` e ricontrolla **tutte** le costanti collegate in `OVMS_case.py`.
- Gli appoggi sotto il PCB (`SUPPORTS`) devono stare a più di 4,5 mm da ogni pin THT e via: ricalcolali con
  `tht.py` dopo ogni modifica del tracciato.
- Modello mancante (es. LED con solo `.wrl`): crea un solido sostitutivo con l'ingombro del datasheet e
  scrivilo in `LEGGIMI.md`. Non saltare il componente nel controllo.
