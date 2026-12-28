<a id="6-relazione"></a>
# 6. Relazione

Prima di preparare i file seleziona la variante da consegnare. Per un complesso con coperture industriali, pensiline e più inverter, verifica in sequenza il numero di moduli posati, quelli collegati, la ripartizione delle stringhe e la fonte dell'anno. Confronta la soluzione scelta con la [tabella delle varianti](5-bilancio.md#confrontare-due-progetti-realizzabili). La relazione riguarda la variante attiva. Conserva a parte il confronto che ha motivato la scelta.

Apri **Relazione** con Ctrl+6. Se l'anteprima è vuota usa **Calcola** e attendi la composizione delle pagine. Controlla in **Verifiche** le correzioni aperte, le voci da controllare, le stime e i valori ancora predefiniti. Se trovi un prezzo indicativo in una valutazione da presentare al cliente, correggilo in **Bilancio ed economia** e ricalcola. La modifica di una didascalia in un documento esportato lascerebbe invariati grafici e risultati.

<a id="preparare-la-consegna-per-il-destinatario"></a>
## Preparare la consegna per il destinatario

Scegli **Modello** nel pannello della relazione. Guarda come cambiano **Capitoli** e anteprima. I modelli propongono selezioni diverse dello stesso progetto. Mantieni i capitoli che consentono al destinatario di risalire dalle conclusioni ai dati su cui deve decidere.

**Completa** comprende copertina, indice e sviluppo tecnico dalla sintesi al registro dei calcoli, con sito, posa, impianto elettrico, produzione, consumi, economia, verifiche, metodi e componenti quando disponibili. Usala per passare il progetto a chi deve ricostruire il calcolo. **Sintetica** raccoglie panoramica, energia mensile, moduli per sottocampo, progetto elettrico e parametri. È utile per un primo controllo di corrispondenza fra offerta e progetto.

Per discutere con il gestore di un albergo scegli **Presentazione al cliente**. Confronta energia mensile e costi con i mesi di apertura e mantieni visibili le verifiche pertinenti. Per il tecnico che deve controllare ingressi e collegamenti di una copertura est-ovest seleziona **Revisione del progetto elettrico** e affianca alla relazione lo schema DXF. Per chi deve riesaminare una stima con meteo di riserva scegli **Energia e ipotesi di calcolo** e allega le serie orarie.

In **Capitoli** togli la spunta a una parte superflua e verifica che sparisca dall'indice. Se una voce è disabilitata, portaci il puntatore per leggere il motivo. Per esempio, un progetto elettrico privo dei dati degli inverter richiede di tornare in **Impianto**. Un capitolo economico mancante richiede di verificare anche l'esito del bilancio. Dopo la correzione ricalcola e ricontrolla la selezione. Cambiare modello non crea i dati assenti.

<a id="intestazione-e-revisione"></a>
### Intestazione e revisione

Inserisci **Committente** come deve apparire sul documento, scegli se riportare **Indirizzo del sito** e compila **Revisione**. Controlla la copertina o l'intestazione del modello scelto. Togliere l'indirizzo non rende anonima la consegna. Ispeziona anche coordinate, denominazioni degli edifici, immagini, dati del firmatario, allegati e intestazioni del registro.

Distingui la dicitura di revisione stampata dal salvataggio del progetto. Con **File > Salva come nuova revisione** (Ctrl+Maiusc+R) conserva un file separato accanto al precedente, con suffisso progressivo come `_R01`. Verifica il nome effettivo e adotta la stessa identificazione per gli elaborati. Se cambi una stringa dopo aver esportato, rigenera almeno gli elaborati che ne riportano disposizione, dati e risultati. Per gli elaborati già prodotti verifica nome del file, ora di esportazione e percorso. Se il progetto è cambiato da allora, considera superata la copia precedente.

<a id="scegliere-la-firma-e-il-logo"></a>
### Scegliere la firma e il logo

In **File > Impostazioni > Relazione** crea il profilo professionale. Riporta nome e titolo, iscrizione all'albo, studio o società, indirizzo, telefono, e-mail, sito e logo secondo le esigenze di consegna. Controlla il colore d'accento nell'anteprima. In **Per i progetti che non ne scelgono uno** imposta il profilo predefinito. Il primo profilo creato diventa il predefinito. Con un solo profilo disponibile il programma lo usa per i progetti senza scelta specifica.

Nella fase **Relazione** scegli in **Firma** il nome per il progetto corrente. **Predefinito** segue le impostazioni. **Nessuno** lascia solo il progetto e la data e rimane attivo anche se in seguito aggiungi un profilo. Se leggi che un nome non è nelle impostazioni, controlla se il profilo è stato rinominato o rimosso. Questa scelta riguarda l'intestazione professionale del documento. Per un'eventuale firma digitale serve un passaggio esterno.

I profili restano sul computer. Al salvataggio la copia del profilo in uso con il logo entra anche nel progetto. Su un'altra postazione controlla **Come salvato** e verifica i recapiti. Un profilo locale omonimo può prevalere su quello incorporato. Prima di spedire il progetto apri l'anteprima e verifica quale intestazione comparirà.

Nel gruppo **Firma** della barra premi **Logo** e indica un PNG, JPEG, GIF, WebP o SVG. Con un profilo attivo l'immagine va in quel profilo. Senza una scelta il programma può usare il predefinito, creare **Il mio profilo** se manca del tutto o chiedere di scegliere fra più profili. **Profilo** apre le impostazioni del firmatario e Indietro riporta alla relazione. I comandi sono disponibili anche nel menu File.

Se il logo non compare, confronta il nome del profilo modificato con quello indicato in **Firma**. Seleziona lì il profilo che vuoi utilizzare e ricontrolla la pagina. Un'immagine illeggibile viene rifiutata e resta il logo precedente. Apri l'immagine originale per verificarla e ripeti con una copia valida. Controlla dimensioni apparenti e contrasto sulla pagina intera.

<a id="inserire-la-mappa-e-i-documenti-dei-componenti"></a>
### Inserire la mappa e i documenti dei componenti

Per mostrare l'effetto di un vano tecnico sulle file vicine, aggiorna la [mappa di irraggiamento](3-producibilita.md#ombre-e-mappa-di-irraggiamento) nella vista di progetto e attendi i risultati sui moduli. Attiva **Includi la mappa del sole**. L'opzione è inizialmente attiva nel modello completo. Nel modello completo controlla la figura nel capitolo della producibilità. Se compare l'avviso di mappa assente o superata, torna al disegno, aggiornala e riapri la relazione.

La figura riporta la perdita annua di irraggiamento per ostacoli vicini sul piano dei moduli, rispetto alla situazione dopo le ombre fra file. Anche se a schermo stavi osservando le ore di sole di dicembre, il documento presenta questa grandezza annuale. Se hai escluso i capitoli che possono accoglierla, riattiva quello della produzione o della posa e ricontrolla l'indice.

In **Allegati** premi **Aggiungi file PDF…**. Scegli le schede corrispondenti alle sigle effettive e attendi il controllo delle pagine. Dai a ciascun allegato un titolo che distingua modello e revisione. Usa **Sposta su** e **Sposta giù** per avvicinare la scheda dell'ottimizzatore a quella dell'inverter abbinato. Con **Togli** rimuovi dall'elenco la versione superata. Controlla nell'indice l'ordine e apri la prima pagina di ogni allegato dopo il separatore.

Nel PDF gli allegati seguono l'ultimo capitolo. Un documento protetto leggibile può entrare come immagini. Se una scheda risulta esclusa, leggi la causa e procurati una copia accessibile. Salvando il progetto `.mer` incorpori gli allegati disponibili, che all'apertura vengono ricostruiti nella cache. Se un vecchio progetto conserva solo un percorso ormai interrotto, recupera il PDF originale, aggiungilo di nuovo e salva una revisione.

<a id="navigare-nellanteprima"></a>
## Navigare nell'anteprima

Apri **Indice** accanto ai fogli. Espandi un capitolo con la freccia e fai clic sul paragrafo per raggiungere l'inizio della pagina corrispondente. Scorrendo le pagine, il programma evidenzia la voce in vista. Chiudi l'indice con la croce per guadagnare larghezza e riaprilo con lo stesso pulsante **Indice**. La scelta resta memorizzata fra un avvio e l'altro.

Nella barra fissa leggi il numero della pagina e il totale. Digita un numero compreso fra 1 e il totale e premi Invio. Con il fuoco sull'anteprima usa PagSu e PagGiù per passare da una pagina all'altra, Inizio e Fine per gli estremi, anche con Ctrl. Rotella e touchpad scorrono, Ctrl+rotella cambia l'ingrandimento. Se i tasti muovono il cursore in un campo, fai prima clic nell'anteprima.

Per verificare una tabella lunga, portati sul relativo paragrafo e cambia un'opzione di composizione. Dopo la rigenerazione il programma cerca lo stesso paragrafo o capitolo sulla nuova pagina. Se lo hai escluso, resta sul capitolo o sulla pagina più vicina. Ricontrolla eventuali rimandi scritti a mano prima dell'esportazione.

<a id="copiare-il-testo-di-una-pagina"></a>
## Copiare il testo di una pagina

Sul foglio usa il tasto destro, Menu o Maiusc+F10. **Copia testo pagina** trasferisce negli appunti il testo dell'intera pagina. **Leggi testo pagina…** apre un riquadro selezionabile senza cambiare gli appunti. Scegli il secondo per estrarre, per esempio, la sola descrizione della provenienza del meteo. Attendi l'estrazione in sottofondo. Se cambi anteprima o la chiudi, un risultato superato non viene copiato.

Su una pagina composta da sole immagini la copia può risultare disabilitata dopo il controllo. Il lettore non esegue OCR. Per tabelle e formule confronta l'ordine del testo con l'originale e verifica segni, pedici e unità. Per usare i numeri in un foglio di calcolo preferisci il registro. L'assenza di testo estraibile non impedisce di esportare la relazione.

<a id="esportare-la-relazione-e-le-note"></a>
## Esportare la relazione e le note

Scegli **File > Esporta la relazione (PDF)…** o Ctrl+E. Nel dialogo seleziona il formato e assegna un nome nuovo con variante e revisione. Se appare **Numeri non aggiornati**, scegli **Ricalcola e poi esporta** per la consegna corrente. **Esporta con questi numeri** mantiene i valori del calcolo precedente. Se non sai a quale configurazione appartengano, annulla e ricontrolla il modello. Se l'anteprima è in preparazione attendi la scrittura del file prima di aprirlo.

Scegli PDF per conservare la composizione e verificare insieme testo e allegati. Per la redazione successiva scegli il filtro **Testo OpenDocument, modificabile** per `.odt` o **Documento Word, modificabile** per `.docx`. Testo e tabelle sono modificabili, le formule vengono convertite nel formato di destinazione e grafici e riquadri possono essere immagini. Gli allegati sono indicati come file separati. Accludili alla consegna modificabile quando necessari.

Riapri il documento nel programma di destinazione. Controlla salti pagina, indice, formule lunghe, righe spezzate e corrispondenza dei modelli. Una diversa impaginazione può cambiare il numero di pagina. Se manca un componente per il formato modificabile, conserva il messaggio e verifica l'uscita PDF disponibile. Le correzioni al documento esterno non rientrano nel progetto e vanno gestite nella revisione successiva.

Con **File > Copia le note per la relazione** trasferisci i paragrafi delle regole applicate dal programma con le relative fonti. Incollali in una bozza e verifica che i presupposti descritti corrispondano alla variante consegnata. Distingui queste note dall'estrazione del testo di una singola pagina. Non estendere il loro ambito a parti dell'opera che il progetto non descrive.

<a id="esportare-le-serie-orarie"></a>
### Esportare le serie orarie

Con produzione calcolata scegli **File > Esporta la serie oraria (CSV)…** o **CSV** nella barra della relazione. Per consegnare insieme dati e metodo attiva invece **Esporta anche il registro dei calcoli** ed esporta la relazione. Accanto al documento cerca i due file con lo stesso nome di base, il CSV del registro dei calcoli e il PDF di «Come è calcolato». La scelta del capitolo **Registro dei calcoli** riguarda le pagine interne del documento. Controlla separatamente la spunta per i file aggiuntivi.

Importa il CSV come testo UTF-8. Conserva le righe iniziali con `#` per documentare progetto, variante, fonti e significato delle colonne. Inizia la tabella dalla riga **Ora locale**. Con virgola decimale il separatore di campo è il punto e virgola, con punto decimale è la virgola. Se i valori rimangono tutti nella prima colonna correggi il delimitatore. Se sono testo o risultano moltiplicati per mille controlla il formato numerico.

Controlla le 8.760 righe orarie dell'anno tipo escludendo commenti e intestazione. Accanto all'ora locale la colonna **UTC** riporta lo scarto del fuso. Conservala per distinguere le due ore ripetute in autunno. Confronta irraggiamento orizzontale e sul piano in W/m², temperatura dell'aria e, quando disponibile, delle celle in °C. Somma **Prodotta** in kWh per riscontrare il totale annuo. Le colonne DC e AC dei singoli inverter, quando presenti, servono a scomporre il risultato. Sommarle di nuovo alla produzione duplicherebbe energia.

Con il bilancio disponibile cerca **Consumata**, **Autoconsumata**, **Immessa** e **Prelevata**. Se ne mancano alcune, controlla che consumi e bilancio siano stati calcolati correttamente. Per un'ora da 5 kWh consumati e 3 autoconsumati attenditi 2 prelevati. Con accumulo l'autoconsumo include la scarica utile. Il CSV non espone separatamente tutti i movimenti interni della batteria e i tagli. Una differenza fra produzione e somma di autoconsumo e immissione richiede di tornare al [bilancio](5-bilancio.md#autoconsumo).

<a id="preparare-la-pianta-dxf"></a>
## Preparare la pianta DXF

Scegli **File > Esporta la pianta in DXF…** o **DXF** nella barra. Indica un nome nuovo, poi scegli **Coordinate** e **Cosa va nella pianta**. Il disegno deriva dalla posa effettiva. Un contorno di sottocampo senza moduli non basta a produrre una tavola di posa. Per una consegna elettrica controlla prima che siano risolti collegamenti, ottimizzatori e ingressi. Il programma può produrre la geometria anche quando non riesce a ricostruire le stringhe.

<a id="scegliere-il-riferimento-delle-coordinate"></a>
### Scegliere il riferimento delle coordinate

**Coordinate locali del progetto (m)** pone il punto del sito all'origine, con X verso est e Y verso il nord vero. Sceglile per sviluppare un dettaglio autonomo di una pensilina disegnata in Meridiana. Nel CAD misura la distanza fra due pilastri e verifica il verso della fila rispetto al nord.

**Coordinate UTM del sito (m)** usa WGS 84 nel fuso del sito e tiene conto della convergenza dei meridiani. Per più edifici distribuiti lungo un lotto verifica fuso, codice EPSG indicato e unità del rilievo ricevente. Se l'origine coincide ma l'estremità lontana diverge, controlla la rotazione fra nord di griglia e nord vero prima di spostare i blocchi.

**Coordinate del file da cui vengono gli edifici** riprende il riferimento disponibile del disegno o del modello IFC. Sceglile per sovrapporre la posa all'originale. Se la voce è disabilitata leggi il motivo. Un edificio tracciato direttamente può essere privo del riferimento importato. Verifica nella copia di progetto corretta la provenienza e la geometria di ancoraggio. Passare alle coordinate locali richiede di concordare il posizionamento con chi riceve il file.

Il modello è sempre 1:1 nella sua unità. Per un disegno di origine l'unità può essere metro, centimetro o millimetro. Controlla `$INSUNITS` e misura due punti noti. Un lato di 12 m deve misurare 12.000 unità in un disegno in millimetri, mentre la quota stampata resta in metri. Se l'errore è un fattore mille, controlla le unità di inserimento nei due disegni prima di applicare una scala manuale.

<a id="comporre-i-contenuti-del-disegno"></a>
### Comporre i contenuti del disegno

Le sette opzioni sono inizialmente selezionate. Per una base da federare in CAD conserva solo i contenuti necessari. Per una tavola destinata alla posa tieni insieme geometrie, vincoli e collegamenti. Controlla ogni scelta sul file riaperto.

**Edifici, falde, colmi e parapetti** fornisce il riferimento architettonico. Su tetti a padiglione controlla colmi, displuvi, compluvi e direzione delle falde. Su una pensilina controlla pilastri e travi. Se il ricevente possiede già la base, puoi escludere questa parte dopo aver verificato la sovrapposizione.

**Ostacoli e aree escluse** conserva gli ingombri da evitare. Su una copertura con lucernari e macchine sporgenti verifica posizione, altezza degli ostacoli e fasce di rispetto. Un vuoto tra i moduli senza il relativo contorno potrebbe essere interpretato come spazio disponibile.

**Moduli e sottocampi** esporta la posa con blocchi e attributi. Se sullo stesso tetto convivono moduli di dimensione simile ma di potenza diversa, controlla il modello e la potenza di un blocco per tipo e il conteggio nel registro. Una proiezione obliqua può usare un blocco anonimo con il tipo nella descrizione. Non identificare il prodotto dal solo rettangolo proiettato.

**Stringhe e ottimizzatori** aggiunge i circuiti. Segui una sigla dal registro alla pianta. Per esempio, `S03` corrisponde al layer `FV-S03`. Spegnilo per isolare il percorso e verifica che spariscano anche i relativi morsetti e ottimizzatori. Riaccendilo e confronta l'ordine dei moduli con lo schema. Con ottimizzatori a coppie controlla anche le eventuali unità servite da un solo modulo.

**Inverter e loro ingressi** riporta l'associazione ai dispositivi e agli ingressi. Per una centrale con più macchine uguali verifica il numero dell'inverter e dell'ingresso oltre al modello. Senza tavole la lista degli ingressi accompagna la geometria nel modello. Una stringa senza ingresso valido richiede di verificare il progetto elettrico prima di indicare il collegamento al montatore.

**Quote principali** inserisce le quote in metri. Verifica una dimensione generale e una locale con gli strumenti CAD. Quote e direttrici native possono essere ispezionate nel disegno. Dopo una modifica geometrica rigenera gli elaborati dal progetto per riallineare anche i registri.

**Tavole A0 con scale e spazio per il cartiglio A4** crea i layout di stampa. Togli la spunta per consegnare solo il modello 1:1 senza cornice. Selezionala quando occorrono pianta generale, settori, schemi e registri impaginati. Premi **Esporta**, attendi la fine del lavoro e verifica nel CAD sia lo spazio modello sia i layout richiesti.

<a id="leggere-e-stampare-le-tavole"></a>
### Leggere e stampare le tavole

Apri `FV-A` per la pianta generale. Su un modello piccolo senza stringhe disegnate, se la scala generale basta, può essere l'unica tavola. Su un lotto con corpi distanti individua il settore che comprende il tetto da controllare e apri la serie `FV-B`, per esempio `FV-B01`. La vista di posa e lo schema dei collegamenti hanno funzioni diverse. Leggi la scala accanto a ogni vista. Lo schema è fuori scala e il segno d'interruzione abbrevia le stringhe lunghe. Per il numero effettivo di moduli usa il registro.

Se tabelle o schemi proseguono, segui i rimandi ai fogli `FV-C` per i registri integrativi e `FV-D` per i collegamenti. Verifica l'ultima stringa prima del salto e la prima dopo. Il numero dei fogli dipende da ingombri, prodotti, settori e circuiti. Le finestre delle tavole leggono lo stesso modello. Non contare come moduli aggiuntivi quelli che ritrovi nei dettagli.

Riserva lo spazio in basso a destra al cartiglio A4 verticale. Stampa il layout su A0 al 100%, disattivando l'adattamento al foglio. Per un controllo, un tratto di 10 m in una vista dichiarata 1:100 deve misurare 100 mm sulla carta. Se il modello misura correttamente ma la stampa è ridotta, controlla formato, area di stampa e scala del dispositivo prima di intervenire sul disegno.

<a id="consegnare-il-modello-ifc"></a>
## Consegnare il modello IFC

Scegli **File > Esporta il modello in IFC4…** oppure **IFC4** nella barra. Nel filtro del dialogo scegli il contenuto prima di assegnare il nuovo nome. Per un edificio modellato direttamente e destinato a un interlocutore senza base architettonica scegli **IFC4, tutto il modello**. Controlla nel visualizzatore sito, edifici e piani, falde, parapetti, ostacoli e moduli. Le geometrie costruttive semplificate del modello fotovoltaico vanno distinte dai dettagli dell'architetto.

Per un coordinatore che mantiene separati i modelli disciplinari scegli **IFC4, solo l'impianto**. Il file conserva il riferimento spaziale per sovrapporre moduli, struttura delle pensiline e sistema elettrico senza duplicare i fabbricati. Caricalo insieme al modello architettonico e controlla in pianta due spigoli lontani e in sezione la quota di un modulo rispetto alla falda. Uno scostamento verticale può sfuggire alla sola vista dall'alto.

Se serve un file unico con l'architettura originale scegli **IFC, l'impianto aggiunto al modello dell'architetto da cui viene**. Devono essere disponibili l'IFC di provenienza e il riferimento di importazione ancora valido. Il programma aggiunge le entità a una copia rispettando lo schema di origine. Usa un nome diverso dall'originale. Se il file è stato spostato ripristina la disponibilità dell'originale al percorso atteso. Se contiene già l'impianto riparti dal modello architettonico pulito.

Una modifica alla forma degli edifici può far perdere l'ancoraggio. Se il programma lo segnala, ricostruisci il riferimento in una revisione separata o concorda una consegna autonoma verificandone il posizionamento. Per un modello ruotato controlla anche nord e orientamento. Il filtro DXF presente nello stesso dialogo porta alle opzioni della pianta bidimensionale. Per esportare IFC o DXF basta la geometria disponibile, anche senza anno calcolato. Se il programma segnala la mancanza di IfcOpenShell per IFC o di ezdxf per DXF, conserva il progetto e usa una postazione dotata del componente indicato.

Nel file IFC4 ispeziona un modulo come `IfcSolarDevice`, il gruppo del sottocampo, il circuito della stringa e l'inverter. Controlla le proprietà del prodotto oltre al numero di oggetti. Una forma può essere riutilizzata per molte istanze. L'inverter elettrico può essere presente senza posizione fisica. Per indicare dove installarlo serve un elaborato che ne definisca la collocazione.

Su una copertura articolata controlla anche gli eventuali piani ausiliari. Il file IFC4 li rappresenta come riferimenti virtuali `IfcAnnotation`, anche prima della posa. Un piano senza moduli non è un nuovo solaio. Per verificare la quantità di pannelli filtra le istanze dei dispositivi solari e confrontale con i moduli posati, inclusi quelli ancora fuori stringa. Le proprietà di scambio non garantiscono la creazione di famiglie parametriche native nel programma ricevente.

<a id="trasferire-la-variante-fotovoltaica-in-json"></a>
### Trasferire la variante fotovoltaica in JSON

Per uno scambio di dati della configurazione attiva scegli **File > Esporta la variante FV (JSON)…**. Indica un nuovo file `.json`. L'esportatore rifiuta una destinazione già esistente. Verifica nel ricevente l'identificativo della variante, il sito con coordinate e fuso, i modelli di modulo, le tavole di posa, i moduli e i collegamenti in continua. Se la risoluzione della posa fallisce, controlla il sottocampo indicato, dimensioni e potenza del componente prima di ripetere.

Il JSON descrive una sola variante. Per il rientro di una proposta di collegamenti segui la procedura di [scambio della variante FV](README.md#esportazione-della-variante-fv). Conserva il progetto nativo per le altre alternative, i dati di lavoro e la ripresa della progettazione. Prima dello scambio controlla anche i dati di localizzazione inclusi nel file.

<a id="ambito-del-profilo-normativo"></a>
## Ambito del profilo normativo

Il profilo normativo è salvato nel progetto ed è distinto dal profilo professionale che firma la relazione. Cambiare lingua o firmatario non cambia i calcoli. I formati di progetto precedenti usano Italia. Non cercare nella firma un selettore del profilo normativo.

Con il profilo IEC generico controlla l'avvertenza sull'ambito. Il documento riporta calcoli fisici e dati dichiarati e lascia fuori la valutazione degli obblighi locali e della conformità normativa. Le verifiche elettriche riguardano i dati fisici conosciuti. Un dato mancante non costituisce un esito positivo. Servono stringhe manuali e dati dichiarati degli apparecchi.

Restano disponibili geometria, sole, ombre, simulazione, accumulo e calcolo finanziario comune. In assenza di consumi espliciti il profilo usa zero. Distribuisce i totali dichiarati uniformemente sulle ore effettive e conserva la curva oraria importata. Usa una fascia unica `ALL` e, senza fuso esplicito, UTC. Non aggiunge festività o distanze antincendio nazionali.

Prezzi e costi non dichiarati sono zero. Inserisci dati di bolletta e offerta prima di giudicare l'investimento. CER, TRASE, contributi e detrazioni nazionali non vengono applicati anche se restano memorizzati. I riferimenti IEC sono bibliografici. La relazione non attesta la conformità né autorizza la costruzione. La verifica degli obblighi locali resta separata.
