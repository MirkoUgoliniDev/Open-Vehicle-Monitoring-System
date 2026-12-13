# OVMS Mainboard v3.3 - schematico KiCad ricostruito

Ricostruito pin per pin da `board/Mainboard_SCH_v3.3_20211213.pdf` (6 fogli, origine Altium).
Apri `OVMS_Mainboard.kicad_pro` con KiCad 10: i file sono in formato KiCad 7 e vengono convertiti al primo salvataggio.

## Struttura
Foglio radice + 5 sottofogli come l'originale: Power&USB, MCU, Expansion (CAN + JP1), Connectors, Storage.
Stile "a etichette": ogni pin ha la sua net label (le net tra fogli sono global label). La connettività è completa; il disegno può essere riordinato a piacere.

## Verifica fatta
- Netlist esportata con kicad-cli confrontata con la netlist attesa ricavata dai PDF: 96/96 net identiche, 110 componenti.
- Footprint assegnati a tutti i componenti, tutti presenti nelle librerie standard KiCad, tranne `OVMS:ESP32-WROVER` e `OVMS:Header_2x14_Split_P2.00mm_Rows40.64mm` (JP1), inclusi nella libreria `OVMS.pretty` del progetto.
- ERC non eseguito qui (kicad-cli 7 non lo supporta): lancialo in KiCad 10.

## Punti da verificare (dall'originale)
1. IO0 e IO2 dell'ESP32 sono uniti nello schematico originale (net ESP32_IO0 + SD_DATA0 con giunzione). Riprodotto così: net SD_DATA0.
2. R22 (470R) e R25 sulle linee TXD/RXD del CP2102: nell'originale le net label uguali ai due capi cortocircuitano le resistenze. Qui sono in serie (net CP_TXD/CP_RXD), come chiaramente voluto.
3. R25: lo schematico dice 12K, la BOM dice 470R. Usato 12K (schematico), ma 470R (come R22) è probabilmente il valore giusto.
4. R31, R32 (10K pull-up RESET degli MCP2515) presenti nello schematico ma non nella BOM; R2 è probabilmente il 17° pezzo della riga 10K (la riga elenca 16 ref con quantità 17).
5. CP2102: pad centrale EP (29) collegato a GND (da datasheet, non disegnato nell'originale).
6. S8050: simbolo con pinout SOT-23 1=B 2=E 3=C (verificare con il componente acquistato).
7. microSD ora con simbolo Hirose DM3AT (come il footprint): DET_B (9) = SD_DET, DET_A (10) e SHIELD (11) a GND; shield USB (pin 6) a GND.
8. RF1/RF2 (GPS/GSM): nell'originale nessun pin collegato.
9. DA26: CAN3 su pin 16/6 e SW_12V su 18, mentre HUD.txt indica "CAN primario" su 16/6 e +12V su 18: coerente con lo schematico, da confermare.
10. Footprint passivi: 0603 (0805 per 1uF/10uF e ferriti), da confermare misurando il PCB.

## Modifica 07-12-2026: RF3 antenna Wi-Fi esterna
- Aggiunto RF3 (valore WIFI) nel foglio Connectors, accanto a RF1/RF2: stesso simbolo Conn_Coaxial e stesso footprint SMA_Amphenol_901-144_Vertical. Massa a GND, pin centrale non collegato (come RF1/RF2): il segnale arriva con un pigtail coassiale.
- U5 diventa ESP32-WROVER-IE-N16R8 (16 MB flash, 8 MB PSRAM): stesso ingombro 18x31,4 mm e stessa piedinatura a 38 pin del WROVER, ma al posto dell'antenna sul PCB ha il connettore U.FL/IPEX. Footprint OVMS:ESP32-WROVER invariato.
- Collegamento: pigtail U.FL (IPEX MHF1) -> SMA dal modulo a RF3, poi antenna 2,4 GHz esterna. Con l'IE l'antenna interna non c'è: il WROVER standard non può usare RF3.
- `OVMS_Mainboard_schematico.pdf` non è aggiornato: riesportalo da KiCad.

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

## 12-12-2026: scheda modem OVMS_Modem su JP1 al posto del modulo Waveshare

Richiesta di Mirko: mettere sulla mainboard la nuova scheda modem (progetto `../OVMS_Modem`, SIM7600G) al posto
del modulo Waveshare SIM7600G-H, con un modello 3D completo del modem che si possa mostrare o nascondere nella vista 3D.

Schematico (foglio `modem_ws.kicad_sch`):
- Tolti U15 (Waveshare), Q3, R40, R41, R42, R43, C36 (100 uF: il modem ha i suoi condensatori d'ingresso) e #FLG07.
  Tolto anche il simbolo `KiCadGen:SIM7600-Module` rimasto nella cache del foglio.
- Aggiunto JP1, simbolo nuovo `OVMS:Conn_02x14_Odd_Even`, impronta `OVMS:OVMS_Modem_Socket_2x14_P2.00mm`
  (due zoccoli femmina 1x14 passo 2,00 mm, file a 40,64 mm, Kinghelm KH-2FH-1X14P-H4.3, LCSC C2938436, 2 pezzi).
- Piedinatura presa dal JP1 della scheda modem: 1 +3V3, 11 MOD_RXD (da IO18 via R39), 13 MOD_TXD (verso IO17 via R38),
  14 MOD_NET (TP8), 15 MDM_EN (IO38, PWRKEY), 17 MDM_RST (IO41, RESET), 18 MDM_CTS (IO39), 19 EGPIO_2 (IO42, DTR),
  20 MDM_RTS (IO21), 21 MOD_RI (TP9), 24 VIN_MOD (12 V da Q5 tramite FB4 e C32), 28 GND. Gli altri 16 pin non collegati.
- **Polarità cambiate per il firmware**: RESET ora è **attivo alto** (Q3 sulla scheda modem); PWRKEY resta alto = premuto
  (Q2 sulla scheda modem). EGPIO_1 (IO40) non va più al modem. STATUS e FLIGHTMODE non collegati.
  Aggiornati `ESP32_CONNESSIONI.md`, `MAPPA_PIN_ESP32S3_FIRMWARE.md` e `HANDOFF_FIRMWARE.md`.
- IO41 al reset: il datasheet ESP32-S3 (versione 2.2, tabella dei pin) indica per MTDI nessun pull-up o pull-down,
  quindi il modem non va in reset da solo all'accensione (R20 sulla scheda modem tiene spento il transistor).

Modelli 3D e impronte nuove:
- `OVMS.pretty/OVMS_Modem_Socket_2x14_P2.00mm.kicad_mod` (fatta a mano sulle quote del JP1 del modem) con due modelli
  `OVMS.3dshapes/PinSocket_1x14_P2.00mm_Vertical.step` (dalla libreria 3D di KiCad).
- `OVMS.pretty/OVMS_Modem_3D.kicad_mod` (MDM3D): impronta senza pad, tipo "non specificato", esclusa da distinta e
  posizioni. Porta il modello `OVMS.3dshapes/OVMS_Modem_SIM7600G.step`, esportato dal PCB di `../OVMS_Modem`, alzato
  di 6,3 mm. **Per nascondere il modem nel visualizzatore 3D** togliere la spunta ai modelli "non specificati/virtuali".

Verifiche (dopo l'ultima modifica): ERC 0 errori, 11 avvisi già noti; DRC con riempimento zone e parità
schematico/PCB 0 non collegati, 0 differenze, 21 avvisi già noti (12 fori dei via termici di U5, 9 impronte diverse
dalla libreria). Le 27 sovrapposizioni di courtyard del Waveshare sono sparite. Netlist e PDF rigenerati.
Revisioni con gli agenti Opus: vedi `HANDOFF_2026-12-12.md`.

Contenitore (`..\..\..\..\Case`): contorno, fori e connettori sul bordo invariati, scheda non ingrandita. Cambia
l'ingombro del modem: zoccoli alti 4,3 mm, scheda modem a 6,3 mm dalla mainboard, parte più alta del modem a circa
15,6 mm (condensatori elettrolitici). Il soffitto di 19 mm basta, ma `OVMS_case.py` e `Case/LEGGIMI.md` descrivono
ancora il Waveshare e vanno aggiornati. Antenne: pigtail U.FL-SMA di almeno 150 mm per GSM (RF2) e 80 mm per GPS (RF1).

Punti aperti:
- JP1 in distinta conta 1 pezzo, ma servono 2 zoccoli: da sistemare quando si preparano i file per JLCPCB.
- C2938436 ha poca giacenza (circa 42 pezzi al 12-12-2026); alternativa C22373849, da verificare.
- Pin 24 (12 V) e 28 (GND) portano tutta la corrente del modem (circa 1 A di picco a 9 V): verificare la portata dello
  zoccolo; un pin in più per 12 V e GND andrebbe previsto sulla scheda modem (non modificata da qui).
- Antenna AUX del modem senza SMA; TP7, TP8, TP9 restano sotto il modem montato.
- Copie di sicurezza: `_tmp_claude/old/pre_modem_custom/` (tutto il progetto prima del lavoro),
  `_tmp_claude/old/pre_layout_fix/` (PCB prima della seconda passata sulle piste),
  `_tmp_claude/old/pre_modem_custom_doc/` (documenti prima dell'aggiornamento).

## 12-12-2026 (sera): ottimizzazione del PCB e note di produzione per JP1

- Schematico invariato; modifiche solo al PCB (quarzo Y1 sopra U13, 12 V del modem, CAN di lunghezza uguale):
  dettagli in `PCB_LEGGIMI.md`. ERC 0 errori, DRC con parità 0 errori.
- **JP1 in produzione**: sono due zoccoli Kinghelm KH-2FH-1X14P-H4.3 (LCSC C2938436, giacenza 42 al 12-12-2026).
  JP1 è escluso dal file di posizione; nella distinta resta una riga da 1: **ordinare 2 pezzi** e saldarli a mano,
  oppure correggere la quantità a mano nella distinta per JLCPCB.
- **Verso del modem**: il connettore è simmetrico, il modem entra anche girato di 180° (3,3 V in corto). Sulla
  mainboard c'è solo la freccia "MODEM PIN 1". Una chiave meccanica o un distanziale richiedono una modifica alla
  scheda modem (non fatta da qui).
- IO41 (RESET del modem) senza pull-down: secondo il datasheet ESP32-S3 il pin non ha pull al reset; da confermare al banco.

## 12-12-2026 (sera) — LED D11 spostato: cosa cambia nel contenitore

- D11 è ora sulla linea di S1 e S2 e alla stessa distanza (6,5 mm). Nel PCB passa da (142,9; 133,05) a (140,75; 134,25).
- Nel contenitore (`Case/OVMS_case.py`) va cambiato `LED_XY` da (34,90; 5,97) a **(32,75; 4,77)**, cioè −2,15 mm in X
  e −1,2 mm in Y nelle coordinate del case. Ho ricavato le coordinate del case dalla posizione sul PCB: X − 108, 139,02 − Y.
- Il LED ora dista 6,5 mm dall'asse di S1 invece di 4,35 mm. Il taglio a mezzaluna del tubo del LED forse non serve più,
  e va controllato con `strumenti/check.py`. Vanno spostate anche la scritta "LED" sul coperchio e la nota in
  `Case/LEGGIMI.md`, che dice "a circa 4,5 mm dall'asse di S1".
- Il contenitore non è stato modificato da qui.

## 12-12-2026 (sera, seconda versione) — LED D11 e contenitore

- Le piste del LED sono state rifatte a mano (dettagli in `PCB_LEGGIMI.md`). D11 è rimasto a (140,75; 134,25), quindi nel case
  `LED_XY` diventa comunque **(32,75; 4,77)**.
- Q4 (corpo alto 1,2 mm) ora dista 2,9 mm dall'asse del LED, fuori dal tubo da 4,4 mm. C39 dista 2,35 mm, anche lui fuori.
  La nota della versione precedente non lo diceva.
- Gli assi del tubo del LED e del tubo-guida di RESET (diametro 6,4) distano 6,5 mm. Tra i due tubi restano circa 1,1 mm
  nel tratto basso del tubo del LED (diametro 4,4) e circa 0,5 mm nel tratto alto (diametro 5,6). Il taglio a mezzaluna
  non serve più. Il tratto rastremato forse si può eliminare.
- Sono calcoli fatti a mano dalle costanti di `OVMS_case.py`. Vanno controllati con `strumenti/check.py` dopo la modifica del case.

## 12-12-2026 (sera) — correzione della nota sul contenitore

- La cifra di "1,1 mm nel tratto basso" della nota precedente non ha senso: il tubo-guida di RESET parte a 9 mm sopra il PCB
  e il tratto basso del tubo del LED finisce prima. Conta solo lo spazio in alto, **circa 0,5 mm** tra il tubo del LED
  (diametro 5,6) e il tubo-guida di RESET. Con un ugello da 0,4 mm i due tubi rischiano di fondersi in stampa: conviene
  ridurre il tubo del LED o unire i due tubi.
- C39 è solo 0,15 mm fuori dal tubo del LED in pianta. È protetto dall'altezza: 0,8 mm contro il fondo del tubo a 1,29 mm.
- `Case/strumenti/bboxes.json` contiene ancora le posizioni vecchie di D11, Q4, C39 e R50: va rigenerato prima di usare `check.py`.

## 12-12-2026 (notte) — preparazione per la produzione JLCPCB

- Codici LCSC assegnati a tutti i componenti montati che non li avevano (elenco completo in
  `produzione_2026-12-12/OVMS_Mainboard_BOM_JLCPCB.csv` e nella mappa `../_tools/lcsc_OVMS_Mainboard.csv`).
  Il campo LCSC è nel file di mappa, **non ancora nei simboli dello schematico**.
- Scelte da ricordare: R29 da 500 kΩ sostituito in distinta da 499 kΩ 0,1 % (C515607); U1 C41240 con
  giacenza incerta (alternativa C52988840); U10–U12 C61643 circa 529 pezzi; D5/D6 C7434166.
- Giacenze controllate il 12-12-2026 tramite jlcsearch (dato non sempre affidabile): la verifica vera è
  quella di JLCPCB al caricamento della distinta.
- File di produzione in `produzione_2026-12-12/` (vedi `LEGGIMI_PRODUZIONE.md` e `DA_COMPRARE.csv`).
- Copia di sicurezza: `_backup_2026-12-12_prima_produzione/`.

## 12-12-2026 (notte) — STATUS del modem su IO19

- Schematico: JP1 pin 16 (foglio `modem_ws`) e IO19 di U5 (foglio `mcu`) collegati con l'etichetta globale
  `MDM_STATUS`; tolte le due crocette di non collegato e aggiornate le note dei fogli.
- Aggiornati `ESP32_CONNESSIONI.md`, `MAPPA_PIN_ESP32S3_FIRMWARE.md`, `HANDOFF_FIRMWARE.md` (`MODEM_GPIO_STATUS` = 19).
- PDF dello schematico e netlist riesportati. Dettagli del PCB in `PCB_LEGGIMI.md`.
