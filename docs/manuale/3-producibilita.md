# 3. Producibilità

Meridiana calcola l'anno tipo ora per ora, dal sole sui moduli al contatore, con il meteo del sito. A sinistra ciò che decidi (meteo, campi, inverter, stringhe, perdite), a destra i risultati: i riquadri con le cifre, i grafici e «Come è calcolato». Calcola (F5) rifà il conto; il pannello di destra mostra le cifre della variante in mano.

## Collegamento dei moduli

I moduli posati ma fuori stringa non contribuiscono alla producibilita dell'impianto. Contano soltanto quelli
collegati mediante una stringa a un ingresso di un inverter presente. Senza collegamenti, l'energia calcolata
è zero. Collegare o scollegare moduli rende i risultati precedenti da ricalcolare: premi F5 dopo la modifica.
La potenza e il numero dei moduli posati rimangono informazioni geometriche del progetto; non sono una promessa
di produzione. La stima PVGIS di confronto segue i moduli collegati.

## Il meteo del sito

Il badge **Fonte** sopra i risultati indica l'anno meteo usato per calcolarli. Passa il puntatore sul badge per leggere il dettaglio, compresi periodo e, per i file EPW, stazione e distanza dal sito. Se cambi meteo, le cifre in attesa di ricalcolo conservano la fonte precedente. Lo stesso badge compare nel Bilancio economico, nei Consumi stimati a partire dalla produzione, nelle condizioni di Impianto ricavate dall'anno e nella legenda della mappa del sole.

### PVGIS

In Producibilità scegli **Da PVGIS** per aggiornare i dati. Meridiana prova prima la versione stabile 5.3 e, se necessario, la 6 beta per anno tipo e orizzonte. Se il servizio è in manutenzione o la connessione manca, puoi usare i dati validi già disponibili per il sito. Apri **Dettagli** nella barra di stato per distinguere il problema e usa **Riprova** quando il servizio torna disponibile.

Con **Da EPW…** scegli un file locale con 8.760 valori orari per ciascuna grandezza, da gennaio a dicembre. L’importazione non richiede un consenso di rete e si può annullare. Controlla la stazione, la distanza dal sito e il periodo nella barra di Producibilità e nella relazione. Se il file non dichiara gli anni di origine, Meridiana lo indica. Un anno tipo può combinare mesi di anni diversi.

Per usare un anno di riserva, attiva **OneBuilding** in **Nuovo progetto** o nelle **Proprietà del sito**. L'opzione è inizialmente disattivata per tutti i progetti. Per un progetto riservato occorre anche il consenso a PVGIS. Se disattivi il meteo nelle impostazioni di riservatezza, entrambi i servizi restano spenti.

Se PVGIS non fornisce l'anno tipo e il sito non ha già dati utilizzabili, Meridiana cerca sul PC la stazione più vicina nel catalogo europeo OneBuilding (climate.onebuilding.org). Al servizio chiede l'archivio della stazione, che rivela la zona. Le coordinate precise del sito servono solo per la ricerca locale in questo catalogo. Il limite di 30 km è un criterio di selezione del programma. Controlla che la stazione rappresenti il sito, soprattutto in presenza di dislivelli, coste o rilievi. Se preferisci un'altra fonte puoi sempre scegliere un EPW locale.

Quando è in uso l'EPW di riserva e i consensi sono attivi, Meridiana ricontrolla PVGIS alla riapertura e ogni 30 minuti. Con **Mantieni EPW** i risultati restano invariati. Con **Usa PVGIS** si passa all'anno disponibile e si ricalcola. Con **Annulla** si ripristinano i dati di prima. Puoi richiamare la scelta con **Da PVGIS**. Un EPW importato manualmente non avvia il controllo periodico.

Il file di progetto conserva l’anno importato per il sito scelto. L’orizzonte è un dato separato. Per i fusi con frazioni d’ora il bilancio divide l’energia tra le ore dei consumi in base alla durata di sovrapposizione, assumendo costante la potenza media di ogni intervallo.

PVGIS è il servizio del Centro comune di ricerca (JRC) della Commissione europea. Dà l'anno meteo tipo del sito (ora per ora: irraggiamento, temperatura, vento) e l'orizzonte lontano, con le montagne e le colline che nascondono il sole basso. Si scaricano una volta e restano nella cache: senza rete Meridiana calcola con ciò che ha già. Al salvataggio entrano anche nel file del progetto, che così si apre e si calcola su un altro PC senza scaricarli di nuovo. Se cambi il sito, il meteo del posto precedente non viene usato. La rete verso PVGIS si spegne in File > Impostazioni > Riservatezza.

Il riquadro «PVGIS, secondo parere» mostra la stima di PVGIS (servizio PVcalc) per lo stesso impianto: tecnologia crystSi2025, media degli anni 2005-2023 (banca dati SARAH3), come scrive il riquadro stesso. Non è lo stesso conto di Meridiana (un anno tipo contro una media di anni, perdite diverse): uno scarto di qualche punto percentuale è normale, uno grande va guardato.

## I risultati

### Energia all'anno

L'energia che l'impianto dà al contatore nell'anno tipo del sito, dopo tutta la catena delle perdite: ombre, riflessione, sporco, temperatura, cavi, inverter. È la cifra della relazione. «Come è calcolato» mostra ogni passo, dal sole al contatore, con la sua fonte.

### Producibilità specifica

L'energia di un anno divisa per la potenza dei moduli (kWh/kWp): confronta impianti di taglia diversa. In Italia sta spesso tra 1.000 e 1.500 kWh/kWp, da nord a sud (ordine di grandezza da confermare, non un valore di norma). Molto sotto, guarda le ombre, l'orientamento e l'inclinazione.

### Indice di prestazione

Il performance ratio (PR): l'energia al contatore divisa per quella che i moduli darebbero alla potenza nominale con l'irraggiamento sul loro piano. Misura le perdite, non il sole del sito. Tra 75 e 85 % è normale per un impianto con poche ombre (ordine di grandezza da confermare); più in basso, guarda le perdite.

### Potenza

La somma delle potenze di targa dei moduli in condizioni standard (STC), in kWp; sotto, la potenza CA degli inverter e il rapporto CC/CA. Per le regole di connessione la potenza nominale dell'impianto è la minore delle due (CEI 0-21:2026-07, 3.61, p. 16, citata in `rules.py`).

## Perdite

Ogni voce è un passo della catena dal sole al contatore. Il grafico «Dal sole al contatore: ogni passo» le mostra in ordine; «Come è calcolato» dà la formula e la fonte di ognuna. I predefiniti (`energy/simulate.py`, `Losses`) sono segnati come tali:

- modello di trasposizione Perez 1990; riflettanza del suolo (albedo) 0,20;
- ombre dell'orizzonte lontano e degli ostacoli della scena, accese;
- riflessione sul vetro, modello ASHRAE con b0 = 0,05;
- sporco 2 %; qualità dei moduli 0 %; mismatch 1 %;
- degradazione indotta dalla luce (LID) dalla scheda del modulo, altrimenti 1 %;
- cavi CC 1,5 % in STC; cavi CA 1 % alla potenza CA nominale; indisponibilità 0 %;
- temperatura delle celle con il modello termico di PVsyst; l'effetto elettrico delle ombre sulle stringhe applicato per intero.

Quello che il modello non calcola o stima soltanto (moduli bifacciali, correzione spettrale, neve, trasformatore MT, taglio per ingresso MPPT) è elencato in fondo a «Come è calcolato» e nella relazione.

## Come è calcolato

La scheda «Come è calcolato» di ogni pagina dei risultati mostra i passi del calcolo: la formula, la spiegazione, i valori entrati con la loro fonte (tua, predefinita, dato, norma, modello, calcolata), il risultato e il riferimento. Il collegamento «Come è calcolato ›» del riquadro d'aiuto apre la scheda al passo giusto.
