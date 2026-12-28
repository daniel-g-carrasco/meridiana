<a id="2-impianto"></a>
# 2. Impianto

In **Impianto** parti dai moduli effettivamente posati. Per una scuola con un tetto principale, un corpo palestra orientato diversamente e una pensilina, verifica prima ogni [sottocampo](1-modello.md#il-sottocampo). Scegli poi i componenti, assegna le stringhe agli ingressi e controlla i collegamenti in pianta. Una modifica alla disposizione delle file può lasciare moduli senza collegamento anche quando il totale in kWp è quello atteso.

Distingui un modulo fuori stringa da una stringa senza ingresso. Nel primo caso manca la sequenza di collegamento. Nel secondo la sequenza esiste e puoi recuperarla assegnandole una destinazione. Entrambi i casi richiedono attenzione prima del calcolo. **Un modulo scollegato non contribuisce alla produzione**, anche se occupa spazio e può fare ombra. Per valutare l'effetto di una modifica conserva una variante con i collegamenti iniziali.

<a id="il-pannello-di-destra"></a>
## Il pannello di destra

Premi Ctrl+2. Nel riepilogo leggi potenza di picco posata con moduli e stringhe, potenza AC con numero di inverter e rapporto DC/AC con ingressi usati. Seleziona un sottocampo, poi una stringa. Il titolo identifica l'oggetto in esame. In una finestra stretta il valore della selezione può prendere il posto di una cifra generale. Ferma il puntatore sulla colonna per leggere i dettagli. Se compare un allarme per scollegati, annota sia il numero sia la potenza interessata. L'energia tagliata richiede invece il risultato del calcolo.

Apri **Moduli**, **Inverter** o **Accumulo** secondo il dato da cambiare. Un secondo clic sull'intestazione richiude la sezione. In **Moduli**, senza un sottocampo scelto stai definendo la **Posa predefinita**. Per correggere una falda esistente clicca la sua area e verifica il nome prima di cambiare modulo o orientamento. Per creare una fila con un prodotto diverso accanto a quella esistente usa **Fila in una nuova area** come descritto in [Le file a mano](1-modello.md#le-file-a-mano).

<a id="quote-nella-scheda-moduli"></a>
### Quote nella scheda Moduli

Confronta la pianta e la sezione tipologiche. La fila in basso nella pianta corrisponde a quella a sinistra nella sezione. Le frecce indicano la discesa, nelle coppie est-ovest partono dai due lati del colmo. Con una fila sola appare una sola fila. Quando le file sono molte lo schema ne rappresenta una coppia per mostrare il rapporto fra loro. Leggi il numero totale sul sottocampo.

Passa su una quota per illuminare il tratto corrispondente. Guarda le tacche anche quando la cifra è sul prolungamento della linea. Clicca la quota modificabile, digita il valore nell'unità mostrata e premi Invio. Esc lascia il valore precedente. Le cifre attenuate sono risultati. Se vuoi aumentare la luce libera e il numero è attenuato, intervieni sul parametro che la determina, per esempio il [passo delle file](1-modello.md#passo-delle-file). Controlla la nuova sezione e l'ingombro in pianta.

<a id="prodotti-del-progetto-e-dei-sottocampi"></a>
### Prodotti del progetto e dei sottocampi

In **Prodotti** usa la riga **Modulo**, **Inverter** o **Batteria**. Scrivi marca, parte della sigla o potenza e scegli il risultato completo. Se due modelli differiscono solo nel suffisso, apri la scheda prima di decidere. Per il modulo riscontra anche lunghezza, larghezza e potenza di targa. Due classi della stessa famiglia possono dare la stessa griglia con tensioni e correnti diverse.

Per sostituire i pannelli della scuola conservando quelli della pensilina, seleziona prima il sottocampo della pensilina e assegna esplicitamente il suo prodotto. Cambia poi il modulo del progetto. I sottocampi su **Come il progetto** seguono la nuova scelta. Un modello fissato localmente rimane tale anche se per un periodo coincide con quello generale. Controlla il primo e l'ultimo modulo di ogni superficie dopo il ricalcolo della posa. Se hai esteso il cambio oltre il previsto usa Ctrl+Z, verifica quali aree seguono il progetto e ripeti l'operazione.

Nella riga **Inverter** controlla la spunta prima della ricerca. Identifica il modello da sostituire. Per aumentare il numero di macchine uguali modifica la quantità. Per affiancare una macchina diversa scegli **Aggiungi un modello**. Sotto **Un modello in più** trovi subito la marca selezionata e i suoi prodotti. Cancella la marca proposta per cambiare costruttore. Controlla che la prima macchina sia rimasta in elenco e che la potenza AC corrisponda alle unità previste. Aggiungere una macchina non le assegna stringhe.

La quantità in **Batteria** conta sistemi in parallelo. Apri **Accumulo** e verifica l'accoppiamento AC con convertitore indipendente o DC con inverter ibrido. Nel secondo caso riscontra il modello di inverter e i limiti dichiarati per la batteria. Se la configurazione non è valida, leggi la voce che impedisce l'applicazione e correggi il componente o il numero di sistemi. Controlla il riepilogo dopo aver applicato la configurazione e prosegui con i [consumi](4-consumi.md) per valutare l'impiego dell'accumulo.

<a id="il-catalogo-dei-prodotti"></a>
## Il catalogo dei prodotti

Apri **Catalogo prodotti…** e tieni la finestra accanto alla pianta. Scegli la scheda della famiglia di prodotti prima di cercare. Per esempio, per verificare la sostituzione di un modulo fuori produzione procedi così.

1. Controlla i filtri iniziali di mercato e stato. Con i soli prodotti in produzione per l'Europa il vecchio modello può mancare. Usa il comando per mostrare tutti i prodotti e cerca la sigla esatta. Togli parole superflue perché i termini di ricerca devono trovare corrispondenza.
2. Espandi la famiglia e verifica **Classi di potenza**. Il valore preselezionato può essere una classe intermedia. Seleziona quella del documento. Se una classe manca dei dati necessari, leggi il motivo per cui non puoi usarla. Se una ricerca per intervallo restituisce meno prodotti del previsto, togli il limite e controlla i dati sconosciuti.
3. Ordina per una grandezza pertinente e seleziona i candidati. Usa **Confronta** per affiancare fino a quattro prodotti. Verifica prima gli ingombri, poi tensioni, correnti, coefficienti di temperatura e riferimenti della scheda. Una casella vuota non dimostra l'equivalenza fra i prodotti.
4. Torna al prodotto e alla classe voluta. **Usa** applica il modulo o la batteria, **Aggiungi** inserisce l'inverter. Controlla il risultato nella riga e nella scheda interessate. Per un ottimizzatore apri il catalogo dalla macchina cui è destinato, così puoi valutare la compatibilità nel suo contesto.

<a id="schede-personali-e-importazione-da-pvsyst"></a>
### Schede personali e importazione da PVsyst

Per una macchina assente dall'elenco apri **Nuovo prodotto…** nel tipo corretto. L'editor distingue moduli, inverter, microinverter, ottimizzatori e batterie. Parti da costruttore e modello esatti. Registra fonte e revisione della scheda. Inserisci i valori nelle unità indicate. Se la scheda raggruppa più taglie, segui la stessa colonna fino in fondo e controlla le eventuali eccezioni in nota. La presenza di una categoria nel catalogo da sola non garantisce il calcolo di ogni architettura.

Se hai la scheda tecnica, trascinala nello spazio previsto o usa **Scegli la scheda tecnica…**. La lettura prepara campi da rivedere. Riscontra pagina e attendibilità delle voci estratte, soprattutto quando una cella della tabella si estende su più modelli. Correggi i dati incoerenti e lascia sconosciuti i limiti facoltativi non documentati. Se manca un dato obbligatorio per il calcolo, fermati e recupera la scheda appropriata.

Per un file di componente scegli **Importa da PVsyst…**. Usa `.PAN` per il modulo e `.OND` per l'inverter. Confronta nome e note di lettura prima di accettare il prodotto. Se importi nell'editor personale puoi correggere i campi prima di salvare. Per acquisire sito e varianti segui invece la procedura del [progetto PVsyst](1-modello.md#riprendere-un-progetto-pvsyst).

Controlla la destinazione nel catalogo personale. In caso di duplicato verifica prima sigla e revisione della voce esistente. **Salva e usa** registra il prodotto e lo applica nel contesto da cui sei partito. Controlla separatamente l'elenco personale e la scelta nel progetto. Il progetto conserva la copia dei dati usati. Per adottare una scheda aggiornata verifica il prodotto effettivamente assegnato e ripeti le verifiche di posa e collegamento.

<a id="leggere-i-dati-degli-ingressi"></a>
### Leggere i dati degli ingressi

Considera un inverter con più coppie di connettori associate allo stesso MPPT. Dalla scheda tecnica ricava quanti inseguitori sono indipendenti, quali connettori condividono ciascun inseguitore e quali valori sono complessivi. Nell'editor distingui coppie di ingressi DC, stringhe per MPPT, corrente massima per ingresso, limite per MPPT e limite totale. Registra la fonte dei limiti e le condizioni al variare delle stringhe in parallelo, se dichiarate.

Un connettore libero sullo stesso inseguitore non offre un secondo punto di lavoro indipendente. Le stringhe condividono la tensione di lavoro e le correnti si sommano. Se il documento indica solo un massimo complessivo, non ripartirlo arbitrariamente fra gli inseguitori. Controlla anche correnti di cortocircuito e finestra MPPT, distinte dalla corrente operativa e dalla massima tensione DC. Un avviso per dato ignoto resta da risolvere anche se il disegno dei collegamenti è completo.

<a id="dimensionare-gli-inverter"></a>
## Dimensionare gli inverter

Verifica il profilo applicato al sito. Con **Standard** il dimensionamento elettrico automatico e la proposta automatica delle stringhe non sono disponibili. Usa le schede dichiarate e il [disegno manuale](#disegnare-una-stringa-a-mano). Dove la ricerca è disponibile, per un impianto nuovo completa la posa e attendi i conteggi aggiornati. In **Inverter** imposta **Rapporto DC/AC voluto**, rapporto tra potenza di picco dei moduli e potenza nominale AC degli inverter. Confrontalo con il rapporto attuale nel riepilogo. Scrivere il valore cambia l'obiettivo della ricerca. Le macchine già scelte restano disponibili per confrontare i due valori.

1. Apri **Scegli gli inverter in automatico…**. Cerca il costruttore e verifica se le schede disponibili consentono il dimensionamento. La stella aggiunge la marca ai preferiti. Se non compaiono candidati controlla il filtro e la disponibilità dei limiti elettrici.
2. Verifica se la ricerca riguarda tutto l'impianto o i soli moduli scollegati. Per ridimensionare tutto considera che la scelta può sostituire macchine e stringhe. Conferma la marca e segui la ricerca nella barra delle attività. Se annulli o modifichi il progetto durante la ricerca, la proposta superata non viene applicata.
3. Esamina **Inverter dimensionati** e **Altre proposte valide** quando disponibili. Confronta quantità, modelli e rapporto per macchina. Nella fascia del rapporto richiesto la ricerca privilegia meno inverter, poi meno modelli e la vicinanza al rapporto. Per scegliere un'alternativa usa **Usa questa** e ricontrolla la ripartizione. Torna con Ctrl+Z se serve recuperare la configurazione precedente.

Il dimensionamento completo cerca una soluzione per tutti i moduli. Il rapporto da solo può suggerire una macchina con potenza sufficiente ma pochi MPPT per la palestra e le due falde della pensilina. Se non trova una combinazione, leggi se il problema riguarda lunghezze possibili, ingressi fisici, correnti o dati mancanti. Una ricerca interrotta per esaurimento del tempo o dei tentativi non dimostra l'impossibilità elettrica. Conserva la soluzione iniziale e riparti dal vincolo segnalato. Se il programma si arresta in modo ripetibile durante la ricerca, annota il passaggio e il messaggio per **Aiuto > Segnala un problema…**.

Se cambi l'obiettivo e la configurazione esce dalla fascia compare **Ridimensiona gli inverter**. Con una marca di dimensionamento già registrata il comando può rilanciare direttamente la ricerca, altrimenti apre la scelta. Dopo il calcolo annuo leggi il taglio per ogni unità. La potenza inutilizzata sull'inverter della palestra non recupera il taglio su quello della scuola.

<a id="ampliare-un-impianto-già-collegato"></a>
### Ampliare un impianto già collegato

Per aggiungere un lotto senza rifare le stringhe esistenti, controlla prima che i soli moduli senza stringa siano quelli previsti. In pianta apri il menu destro in **Impianto** e scegli **Proponi inverter e stringhe per i moduli scollegati**. Verifica il numero nella casella dedicata. Se vuoi limitare la ricerca ai preferiti, usa la stella sulle marche utilizzabili. Se nessuna marca preferita è presente, disattiva la restrizione e correggi la scelta.

Leggi come sono stati utilizzati gli ingressi liberi delle macchine presenti e quali unità sono state aggiunte. In questa ricerca **Interrompi** richiede la migliore proposta trovata fino a quel momento, se disponibile. **Annulla** abbandona la ricerca. Confronta prima e dopo almeno una stringa esistente e ricontrolla i moduli ancora liberi. Se vuoi usare esclusivamente gli inverter già installati parti da [Completa le stringhe](#le-stringhe-sono-tue).

<a id="schede-degli-inverter-e-numerazione"></a>
### Schede degli inverter e numerazione

Scegli un inverter dalla scheda o dal selettore di **Stringhe**. Anche la scelta di una sua stringa lo porta in primo piano nel pannello. Le schede compatte mostrano numero, nome, potenza, conteggio stringhe e ingressi usati, oltre al simbolo di stato. Clicca l'intestazione per aprire o richiudere. Le schede in errore rimangono aperte. L'apertura riguarda la vista e non viene registrata fra i dati elettrici del progetto.

Per distinguere macchine identiche rinominale con F2 o dal menu della scheda e controlla **Scheda tecnica…**. Trascina il numero dalla presa a puntini fino alla linea di inserimento, oppure porta il fuoco sulla scheda e premi Alt+Su o Alt+Giù anche più volte. Ogni spostamento è annullabile. Le stringhe seguono la macchina e cambiano il primo numero del nome. Dopo un riordino verifica la corrispondenza dei nomi prima di confrontare una vecchia stampa con il progetto.

<a id="tre-viste-delle-stringhe-e-degli-mppt"></a>
### Tre viste delle stringhe e degli MPPT

Nel gruppo **Stringhe** scegli la macchina e apri il menu di visualizzazione. La scelta della vista viene ricordata. Cambiando rappresentazione, verifica quale inverter è indicato e segui la stessa stringa tramite il nome. In un nome come `1.3.2` leggi nell'ordine inverter, ingresso e progressivo della stringa su quell'ingresso.

- **Ingressi a schede**. Per distribuire le stringhe sui vari MPPT leggi la testata di ogni scheda, il simbolo dello stato peggiore e i collegamenti sotto. Un ingresso libero è dichiarato. Il più appare dove c'è spazio per un'altra stringa. Se manca, esamina capacità e limiti prima di scegliere un altro MPPT. Un clic sul simbolo di stato porta alla verifica associata, se presente.
- **Unifilare in miniatura**. Ogni riga rappresenta un ingresso. Le barre portano i colori della pianta e la lunghezza esprime il numero di moduli. Per due stringhe in parallelo cerca una differenza di lunghezza, clicca ciascuna barra e confronta i conteggi. Doppio clic avvia il ridisegno, il tasto destro apre il menu. Sul riquadro tratteggiato libero puoi iniziare una stringa. Lo schema non rappresenta la distanza dei cavi.
- **Tabella**. Per trovare le anomalie nell'intero elenco confronta stringa, moduli, Uoc, Umpp e stato. Scorri orizzontalmente se la colonna di stato resta fuori vista. Seleziona la riga per aprire il dettaglio, fai doppio clic solo per ridisegnare. In fondo leggi quante stringhe ci sono e quanti moduli ne restano fuori.

Nel gruppo **Stringa scelta** segui le barre delle grandezze elettriche rispetto ai limiti, la destinazione e il percorso. Una barra vicina al limite merita il controllo della condizione che l'ha prodotta. Se il simbolo dell'ingresso resta in allarme dopo la correzione di una stringa, apri le altre in parallelo e leggi la verifica cumulativa.

<a id="le-stringhe-sono-tue"></a>
## Le stringhe sono tue

Una nuova posa, il cambio di modulo o l'aggiunta di un inverter non costituiscono un comando per rifare i collegamenti. Le stringhe salvate restano il punto di partenza. Anche nei progetti anteriori al formato 14, quelle proposte in passato sono conservate all'apertura senza segnare una modifica. Distingui una scelta di dimensionamento che comprende i collegamenti da una semplice aggiunta a catalogo.

Nel pannello usa **Stringa in automatico…** per cercare una nuova distribuzione sugli inverter disponibili. Nella cronologia puoi riconoscere la modifica dalla voce **Proponi le stringhe** seguita dal percorso. Con la sostituzione attiva le stringhe comprese nell'operazione vengono ricostruite. Per conservare i collegamenti apri il menu del comando automatico nella barra delle stringhe e scegli **Completa le stringhe**. La ricerca considera i moduli liberi e la capacità che resta, compresa l'eventuale possibilità di aggiungere stringhe compatibili in parallelo. Se tutti i moduli scelti sono già collegati, non c'è nulla da completare.

Una ricerca conclusa può lasciare parte dei moduli liberi quando gli ingressi non bastano. Controlla il residuo in tabella e in pianta. Una ricerca non conclusa o superata da una modifica lascia i collegamenti precedenti. Se vuoi azzerare davvero il cablaggio, usa **Elimina tutte le stringhe** e leggi la conferma. La posa resta intatta. Ctrl+Z recupera i collegamenti.

<a id="delimitare-la-proposta"></a>
### Delimitare la proposta

Apri **Stringa in automatico…**. Controlla **Su cosa** e **Stringhe che ci sono** prima di premere **Stringa**. Con moduli liberi la finestra può già proporre il solo completamento. Puoi scegliere i moduli sulla pianta anche con la finestra aperta. Per intervenire sulla palestra seleziona i suoi moduli e verifica **Moduli selezionati**. Se scegli la sostituzione, una stringa che attraversa la selezione può essere coinvolta per intero. Controlla anche i moduli rimasti all'esterno.

Per rivedere le stringhe di una macchina apri il suo menu e scegli **Stringa questo inverter…**. Verifica l'ambito indicato prima della sostituzione. Per fissare una destinazione futura scegli invece l'area in pianta e nel gruppo **Sottocampo selezionato** imposta **Inverter della proposta** ed eventualmente **Ingresso della proposta**. La scelta automatica lascia libertà di assegnazione. Se il vincolo esplicito porta a un ingresso insufficiente, correggilo prima di riprovare. Per cambiare una stringa esistente usa **Sposta su…**.

Sotto **Falde del tetto** indica se il percorso può proseguire su un'altra falda dello stesso edificio. Separa inizialmente una falda ben esposta da una condizionata da un volume tecnico. Per valutare una prosecuzione leggi le segnalazioni sulle esposizioni diverse. Con ottimizzatori la modalità su una sola falda contempla la prosecuzione quando necessaria. Non dedurre la compatibilità dal solo fatto che due file sono vicine in pianta.

<a id="scegliere-il-percorso-delle-stringhe"></a>
### Scegliere il percorso delle stringhe

In **Percorso delle stringhe** parti dalla geometria delle file. Lascia **Moduli in serie** su **proposto** per vedere la soluzione ricavata dagli ingressi. Per confrontarla con una lunghezza di progetto imposta il numero e controlla di nuovo resti e limiti. Le impostazioni della proposta hanno effetto sui nuovi collegamenti. Per ciascuna strategia verifica il percorso effettivamente ottenuto.

- **Avanti e indietro lungo le file** percorre una fila e torna lungo la successiva. Provalo quando una fila interrotta da un camino lascia pochi moduli e la successiva può completare il tratto. Controlla dove il collegamento cambia fila.
- **Una fila per stringa** mantiene la sequenza nella fila. Una fila lunga può ospitare più stringhe complete. Se la divisione non è esatta controlla i moduli terminali rimasti liberi e confronta una lunghezza diversa.
- **A U su due file** percorre metà stringa su una fila e ritorna sull'altra. Per avere le estremità dallo stesso lato confronta file adiacenti di lunghezza simile e una serie pari. Una fila isolata viene trattata singolarmente. Verifica la parte eccedente se una delle due è più corta.
- **Una fila per MPPT** cerca di raccogliere sullo stesso ingresso le stringhe di una fila. Su file con ombre diverse confronta nello schema la distribuzione per inseguitore. Se una fila richiede più paralleli del consentito, rivedi la suddivisione o la macchina.

<a id="condizioni-delle-verifiche"></a>
### Condizioni delle verifiche

Apri **Condizioni delle verifiche** e imposta **Temperatura minima del sito** dai dati di progetto. Il valore iniziale va controllato per la località. Prima del calcolo annuo i profili che lo prevedono usano condizioni di progetto. Con **Standard** alcuni dati possono restare mancanti in questa fase. Dopo il calcolo verifica nel dettaglio della stringa quali estremi di cella provengono dall'anno e quali dati restano impostati. Per confrontare due configurazioni mantieni le stesse condizioni e controlla che i risultati siano aggiornati.

Per una stringa segnalata apri **Stringa scelta** e confronta in sequenza i valori con la scheda del componente e la fonte riportata in [Verifiche](verifiche.md).

1. **Tensione a vuoto a freddo**. Confronta Uoc con i massimi dell'inverter e dei moduli. Se è eccessiva verifica il modello e il numero in serie. Ridistribuisci i moduli su stringhe più corte e ricontrolla la tensione a caldo.
2. **Finestra MPPT**. Confronta entrambi gli estremi di Umpp. Una stringa accorciata per rientrare a freddo può ora scendere sotto la finestra a caldo. Se nessuna lunghezza soddisfa entrambe le condizioni, valuta un altro ingresso con caratteristiche adeguate o un altro modello.
3. **Correnti e paralleli**. Riscontra separatamente corrente operativa e di cortocircuito per ingresso, MPPT e macchina dove disponibili. Un allarme comparso solo dopo il secondo collegamento può dipendere dalla somma o da un limite condizionato. Sposta una stringa su un inseguitore indipendente e controlla sia la partenza sia la destinazione.
4. **Compatibilità e protezioni**. Leggi i richiami su lunghezze, orientamenti, protezione delle stringhe in parallelo e limiti del costruttore. Un'informazione mancante richiede un riscontro sul componente effettivo. Una spunta conferma solo i controlli eseguiti con i dati disponibili.

<a id="disegnare-una-stringa-a-mano"></a>
## Disegnare una stringa a mano

Per aggirare un lucernario con due file disuguali, ingrandisci la zona. In **Impianto** le stringhe sono già visibili. Nelle altre fasi con la pianta usa **Stringhe sulla pianta** (W). Identifica l'inverter e l'ingresso in **Ingressi a schede**. Se manca la macchina, aggiungila prima dal catalogo.

1. Premi il più dell'ingresso per fissare la destinazione. **Disegna una stringa** dalla barra riprende l'ingresso della stringa scelta oppure cerca il primo libero dell'inverter attivo e, in mancanza, il primo disponibile nell'elenco. Controlla la scheda evidenziata prima del primo modulo.
2. Clicca il primo modulo e procedi nell'ordine di collegamento. Sui tratti regolari trascina passando per il centro dei pannelli. Vicino all'apertura torna ai clic singoli. Controlla la numerazione progressiva, l'ultimo modulo evidenziato e il conteggio rispetto all'intervallo dell'ingresso. Un salto inatteso richiede un controllo prima di proseguire.
3. Se un modulo appartiene a un'altra stringa, il messaggio ne indica il nome. Per trasferirlo intenzionalmente tieni Maiusc e clicca. Dopo la conferma controlla anche la stringa di origine, che potrebbe risultare troppo corta. Non puoi inserire due volte lo stesso modulo nella sequenza.
4. Backspace ritira l'ultimo modulo. Invio o doppio clic conclude il percorso, Esc abbandona la bozza. Durante il tracciamento il menu destro offre **Chiudi la stringa**, **Togli l'ultimo modulo** e **Annulla la stringa**. Una volta confermata la modifica, Ctrl+Z ripristina il cablaggio precedente.

<a id="ridisegnare-invertire-o-cambiare-ingresso"></a>
### Ridisegnare, invertire o cambiare ingresso

Se il percorso è corretto ma il verso è opposto, apri il menu destro della stringa nella scheda o nello schema e scegli l'inversione. Verifica quale modulo porta ora il primo numero. Per cambiare inizio, fine o un tratto intermedio scegli **Ridisegna** in **Stringa scelta**, oppure fai doppio clic sulla stringa nel pannello. Ripercorri tutti i moduli da conservare nell'ordine desiderato, saltando quelli da lasciare fuori. Per uscire senza modificare premi Esc. Confermare un ridisegno vuoto può eliminare la stringa.

Per correggere solo la destinazione usa **Sposta su…** e scegli macchina e ingresso. Segui il nuovo nome sulla pianta e verifica se hai creato un parallelo. Per cancellare il percorso scegli la stringa nell'elenco e premi Canc o usa il comando della scheda. Se il fuoco è invece sulla selezione di moduli in pianta, Canc può togliere pannelli dalla posa. In quel caso annulla subito e ripeti dal pannello.

<a id="togliere-una-macchina-conservando-i-percorsi"></a>
### Togliere una macchina conservando i percorsi

Per sostituire una macchina senza perdere l'ordine in serie, distingui **Togli dall'impianto** da **Svuota le sue stringhe** nel menu dell'inverter. Il primo rimuove l'unità lasciando le stringhe senza ingresso. Il secondo mantiene l'unità e cancella le sue stringhe. Dopo la rimozione della sola macchina seleziona ogni stringa senza ingresso e assegnala alla nuova unità. Controlla il numero della macchina perché la numerazione delle successive può essere cambiata.

Per operare dalla pianta scegli **Elimina una stringa**, **Elimina un inverter** oppure **Elimina un inverter e le sue stringhe**. Controlla il suggerimento su un modulo collegato alla macchina voluta e clicca quel modulo. L'ultimo comando coinvolge anche le altre stringhe della stessa macchina. Premi Esc per uscire. Su un modulo fuori stringa manca il collegamento da cui risalire all'inverter. Su una stringa senza ingresso puoi eliminare la stringa stessa o recuperarla dal pannello.

<a id="confrontare-collegamenti-importati"></a>
### Confrontare collegamenti importati

Per riesaminare una diversa assegnazione MPPT ricevuta in formato JSON, apri la variante di origine del progetto salvato `.mer` da cui hai usato **File > Esporta la variante FV (JSON)…**. Scegli **File > Importa i collegamenti FV (JSON)…**. Verifica nell'anteprima la copertura della proposta e confronta separatamente cambi di ingresso e ordine in serie. Le stringhe conservano i propri moduli. Per una diversa composizione delle stringhe lavora sul disegno.

Se la revisione non coincide, la proposta è incompleta o ci sono conflitti, fermati e riscontra la variante esportata e il profilo usato. Non correggere a mano gli identificativi per forzare l'abbinamento. Quando il confronto permette di procedere, scegli **Salva la copia del progetto…** e un nome nuovo. Riapri la copia e riscontra la stringa modificata nello schema e in pianta.

<a id="ottimizzatori-singoli-doppi-e-parziali"></a>
### Ottimizzatori singoli, doppi e parziali

Sulla scheda della macchina apri **Ottimizzatori…** e verifica il modello proposto, i componenti compatibili e la **Scheda tecnica…**. Imposta il massimo di moduli per ottimizzatore se la scelta è prevista. Il modello stabilisce se la coppia è collegata in serie o in parallelo. Verifica limiti di ingresso, uscita e potenza, numero di dispositivi e condizioni specifiche dell'inverter. Se torni alla proposta del programma controlla quale prodotto è stato scelto per il modulo.

Per una fila interrotta da un'apertura apri il menu di una stringa ottimizzata e scegli **Moduli su ciascun ottimizzatore…**. Parti da **Un modulo ciascuno** oppure, se consentito, **Coppie in ordine di stringa**. Una spunta associa quel modulo al precedente. Toglila sul primo pannello dopo l'apertura se deve iniziare un gruppo nuovo. Controlla il totale di dispositivi e moduli, poi premi **Applica**. Se superi il numero ammesso, separa il gruppo in eccesso. Dopo un'inversione o una rimozione ricontrolla i gruppi fisici conservati.

Due moduli sullo stesso ottimizzatore condividono il suo MPPT. Riscontra modello, orientamento e inclinazione di entrambi. Per l'ottimizzazione parziale seleziona i moduli in pianta e usa il menu destro per aggiungere o togliere l'ottimizzatore oppure limitarlo ai moduli in ombra degli ostacoli. Verifica nei suggerimenti quali pannelli ne sono dotati. Se la combinazione richiede software del costruttore, presenta dati mancanti o un'architettura non supportata, fermati al controllo disponibile. Per i modelli SolarEdge supportati il calcolo considera i limiti orari documentati. Non riproduce il firmware proprietario.

<a id="sulla-pianta"></a>
## Sulla pianta

Ferma il puntatore su un modulo in pianta o in 3D. Leggi marca, modello, potenza in Wp, sottocampo, posizione nella stringa, inverter e ingresso. Per uno scollegato cerca l'identificativo e **Fuori stringa**. Con i collegamenti visibili controlla i moduli evidenziati dal bordo rosso. Se il suggerimento indica una stringa ma manca la macchina, cerca **Senza ingresso** nel pannello prima di tentare un completamento.

Il colore distingue stringhe vicine anche fra file adiacenti. Togliere una stringa conserva i colori delle altre. Segui il nome presso il primo modulo e il richiamo che lo collega alla posizione. La spunta verde indica esito corretto, il triangolo giallo richiede controllo, il simbolo rosso indica un errore come tensione fuori finestra o ingresso mancante. Le etichette seguono l'orientamento della stringa e il simbolo resta diritto. A scala ridotta i nomi sovrapposti si nascondono. Avvicinati o usa il suggerimento. I contatori tondi si allungano per più cifre anche nelle **Verifiche**.

Scegli la stringa per evidenziarla e leggerne l'ordine. Fra moduli vicini il tratto è diretto. Un arco tratteggiato rende riconoscibile un salto, anche durante il disegno. Segui il numero prima e dopo l'arco per distinguere un modulo saltato intenzionalmente da uno dimenticato. Con gli ottimizzatori controlla anche i passaggi tra dispositivi. Il percorso mostra la sequenza elettrica. Lunghezze reali, passaggi in quota e polarità ai morsetti richiedono riscontri separati.

Prima di passare alla [Producibilità](3-producibilita.md), confronta i moduli posati con quelli collegati, verifica le macchine senza stringhe e risolvi gli ingressi mancanti. Dopo il calcolo torna sulle stringhe più vicine ai limiti e sul taglio di ciascun inverter. Il totale annuo riunisce i contributi delle singole macchine e può nascondere una distribuzione sbilanciata.
