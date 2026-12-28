<a id="4-consumi"></a>
# 4. Consumi

Quanta energia userà il laboratorio mentre il tetto produce? Due utenze da 12.000 kWh annui possono dare risposte molto diverse. Una lavora dal lunedì al venerdì, l'altra tiene accese celle frigorifere anche di notte. Prima di scegliere la taglia, ricostruisci la giornata dell'utenza e verifica che la simulazione riconosca le ore di chiusura.

<a id="da-dove-vengono"></a>
## Da dove vengono

Passa a **Consumi** con Ctrl+4 e premi **Base**. Tieni a portata di mano una bolletta e identifica il punto di prelievo. Riporta il **Codice POD**, scegli **Fornitura** fra Domestico, Altri usi in bassa tensione e Media tensione e inserisci la **Potenza impegnata** in kW. Se il programma segnala il codice, ricontrolla la sequenza IT, tre cifre, E e otto cifre. Il controllo riguarda il formato. Scrivere il codice non scarica le letture.

Delimita il carico. Se il tetto serve solo il laboratorio, escludi il contatore separato degli uffici. Se esiste già un generatore, i prelievi possono omettere il consumo coperto sul posto. Ricostruisci il fabbisogno sullo stesso intervallo con i dati disponibili prima di simulare la sostituzione. Se conosci solo i prelievi, dichiara quale carico stai effettivamente modellando.

<a id="scegliere-la-base-e-conservare-le-misure"></a>
### Scegliere la base e conservare le misure

Usa la curva se copre l'esercizio previsto, le bollette se conosci la stagionalità, le fasce annuali se disponi della sola ripartizione tariffaria. Con un unico totale puoi studiare più orari plausibili. Registra il periodo e distingui le letture effettive dalle stime e dai conguagli. Sommare dodici fatture che si sovrappongono conta due volte parte del carico.

Salva una revisione prima di cambiare base. Lasciando la curva misurata per un'altra modalità si rimuovono le letture dal calcolo e dai dati correnti. Tornando all'annuo si eliminano le ripartizioni più dettagliate. Per recuperarle subito usa Annulla, altrimenti riapri la revisione o importa di nuovo il file originale. I consumi sono comuni alle varianti dello stesso progetto.

<a id="dal-totale-annuo-a-una-settimana-di-lavoro"></a>
### Dal totale annuo a una settimana di lavoro

Scegli **Totale annuo**, inserisci 12.000 in **Consumo annuo** e scegli **Profilo tipico**. Con **Ufficio**, controlla in **Settimana** la differenza tra un pomeriggio feriale e la domenica. Passa a **Costante** lasciando invariato il totale e ricalcola. Il carico medio resta circa 1,37 kW, ossia 12.000 kWh divisi per 8.760 ore. Nel secondo caso la curva di durata diventa orizzontale. Se cambia anche il totale, controlla che il campo non sia rimasto automatico.

Per un'abitazione distingui la presenza diurna dall'assenza durante il lavoro. Per l'industria confronta un turno feriale, due turni con sabato mattina e ciclo continuo. Negozio, scuola e albergo hanno ciascuno un profilo proprio. La forma attribuisce pesi diversi a ore, tipi di giornata e mesi. Anche se l'annuo viene da una bolletta, l'ora di massima richiesta così ottenuta resta una stima.

Con il profilo italiano lo zero nel campo annuale richiama la stima automatica. Fino a 20 kWp il programma ipotizza un'abitazione, oltre questa taglia un'attività su un turno con consumo commisurato alla produzione, se disponibile, o stimato dalla potenza. È una convenzione interna. Su un capannone una vicinanza fra produzione e consumo annui può perciò dipendere dalla stima stessa. Controlla la spiegazione sotto i campi e la fonte prima di attribuirla all'attività del sito.

<a id="ripartire-le-bollette-senza-perdere-la-stagionalità"></a>
### Ripartire le bollette senza perdere la stagionalità

In **Annuo, per fascia** prova con F1 pari a 6.000 kWh, F2 a 4.000 e F3 a 2.000. Dopo **Calcola**, verifica 12.000 kWh e confronta le tre somme in **Mesi** passando alla tabella. Cambiando profilo, il peso delle ore all'interno di ciascuna fascia varia, mentre i tre importi energetici restano assegnati. Una fascia lasciata a zero accanto a due compilate pesa zero. Recupera la lettura mancante prima di accettare la suddivisione.

Se il laboratorio chiude in agosto, passa a **Mese per mese e per fascia (bollette)**. Al primo ingresso la griglia può presentare valori arrotondati ricavati dal carico già calcolato. Sostituiscili tutti, un mese per riga, confermando ciascuna cella. Confronta la somma delle tre celle di agosto con il consumo di presidio, poi quella delle dodici righe con l'estratto annuale. La calibrazione ora conserva ciascuna coppia mese e fascia. Il profilo determina ancora quali ore, entro la coppia, assorbono quei kWh.

<a id="preparare-il-csv-del-contatore"></a>
### Preparare il CSV del contatore

Lavora su una copia con una riga di intestazione e un solo punto di misura. Usa la data con giorno prima del mese e l'ora di inizio intervallo. Se il distributore indica l'ora finale, riconduci ogni lettura al suo inizio, compresa quella a mezzanotte. Conserva l'originale per controllare i passaggi di giorno. Il lettore riconosce tabulazione, virgola o punto e virgola. Con la virgola decimale separa i campi con uno degli altri due caratteri.

**Una riga per intervallo.** Mantieni data e ora, insieme o in due colonne, e una colonna dei valori. Per esempio, con intestazione `Data,Ora,kW`, la riga `15/01/2025,08:15,4` rappresenta 4 kW medi. Elimina progressivi, totali, energia reattiva e immissioni dalla copia. Il lettore può prendere l'ultima colonna numerica come misura e unire altri campi alla data. Un totale plausibile da solo non identifica la colonna giusta.

**Una riga per giorno.** Conserva la data seguita in ordine da 24, 48 o 96 colonne numeriche, rispettivamente ore, mezz'ore o quarti d'ora a partire da mezzanotte. Togli la colonna del totale giornaliero. Verifica che il numero di valori sia uniforme. Per giornate con ore ripetute usa preferibilmente il formato per intervallo con scarto esplicito da UTC.

<a id="importare-e-controllare-le-unità"></a>
### Importare e controllare le unità

Seleziona **Curva misurata (CSV)**. Prima di premere **Importa un CSV…**, scegli **energia per intervallo (kWh)** oppure **potenza media (kW)**. Puoi anche aprire la scelta del file con **Curva** o **Calcolo > Importa una curva di carico…**. Verifica il conteggio dei valori importati e calcola l'anno. Il conteggio indica le letture riconosciute, che possono essere più numerose delle ore risultanti.

Quattro quarti consecutivi da 4 kW medi valgono 1 kWh ciascuno, in tutto 4 kWh. Se l'ora risulta da 16 kWh, hai probabilmente letto i kW come kWh. Se il file riporta già quattro valori da 1 kWh, selezionando kW otterresti soltanto 1 kWh complessivo. Correggi l'unità e reimporta. Per le righe con orario, la durata usata per convertire la potenza deriva dall'intervallo mediano fra istanti distinti. Se cambia la frequenza di campionamento, uniforma prima i dati.

<a id="verificare-calendario-e-lacune"></a>
### Verificare calendario e lacune

Le letture della stessa ora vengono sommate. Una riga duplicata può gonfiare il carico, mentre un quarto mancante può ridurlo senza far sparire l'ora. Prima dell'importazione cerca duplicati, segni negativi, intervalli mancanti e salti di scala. Se il file non restituisce alcuna coppia valida, controlla intestazione, delimitatore, data e separatore decimale su una riga normale e su una con decimali.

Nel cambio autunnale due letture locali delle 02 possono riferirsi a istanti diversi. Con marcature ISO quali `2025-10-26T02:00:00+02:00` e `2025-10-26T02:00:00+01:00` il programma può distinguerle. Senza scarto le ore ambigue possono andare perse e quelle inesistenti in primavera slittare in avanti. Non dedurre un fermo dal solo vuoto nel calendario.

Il calcolo riporta le giornate sull'anno di riferimento cercando vicino alla data lo stesso giorno della settimana. Oltre il 20% di ore mancanti dopo l'allineamento rifiuta la curva. Entro questo limite interpola le lacune e può estendere i valori agli estremi. Questa tolleranza del lettore non garantisce la qualità dei dati. Se manca proprio la stagione di massimo carico, recupera il periodo o usa le bollette dichiarando l'approssimazione.

<a id="ricostruire-il-carico-di-un-sito-misto"></a>
### Ricostruire il carico di un sito misto

Considera un mercato coperto con celle frigorifere permanenti e pensiline fotovoltaiche sopra i posti per i furgoni. Se frigoriferi e ricarica fanno capo allo stesso punto di misura, prima di sommare le curve controlla se quella generale include già le colonnine. In un quarto d'ora da 6 kWh al generale, di cui 2 alle colonnine, il consumo del sito resta 6 kWh. L'aggiunta indebita lo porterebbe a 8 kWh proprio nelle ore in cui vuoi stimare la copertura solare.

Per simulare nuove colonnine prepara fuori dal programma una seconda serie con i soli incrementi previsti, allineala agli intervalli del contatore e importa la somma in una revisione separata. In **Settimana** cerca l'incremento nelle ore di rientro dei mezzi, poi verifica che la base notturna sia invariata se la ricarica finisce di giorno. Se aumenta anche la domenica quando i mezzi sono assenti, controlla il calendario usato per costruire la serie.

In una scuola con tetto a falde e palestra serale, le ore di apertura della palestra possono proseguire durante la chiusura delle aule. Confronta il profilo Scuola con le fasce di un mese di vacanza e di un mese di lezione. Se l'energia serale è rilevante, conserva almeno le bollette mensili e segnala che l'orario degli allenamenti resta stimato. Per decidere se la falda ovest intercetta quel carico servono letture che distinguano il tardo pomeriggio dalla sera.

<a id="i-risultati"></a>
## I risultati

In **Come è calcolato** identifica la base effettiva. Se compare ancora il profilo sintetico quando ti aspetti le letture, verifica che l'importazione sia terminata e che tu non abbia cambiato modalità. Per i comandi comuni di lettura e copia vedi [i grafici](3-producibilita.md#leggere-e-conservare-un-grafico).

<a id="consumo-allanno"></a>
### Consumo all'anno

Confronta il riquadro con il riepilogo di fornitura e **Mesi** con le singole bollette. Per una curva misurata verifica anche gli scostamenti dovuti al calendario ricostruito. In **Anno** ogni colonna è un giorno e ogni riga un'ora. Una fascia orizzontale intensa suggerisce un uso ricorrente, una colonna isolata merita il controllo delle letture di quel giorno. In **Giorno tipo** la media per ora e mese attenua proprio queste eccezioni.

Per visualizzare ogni giorno su 24 righe, la matrice **Anno** mostra la media delle due ore ripetute in autunno e interpola l'ora saltata in primavera fra quelle adiacenti. La stessa convenzione vale per la matrice annuale dell'energia usata sul posto. Per riconciliare il totale usa le serie orarie con lo scarto UTC, evitando di sommare le celle della mappa.

<a id="le-fasce"></a>
### Le fasce

Nel calendario italiano del programma **F1** comprende i feriali da lunedì a venerdì dalle 8 fino alle 19 escluse. **F2** comprende negli stessi giorni dalle 7 alle 8 e dalle 19 alle 23, il sabato dalle 7 alle 23. Le altre ore, le domeniche e i festivi ricadono in **F3**. Verifica un avvio alle 7 e uno alle 8 in un martedì ordinario. La differenza incide sul risparmio se i [prezzi](5-bilancio.md#prezzi) sono diversi.

<a id="la-forma-dei-consumi"></a>
### La forma dei consumi

Leggi **Ora di punta** come massima potenza media oraria. Un avviamento di pochi minuti può superarla. **Carico di base** è il quinto percentile, un livello raggiunto o superato per circa il 95% delle ore. Un carico medio di 2 kW e una punta di 8 kW danno un **Fattore di carico** del 25%. In **Durata** le ore sono ordinate dalla più carica alla meno carica. Una punta a sinistra seguita da un lungo tratto basso descrive poche ore gravose ma non dice quando cadono.

Torna a **Settimana** per localizzarle nella settimana media. Confronta **Tra le 8 e le 18** e **Fine settimana e festivi** con gli orari dichiarati. Le due quote possono sovrapporsi. Un sabato alle 10 appartiene a entrambe. Se l'utenza lavora solo di notte e il grafico sale a mezzogiorno, ricontrolla il profilo e il fuso prima di passare al bilancio.
