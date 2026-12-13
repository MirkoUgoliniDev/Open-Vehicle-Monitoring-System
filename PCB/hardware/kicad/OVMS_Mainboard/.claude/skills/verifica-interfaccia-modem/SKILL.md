---
name: verifica-interfaccia-modem
description: Confronta pin per pin il connettore JP1 della OVMS Mainboard con il JP1 della scheda OVMS_Modem (net, funzione, direzione, polarità, alimentazioni) e controlla l'allineamento meccanico e l'altezza libera sotto il modem. Usala dopo ogni modifica a JP1, al foglio modem_ws o al piazzamento sotto il modem, e quando cambia la scheda modem.
---

# Verifica dell'interfaccia con la scheda modem

## 1. Estrai i dati (sola lettura, script in `_tmp_claude/`)
Da `OVMS_Mainboard.kicad_pcb` e da `../OVMS_Modem/OVMS_Modem.kicad_pcb`:
- impronta JP1: posizione, rotazione, lato, coordinate di ogni pad e sua net;
- sulla mainboard, per ogni net di JP1: componenti collegati (GPIO di U5, resistenze serie, Q5/FB4,
  `+3V3`, GND);
- sul modem, per ogni net di JP1: componente che la usa (TXS0104E U3/U4 lato A o B, transistor Q2/Q3,
  buck U1, diodo D7…);
- contorno del modem e componenti/pin sul suo lato inferiore; impronte della mainboard che cadono sotto
  la sagoma del modem, con altezza del modello 3D;
- posizione degli U.FL del modem e degli SMA RF1/RF2 della mainboard.

Esempio per le net dei pad di un'impronta:
```python
import re
def pad_nets(path, ref):
    s = open(path, encoding='utf8').read()
    i = s.find(f'(property "Reference" "{ref}"'); st = s.rfind('(footprint ', 0, i)
    end = s.find('\n\t(footprint ', st + 10); blk = s[st:end if end > 0 else len(s)]
    return {m.group(1): m.group(2) for m in
            re.finditer(r'\(pad "(\d+)".*?\(net (?:\d+ )?"([^"]*)"', blk, re.S)}
```

## 2. Lancia l'agente `verificatore-interfaccia-modem` (modello Opus)
Dagli i percorsi dei due PCB, dei due schematici e il file dei dati estratti. **Non** dargli la
conclusione che ti aspetti.

## 3. Controlla anche il firmware (sola lettura)
Le polarità della scheda modem (PWRKEY e RESET attivi alti tramite i transistor del modem, FLIGHTMODE
aperto) devono essere scritte in `MAPPA_PIN_ESP32S3_FIRMWARE.md` e `ESP32_CONNESSIONI.md`. Se cambiano
rispetto al Waveshare, aggiungi la voce in `HANDOFF_FIRMWARE.md` (skill `verifica-mappa-gpio`).

## 4. Rapporto all'utente
Tabella pin per pin con esito, problemi divisi per scheda (mainboard o modem), quote meccaniche
(allineamento delle file, altezza libera minima trovata, distanza degli U.FL dagli SMA). Le correzioni sul
modem non si fanno da qui: vanno proposte all'utente.
