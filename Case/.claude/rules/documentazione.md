---
paths:
  - "LEGGIMI.md"
  - "OVMS_case.py"
---

# Documentazione

- Lingua: **italiano**, frasi semplici. Numeri con la virgola decimale nel testo (3,2 mm), con il punto nel codice.
- `LEGGIMI.md` va aggiornato a **ogni** modifica che cambia geometria, minuteria, stampa o montaggio:
  ingombro, aperture, fissaggio, guida di luce, tabella minuteria, passi di montaggio, esito dei controlli.
- Scrivi i risultati veri dei controlli (`collisioni: N`, margine sotto il cielo, presa della vite) e cosa non è
  stato verificato (es. LED sostituito da un blocchetto).
- La revisione del PCB usata va scritta in testa a `LEGGIMI.md` e nella docstring di `OVMS_case.py`.
- Le anteprime citate nel testo devono esistere in `anteprime/` con lo stesso nome.
- Aggiorna `CLAUDE.md` (tabella "Dati del PCB oggi") quando cambiano posizioni o quote del PCB.
- **Nessun commit o push** senza conferma dell'utente.
