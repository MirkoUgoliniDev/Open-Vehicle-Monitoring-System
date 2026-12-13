---
paths:
  - "*.kicad_pcb"
  - "modem_ws.kicad_sch"
  - "OVMS.pretty/OVMS_Modem_*"
---

# Interfaccia con la scheda modem (JP1)

La scheda figlia **OVMS_Modem** (`../OVMS_Modem`, SIM7600G) ha sostituito il modulo Waveshare SIM7600G-H
(U15) il 12/12/2026. Si innesta su **JP1**: due zoccoli femmina 1×14 passo 2,00 mm, file a 40,64 mm, alti 4,3 mm
(Kinghelm KH-2FH-1X14P-H4.3, LCSC C2938436, 2 pezzi). Footprint
`OVMS:OVMS_Modem_Socket_2x14_P2.00mm` (THT). Modello 3D del modem sull'impronta separata MDM3D
(`OVMS:OVMS_Modem_3D`).

## Fonte di verità
- La **piedinatura** è decisa dalla scheda modem: net dei pad di JP1 in `../OVMS_Modem/OVMS_Modem.kicad_pcb`
  e schematico del modem. La tabella in `.claude/CLAUDE.md` è un riassunto.
- La **posizione** delle due file sulla mainboard deve coincidere con quella del modem una volta
  innestato (pin 1 su pin 1, file non scambiate, nessuna rotazione di 180°), e con il contenitore.
- Il progetto `../OVMS_Modem` **non si modifica da qui**: se serve un cambio sul modem, scrivilo
  all'utente.

## Regole elettriche
- **Pin 1 = `+3V3`** dalla mainboard: alimenta solo il lato B dei TXS0104E del modem. Mai 5 V o 12 V.
- **Pin 24 = 12 V** (`MDM_PWR` dopo Q5 e FB4) verso il buck del modem. Pin 26 (`EXT_12V`) e 22 (`USB_5V`)
  non collegati sulla mainboard.
- **Pin 28 = GND** con attacco pieno al piano.
- Segnali a 3,3 V (il modem trasla a 1,8 V): pin 11 RXD del modem ← IO18 (TX dell'ESP, R39 100 Ω);
  pin 13 TXD del modem → IO17 (R38 100 Ω); pin 15 PWRKEY ← IO38 `MDM_EN` (alto = tasto premuto, transistor
  sul modem); pin 17 RESET ← IO41 (alto = reset, transistor sul modem); pin 19 DTR ← IO42; pin 20 RTS ←
  IO21; pin 18 CTS → IO39; pin 21 RI e pin 14 NETLIGHT: verifica a quale GPIO arrivano.
- Controlla per ogni segnale la **direzione** (uscita contro uscita è un errore), la **polarità** dopo i
  transistor del modem e lo **stato al reset** dell'ESP32 (un pin flottante non deve accendere, resettare
  o mettere in modo aereo il modem). Le polarità cambiano rispetto al Waveshare: aggiorna i documenti per
  il firmware.
- Pin non usati (2–10, 12, 16, 23, 25, 27): non collegati e marcati "non collegato" nello schematico.

## Regole meccaniche
- Sotto il modem: altezza libera circa 6,3 mm (4,3 + 2,0) meno i componenti sul lato inferiore del modem.
  Solo componenti bassi; nessuno sopra i pad di JP1 o sotto il pin dello strip.
- Antenne del modem con pigtail U.FL–SMA: MAIN (ANT2) → RF2, GNSS (ANT1) → RF1; AUX (ANT3) libera.
  Lunghezza dei pigtail e posizione degli U.FL del modem da verificare con il contenitore.
- Le sovrapposizioni di courtyard "note sotto il modem" erano del Waveshare: con la scheda modem vanno
  ricontrollate da zero, non ereditate.

## Obbligatorio dopo ogni modifica a JP1 o al foglio `modem_ws`
Skill `verifica-interfaccia-modem` (agente `verificatore-interfaccia-modem`) e, se cambia un GPIO, skill
`verifica-mappa-gpio`.
