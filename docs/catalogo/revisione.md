# Revisione dei cataloghi

I file con suffisso `_curated.json` in `src/meridiana/data/catalog/data` contengono i dati di targa. Le classi di potenza di una famiglia di moduli fanno parte della stessa scheda. Le regole di abbinamento risiedono in `optimizer_rules.json` e nei controlli fisici del programma. I dati CEC-SAM seguono un confronto separato con i CSV di riferimento.

## Raccolta e priorità

1. Eseguire `python tools/catalog_refresh.py --json` a intervalli regolari e a ogni revisione del catalogo. Il comando segnala documenti da rivedere, regole prive di modelli, salti di potenza e prodotti con stato commerciale sconosciuto. L’uscita 1 chiede di esaminare le anomalie. Con `--online` controlla anche gli indirizzi delle schede. Una risposta HTTP positiva non prova che il documento sia invariato.
2. Partire dai produttori indicati in `preferred_makers.json`. Includere le varianti di rete e i suffissi nazionali. Il filtro Europa serve alla ricerca. Un marchio presente in un Paese, un sito tradotto e un codice di rete supportato sono tre riscontri diversi. Registrare separatamente il mercato esplicito, la pagina localizzata e l’eventuale disponibilità commerciale con data.
3. Per ogni nuova edizione archiviare il documento originale con produttore, famiglia, data o revisione, lingua, URL, pagine e SHA-256. Conservare il precedente. Tenere i documenti originali e i verbali fuori dal repository. In caso di discordanza lasciare in sospeso il campo senza completarlo per analogia.
4. Distinguere VA e W, valori di picco e continui, corrente del singolo ingresso e dell’inseguitore, tensione di lavoro e intervallo a piena potenza, capacità nominale e utilizzabile. Controllare separatamente accessori, cablaggio, limiti per inverter, combinazioni fra versioni, ingressi in parallelo e condizioni di garanzia.

## Preparare la revisione indipendente

Dalla radice del progetto indicare una base Git già verificata. Usare un file nuovo per ogni revisione, in una cartella privata. Nell’esempio PowerShell, `$base` è il commit iniziale, `$autore` identifica chi prepara i dati e `$proposta` è il percorso del nuovo JSON.

```powershell
python tools/catalog_review.py --base $base --author $autore --out $proposta
```

Il foglio contiene il confronto per marca e modello, i campi cambiati, le anomalie dell’audit condiviso e le impronte dei cataloghi e delle regole. Una rinomina compare come rimozione e aggiunta. Per le regole si esamina l’intero diff del file. Il foglio non copre il codice Python e le banche dati esterne.

Il revisore confronta il diff e le fonti originali. Controlla i valori ai limiti, appena sopra e appena sotto, le proposte automatiche, gli inserimenti manuali e la riapertura di progetti esistenti. Quando mancano dati, il risultato deve restare indeterminato. Un’esclusione documentata resta un errore.

Nel duplicato del foglio mantenere intatta la sezione `batch`. Indicare il revisore in `reviewer`. Per ogni voce di `decisions` inserire le prove in `evidence` con `file` relativo all’archivio, `sha256` e `page` come stringa, indicando il paragrafo per le pagine HTML. Indicare il motivo in `comment`. Solo l’esito esplicito `approved` consente di superare il controllo.

```powershell
python tools/catalog_review.py --base $base --author $autore --check $verbale --archive $archivio
```

La verifica ricalcola il confronto e le impronte e rifiuta la procedura se la revisione è incompleta, i dati sono cambiati, le fonti non coincidono o il revisore dichiarato coincide con l’autore. I nomi sono dichiarativi. Il responsabile dell’integrazione verifica l’identità del revisore e controlla che i documenti giustifichino ogni decisione. Una nuova revisione dei dati richiede un nuovo verbale.

Prima dell’integrazione eseguire le prove dei cataloghi, dei limiti del produttore, degli ottimizzatori, dell’accumulo e della finestra di ricerca. Per la banca CEC-SAM usare `tools/audit_catalog_sources.py` con la directory dei due CSV originali. La procedura non modifica i dati e non pubblica pacchetti.
