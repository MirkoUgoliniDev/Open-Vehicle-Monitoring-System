---
paths:
  - "*.kicad_pcb"
  - "mcu.kicad_sch"
  - "storage.kicad_sch"
  - "expansion_can.kicad_sch"
  - "modem_ws.kicad_sch"
  - "ESP32_CONNESSIONI.md"
  - "MAPPA_PIN_ESP32S3_FIRMWARE.md"
  - "HANDOFF_FIRMWARE.md"
---

# ESP32-S3 (U5) e mappa dei GPIO

Modulo **ESP32-S3-WROOM-1U-N16R8** (LCSC C3013946): 16 MB flash richiesti dalla tabella delle partizioni
del firmware, 8 MB PSRAM ottale, VDD_SPI a 3,3 V, antenna esterna U.FL (pigtail verso RF3). Impronta e
modello 3D: `OVMS:ESP32-S3-WROOM-1U` da libreria ufficiale KiCad/Espressif.

## Pin vietati o delicati
- **IO35, IO36, IO37**: riservati alla PSRAM ottale. Mai usarli.
- **IO26–IO32**: non escono dal modulo (flash e PSRAM).
- **Strapping**: IO0 (boot: pull-up interno, BOOT S2 a massa = download), IO3 (sorgente JTAG), IO45
  (VDD_SPI), IO46. Nessun circuito deve forzarli all'accensione; IO3, IO45, IO46 restano non collegati.
- **IO39–IO42** al reset sono JTAG: restano GPIO finché non si brucia l'eFuse che sposta il JTAG sui pin.
  Non proporre di bruciarlo.
- **IO19** = `MDM_STATUS` (STATUS del modem da JP1 pin 16, ingresso) dal 12-12-2026; **IO20** libero. La USB nativa e il JTAG via USB non sono più disponibili.
- Non sostituire il modulo con una variante a VDD_SPI 1,8 V (per esempio R16V): Q4 del LED non si
  spegnerebbe e gli I/O su quel dominio cambierebbero livello.

## Coerenza tra scheda e documenti per il firmware
- La mappa dei GPIO è in `MAPPA_PIN_ESP32S3_FIRMWARE.md` e `ESP32_CONNESSIONI.md`. Ogni modifica a una
  net collegata a U5 (anche solo un nome) **deve** aggiornare entrambi i documenti nella stessa sessione,
  con data, e aggiungere una voce in `HANDOFF_FIRMWARE.md`.
- La mappa del firmware è in `../../../../Firmware/components/gpio_maps/esp32s3_devkitc1.h`: si legge per
  confronto, **non si modifica da qui**. Se un pin cambia, scrivi nel documento quale define va cambiato.
- Usa la skill `verifica-mappa-gpio` dopo ogni modifica che tocca U5.

## Circuiti di contorno
- EN: R26 12k pull-up + C24 1 µF (RC circa 12 ms), S1 tramite R23 470 Ω, J8 pin 1.
- Disaccoppiamento 3V3: C7 100 nF, C20 10 µF, C37 22 µF vicino al pin 2.
- J8 PROG (ESP-Prog): 1 EN, 2 +3V3, 3 TXD0 (IO43), 4 GND, 5 RXD0 (IO44), 6 IO0. Sull'ESP-Prog il
  ponticello va su 3,3 V.
- Pad termico (EPAD, pin 41) a GND con vie termiche (12–13 fori: avviso DRC noto).

## Layout
- Antenna esterna: il connettore U.FL del modulo verso RF3; nessun componente alto o metallo vicino al
  connettore U.FL che ostacoli il pigtail.
- Nessuna pista sotto il modulo oltre a quelle necessarie per uscire dai pad; piano GND continuo sotto.
- Segnali SDMMC e SPI corti, con ritorno di massa continuo.
