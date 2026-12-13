# PCB KiCad ricostruiti - OVMS v3.3

File: `OVMS_Mainboard/OVMS_Mainboard.kicad_pcb` e `OVMS_Modem/OVMS_Modem.kicad_pcb` (formato KiCad 7, si aprono in KiCad 10).

## Come sono stati ricavati
- Scala calibrata sui PDF vettoriali usando passi noti: DB9 2,77/2,84 mm, DA26 HD 2,29/2,54 mm, connettore espansione 2,00 mm.
  Mainboard: 95,05 x 67,52 mm, raggio angoli 3 mm, 4 fori M3 a (20,59 / 78,62 ; 2,99 / 64,52) mm dall'angolo in alto a sinistra.
  Modem: 58,50 x 45,52 mm, tacca 0,9 x 8 mm sul lato USB.
- Orientamento: la stampa "top" della mainboard è ruotata di 180°, quelle "bottom" sono specchiate. Nei file KiCad tutto è riportato in vista dall'alto, con le scritte leggibili.
- Il layout originale è importato come riferimento sui layer User:
  User.1 = rame TOP originale, User.2 = serigrafia TOP, User.3 = rame BOTTOM, User.4 = serigrafia BOTTOM, User.5 = pad/fori passanti.
  Accendi e spegni questi layer per allineare i componenti e copiare le piste.
- Tutti i componenti sono già nel PCB con le net dello schematico (ratsnest attivo) e collegati ai simboli: "Aggiorna PCB da schematico" (F8) non crea doppioni.

## Stato del piazzamento
- Posizione esatta, misurata dal vettoriale: J1 DA26, J2 DB9, RF1/RF2, JP1, U5 ESP32-WROVER, fori di montaggio, U2 SIM7600G e JP1 del modem.
- Posizione stimata a vista sulla serigrafia originale (errore ~0,5-1 mm, rotazioni da controllare): tutti gli altri componenti, inclusi quelli sul lato bottom (J7 microSD, D5, D6, C21, TP1-6 sulla mainboard; alimentatore, TXS0104 e PWRKEY sul modem).
- Piste non tracciate: vanno disegnate seguendo User.1 e User.3, oppure con l'autorouter.

## Footprint custom (libreria OVMS.pretty nel progetto)
- ESP32-WROVER: 38 pad (19 per lato, passo 1,27, file a 18 mm) + pad GND 4x4 mm, misurati dal PCB. Pin 1 vicino all'antenna (da verificare).
- Header_2x14_Split_P2.00mm_Rows40.64mm (mainboard, THT) e variante _SMD (modem, pad ovali SMD come nell'originale): due file da 14 pin passo 2 mm distanti 40,64 mm. Pin PARI sulla fila alta, DISPARI sulla fila bassa: verificato sul rame originale (pin 28 GND in termico, pin 22 USB_5V con pista larga, segnali modem 11/13/15/19 sulla fila bassa).
- SIM7600G: 87 pad perimetrali misurati (passo 1,0 mm). Numerazione verificata con la tabella pin SIMCom e con le piste originali (antenne 59/79/82, VBAT 38/39/62/63, UART 68/71/72, USIM 17-20). Il modulo reale ha anche 48 pad GND interni (88-135): sull'originale sotto il modulo c'è solo il piano, quindi non li ho aggiunti.
- NanoSIM: segnaposto con le posizioni misurate, ordine dei contatti da verificare col connettore scelto.

## Da fare / verificare
1. Pad dei componenti marcati "incerti" qui sotto.
2. Rotazione e posizione fine dei passivi (usa User.2/User.4).
3. Tracciare le piste, i piani GND top/bottom e lanciare il DRC in KiCad 10.
4. Footprint dei passivi: 0603/0805 ipotizzati, da confermare sul PCB reale.

## Revisione completa (4 revisori indipendenti)
Corretto:
- JP1: pin pari/dispari erano invertiti su entrambe le schede (corretto il footprint).
- JP1 del modem: ora pad SMD come nell'originale (prima era THT).
- J1 DA26: footprint corretto a 3 file passo 2,54 mm (P2.29x2.54mm), come sul rame originale.
- RF1/RF2 (SMA mainboard): simbolo coassiale a 2 pin, massa del connettore collegata a GND.
- Piazzamento: 42 componenti mainboard e 12 modem riallineati sul rame originale (errore residuo < 0,3 mm).
Verificato senza errori: tutte le net di entrambi gli schematici contro i PDF originali, pinout di CP2102, AOZ1280, BTS452R, MCP2515, SN65HVD233, TXS0104E, SIM7600G, ESP32-WROVER.
Componenti con posizione ancora incerta (dentro piani di massa o con più posizioni equivalenti):
- Mainboard: C1, C2, C4, C7, C11, C16-C19, C24, C29, C30, R5, R11, R26, R29, R30, R32, RI1, FB1-3, L1, Q1, Q2, D2, D4-D6, U1, U8, Y1, Y2, S1, S2.
- Modem: ANT1-3, C1-C5, C8, C10, C18, D1-D6, FB1-3, L1, L2, Q2, R1, R5, R16, U1, U3, S1, J4, J5.
Footprint che non coincidono perfettamente con la piazzola originale (scegli il codice reale): micro-USB J3/J5, pulsanti S1/S2, choke L2, NanoSIM J4, jumper J4-J6, quarzi Y1/Y2, tab di U4.
Altri dubbi: R25 vale 12K nello schematico ma 470R nella BOM (probabile errore dello schematico, 470R come R22); D1-D3 STPS2L60 in SMA da confermare; gusci del DB9 J2 senza net (di solito GND/chassis).

## Modifica 07-12-2026: RF3 antenna Wi-Fi esterna
- RF3 (WIFI, SMA verticale come RF1/RF2) messo nella stessa colonna, sopra RF1: X 191,01 mm, Y 91,55.
- Per farci stare tre SMA tra il DB9 e l'angolo della scheda la colonna è a passo 8,40 mm (prima 11,43): RF2 non si sposta (Y 108,35), RF1 sale di 3,03 mm (Y da 96,92 a 99,95). Distanza minima tra i pad: circa 1 mm tra connettori vicini, 2,7 mm tra RF3 e il foro di fissaggio del DB9. Courtyard di RF3 a 0,09 mm da quello di J2, senza sovrapposizione.
- RF1 non è più nella posizione originale v3.3: se usi il contenitore originale, controlla i fori.
- U5 ora è ESP32-WROVER-IE-N16R8 (U.FL al posto dell'antenna PCB): il pigtail U.FL -> SMA va da U5 a RF3. L'area di keep-out dell'antenna integrata non serve più.

## Modifica 07-12-2026: modem Waveshare SIM7600G-H sulla mainboard
- Il modulo U15 (KiCadGen:SIM7600-Module, Waveshare SIM7600G-H 4G Module) prende il posto della vecchia scheda modem: JP1 (2x14) è stato eliminato e U15 sta nella stessa zona, sopra MCP2515/MAX7317/ESP32.
- Montaggio: due strip femmina 1x13 passo 2,54 mm (altezza 8,5 mm) saldate nei fori di U15; il modulo si innesta con le sue strip maschio, come faceva il vecchio modem. Sotto il modulo il componente più alto è l'ESP32 (3,2 mm). Le strip vanno aggiunte alla BOM (non hanno simbolo).
- Scheda: vedi la riga sui fori qui sotto per le dimensioni. U15 top, ruotato 270°, centro (139,10; 85,75); file dei pin a Y 67,97 e 103,53 (fori a 66,89 e 104,61), nelle corsie dove c'era JP1.
- Spostati di pochi mm per liberare le file dei pin: R5, R15, R16, R17, R18, R27, Q1, C21.
- Nuovo foglio "Modem" (modem_ws.kicad_sch):
  - Alimentazione: EXT_PWR -> D7 SMBJ18CA + C31 100uF/35V (vicino a C1/D1-D2, ingresso) -> FB4 -> C32 10uF/35V -> VIN (8). VIO (7) = +3V3 con C33.
  - TXD (5) -> R38 100R -> MDM_RXD (IO4); MDM_TXD (IO13) -> R39 100R -> RXD (6); DTR (2) = EGPIO_2.
  - PWK (12): variante A (default) Q3 S8050 + R40/R41 47K, come il modem v3.3 (MDM_EN alto = tasto premuto); variante B R42 0R diretto (DNP). Da scegliere verificando la polarità di PWK sul modulo.
  - FLT (25) pull-down R43 10K. RST, NET, RI su TP7/TP8/TP9, fuori dall'ingombro del modulo.
  - Non collegati: CTS, RTS, BAT, 3V3 out, VBUS/DN/DP (USB-C del modulo), VSIM/SC/SR/SD (SIM sul modulo), IO41, IO43.
- Antenne: MAIN -> pigtail U.FL-SMA -> RF2 (GSM); GNSS -> pigtail -> RF1 (GPS); RF3 resta al Wi-Fi dell'ESP32-WROVER-IE. AUX del modulo libera. Il lato del modulo senza pin (U.FL, da verificare sul 3D) è verso destra, verso gli SMA.
- Con la sola USB (EXT_PWR circa 4,6 V) il modulo potrebbe non partire: VIN minimo 5 V.
- Piste e piani di massa non tracciati. Backup della versione precedente in ../_backup_pre_modemWS/.
- OVMS_Mainboard_schematico.pdf non è aggiornato: riesportalo da KiCad.
- Fori M3 spostati negli angoli, a 4 mm dai bordi: H1 (104; 51,5), H2 (191,05; 51,5), H3 (104; 116,52), H4 (191,05; 116,52). Per farli stare accanto a DA26, DB9 e RF2 la scheda è cresciuta di 2,5 mm in alto e 3 mm in basso: ora è 95,05 x 73,02 mm. J7 microSD, D5 e D6 (lato bottom) spostati di +7 mm in X e +3 mm in Y per liberare l'angolo in basso a sinistra; C21 spostato in (125,25; 108,5).
- Fascia alta (alimentazione) diradata: scheda allungata di altri 8 mm in alto, ora 95,05 x 81,02 mm (bordo alto a Y 39,5). H1/H2 di nuovo negli angoli a 4 mm dai bordi (Y 43,5). I 25 componenti sopra il modulo sono stati distanziati (Y x1,44, X x1,08) e poi sistemati senza sovrapposizioni; D2, D3, L1, U4, C4, C17, FB2 e RI1 spostati a mano dallo script per non toccare C1, C2, J1, J2.
- I disegni di riferimento sui layer User.1-User.5 (rame e serigrafia della v3.3 originale) non corrispondono più alle nuove posizioni: usali solo come traccia.
- MicroSD J7 portata sul lato top (prima era sul bottom), con la fessura sempre sul bordo in basso. Per non toccare la fila di pin del modulo la scheda è stata allungata di 7,5 mm in basso: ora è 95,05 x 88,52 mm (bordo basso a Y 128,02). H3/H4 di nuovo negli angoli a 4 mm dai bordi (Y 124,02). D5/D6 (ESD) restano sul bottom sotto J7.
- Spostati per far posto a J7: U2 (CP2102), D4, C5, C6, C19, R17, R18.
- Parte centrale abbassata: ESP32 U5 e tutto il blocco a destra del modulo (U10-U12 SN65HVD233, J4-J6, R29-R37, C31/D7 ecc.) scesi di 12 mm nella zona che era vuota in basso. BOOT/RESET (S1/S2), R23/R24/C22/C23, R8/R9 e TP8 portati lungo il bordo basso. La fascia alimentazione a destra (C1, D1-D3, L2, RI1, FB2, U1) è scesa di 5 mm. Scheda allungata di altri 3 mm in basso: ora 95,05 x 91,52 mm (Y 39,5 - 131,02); H3/H4 e J7 seguono il bordo.
- 07-12-2026: ESP32 U5 ruotato di 90° in senso orario (orientamento 180°): antenna e connettore U.FL verso il bordo inferiore, pigtail verso RF3. Passivi riorganizzati per blocchi, ciascuno vicino al proprio integrato (quarzi Y1/Y2 con i loro condensatori, J4-J6 vicino a U10-U12). Corrette le sovrapposizioni D5/D6 (lato bottom) e C29/J3. Nessun piano di massa, nessuna pista.
- 07-12-2026 (rev.): su richiesta ESP32 U5 riportato orizzontale come prima (orientamento -90°), spostato in basso (courtyard y 107.6-127.6) e a sinistra: ~5 mm di distanza dai connettori RF, zona tra U5 e RF tenuta libera. Componenti di contorno riorganizzati per blocchi; sovrapposizioni D5/D6 e C29/J3 corrette.
- 07-12-2026: J1 (DA26) pin 1 (MDM_RXD), 2 (MDM_EN), 12 (MDM_TXD) scollegati e marcati non connessi: il modem ora è a bordo. Aggiornati connectors.kicad_sch, netlist e PCB.
- 07-12-2026: J1 ridotto al minimo: scollegati anche pin 10 (EXP_1), 11 (EXP_2) e 24 (+3V3). IO32/IO33 ESP32 ora liberi (no_connect su mcu.kicad_sch).
- 07-12-2026: J1 lasciato solo per i CAN bus: collegati solo pin 5/6/7/15/16/17 (CAN1-3 H/L) e 8/23 (GND); scollegati GEP_1..7, EXT_12V, SW_12V. Rimossi U4 (BTS452R, uscita 12V commutata SW_12V), R5 e TP4 (SW_CTL); pin P1 del MAX7317 ora libero. Alimentazione 12V solo da DB9 (RI1/L2) o USB. GEP_7 resta solo su J2 pin 1.
- 07-12-2026: rimosso anche GEP_7 dal pin 1 del DB9 J2 (ora non connesso).
- 07-12-2026: zona alimentazione ricompattata nel vuoto di U4 (C2, L1, buck U1/D3 e passivi a sinistra; C1, D1, D2 accanto). Bordo superiore abbassato di 5 mm con H1/H2: scheda ora 95,1 x 86,6 mm.
- 07-12-2026: rimosso J1 (DA26) da schematico, netlist e PCB: i CAN arrivano solo dal DB9 J2. Lato sinistro ricompattato (bordo sinistro +8 mm, H1/H3, J3 USB, J7 microSD spostati), scheda ora 87,2 x 86,6 mm.
- 07-12-2026: rimosso CAN3. Tolti U14 (MCP2515 #2), Y2, C27, C28, R13, R32, R34, R12 (pull-up SP_CS2), TP2, TP6, U11 (SN65HVD233), R37, J6, C10 e C13 (disaccoppiamenti). DB9 pin 6/8 liberi; ESP32 SP_CS2 (IO27) e SP_INT2 (IO35) liberi. U12 (CAN1) spostato al posto di U11. Restano CAN1 (ESP32 TWAI + U12) e CAN2 (U13 MCP2515 + U10).
- 07-12-2026: PCB riorganizzato con meno affollamento: 75 passivi ripiazzati vicino ai rispettivi integrati con distanza minima tra courtyard di 0,8 mm (prima 0,3 mm). Scheda invariata 87,2 x 86,6 mm.
- 08-12-2026: SCELTA MODULO: ESP32-S3-WROOM-1U-N16R8 (LCSC/JLCPCB C3013946), 16 MB flash richiesti dalla tabella partizioni del firmware, 8 MB PSRAM ottale, antenna U.FL verso RF3. Impronta/3D: libreria ufficiale KiCad RF_Module:ESP32-S3-WROOM-1U. Tolti CP2102 U2, auto-reset Q1/Q2/R27/R28, R22/R25/C5, MAX7317 U9, buffer U8, R6, TP3. USB nativa IO19/IO20 con R44/R45 22R; header UART0 J8 (3V3, TXD0, RXD0, GND); MDM_EN su IO38 (R8 ora pull-down), EGPIO_1 (Rs CAN1) su IO40, EGPIO_2 (DTR) su IO42; modem RTS IO21, CTS IO39, RST IO41. Dettagli per il firmware in HANDOFF_FIRMWARE.md.
- 08-12-2026: U5 ESP32-S3 ruotato di 90 gradi in senso orario (orientamento 270): connettore U.FL verso destra, lato RF2/H4. Passivi riorganizzati privilegiando lo spazio sotto il modulo modem (solo componenti bassi; elettrolitici, pulsanti, test point, ESD USB e componenti dell ESP32 restano fuori).
- 08-12-2026: piazzamento rivisto. Pulsanti RESET S1 e BOOT S2 affiancati sul bordo inferiore accanto all header UART0 J8, con le rispettive RC (R23/C22, R24/C23) allineate sopra. Disaccoppiamenti ESP32 (C7, C20) e RC di EN (R26, C24) sopra il pin 3V3/EN di U5; R44/R45 USB vicino ai pin IO19/IO20. Blocco USB (J3, D4, C19, C6, D2) sul bordo sinistro. Pull-up SD R14-R20 in colonna accanto a J7.

## 2026-12-08 — Blocco CAN simmetrico e sotto il modem
- Asimmetria precedente: C31 (bulk 100 µF EXT_PWR modem), D7 (TVS SMBJ18CA su EXT_PWR) e R29 (partitore ADC 12 V) erano finiti nel blocco CAN ma non sono componenti CAN.
- C31/D7 spostati nella zona alimentazione (in alto, vicino a C1/D1); R29 accanto a R30/C30.
- U10 (CAN2) e U12 (CAN1) ora sotto il modem, lato DB9, su due righe identiche: 100 nF + pull-up Rs a sinistra, transceiver, CANH/CANL verso destra.
- Terminazioni R36/J5 e R35/J4 fuori dal modem, vicino al DB9, stessa posizione relativa per i due canali.
- Sotto il modem: blocco MCP2515 a sinistra, filtri alimentazione in alto al centro, componenti del modem (PWRKEY, UART, pull) su due righe ordinate in basso.
- Verifica: 0 differenze di net con la netlist, nessuna collisione di courtyard, nessun componente sui pad degli header del modem.

## 2026-12-08 — TVS ESD sulle linee CAN
- Aggiunti D8 (CAN1) e D9 (CAN2): NUP2105LT1G, onsemi, SOT-23, LCSC C14486. Pin 1 = CANx_H, pin 2 = CANx_L, pin 3 = GND.
- Schematico: foglio Connectors (connectors.kicad_sch). Netlist rigenerata (OVMS_Mainboard.net).
- PCB: ogni canale in fila verso il DB9: transceiver → 120 Ω (R36/R35) → jumper (J5/J4) → TVS (D9/D8) accanto al DB9.
- Verifica: 0 differenze di net, nessuna collisione di courtyard.
- In KiCad 10 fare "Aggiorna PCB da schematico" per allineare i campi (posizioni invariate).

## Criteri di layout richiesti (da rispettare in ogni modifica)
- Ottimizzare gli spazi: niente zone vuote grandi, niente affollamento (margine minimo ~0,8 mm tra courtyard dove possibile).
- Disposizione pulita e professionale: blocchi funzionali ordinati (alimentazione, MCU, modem, CAN, storage), componenti allineati su righe/colonne.
- Canali uguali con disposizione identica (es. CAN1/CAN2: stessa posizione relativa di disaccoppiamento, terminazione, jumper, TVS).
- Sfruttare lo spazio sotto il modem Waveshare per componenti bassi (SMD fino a ~2 mm), lontano dai pad degli header.
- Protezioni vicino al connettore che proteggono; pulsanti vicino al bordo; ESP32-S3 lontano dai connettori RF.
- Niente piani di massa e niente piste finché non richiesto; fori di montaggio agli angoli; dimensioni scheda invariate salvo richiesta.

## 2026-12-08 — DB9 sostituito da 2 RJ45 + alimentazione su Micro-Fit
- J2 (CAN1) e J9 (CAN2): RJ45 schermati senza magnetici, HCTL HC-RJ45-5JA-1-3, LCSC C3000173. Footprint KiCad Connector_RJ:RJ45_Amphenol_RJHSE5380 (stesso formato 16,5 x 16 mm): verificare piedinatura/fori con il datasheet o importare il footprint EasyEDA (easyeda2kicad --full --lcsc_id=C3000173).
- Piedinatura CiA 303-1: 1 = CAN_H, 2 = CAN_L, 3 e 7 = GND, 4/5/6/8 non collegati. Niente 12 V sugli RJ45.
- Schermo: J2_SHIELD / J9_SHIELD a GND tramite 1 MΩ (R46/R47, 0603, C22935) in parallelo a 4,7 nF 2 kV (C34/C35, 1206, C41017).
- J10: Molex Micro-Fit 3.0 43650-0200, 2 poli orizzontale, LCSC C192562. Pin 1 = +12 V (IN_12V), pin 2 = GND (IN_GND). Sul bordo superiore, seguito da RI1 (PTC) e L2 (filtro), poi D1/C1/D7/C31.
- Reti rinominate: DB9_12V -> IN_12V, DB9_GND -> IN_GND.
- Bordo destro: J9 (CAN2) in alto, J2 (CAN1) sotto, connettori RF spostati 5 mm più in basso. Ogni canale: transceiver sotto il modem -> 120 Ω -> jumper -> TVS -> RJ45, con RC dello schermo sotto. Dimensioni scheda invariate.
- Verifica: 0 differenze di net con la netlist, nessuna collisione di courtyard. ERC KiCad 10: nessuna violazione sui nuovi componenti.

## 2026-12-08 — Pulizia PCB (via MCP su KiCad 10)
- Rimossi i ~23.700 elementi grafici dei livelli di riferimento "Originale: rame/serigrafia/pad" (User.1–User.5) e i nomi di quei livelli. Nessuna pista, via o zona presente.
- Valori dei componenti nascosti (restano nelle proprietà), testi KEEPOUT/PCB Edge dei footprint nascosti.
- Riferimenti serigrafici riposizionati tutti fuori dai pad e senza sovrapposizioni (DRC: 0 silk_overlap, 0 silk_over_copper).
- S1/S2 e R23/C22/R24/C23 spostati di 0,5 mm a sinistra per far stare l'etichetta di S2.
- File ora nel formato KiCad 10.

## 2026-12-08 — Modelli 3D
- U5: modello Espressif con offset (-9, -9.6, 0) mm: ora coincide con i pad ed è tutto dentro la scheda.
- J2/J9: footprint ruotati di 180° (apertura verso il bordo: i pin LED del modello RJHSE538X sono sul lato apertura), modello ${KICAD10_3DMODEL_DIR}/Connector_RJ.3dshapes/RJ45_Amphenol_RJHSE538X.step.
- J10 Micro-Fit 43650-0200: la libreria di KiCad 10 non ha il modello 3D. Da importare con easyeda2kicad (C192562).
- CORREZIONE: la rotazione di 180° degli RJ45 era sbagliata. J9 (186.8, 58.8) e J2 (186.8, 78.76), rotazione -90°: apertura verso il bordo destro, a filo (modello 3D 179.05–195.1 mm). Piedinatura invariata (1=CAN_H, 2=CAN_L, 3/7=GND).

## 2026-12-08 — RJ45 sostituiti da due RJ12 schermati
- J2 (CAN1) e J9 (CAN2): RJ12 6P6C schermato, THT orizzontale, TE 5555154-1, LCSC C305970 (Extended su JLCPCB). Simbolo Connector:6P6C_Shielded.
- Piedinatura: 3 = CAN_H, 4 = CAN_L, 2 e 5 = GND, 1 e 6 non collegati, schermo (SH) a GND tramite R46/C34 (J2) e R47/C35 (J9), 1M // 4.7nF 2kV. Niente 12 V sugli RJ12.
- Footprint OVMS:RJ12_TE_5555154-1 (da PartReel/Antmicro, Apache-2.0), ripulito: tolti stackup e grafiche sui layer User, pad schermo rinominati SH, serigrafia frontale accorciata per non uscire dal bordo.
- Modello 3D: il produttore non ne fornisce uno nel registro, quindi OVMS.3dshapes/RJ12_TE_5555154-1.wrl è un modello semplificato (corpo 16 x 18,4 x 11,9 mm con apertura), serve solo per controllare ingombro e verso.
- PCB: J9 (178.05, 65.6) e J2 (178.05, 85.5), rotazione 90°: apertura verso il bordo destro, verificata sull'export 3D (cavità a X 184–195 mm). Il fronte del corpo è a filo del bordo (X 195.05); il courtyard del produttore sporge 0,4 mm, come previsto per un connettore a pannello.
- Canali identici, passo 19,9 mm: 120 Ω R36/R35 (X 166.5) -> jumper J5/J4 (169.5) -> TVS D9/D8 (173), RC schermo R47/R46 (168) e C35/C34 (172.5) sotto. Colonna protezioni spostata di 1,5-2,5 mm a sinistra per far posto al corpo più profondo dell'RJ12.
- Verifiche: 0 sovrapposizioni di courtyard fuori dal modem, 0 silk_overlap; DRC restante = collegamenti non tracciati, sovrapposizioni volute sotto il modem, avvisi di libreria e i soliti RF/U5. ERC: i 6 errori già noti, nessuno nuovo sul foglio connettori.

## 2026-12-08 — USB tolta, programmazione da connettore PROG 2x3 (ESP-Prog)
- Tolti J3 micro-USB, R44/R45 (22 Ω), D4 (ESD SP0503), D2 (diodo USB 5 V -> EXT_PWR), C6, C19 e C29 (filtri della USB 5 V) e il PWR_FLAG di USB_5V. Rete USB_5V eliminata: la scheda si alimenta solo dal Micro-Fit J10. IO19/IO20 non collegati (no_connect nello schematico).
- J8 diventa PROG: box header 2x3 verticale, polarizzato, passo 2,54, BOOMELE "2.54-2*3P简牛", LCSC C11214. Impronta Connector_IDC:IDC-Header_2x03_P2.54mm_Vertical con modello 3D.
- Piedinatura del connettore "Program" dell'ESP-Prog (documentazione Espressif): 1 = EN, 2 = VDD (+3V3), 3 = TXD0 (IO43), 4 = GND, 5 = RXD0 (IO44), 6 = IO0. Pulsanti RESET (S1) e BOOT (S2) invariati.
- PCB: J8 sul bordo sinistro dove c'era la USB, pin 1 a (111.6; 96), apertura verso l'alto. Il guscio sta tra il bordo (108,4 mm) e il modem (117,5 mm contro 118,1 mm del PCB del modem). Vicino ai pulsanti non c'era posto per il guscio di 9,9 x 16,3 mm senza spostare la microSD o le sue resistenze.
- Console firmware su UART0 (CONFIG_ESP_CONSOLE_UART_DEFAULT, 115200), dettagli in HANDOFF_FIRMWARE.md.
- Verifiche: J8 collegato alle reti giuste (DRC: solo collegamenti da tracciare), ERC da 6 a 4 errori (spariti i conflitti di alimentazione della USB), nessuna rete orfana.

## 2026-12-08 — Librerie e modelli 3D locali nel progetto
- Tutto quello che usa la scheda ora sta nella cartella del progetto, con percorsi ${KIPRJMOD}; fp-lib-table e sym-lib-table puntano già solo a OVMS e KiCadGen (locali).
- OVMS.pretty: 28 impronte copiate dalla scheda (C/R 0603-1206, CP_Elec, D_SMA/SMB, SOT-23/-5/-6, SOIC-8, TSSOP-20, quarzo 5032, fusibile, induttanze, choke 1812CAN, SMA 901-144, microSD, TL3342, test point, solder jumper, fori M3, Micro-Fit, IDC 2x3, ESP32-S3-WROOM-1U) + RJ12 TE già presente. Nella scheda e negli schematici i riferimenti sono ora OVMS:<nome>.
- OVMS.kicad_sym: aggiunti i 26 simboli usati (Device, Connector, Connector_Generic, Interface_CAN_LIN, Power_Protection, RF_Module, Regulator_Switching, Switch, power). Negli schematici lib_id OVMS:<nome>. Il modulo modem resta in KiCadGen (già locale).
- OVMS.3dshapes: 23 modelli STEP scaricati dalla libreria ufficiale KiCad (kicad-packages3D) e il modello Espressif ESP32-S3-WROOM-1U (espressif/kicad-libraries), più i modelli semplificati di RJ12 e Micro-Fit. KiCadGen.3dshapes resta per il SIM7600.
- Sostituzioni: KiCad non ha i modelli di SMA Amphenol 901-144 e del choke Coilcraft 1812CAN (prima non si vedevano). Usati SMA_Amphenol_132134-10_Vertical (stesso passo 5,08 mm) e L_1812_4532Metric (stesso package 1812) come modelli indicativi.
- Verifica dal KiCad 10 dell'utente: l'export 3D trova un modello per ogni componente che ne prevede uno (mancano solo fori, test point e solder jumper, che non ne hanno). Netlist identica a prima (103 reti). DRC: lib_footprint_mismatch da 59 a 1 (U5, solo testi). ERC: stessi 4 errori; restano avvisi "simbolo diverso dalla libreria" per simboli modificati nei fogli.

## 2026-12-08 — Tutte le connessioni sul lato destro
- Scheda più alta di 4 mm verso l'alto: bordo superiore da Y 44,5 a Y 40,5 mm (ora 87,05 x 90,5 mm). Larghezza invariata. Fori M3 sempre negli angoli: H1 (112; 44,5), H2 (191,05; 44,5), H3/H4 invariati.
- Bordo destro, dall'alto: J10 alimentazione Micro-Fit (186,13; 51,88; -90°), J9 CAN2 RJ12 (178,05; 71,07), J2 CAN1 RJ12 (178,05; 88,77), RF3 WIFI / RF1 GPS / RF2 GSM a Y 99,4 / 108,8 / 118,2. Tutte le aperture verso il bordo destro, verificate sull'export 3D (fronte del Micro-Fit a X 195,0 con bordo a 195,05).
- RF1-RF3 ora SMA femmina a 90° THT: impronta OVMS:SMA_Molex_73251-2200_Horizontal (libreria KiCad, copiata in locale) con modello STEP in OVMS.3dshapes. Parte JLCPCB: BAT WIRELESS BWSMA-KWE-Z001, LCSC C496551 (centrale + 4 massa in quadrato da 5,08 mm come la Molex; controllare il disegno prima dell'ordine). Il fronte della flangia è sul bordo (X 189,98 + 5,07) e il filetto sporge fuori scheda di circa 12 mm, come deve essere per un SMA da pannello.
- Catena d'ingresso accanto a J10, in fila nel verso della corrente: RI1 PTC (181,3; 51,88) -> L2 choke (175,3; 53,3, -90°) -> D1 (166,8; 53,3, anodo verso L2). Sopra: D7 TVS (162; 47,5), partitore ADC R29/R30/C30 (Y 47,5). Bulk: C31 nel vecchio posto del Micro-Fit (150,5; 48,6), C1 invariato.
- Protezioni CAN, canali identici allineati ai pin dei rispettivi RJ12: riga pin (CAN2 Y 67,9, CAN1 Y 85,6) R36/R35 -> J5/J4 -> D9/D8; RC schermo R47/C35 e R46/C34 5,3 mm sopra la riga.
- J8 PROG accanto all'ESP32-S3: (165,05; 94,3), 0°, tra il modem e i condensatori di U5, sopra il modulo. Decoupling di U5 C24/R26/C7/C20 a Y 105,9 (X 173,25-180,75).
- Verifiche: courtyard senza nuove sovrapposizioni (restano solo quelle note sotto il modem e microSD/D5-D6), silk_overlap 0. DRC 313: collegamenti da tracciare, sovrapposizioni note, 14 differenze di campi (le 3 nuove sono il campo LCSC degli SMA, si allineano con "Aggiorna PCB da schematico"), lib_footprint_mismatch U5 + RF1-RF3 (solo posizione del testo riferimento).
- Rimane una fascia libera di circa 10 mm sul bordo sinistro (X 108-118, Y 60-110) dove c'erano USB e J8.

## 2026-12-08 — Connettori distanziati, impronte e modelli 3D JLCPCB
- Scheda allungata di altri 8 mm in basso: ora 87,05 x 98,52 mm (bordo Y 40,5-139,02). Fori M3 negli angoli: H3/H4 a Y 135,02. Microsd, pulsanti, ESP32-S3 e loro componenti spostati di 8 mm verso il basso, così microSD e pulsanti restano sul bordo.
- Bordo destro, dall'alto, con circa 2,7 mm tra un connettore e l'altro: J10 (186,14; 53,35; 90°), J9 (183,62; 68,95; 90°), J2 (183,62; 87,65; 90°), RF3/RF1/RF2 a Y 102,3 / 114,65 / 127,0 (passo 12,35 mm, circa 6 mm liberi tra i corpi: spazio per dadi e chiave da 8).
- Impronte e modelli 3D presi dalla libreria ufficiale JLCEDA/EasyEDA (https://easyeda.com, https://lceda.cn) con easyeda2kicad (script scarica_modelli_jlc.bat, file originali in _jlc/):
  - RJ12 C305970 -> OVMS:RJ12_TE_5555154-1_JLC
  - Micro-Fit C192562 -> OVMS:Molex_Micro-Fit_43650-0200_1x02_Horizontal_JLC
  - SMA C496551 -> OVMS:SMA_BWSMA-KWE-Z001_Horizontal (passo massa 5,10 mm, centrale = pin 1, masse = pin 2 come nel simbolo)
  - IDC 2x3 C11214 -> OVMS:IDC_2x03_P2.54mm_Vertical_C11214 (pin 1 quadrato)
  - Modelli STEP in OVMS.3dshapes con offset/rotazione tarati sull'export di easyeda2kicad: in 3D i corpi sono sopra la scheda e i fronti a filo del bordo (Micro-Fit X 195,03, RJ12 X 194,99, bordo 195,05).
  - Serigrafie tagliate dove uscivano dal bordo o finivano sui pad dello schermo.
- ATTENZIONE RJ12: rispetto all'impronta Antmicro precedente, l'impronta JLCPCB ha la numerazione dei pin ruotata di 180° (stesso foro, pin k al posto di 7-k). Lo schematico non cambia (3 = CAN_H, 4 = CAN_L), ma conta la posizione fisica dei contatti: va confermata sul disegno TE 5555154 prima dell'ordine.
- J8 PROG (168,5; 103,5) appena sopra l'ESP32-S3, chiave verso il modulo. Decoupling U5 a Y 113,9.
- Pulizia serigrafie: etichette fori H1-H4 nascoste, riferimenti della colonna SD tutti a destra, R35/R36 a sinistra delle resistenze, TP5 spostato a (163,5; 82,35), etichette D5/D6/C21 (lato inferiore) fuori dai pad.
- DRC: 0 problemi di serigrafia, nessuna nuova sovrapposizione di courtyard. Restano i collegamenti da tracciare, le sovrapposizioni note sotto il modem e i soliti avvisi di parità (campi e impronte da allineare con "Aggiorna PCB da schematico").
- CORREZIONE J10: il modello STEP del Micro-Fit era girato di 180° (cavità verso l'interno, piedini sotto il fronte). Ora rotazione 0 e offset (0; -8,87; 0,4): piedini sui pad (X 186,1), piolo sul foro (X 190,5), cavità aperte verso il bordo (6,6 mm di profondità), fronte a X 195,01. Impronta e collegamenti invariati: pin 1 (pad quadrato, Y 51,85) = IN_12V verso RI1, pin 2 = IN_GND verso L2. Controllati allo stesso modo anche RJ12, IDC e SMA: piedini sui pad e aperture giuste.

## Fascia alimentazione in alto (riordino professionale, rivista da un revisore indipendente)
- Ingresso 12 V in linea da J10 verso sinistra a Y 51,75: RI1 (182,75) → L2 (177,5; 51) → D1 (171; 51,75). D7 (TVS) sotto D1 alla stessa X (171; 56), stessa rotazione, pad EXT_PWR sotto il catodo di D1: niente più sfalsamento.
- Partitore ADC R30/C30/R29 sopra la linea di potenza (Y 46,5), fuori dal percorso, con le sigle verticali allineate.
- Condensatori bulk C1 (161,75; 52,75) e C31 (152,25; 51,25) in piedi con il + in alto. Corridoio libero a X ~147,5 per portare EXT_PWR a FB4/C17 (modem).
- Buck AOZ1280: C4 sopra il pin VIN, D3 con l'anodo a 0,75 mm dal GND di C4, FB3 e L1 sul lato LX, C16 tra BST e LX, partitore R21/R1 sotto il pin FB e lontano da L1, R2 accanto a EN. Il loop di commutazione passa da 34 a circa 19,5 mm di perimetro.
- Uscita verso sinistra: L1 (132; 54,25) → C3 → FB1 → C9 → C2 (117,5; 57).
- Tutto su griglia 0,25 mm; sigle dei passivi del buck e del partitore a 0,8 mm. DRC: 0 serigrafie e 0 sovrapposizioni nella fascia.
- DA VERIFICARE (schematico): sul choke L2 i due pin lato connettore (2 IN_GND e 4 L2_12V) stanno su lati opposti del package. Se gli avvolgimenti sono 1–2 e 4–3, la corrente di carico non si compensa: controllare sul datasheet e, se serve, scambiare le reti dei pin 3 e 4.

## REGOLA: tutti i componenti sul lato superiore (TOP)
- Nessun componente sul lato inferiore (B.Cu). Sotto la scheda escono solo i piedini dei THT: header del modem U15, RJ12 J9/J2, SMA RF1-RF3, IDC J8 e piolo di J10.
- Spostati dal lato inferiore al superiore:
  - D6 e D5 (SP0504, protezioni ESD della SD): ora sopra lo zoccolo J7, a (121,5; 113) e (127,5; 113), vicino ai suoi pin di segnale. Prima stavano sotto J7, sovrapposti al suo courtyard.
  - C21 (10 uF): accanto a C15, a (127; 116,5), stessa riga e stessa rotazione.
  - TP1 (SP_CS1): portato fuori dal modem, a (163,5; 79) sopra TP5. Prima era sotto il modem e non si raggiungeva.
  - TP5 (SP_INT1): rimasto a (163,5; 82,35), ora sul lato TOP.
  - Anche i testi Fab rimasti sul lato B sono stati riportati sul lato F.
- Verifica: 0 impronte su B.Cu. Il controllo 3D di tutta la geometria sotto la scheda trova solo piedini THT. Il DRC non segnala nuove sovrapposizioni: sono sparite quelle di C15/C21, D5/D6 con J7 e TP1 con il modem.

## ERC e allineamento PCB-schematico
- ERC: da 4 errori a 0. Restano solo 9 avvisi "simbolo diverso dalla copia in libreria" (simboli incorporati, non toccati).
  1. Due uscite collegate tra loro (Expansion, U13 MCP2515): RX0BF (pin 10) e RX1BF (pin 11) pilotavano insieme CAN2_RS. Il firmware OVMS (mcp2515.cpp, BFPCTRL 0b00001100 / 0b00111100) porta sempre i due pin allo stesso livello, quindi ne basta uno: CAN2_RS resta su RX0BF, RX1BF ora è non collegato (flag X).
  2. e 3. Pin non collegati (Expansion): simboli +3V3 (#PWR072) e GND (#PWR073) isolati, senza filo. Rimossi.
  4. Alimentazione non pilotata (Modem, U15 pin 8 VIN): la rete VIN_MOD arriva dalla ferrite FB4 (pin passivo). Aggiunto PWR_FLAG su VIN_MOD.
  - Pulizia (avviso): rimossi l'etichetta CP_VDD e il suo PWR_FLAG in Power, residui del CP2102/USB eliminato.
- "Aggiorna PCB da schematico" applicato senza spostare nessun componente (102 impronte, posizioni identiche): campi LCSC, MPN, Datasheet, DNP ed esclusione BOM allineati su 19 impronte. Il pad U13/11 è ora non collegato.
- Fori H1-H4 marcati "solo scheda" (board_only): la parità DRC con lo schematico ora è pulita (0 voci).

## Verifiche datasheet e tracciamento (in corso)
- L2 (Coilcraft 1812CAN): sul disegno Coilcraft gli avvolgimenti sono 1-2 e 4-3, con i puntini su 1 e 4. Il simbolo generico Filter_EMI_CommonMode li aveva su 1 e 3: così la corrente del 12 V e quella di ritorno si sommavano nel nucleo invece di compensarsi.
  - Nuovo simbolo OVMS:CMC_Coilcraft_1812CAN con la numerazione del costruttore.
  - Ora il lato connettore usa i pin 2 (IN_GND) e 3 (12 V) e il lato scheda i pin 1 (GND) e 4 (EXT_12V).
  - L2 girato (177,7; 52,75; 90°) con l'ingresso rivolto verso J10.
  - Nota: la Irms del 1812CAN va da 260 a 460 mA a seconda del valore. Verificare il codice montato rispetto al consumo a 12 V, soprattutto con i picchi del modem.
- RJ12 TE 5555154-1: il pin 1 del disegno TE va ancora confermato a mano. Il PDF è leggibile solo a bassa risoluzione.
- SMA RF1-RF3: solo fissaggio meccanico. Il pigtail va diretto all'u.FL del modem e dell'ESP32, il pin centrale resta scollegato e il corpo va a GND. Nessuna linea RF a 50 Ω sul PCB.
- Scheda a 2 strati (scelta di Mirko): piano GND pieno su B.Cu e riempimento GND su F.Cu. Le piste stanno su F.Cu dove possibile.
- Classi di rete:
  - POWER_12V: 1,0 mm, clearance 0,25 mm, via 0,8/0,4.
  - BUCK: 0,8 mm.
  - CAN_BUS: 0,25 mm.
  - Default: 0,2 mm, clearance 0,15 mm, via 0,6/0,3.
- Tracciato a mano:
  - ingresso J10 → RI1 → L2 → D1;
  - D7 ed EXT_PWR verso C1/C31/FB2 e verso FB4/C17 (passa a destra della fila di pin del modem, a X 152);
  - VIN_MOD al pin 8 del modem e a C32;
  - buck AOZ1280 con loop corto C4-U1-D3;
  - nodo LX compatto, BST, feedback e rilevamento BUCK_OUT sotto L1 (Y 58,3);
  - +3V3 fino a C2;
  - coppie CAN1/CAN2 con terminazioni J4/J5-R35/R36 e TVS D8/D9.

## Tracciamento con Freerouting (8 dic 2026)
- Tutte le connessioni sono tracciate su 2 strati. Le piste di potenza, del buck e del CAN fatte a mano sono state protette durante l'autorouting.
- F.Cu è il lato principale. Su B.Cu ci sono solo brevi salti (0,40 m in totale), così il piano GND inferiore resta quasi intero.
- Le classi di rete sono di nuovo assegnate nel file .kicad_pro tramite netclass_patterns, dopo che export_dsn le aveva perse:
  - POWER_12V: 1,0 mm;
  - BUCK: 0,8 mm;
  - CAN_BUS: 0,25 mm.
- Cucitura GND con via 0,6/0,3 mm su griglia di 4 mm, mai sotto i componenti. Attacco pieno sui pad GND di potenza.
- Dettagli e punti aperti: vedi HANDOFF_ROUTING.md.

## 10-12-2026: terzo bus CAN (CAN3) e terza presa RJ12

- Schematico: aggiunti U14 (MCP2515, Y2 16 MHz, C27/C28 22 pF, R32 10k RESET, R34 100k RTS, R12 10k pull-up CS, C13 100 nF) sullo stesso SPI di U13, U11 (SN65HVD233, C10 100 nF, R13 10k su Rs, Rs pilotato da RX0BF di U14), R37 120 Ω + ponticello a saldare J6, TVS D10 (NUP2105L), presa J11 (RJ12 TE 5555154-1, schermo con R49 1M // C38 4,7 nF 2 kV), test point TP2 (SP_CS2) e TP6 (SP_INT2). ESP32: IO6 = SP_CS2, IO7 = SP_INT2, come nella mappa GPIO del firmware. Il pin SO dell'MCP2515 è ora tri-state nel simbolo (due SO sullo stesso MISO). ERC: 0 errori.
- PCB: scheda più alta di 18,7 mm verso l'alto, ora 87,05 x 117,22 mm (bordo Y 21,8-139,02; X invariata 108-195,05). Tutto ciò che stava sopra la riga del CAN2 è salito di 18,7 mm: H1/H2 ora a Y 25,8, J10 a (186,14; 34,65). H3/H4 invariati.
- Bordo destro, dall'alto: J10 alimentazione, J11 CAN3 (183,62; 50,25), J9 CAN2 (183,62; 68,95), J2 CAN1 (183,62; 87,65), RF3/RF1/RF2. Quindi le prese CAN sono 1-2-3 dal basso, passo 18,7 mm.
- Canale CAN3 (U11, R37, J6, D10, R49, C38, J11) identico al CAN2, copiato 18,7 mm più in alto, piste comprese. U14 con Y2 e passivi nella nuova fascia a sinistra della pista EXT_PWR, stessa disposizione di U13; R12 e TP2 sono sotto, accanto alla linea CS.
- Piste: uscita di U14 con via sfalsati tra le due file di pin e corsie parallele sul lato inferiore; SPI/CS/INT scendono verso l'ESP32 passando tra i pin dell'header del modem. EXT_PWR (1,0 mm) ripassata tra U14 e U11. Il +3V3 di U14/U11 arriva dal pin VIO del modem con pista da 0,4 mm.
- Cucitura GND: 47 via nella nuova fascia più 8 via a cavallo della pista SP_INT2 per tenere unito il piano inferiore.
- DRC (KiCad 10, zone riempite, con parità schematico): 0 reti scollegate, 0 errori di isolamento. Restano solo le voci già note: 27 sovrapposizioni di courtyard sotto il modulo modem, 12 fori dei via termici di U5, 6 avvisi di footprint diversi dalla libreria.
- Revisione indipendente: nessun errore bloccante. Note di qualità rimaste: C13 è a circa 7 mm dal pin VDD di U14 (stessa geometria di U13/C33); il piano di massa inferiore è attraversato dalle piste lunghe SP_CS2 e SP_INT2.
- Case: `Case/OVMS_case.py` va adattato (scheda +18,7 mm in alto, fori H1/H2, J10 spostato, nuova apertura RJ12 per J11).
- Copia di sicurezza di tutto il progetto prima della modifica: `_tmp_claude/old/pre_can3/`.
- Nota: in `OVMS_Mainboard.kicad_pro` c'è solo la netclass Default (le classi POWER_12V/BUCK/CAN_BUS citate sopra non sono nel file); non modificato.
- 10-12-2026: fori di fissaggio H1-H4 portati da 3,2 a 3,1 mm (non metallizzati) su richiesta: con tolleranza di foratura ±0,05 mm restano sopra i 3,0 mm della vite M3. Il footprint conserva il nome MountingHole_3.2mm_M3, quindi il DRC segnala 4 avvisi "footprint diverso dalla libreria". Adeguare i fori corrispondenti in `Case/OVMS_case.py` se servono.

## 10-12-2026: LED RGB di stato con alimentazione commutabile

- Schematico (foglio MCU): D11 WS2812B-2020-V6 (Worldsemi, 2,0 x 2,0 mm, LCSC C52917434; la revisione V6 è quella che ammette 3,3 V di alimentazione), Q4 AO3401A (P-MOSFET SOT-23, LCSC C15127) tra +3V3 e RGB_VDD, R50 100k pull-up di gate, C39 100 nF su RGB_VDD, R51 470 Ω in serie ai dati. IO47 = RGB_PWR_N (basso = LED alimentato), IO48 = RGB_DIN. Nuovi simboli in OVMS.kicad_sym: Q_PMOS_GSD e WS2812B-2020. ERC: 0 errori.
- Footprint nuovo in OVMS.pretty: LED_WS2812B-2020_PLCC4_2.0x2.0mm, preso dalla libreria ufficiale KiCad (il modello 3D punta a ${KICAD10_3DMODEL_DIR}/LED_SMD.3dshapes, non copiato in OVMS.3dshapes).
- PCB: gruppo subito a sinistra di S1: R50 (140,2; 129,9), C39 (142,7; 130,6), Q4 (139,6; 133,2), D11 (142,9; 133,05; 90°). R51 (158,3; 131,1) accanto ai pin 24/25 di U5. I due segnali passano sul lato inferiore lungo il bordo basso, sotto i pulsanti (Y 136,9 e 137,55). Tolti tre via di cucitura GND che cadevano sotto i nuovi componenti; aggiunti due via GND per C39 e D11.
- Serigrafia: spostate le sigle di S1 (ora sopra il pulsante), R19 e R20 per fare posto.
- DRC (zone riempite, parità con lo schematico): 0 reti scollegate, 0 errori di isolamento, nessuna voce nuova. Restano le 49 voci note (27 courtyard sotto il modem, 12 via termici di U5, 10 avvisi footprint/libreria di cui 4 per i fori H1-H4 portati a 3,1 mm).
- Revisione indipendente: nessun errore bloccante. Da sapere: i courtyard del gruppo sono accostati (0,02-0,15 mm) ma non si sovrappongono; il LED è alto 0,84 mm e il pulsante S1 lo copre un po' di lato; con 3,3 V blu e verde sono meno luminosi che a 5 V.
- Case: se il LED deve vedersi da fuori serve un foro o una guida luce sopra (142,9; 133,05), cioè 4,35 mm a sinistra del centro di S1.
- Copia di sicurezza prima della modifica: `_tmp_claude/old/pre_led/`.

## 11-12-2026: interruttore di alimentazione del modem

- Motivo: il modulo Waveshare SIM7600G-H non ha un pin che lo spenga davvero. PWK spegne solo il SIM7600; il regolatore a bordo (dallo schema Waveshare è un lineare MIC29302, non un buck) e il LED restano alimentati da VIN. Essendo lineare, i picchi del modem (fino a 2 A) passano tali e quali sul 12 V.
- Schematico (foglio Modem): Q5 AO4407A (P-MOSFET SO-8, -30 V, 12 A, gate ±25 V) tra EXT_PWR e la nuova rete MDM_PWR, che ora alimenta FB4 e C17. R52 22k e C40 1 µF 50 V tra gate e source, C41 100 nF 50 V tra gate e drain (limita la salita a circa 8 V/ms, spunto di circa 1 A sui 120 µF a valle), R53 10k verso Q6 BSS138. Gate di Q6 = MDM_PWR_EN (IO10) con C42 100 nF e R54 100k a +3V3. Nuovi simboli in OVMS.kicad_sym: Q_PMOS_SO8 e Q_NMOS_GSD. ERC: 0 errori.
- Logica: IO10 alto o in alta impedenza = modem alimentato (stato al reset, come prima della modifica); IO10 basso = alimentazione tolta.
- PCB: gruppo nella zona libera in alto, sul ramo 12 V del modem subito dopo D7/C31, fuori dall'ingombro del modem: Q5 (154,5; 45), C40 (159,2; 43,92), R52 (160,7; 43,92), C41 (154,3; 41,2), R53 (157,3; 41,2), Q6 (150,6; 39,3), C42 (147,6; 39,2). R54 (144,4; 60,2) accanto alla pista +3V3. La pista di comando parte dal pin 18 di U5 e sale fino a Q6: 6 via, un tratto di 30 mm sul lato inferiore a X 155,7 affiancato da 9 via di massa nuovi. Tolti 5 via di cucitura che cadevano sotto i nuovi componenti.
- DRC (zone riempite, parità con lo schematico): 0 reti scollegate, 0 errori di isolamento, 0 avvisi di serigrafia. Restano le 49 voci note.
- Revisione indipendente: nessun errore di funzionamento. Applicate le sue correzioni (orientamento di C41 e C42, via spostato più all'interno sotto il modulo ESP32, via di massa lungo il tratto inferiore, BSS138 al posto del 2N7002 per la soglia più bassa).
- Da sapere: Vds di Q5 è 30 V e D7 limita a 29,2 V al massimo, margine stretto sui transitori (un P-MOSFET da 40 V in SO-8 sarebbe più comodo); FB4 è da 2 A, cioè pari al picco; il choke L2 e il PTC vanno riverificati per picchi di 2 A.
- Copia di sicurezza prima della modifica: `_tmp_claude/old/pre_modem_sw/`.

## 11-12-2026: ingresso 12 V ridimensionato (PTC, choke, TVS)

Motivo: il regolatore del modulo Waveshare è lineare (MIC29302), quindi i picchi del modem (fino a 2 A) passano tali e quali sul 12 V. Stima scheda: picco circa 2,2 A, media fino a circa 0,9 A.

- RI1 (poi sostituito dal 2920L260/33, vedi sezione successiva): da PTC 1206 "1 A 16 V" a Bourns MF-LSMF185/33X (2920, LCSC C780180 da verificare). Tenuta 1,85 A a 23 °C, 1,22 A a 60 °C, 1,07 A a 70 °C, 0,85 A a 85 °C; intervento 3,7 A; 33 V. Impronta OVMS:Fuse_2920_7451Metric, posizione (181,5; 31,0) ruotato 90°. Modello 3D: quello del 1206 scalato.
- L2: da Coilcraft 1812CAN (Irms 0,26-0,46 A, 0,27-1,0 ohm per avvolgimento) a TDK ACM7060-701-2PL (4 A, 15 mohm per linea, 80 V, 700 ohm a 100 MHz, 7x6x3,5 mm, LCSC C78246). Impronta OVMS:L_CommonModeChoke_TDK_ACM7060, posizione (180,0; 38,9). Piazzole: 4 in alto a sinistra (EXT_12V), 3 in alto a destra (L2_12V), 1 in basso a sinistra (GND), 2 in basso a destra (IN_GND); avvolgimenti dritti da una testata all'altra. DA VERIFICARE col tester sul pezzo prima di montare: continuità tra piazzole di testate opposte sullo stesso lato, aperto tra le due della stessa testata (il disegno del datasheet è stato letto solo come testo).
- D7: da SMBJ18CA a SMBJ16CA (stessa impronta SMB). SUPERATO: vedi sezione successiva, D7 è tornato SMBJ18CA. Limita a 26 V invece di 29,2 V: dentro i 30 V di Q5 e i 26 V del modulo. Lavoro 16 V contro 14,8 V di carica.
- Piste: ingresso a 1,0 mm rifatto (J10 -> RI1 -> L2 -> D1). ADC_IN ora passa sotto D1 e D7 (X 171) e poi a Y 42,3. Tolti 10 via di cucitura sotto i nuovi componenti, aggiunti 3. Riferimenti J10 e J11 spostati.
- Invariati perché adeguati: D1 STPS2L60 (2 A, 60 V), FB4 (2 A, media sotto 1 A), FB2, piste.
- Controlli: ERC 0 errori; DRC con parità solo le 49 note già note; revisione indipendente senza errori di collegamento.
- Punti aperti: il TVS (come prima) non regge un avviamento a 24 V o un load dump, in quel caso si sacrifica; nessuna protezione dagli impulsi negativi prima di D1; il PTC a oltre 55-60 °C con trasmissione 2G continua su più slot può intervenire; ACM7060 e PTC non sono AEC-Q200. Nessun impatto sul contenitore: altezza massima 3,5 mm, connettori e fori fermi.
- Copia precedente in _tmp_claude/old/pre_input/.

## 11-12-2026: protezioni automotive sull'ingresso 12 V (TVS, stacco per sovratensione)

Scheda NON ingrandita: dimensioni, fori e connettori invariati, nessun impatto sul contenitore (parti nuove alte al massimo 2,4 mm).

Catena ora: J10 -> RI1 -> L2 -> EXT_12V (D12 verso massa) -> D1 -> VIN_PROT -> Q7 -> EXT_PWR (C1, C31, D7, buck, interruttore modem Q5).

- D12 SMBJ33CA (SMB) tra EXT_12V e massa, (178,4; 24,1). Lavoro 33 V: non conduce con avviamento a 24 V né con load dump soppresso a 35 V; limita gli impulsi ISO 7637-2 (1, 2a, 3a/3b) a circa +/-53 V. Sulla stessa impronta va anche una versione da 1 kW (per esempio 1KSMB33CA) per avere più margine.
- D1: da STPS2L60 (60 V) a STPS2H100A (100 V), stessa impronta SMA. Serve per gli impulsi negativi: C1 carico più i 53 V di D12 fanno circa 67-75 V.
- Stacco per sovratensione: Q7 AO4421 (SO-8, -60 V, 40 mohm, LCSC C33484) in serie dopo D1, (153,7; 25,0). Q8 MMBT3906 con D14 BZT52B18S (18 V, 2 %), R56 4k7 e R57 2k2 apre Q7 quando VIN_PROT supera circa 18,5 V (finestra circa 18,1-19,2 V a 25 °C) e lo richiude al rientro. D13 BZT52C12S limita Vgs a 12 V; C43 100 nF + R55 180k danno l'avvio morbido (circa 20 ms). A valle non arrivano più di circa 20 V; durante la sovratensione la scheda è spenta e riparte da sola.
- D7 riportato a SMBJ18CA (con lo stacco a monte non deve condurre in continuo: Vbr minima 20 V).
- RI1: da MF-LSMF185/33X a Littelfuse 2920L260/33 (stessa impronta 2920): tenuta 2,6 A a 23 °C (circa 1,5 A a 85 °C), intervento 5 A, 33 V. Risolve il limite a caldo.
- PCB: componenti nella fascia alta (Y 22-28). VIN_PROT a 1 mm da D1 fino a Q7; i drain di Q7 scendono sulla dorsale EXT_PWR; nuovo collegamento EXT_PWR tra C1 e D7. Tolti 11 via di cucitura, aggiunti 5. Riferimenti serigrafici di D12, D13, D14, R55, R56, R57 nascosti per mancanza di spazio (vedi schema e file di piazzamento); spostati quelli di C31 e R30.
- Nuova impronta OVMS:D_SOD-323 e modello 3D; nuovi simboli OVMS:Q_PNP_BEC e OVMS:D_Zener_V.
- Controlli: ERC 0 errori; DRC con parità solo le 49 note già note; revisione indipendente: collegamenti, orientamenti e continuità corretti.
- Limiti che restano: load dump NON soppresso (ISO 16750-2 prova A, 87-101 V) non si regge con parti di questa taglia (D12 va in corto e il PTC interviene); isolamento minimo 0,2 mm sulle reti a 53 V; codici LCSC di D12, D13, D14, Q8, D1 e RI1 da verificare; resta da controllare col tester il verso degli avvolgimenti del choke L2.
- Copia precedente in _tmp_claude/old/pre_prot/.

## 11-12-2026: condensatori ceramici sull'ingresso e tensione di C1

- C44 100 nF 100 V X7R (0603) in parallelo a D12, tra EXT_12V e massa, a (173,2; 24,1): assorbe i fronti veloci (impulsi 3a/3b). R55 spostato a (170,4; 24,2) per fargli posto.
- C45 4,7 uF 50 V X7R (1206) su EXT_PWR accanto a D7, a (169,3; 41,3): assorbe la corrente che passa nei microsecondi prima che Q7 apra.
- C1: il valore non riportava la tensione. Ora è indicato 470 uF 35 V (stessa impronta 8x10,5); con lo stacco a monte vede al massimo circa 20 V. All'ordine scegliere un 35 V.
- Tolti 3 via di cucitura, aggiunti 2. Riferimenti di C44 e C45 nascosti; spostati quelli di D7 e R29.
- Scheda non ingrandita, contenitore invariato.
- Controlli: ERC 0 errori; DRC con parità solo le 49 note già note, 0 non collegati.
- Copia precedente: i file del passo prima sono in /pcb-kicad/prot_work/final della cartella condivisa del progetto.

## 11-12-2026: codici LCSC verificati (alimentazione, protezioni, interruttore modem)

Controllati su lcsc.com e jlcpcb.com il 11-12-2026; il campo LCSC è scritto nei simboli (fogli Power&USB, Connectors, Modem) e nelle impronte del PCB. Le giacenze cambiano: ricontrollare prima dell'ordine.

| Rif | Componente | LCSC | Note |
|---|---|---|---|
| Q7 | AO4421 (AOS, SOIC-8, -60 V 6,2 A 40 mohm) | C33484 | Extended |
| Q8 | MMBT3906LT1G (onsemi, SOT-23) | C53444 | Extended |
| D12 | SMBJ33CA (Littelfuse, SMB, bidirezionale) | C83325 | Extended; se manca al montaggio JLCPCB: ST SMBJ33CA-TR C78773 |
| D13 | BZT52C12S (JSCJ, SOD-323, 12 V) | C14643 | Extended |
| D14 | BZX384-B18 (Nexperia, SOD-323, 18 V 2 %) | C118047 | SOSTITUITO: il BZT52B18S non è a catalogo; stessa piedinatura e stessa finestra 17,6-18,4 V |
| D1 | STPS2H100A (ST, SMA, 100 V 2 A) | C81548 | Extended |
| D7 | SMBJ18CA (Littelfuse, SMB) | C83327 | Extended |
| RI1 | 2920L260/33DR (Littelfuse, 2,6 A 33 V) | C22870534 | Extended, giacenza bassa; equivalente LUTE 2920L260/33GR C19078751 |
| L2 | ACM7060-701-2PL-TL01 (TDK) | C78246 | Extended |
| C1 | 330 uF 35 V 10x10,2 (Panasonic EEEFK1V331P, serie FK, 5000 h a 105 gradi) | C128512 | Extended; scelto da Mirko al posto del 470 uF Honor C5456767 |
| C44 | 100 nF 100 V X7R 0603 (Murata GRM188R72A104KA35D) | C77058 | Extended |
| C45 | 4,7 uF 50 V X7R 1206 (Murata GRM31CR71H475KA12L) | C77096 | Extended |
| C41, C42, C43 | 100 nF 50 V X7R 0603 (Yageo) | C14663 | Basic |
| C40 | 1 uF 50 V X5R 0603 (Samsung CL10A105KB8NNNC) | C15849 | Basic |
| R55 | 180k 1 % 0603 | C22827 | UNI-ROYAL |
| R56 | 4k7 1 % 0603 | C23162 | UNI-ROYAL, Basic |
| R57 | 2k2 1 % 0603 | C4190 | UNI-ROYAL, Basic |
| R52 | 22k 1 % 0603 | C31850 | UNI-ROYAL, Basic |
| R53 | 10k 1 % 0603 | C25804 | UNI-ROYAL, Basic |
| R54 | 100k 1 % 0603 | C25803 | UNI-ROYAL, Basic |
| Q5 | AO4407A (AOS, SOIC-8) | C16072 | Extended, giacenza bassa (alcune centinaia) |
| Q6 | BSS138LT1G (onsemi, SOT-23) | C82045 | Extended |

Verifiche dopo la modifica: ERC 0 errori (12 avvisi noti), DRC con parità schema 49 voci note, nessuna differenza di campi. Copie precedenti in _tmp_claude/old/pre_lcsc.

## 11-12-2026: C1 diventa Panasonic 330 uF 35 V da 10 mm

- C1: Panasonic EEEFK1V331P (LCSC C128512), 330 uF 35 V, diametro 10 mm, altezza 10,2 mm (10,5 max), come l'altezza del vecchio 8x10,5. Impronta nuova OVMS:CP_Elec_10x10.5 (libreria KiCad, base 10,3 x 10,3 mm) con modello 3D in OVMS.3dshapes.
- PCB: C1 spostato da (161,75; 34,05) a (161,75; 34,5), stessa rotazione; piazzole a +/-4,2 mm; nessuna traccia modificata. Riferimento di C1 al centro dell'impronta (sotto il componente), riferimento di R53 nascosto, spostati quelli di C43 e C41.
- Verifiche: ERC 0 errori (12 avvisi noti), DRC con riempimento zone e parità 49 voci note, 0 non collegati. Zone riempite e salvate. Copie precedenti in _tmp_claude/old/pre_c1.

## 12-12-2026: JP1 per la scheda modem OVMS_Modem al posto del Waveshare U15

- Tolto U15 con le sue piste. JP1 (`OVMS:OVMS_Modem_Socket_2x14_P2.00mm`) a (119,16; 92,8), rotazione 90 gradi:
  pin pari sulla fila x 119,16, pin dispari sulla fila x 159,8; pin 1 a (159,8; 92,8), pin 28 a (119,16; 66,8).
  Allineamento controllato sui pad del JP1 della scheda modem (rotazione pura, nessuna specchiatura).
- MDM3D (`OVMS:OVMS_Modem_3D`) nella stessa posizione e rotazione di JP1: solo modello 3D del modem a 6,3 mm.
  Sagoma del modem sulla mainboard: X 116,7-162,2, Y 45,0-117,1. Sotto ci sono solo parti basse (al massimo circa 1,8 mm).
- J8 spostato di +2,5 mm in X (da 168,5 a 171,0).
- Piste: prima passata con un router a griglia e Freerouting 2.6.0; la revisione Opus l'ha giudicata da correggere
  (lato B troppo usato, massa B.Cu spezzata in 9 pezzi). Seconda passata:
  - MDM_CTS, MDM_RTS, MDM_RST (tratto JP1-U5), MOD_RI, MOD_TXD, MDM_EN, ESP_IO0 rifatte con Freerouting con piste su
    B.Cu rese 6-8 volte più costose (file `.rules`) e una fascia vietata di 0,75 mm lungo il bordo;
  - CAN2_L rifatto a mano: attraversa la fila di JP1 nello stesso varco di CAN2_H (H su F.Cu, L su B.Cu per 3 mm);
  - +3V3 a 0,6 mm verso U5 (vicino a J8) e verso JP1.1; resta a 0,4 mm il tratto che passa tra i pin 10 e 12 di JP1
    (il varco tra i pad è 0,8 mm); VIN_MOD a 1,0 mm (un tratto a 0,9 mm);
  - JP1.28 (GND) con collegamento pieno alla zona e 2 vie GND vicine; 20 vie di cucitura nelle isole di massa deboli;
    tolte le vie GND nuove che erano sotto U5 e U10.
- Risultato: piste su B.Cu 937 mm (prima della modifica 864, dopo la prima passata 1174); massa su B.Cu in 3 pezzi
  come prima (pezzo principale 8217 mm2, prima 8088); vie 497 (prima 407).
  Coppie CAN (H/L in mm): CAN1 26,0/24,3, CAN2 27,8/24,6, CAN3 26,7/24,1 (prima 25,1/23,0, 26,7/24,1, 26,7/24,1).
- Verifiche: DRC con parità 0 non collegati, 0 errori, 21 avvisi già noti; ERC 0 errori. Zone riempite e salvate.
- Copie: `_tmp_claude/old/pre_modem_custom/`, `_tmp_claude/old/pre_layout_fix/`.

## 12-12-2026 (pomeriggio): terza passata sulle piste del modem e serigrafia del pin 1

Motivo: seconda revisione Opus "da correggere". I valori qui sotto sostituiscono quelli della sezione precedente.
- MDM_EN (PWRKEY) e MDM_RST (RESET) rifatti con Freerouting tenendoli fuori dalle prese RJ12 (prima passavano
  dentro J2, a 0,2 mm dal pad 1). Via di MDM_RST spostato da (169,82; 82,04) a (167,8; 80,0), lontano dallo schermo di J2.
- MOD_RI da 120 a 59 mm (non passa più lungo il bordo sinistro). MOD_TXD rifatto (62 mm, 7 vie).
- MDM_RTS: primo tratto di nuovo su F.Cu come prima (vedi punto aperto Y1).
- Tolti 13 segmenti o vie doppi, lo spezzone GND tra i pin 14 e 16 di JP1 e uno spezzone di CAN2_H; aggiunte 3 vie GND
  nel pezzo di massa B.Cu vicino a J8 (ora 5 collegamenti).
- JP1: in serigrafia freccia sul pin 1 e scritta "MODEM PIN 1" (1,0 mm, tratto 0,15 mm), anche nell'impronta di libreria.
- Numeri: piste B.Cu 980 mm, F.Cu 3032 mm, vie 500; massa B.Cu in 3 pezzi (8155, 333, 71 mm2).
  CAN H/L: CAN1 26,0/24,4, CAN2 27,8/24,6, CAN3 26,7/24,1 mm.
- Verifiche: DRC con parità e zone riempite 0 non collegati, 0 errori, 21 avvisi già noti; ERC 0 errori, 11 avvisi
  già noti. `OVMS_Mainboard_drc_violations.json` rigenerato.
- Punti aperti del layout:
  - Y1 (quarzo di CAN2) resta a sinistra della fila pari di JP1: le piste OSC1/OSC2 passano tra i pin 18/20 e 22/24
    a 0,225 mm dai pad, e MDM_RTS passa tra i pad di Y1. Spostare Y1, C25 e C26 sopra U13 richiede di rifare VIN_MOD
    (12 V, 1 mm) che passa a Y 70,75: non fatto, da decidere.
  - Differenza H/L delle coppie CAN oltre 1 mm (CAN2 3,2 mm; era già 2,6 mm prima del modem); CAN2_L sotto per 3 mm.
  - Piste B.Cu tra i pad THT di JP1: CAN2_L (Y 73,8) e SP_INT2 (Y 91,75, tra i pin 1 e 3).
  - Vie nei courtyard nuove: J8 (6), U10 (EGPIO_2), U5 (MDM_EN, ESP_IO0). Coperte da maschera.
  - Punte acute lasciate dal router (U13_OSC2, +3V3, SP_INT1, SP_CLK, VIN_MOD, EXT_PWR): solo estetiche.
- Copie: `_tmp_claude/old/pre_layout_fix2/`, `_tmp_claude/old/pre_layout_fix3/`.

## 12-12-2026 (sera): ottimizzazione del PCB dopo il modem

Richiesta di Mirko: "fai tutto quello che serve per migliorare e ottimizzare il PCB". Scheda non ingrandita.
- **Y1, C25, C26** (quarzo 16 MHz di U13, CAN2) spostati sopra U13, dal lato dei pin OSC: Y1 da (116; 75) rot. -90 a
  (126; 68,3) rot. 0; C26 da (112; 73,15) a (124,15; 65,3); C25 da (112; 76,85) a (127,85; 65,3) rot. 180.
  OSC1/OSC2 ora 7,5/11,9 mm e non attraversano più la fila di JP1. GND dei condensatori uniti con pista da 0,4 mm e via
  a (126; 65,3); vie GND anche a (122,15; 67), (132,75; 66), (134,25; 74). Y2 (CAN3) resta dov'era: il suo canale non
  ha il problema di JP1, quindi la differenza di disposizione tra i due quarzi è voluta.
- **VIN_MOD** (12 V modem, 1,0 mm) rifatto: da JP1.24 sale a X 120,8, passa a Y 62,9 sopra il gruppo del quarzo e
  scende a FB4. Distanze minime: +3V3 0,70 mm, OSC2 1,30 mm, pad del quarzo 1,43 mm, OSC1 0,32 mm (solo un angolo vicino
  al pin 9 di U13). Striscia di massa F.Cu tra 12 V e quarzo. Via GND spostata da (125,5; 62,0) a (125,5; 61,3), tolte
  quelle a (120,41; 66,8) e (131,93; 63,55).
- **SP_CLK** su B.Cu spostato da X 128,34 a X 130,8: non passa più sotto il quarzo.
- **Coppie CAN**: aggiunta un'ansa sulla L tra TVS e presa (X 173,2-175,2; ampiezza 0,8 / 1,6 / 1,3 mm per CAN1/2/3),
  che compensa i 2,5 mm in più del pin H della presa RJ12. Lunghezze H/L: CAN1 25,99/25,98, CAN2 27,81/27,77,
  CAN3 26,69/26,72 mm. Una via GND spostata da (173,45; 89,95) a (174,2; 90,9).
- **JP1 e MDM3D** bloccati e nel gruppo MODEM_JP1 (si spostano insieme). JP1 escluso dal file di posizione, anche
  nell'impronta di libreria: i due zoccoli si montano a mano.
- Numeri: B.Cu 980 mm, F.Cu 3046 mm, vie 502; massa B.Cu in 3 pezzi come prima.
- Verifiche: DRC con parità e zone riempite 0 non collegati, 0 errori, 21 avvisi già noti; ERC 0 errori, 11 avvisi
  già noti. Revisioni Opus: layout+CAN e indipendente "da correggere" (SP_CLK sotto il quarzo, 12 V vicino a +3V3 e
  al quarzo, JP1 in distinta/posizioni); dopo le correzioni ricontrollo Opus dei punti: **OK**.
- Punti aperti: angolo VIN_MOD a 0,32 mm da OSC1 (accettato); CAN2_L su B.Cu per 3 mm; piste B.Cu tra i pad THT di
  JP1 (CAN2_L, SP_INT2); vie nei courtyard di J8/U5/U10; modello 3D di D11 da `${KICAD10_3DMODEL_DIR}` che non esiste
  nell'installazione (già prima); distinta: JP1 = 2 zoccoli C2938436 (vedi `LEGGIMI.md`).
- Copie: `_tmp_claude/old/pre_ottimizza/`, `_tmp_claude/old/pre_ottimizza2/`.

## 12-12-2026: modello 3D del LED D11

- D11 (WS2812B-2020) puntava a `${KICAD10_3DMODEL_DIR}/LED_SMD.3dshapes/LED_WS2812B-2020_PLCC4_2.0x2.0mm.step`, che non
  esiste: non è installato e non c'è nemmeno nella libreria ufficiale kicad-packages3D (controllata il 12-12-2026:
  in LED_SMD.3dshapes ci sono solo i WS2812B 5050, Mini 3535 e WS2812 PLCC6). Nel 3D il LED non si vedeva.
- Nuovo modello `OVMS.3dshapes/LED_WS2812B-2020_PLCC4_2.0x2.0mm.wrl`, disegnato per questo progetto: corpo
  2,0 × 2,0 × 0,84 mm, 4 terminali sui pad, segno sul pin 1. Percorso `${KIPRJMOD}` sulla scheda e nell'impronta di libreria.
- Ora nessun modello del PCB punta fuori dal progetto e tutti i file esistono. DRC con parità invariato (0 errori,
  21 avvisi noti). Copia: `_tmp_claude/old/pre_led3d/`.

## 12-12-2026 (sera) — D11 in linea con i pulsanti S1 e S2

- Richiesta di Mirko: LED centrato sulla linea dei pulsanti e alla stessa distanza.
- D11 spostato da (142,9; 133,05) a **(140,75; 134,25)**, rotazione 90°, sulla stessa linea di S1 (147,25; 134,25) e S2
  (153,75; 134,25). Il passo è di 6,5 mm tra D11 e S1, come tra S1 e S2.
- Per fare posto sono stati spostati anche:
  - Q4 a (141,4; 130,9), rotazione 180°;
  - R50 a (143,65; 127,9), rotazione 0°;
  - C39 a (138,6; 133,7), rotazione −90°, vicino al pin VDD di D11.
- Riferimenti serigrafici di C39, D11 e R50 riposizionati.
- Piste rifatte:
  - RGB_VDD e il collegamento GND di D11 e C39, a mano;
  - +3V3 di Q4 e R50 verso la dorsale;
  - RGB_PWR_N, D11-DIN e i tratti vicini di SD_CLK e SD_DATA0, con Freerouting.
  - Le altre piste sono state bloccate e sono rimaste ferme.
- Verifiche: DRC con parità rifatto sul file finale.
  - 0 non collegati, 0 errori di parità.
  - 12 drill_out_of_range (U5, già noti) e 9 lib_footprint_mismatch (già noti). Nessuna sovrapposizione di serigrafia.
- Ho controllato il render 3D: D11, S1 e S2 sono allineati.
- Copia di sicurezza: `_tmp_claude/old/pre_led_linea/`.
- J4, J5 e J6 (ponticelli a stagno della terminazione CAN) non hanno un modello 3D di proposito: sono solo pad di rame, sopra non si monta niente.

## 12-12-2026 (sera, seconda versione) — piste del LED rifatte a mano

- La revisione indipendente della versione precedente ha dato "approvato con osservazioni".
  - Le piste fatte con Freerouting avevano troppe vie, alcune dentro i courtyard di S1 e S2, e larghezze ridotte.
  - SD_DATA0 passava sotto Q4.
  - Erano rimasti residui lontani dal LED (CAN2_H, piazzole di Y1).
  - Q4 era sotto il tubo del LED nel contenitore.
  - La sezione precedente di questo diario diceva "GND a mano" e "le altre piste ferme": non era vero.
- Ho buttato quella versione. Sono ripartito dalla copia `_tmp_claude/old/pre_led_linea/` e ho rifatto tutto a mano.
  La versione scartata è in `_tmp_claude/old/pre_led_linea2/`.
- Posizioni:
  - D11 (140,75; 134,25) a 90°, invariato rispetto alla versione precedente;
  - Q4 (141,2; 130,7) a 270°: il corpo dista 2,9 mm dall'asse del LED;
  - R50 (142,0; 127,9) a 0°;
  - C39 (138,0; 134,12) a 270°: il corpo dista 2,35 mm dall'asse del LED.
- Piste:
  - RGB_VDD da 0,4 mm, da Q4.3 a D11.4 e da C39.1 a D11.4;
  - Q4.2 ed R50.1 sulla dorsale +3V3 da 0,6 mm;
  - RGB_PWR_N: R50.2 → gate → nuova via (142,6; 131,9) → tratto B.Cu che si unisce alla pista esistente verso U5. Le vie restano 2, come prima;
  - D11-DIN dalla via esistente (144,2; 131,6), con 2 vie come prima;
  - GND di D11 alla via esistente (144,25; 133,97); nuova via GND (136,9; 134,9) per C39. Le vie GND (143,47; 129,45) e (144,09; 127,78) sono rimaste;
  - SD_DATA0: lo stesso percorso di prima, abbassato a Y 136,55 sotto il LED (circa 2 mm più lungo);
  - SD_CLK: via spostata da (142,26; 127,98) a (143,6; 126,64), con 2,7 mm in più su B.Cu, numero di vie invariato.
- I riferimenti serigrafici di Q4, R50, C39 e D11 sono stati spostati.
- Ho confrontato il file con la copia: sono cambiati solo D11, Q4, R50 e C39 e le piste di RGB_PWR_N, RGB_VDD, D11-DIN, SD_CLK, SD_DATA0 e un tratto locale di +3V3 e GND.
- Verifiche sul file finale:
  - DRC con parità: 0 non collegati, 0 errori di parità, 12 drill_out_of_range e 9 lib_footprint_mismatch, già noti;
  - ERC: 11 avvisi, già noti;
  - render 3D controllato.

## 12-12-2026 (sera) — revisione della seconda versione del LED

- Verdetto della revisione indipendente: **approvato con osservazioni**.
  - Richiesta soddisfatta, circuito corretto.
  - Nessun cambiamento lontano dal LED.
  - DRC con parità: 0 errori. ERC: 11 avvisi noti.
- Correzioni a questo diario (le sezioni precedenti restano com'erano):
  - Le posizioni di Q4, R50 e C39 della prima versione (Q4 a (141,4; 130,9) a 180°, ecc.) sono superate. Valgono quelle della seconda versione.
  - SD_CLK nel totale è **più corta** di 1,1 mm (12,32 → 11,21 mm). Su B.Cu ha 0,79 mm in più, non 2,7 mm.
  - R50.1 è sulla dorsale da 0,6 mm. Q4.2 la raggiunge con un tratto da 0,4 mm che si innesta a metà, in (139,32; 129,76).
- Corretto dopo la revisione: tolto uno spezzone da 0,11 mm sul gate di Q4. Il percorso R50.2 → gate → via ora è
  (142,82; 129,2) → (142,36; 129,66) → (142,6; 129,9) → (142,6; 131,9).
  - DRC con parità rifatto: 0 non collegati, 0 errori di parità, solo i 21 avvisi noti.
  - Copia: `_tmp_claude/old/pre_led_gate/`.
- Lasciato com'è e accettato:
  - La via RGB_PWR_N (142,6; 131,9) è dentro il courtyard di Q4 ma non sotto il corpo. Per toglierla da lì bisognerebbe rifare anche D11-DIN.
  - I courtyard di Q4–D11 (0,02 mm) e Q4–R50 (0,06 mm) quasi si toccano, ma senza sovrapporsi.

## 12-12-2026 (notte) — modifiche per la produzione JLCPCB

- Fori termici del pad 41 di U5 (12 fori) portati da 0,2 a 0,3 mm, minimo di JLCPCB (anche nell'impronta
  `OVMS.pretty/ESP32-S3-WROOM-1U.kicad_mod`).
- Percorso 12 V allargato e rinforzato con zone in rame su F.Cu (una per net, priorità sopra la massa,
  corridoio di 1,5 mm attorno alle piste): IN_12V, IN_GND, L2_12V, EXT_12V, VIN_PROT, EXT_PWR, MDM_PWR,
  VIN_MOD. Nessuna via sul percorso 12 V. Sezione minima di rame: 1,8–3,0 mm sulle reti principali,
  VIN_PROT 1,17 mm (circa 2,7 A) tra R57 e C1. Misura con `../_tools/xsec.py`.
- Via +3V3 spostata da (147,686; 57,051) a (149,85; 57,850) e via GND da (122,15; 67) a (122,6; 67)
  per fare spazio alle zone.
- Limiti noti accettati da Mirko: D1 (2 A), FB4 (2 A) e RI1 (2,6 A a 23 °C) non sono da 3 A continui.
- DRC con parità dopo le modifiche: 0 errori, 0 non collegati (avvisi: 9 lib_footprint_mismatch,
  2 via_dangling). ERC: 11 avvisi lib_symbol_mismatch.
- Copie: `_backup_2026-12-12_prima_produzione/` (originale, dopo fori 0,3, piste allargate, zone v1).

## 12-12-2026 (notte) — STATUS del modem su IO19

- Nuova net `MDM_STATUS`: JP1 pin 16 (STATUS del modem, 3,3 V dal TXS0104E della scheda modem) → U5 pad 13 (IO19).
  Nessun componente aggiunto (pull-down interno dal firmware).
- Pista da 0,2 mm con 5 vie. Il primo percorso (Freerouting) chiudeva un'isola di massa attorno alla via
  di C33 e, nella seconda versione, spezzava il piano GND su B.Cu (da 4 a 6 pezzi, segnalato dalla revisione Opus).
  Percorso finale, in parte a mano: da JP1 pin 16 su B.Cu in diagonale verso nord-est, parallela a SP_CLK a 2 mm,
  via a (129,5; 68,46), tratto F.Cu fino alla via (133,2; 74,0), poi B.Cu verticale x = 133,2 fino a y 96,1 e
  diagonale fino alla via (146,71; 102,48); da lì F.Cu, B.Cu e F.Cu fino a U5 pad 13 (percorso di Freerouting).
  Piano GND su B.Cu di nuovo in 4 pezzi come prima della modifica.
- DRC con parità: 0 errori, 0 non collegati (avvisi: 9 lib_footprint_mismatch, 2 via_dangling, come prima).
  ERC: 11 avvisi lib_symbol_mismatch, come prima.
- File di produzione rigenerati in `produzione_2026-12-12/`. Copia: `_tmp_claude/old/pre_mdm_status/`.
- Seconda revisione Opus: **approvato con osservazioni**. Cambia solo la net MDM_STATUS (19 segmenti, 5 vie,
  84 mm); piani GND invariati come numero di pezzi; Gerber nello zip uguali al PCB.
  Osservazioni accettate: il tratto B.Cu a x = 133,2 (y 74–96) e la diagonale vicino a JP1 passano sotto segnali
  F.Cu (SPI, CAN2, U13_OSC2, U13_RTS) e allungano il loro ritorno di massa; rischio basso su 2 strati a pochi MHz.
  Da ricordare al collaudo: a modem spento misurare IO19; se il TXS0104E del modem lo tiene alto con il suo
  pull-up interno, il firmware non deve usare STATUS da solo per dire "modem acceso".
