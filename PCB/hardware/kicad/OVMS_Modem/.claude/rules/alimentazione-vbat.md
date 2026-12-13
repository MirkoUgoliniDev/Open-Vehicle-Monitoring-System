---
paths:
  - "*.kicad_pcb"
  - "*.kicad_sch"
---

# Alimentazione: buck AP63300 e VBAT

- Catena: `/EXT_PWR` (12 V, JP1 pin 24) → FB2 → `/MVIN` → U1 AP63300WU-7 → L1 4,7 µH → `/MBUCK_OUT` →
  FB1 → `/VBAT` = **3,80 V** (R3 49,9k / R2 13,3k, Vfb 0,8 V).
- Cambiare R2 o R3 cambia VBAT: il SIM7600G accetta solo 3,4–4,2 V. Ricalcola e fallo verificare.
- `+3V3` (JP1 pin 1) viene dalla mainboard e serve solo al lato B dei traslatori U3/U4. Non usarla per
  altro e non collegarla a VBAT o a `/VDD_1V8P`.
- `/VDD_1V8P` è generata dal modem: solo riferimento per U3/U4 (lato A e OE), niente altri carichi.
- Layout del buck: C23 attaccato ai pin VIN e GND di U1; nodo `/MBUCK_LX` piccolo; pista FB lontana da
  L1; molte vie di massa; piano integro sotto.
- Condensatori di riserva C2 e C26 vicino ai pad VBAT del modem (38/39/62/63), con pista larga e corta.
- Tensioni dei condensatori sul lato 12 V: almeno 35 V (l'auto ha transitori).
- Ogni modifica a questa parte richiede l'agente `revisore-alimentazione`.

## Requisiti SIMCom (PDF in `Docs/`, capitolo 3.1)
- Mai sotto 3,4 V durante il picco da 2 A; caduta massima 300 mV; massimo assoluto 4,7 V.
- Più di 300 µF su VBAT (oggi C2 470 µF + C26 100 µF): non ridurli.
- Rame VBAT largo più di 2 mm fino ai pad del modulo.
- TVS da 4,5–5 V su VBAT vicino al modulo (oggi manca: proponilo se si rimette mano allo schematico).
- Lista completa nella rule `simcom-hardware-design`.
