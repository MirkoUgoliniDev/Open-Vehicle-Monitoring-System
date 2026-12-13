---
paths:
  - "*.kicad_pcb"
  - "expansion_can.kicad_sch"
  - "connectors.kicad_sch"
---

# Bus CAN (CAN1, CAN2, CAN3)

## Architettura
| Canale | Controllore | Transceiver | Terminazione | TVS | Presa | Schermo |
|---|---|---|---|---|---|---|
| CAN1 | TWAI interno (IO4 TX, IO5 RX, IO40 Rs) | U12 SN65HVD233 | R35 120 Ω + J4 | D8 NUP2105L | J2 RJ12 | R46 1M // C34 4,7 nF 2 kV |
| CAN2 | U13 MCP2515 (CS IO9, INT IO8), Y1 16 MHz | U10 SN65HVD233 | R36 + J5 | D9 | J9 | R47 // C35 |
| CAN3 | U14 MCP2515 (CS IO6, INT IO7), Y2 16 MHz | U11 SN65HVD233 | R37 + J6 | D10 | J11 | R49 // C38 |

SPI comune a U13 e U14: MOSI IO11, CLK IO12, MISO IO13 (SO dell'MCP2515 in tri-state con CS alto).
Rs di U10/U11 pilotato da RX0BF dell'MCP2515 con pull-up (standby finché il driver non lo porta basso);
RX1BF non collegato.

## Piedinatura delle prese RJ12 (TE 5555154-1, impronta JLCPCB)
3 = CAN_H, 4 = CAN_L, 2 e 5 = GND, 1 e 6 non collegati, schermo a GND tramite RC. **Niente 12 V sugli
RJ12.** Attenzione: l'impronta JLCPCB ha la numerazione ruotata di 180° rispetto a quella Antmicro usata
prima; la posizione fisica dei contatti va confermata sul disegno TE prima dell'ordine (punto aperto).

## Regole
- **Canali identici**: stessa disposizione relativa di disaccoppiamento, transceiver, 120 Ω, ponticello,
  TVS, RC dello schermo. Una modifica a un canale si replica sugli altri, salvo motivo scritto.
- Coppie `CANx_H` / `CANx_L` affiancate, stessa lunghezza (differenza sotto 1 mm), larghezza della classe
  CAN_BUS (0,25 mm), lontane da LX del buck e dall'ingresso 12 V.
- TVS e RC dello schermo vicino ai pin della presa; terminazione e ponticello tra transceiver e TVS.
- Disaccoppiamento 100 nF attaccato al pin VCC di ogni transceiver e di ogni MCP2515; quarzi Y1/Y2 con i
  loro condensatori vicinissimi ai pin OSC.
- Transceiver a 3,3 V (SN65HVD233): non sostituirli con parti a 5 V senza rivedere i livelli.
- Ogni modifica ai canali CAN richiede l'agente `revisore-can-bus`; se tocca IO o net di U5 anche la
  skill `verifica-mappa-gpio`.
