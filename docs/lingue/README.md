# Le lingue di Meridiana

I testi del programma sono in inglese nel codice; ogni altra lingua è un catalogo `po/<codice>.po`.

## Dove sta ogni cosa

- Elenco delle lingue e tutto ciò che cambia con la lingua fuori dai cataloghi: `LANGUAGES` in
  `src/meridiana/i18n.py`, una voce per lingua (nome, locale, separatori dei numeri, cartella del manuale, frasi di
  Meridio, parole che riconoscono la lingua di un testo, segni letti a parole, voci di Kokoro). Il selettore, il
  formato dei numeri, il locale di Qt, il CSV orario, la lingua dei documenti Word, il manuale e Meridio leggono da
  lì: nessun altro file tiene una tabella per lingua.
- Testi della finestra, della relazione e delle esportazioni: `po/<codice>.po`.
- Barra delle fasi: a 1366 px le sue parole stanno accanto alle icone in ogni lingua (`tests/quick/shell/test_barra_lingue.py`). Una parola troppo lunga si accorcia solo nella barra con il contesto «bar» (`pgettext("bar", ...)`, `msgctxt "bar"`), scritto nel glossario della lingua.
- Terminologia: `docs/lingue/<codice>.md`, un glossario per lingua. È l'unico punto dove si decide un termine; il
  catalogo lo segue. L'italiano e l'inglese restano in `docs/manuale/glossario.md`.
- Il manuale segue la lingua dell'interfaccia. Italiano nella radice di `docs/manuale`, inglese in `en`
  e traduzioni automatiche in `de`, `es`, `fr`, `nl`, `pl`, `pt`. I riferimenti delle sezioni sono comuni.
  Se manca una sezione l'aiuto e Meridio mostrano quella italiana. Il glossario redazionale rimane bilingue.

## Le regole italiane restano italiane

Le traduzioni non cambiano le regole che il programma applica. Il profilo normativo è quello del progetto, scelto in base al sito o indicato nelle proprietà.
Norme CEI, decreti, delibere, regole dei Vigili del fuoco e del GSE conservano la loro origine italiana in ogni lingua.

- Sigle, numeri e titoli di norme e leggi non si traducono (CEI 0-21, DPR 151/2011, DCPREV 14030/2025).
- Dove un testo nomina i Vigili del fuoco o le loro regole, la traduzione dice che sono italiani. Nei pulsanti
  stretti basta che lo dicano il titolo del gruppo e il testo della regola.
- Un istituto italiano senza equivalente (POD, GSE, ARERA, ritiro dedicato) tiene il nome italiano.

## Aggiungere una lingua

1. Una voce in `LANGUAGES` (`src/meridiana/i18n.py`), con le frasi di Meridio (`phrases`), le parole che
   riconoscono la lingua (`words`) e quelle lette al posto dei segni (`says`).
2. `po/<codice>.po` completo, con l'intestazione `Language` e `Plural-Forms` della lingua. Una regola dei plurali
   diversa da `n != 1` va aggiunta a `QM_PLURALS` in `tools/compile_po.py`.
3. `docs/lingue/<codice>.md`.
4. `python tools/compile_po.py --check` e `tests/nucleo/test_lingue.py`.

La voce naturale (Kokoro) parla solo italiano e inglese: con le altre lingue legge la voce di sistema.
