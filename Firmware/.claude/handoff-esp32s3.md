# Handoff — firmware OVMS v3 su ESP32-S3: cosa resta da fare

Scritto il 2026-12-05, aggiornato il 2026-12-06. Riguarda il porting a ESP32-S3, nato sul branch `esp32s3` e dal 2026-12-06 su **`main`**, unico branch rimasto. Leggere prima `CLAUDE.md`; per il lavoro RAII vedere anche
`.claude/handoff-raii.md`.

## Da dove riprendere (2026-12-06)

Il lavoro del 2026-12-06 è stato committato e pushato su `origin/esp32s3` su richiesta dell'utente
("attiva espansore GPIO, altri 2 CAN e modem, non la SD"; poi i segnali modem RTS/CTS, STATUS, RESET).
Compila; modem, MAX7317 e MCP2515 non sono stati provati su hardware. Il passaggio RAII sul
componente modem è stato fatto il 2026-12-06 (`GsmMux::tx`, `GsmMux::m_frame`, buffer dei dump in
`ovms_cellular.cpp`, distruttore di `modem` completato; `m_driver`, `m_mux`, `m_ppp`, `m_nmea` e
`GsmMux::m_channels` restano manuali) insieme al lock del bus SPI (`OvmsMutex` + guard in
`spi_cmd`). Il driver MCP2515 e `components/simcom` erano già a posto. Solo compilato.

Prova su hardware del 2026-12-06 (scheda nuda, firmware compilato dall'utente in `build/` con il suo
`sdkconfig`, cioè senza MAX7317 / MCP2515 / modem): il firmware andava in crash loop subito dopo
"Binding to port 80" (InstrFetchProhibited, PC=0, task NetMan, `OvmsWebServer::EventHandler`).
Causa: `MG_ENABLE_IPV6=1` definito solo per il componente mongoose, quindi `struct mg_connection`
aveva un layout diverso in `mongoose.c` e negli utilizzatori (`user_data` spostato di 8 byte).
Corretto mettendo `MG_ENABLE_IPV6 0` in `components/mongoose/include/mg_locals.h` e togliendolo dal
`CMakeLists.txt` del componente: le opzioni che cambiano una struttura di mongoose vanno solo in
`mg_locals.h`. Dopo la correzione verificati: avvio senza crash, WiFi AP, WiFi client (APCLIENT),
web UI e procedura guidata, salvataggio della config su `/store` attraverso un riavvio, modulo
veicolo `VWUP` caricato. Non ancora provati: CAN, modem, MAX7317, MCP2515. Nota: `module summary`
mostra ancora `rev=ESP32/2` nella riga Hardware (solo estetico, da sistemare se l'utente lo chiede).

| File | Modifica |
|---|---|
| `support/sdkconfig.idf6.esp32s3` | attivati `OVMS_COMP_MAX7317`, `OVMS_COMP_MCP2515`, `OVMS_COMP_CELLULAR` (+ `CELLULAR_SIMCOM` e le opzioni derivate con i valori di default) |
| `components/gpio_maps/esp32s3_devkitc1.h` | ora assegna i pin a tutte le periferiche (vedi sotto) |
| `main/ovms_peripherals.cpp` | maschera dei pin UART del modem con `BIT64` (GPIO > 31); pull-up sui pin INT dei due MCP2515 |
| `components/sdcard/src/sdcard.cpp` | i pin SDMMC vengono dalla mappa (prima il driver usava i default di ESP-IDF) |
| `changes.txt`, `CLAUDE.md` | voci e descrizione aggiornate |
| `components/ovms_cellular/src/ovms_cellular.cpp/.h`, `ovms_cellular_modem_driver.cpp`, `components/simcom/src/simcom_powering.cpp/.h`, `simcom_7670.cpp/.h` | segnali modem RTS/CTS, STATUS, RESET (richiesta dell'utente del 2026-12-06, vedi sotto) |
| `.claude/handoff-esp32s3.md` | questo file (nuovo, non tracciato) |

Pin proposti nella mappa (scelti da Claude, **non dallo schema di una scheda reale**):

| Funzione | GPIO |
|---|---|
| SPI MISO / MOSI / CLK | 13 / 11 / 12 |
| CAN1 TX / RX | 4 / 5 |
| MAX7317 CS | 10 |
| MCP2515 n.1 (can2) CS / INT | 9 / 8 |
| MCP2515 n.2 (can3) CS / INT | 6 / 7 |
| Modem RX / TX | 17 / 18 |
| Modem RTS / CTS / RESET | 21 / 39 / 41 (STATUS non definito dal 2026-12-06: la scheda modem scelta, Waveshare SIM7600X 4G Module con SIM7600G-H, non lo espone; GPIO 40 libero. Collegamenti: TXD→17, RXD←18, RTS←21, CTS→39, RST←41, PWK e DTR dal MAX7317, VIO scollegato = 3,3 V, VIN 5–26 V) |
| SD CLK / CMD / D0 / CD (componente disattivato) | 14 / 15 / 2 / 16 |
| SWCAN CS / INT (componente disattivato) | 47 / 48 |
| ADC 12 V (componente disattivato, fisso nel firmware) | 1 |

Liberi: 38, 42. Alimentazione e DTR del modem, abilitazione del transceiver CAN1 e
uscita 12 V passano dalle porte del MAX7317, come sul modulo OVMS originale.

Build fatte il 2026-12-06 in `build-s3` (tutte 0 errori, 0 avvisi del compilatore):

- **tutto attivo** (MAX7317, MCP2515, SWCAN, ADC, EXT12V, modem, SD, telnet): `ovms3.bin`
  4.185.328 byte, 43% libero. Dimostra che tutti i driver opzionali compilano per l'S3.
- **configurazione del branch** (MAX7317, MCP2515, modem; senza SD, ADC, EXT12V, SWCAN):
  `ovms3.bin` 4.104.416 byte, 44% libero.

Segnali modem aggiunti il 2026-12-06 (build della configurazione del branch: 0 errori, 0 avvisi,
`ovms3.bin` 4.107.584 byte, 44% libero). Tutto è condizionato alle definizioni `MODEM_GPIO_*` nella
mappa: senza, il comportamento è quello di prima.

- **RTS/CTS**: controllo di flusso acceso (`AT+IFC=2,2`) all'ingresso in `PoweredOn`, spento prima
  di ogni spegnimento / power cycle e negli stati in cui il modem non è attivo. Sorveglianza: se il
  buffer TX resta pieno oltre metà per 5 s, il controllo di flusso viene disattivato fino alla
  prossima accensione. Config `modem enable.flowcontrol` (default sì).
- **STATUS**: `SimcomPowerOff` / `SimcomPowerCycle` danno l'impulso PWRKEY solo se serve;
  `CheckPowerOff` finisce appena il pin dice spento; modem spento a sorpresa in uno stato attivo →
  `PoweringOn` dopo 3 s.
- **RESET**: usato se il modem ignora PWRKEY (STATUS resta alto) e a ogni terzo tentativo di
  accensione consecutivo. Impulso 300 ms, 2500 ms per il SIM7670. Comando manuale: `cellular reset`.
- Pagina web del modem: casella "Enable UART flow control (RTS/CTS)", visibile solo se la mappa
  definisce RTS e CTS.
- Da verificare prima delle prove: durate dell'impulso di reset e livello di CTS con `AT+IFC=0`
  sono presi a memoria dai datasheet SIMCom, non controllati; polarità di STATUS e RESET
  (`MODEM_GPIO_STATUS_ON`, `MODEM_GPIO_RESET_ACTIVE` nella mappa) dipendono dal circuito di
  adattamento a 1,8 V. Se STATUS è definito ma non cablato, il firmware crede il modem spento e
  continua a riaccenderlo: togliere la definizione dalla mappa.

**Niente di tutto questo è stato provato su hardware.** Attenzione prima di flashare sulla dev kit
nuda: con questo profilo il firmware all'avvio inizializza espansore, due MCP2515 e modem anche se
non sono collegati (scritture SPI a vuoto, tentativi di accensione del modem, errori nei log).

## Stato attuale

- Dal 2026-12-06, su richiesta dell'utente, **`main` è l'unico branch** ed è il firmware
  ESP32-S3 / IDF 6.1. I branch `esp32s3`, `RAII` e `idf-6.1` sono stati eliminati (in locale e su
  GitHub) dopo aver verificato che fossero contenuti per intero in `main`. Restano due tag di
  archivio: `last-idf-5.4` (ex `RAII`, `3cf0e1a`, ultimo stato che compila con IDF 5.4.5) e
  `last-esp32-classic` (ex `idf-6.1`, `5fa2eb2`, ultimo stato per ESP32 classico).
- Unico target `esp32s3`, unica toolchain ESP-IDF 6.1.1. Nel codice del progetto non restano rami
  per l'ESP32 classico, né guardie `ESP_IDF_VERSION`, né le opzioni `OVMS_HW_BASE_3_x` /
  `OVMS_HW_REMAP_GPIO` / `OVMS_HW_DEFAULT_GPIO_MAP` (controllato con grep il 2026-12-05;
  wolfSSL e wolfSSH esclusi perché di terze parti).
- **Tutte le funzionalità sono rimaste**: i driver per l'hardware assente sulla dev kit (MAX7317,
  MCP2515, SWCAN, modem/SIMCOM, SD, ADC, EXT12V) e gli strumenti OTA per la tabella partizioni sono
  nel codice. Nel commit `2f76cbd` sono disattivati nel profilo; le modifiche non committate ne
  attivano tre (vedi sopra).
- Build completa da zero del commit `2f76cbd` in `build-s3`: 1704 passi, 0 errori, 1 avviso di
  bison (`dbc_parser.y`, conflitti shift/reduce, presente anche upstream). `ovms3.bin`
  3.995.008 byte, 46% libero nello slot OTA da 7 MB.
- Su hardware (dev kit ESP32-S3-WROOM-1-N16R8) sono stati provati solo avvio, PSRAM e WiFi AP, con
  una build precedente alla pulizia finale. **La build attuale non è stata flashata.**

### Come compilare da terminale (PowerShell)

```powershell
. C:\Espressif\tools\Microsoft.v6.1.1.PowerShell_profile.ps1
$env:CMAKE_PROGRAM_PATH='C:\Program Files\Git\usr\bin'; $env:IDF_TARGET='esp32s3'
cp support/sdkconfig.idf6.esp32s3 sdkconfig.s3
idf.py -B build-s3 -D SDKCONFIG=sdkconfig.s3 build
```

Mai in `build/` con `sdkconfig` (sono dell'utente, da VS Code) e mai mentre l'utente compila.
Ricopiare il profilo in `sdkconfig.s3` prima di una build di verifica: Kconfig lo rigenera.

## Da fare

### 1. Prove su hardware (priorità)

Nessuna di queste è stata fatta con il firmware attuale:

- Flash della build attuale e controllo di avvio, PSRAM, WiFi AP (ripetizione delle prove già fatte).
- WiFi client, web UI, SSH, mDNS, server v2 e v3 (MQTT).
- Persistenza della config su `/store` dopo riavvio e dopo un crash.
- CAN1 (TWAI, TX GPIO4, RX GPIO5, transceiver esterno a 3,3 V): prima in **sola ascolto**.
  Trasmettere su un veicolo reale solo con conferma esplicita dell'utente.
- Modulo veicolo `MT90` (Maxus T90) sul veicolo: poll UDS e metriche.
- Gestione dei crash: dati di boot conservati tra i riavvii, backtrace, `module summary`.
- Power management e deep sleep, risveglio.
- Aggiornamento OTA tra `ota_0` e `ota_1` (vedi punto 2).

### 2. OTA: nome prodotto e server

`GetOVMSProduct()` ora restituisce `esp32s3`, quindi gli URL di aggiornamento diventano
`<server>/esp32s3/<tag>/ovms3.bin`. Il server predefinito è ancora `api.openvehicles.com/firmware/ota`
(`ovms_ota.cpp` 305, 1165, 1448; pagine web `web_cfg_firmware.cpp`, `web_cfg_init.cpp`).

- Da decidere: dove pubblicare i binari per l'S3 (server proprio) e se cambiare il server predefinito.
  Finché non c'è un server con il percorso `esp32s3`, l'aggiornamento automatico non trova nulla.
- Da controllare: `components/vehicle_smarteq/src/eq_commands.cpp:656` ha un URL fisso
  `.../firmware/ota/v3.3/edge/ovms3.bin`, cioè un binario per ESP32 classico. Verificare cosa
  succede se viene usato su S3 (ci si aspetta il rifiuto dell'immagine, non è stato provato).

### 3. Hardware opzionale su S3

Compilazione verificata (vedi "Da dove riprendere"). Resta da fare:

- Decidere il cablaggio reale e correggere i pin nella mappa: quelli attuali sono una proposta.
- Provare su hardware, un componente alla volta: MAX7317 (`egpio`), poi can2/can3 in solo
  ascolto, poi il modem (accensione, MUX, rete, GPS).
- Senza MAX7317 (scheda senza espansore) il modem si può già pilotare con GPIO diretti
  (`MODEM_GPIO_PWR`, `MODEM_GPIO_DTR` nella mappa), mentre uscita 12 V (`ext12v`), modalità SWCAN
  e porte EGPIO utente funzionano solo con l'espansore: servirebbe aggiungere il percorso con
  GPIO diretto. È un'aggiunta, il driver MAX7317 resta.
- Conto dei pin sul modulo N16R8: 25 GPIO utilizzabili (1, 2, 4–18, 21, 38–42, 47, 48); la scheda
  completa senza espansore ne richiede circa 21.
- Nota: nel codice `MODEM_GPIO_RX` viene impostato come uscita e `MODEM_GPIO_TX` come ingresso
  prima dell'avvio della UART (`ovms_peripherals.cpp`), e passati a `uart_set_pin` come
  `tx=MODEM_GPIO_TX, rx=MODEM_GPIO_RX`. È codice upstream non toccato: verificare il verso dei
  due segnali sul cablaggio prima di collegare il modem.

### 4. ESP Board Manager

Non è ancora nel progetto. La skill `.claude/skills/esp-board-manager/SKILL.md` descrive ancora le
schede classiche (hw 3.0, 3.1, LilyGO T-Call). Una riscrittura per l'S3 era stata fatta e poi
annullata insieme alle rimozioni di funzionalità (vecchio commit `776b58f`, non più nel branch).
Da rifare solo se l'utente lo chiede, e solo la skill: nessuna rimozione di codice.

### 5. Lavoro RAII ancora aperto

`.claude/handoff-raii.md` è rimasto al 2026-12-04: le parti su toolchain (IDF 5.4.5, target `esp32`,
build Make) sono superate, e alcuni punti che elenca come aperti sono stati corretti dopo
(`bbeea10` task di log, `adf68e6` riscrittura tabella partizioni, `61ee42a` gruppo di difetti).
Va riallineato rileggendo il codice. Secondo quel documento restano aperti, non ricontrollati oggi:

- bug 13 (`network connections list`, buffer liberato su timeout), 21 (`~BufferedShell`),
  31 (`CANopenNodeMetrics`), 32 (semafori `vweup_t26`);
- corse alla distruzione in `canlog::~canlog` e `obd2ecu::~obd2ecu`;
- `CANopenClient` distrutto da `SevconClient` con un job in corso (`rt_sevcon.cpp`);
- allocazioni non controllate (elenco nel documento);
- funzioni Duktape non sicure rispetto a `longjmp`, `DukOvmsCommandRun` con `duk_call` non protetta;
- `OvmsConfig::Restore` ancora manuale; Fase 6 (facoltativa) non iniziata.

### 6. Minori

- `main/ovms_boot.cpp` / `ovms_boot.h`: resta il ramo RISC-V accanto a Xtensa. Non riguarda l'ESP32
  classico; lasciato com'è.
- La documentazione utente (`docs/`, `components/*/docs/*.rst`) non è stata riletta per i
  riferimenti ai moduli OVMS originali.
- `changes.txt`: le voci di questo lavoro sono già presenti (rimozione opzioni hardware, nome
  prodotto OTA `esp32s3`).

## Vincoli da rispettare

- **Non rimuovere funzionalità** (driver, comandi, pagine web, strumenti OTA), anche se disattivate
  o assenti sulla scheda. "Pulizia" significa solo codice morto legato al target. Per una rimozione
  serve una richiesta esplicita che dica cosa si perde.
- Non reintrodurre rami `CONFIG_IDF_TARGET_ESP32`, guardie `ESP_IDF_VERSION`, il build Make, le
  opzioni hardware rimosse.
- Non cambiare `partitions.csv` senza motivo: il layout attuale corrisponde al modulo da 16 MB.
- Non cancellare i tag `last-idf-5.4` e `last-esp32-classic`: sono gli ultimi stati per IDF 5.4.5
  e per ESP32 classico. Si lavora solo su `main`.
- Risposte in italiano; codice, commenti, log, commit e changelog in inglese.

## Decisioni aperte per l'utente

1. Server e percorso per gli aggiornamenti OTA dell'S3.
2. Scheda definitiva: resta la dev kit o ci sarà una scheda con modem, SD, più bus CAN? Da questo
   dipendono la mappa pin e il punto 3.
3. Adottare ESP Board Manager o restare con il file di mappa pin.
4. Riprendere il lavoro RAII (punto 5) prima o dopo le prove su hardware.
