---
name: controllo-collisioni
description: Verifica con intersezioni booleane che fondo e coperchio del case non tocchino PCB, componenti, modem, guida di luce, pulsanti e viti. Usala dopo ogni modifica geometrica e prima di dire che il case è pronto.
---

# Controllo collisioni case ↔ PCB

1. Prerequisiti in `strumenti/`: `fps.json` aggiornato (`parse.py`), modelli 3D del PCB in `strumenti/models/`
   (da `OVMS.3dshapes`), STEP del case appena rigenerati in `../STEP/` (o nel percorso che usi).
2. Lancia da `strumenti/`:
   ```bash
   python check.py
   ```
   Ci vogliono alcuni minuti: il modello del modem è grande.
3. Leggi **tutto** l'output:
   - `collisioni: 0` è obbligatorio. Ogni riga `COLLISIONE` riporta componente, parte, volume e box: correggi il case
     o il parametro, non escludere il componente dal controllo;
   - `PCB vs fondo/coperchio compenetrazione` deve essere 0: le colonne vanno **in battuta**, non dentro il PCB;
   - per ogni vite: punta sopra il fondo del foro dell'inserto e **filetto in presa ≥ 4 mm**;
   - `zmax componenti` e margine sotto il cielo: almeno 2 mm, meglio 3 o più, per i cavetti U.FL.
4. Il controllo include la guida di luce da 3 mm e i pulsanti a riposo e sollevati di 0,5 mm. Se aggiungi parti
   mobili o minuteria, aggiungile in `check.py`.
5. Un modello 3D mancante o sostituito va scritto nel rapporto e in `LEGGIMI.md`.

Riporta: numero di collisioni, margine sotto il cielo, presa delle viti, componenti non verificati.
