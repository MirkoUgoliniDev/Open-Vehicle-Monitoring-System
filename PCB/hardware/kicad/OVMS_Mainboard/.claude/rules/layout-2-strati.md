---
paths:
  - "*.kicad_pcb"
  - "*.kicad_pro"
---

# Layout su 2 strati

## Regole fisse
- **Tutti i componenti sul TOP** (`F.Cu`). Sotto escono solo i piedini dei THT (JP1, RJ12, SMA, J8, piolo
  di J10). Controllo: nessuna impronta con `(layer "B.Cu")`.
- **B.Cu è il piano di massa**: usalo per le piste solo con salti corti, perpendicolari se possibile, mai
  sotto il buck, sotto l'anello d'ingresso o in modo da tagliare il ritorno di segnali veloci (SPI, SDMMC,
  UART). Dopo il tracciamento automatico le piste su B.Cu erano 0,40 m: non peggiorare senza motivo.
- **F.Cu** ha un riempimento GND. Dopo ogni modifica al rame: riempi di nuovo le zone e controlla che non
  siano nate isole o strozzature nella massa.
- **Contorno, fori H1–H4, posizione dei connettori sul bordo destro** fermi salvo richiesta. Ordine dei
  connettori sul bordo destro, dall'alto: J10 (12 V), J11 (CAN3), J9 (CAN2), J2 (CAN1), RF3, RF1, RF2.
  Fronti a filo del bordo (X 195,05).
- **JP1**: posizione delle due file legata al JP1 della scheda modem e al contenitore. Non spostarla senza
  una verifica completa (skill `verifica-interfaccia-modem` e `verifica-contenitore`).
- Non allentare le regole in `.kicad_pro` per far passare il DRC.

## Classi di net
Lo stato reale è in `OVMS_Mainboard.kicad_pro` (`net_settings` e `netclass_patterns`): leggilo, non
fidarti dei documenti. Il 12/12/2026 il file contiene **solo la classe Default** (0,2 mm, isolamento
0,2 mm), mentre i documenti descrivono anche POWER_12V (1,0 mm, isolamento 0,25 mm, via 0,8/0,4), BUCK
(0,8 mm) e CAN_BUS (0,25 mm). Le piste di potenza sono già tracciate con quelle larghezze. Se ripristini le
classi, fallo con `netclass_patterns`, rilancia il DRC e annotalo.

Valori minimi: pista 0,15 mm, isolamento 0,15 mm, via 0,6/0,3 mm, rame–bordo 0,5 mm. Reti che possono
arrivare a circa 53 V (`EXT_12V`, `L2_12V`, `IN_12V`, lato D12/D1): isolamento **almeno 0,25 mm** nelle
modifiche nuove (oggi ci sono tratti a 0,2 mm, punto aperto).

## Criteri di qualità (da `LEGGIMI.md`, sempre)
- Blocchi funzionali ordinati: alimentazione in alto, MCU in basso, CAN a destra verso le prese, storage a
  sinistra, modem al centro su JP1. Componenti allineati su righe e colonne, griglia 0,25 mm.
- Canali uguali con disposizione identica (CAN1/2/3: transceiver → 120 Ω → ponticello → TVS → RJ12, RC
  dello schermo nella stessa posizione relativa).
- Margine tra courtyard di circa 0,8 mm dove possibile; niente zone vuote grandi.
- Disaccoppiamenti attaccati ai pin che servono; protezioni vicino al connettore che proteggono; pulsanti
  vicino al bordo; ESP32-S3 lontano dai connettori RF.
- **Sotto la scheda modem** (tra le file di JP1): solo componenti bassi. Lo spazio libero è di circa 6,3 mm
  (zoccolo 4,3 mm + plastica dello strip maschio 2,0 mm) meno lo spessore dei componenti sul lato
  inferiore del modem: verificalo con la skill `verifica-contenitore` prima di metterci qualcosa di alto.
  Nessun componente sopra i pad di JP1.

## Cucitura di massa
- Vie GND 0,6/0,3 mm su griglia di circa 4 mm, mai sotto i componenti né dentro i courtyard.
- Attacco pieno (solid) sui pad GND di potenza (ingresso, buck, bulk, TVS, connettori).
- Vie di massa ai lati delle piste lunghe che passano su B.Cu.
- Dopo il riempimento: nessuna isola GND non collegata.
