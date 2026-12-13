# Mappa pin ESP32-S3 per il firmware (scheda OVMS_Mainboard)

Data: 11-12-2026. Modulo: ESP32-S3-WROOM-1U-N16R8 (U5), 16 MB flash, 8 MB PSRAM ottale, I/O a 3,3 V.
Fonte: net delle piazzole di U5 nel PCB e netlist dello schematico, che coincidono. Dettaglio dei componenti collegati
in `ESP32_CONNESSIONI.md`; storia delle modifiche in `HANDOFF_FIRMWARE.md`.

"Stato al reset" = cosa succede sulla scheda finché il pin è in alta impedenza (reset, flash, prima dell'init).

## 1. GPIO usati

| GPIO | Funzione | Define firmware | Direzione | Livello attivo | Stato al reset | Note |
|---|---|---|---|---|---|---|
| 0 | Pulsante BOOT (S2), J8 pin 6 | – | ingresso | basso = premuto | alto (pull-up interno) | strapping: basso al reset = download |
| 1 | Misura 12 V | ADC1_CH0 | ingresso analogico | – | – | partitore 1/6: 12 V = circa 2,0 V |
| 2 | microSD DAT0 | `SDCARD_PIN_D0` | bidirezionale | – | alto (R16 10k) | SDMMC a 1 bit |
| 4 | CAN1 TX (TWAI) | `ESP32CAN_PIN_TX` | uscita | – | recessivo | transceiver U12 |
| 5 | CAN1 RX (TWAI) | `ESP32CAN_PIN_RX` | ingresso | – | – | |
| 6 | CS MCP2515 di CAN3 (U14) | `VSPI_PIN_MCP2515_2_CS` | uscita | basso | alto (R12 10k) | |
| 7 | INT MCP2515 di CAN3 | `VSPI_PIN_MCP2515_2_INT` | ingresso | basso | flottante | nessun pull-up sulla scheda: attivare quello interno |
| 8 | INT MCP2515 di CAN2 (U13) | `VSPI_PIN_MCP2515_1_INT` | ingresso | basso | flottante | attivare il pull-up interno |
| 9 | CS MCP2515 di CAN2 | `VSPI_PIN_MCP2515_1_CS` | uscita | basso | alto (R10 10k) | |
| 10 | **Alimentazione del modem** (MDM_PWR_EN) | nuovo, proposta `MODEM_GPIO_SUPPLY` | uscita | **alto = modem alimentato, basso = spento** | alto (R54 100k): modem alimentato | nuovo dell'11-12-2026. Togliere `VSPI_PIN_MAX7317_CS 10` |
| 11 | SPI MOSI (CAN2 e CAN3) | `VSPI_PIN_MOSI` | uscita | – | – | |
| 12 | SPI CLK | `VSPI_PIN_CLK` | uscita | – | – | |
| 13 | SPI MISO | `VSPI_PIN_MISO` | ingresso | – | – | |
| 14 | microSD CLK | `SDCARD_PIN_CLK` | uscita | – | alto (R15 10k) | |
| 15 | microSD CMD | `SDCARD_PIN_CMD` | bidirezionale | – | alto (R14 10k) | |
| 16 | microSD presenza scheda | `SDCARD_PIN_CD` | ingresso | basso = scheda inserita | alto (R17) | |
| 17 | UART modem, RX dell'ESP | `MODEM_GPIO_RX` | ingresso | – | – | R38 100 Ω ← JP1 pin 13 (TXD del modem). Flottante a modem spento: pull-up interno |
| 18 | UART modem, TX dell'ESP | `MODEM_GPIO_TX` | uscita | – | – | R39 100 Ω → JP1 pin 11 (RXD del modem). Portare a 0 prima di togliere l'alimentazione al modem |
| 21 | UART modem RTS | `MODEM_GPIO_RTS` | uscita | basso = il modem può trasmettere | – | → JP1 pin 20. A 0 a modem spento |
| 38 | PWRKEY del modem (MDM_EN, JP1 pin 15) | `MODEM_GPIO_PWR` | uscita | alto = tasto premuto (tramite Q2 sulla scheda modem) | basso (R8 10k): tasto rilasciato | dal 12-12-2026 con la scheda OVMS_Modem: polarità certa dallo schema del modem |
| 39 | UART modem CTS | `MODEM_GPIO_CTS` | ingresso | basso = l'ESP può trasmettere | – | ← JP1 pin 18. Flottante a modem spento |
| 40 | Rs del transceiver CAN1 | `ESP32CAN_PIN_RS` | uscita | 0 = CAN1 attivo, 1 = standby | alto (R4 10k): standby | |
| 41 | RESET del modem (MDM_RST, JP1 pin 17) | `MODEM_GPIO_RESET` | uscita | **alto = modem in reset** (tramite Q3 sulla scheda modem) | flottante: R20 sul modem tiene Q3 spento, modem non in reset | **cambiato il 12-12-2026**: prima era attivo basso. A riposo tenerlo **basso**. `MODEM_GPIO_RESET_ACTIVE 1` |
| 42 | DTR del modem (EGPIO_2, JP1 pin 19) | `MODEM_GPIO_DTR` | uscita | – | alto (R9 10k) | |
| 43 | UART0 TXD (console, J8 pin 3) | – | uscita | – | – | |
| 44 | UART0 RXD (console, J8 pin 5) | – | ingresso | – | – | |
| 47 | **Alimentazione del LED RGB** (RGB_PWR_N) | nuovo, proposta `RGBLED_PIN_POWER` | uscita | **basso = LED alimentato** | alto (R50 100k): LED spento | togliere `VSPI_PIN_MCP2515_SWCAN_CS 47` |
| 48 | **Dati del LED RGB** (WS2812B-2020-V6, GRB, 800 kHz) | nuovo, proposta `RGBLED_PIN_DATA` | uscita | – | – | tenerlo basso a LED non alimentato. Togliere `VSPI_PIN_MCP2515_SWCAN_INT 48` |
| EN | Reset (S1, J8 pin 1) | – | ingresso | basso = reset | alto (R26 12k, C24 1 µF) | |

## 2. GPIO non usati o non disponibili

| GPIO | Stato |
|---|---|
| 19, 20 | liberi, non collegati (USB D- / D+ del modulo, nessuna USB sulla scheda) |
| 3, 45, 46 | non collegati: strapping, lasciati ai valori interni |
| 26-32 | flash interna, non escono dal modulo |
| 35, 36, 37 | PSRAM ottale: non usare |
| 33, 34 | non presenti sul modulo N16R8 |

## 3. Per periferica

| Periferica | GPIO |
|---|---|
| CAN1 (TWAI + U12) | TX 4, RX 5, Rs 40 |
| CAN2 (MCP2515 U13) | SPI 11/12/13, CS 9, INT 8 |
| CAN3 (MCP2515 U14) | SPI 11/12/13, CS 6, INT 7 |
| microSD | CLK 14, CMD 15, D0 2, CD 16 |
| Modem (scheda OVMS_Modem SIM7600G su JP1), UART1 | RX 17, TX 18, RTS 21, CTS 39 |
| Modem, controlli | alimentazione 10, PWRKEY 38 (alto = premuto), RESET 41 (alto = reset), DTR 42. STATUS 19 (ingresso, alto = acceso). RI e NETLIGHT solo su TP9/TP8; FLIGHTMODE non collegato |
| LED RGB | dati 48, alimentazione 47 |
| Console e programmazione (J8) | TXD0 43, RXD0 44, EN, IO0 |
| Misura 12 V | 1 |

## 4. Sequenze nuove

Modem, spegnimento completo (per esempio quando l'auto è a casa sul Wi-Fi):
1. `AT+CPOF` (o PWRKEY) e attesa dello spegnimento del modulo.
2. IO18, IO21, IO42, IO38 e IO41 a 0.
3. IO10 basso. In deep sleep tenere il livello con l'hold del pin (IO10 è un GPIO RTC), altrimenti il pull-up riaccende il modem.

Modem, riaccensione:
1. Almeno 2 s dopo lo spegnimento (valore prudenziale, da misurare al banco).
2. IO10 alto, attesa di almeno 100 ms.
3. Sequenza PWRKEY normale, RESET rilasciato (IO41 **basso**). La UART del SIM7600 risponde dopo circa 14 s (dato SIMCom).

LED RGB:
1. Accensione: IO48 a 0, IO47 basso, attesa di 1 ms, poi i dati.
2. Spegnimento: IO48 a 0, poi IO47 alto o ingresso.

## 5. Differenze rispetto a `components/gpio_maps/esp32s3_devkitc1.h`

- GPIO 10: nel file è `VSPI_PIN_MAX7317_CS`. Il MAX7317 non c'è: sulla scheda il pin comanda l'alimentazione del modem.
- GPIO 47 e 48: nel file sono CS e INT dello SWCAN (can4). Lo SWCAN non c'è: sulla scheda sono il LED RGB.
- GPIO 38, 40, 42: sulla scheda sono PWRKEY, Rs di CAN1 e DTR (già descritti in `HANDOFF_FIRMWARE.md`).
- Tutti i `MAX7317_*` non hanno hardware dietro.
