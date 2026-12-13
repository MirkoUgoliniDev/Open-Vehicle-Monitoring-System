---
name: decode-can-data
description: Analizza log CAN o risposte di poll OBD-II/UDS per ricavare segnali (byte, endianness, scala) e scrive il parsing per IncomingFrameCanN o IncomingPollReply di un modulo OVMS. Usala con catture crtd/gvret/candump o dump di risposte 0x22.
---

# Decodificare dati CAN / UDS

## 1. Ottieni i dati (comandi sulla shell del modulo)
```
vehicle module NONE                         # ascolto passivo, nessun poll
can can1 start listen 500000                # bus in sola ricezione
can log start vfs crtd /sd/cap.crtd         # cattura su SD
can log stop
obdii can1 request device 7e3 7eb 22e002    # singola lettura UDS DID 0xE002
re start / re discover …                    # strumenti RE (componente retools)
```
Chiedi all'utente cosa faceva l'auto durante la cattura (chiusura porte, ricarica, SOC dal cruscotto).

## 2. Analisi
- Formato crtd: `<sec.ms> <bus>R11|R29 <id> <b0> … <b7>`. Raggruppa per ID con uno script Python
  e cerca byte che cambiano in corrispondenza degli eventi annotati.
- UDS: risposta positiva `62 <DID hi> <DID lo> <dati>`; negativa `7F 22 <NRC>` (0x31 out of range,
  0x22 conditions not correct, 0x78 response pending). Nel firmware `IncomingPollReply` riceve solo
  `<dati>`, a blocchi per multi-frame (`job.mlframe`, `job.mlremain`; accumula finché `mlremain==0`,
  vedi `vehicle_vweup/src/poll_reply_helper.*`).
- Prova big/little endian, signed/unsigned, scale 0.1/0.01/0.5, offset -40 per temperature.
- Scarta valori sentinella (0xFF, 0xFFFF, valori costanti ad auto spenta).

## 3. Codice
```cpp
case 0xE002:  // SOC [%], 1 byte
  if (length >= 1)
    {
    float soc = data[0];
    if (soc > 0 && soc <= 100) StdMetrics.ms_v_bat_soc->SetValue(soc);
    }
  break;
```
Usa helper di estrazione espliciti (es. `u16be`) e logga a `ESP_LOGD` i raw per il debug.

## 4. Output
Tabella: ID/DID, byte, formula, unità, metrica OVMS, confidenza, catture mancanti per confermare.
Non proporre mai trasmissioni attive (scrittura DID, routine, reset ECU) senza avvertire dei rischi.
