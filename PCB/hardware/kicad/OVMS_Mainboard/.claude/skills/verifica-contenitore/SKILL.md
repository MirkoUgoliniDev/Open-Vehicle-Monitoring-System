---
name: verifica-contenitore
description: Controlla l'impatto di una modifica della OVMS Mainboard sul contenitore (contorno, fori, connettori sul bordo, altezze dei componenti, scheda modem sopra JP1, LED, pigtail) e scrive cosa va cambiato in Case. Usala quando cambiano contorno, fori, connettori, componenti alti o il piazzamento sotto il modem.
---

# Verifica degli ingombri e del contenitore

Il contenitore è in `..\..\..\..\Case` (`OVMS_case.py`, `LEGGIMI.md`). **Non modificarlo da qui** salvo
richiesta esplicita dell'utente.

## 1. Misura la scheda (sola lettura)
Con uno script sul PCB e un'esportazione 3D in `_tmp_claude/`:
- contorno (Edge.Cuts) e posizione/diametro dei fori H1–H4;
- connettori sul bordo destro: riferimento, centro, fronte (X del corpo 3D), apertura, altezza;
- componente più alto di ogni zona (oggi C1, 10,5 mm massimo, nella fascia alimentazione);
- posizione del LED D11 (foro o guidaluce nel coperchio);
- scheda modem montata: quota del suo piano (mainboard + 4,3 mm zoccolo + 2,0 mm plastica + 1,6 mm
  spessore), suo contorno e componenti più alti sopra, posizione degli U.FL;
- altezza libera sotto il modem contro i componenti della mainboard sotto la sua sagoma.

Esportazione 3D:
```bash
"/c/Program Files/KiCad/10.0/bin/kicad-cli.exe" pcb export glb --subst-models \
  -o _tmp_claude/verifica_contenitore.glb OVMS_Mainboard.kicad_pcb
```

## 2. Confronta con il contenitore
Leggi `Case/LEGGIMI.md` e i parametri di `OVMS_case.py` (dimensioni della scheda, fori, aperture per J10,
J11, J9, J2, RF3, RF1, RF2, foro del LED, altezza interna). Segnala ogni differenza in mm.

## 3. Rapporto
- Tabella: elemento, valore sulla scheda, valore nel contenitore, differenza, cosa cambiare.
- Annota in `LEGGIMI.md` della scheda la sezione "Contenitore" con le modifiche necessarie.
- Se la modifica della scheda obbliga a cambiare il contenitore, dillo all'utente prima di consegnare.
