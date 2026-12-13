---
name: verifica-mappa-gpio
description: Verifica che le net dei pin dell'ESP32-S3 (U5) nel PCB e nello schematico coincidano con ESP32_CONNESSIONI.md, MAPPA_PIN_ESP32S3_FIRMWARE.md e con la mappa GPIO del firmware, e aggiorna i documenti della scheda. Usala dopo ogni modifica che tocca una net collegata a U5.
---

# Verifica della mappa GPIO

## 1. Estrai le net di U5
Dal PCB (net di ogni pad di U5, pad 1–41) e dalla netlist esportata dallo schematico
(`kicad-cli sch export netlist -o _tmp_claude/net_<motivo>.net OVMS_Mainboard.kicad_sch`). Le due fonti
devono coincidere pin per pin. Usa la tabella pin modulo ↔ GPIO di `ESP32_CONNESSIONI.md` (per esempio pin
18 = IO10, pin 31 = IO38).

## 2. Confronta
- con la tabella di `ESP32_CONNESSIONI.md` (sezione 1 e 2);
- con `MAPPA_PIN_ESP32S3_FIRMWARE.md` (GPIO, funzione, direzione, livello attivo, stato al reset);
- in sola lettura con `../../../../Firmware/components/gpio_maps/esp32s3_devkitc1.h` (define).

Controlla anche le regole della rule `esp32s3`: IO35–37 e IO26–32 non usati, strapping non forzati, stato
al reset sicuro per modem, CAN e LED.

## 3. Aggiorna i documenti della scheda (non il firmware)
- Correggi le righe cambiate in `ESP32_CONNESSIONI.md` e `MAPPA_PIN_ESP32S3_FIRMWARE.md`, con la data.
- Aggiungi in `HANDOFF_FIRMWARE.md` una voce datata: pin cambiato, vecchia e nuova funzione, define da
  cambiare nel firmware, sequenze (accensione, spegnimento, reset) se cambiano.
- Il firmware non si modifica da qui. Se l'utente lo chiede, rimandalo al progetto `Firmware`.

## 4. Revisione
Per cambi non banali lancia l'agente `revisore-esp32s3` (modello Opus).

## 5. Rapporto all'utente
Tabella delle differenze trovate (pin, scheda, documento, firmware), cosa hai aggiornato, quali define del
firmware vanno cambiati.
