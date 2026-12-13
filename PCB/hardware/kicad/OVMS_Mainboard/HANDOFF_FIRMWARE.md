# Handoff firmware: nuova mainboard OVMS con ESP32-S3

Data: 08-12-2026. Riguarda la mainboard KiCad `PCB/hardware/kicad/OVMS_Mainboard` e il firmware in
`Firmware/` (target unico `esp32s3`, ESP-IDF 6.1).

## 1. Cosa è cambiato sull'hardware

| Prima (scheda OVMS v3.3 ricostruita) | Adesso |
|---|---|
| ESP32-WROVER (ESP32 classico) | **ESP32-S3-WROOM-1U-N16R8** (LCSC/JLCPCB **C3013946**): 16 MB flash, 8 MB PSRAM ottale, antenna esterna U.FL verso il connettore RF3 (WIFI) |
| CP2102 + circuito di auto-reset (Q1/Q2), micro-USB | **Tolti, nessuna USB sulla scheda.** IO20 non collegato; IO19 = MDM_STATUS dal 12-12-2026. Programmazione e console solo da J8 PROG con ESP-Prog (o adattatore USB-seriale con auto-reset) |
| | **J8 PROG**: box header 2x3 verticale polarizzato, passo 2,54 (BOOMELE, LCSC C11214), piedinatura del connettore "Program" dell'ESP-Prog: 1 = EN, 2 = VDD (+3V3 della scheda), 3 = TXD0 (IO43, uscita ESP), 4 = GND, 5 = RXD0 (IO44, ingresso ESP), 6 = IO0 |
| Pulsanti RESET/BOOT | Restano: **S1 = RESET** (EN, RC R23/R26/C24/C22), **S2 = BOOT** (IO0 tramite R24 470 Ω, C23) |
| MAX7317 (U9) + buffer 74AHC1G125 (U8) | **Tolti.** Le uscite usate ora vanno su GPIO diretti (vedi sotto) |
| 3 bus CAN | **3 bus CAN** (CAN3 rimesso il 10-12-2026): CAN1 = TWAI interno + SN65HVD233 (U12), CAN2 = MCP2515 (U13) + SN65HVD233 (U10), CAN3 = MCP2515 (U14) + SN65HVD233 (U11), presa RJ12 J11 |
| J1 DA26, SW_12V (BTS452R), GEP, EXP, DB9 | Tolti. **CAN su due RJ12 6P6C schermati** (J2 = CAN1, J9 = CAN2): pin 3 = CAN_H, pin 4 = CAN_L, pin 2 e 5 = GND, pin 1 e 6 liberi. 12 V su connettore separato J10 (Micro-Fit 2 poli: 1 = +12 V, 2 = GND). Unica alimentazione: J10 |
| Modem su scheda esterna | Dal 12-12-2026: scheda figlia **OVMS_Modem** (SIM7600G) sul connettore JP1 2x14 passo 2,00 mm. Il modulo Waveshare U15 è stato tolto |

## 2. Mappa GPIO completa (ESP32-S3-WROOM-1U)

La mappa segue `components/gpio_maps/esp32s3_devkitc1.h`; cambiano solo le righe indicate con ✱.

| GPIO | Segnale | Note |
|---|---|---|
| 0 | BOOT (S2) | strapping, solo pulsante |
| 1 | ADC 12 V (ADC1_CH0) | partitore R29 500K / R30 100K, C30 100 nF |
| 2 | SD D0 | |
| 4 | CAN1 TX | |
| 5 | CAN1 RX | |
| 6 | MCP2515 (can3) CS | pull-up R12 10K |
| 7 | MCP2515 (can3) INT | attivo basso, pull-up interno |
| 8 | MCP2515 (can2) INT | attivo basso |
| 9 | MCP2515 (can2) CS | pull-up R10 10K |
| 11 | SPI MOSI | |
| 12 | SPI CLK | |
| 13 | SPI MISO | |
| 47 | LED RGB, alimentazione | uscita, **bassa = LED alimentato** (Q4 P-MOSFET, R50 100K pull-up) |
| 48 | LED RGB, dati | WS2812B-2020-V6 (D11) tramite R51 470R, come la DevKitC-1 v1.0 |
| 14 | SD CLK | |
| 15 | SD CMD | |
| 16 | SD CD (scheda inserita) | |
| 17 | MODEM_GPIO_RX (ESP RX ← TXD del modem, JP1 pin 13) | R38 100 Ω |
| 18 | MODEM_GPIO_TX (ESP TX → RXD del modem, JP1 pin 11) | R39 100 Ω |
| 19 / 20 | non collegati | USB tolta; liberi |
| 21 | MODEM_GPIO_RTS → JP1 pin 20 (RTS del modem) | |
| 38 ✱ | **MODEM_GPIO_PWR** (era MAX7317 P0, MDM_EN) | JP1 pin 15 → Q2 sulla scheda modem → PWRKEY (alto = premuto); **pull-down R8 10K** |
| 39 | MODEM_GPIO_CTS ← JP1 pin 18 (CTS del modem) | |
| 40 ✱ | **ESP32CAN_PIN_RS** (era MAX7317 P2, EGPIO_1) | pin Rs di U12; pull-up R4 10K = transceiver in standby al boot |
| 41 | MODEM_GPIO_RESET → JP1 pin 17 → Q3 sulla scheda modem → RESET | **attivo alto** dal 12-12-2026 (`MODEM_GPIO_RESET_ACTIVE 1`), a riposo basso, TP7 |
| 42 ✱ | **MODEM_GPIO_DTR** (era MAX7317 P3, EGPIO_2) | JP1 pin 19 (DTR del modem); pull-up R9 10K |
| 43 / 44 | UART0 TXD0 / RXD0 | console e programmazione su J8 PROG |
| 10 ✱ | **MDM_PWR_EN**: interruttore di alimentazione del modem | alto o alta impedenza = modem alimentato (R54 100K pull-up), basso = spento. Era il CS del MAX7317 |
| 3, 45, 46 | non collegati | strapping, lasciati ai valori interni |
| 26-32, 33-37 | non collegati | flash e PSRAM ottale dell'N16R8 |

### Perché 38, 40 e 42
- Non sono pin di strapping (0, 3, 45, 46), non sono della flash/PSRAM (26-37), non sono UART0 (43/44).
- 39-42 sono anche i pin JTAG su piedini (MTCK/MTDO/MTDI/MTMS), ma con l'eFuse di fabbrica il JTAG passa dalla USB, quindi restano GPIO normali.
- All'accensione sono ingressi senza pull, quindi lo stato al boot lo decidono le resistenze sulla scheda:
  - **IO38 / PWRKEY**: R8 è stata girata da pull-up a **pull-down**. Con il MAX7317 il pin restava alto durante il boot e il transistor Q3 teneva premuto PWRKEY. Adesso il tasto resta rilasciato finché il firmware non fa l'impulso, quindi un reset dell'ESP non accende o spegne il modem per errore.
  - **IO40 / Rs di U12**: il pull-up tiene il transceiver CAN1 in standby fino a quando il firmware lo attiva. È lo stesso comportamento di prima.
  - **IO42 / DTR**: il pull-up lascia DTR alto, come prima.

## 3. Modifiche richieste nel firmware

1. **Disattivare il MAX7317**: `CONFIG_OVMS_COMP_MAX7317` = n (menuconfig → OVMS → componenti) e togliere `CONFIG_OVMS_COMP_MAX7317=y` da `support/sdkconfig.idf6.esp32s3`. Il codice ha già i rami `#elif` per i GPIO diretti:
   - `components/simcom/src/simcom_powering.h`: `setPWRLevel()` usa `MODEM_GPIO_PWR`, `setDTRLevel()` usa `MODEM_GPIO_DTR`;
   - `components/esp32can/src/esp32can.cpp` `SetTransceiverMode()`: usa `ESP32CAN_PIN_RS`.
   Controllare che questi tre GPIO vengano configurati come uscita all'avvio (`gpio_set_direction(..., GPIO_MODE_OUTPUT)`), per esempio in `main/ovms_peripherals.cpp`, se non lo fa già il driver.
2. **Mappa pin** (`components/gpio_maps/esp32s3_devkitc1.h` oppure, meglio, una nuova mappa `ovms_mainboard_s3.h` scelta con `CONFIG_OVMS_GPIO_MAP_FILE`):
   ```c
   // tolti: VSPI_PIN_MAX7317_CS, VSPI_PIN_MCP2515_2_CS/INT, tutte le MAX7317_* e MODEM_EGPIO_*
   #define MODEM_GPIO_PWR      38   // alto = PWRKEY premuto (Q2 sulla scheda modem), pull-down R8 sulla mainboard
   #define MODEM_GPIO_RESET_ACTIVE 1  // dal 12-12-2026: alto = modem in reset (Q3 sulla scheda modem)
   #define MODEM_GPIO_DTR      42
   #define ESP32CAN_PIN_RS     40   // 0 = CAN1 attivo, 1 = standby
   ```
   Le altre righe (SPI 11/12/13, MCP2515_1 9/8, SD 14/15/2/16, CAN1 4/5, modem 17/18/21/39/41) restano uguali.
3. **CAN3**: dal 10-12-2026 il secondo MCP2515 (U14) è di nuovo sulla scheda, quindi l'istanza `can3` resta. Tenere `VSPI_PIN_MCP2515_2_CS 6` e `VSPI_PIN_MCP2515_2_INT 7` come in `components/gpio_maps/esp32s3_devkitc1.h`; in `main/ovms_peripherals.cpp` non va tolto nulla. (La nota precedente, che chiedeva di togliere `can3`, non vale più.)
4. **EXT12V / SW_12V**: l'uscita 12 V commutata non c'è più. Tenere disattivato il componente `ext12v` e gli usi di `MAX7317_SW_CTL` (`ext12v.cpp`, `vehicle.cpp`, `vehicle_nissanleaf.cpp`).
5. **SWCAN (can4)**: nessun hardware. Lasciarlo disattivato.
6. **Console (obbligatorio)**: la console deve stare su UART0, 115200 baud: `CONFIG_ESP_CONSOLE_UART_DEFAULT=y`, `CONFIG_ESP_CONSOLE_UART_BAUDRATE=115200`. Disattivare la console secondaria USB-Serial/JTAG (`CONFIG_ESP_CONSOLE_SECONDARY_NONE=y`), perché sulla scheda non c'è più la USB. Programmazione e monitor da J8 PROG con ESP-Prog: `idf.py -p <porta ESP-Prog> flash monitor`. L'ESP-Prog fa l'auto-reset tramite EN e IO0; senza auto-reset tenere premuto BOOT (S2) e premere RESET (S1). Sull'ESP-Prog mettere il ponticello PROG PWR SEL su 3,3 V (mai 5 V), oppure alimentare la scheda dal 12 V e lasciare VDD scollegato.
7. **ADC 12 V e SD**: adesso l'hardware c'è (IO1, slot microSD J7). Si possono attivare `CONFIG_OVMS_COMP_ADC` e `CONFIG_OVMS_COMP_SDCARD` quando si vuole provarli. Il rapporto del partitore è 500K/100K, quindi 12 V diventano circa 2,0 V sul pin.

## 4. Modem SIM7600G (scheda OVMS_Modem su JP1) – polarità e tempi

Aggiornato il 12-12-2026: il modulo Waveshare è stato sostituito dalla scheda figlia OVMS_Modem.

- PWRKEY: GPIO38 alto → Q2 sulla scheda modem conduce → PWRKEY a massa (tasto premuto). Resta `PwrKeyLow = 1` in `simcom_powering.h`. Tempi compatibili con il manuale SIMCom: impulso di accensione ≥ 500 ms (minimo 100 ms), spegnimento con `TimePwrOff` 2500 ms, attesa `TPwrOffOn` 5000 ms. La variante B del Waveshare non esiste più.
- RESET: GPIO41, **attivo alto** (`MODEM_GPIO_RESET_ACTIVE 1`): GPIO41 alto → Q3 sulla scheda modem porta RESET a massa. A riposo GPIO41 deve stare **basso**. Impulso `TimeReset` 300 ms (ammesso 100–500 ms). Al reset dell'ESP il pin è flottante e R20 sul modem tiene Q3 spento.
- STATUS (dal 12-12-2026): JP1 pin 16 → IO19, net `MDM_STATUS`, ingresso a 3,3 V (alto = modem acceso), nessuna resistenza sulla scheda: usare il pull-down interno. Definire `MODEM_GPIO_STATUS` = 19. FLIGHTMODE: non collegato, aperto = funzionamento normale.
- RI e NETLIGHT: arrivano solo ai punti di prova TP9 e TP8, nessun GPIO. Lasciare `MODEM_GPIO_RI` non definito.
- UART: 17/18 con flusso hardware RTS 21 / CTS 39, attraverso i traslatori di livello TXS0104E sulla scheda modem (3,3 V ↔ 1,8 V).
- Alimentazione: 12 V su JP1 pin 24 dal ramo comandato da IO10 (Q5), 3,3 V su pin 1 per i traslatori.

## 5. Da verificare al primo collaudo
1. Download e console da J8 PROG con ESP-Prog (auto-reset) e a mano con BOOT/RESET.
2. Accensione del modem con l'impulso su IO38, senza che si accenda da solo durante il reset dell'ESP.
3. CAN1 (IO40 basso = attivo), CAN2 (MCP2515 su IO9/IO8) e CAN3 (MCP2515 su IO6/IO7).
4. Wi-Fi con antenna su RF3 (pigtail U.FL → SMA).

## Aggiunta del 10-12-2026: LED RGB di stato con alimentazione commutabile

- Hardware: D11 WS2812B-2020-V6 accanto al pulsante S1, alimentato dal +3V3 tramite Q4 (AO3401A). IO47 = `RGB_PWR_N`
  (basso = acceso, pull-up R50 quindi spento al reset), IO48 = `RGB_DIN` (dati, R51 470R in serie).
- Firmware da scrivere: un piccolo driver (RMT o SPI, 800 kHz, GRB) con accensione e spegnimento dell'alimentazione.
  Regola: prima di spegnere Q4 portare IO48 basso; dopo aver acceso Q4 attendere circa 1 ms prima di trasmettere.
- Proposta di define per la mappa GPIO: `RGBLED_PIN_DATA 48`, `RGBLED_PIN_POWER 47`, `RGBLED_POWER_ON_LEVEL 0`.
- Conflitto da risolvere nella mappa: `VSPI_PIN_MCP2515_SWCAN_CS 47` e `VSPI_PIN_MCP2515_SWCAN_INT 48` (can4, non
  presente su questa scheda) usano gli stessi pin.
- Dettagli pin per pin in `ESP32_CONNESSIONI.md`, punto 6.

## Aggiunta dell'11-12-2026: interruttore di alimentazione del modem su IO10

- Hardware: Q5 (AO4407A, SO-8) sul ramo 12 V del modem, comandato da Q6 (BSS138). IO10 = `MDM_PWR_EN`, pull-up R54:
  al reset il modem è alimentato, IO10 basso lo spegne del tutto (consumo del ramo modem sotto 1 µA più 33 µA in R54).
- Da fare nel firmware: nuovo define (proposta `MODEM_GPIO_SUPPLY 10`, `MODEM_GPIO_SUPPLY_ON 1`), togliere
  `VSPI_PIN_MAX7317_CS 10`, e la logica "modem spento quando l'auto è a casa sul Wi-Fi" con le sequenze descritte in
  `ESP32_CONNESSIONI.md` punto 7.
- La mappa completa pin per pin, con direzione e stato al reset, è in `MAPPA_PIN_ESP32S3_FIRMWARE.md`.

## Aggiunta del 12-12-2026: scheda modem OVMS_Modem al posto del Waveshare

- Il modem ora è la scheda figlia OVMS_Modem su JP1. Stessi GPIO di prima (17, 18, 21, 38, 39, 41, 42, 10).
- **Unico cambiamento per il firmware: RESET (GPIO41) diventa attivo alto** (`MODEM_GPIO_RESET_ACTIVE 1`, a riposo 0).
  Con il valore vecchio il modem resterebbe sempre in reset.
- PWRKEY resta attivo alto sul GPIO (`PwrKeyLow = 1`).
- EGPIO_1 (IO40) non va più al modem: resta solo il pin Rs di U12 (CAN1).
- Dettagli pin per pin in `ESP32_CONNESSIONI.md` e `MAPPA_PIN_ESP32S3_FIRMWARE.md`.
