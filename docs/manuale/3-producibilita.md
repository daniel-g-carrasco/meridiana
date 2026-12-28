<a id="3-producibilità"></a>
# 3. Producibilità

Una falda libera, una copertura piana con file inclinate e una pensilina a ridosso di un edificio possono avere la stessa potenza di targa. Cambiano le ore in cui ricevono luce, la temperatura delle celle e il modo in cui l'ombra attraversa le stringhe. Per spiegare la differenza di produzione, conserva una variante di riferimento e modifica una sola condizione per volta.

Apri **Producibilità** con Ctrl+3. Nelle proprietà leggi i campi per orientamento, il raffreddamento, gli inverter e le perdite. Verifica il meteo, poi premi **Calcola** o F5. Segui l'avanzamento nella barra di stato. Alla conclusione controlla il riepilogo dell'impianto calcolato e **Fonte**. Se una modifica rende superati i risultati, i valori ancora visibili descrivono il calcolo precedente. In caso di errore leggi il dettaglio e risolvi la causa prima di trascriverli.

<a id="collegamento-dei-moduli"></a>
## Collegamento dei moduli

Parti dal conteggio in **Campi**. Per ciascun orientamento confronta numero di moduli, kWp, inclinazione e azimut con la posa. Una copertura a due falde può dare due contributi distinti. Una posa est-ovest su una sola copertura può fare altrettanto. Se ti aspettavi due direzioni e ne leggi una sola, rivedi la posa e l'orientamento in **Impianto** prima di modificare i coefficienti di perdita.

Confronta quindi i moduli collegati con quelli posati. Producono soltanto quelli inclusi in una stringa collegata a un ingresso di un inverter presente. Senza moduli posati manca il campo da calcolare. Con moduli posati ma nessun collegamento la produzione è zero. Anche il confronto PVGIS considera i collegamenti. Un modulo fuori stringa resta in pianta, contribuisce alla potenza posata e può fare ombra.

Se aggiungi una fila oltre un lucernario, usa **Vai all'Impianto** e individua i moduli rimasti liberi. Controlla inverter e ingresso, completa le stringhe se la configurazione lo permette oppure ridisegna il collegamento interessato. Riesamina le **Verifiche** e premi F5. Se la potenza rimane uguale ma aumentano i moduli collegati e i kWh, hai recuperato una parte della posa già conteggiata. Annota gli eventuali moduli lasciati intenzionalmente scollegati.

<a id="il-meteo-del-sito"></a>
## Il meteo del sito

Posiziona il puntatore su **Fonte** sopra i risultati. Leggi origine e periodo e, per un EPW, stazione e distanza. Distingui il dato selezionato per il prossimo calcolo dalla fonte associata alle cifre presenti. Controlla quest'ultima anche in **Bilancio ed economia**, in **Consumi** quando la stima dipende dalla produzione, nelle condizioni di **Impianto** ricavate dall'anno e nella legenda della mappa. Una fonte sintetica va dichiarata come tale.

Un anno tipo combina ore di irraggiamento, temperatura e vento e può riunire mesi di anni diversi. Usalo per confrontare soluzioni con la stessa base climatica. Per spiegare la lettura del contatore di un mese storico servirebbero anche il meteo di quel mese e le condizioni reali di esercizio. Non interpretare lo scarto come un guasto a partire dal solo anno tipo.

<a id="pvgis"></a>
### PVGIS

Controlla prima il punto sulla carta e la quota disponibile. Con i consensi attivi Meridiana può già avere richiesto i dati. Per aggiornarli scegli **Da PVGIS**. Il servizio del Centro comune di ricerca della Commissione europea fornisce l'anno tipo e, separatamente, il profilo dell'orizzonte lontano. Per questi due dati il programma tenta la versione 5.3 e, se necessario, la 6 beta.

Se l'anno arriva ma manca l'orizzonte, il meteo può ancora essere utilizzabile. In una valle controlla espressamente la provenienza dell'orizzonte prima di valutare le prime ore del mattino. Una spunta abilita l'uso del profilo disponibile, senza ricostruire da sola il crinale. Apri **Dettagli** nella barra di stato per distinguere manutenzione, connessione e dato mancante. Usa **Riprova** quando il servizio torna disponibile.

Un anno valido per il sito rimane disponibile in caso di mancato aggiornamento. I dati acquisiti restano nella cache e al salvataggio entrano nel progetto, così puoi ricalcolare anche senza rete su un altro computer. Se sposti il sito verifica la nuova acquisizione. Il programma non riutilizza il meteo della posizione precedente per il nuovo punto. In **File > Impostazioni > Riservatezza** puoi disattivare la rete per il meteo.

<a id="scegliere-una-stazione-e-importare-un-epw"></a>
### Scegliere una stazione e importare un EPW

Per una copertura industriale in costa confronta esposizione al vento, quota e distanza dal mare della stazione con quelle del sito. Una stazione vicina oltre un rilievo può rappresentarlo peggio di una più lontana sulla stessa costa. Conserva la motivazione e una revisione con il meteo precedente. Il meteo riguarda il sito comune, quindi una nuova variante da sola non separa le due serie.

Scegli **Da EPW…** e indica il file locale. L'importazione è annullabile e funziona senza consenso di rete. Occorre un periodo orario completo da gennaio a dicembre, con 8.760 righe di dati in ordine di calendario. In caso di rifiuto controlla intestazione, frequenza, valori mancanti e giorni aggiuntivi. Procurati un file coerente senza tappare le lacune con zeri. Verifica stazione, distanza e periodo dopo F5 e poi nella relazione. Se gli anni di origine mancano, mantieni questa indicazione nella consegna.

L'orizzonte rimane separato dall'EPW. Nei fusi con frazioni d'ora, un intervallo di produzione può incontrare due ore di consumo. Se 2 kWh si distribuiscono per metà in ciascuna, il bilancio attribuisce 1 kWh a ogni ora assumendo potenza media costante nell'intervallo. Quando controlli il registro confronta intervalli con lo stesso riferimento temporale.

<a id="gestire-la-riserva-onebuilding"></a>
### Gestire la riserva OneBuilding

In **Nuovo progetto** o nelle **Proprietà** del sito attiva **OneBuilding** per consentire il ricorso a un EPW di riserva. L'opzione parte disattivata. Un progetto riservato richiede anche il consenso a PVGIS. Se il meteo in rete è disabilitato nelle impostazioni di riservatezza restano spenti entrambi i servizi.

Quando PVGIS non fornisce l'anno e il sito non dispone di dati utilizzabili, il programma cerca la stazione più vicina nel catalogo europeo locale entro 30 km. Questo raggio è un criterio del programma. La ricerca usa le coordinate precise sul computer. La richiesta dell'archivio a climate.onebuilding.org rivela la zona della stazione. Se manca una stazione adatta, ricorri a un EPW locale verificato.

Con la riserva in uso e i consensi attivi, il programma ricontrolla PVGIS alla riapertura e ogni 30 minuti. Con **Mantieni EPW** conservi le cifre, con **Usa PVGIS** cambi anno e avvii il ricalcolo. **Annulla** ripristina i dati precedenti. Puoi riaprire la scelta con **Da PVGIS**. Un EPW importato manualmente non attiva la verifica periodica.

<a id="interpretare-il-secondo-parere"></a>
### Interpretare il secondo parere

Quando disponibile, **PVGIS, secondo parere** affianca alla simulazione il risultato PVcalc. Leggi il periodo indicato nel riquadro, la tecnologia crystSi2025 e la media 2005-2023 della banca dati SARAH3. Il confronto usa un modello proprio e perdite aggregate. La media pluriennale può divergere dall'anno tipo anche con geometria identica. Una mancata risposta del servizio di confronto non azzera la simulazione locale.

Se Meridiana dà 10.500 kWh contro 10.000 kWh, lo scarto rispetto a PVGIS vale +5%. In **Mesi** cerca dove si concentra. Una differenza invernale su un capannone dietro un edificio alto suggerisce di controllare l'ombra a sole basso. Una differenza uniforme invita a verificare prima potenza collegata e ipotesi di perdita. Sono indizi da verificare modificando un solo dato nella copia di confronto.

<a id="ombre-e-mappa-di-irraggiamento"></a>
## Ombre e mappa di irraggiamento

Usa la vista 3D per identificare chi proietta l'ombra, la mappa per localizzarne l'effetto sul piano interessato e il calcolo annuo per misurare la conseguenza elettrica. Su una terrazza con vano scale, controlla prima che il volume sporga davvero oltre la quota di copertura. Un'esclusione senza altezza può tenere liberi i moduli senza rappresentare il volume che intercetta il sole.

<a id="seguire-una-giornata-e-leggere-i-piani"></a>
### Seguire una giornata e leggere i piani

Nella barra del sole della vista 3D apri il calendario dalla data, scegli il giorno e porta il cursore dell'ora all'inizio del turno. Leggi l'ora locale del sito. Avvia la riproduzione, fermala quando l'ombra raggiunge la prima fila e confronta mattino e pomeriggio. Ripeti in inverno e in estate con la stessa vista. Se il sole è sotto l'orizzonte cambia ora. Prima di correggere un'ombra sul lato inatteso controlla nord, posizione del sito e orientamento del modello importato.

In pianta o in 3D richiama **Visualizza > Mappa di irraggiamento** con I. Attendi prima l'anteprima e poi il dettaglio. Se la legenda indica **da aggiornare**, attendi l'elaborazione o verifica il meteo prima di leggere i valori. In **Colore** scegli **Coperture** per studiare la superficie disponibile prima della posa oppure **Moduli** per valutare la disposizione effettiva. Se non hai ancora posato moduli, torna alle coperture.

In **Automatico** con moduli inclinati rispetto al tetto, per l'irraggiamento annuo la mappa privilegia il piano dei moduli. Per confrontare una posa complanare e una zavorrata, leggi in legenda piano, unità e fonte e porta il puntatore sugli stessi punti. Due colori simili su scale diverse possono corrispondere a valori diversi.

Su un modello IFC con una falda irregolare puoi aver disposto parte dei moduli su un piano di posa ausiliario. Controlla in sezione la quota al centro e l'inclinazione rispetto alla copertura importata. Se la mappa dei moduli mostra una fascia in ombra che non riconosci sulla copertura, verifica quale piano interseca l'ombra e a che altezza. Correggi il riferimento geometrico in una revisione e confronta gli stessi moduli, mantenendo meteo e collegamenti.

<a id="scegliere-la-grandezza-da-confrontare"></a>
### Scegliere la grandezza da confrontare

In **Mostra** scegli **Perdita %** per isolare il peso degli ostacoli rispetto allo stesso punto senza il loro effetto. Se una zona riceverebbe 1.000 kWh/m² e ne riceve 900, la perdita è del 10%. Non applicare quel 10% alla produzione dell'intera stringa. Passa a **kWh/m²** per confrontare la risorsa annua sul piano. Una falda poco ombreggiata può comunque ricevere meno energia di un'altra orientata meglio.

Con **Ore di sole** scegli il 21 dicembre, il 21 giugno o il riferimento equinoziale del 20 marzo. Confronta il bordo accanto al parapetto con il centro della falda. La durata di accesso al sole descrive l'ostruzione geometrica del giorno selezionato. Due ore di sole basso non equivalgono energeticamente a due ore intorno al mezzogiorno. Per la scelta finale torna all'irraggiamento annuo e ricalcola la variante.

<a id="separare-orizzonte-ostacoli-e-file"></a>
### Separare orizzonte, ostacoli e file

In **Perdite** annota lo stato di **Ombre dell'orizzonte lontano** e **Ombre degli ostacoli della scena**. In una variante diagnostica disattiva solo le seconde, ricalcola e annota la differenza in kWh. Ripristinale prima di ripetere sull'orizzonte. La prima prova riguarda per esempio parapetti, volumi emergenti e fabbricati vicini, la seconda il profilo del terreno lontano. Le ombre reciproche delle file possono rimanere anche senza ostacoli della scena.

Per file inclinate a terra confronta due passi mantenendo inclinazione e modello. Controlla se aumentando il passo hai perso una fila intera. Su una copertura est-ovest osserva entrambe le direzioni nelle ore opposte. Su una pensilina che riceve l'ombra obliqua di una torre confronta due distribuzioni delle stringhe a parità di moduli. L'area oscurata può restare identica mentre cambia la perdita elettrica. Verifica sempre anche la fattibilità dei nuovi collegamenti.

<a id="i-risultati"></a>
## I risultati

Leggi insieme le quattro grandezze principali. Per confrontare due pose sullo stesso edificio, registra anche moduli collegati, versione del meteo, perdite e potenza AC. In questo modo distingui una maggiore resa per kWp dall'effetto di avere installato più moduli.

<a id="energia-allanno"></a>
### Energia all'anno

Il riquadro mostra i kWh AC dell'anno tipo al contatore dopo le perdite simulate. È il punto di partenza del bilancio. La quota venduta dipende ancora da carichi, accumulo e limite di immissione. In **Mesi** verifica che la somma delle energie mensili riproduca il totale, a meno degli arrotondamenti. In **Giorno tipo** leggi invece la potenza media per ora e mese. Una curva mattutina più alta può spiegare la scelta di privilegiare la falda est di un panificio.

<a id="producibilità-specifica"></a>
### Producibilità specifica

Dividi l'energia annua per i kWp di targa posati. Con 12.000 kWh e 10 kWp ottieni 1.200 kWh/kWp. Una variante da 9 kWp e 11.250 kWh arriva a 1.250 kWh/kWp, ma fornisce 750 kWh annui in meno. Se hai aumentato le distanze fra file, confronta anche energia totale e autoconsumo prima di preferire la seconda.

<a id="indice-di-prestazione"></a>
### Indice di prestazione

Il PR confronta la resa specifica con la risorsa incidente sui piani dei moduli, ponderata per la potenza dei campi. Con 1.200 kWh/kWp e 1.500 kWh/m² sul piano, riferiti a 1 kW/m², il rapporto è 0,80, ossia 80%. Per un impianto a più orientamenti usa il valore ponderato in **Come è calcolato**. Il dato orizzontale della stazione e quello di un solo tetto darebbero denominatori diversi.

<a id="potenza"></a>
### Potenza

Leggi i kWp dei moduli in condizioni standard (STC), i kW AC degli inverter e il rapporto DC/AC. Con 10 kWp su 8 kW AC il rapporto è 1,25. Per quantificare il taglio cerca la perdita per sovraccarico e i dati dei singoli inverter. Una media oraria mensile arrotondata può nascondere le poche ore in cui un inverter satura mentre un altro lavora sotto carico.

<a id="leggere-e-conservare-un-grafico"></a>
### Leggere e conservare un grafico

Passa il puntatore su una barra, un punto o una cella per leggere categoria, serie e valore. Con più serie fai clic sulla legenda per nasconderne una e di nuovo per ripristinarla. Nella testata comune alle schede passa da **Grafico** a **Tabella** per leggere i valori affiancati e copiare le righe selezionate. Prima di sommare le colonne controlla se rappresentano energie, medie o percentuali.

Sulle curve lunghe, come **Durata** nei Consumi, usa la rotella sul punto di interesse oppure trascina con il tasto sinistro per ingrandire un intervallo. Trascina con il centrale per scorrere e fai doppio clic o scegli **Mostra tutto** per tornare all'estensione iniziale. Sui grafici senza ingrandimento la rotella scorre la pagina.

Per copiare da tastiera fai clic sul punto e premi Ctrl+C. Menu o Maiusc+F10 ne apre il menu. Con il tasto destro sul punto scegli **Copia valori** per un riscontro puntuale, **Salva SVG…** per un disegno vettoriale o **Salva PNG…** per un'immagine. Verifica prima zoom e serie visibili. Riapri l'immagine e controlla titolo, unità e intervallo prima di inserirla in una relazione esterna. Per il dato orario completo usa il [registro](6-relazione.md#esportare-le-serie-orarie).

<a id="perdite"></a>
## Perdite

Nel grafico **Perdite** segui i passaggi dal sole al contatore. Ogni variazione si riferisce al proprio passaggio. Per esempio, perdendo il 10% di 100 e poi il 10% dei 90 rimasti si arriva a 81. Sommando le due percentuali si otterrebbe erroneamente 80. Per capire una differenza fra varianti cerca il primo passaggio in cui divergono i valori.

<a id="trasposizione-riflessione-e-temperatura"></a>
### Trasposizione, riflessione e temperatura

In **Modello di trasposizione** trovi Perez 1990 come base, Hay e Davies e il modello isotropo. Confrontali a parità di meteo se la quota diffusa pesa nella scelta fra parete inclinata e tetto. La **Riflettanza del terreno (albedo)** parte da 0,20 e si esprime come frazione. Un valore maggiore modifica l'apporto riflesso. Non equivale a calcolare la produzione della faccia posteriore di un modulo bifacciale.

Per la riflessione sul vetro verifica se è disponibile il profilo angolare IAM del modulo, per esempio da una scheda PAN. In sua assenza il modello ASHRAE parte da b0 pari a 0,05. Prima di attribuire una differenza mattutina allo sporco verifica il comportamento a incidenza radente.

In **Campi** imposta per ciascun sottocampo il raffreddamento posteriore coerente con la sezione costruttiva. Il modello termico propone aria libera attorno al modulo (Uc 29), canale ventilato dietro il modulo parallelo al tetto (Uc 20) o retro isolato integrato (Uc 15). Per una pensilina aperta e una copertura integrata verifica la temperatura delle celle nelle ore più irradiate. Un retro più isolato dissipa meno calore. Controlla la perdita per temperatura e le condizioni aggiornate in Impianto.

<a id="distinguere-le-perdite-elettriche"></a>
### Distinguere le perdite elettriche

Segui la sequenza dalla luce che raggiunge le celle alla potenza in continua. Il programma distingue l'effetto del livello di irraggiamento da quello della temperatura. Un modulo può ricevere la stessa energia annua di un altro e lavorare più spesso a bassa luce. Prima di attribuire lo scarto al modello di modulo, controlla il comportamento descritto nei passaggi e le eventuali approssimazioni segnalate per la scheda disponibile.

Per un edificio a gradoni, individua una stringa attraversata dall'ombra del piano superiore. La perdita di luce e la conseguenza elettrica sui moduli in serie sono contributi diversi. Il calcolo predefinito considera per intero l'effetto elettrico delle ombre. Se valuti ottimizzatori, verifica quali moduli condividono ogni dispositivo e confronta l'energia netta dopo la conversione. Un recupero a monte può essere in parte assorbito dalle perdite dei dispositivi o dal taglio successivo.

<a id="impostare-le-perdite-di-esercizio"></a>
### Impostare le perdite di esercizio

Nel pannello **Perdite** parti dai valori dichiarati nel progetto. Per una nuova configurazione lo sporcamento parte dal 2%, la qualità dei moduli da zero e il mismatch dall'1%. La qualità negativa rappresenta un guadagno. Documenta ogni variazione. Su un deposito polveroso confronta due ipotesi di sporcamento annuo senza trasformare una misura dopo mesi di siccità in una media annuale certa.

Lascia **LID dalla scheda del modulo** per usare la perdita iniziale dichiarata o, se assente, il valore di riserva dell'1%. Per impostare una percentuale specifica togli la spunta, inserisci il dato e controllane la provenienza nei passaggi. Evita di conteggiarla ancora nel degrado annuo del bilancio.

Per i cavi, i valori iniziali sono 1,5% in continua a STC e 1% in alternata alla potenza nominale AC. Sono condizioni di riferimento. Le perdite annue dipendono dal carico ora per ora. Per una pensilina lontana dalla cabina riporta le stime del calcolo delle linee nelle rispettive condizioni. L'indisponibilità parte da zero e rappresenta una riduzione complessiva. Per un fermo programmato in piena estate valuta separatamente le ore interessate.

<a id="come-è-calcolato"></a>
## Come è calcolato

Apri la scheda omonima o segui il collegamento dal riquadro di aiuto per raggiungere il passaggio pertinente. Leggi formula, spiegazione, valori e unità, origine di ogni ingresso, risultato e riferimento. Distingui le scelte del progettista dai predefiniti e dai dati di scheda, dalle fonti meteo e dai valori ricavati dal modello. Con più campi verifica a quale orientamento si riferisce ciascun passaggio prima di confrontarlo con il totale.

Quando il passo mostra un esempio numerico, individua l'ora o il campo cui si riferisce e confronta le sostituzioni con le quantità riportate sotto la formula. Con il tasto destro sull'espressione scegli **Copia formula (LaTeX)** per conservarne il sorgente. Accompagna la formula con valori, unità e provenienza se la riporti in una nota di calcolo.

Chiudi la verifica con **Che cosa il modello non include**. Se il progetto dipende da neve, risposta spettrale, apporto bifacciale o perdite del trasformatore, individua quanto è effettivamente rappresentato e tieni distinti i calcoli integrativi. Per un inverter con più ingressi controlla i dati disponibili per ciascuno prima di estendere un esito complessivo ai singoli MPPT. Riporta nella consegna le approssimazioni che possono cambiare la scelta.
