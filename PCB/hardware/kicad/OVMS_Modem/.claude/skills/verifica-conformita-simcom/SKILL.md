---
name: verifica-conformita-simcom
description: Controlla la scheda OVMS Modem contro il documento SIMCom SIM7600 Hardware Design V1.08 in Docs e produce l'elenco delle differenze. Usala dopo modifiche attorno al modem, quando l'utente chiede se la scheda segue il progetto di riferimento SIMCom, e prima della produzione.
---

# Verifica di conformità al progetto di riferimento SIMCom

## 1. Prepara il testo del PDF
```bash
pdftotext -layout Docs/SIM7600_Series_Hardware_Design_V1.08.pdf /tmp/sim7600_hd.txt
```
Capitoli utili: 2.2 pin, 3.1 alimentazione, 3.2 accensione e reset, 3.3 UART, 3.4 USB, 3.5 SIM,
3.11 NETLIGHT, 3.12 FLIGHTMODE, 4.2 antenne, 4.3 GNSS, 5.1–5.2 limiti, 5.5 ESD, 6.5–6.6 pasta.
Le figure dei circuiti non escono nel testo: se servono, apri le pagine del PDF.

## 2. Estrai i dati dalla scheda (sola lettura)
Con uno script su `OVMS_Modem.kicad_pcb`:
- net di ogni pad di U2 e componenti presenti su ogni net (riferimento, valore);
- distanza dei condensatori VBAT e dei diodi ESD dai pad che proteggono;
- larghezze delle piste e zone di `/VBAT`, `/USB_D+`, `/USB_D-`, delle linee SIM e RF;
- stato dei pad 85, 83, 86, 50, 16, 44, 53.

## 3. Confronta
Usa la lista in `.claude/rules/simcom-hardware-design.md`, voce per voce. Lancia l'agente
`revisore-conformita-simcom` (modello Fable). Per VBAT lancia anche `revisore-alimentazione`, per le
antenne `revisore-rf-antenne`.

## 4. Rapporto all'utente
- Tabella delle voci con esito e prova.
- Differenze divise in: **bloccanti**, **consigliate**, **facoltative**.
- Per ogni differenza la correzione proposta e il suo costo (componente in più, spazio, nuovo routing).
- Non correggere da solo: le correzioni cambiano schematico e PCB, quindi decide l'utente. Poi si
  applica con la skill `modifica-sicura-kicad`.

## 5. Aggiorna
Dopo le correzioni aggiorna la sezione "Stato rilevato" della rule `simcom-hardware-design` con data e
ora, e `LEGGIMI.md`.
