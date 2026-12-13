---
paths:
  - "OVMS_case.py"
  - "STL/**"
---

# Stampabilità FDM (ugello 0,4 mm, layer 0,2 mm)

- **Materiale di progetto: ASA** (auto al sole oltre 80 °C). PLA escluso; PETG solo se l'utente lo accetta.
- **Orientamento**: fondo stampato dritto, con il fondo sul piatto. Coperchio esportato **già capovolto**, con il cielo sul
  piatto (`lid_print` in `__main__`). Pulsanti con la flangia sul piatto. Se cambi orientamento, cambia anche
  l'export e `LEGGIMI.md`.
- **Nessun supporto**: sbalzi ≤ 45° o ponti corti (≤ 15 mm). Fori orizzontali piccoli tondi accettati fino a Ø 7;
  oltre, a goccia o tagliati sul piano di divisione.
- **Pareti minime**: 1,2 mm (3 linee). Pareti portanti, come pareti esterne, colonne e torrette, almeno 2 mm.
- **Tolleranze**: i fori verticali stampati chiudono di 0,1-0,15 mm, quindi si maggiorano di +0,2 mm (es. guida di luce
  3,0 in foro 3,2). Accoppiamenti scorrevoli tra parti stampate: gioco 0,15-0,25 mm per lato. Gonna/battuta: 0,15 mm.
- **Inserti a caldo**: foro dritto senza smusso interno, profondità = lunghezza inserto + 1 mm di sfogo, almeno
  1,5 mm di parete intorno.
- **Incisioni**: profondità 0,5-0,6 mm, testo ≥ 2,4 mm di altezza, tratti ≥ 0,4 mm. Sul lato a contatto col
  piatto l'incisione si stampa come "elephant foot": tieni i caratteri semplici e in grassetto.
- **Aerazione**: feritoie ≥ 2 mm di larghezza, con estremità raccordate. Non aprirle sul lato connettori o sul lato
  microSD.
