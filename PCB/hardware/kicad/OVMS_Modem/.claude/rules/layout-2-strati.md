---
paths:
  - "*.kicad_pcb"
  - "*.kicad_pro"
---

# Layout su 2 strati

- **Tutti i componenti sul TOP** (`F.Cu`). Sul lato inferiore escono solo i pin di JP1.
- Il **BOTTOM è il piano di massa**: usalo per le piste solo quando non c'è alternativa, con tratti
  corti, e mai sotto le linee d'antenna, sotto il buck o sotto il modem in corrispondenza dei pad RF.
- Dopo ogni modifica alle piste: riempi di nuovo le zone e controlla che non siano nate isole o
  strozzature nella massa.
- Classi di net (in `OVMS_Modem.kicad_pro`): `Default` 0,2/0,2 mm; `Power` 0,8 mm; `RF` 0,8 mm con
  isolamento 0,15 mm. Vie 0,6/0,3 mm. Rame–bordo ≥ 0,5 mm. Non allentare le regole per far passare il DRC.
- **JP1**: footprint `OVMS:Header_2x14_Split_P2.00mm_Rows40.64mm`, posizione e piedinatura fisse.
- **Contorno**: 72,1 × 45,52 mm con tacca 0,91 × 8 mm sul lato USB. Non cambiarlo senza richiesta: deve
  combaciare con mainboard e contenitore (`..\..\..\..\Case`).
- **J4 (nano SIM)**: rispetta le aree vietate del footprint. Nessuna via né pista dentro.
- **J5 (micro-USB)**: sporge dal bordo; i 4 avvisi DRC lì sono voluti e sono gli unici ammessi.
- Vie di cucitura della massa: sì lungo le linee RF e sul perimetro, no sotto pad e dentro aree vietate.
- Segnali a 1,8 V del modem corti tra U2 e U3/U4; lato 3,3 V verso JP1.
