# Connessioni ESP32-S3 (U5) – riepilogo per il revisore firmware

Data: 10-12-2026. Scheda: `PCB/hardware/kicad/OVMS_Mainboard`, modulo **ESP32-S3-WROOM-1U-N16R8** (U5).
Ricavato dalle net delle piazzole di U5 nel PCB tracciato (`OVMS_Mainboard.kicad_pcb`) e confrontato con
la netlist dello schematico. Le due fonti coincidono pin per pin. Per le modifiche firmware vedi anche
`HANDOFF_FIRMWARE.md`.

## 1. Tabella pin per pin

| Pin modulo | GPIO | Net | Collegato a | Direzione (lato ESP) | Note |
|---|---|---|---|---|---|
| 1 | GND | GND | piano GND | – | |
| 2 | 3V3 | +3V3 | buck U1 (AOZ1280) via FB1 | alimentazione | C7 100 nF, C20 10 µF, C37 22 µF vicino al pin |
| 3 | EN | /MCU/ESP32_EN | R26 12k pull-up, C24 1 µF, S1 RESET via R23 470 Ω, J8.1 | ingresso | RC ≈ 12 ms; ESP-Prog pin 1 (auto-reset) |
| 4 | IO4 | CAN_TXD | U12.1 (SN65HVD233, D) | uscita | CAN1 = TWAI interno, TX |
| 5 | IO5 | CAN_RXD | U12.4 (SN65HVD233, R) | ingresso | CAN1 = TWAI interno, RX |
| 6 | IO6 | SP_CS2 | U14.18 (MCP2515 CAN3, CS), R12 10k pull-up, TP2 | uscita | attivo basso; `VSPI_PIN_MCP2515_2_CS` |
| 7 | IO7 | SP_INT2 | U14.13 (MCP2515 CAN3, INT), TP6 | ingresso | attivo basso, nessun pull-up sulla scheda: usare il pull-up interno; `VSPI_PIN_MCP2515_2_INT` |
| 8 | IO15 | SD_CMD | J7.3 (microSD CMD), R14 10k pull-up, D6 ESD | bidirezionale | SDMMC CMD (matrice GPIO) |
| 9 | IO16 | SD_DET | J7.9 (card detect), R17 pull-up, D5 ESD | ingresso | basso = scheda inserita |
| 10 | IO17 | MDM_RXD | R38 100 Ω ← JP1 pin 13 (TXD del modem) | ingresso | UART modem, RX dell'ESP |
| 11 | IO18 | MDM_TXD | R39 100 Ω → JP1 pin 11 (RXD del modem) | uscita | UART modem, TX dell'ESP |
| 12 | IO8 | SP_INT1 | U13.13 (MCP2515 INT), TP5 | ingresso | attivo basso |
| 13 | IO19 | IN | MDM_STATUS | JP1 pin 16 | STATUS del modem (alto = modem acceso, 3,3 V dal TXS0104E del modem). Dal 12-12-2026. USB nativa non usata. |
| 14 | IO20 | – | non collegato | – | USB D+ non usata |
| 15 | IO3 | – | non collegato | – | **strapping** (sorgente JTAG), lasciato flottante: ok con eFuse di fabbrica |
| 16 | IO46 | – | non collegato | – | **strapping**, pull-down interno |
| 17 | IO9 | SP_CS1 | U13.18 (MCP2515 CS), R10 10k pull-up, TP1 | uscita | attivo basso |
| 18 | IO10 | MDM_PWR_EN | gate di Q6 (BSS138) con C42 100 nF, R54 100k pull-up a +3V3 | uscita | **alto o alta impedenza = modem alimentato** (stato al reset); **basso = alimentazione del modem tolta** (Q5 aperto) |
| 19 | IO11 | SP_MOSI | U13.16 e U14.16 (MCP2515 SI) | uscita | SPI |
| 20 | IO12 | SP_CLK | U13.14 e U14.14 (MCP2515 SCK) | uscita | SPI |
| 21 | IO13 | SP_MISO | U13.17 e U14.17 (MCP2515 SO, tri-state con CS alto) | ingresso | SPI |
| 22 | IO14 | SD_CLK | J7.5 (microSD CLK), R15 10k pull-up, D5 ESD | uscita | SDMMC CLK |
| 23 | IO21 | MDM_RTS | JP1 pin 20 (RTS, ingresso del modem) | uscita | flusso hardware UART modem |
| 24 | IO47 | /MCU/RGB_PWR_N | gate di Q4 (P-MOSFET AO3401A), R50 100k pull-up a +3V3 | uscita | **basso = LED RGB alimentato**; alto o alta impedenza = LED senza alimentazione (stato al reset) |
| 25 | IO48 | /MCU/RGB_DIN | R51 470 Ω → DIN di D11 (WS2812B-2020-V6) | uscita | dati LED RGB 800 kHz, stesso pin della DevKitC-1 v1.0; tenerlo basso quando il LED non è alimentato |
| 26 | IO45 | – | non collegato | – | **strapping** (VDD_SPI), pull-down interno |
| 27 | IO0 | /MCU/ESP_IO0 | S2 BOOT via R24 470 Ω, C23, J8.6 | ingresso | **strapping** boot: pull-up interno, BOOT a massa = download |
| 28 | IO35 | – | non collegato | – | **riservato** PSRAM ottale (N16R8): non usare |
| 29 | IO36 | – | non collegato | – | **riservato** PSRAM ottale: non usare |
| 30 | IO37 | – | non collegato | – | **riservato** PSRAM ottale: non usare |
| 31 | IO38 | MDM_EN | JP1 pin 15 → Q2 sulla scheda modem → PWRKEY; R8 10k pull-down | uscita | `MODEM_GPIO_PWR`: alto = tasto premuto |
| 32 | IO39 | MDM_CTS | JP1 pin 18 (CTS, uscita del modem) | ingresso | flusso hardware; al reset è MTCK (JTAG) |
| 33 | IO40 | EGPIO_1 | U12.8 (Rs del SN65HVD233), R4 10k pull-up | uscita | `ESP32CAN_PIN_RS`: 0 = CAN1 attivo, 1 = standby; al reset è MTDO |
| 34 | IO41 | MDM_RST | JP1 pin 17 → Q3 sulla scheda modem → RESET; TP7 | uscita | `MODEM_GPIO_RESET`, **attivo alto** dal 12-12-2026 (alto = modem in reset); nessun pull sulla mainboard, R20 sul modem tiene Q3 spento; al reset è MTDI |
| 35 | IO42 | EGPIO_2 | JP1 pin 19 (DTR), R9 10k pull-up | uscita | `MODEM_GPIO_DTR`; al reset è MTMS |
| 36 | IO44 (RXD0) | /MCU/U0RXD | J8.5 | ingresso | console/programmazione (ESP-Prog) |
| 37 | IO43 (TXD0) | /MCU/U0TXD | J8.3 | uscita | console/programmazione (ESP-Prog) |
| 38 | IO2 | SD_DATA0 | J7.7 (microSD DAT0), R16 10k pull-up, D5 ESD | bidirezionale | SDMMC DAT0, modo 1 bit |
| 39 | IO1 | ADC_IN | R29 500k / R30 100k, C30 100 nF | ingresso analogico | ADC1_CH0, 12 V ≈ 2,0 V sul pin (rapporto 1/6) |
| 40 | GND | GND | piano GND | – | |
| 41 | EPAD | GND | piano GND, 13 via termiche | – | |

GPIO 26–32 non escono dal modulo (flash e PSRAM interne).

## 2. Riepilogo per periferica

| Periferica | GPIO |
|---|---|
| CAN1 (TWAI + SN65HVD233 U12) | TX 4, RX 5, Rs/standby 40 |
| CAN2 (MCP2515 U13 su SPI) | MOSI 11, SCK 12, MISO 13, CS 9, INT 8 |
| CAN3 (MCP2515 U14 su SPI, stesso bus) | MOSI 11, SCK 12, MISO 13, CS 6, INT 7 |
| microSD J7 (SDMMC 1 bit) | CLK 14, CMD 15, D0 2, card detect 16 |
| Modem: scheda OVMS_Modem (SIM7600G) su JP1 (UART1) | RX 17, TX 18, RTS 21, CTS 39 |
| Modem, controlli | PWRKEY 38 (alto = premuto), RESET 41 (alto = reset), DTR 42; RI e NETLIGHT solo su TP9/TP8 |
| Modem, interruttore di alimentazione Q5 | 10 (basso = spento) |
| Console / programmazione J8 | TXD0 43, RXD0 44, EN, IO0 |
| ADC tensione 12 V | 1 |
| Pulsanti | S1 RESET → EN, S2 BOOT → IO0 |
| LED RGB di stato D11 | dati 48, alimentazione 47 (attiva bassa) |
| Liberi | 19, 20 |

## 3. Punti aperti che toccano il firmware

1. **PWRKEY (IO38), aggiornato il 12-12-2026.** Con la scheda OVMS_Modem il tasto è il transistor Q2 sul modem:
   IO38 alto = tasto premuto, R8 tiene il tasto rilasciato al reset. La variante B del Waveshare (R42) non esiste più.
   `PwrKeyLow = 1` resta giusto.
2. **IO41 (RESET modem), cambiato il 12-12-2026.** Ora è **attivo alto** (Q3 sulla scheda modem): IO41 alto = modem
   in reset, **basso = funzionamento normale**. Il firmware deve tenerlo basso (`MODEM_GPIO_RESET_ACTIVE 1`). Al reset
   dell'ESP il pin è flottante e R20 sul modem tiene Q3 spento. Da confermare sul datasheet dell'ESP32-S3 che GPIO41
   (MTDI) non abbia il pull-up interno attivo al reset.
3. **IO39–42** al reset hanno la funzione JTAG: con l'eFuse di fabbrica il JTAG passa dalla USB interna, quindi
   restano GPIO normali. Non bruciare l'eFuse che sposta il JTAG sui pin.
4. **J8 pin 2 (+3V3)**: sull'ESP-Prog il ponticello di alimentazione va su 3,3 V, mai 5 V.
5. **CAN3 (aggiunto il 10-12-2026).** Secondo MCP2515 U14 (quarzo Y2 16 MHz) + SN65HVD233 U11, presa RJ12 J11.
   I pin coincidono con `components/gpio_maps/esp32s3_devkitc1.h`: `VSPI_PIN_MCP2515_2_CS 6`, `VSPI_PIN_MCP2515_2_INT 7`,
   istanza `can3` in `main/ovms_peripherals.cpp`. Come per CAN2:
   - il pin Rs di U11 ha il pull-up R13 ed è pilotato solo da RX0BF di U14 (pin 12): il transceiver resta in standby
     finché il driver non porta RX0BF basso (BFPCTRL), esattamente come fa già per can2;
   - RESET di U14 ha solo il pull-up R32: il reset è quello via comando SPI;
   - SP_INT2 non ha pull-up esterno: serve `GPIO_PULLUP_ONLY` su IO7 (già presente nel firmware).
6. **LED RGB di stato (aggiunto il 10-12-2026).** D11 è un WS2812B-2020-V6 (un solo LED indirizzabile, ordine colori GRB,
   800 kHz) alimentato a 3,3 V attraverso Q4. Sequenza per il firmware:
   - accensione: IO48 uscita bassa, poi IO47 uscita **bassa** (Q4 conduce), attendere circa 1 ms, poi inviare i dati su IO48;
   - spegnimento: inviare nero (facoltativo), portare IO48 **basso**, poi IO47 alto oppure in ingresso (R50 spegne Q4).
     Se IO48 resta alto con Q4 spento, il LED si rialimenta dal pin dati attraverso R51 (fino a circa 6 mA);
   - al reset e in deep sleep IO47 è in alta impedenza, quindi il LED è spento e non consuma (solo la perdita di Q4, circa 1 µA);
   - l'esempio `led_strip` di ESP-IDF funziona con GPIO 48, ma prima va portato basso IO47;
   - IO47 e IO48 sono a 3,3 V solo sui moduli con VDD_SPI a 3,3 V (come l'N16R8 montato). Con un modulo R16V (1,8 V) Q4
     non si spegnerebbe: non sostituire il modulo con quella variante;
   - nella mappa `esp32s3_devkitc1.h` IO47/IO48 sono assegnati al modulo SWCAN esterno (can4), che su questa scheda non
     c'è: togliere o spostare quei due define se si abilita il componente SWCAN.
7. **Interruttore di alimentazione del modem (aggiunto l'11-12-2026).** Q5 (P-MOSFET AO4407A) apre il ramo 12 V del
   modem (dal 12-12-2026 la scheda OVMS_Modem su JP1 pin 24), che non ha un vero pin di spegnimento. IO10 = `MDM_PWR_EN`:
   - al reset, in flash e in deep sleep senza hold IO10 è in alta impedenza e R54 tiene il modem **alimentato**: il
     firmware che non conosce il pin funziona come prima;
   - spegnimento: `AT+CPOF` (oppure PWRKEY), attendere lo spegnimento del modulo, portare a 0 TXD (IO18), RTS (IO21),
     DTR (IO42), MDM_EN (IO38) e RESET (IO41, attivo alto: basso = rilasciato), poi IO10 **basso**. La tensione scende in circa 40 ms più la scarica dei
     condensatori;
   - riaccensione: IO10 alto (o ingresso), attendere almeno 100 ms (rampa di circa 5 ms più assestamento), poi la
     normale sequenza PWRKEY. Tra spegnimento e riaccensione lasciare almeno 2 s (valore prudenziale, da misurare);
   - per tenerlo spento in deep sleep usare l'hold del pin (IO10 è un GPIO RTC);
   - a modem spento RXD (IO17) e CTS (IO39) non sono pilotati: attivare il pull-up interno o ignorare la UART;
   - `esp32s3_devkitc1.h` assegna il GPIO 10 a `VSPI_PIN_MAX7317_CS`: il MAX7317 su questa scheda non c'è, quel define
     va tolto o spostato prima di usare il pin.

Mappa ordinata per GPIO, con stato al reset e sequenze: vedi `MAPPA_PIN_ESP32S3_FIRMWARE.md`.
