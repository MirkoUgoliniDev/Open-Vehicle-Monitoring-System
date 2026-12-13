---
name: esp-board-manager
description: Introduce e usa ESP Board Manager (BMGR, componente espressif/esp_board_manager) nel firmware OVMS v3 — descrizione della scheda in YAML (board_info / board_peripherals / board_devices), generazione del codice con `idf.py bmgr`, device custom per CAN, MAX7317 e modem, API runtime da C++. Usala quando l'utente chiede di adottare Board Manager, creare o modificare una scheda (hw 3.0, 3.1, LilyGO T-Call o una scheda nuova), spostare i pin da `ovms_peripherals.h` / `gpio_maps` a YAML, o risolvere errori di `idf.py bmgr` e di `gen_bmgr_codes`.
---

# ESP Board Manager (BMGR) nel firmware OVMS v3

Stato al 2026-12-05: **BMGR non è ancora nel progetto.** Questa skill è stata scritta leggendo la
documentazione ufficiale, non provando lo strumento su questo repository. Ogni punto marcato
**[DA VERIFICARE]** va confermato alla prima esecuzione reale e poi corretto qui.

Rispondi all'utente in italiano; YAML, codice, commenti e changelog in inglese.

## 1. Cos'è e cosa non è

- Componente Espressif `espressif/esp_board_manager` (ultima versione vista: **0.7.6**). Descrive la
  scheda in YAML, genera codice C di inizializzazione con `idf.py bmgr -b <board>` e offre un'API
  runtime che restituisce periferiche e device **per nome**.
- Scopo: separare la scheda dall'applicazione, così la stessa applicazione gira su più schede
  cambiando solo la scheda selezionata.
- ESP-IDF supportati: 5.4 (≥ 5.4.4), 5.5 (≥ 5.5.3), "6.0 e successivi". **6.1 non è nominato
  esplicitamente [DA VERIFICARE]**; l'unico riferimento è il campo SPI `dma_burst_size` ("IDF v6.1+").
- **ESP32 classico supportato**: il catalogo contiene schede `esp32` (ESP32-DevKitC, ESP32-PICO-KIT,
  ESP-WROVER-KIT, M5Stack Basic/Core2…).
- È una libreria **C**. Non è documentato se gli header hanno le guardie `extern "C"`
  **[DA VERIFICARE]** (vedi §8).
- Versione 0.x: lo schema YAML cambia tra versioni minori (guide "migrate to 0.6" e "0.7").
  **Fissa la versione** nel manifest, non usare `"*"`.

### Tipi supportati

| Periferiche (`board_peripherals.yaml`) | Device (`board_devices.yaml`) |
|---|---|
| `gpio`, `spi`, `i2c`, `i2s`, `uart`, `adc`, `dac`, `ledc`, `pcnt`, `rmt`, `mcpwm`, `sdm`, `anacmpr`, `dsi`, `ldo` | `fs_fat`, `fs_spiffs`, `littlefs`, `gpio_ctrl`, `power_ctrl`, `gpio_expander`, `button`, `knob`, `led_strip`, `ledc_ctrl`, `ethernet`, `audio_codec`, `display_lcd`, `lcd_touch`, `camera`, `custom` |

**Non esistono** periferiche `twai`/`can` né `sdmmc`, e `gpio_expander` è solo I2C (driver
`esp_io_expander_*`). Per OVMS questo significa che CAN, MAX7317 (SPI) e modem passano dal tipo
`custom` o restano fuori da BMGR.

## 2. Come si incastra con OVMS

Oggi l'hardware è descritto così:

- pin in `main/ovms_peripherals.h` (blocco `CONFIG_OVMS_HW_DEFAULT_GPIO_MAP`) oppure in un file di
  `components/gpio_maps/` scelto da `CONFIG_OVMS_GPIO_MAP_FILE`;
- varianti hardware con `CONFIG_OVMS_HW_BASE_3_0` / `_3_1` (cambiano i pin del modem);
- `Peripherals::Peripherals()` (`main/ovms_peripherals.cpp`) crea gli oggetti driver, e **ogni classe
  inizializza il proprio hardware nel costruttore** (`spi`, `max7317`, `esp32can`, `mcp2515`,
  `sdcard`, `esp32adc`, `modem`).

Mappa hardware OVMS → BMGR (pin del mapping di default; **ricontrolla sempre sullo schema**):

| Hardware OVMS | Pin | In BMGR |
|---|---|---|
| Bus VSPI (MCP2515, MAX7317) | MISO 19, MOSI 23, CLK 18, host `SPI3_HOST` | periferica `spi`, `spi_port: 2` |
| CS MAX7317 / MCP2515 #1 / #2 | 21 / 5 / 27 | campi `config` del device `custom` (il CS è del device, non del bus) |
| INT MCP2515 #1 / #2 | 34 / 35 (solo ingresso) | campi `config` del device `custom` |
| CAN1 interno (TWAI) | TX 25, RX 26 | device `custom` (nessun tipo nativo) |
| Scheda SD (SDMMC 1 bit) | CLK 14, CMD 15, D0 2, CD 39 | device `fs_fat`, `sub_type: sdmmc`, oppure `custom` (vedi sotto) |
| Modem (UART1) | hw 3.0: RX 16 / TX 17 — hw 3.1: RX 13 / TX 4 | periferica `uart` + device `custom` |
| ADC 12 V | `ADC_UNIT_1`, canale 0, 12 dB, 12 bit | periferica `adc`, `role: oneshot` |
| Pulsante SW2 | GPIO 0 | periferica `gpio` (o device `button`) |
| EGPIO MAX7317 (modem EN 0, 12 V 1, CAN1 EN 2, DTR 3…) | porte dell'expander | campi `config` del device `custom` del MAX7317 |

Punti di attrito, da tenere presenti prima di proporre qualsiasi modifica:

1. **Doppia inizializzazione.** Se BMGR inizializza un bus e poi il costruttore OVMS lo inizializza
   di nuovo, il secondo `spi_bus_initialize` / `uart_driver_install` fallisce. Ogni risorsa ha **un
   solo** proprietario: o BMGR (e la classe OVMS riceve l'handle), o la classe OVMS (e in YAML la
   voce ha `init_skip: true` o è un device `custom` senza init).
2. **Scheda SD.** `fs_fat` monta lui il filesystem (`esp_vfs_fat_sdmmc_mount`), mentre la classe
   `sdcard` di OVMS gestisce da sé card detect, mount/unmount a caldo ed eventi `sd.mounted`.
   Non usare `fs_fat` senza `init_skip: true`, altrimenti i due si contendono lo slot.
3. **Ordine di avvio.** `esp_board_manager_init()` va chiamata **da un task FreeRTOS**, quindi in
   `app_main` o dopo: mai da un costruttore statico `init_priority(...)`. Il punto naturale è
   subito prima di `new Peripherals()` in `Housekeeping`.
4. **`sdkconfig`.** Vedi §6: BMGR può cancellare `sdkconfig`.
5. **Dimensione e dipendenze.** BMGR dichiara 10 dipendenze e di default tira dentro
   `espressif/esp_boards` (le schede ufficiali) **[DA VERIFICARE se evitabile]**. Misura
   `ovms3.bin` prima e dopo.

### Strategia consigliata: a fasi, reversibile

- **Fase A — solo descrizione.** YAML completi, tutto con `init_skip: true` o device `custom` senza
  funzione di init. Il codice OVMS legge i pin con `esp_board_manager_get_device_config()` /
  `_get_periph_config()` al posto dei `#define`. Nessun cambio di chi inizializza cosa.
  Guadagno: una scheda nuova è una cartella YAML, non un header + Kconfig.
- **Fase B — bus a BMGR.** Una risorsa per volta (prima ADC e GPIO, poi UART, poi SPI): BMGR
  inizializza, la classe OVMS riceve l'handle. Build e prova su hardware dopo ciascuna.
- **Fase C — pulizia.** Rimozione di `gpio_maps` e dei `#define` solo quando tutte le schede
  supportate hanno la loro cartella YAML.

Non saltare alla Fase B senza una prova su modulo reale della Fase A.

## 3. Prerequisiti e installazione

Prima di tutto **salva la configurazione**: `sdkconfig` non è versionato e BMGR può cancellarlo.

```powershell
Copy-Item sdkconfig support\sdkconfig.idf6.esp32s3 -Force   # solo se sdkconfig contiene modifiche volute
```

Ambiente (vedi skill `build-firmware`):

```powershell
. C:\Espressif\tools\Microsoft.v6.1.1.PowerShell_profile.ps1
$env:CMAKE_PROGRAM_PATH='C:\Program Files\Git\usr\bin'; $env:IDF_TARGET='esp32s3'
```

1. **Dipendenza** in `main/idf_component.yml` (dichiarala qui, direttamente: una dipendenza
   indiretta fa ricadere lo strumento sul target sbagliato):
   ```yaml
   dependencies:
     espressif/esp_board_manager:
       version: "~0.7.6"
       require: public
   ```
   Poi `idf.py reconfigure` (o `idf.py build`): il componente arriva in
   `managed_components/espressif__esp_board_manager`. `dependencies.lock` cambia: va committato.
2. **Comando `idf.py bmgr`.** Da IDF 6.0 l'estensione `idf_ext.py` del componente dovrebbe essere
   trovata da sola **[DA VERIFICARE su 6.1.1]**. Se `idf.py bmgr -l` risponde "No such command":
   ```powershell
   pip install esp-bmgr-assist        # nell'ambiente Python di IDF 6.1.1 già attivato
   ```
   Va reinstallato dopo ogni cambio di ambiente Python di IDF. Ripiego manuale:
   `$env:IDF_EXTRA_ACTIONS_PATH = "<progetto>\managed_components\espressif__esp_board_manager"`.
3. Verifica: `idf.py bmgr -l` elenca le schede; `idf.py bmgr -l esp32` filtra per chip.

## 4. Creare la scheda OVMS

Le schede personalizzate stanno in `components/<nome_scheda>/` (trovate senza opzioni). Nome: solo
minuscole, cifre e `_`; **niente trattini**; deve coincidere con `board` in `board_info.yaml`.

```
components/ovms_hw31/
  board_info.yaml            # obbligatorio
  board_peripherals.yaml     # obbligatorio
  board_devices.yaml         # obbligatorio
  sdkconfig.defaults.board   # facoltativo: sdkconfig specifici della scheda
  setup_device.c             # facoltativo: init dei device custom, hook di pre-init
  Kconfig.projbuild          # facoltativo: simboli Kconfig della scheda
```

I tre YAML obbligatori sono ciò che fa riconoscere la cartella come scheda. BMGR compila
ricorsivamente tutti i `.c`/`.cpp`/`.S` della cartella. Scheletro vuoto: `idf.py bmgr -n ovms_hw31`.

### `board_info.yaml`

```yaml
board: ovms_hw31
chip: esp32
version: "1.0.0"            # versione dello SCHEMA, non della scheda
description: "OVMS v3 module, hardware 3.1"
manufacturer: "Open Vehicles"
```

### Regole YAML valide per tutti i file

- Chiave di primo livello una sola volta: `peripherals:` oppure `devices:` (liste).
- `name` di una periferica **deve iniziare con il tipo** (`spi_vspi`, `uart_modem`, `gpio_sw2`).
  `name` di un device è libero ma unico. Minuscole, cifre, `_`; non solo cifre.
- I valori enum sono i **nomi esatti** degli enum IDF (`GPIO_MODE_OUTPUT`, non `1` né `"output"`):
  il generatore copia la stringa, un refuso diventa errore di compilazione.
- Pin: interi; `-1` = non usato. Nei template `# [IO]` marca un pin da prendere dallo schema e
  `# [TO_BE_CONFIRMED]` un valore da confermare sul datasheet: non lasciarne nessuno.
- Un device referenzia le periferiche con un selettore di ruolo, uno solo per voce:
  `spi_name`, `i2c_name`, `gpio_name`, `pa_name`, `reset_name`, `dsi_name`, `ldo_name`. La forma
  `name:` funziona ancora solo per i device `custom` e `power_ctrl/custom`; altrove dà un avviso.
- Campi comuni: `version` (schema), `init_skip: true` (non inizializzare in
  `esp_board_manager_init()`), e per i device `depends_on`, `power_ctrl_device`, `dependencies`
  (componenti aggiuntivi, finiscono in `gen_bmgr_codes/idf_component.yml`).
- `${BOARD_PATH}` è la cartella della scheda (solo in questa forma esatta).
- Ancore YAML (`&`, `*`, `<<:`) funzionano.

### `board_peripherals.yaml` — bozza per hw 3.1 **[DA VERIFICARE sullo schema]**

```yaml
peripherals:
  - name: spi_vspi
    type: spi
    role: master
    init_skip: true                 # Phase A: the OVMS `spi` class still owns the bus
    config:
      spi_bus_config:
        spi_port: 2                 # 0=SPI1_HOST, 1=SPI2_HOST, 2=SPI3_HOST
        mosi_io_num: 23
        miso_io_num: 19
        sclk_io_num: 18

  - name: uart_modem
    type: uart
    init_skip: true                 # Phase A: the OVMS `modem` class installs the driver
    config:
      uart_num: 1
      tx_io_num: 4                  # hw 3.0: 17
      rx_io_num: 13                 # hw 3.0: 16
      uart_config:
        baud_rate: 115200

  - name: adc_12v
    type: adc
    role: oneshot
    init_skip: true                 # Phase A: the OVMS `esp32adc` class owns the unit
    config:
      unit_id: ADC_UNIT_1
      channel_id: 0
      atten: ADC_ATTEN_DB_12
      bit_width: ADC_BITWIDTH_12

  - name: gpio_sw2
    type: gpio
    config:
      pin: 0
      mode: GPIO_MODE_INPUT
      pull_up: true
```

Campi disponibili, per riferimento:

- **gpio**: `pin` (obbligatorio), `mode` (`GPIO_MODE_INPUT` default, `_OUTPUT`, `_INPUT_OUTPUT`,
  `_OUTPUT_OD`, `_INPUT_OUTPUT_OD`, `_DISABLE`), `pull_up`, `pull_down`, `intr_type`
  (`GPIO_INTR_DISABLE` default, `_POSEDGE`, `_NEGEDGE`, `_ANYEDGE`, `_LOW_LEVEL`, `_HIGH_LEVEL`),
  `default_level`. Handle: `periph_gpio_handle_t { gpio_num_t gpio_num; }`.
- **spi** (tutto sotto `config.spi_bus_config`): `spi_port`, `mosi_io_num`, `miso_io_num`,
  `sclk_io_num`, `quadwp_io_num`, `quadhd_io_num`, `data4..7_io_num`, `max_transfer_sz` (4092),
  `dma_burst_size` (IDF 6.1+), `flags`, `isr_cpu_id`, `intr_flags`. Handle:
  `periph_spi_handle_t { spi_host_device_t spi_port; }`, da passare a `spi_bus_add_device`.
  CS, D/C e clock sono del device, non del bus.
- **uart**: `uart_num`, `tx_io_num`, `rx_io_num`, `rts_io_num`, `cts_io_num`, `rx_buffer_size` (256),
  `tx_buffer_size` (256), `uart_mode`, `use_queue` (false), `queue_size` (10), `intr_alloc_flags`,
  e sotto `uart_config`: `baud_rate`, `data_bits`, `parity`, `stop_bits`, `flow_ctrl`,
  `rx_flow_ctrl_thresh`, `source_clk`. Handle:
  `periph_uart_handle_t { uart_port_t uart_num; QueueHandle_t uart_queue; }`.
- **adc** `role: oneshot`: `unit_id`, `channel_id`, `atten`, `bit_width`, `clk_src` (0), `ulp_mode`.
  `role: continuous`: `sample_freq_hz`, `conv_frame_size`, `max_store_buf_size`, `format`,
  `conv_mode`, `patterns` (lista di `unit`/`channel`/`atten`/`bit_width`). Handle: union
  `periph_adc_handle_t { adc_oneshot_unit_handle_t oneshot; adc_continuous_handle_t continuous; }`.
- **i2c**: `port`, `pins.sda`, `pins.scl`, `clk_source`, `enable_internal_pullup` (true),
  `glitch_count` (7). Handle nativo `i2c_master_bus_handle_t`. Indirizzo e frequenza sono del device.
- **ledc**: `gpio_num`, `channel`, `timer_sel`, `freq_hz`, `duty`, `duty_resolution`, `speed_mode`.

Su ESP32 classico i GPIO 34–39 sono solo ingresso e senza pull interni: BMGR valida i pin contro il
catalogo del chip e rifiuta le configurazioni impossibili (errore "SoC capability validation").

### `board_devices.yaml` — device `custom` per l'hardware OVMS

Un device `custom` senza funzione di init registrata è **solo configurazione**: BMGR genera una
struct tipizzata e il codice OVMS la legge. È il modo giusto per la Fase A.

```yaml
devices:
  - name: can1_twai
    type: custom
    chip: esp32_twai
    config:
      tx_gpio: 25
      rx_gpio: 26
      egpio_enable_port: 2          # MAX7317 port driving the transceiver RS pin

  - name: egpio_max7317
    type: custom
    chip: max7317
    config:
      cs_gpio: 21
      clock_hz: 10000000
      modem_en_port: 0
      ext12v_port: 1
      modem_dtr_port: 3
    peripherals:
      - name: spi_vspi

  - name: can2_mcp2515
    type: custom
    chip: mcp2515
    config:
      cs_gpio: 5
      int_gpio: 34
      clock_hz: 10000000
    peripherals:
      - name: spi_vspi

  - name: can3_mcp2515
    type: custom
    chip: mcp2515
    config:
      cs_gpio: 27
      int_gpio: 35
      clock_hz: 10000000
    peripherals:
      - name: spi_vspi

  - name: sdcard
    type: custom
    chip: sdmmc_1bit
    config:
      clk_gpio: 14
      cmd_gpio: 15
      d0_gpio: 2
      cd_gpio: 39
```

Regole del tipo `custom`:

- Struct generata in `components/gen_bmgr_codes/gen_board_device_custom.h`, nome
  `dev_custom_<nome_device>_config_t` (`dev_custom_can2_mcp2515_config_t`).
- Campi fissi iniziali: `const char *name, *type, *chip`. Poi una chiave YAML = un campo, con tipo
  dedotto dal valore: bool → `bool`; intero → il più piccolo tipo che lo contiene, con segno
  preferito (`21` → `int8_t`, `10000000` → `int32_t`); float → `float`; stringa → `const char *`;
  dizionario → sotto-struct `<padre>_<chiave>_t`; lista di scalari → array.
  **Attenzione ai tipi stretti**: non fare aritmetica su un `int8_t` senza cast.
- `peripherals`: al massimo 4. Con una sola periferica la struct ha `peripheral_count` e
  `peripheral_name`; con più di una `peripheral_names[]`.
- La chiave `peripherals` dentro `config:` è riservata.
- Senza init registrata usa **solo** `esp_board_manager_get_device_config()`: `_get_device_handle()`
  su un device senza init restituisce errore (la documentazione è incoerente su questo punto).

Device `custom` **con** init (Fase B), in `setup_device.c`:

```c
#include "gen_board_device_custom.h"
#include "dev_custom.h"

static int egpio_init(void *cfg, int cfg_size, void **device_handle)
{
    const dev_custom_egpio_max7317_config_t *c = cfg;
    /* create the SPI device on c->peripheral_name, store the handle */
    *device_handle = NULL;
    return 0;                       /* 0 = success */
}

static int egpio_deinit(void *device_handle)
{
    return 0;
}

CUSTOM_DEVICE_IMPLEMENT(egpio_max7317, egpio_init, egpio_deinit);   /* name = YAML name, exact */
```

Proteggi con `#if __has_include(<header.h>)` ogni header di driver di terzi.

### Tipi nativi utili più avanti

- **`fs_fat`** (`sub_type: sdmmc` | `spi`): `config.mount_point`, `config.vfs_config`
  (`format_if_mount_failed`, `max_files`, `allocation_unit_size`), `config.sub_config` con
  `slot`, `frequency`, `bus_width`, `slot_flags`, `pins` (`clk`, `cmd`, `d0`…`d7`, `cd`, `wp`).
  Handle `dev_fs_fat_handle_t { sdmmc_card_t *card; sdmmc_host_t host; char *mount_point; }`.
  **`format_if_mount_failed: true` formatta la scheda**: lascialo `false`.
- **`gpio_ctrl`**: `active_level`, `default_level`, `init_level` + `gpio_name`. Handle
  `periph_gpio_handle_t`.
- **`power_ctrl`** (`sub_type: gpio` | `custom`): alimentazioni; gli altri device lo citano con
  `power_ctrl_device`.
- **`gpio_expander`**: solo I2C con driver `esp_io_expander_*`; richiede la factory
  `io_expander_factory_entry_t`. **Non adatto al MAX7317**, che è SPI.

### Varianti: hw 3.0, LilyGO T-Call

Due modi, in ordine di preferenza:

1. **Amend**: una cartella con `board_amend.yaml` che modifica una scheda base.
   ```yaml
   # components/board_overlays/ovms_hw30/board_amend.yaml  (apply with: idf.py bmgr -b ovms_hw31 -a <dir>)
   version: "1.0"
   description: "OVMS hw 3.0: modem UART pins"
   apply:
     - modem_pins.yaml
   ```
   I frammenti elencati in `apply:` hanno `peripherals:` o `devices:` in testa; le voci con lo
   stesso `name` sono fuse campo per campo (`config` in profondità), quelle nuove aggiunte. I file
   non elencati sono ignorati. I sorgenti `.c` elencati sostituiscono i simboli `weak` della base.
2. **Scheda separata** (`components/ovms_hw30/`, `components/lilygo_tc_v11/`) quando le differenze
   sono molte. Parti dai file di `components/gpio_maps/`.

## 5. Generare e compilare

```powershell
idf.py bmgr -b ovms_hw31          # genera components/gen_bmgr_codes
idf.py build
```

Opzioni di `idf.py bmgr` (alias storico `gen-bmgr-config`; non usarli insieme):

| Opzione | Effetto |
|---|---|
| `-b, --board` | nome, indice o percorso della scheda (in script usa il **nome**, l'indice cambia) |
| `-l, --list-boards [FILTRO]` | elenca le schede trovate, con la sorgente |
| `-c, --customer-path` | cartelle aggiuntive di schede, separate da `;` (l'ultima vince) |
| `-a, --amend DIR` | applica una cartella con `board_amend.yaml` |
| `-n, --new-board` | crea lo scheletro di una scheda |
| `-x, --clean` | cancella il codice generato |
| `--peripherals-only`, `--devices-only`, `--kconfig-only` | generazione parziale |
| `--skip-sdkconfig-check`, `--skip-soc-capability-check` | salta le validazioni (solo diagnosi) |
| `--log-level` | `DEBUG`, `INFO`, `WARNING`, `ERROR` |

Ordine di ricerca delle schede (a parità di nome vince l'ultima): `managed_components/*boards*` →
`components/` del progetto → dipendenze con `path`/`override_path` → cartelle di `-c`.
`-b <percorso>` scavalca tutto.

Cosa viene generato in `components/gen_bmgr_codes/` — è **un componente vero del build**, non una
cache: `gen_board_periph_config.c`, `gen_board_periph_handles.c`, `gen_board_device_config.c`,
`gen_board_device_handles.c`, `gen_board_info.c`, `gen_board_device_custom.h`,
`gen_board_metadata.yaml`, `board_manager.defaults`, `Kconfig.projbuild`, `CMakeLists.txt`,
`idf_component.yml`.

**I YAML non vengono riletti da `idf.py build`**: dopo ogni modifica rilancia `idf.py bmgr -b`.
Non modificare a mano i file `gen_*`: la generazione successiva li sovrascrive.

### Versionare o no `gen_bmgr_codes`

La documentazione non lo dice. **Scelta proposta per questo progetto (da confermare con l'utente):
committarlo**, perché l'utente compila dal pulsante Build di VS Code, che non lancia `idf.py bmgr`;
senza la cartella il build fallisce con `undefined reference to g_esp_board_*`. Non committare
`sdkconfig.bmgr_board.old`.

## 6. `sdkconfig`: la parte delicata

- **Cambiare scheda con `idf.py bmgr -b <altra>` fa il backup di `sdkconfig` in
  `components/gen_bmgr_codes/sdkconfig.bmgr_board.old` e cancella l'originale.** Alla prima
  introduzione di BMGR considera perso `sdkconfig`: riparti da `support/sdkconfig.idf6.esp32s3`.
- Precedenza dei default quando `sdkconfig` non esiste (l'ultimo vince): `sdkconfig.defaults` del
  progetto → `gen_bmgr_codes/board_manager.defaults` → variabile `SDKCONFIG_DEFAULTS` →
  `-D SDKCONFIG_DEFAULTS`. **I default della scheda battono quelli del progetto.**
- OVMS non usa `sdkconfig.defaults` ma copia un profilo da `support/`: dopo `idf.py bmgr -b`
  ricopia il profilo e controlla con `git diff --no-index support/sdkconfig.idf6.esp32s3 sdkconfig`
  che siano cambiate solo le righe `CONFIG_ESP_BOARD_*`. Poi aggiorna il profilo in `support/`.
- Simboli scritti da BMGR: `CONFIG_ESP_BOARD_<BOARD>=y`, `CONFIG_ESP_BOARD_NAME`,
  `CONFIG_ESP_BOARD_PERIPH_*_SUPPORT`, `CONFIG_ESP_BOARD_DEV_*_SUPPORT`. Non scriverli a mano.
- Le impostazioni proprie della scheda (flash 16 MB, PSRAM, tabella partizioni) vanno in
  `sdkconfig.defaults.board`. **Non spostarci `partitions.csv`** senza valutare gli OTA dei moduli
  in campo (vedi rule `build-system`).
- Non cambiare scheda da `idf.py menuconfig`: solo con `idf.py bmgr -b`.

## 7. API runtime

Header unico: `esp_board_manager_includes.h`.

```c
esp_err_t esp_board_manager_init(void);       // peripherals first, then devices; once
esp_err_t esp_board_manager_deinit(void);
esp_err_t esp_board_manager_get_periph_handle(const char *name, void **handle);
esp_err_t esp_board_manager_get_device_handle(const char *name, void **handle);
esp_err_t esp_board_manager_get_periph_config(const char *name, void **config);
esp_err_t esp_board_manager_get_device_config(const char *name, void **config);
bool      esp_board_manager_check_name(const char *name);
esp_err_t esp_board_manager_init_device_by_name(const char *name);     // for init_skip devices
esp_err_t esp_board_manager_deinit_device_by_name(const char *name);
esp_err_t esp_board_manager_get_board_info(esp_board_info_t *info);    // works without init
esp_err_t esp_board_manager_print(void);                               // dump of what is initialised
esp_err_t esp_board_periph_init(const char *name);                     // for init_skip peripherals
const char *esp_board_manager_err_to_name(esp_err_t err);
```

Comportamento:

- `init` va chiamata da un task; riesce una volta sola (`ESP_BOARD_ERR_MANAGER_ALREADY_INIT`).
  Se l'init di un device fallisce, le periferiche vengono rilasciate.
- Le `get_*_handle` restituiscono solo oggetti **già inizializzati** e non inizializzano nulla
  (eccezione documentata: `esp_board_periph_get_handle()`, che inizializza al volo).
- `get_*_config` funziona anche per voci non inizializzate: è la base della Fase A. Il puntatore è
  di proprietà di BMGR.
- Init e deinit sono a conteggio di riferimenti.
- Errori in `esp_board_manager_err.h`: `ESP_BOARD_ERR_MANAGER_NOT_INIT`,
  `…_PERIPH_NOT_FOUND`, `…_DEVICE_NOT_FOUND`, `ESP_BOARD_ERR_DEVICE_NO_HANDLE`,
  `ESP_BOARD_ERR_DEVICE_INIT_FAILED`, `ESP_BOARD_ERR_DEVICE_DEP_IN_USE`…
- Hook di scheda: `esp_err_t esp_board_runtime_pre_init(void)` (default `weak`); **una sola**
  definizione forte in tutto il firmware, tipicamente in `setup_device.c`.

## 8. Uso dal C++ di OVMS

Prima cosa da controllare, una volta scaricato il componente:

```powershell
Select-String -Path managed_components\espressif__esp_board_manager\include\*.h -Pattern 'extern "C"'
```

Se le guardie mancano, includi così (e lascia il wrapper anche se ci sono: è innocuo):

```cpp
extern "C"
  {
#include "esp_board_manager_includes.h"
#include "gen_board_device_custom.h"
  }
```

Esempio in stile del progetto (Fase A), in `Peripherals::Peripherals()`:

```cpp
  dev_custom_can2_mcp2515_config_t* can2cfg = NULL;
  esp_err_t err = esp_board_manager_get_device_config("can2_mcp2515", (void**)&can2cfg);
  if (err != ESP_OK || can2cfg == NULL)
    {
    ESP_LOGE(TAG, "Board: no config for can2_mcp2515: %s", esp_board_manager_err_to_name(err));
    }
  else
    {
    m_mcp2515_1 = new mcp2515("can2", m_spibus, SPI3_HOST, can2cfg->clock_hz,
      can2cfg->cs_gpio, can2cfg->int_gpio);
    }
```

Regole:

- Il componente che usa l'API deve dichiararla: in `main/CMakeLists.txt` aggiungi
  `espressif__esp_board_manager` e `gen_bmgr_codes` ai requisiti **[DA VERIFICARE i nomi esatti]**.
- Controlla sempre il valore di ritorno: senza eccezioni un puntatore nullo è un crash.
- Un device opzionale si prova con `esp_board_manager_check_name("can3_mcp2515")`, e continua a
  dipendere anche dall'opzione Kconfig OVMS (`CONFIG_OVMS_COMP_MCP2515`…): BMGR dice cosa c'è sulla
  scheda, Kconfig cosa è compilato.
- Chiama `esp_board_manager_init()` una volta, da `app_main` o da `Housekeeping`, prima di
  `new Peripherals()`. In Fase A con tutto `init_skip` serve solo se ci sono voci senza `init_skip`.
- Gli handle di BMGR appartengono a BMGR: non metterli in guard RAII che li rilasciano
  (rule `raii`). Il rilascio è `esp_board_manager_deinit()`.
- Nessun nuovo `-Wno-…`, nessuna guardia `ESP_IDF_VERSION`.

## 9. Procedura completa

1. Chiedi all'utente la conferma per introdurre la dipendenza: è una scelta di progetto.
2. Assicurati che nessun build sia in corso da VS Code (stessa cartella `build/`).
3. Annota la dimensione attuale di `ovms3.bin` e salva `sdkconfig` in `support/`.
4. Lavora su un branch dedicato di breve durata partendo da `main`.
5. Aggiungi la dipendenza (§3) e verifica `idf.py bmgr -l`.
6. Crea `components/ovms_hw31/` con i tre YAML (§4), pin presi da `main/ovms_peripherals.h` **e
   ricontrollati con l'utente sullo schema**: nessun `[IO]` o `[TO_BE_CONFIRMED]` residuo.
7. `idf.py bmgr -b ovms_hw31`; leggi `gen_board_metadata.yaml` e `gen_board_device_custom.h`.
8. Ripristina e controlla `sdkconfig` (§6).
9. Collega il codice (§8), una risorsa per volta, lasciando i `#define` finché tutto compila.
10. `idf.py build` fino a 0 errori e 0 avvisi. Confronta la dimensione del binario.
11. `changes.txt`: una voce (`Build: board hardware described with ESP Board Manager …`).
    Aggiorna `CLAUDE.md` e la rule `build-system` (nuovo passo `idf.py bmgr -b` nel build).
12. Prova su modulo: avvio, CAN in sola ascolto, SD, modem, ADC 12 V, EGPIO. Non trasmettere su un
    CAN di veicolo reale senza conferma esplicita.
13. Aggiorna questa skill togliendo i **[DA VERIFICARE]** risolti.

## 10. Errori noti e rimedi

| Sintomo | Causa | Rimedio |
|---|---|---|
| `idf.py bmgr`: comando non trovato | estensione non scoperta | `pip install esp-bmgr-assist` nell'ambiente IDF attivo; ripiego `IDF_EXTRA_ACTIONS_PATH` |
| `Error: No such option: -l` | `esp-bmgr-assist` vecchio dopo cambio di IDF | `python -m pip install --upgrade esp-bmgr-assist` |
| Scheda non trovata | nome con trattini o maiuscole, o diverso da `board:` | `idf.py bmgr -l`; rinomina la cartella |
| Modifica YAML senza effetto | generazione non rilanciata, o file non in `apply:` | `idf.py bmgr -b <scheda> [-a <amend>]` |
| "SoC capability validation failed" | pin o periferica non valida per `esp32` | correggi lo YAML; solo per diagnosi `--skip-soc-capability-check` |
| `undefined reference to g_esp_board_*` | `gen_bmgr_codes` incompleto o escluso dal build | rigenera; controlla che esista `gen_bmgr_codes/CMakeLists.txt` |
| `Failed to resolve component 'esp_board_manager' required by component 'gen_bmgr_codes'` | residui di una generazione precedente | `idf.py bmgr -x`, poi `idf.py bmgr -b <scheda>` |
| "version solving failed" | versioni incompatibili tra BMGR e componenti schede | `esp_boards 0.7.x` richiede BMGR ≥ 0.7.4; allinea le versioni |
| Handle o config non disponibile a runtime | `init_skip`, init fallita, nome errato | `esp_board_manager_print()`; `…_init_device_by_name()` |
| `Timed out waiting for board manager bootstrap lock` | lock `.esp_bmgr_py.lock` rimasto | chiudi gli altri `idf.py`; `Remove-Item .esp_bmgr_py.lock`; `$env:ESP_BMGR_LOCK_TIMEOUT="120"` |
| Lo strumento lavora sul target sbagliato | dipendenza solo indiretta | dichiarala in `main/idf_component.yml`; `$env:IDF_TARGET='esp32s3'` |
| Comportamento strano dopo cambio scheda | `sdkconfig` incoerente | ripristina il profilo da `support/` e ricompila |

Diagnosi: `$env:ESP_BMGR_DEBUG=1; idf.py bmgr -l`. Altre variabili:
`ESP_BOARD_MANAGER_SKIP_SDKCONFIG_CHECK=1`, `ESP_BOARD_MANAGER_SKIP_SOC_CAPABILITY_CHECK=1`,
`ESP_BOARD_MANAGER_DISABLE_AUTO_AMEND=1`.

## 11. Cosa non fare

- Non lanciare `idf.py bmgr -b` senza aver salvato `sdkconfig`.
- Non far inizializzare la stessa risorsa a BMGR e a una classe OVMS.
- Non usare `fs_fat` con init automatica finché esiste la classe `sdcard`.
- Non usare `gpio_expander` per il MAX7317.
- Non chiamare l'API BMGR da costruttori statici.
- Non modificare `managed_components/` né i file `gen_*` a mano.
- Non togliere `gpio_maps` / i `#define` prima che tutte le schede abbiano il loro YAML.
- Non usare `"*"` come versione della dipendenza.

## 12. Fonti

- Sito: https://board-manager.espressif.com/en
- Documentazione: https://docs.espressif.com/projects/esp-board-manager/en/latest/
  (`programming-guide/board-directory.html`, `programming-guide/yaml-rules.html`,
  `programming-guide/generation-flow.html`, `programming-guide/board-path-priority.html`,
  `programming-guide/advanced-runtime.html`, `create-board/manual-create.html`,
  `create-board/amend.html`, `references/peripherals/`, `references/devices/`, `references/api/`,
  `references/boards/`, `faq.html`, `tools/esp-bmgr-assist.html`, `migration/`)
- Registro: https://components.espressif.com/components/espressif/esp_board_manager
- Sorgenti: https://github.com/espressif/esp-board-manager

Se la versione installata è più recente della 0.7.6, rileggi le pagine `migration/` prima di
fidarti di questa skill: lo schema YAML cambia tra versioni minori.
