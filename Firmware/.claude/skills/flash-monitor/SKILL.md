---
name: flash-monitor
description: Flasha il firmware OVMS su un modulo ESP32 via USB o OTA e apre il monitor seriale per leggere log e crash. Usala quando l'utente vuole caricare il firmware, vedere i log o analizzare un reboot/backtrace.
---

# Flash e monitor

## Via USB (primo flash o recupero)
Nella shell con ESP-IDF 6.1.1 attivo (vedi skill `build-firmware`):
```powershell
idf.py -p COM4 -b 921600 flash monitor     # vedi Gestione dispositivi per la COM
```
- Il modulo OVMS v3 usa un bridge USB-seriale sulla porta USB del modulo; driver CP210x su Windows.
- `idf.py erase-flash` cancella anche `nvs` e `store` (**config utente persa**): chiedi conferma prima.
- Flash solo app: `idf.py -p COMx app-flash`.
- Uscita dal monitor: `Ctrl+]`.

## Via OTA (modulo già in campo)
Dalla shell OVMS (seriale, SSH, web shell):
```
ota status
ota flash http <url-del-file-ovms3.bin>
ota flash vfs /sd/ovms3.bin
ota boot ota_0|ota_1
module reset
```
Il file da distribuire è `build/ovms3.bin`.

## Leggere i log
- `log level verbose v-maxt90` (TAG del modulo) per alzare il livello di un singolo TAG.
- `log file /sd/logs/log` per salvare su SD.
- `module summary`, `boot status` mostrano motivo dell'ultimo reset e crash counter.

## Crash / backtrace
- `idf.py monitor` decodifica automaticamente il backtrace se l'ELF corrisponde.
- Manuale: `xtensa-esp32-elf-addr2line -pfiaC -e build/ovms3.elf 0x400d1234 0x400d5678 …`
- `boot status` conserva il crash dell'ultimo avvio (`ovms_boot.cpp`). Dopo crash ripetuti all'avvio il
  firmware ripiega su init "minimal" (vedi `changes.txt`).
Riporta: causa probabile, `file:riga` decodificati, task coinvolto (CAN, eventi, console…).
