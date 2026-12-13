---
paths:
  - "*.kicad_pcb"
  - "*.kicad_sch"
  - "OVMS.kicad_sym"
  - "OVMS.pretty/SIM7600G.kicad_mod"
---

# Requisiti SIMCom per il SIM7600G

Fonte: `Docs/SIM7600_Series_Hardware_Design_V1.08.pdf` (SIMCom). I numeri tra parentesi sono i capitoli
del PDF. Se un dubbio non è coperto qui, **apri il PDF** e cita capitolo e pagina. I comandi AT sono in
`Docs/SIM7500_SIM7600_Series_AT_Command_Manual_V3.00.pdf`.

## Alimentazione VBAT (3.1, 5.1, 5.2)
- [ ] VBAT tra **3,4 e 4,2 V**, tipico 3,8 V. Massimo assoluto 4,7 V.
- [ ] La tensione non scende **mai sotto 3,4 V**, nemmeno durante il picco di trasmissione da **2 A**
      (impulsi GSM ogni 4,615 ms). Caduta ammessa durante il picco: al massimo 300 mV.
- [ ] L'alimentatore e **tutti i componenti in serie** (induttore, ferriti, connettore) reggono picchi
      oltre 2 A.
- [ ] Condensatori di riserva su VBAT: **più di 300 µF** se l'alimentatore dà 2 A, altrimenti circa
      1000 µF. In più ceramici da 100 nF / 1 µF a bassa ESR per i disturbi.
- [ ] Condensatori **il più vicino possibile ai pad VBAT** (38, 39, 62, 63).
- [ ] Pista (o piano) VBAT **larga più di 2 mm** fino ai pad del modulo.
- [ ] **TVS su VBAT** vicino al modulo, tensione di lavoro 4,5–5 V (tabella 7: ESD5611N, ESD56151W05,
      WS05DPF-B, PESDHC2FD4V5BH…).
- [ ] Ferrite in serie di tipo adatto (BLM21PG300SN1D o MPZ2012S221A).
- [ ] Con ingresso a 12 V serve un buck; va scelto e disposto in modo che disturbi e ondulazione non
      peggiorino la radio.
- I due gruppi di pad VBAT (62/63 e 38/39) sono collegati dentro il modulo.

## Accensione, spegnimento, reset (3.2)
- [ ] **PWRKEY** (pad 3): attivo basso, ha già il pull-up interno a 1,8 V. **Nessun pull-up esterno**,
      mai tensione oltre 1,8 V. Comando con transistor verso massa. **Diodo ESD vicino al pad.**
- [ ] **RESET** (pad 4): attivo basso, pull-up interno 40 kΩ a 1,8 V. Nessun pull-up esterno.
      **Condensatore da 100 nF e diodo ESD vicino al pad.** Solo per reset di emergenza.
- [ ] Tempi per il firmware: accensione PWRKEY basso 100 ms minimo (tipico 500 ms); spegnimento
      2,5–5 s; reset 100–500 ms (tipico 200 ms). STATUS alto dopo circa 16 s, UART e USB pronte dopo
      circa 12 s.
- [ ] Non spegnere togliendo l'alimentazione se PWRKEY/RESET funzionano: si può rovinare la flash.
      Il taglio dell'alimentazione è solo l'ultima risorsa.

## UART e livelli logici (3.3, 5.1)
- [ ] Tutti i segnali digitali del modulo sono a **1,8 V**. Massimo assoluto 2,1 V: mai collegare
      3,3 V direttamente.
- [ ] Traslatore di livello verso i 3,3 V della mainboard, lato basso alimentato da **VDD_1V8**
      (pad 15, massimo 50 mA).
- [ ] UART come DCE: il TXD del modulo (pad 71) è un'uscita, RXD (pad 68) un ingresso.
      Velocità predefinita 115200.
- [ ] RI (69) uscita normalmente alta; DTR (72) ingresso con pull-up, basso sveglia il modulo.

## Pin di configurazione all'avvio (2.2)
- [ ] **USB_BOOT (pad 85)**: mai alto durante l'avvio normale. Alto verso VDD_1V8 all'accensione forza
      la modalità di scaricamento USB. SIMCom chiede **2 punti di prova** per poterlo fare a mano.
- [ ] **COEX1 (83), COEX3 (86), GPIO43 (50)**: mai pull-up durante l'avvio normale.
- [ ] Pin non usati **lasciati aperti**: VDD_AUX (44), USB_ID (16), SD, SDIO, SPI, I2C, PCM, HSIC,
      ADC, ISINK, USIM_DET (53), NC (42).
- Nota: nel nostro footprint alcuni pad hanno nomi diversi dal PDF (85 `BOOT_CFG0` = USB_BOOT,
  87 `BOOT_CFG1` = GPIO77, 27–36 `KBC/KBR` = SDIO, GPIO, HSIC). Fa fede il **numero** del pad.

## USB (3.4)
- [ ] `USB_DP` / `USB_DN` in coppia differenziale a **90 Ω ± 10 %**, corte, senza diramazioni.
- [ ] Protezione ESD sulle linee dati con capacità **sotto 1 pF** (esempio ESD9L5.0ST5G).
- [ ] USB_VBUS (pad 11): solo rilevamento, 3,0–5,25 V, massimo assoluto 5,5 V. Il modulo non si
      alimenta e non si carica dalla USB.
- [ ] USB_ID (16) aperto. Punti di prova sulla USB consigliati: è la porta di diagnostica e di
      aggiornamento del firmware.

## SIM (3.5)
- [ ] `USIM_DATA` ha già il pull-up interno da 10 kΩ: **nessun pull-up o pull-down esterno**.
- [ ] Condensatore da **0,1–1 µF su USIM_VDD**, vicino al portascheda.
- [ ] TVS sulle linee SIM con capacità parassita **non oltre 60 pF**; componenti vicino al portascheda.
- [ ] Fronti di `USIM_CLK` sotto 40 ns: poca capacità sulla linea, pista corta.
- [ ] Portascheda **lontano dalle antenne**; piste SIM lontane da RF, VBAT e segnali veloci, corte e
      **schermate dalla massa**; massa del portascheda collegata direttamente al piano.
- [ ] Contatti: C1 VDD, C2 RST, C3 CLK, C5 GND, C6 VPP (aperto), C7 DATA.

## Antenne MAIN e AUX (4.2)
- [ ] Linee a **50 Ω** controllati dal pad del modulo fino al connettore.
- [ ] Perdita totale tra pad e antenna: sotto 0,5 dB a 700–960 MHz, sotto 0,9 dB a 1710–2170 MHz,
      sotto 1,2 dB a 2300–2650 MHz.
- [ ] Rete di adattamento a pi greco per ogni antenna: due resistenze in serie da **0 Ω** e due
      condensatori verso massa **non montati**, riservati alla taratura.
- [ ] Connettore RF il più vicino possibile al pad del modulo.
- [ ] TVS sull'antenna facoltativa, a capacità bassissima (PESD0402-03 e simili).
- [ ] **AUX sempre collegata**: serve per la sensibilità sulle bande alte LTE (38, 40, 41).

## GNSS (4.3)
- [ ] Il pad GNSS_ANT (79) **non fornisce tensione**: l'antenna attiva va alimentata dalla scheda,
      attraverso un'induttanza, con un condensatore di blocco della continua verso il modulo.
- [ ] La tensione di alimentazione deve essere quella ammessa dall'antenna scelta.
- [ ] Consigliato poter **spegnere** l'alimentazione dell'antenna quando il GNSS è fermo.
- [ ] Con antenna passiva serve un LNA esterno.
- [ ] Banda: 1559–1606 MHz (GPS L1 1575,42 MHz). Linea a 50 Ω, posti per la rete di adattamento.

## Altri segnali (3.11, 3.12)
- [ ] NETLIGHT (51): uscita a 1,8 V, pilota il LED con un transistor e una resistenza adatta al LED.
- [ ] FLIGHTMODE (54): ingresso con pull-up, basso = radio spenta. Diodo ESD bidirezionale consigliato.
- [ ] STATUS (49): alto a modulo acceso e pronto.

## ESD e montaggio (5.5, 6)
- [ ] Protezioni ESD **vicino ai connettori e ai tasti che si toccano** (SIM, USB, pulsante).
      Senza protezioni esterne il modulo regge solo ±1 kV a contatto su USB, UART e altri pad.
- [ ] Footprint secondo la figura 4 del PDF; maschera di pasta secondo 6.5 e 6.6.
- [ ] Pad di massa del modulo: 1, 2, 5, 10, 14, 37, 40, 41, 43, 57, 58, 60, 61, 64, 65, 77, 78, 80, 81.

## Stato rilevato sul PCB l'11/12/2026 alle 22:30 (da riverificare a ogni revisione)
Rispettato: VBAT 3,80 V con buck da 3 A; 570 µF su VBAT (C2 470 µF + C26 100 µF) più 100 nF; ESD e
100 nF su PWRKEY; ESD su FLIGHTMODE; pin di configurazione 85, 83, 86, 50 non collegati; traslatori
alimentati da VDD_1V8; SIM con 100 nF su USIM_VDD e TVS; reti a pi greco su MAIN e AUX; alimentazione
dell'antenna GNSS con L2 e C6.

Differenze da valutare con l'utente:
1. **Nessun TVS su `/VBAT`**.
2. **`/MDM_RESET` senza 100 nF e senza diodo ESD** (c'è solo il collettore di Q3).
3. **D4 SP0503BAHT sulla USB**: capacità ben sopra 1 pF (da confermare sulla scheda tecnica).
4. **Piste `/VBAT` larghe al massimo 1,4 mm** (da verificare se il resto è un piano di rame).
5. **Nessun punto di prova su USB_BOOT** (pad 85) né sulla USB.
6. **Antenna GNSS alimentata direttamente da VBAT (3,8 V) senza interruttore**: controllare la tensione
   ammessa dall'antenna e il consumo a GNSS spento.
