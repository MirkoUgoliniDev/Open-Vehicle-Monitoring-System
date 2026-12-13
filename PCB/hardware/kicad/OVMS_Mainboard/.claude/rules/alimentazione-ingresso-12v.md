---
paths:
  - "*.kicad_pcb"
  - "power_usb.kicad_sch"
  - "modem_ws.kicad_sch"
  - "connectors.kicad_sch"
---

# Alimentazione: ingresso 12 V, buck 3,3 V, ramo modem

## Catena d'ingresso (stato dell'11/12/2026)
`J10` Micro-Fit (pin 1 `IN_12V`, pin 2 `IN_GND`) → `RI1` PTC Littelfuse 2920L260/33 (2,6 A a 23 °C, circa
1,5 A a 85 °C) → `L2` TDK ACM7060-701-2PL (4 A, anche sul ritorno di massa) → `EXT_12V` (`D12` SMBJ33CA,
`C44` 100 nF 100 V, partitore ADC `R29` 500k / `R30` 100k / `C30`) → `D1` STPS2H100A (100 V) → `VIN_PROT` →
`Q7` AO4421 (stacco per sovratensione: `Q8` MMBT3906, `D14` BZX384-B18, `D13` BZT52C12S, `R55`–`R57`, `C43`;
apre sopra circa 18,5 V, finestra 18,1–19,2 V) → `EXT_PWR` (`C1` 330 µF 35 V, `C31`, `C45` 4,7 µF 50 V,
`D7` SMBJ18CA).

Da `EXT_PWR`:
- **Buck 3,3 V**: `FB2` → `VIN_BUCK` → `U1` AOZ1280 → `BUCK_OUT` → `FB1` → `+3V3`.
- **Ramo modem**: `Q5` AO4407A (comando `Q6` BSS138 da IO10 `MDM_PWR_EN`, `R52`–`R54`, `C40`–`C42`, salita
  circa 8 V/ms) → `MDM_PWR` → `FB4` → `C32` → JP1 pin 24. Il modem ha già 100 µF + 10 µF all'ingresso.

## Regole
- Qualunque cambio di valore o di componente in questa catena richiede l'agente `revisore-alimentazione`
  e un calcolo scritto (tensioni, correnti di picco, dissipazione, margini).
- Tensioni nominali dei componenti sul lato 12 V con margine sui transitori automotive (ISO 7637-2,
  ISO 16750-2). Componenti a monte di Q7 dimensionati per circa ±53 V (limite di D12).
- Correnti: con la scheda modem (buck AP63300 sul modem) sul 12 V passano circa 0,7 A di picco per il
  modem; il resto della scheda è sotto 0,3 A. Ricalcola se cambia il modem o il carico.
- `+3V3` alimenta anche JP1 pin 1 (lato 3,3 V dei traslatori del modem): niente altri carichi pesanti
  senza bilancio di corrente del buck.
- **Layout del buck**: anello caldo VIN–U1–D3–GND il più piccolo possibile (oggi circa 19,5 mm di
  perimetro), nodo LX compatto, pista FB lontana da L1 e dal nodo LX, presa a valle dei condensatori di
  uscita, massa di potenza con più vie.
- Piste di potenza: 1,0 mm sulla catena d'ingresso e su `EXT_PWR`, 0,8 mm sul buck, almeno 0,6 mm su `+3V3`.
- Codici LCSC e giacenze: tabella in `LEGGIMI.md` (11/12/2026). Ricontrollare prima di ogni ordine.

## Punti aperti noti (non dichiararli risolti senza prova)
- Verso degli avvolgimenti di L2 da verificare col tester sul pezzo.
- Calo di tensione sui picchi con C1 da 330 µF non ricalcolato.
- Load dump non soppresso (ISO 16750-2 prova A) non sopportato.
- Q5 da 30 V contro 29,2 V massimi di D7: margine stretto.
- Isolamento a 0,2 mm su reti che possono arrivare a 53 V.
