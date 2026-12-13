---
paths:
  - "*.kicad_pcb"
---

# Scheda pulita

- Sulla scheda di lavoro non devono restare disegni di riferimento: niente rame, serigrafia o fori della
  v3.3 originale sui livelli `User.1`–`User.9` (sono stati tolti l'8/12/2026: circa 23.700 elementi),
  niente livelli rinominati "Originale: …", immagini, testi di appoggio, quote provvisorie, footprint o
  piste di prova.
- Se serve un riferimento per lavorare, mettilo in una **copia** dentro `_tmp_claude/`, non nel file
  principale. Se lo aggiungi temporaneamente, toglilo prima di consegnare.
- Nessun file di prova nella cartella principale (`_probe*`, `_t1*`, `*.glb` temporanei, immagini di
  lavoro): vanno in `_tmp_claude/`. Prima di cancellare file che non hai creato tu, chiedi all'utente.
- Prima di consegnare conta gli elementi grafici sui livelli User.* e Dwgs/Cmts/Eco: devono essere zero o
  motivati uno per uno.
- Serigrafia ordinata: DRC con 0 `silk_overlap` e 0 `silk_over_copper`; riferimenti leggibili, non sopra
  pad o vie. I riferimenti nascosti per mancanza di spazio vanno elencati in `PCB_LEGGIMI.md`.
- Nomi delle prese vicino ai connettori sul bordo (12V, CAN1, CAN2, CAN3, GPS, GSM, WIFI) e pin 1 marcato
  su J8 e JP1.
