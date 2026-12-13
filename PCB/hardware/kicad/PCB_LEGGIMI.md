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
