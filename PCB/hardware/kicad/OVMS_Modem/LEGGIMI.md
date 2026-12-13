# OVMS Modem v3.3 (SIM7600G) - schematico KiCad ricostruito

Ricostruito da `board/Modem_SCH_v3.3_20211213.pdf` (foglio unico, origine Altium). Formato KiCad 7, si apre con KiCad 10.

## Verifica
Netlist esportata con kicad-cli confrontata con quella ricavata dal PDF: 66/66 net identiche, 61 componenti.

## Note e punti da verificare
1. Footprint da creare nella fase PCB: `OVMS:SIM7600G` (LCC 87 pad) e `OVMS:NanoSIM` (il modello del connettore non è indicato nell'originale).
2. Antenne ANT1-3 (CON4): disegnate come connettore coassiale (centrale + massa, pin 2-4 tutti a GND), footprint U.FL da confermare.
3. ANT2 (MAIN): R6, R7, C8, C9 sono tutti "NC" nell'originale, quindi l'antenna MAIN non è collegata finché non si monta almeno R6/R7 (0R). Il serigrafico del PCB indica: con SIM7600 ANT2=MAIN, ANT3=AUX.
4. D1/D2 "ESD_DIO": TVS bidirezionali, package non indicato (messo SOD-523).
5. U3 TXS0104E: pin 5, 9, 10 (A4/B4) non collegati come nell'originale; OE su VDD_1V8P.
6. S8050 con pinout SOT-23 1=B 2=E 3=C.
7. Il buck AOZ1280 genera VBAT ≈ 4.0 V (R3 49.9K / R2 12.5K).

## Regola per i modelli 3D (11/12/2026)

Tutti i modelli 3D devono stare dentro il progetto, nella cartella `3dmodels/`, e i footprint li richiamano solo con percorso relativo `${KIPRJMOD}/3dmodels/<nome>.step`. Non usare mai percorsi delle librerie globali (`${KICADn_3DMODEL_DIR}`). Quando si aggiunge un componente, copiare prima il suo STEP in `3dmodels/`.

Origine dei modelli:
- componenti standard: libreria ufficiale KiCad (kicad-packages3D);
- `SIM7600G-H_simplified.step`: blocco semplificato 30 x 30 x 2,9 mm disegnato per il progetto con CadQuery (centrato sull'impronta, rotazione 0, 0, 0, incavo vicino al pad 1). Sostituisce il 13-12-2026 il modello SnapEDA, che non si può ridistribuire. Serve per ingombri e per il case, non per la meccanica fine;
- `nanoSIM_GCT_SIM8060-6-0-14-00-A.step`: github.com/issus/altium-library (Celestial Altium Library);
- JP1: due `PinHeader_1x14_P2.00mm_Vertical.step` montati sul lato inferiore.

## Stato al 11/12/2026 (routing v9)

- U1 = AP63300WU-7 (3 A), R2 = 13,3k (uscita 3,80 V), R6/R7 = 0R, C1 = 100 uF 35 V.
- JP1: foro passante passo 2 mm, pin sul lato inferiore (footprint `OVMS:Header_2x14_Split_P2.00mm_Rows40.64mm`).
- J4: porta nano SIM a cerniera GCT SIM8060-6-0-14-00 (footprint locale `OVMS:NanoSIM_GCT_SIM8060`, copia di quello ufficiale KiCad), contatti nell'ordine reale C1, C5, C2, C6, C3, C7.
- Le piste sono in `_backup_2026-12-11_prima_regolatore/routing_tracks_v9.txt`; la scheda si rigenera dalla base `OVMS_Modem_prima_del_routing.kicad_pcb`.

- 11/12/2026 22:05: routing v10. Aree vietate del connettore SIM J4 riportate in coordinate assolute e tolte 6 vie di massa di cucitura che ci cadevano dentro. DRC: 0 non collegati, 0 corti, restano solo i 4 avvisi voluti sul bordo della USB.
- 11/12/2026 22:10: tolti dalla scheda tutti i disegni di riferimento della scheda originale (livelli User.1-User.5, 15354 elementi) e i nomi "Originale: ..." dei livelli. La copia con i riferimenti resta in _backup_2026-12-11_prima_regolatore (file *_con_riferimenti_originali).
- 11/12/2026 22:30: routing v11 dopo revisione RF (agente esperto). Condensatori di adattamento C8-C11 portati con la piazzola sulla linea (niente piu tronchetti), L2 sulla linea GNSS, R6/R7/R8 spostati per lasciare spazio, piazzole di massa dei connettori U.FL e dei pin del modem accanto ai pin RF collegate piene al piano, ingombro di JP1 spostato sul lato inferiore (il corpo dello strip e sotto). Impedenza calcolata delle linee 0,8/0,15 mm: 46-51 ohm. DRC: solo i 4 avvisi voluti sulla USB. Relazione: rf_review.md.
- 11/12/2026 22:50: routing v12, confronto con il manuale SIMCom Hardware Design V1.08. D4 ora PRTR5V0U2X (1 pF, stessi piedini SOT-143 del SP0503BAHT che ne aveva circa 30). Aggiunti C27 100 nF sul RESET vicino al pin 4 e D8 TVS 5 V (ESD5Z5.0T1G, SOD-523) sulla VBAT accanto a C15/C26; C26 spostato 0,9 mm in basso. Piste VBAT allargate a 1,9 mm (barra inferiore sotto il modem e tratti superiori verso i pin 62/63 e da FB1 a C2); il manuale chiede piu di 2 mm, 1,9 e il massimo che rispetta le distanze dalle vie vicine. Schema PDF e netlist riesportati.
- 11/12/2026 23:35: routing v13, rifiniture finali (copie in _backup_2026-12-11_prima_rifiniture_opus e _backup_2026-12-11_prima_correzioni_revisione).
  - D9 ESD5Z5.0T1G (SOD-523) sul RESET a 1,8 mm dal pin 4, catodo sul RESET, via di massa propria.
  - Alimentazione antenna GNSS attiva: U5 TPS2553DBVR (ILIM su IN = limite circa 75 mA, protezione da corto e termica). EN tirato a massa da R22 100k: di serie l'antenna NON e alimentata (va bene un'antenna passiva). Per un'antenna attiva montare R21 0R (non montato di serie) che porta EN a VBAT. Uscita ANT1_VSW su R5 (ora 10R 0,25 W) e L2. Filtri sul nodo ANT1_BIAS: C29 100 pF attaccato a L2, C30 100 nF, C31 10 uF 10 V. Tensione all'antenna circa 3,6-3,8 V: verificare che l'antenna la accetti.
  - Punti di prova (piazzola 1 mm, solo rame): TP1 USB_BOOT (pad 85) e TP2 VDD_1V8P accanto; per la modalita download cortocircuitarli all'accensione. TP3 USB_D+, TP4 USB_D-, TP5 USB_5V, TP6 GND.
  - Dopo la revisione indipendente: ANT1_VSW passa sul lato inferiore solo per 4 mm (sotto EXT_PWR), poi sopra; rimessa una via di massa a (99,3; 80,4).
  - DRC: 0 non collegati, 0 errori nuovi; restano i 4 errori voluti sul bordo della USB. ERC: solo i 2 errori PWR_FLAG gia presenti prima. Schema PDF e netlist riesportati.
- 12/12/2026 00:45: correzioni dopo la seconda revisione indipendente (Opus). C29 con via di massa propria a (100,45; 84,3) e piazzola di massa collegata piena al piano (niente razze termiche). D8 e D9 ora con simbolo `OVMS:D_TVS_Uni` (unidirezionale, pin 1 = catodo), collegamenti invariati. Revisione finale: OK. DRC: 0 non collegati, solo i 4 errori voluti sulla USB; ERC: solo i 2 errori PWR_FLAG gia noti. Schema PDF e netlist riesportati. Le piste VBAT/ANT1_VSW nuove sono strette (0,2-0,25 mm) di proposito: portano al massimo 0,1 A.
- 12/12/2026 notte: preparazione per la produzione JLCPCB (copia in `_backup_2026-12-12_prima_produzione/`).
  - Piste di potenza allargate. EXT_PWR sul lato inferiore spostata verso l'interno e portata a 1,0 mm; 3 vie EXT_PWR in più accanto a quella esistente. Zone in rame solo su F.Cu: VBAT tagliata a x ≤ 140,3 (lontana dalla SIM, VBAT–SIM_CLK resta 1,2 mm come prima), MBUCK_OUT a x ≥ 88,2 (massa del buck intatta). Nessuna zona su B.Cu.
  - Sezione minima: VBAT 1,5 mm, MBUCK_OUT 2,75 mm, MVIN 1,97 mm, EXT_PWR 0,55 mm vicino a JP1 (il limite vero è il singolo pin 24, corrente reale circa 0,75–1 A).
  - Codici LCSC assegnati (mappa `../_tools/lcsc_OVMS_Modem.csv`, non ancora nei simboli). D1, D2, D8, D9: C5199848 al posto di C82044 (giacenza incerta). U5 C55266 disponibile (Extended). U2 C5355477 circa 60 pezzi.
  - DRC: solo i 4 errori voluti sul bordo USB, 0 non collegati, parità pulita. ERC: i 2 errori PWR_FLAG noti.
  - File in `produzione_2026-12-12/` (vedi `LEGGIMI_PRODUZIONE.md`).
