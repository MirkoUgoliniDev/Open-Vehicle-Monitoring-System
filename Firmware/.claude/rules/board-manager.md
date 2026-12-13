---
paths:
  - "**/board_info.yaml"
  - "**/board_peripherals.yaml"
  - "**/board_devices.yaml"
  - "**/board_amend.yaml"
  - "**/sdkconfig.defaults.board"
  - "**/setup_device.c"
  - "components/gen_bmgr_codes/**"
  - "components/board_overlays/**"
  - "components/gpio_maps/**"
  - "main/ovms_peripherals.*"
  - "main/idf_component.yml"
---

# ESP Board Manager (BMGR)

Descrizione della scheda in YAML con `espressif/esp_board_manager`. Dettagli, schema completo e
procedura nella skill `esp-board-manager`; lavoro delegabile all'agente `board-manager-engineer`.
Al 2026-12-05 BMGR non è ancora nel progetto: introdurlo è una decisione dell'utente.

## Regole

- **Sorgente di verità**: i pin e le periferiche di una scheda stanno nei suoi YAML
  (`components/<scheda>/board_*.yaml`). I file `components/gen_bmgr_codes/gen_*` sono generati:
  mai modificarli a mano.
- **Rigenera dopo ogni modifica YAML**: `idf.py bmgr -b <scheda>`. `idf.py build` non rilegge i YAML.
- **Salva `sdkconfig` prima di `idf.py bmgr -b`**: al cambio scheda lo strumento ne fa il backup in
  `components/gen_bmgr_codes/sdkconfig.bmgr_board.old` e cancella l'originale. Dopo, ripristina il
  profilo da `support/` e accetta solo differenze `CONFIG_ESP_BOARD_*`.
- **Un solo proprietario per risorsa hardware**: o la inizializza BMGR, o la classe OVMS (e allora
  la voce YAML ha `init_skip: true` o è un device `custom` senza init). Mai entrambi.
- **Nomi**: cartella scheda e `board:` identici, solo minuscole, cifre e `_`. Il `name` di una
  periferica inizia con il suo tipo (`spi_vspi`, `uart_modem`, `gpio_sw2`).
- **Valori enum** scritti come nome esatto dell'enum IDF (`GPIO_MODE_OUTPUT`, `ADC_ATTEN_DB_12`).
- **Pin dallo schema**: nessun `[IO]` o `[TO_BE_CONFIRMED]` in un file committato. Su ESP32 i GPIO
  34–39 sono solo ingresso.
- **Hardware senza tipo nativo** (CAN/TWAI, MAX7317 su SPI, MCP2515, modem, SD gestita dalla classe
  `sdcard`): device `type: custom`. `gpio_expander` è solo I2C, `fs_fat` monta da solo la scheda.
- **Versione fissata** nel manifest (`"~0.7.6"`), mai `"*"`: lo schema cambia tra versioni minori.
  A ogni aggiornamento leggi la guida `migration/` e rigenera.
- **Dal C++**: header BMGR dentro `extern "C"`; ogni `esp_err_t` controllato; nessuna chiamata da
  costruttori statici `init_priority` (solo da `app_main` in poi); gli handle restano di BMGR, non
  vanno in guard RAII che li rilasciano.
- **Kconfig e BMGR convivono**: BMGR dice cosa c'è sulla scheda, `CONFIG_OVMS_COMP_*` cosa è
  compilato. Un device opzionale si usa solo se entrambe le condizioni sono vere.
- **Impostazioni di scheda** (flash, PSRAM) in `sdkconfig.defaults.board`; non spostarci la tabella
  delle partizioni senza valutare gli OTA dei moduli in campo.
- **Varianti hardware** (altre schede ESP32-S3): amend (`board_amend.yaml`) se le differenze sono
  poche, scheda separata se sono molte. I file di `components/gpio_maps` (inclusi da
  `ovms_peripherals.h` tramite `CONFIG_OVMS_GPIO_MAP_FILE`) restano finché ogni scheda supportata
  ha il suo YAML.
- **Modifica visibile → `changes.txt`**, e misura `ovms3.bin` prima e dopo l'introduzione.
