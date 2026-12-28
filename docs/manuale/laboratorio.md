<a id="laboratori"></a>
# Laboratorio di progettazione

**Il committente manda un disegno. Quale sarà il primo oggetto da creare?** In questa raccolta si parte di volta in volta da un rilievo quotato, un profilo di copertura, un’immagine, un modello federato o un archivio elettrico. La decisione cambia anche se il committente usa sempre la stessa frase, «Quanti moduli ci stanno?».

I file nella cartella `Esempi` dell’edizione illustrata sono progetti didattici indipendenti. Apri una copia con **File > Apri**, salvala sotto un altro nome e lavora su quella. In alternativa ricostruisci l’esempio da zero seguendo le misure e confronta i nodi descritti. I file sono riservati, con anno meteo sintetico incorporato e senza consensi di rete. Siti, apparecchi, carichi e distanze servono per l’esercizio. Nessuna inquadratura costituisce un rilievo o un progetto esecutivo.

**Metodo di lavoro.** Scrivi prima il criterio di scarto. Per esempio, una soluzione non è confrontabile se ha perso un ostacolo o se una variante usa meno consumi. Dopo ogni operazione osserva due indizi indipendenti, come il conteggio e l’ultima fila effettivamente disegnata. Nei casi da 01 a 06 e nel 09 la consegna intermedia è il supporto o la posa. La scelta elettrica rimane un compito del lettore. I casi 07, 08 e 10 contengono circuiti da esaminare criticamente.

<a id="caso-01"></a>
## 01 · Corte delle Arti, tre zone su una copertura a U

**Incarico.** Il gestore vuole più moduli possibile, il manutentore vuole arrivare alle macchine. La scala nel cortile è più alta della copertura. Scartare l’interno della U con una semplice esclusione su un rettangolo lascerebbe una superficie inesistente nel modello. Apri `01.mer` e osserva lo spazio vuoto tra i due bracci.

**1 · Disegna il volume.** Da Modellazione scegli Edificio da modello, forma a U. Inserisci 36 × 25 m, profondità della base 11 m e bracci larghi 9 m. Il riferimento locale è lo spigolo sud-ovest. Usa un tetto piano a 8 m con parapetto di 0,50 m. Per controllo, la corte sottrae 18 × 14 = 252 m² ai 900 m² d’ingombro. Restano 648 m² lordi. Se misuri 900 hai catturato l’inviluppo.

**2 · Distingui quota e ingombro.** Da (14, 11) costruisci il vano scala di 6 × 6 m, alto 13 m da terra. In sezione cerca il salto di 5 m. Sul braccio ovest individua il volume di 4 × 3 m con base a 1,10 m dal tetto e altezza propria 1,20 m. Il suo bordo superiore è a 10,30 m da terra. Se parte dal tetto, nel disegno manca il vuoto sotto il volume. La fascia di posa libera sotto un ostacolo sollevato resta una scelta da controllare.

**3 · Traccia tre sottocampi.** A parte da (1, 1) e misura 34 × 9 m. B e C partono da (1, 12) e (28, 12), entrambi 7 × 12 m. Conserva su A lo sfiato di 3 × 2 m da (5, 4) e il camino di 2 × 4 m da (21, 3). Il corridoio tra i campi va mantenuto in entrambe le alternative. Prova a riempire un braccio prima di estendere la scelta a tutti.

**4 · Cambia la posa.** Nella variante `S 15°` leggi 46, 5 e 15 moduli. Passa a `E–W 10°` e ripeti il conteggio per zona. I valori sono 56, 10 e 18. Con moduli da 450 W si passa da 29,70 a 37,80 kWp. La differenza è 8,10 kWp. Nel braccio B bastano pochi posti per raddoppiare il conteggio. Cerca quali coppie sopravvivono intorno alla macchina rialzata.

**5 · Metti in crisi la proposta.** Osserva la mappa nelle due ali con lo stesso intervallo. Confronta la stringabilità dei cinque moduli isolati con quella delle dieci posizioni a esposizioni opposte. Chiedi come passano i cavi e chi mantiene il volume rialzato. Se la risposta richiede di spostare la scala, salva una nuova revisione. La geometria degli edifici è comune alle varianti.

<a id="caso-02"></a>
## 02 · Officine del Porto, tre coperture da una sezione

**Incarico.** Il rilievo mostra un’officina a due falde, un magazzino a una falda e un corpo più alto a padiglione. In `02.mer` i tre fabbricati misurano rispettivamente 32 × 18, 15 × 18 e 9 × 10 m. Le quote di gronda sono 7, 9 e 14 m. Conviene verificare prima il piccolo corpo a sud perché influenza gli altri pur non avendo moduli.

**Dal rettangolo al colmo.** Usa il rettangolo con tre clic per far coincidere il primo lato con la gronda lunga. Scegli la copertura a due falde, imposta 25° e controlla i lati di testata. In sezione trasversale la semiluce orizzontale è 9 m. Il colmo atteso è a circa 11,20 m, ottenuti aggiungendo a 7 il prodotto di 9 per la tangente di 25°. Se il colmo è parallelo al lato corto, correggi le testate prima della posa.

**Distingui i sistemi di posa.** La prima falda ospita 41 moduli complanari. La seconda ne porta 50 integrati. Sono due ipotesi costruttive da discutere con chi definisce il pacchetto di copertura. La differenza di nove moduli da sola non misura il vantaggio di una tecnica, perché sulla prima falda sono presenti sfiato e camino. Per un confronto controllato duplica la variante e cambia metodo sulla stessa falda.

**Controllo incrociato.** Sul magazzino a 16° riconosci i 60 moduli del terzo campo. Abbassa temporaneamente il corpo a padiglione in una copia, rigenera la mappa a parità di periodo e osserva quale zona cambia. Se nessuna cambia, controlla il periodo, la direzione del sole e la posizione del volume. Ripristina la quota di rilievo prima di salvare.

<a id="caso-03"></a>
## 03 · Scuola, sagoma irregolare e file a mano

**Incarico.** Ricevi una planimetria senza scala di stampa affidabile e due misure di controllo. Nel laboratorio la sagoma in metri è (0,0), (24,0), (24,9), (17,9), (17,15), (0,15). Chiudila sul primo punto. Questa volta lavora per vertici. Una sagoma a L più piccola o più grande dell’immagine di partenza è un buon segnale d’allarme.

**Se parti da un’immagine locale.** Importala dal menu dello sfondo. Usa i due estremi del lato lungo da 24 m per calibrare. Con Misura rileggi subito la profondità di 15 m e il rientro di 7 m su direzioni diverse. Se soltanto il primo lato torna, cerca una deformazione della scansione o un errore prospettico. Mantieni le misure rilevate e chiedi una base corretta prima di ricavare altre distanze.

**Costruisci la discontinuità.** In `03.mer` il tetto è a 6 m, il parapetto è alto 0,35 m. L’apparecchiatura ingombra 4 × 2 m da (10, 6). Il sottocampo A va da (1, 1) a (16, 14). Nella posa inclinata ancorata a 12° disegna tre file da ovest verso est. La prima va da (2, 2) a (15, 2), la seconda da (2, 6) a (9, 6), la terza da (2, 10) a (15, 10).

**Riscontro.** Trovi 28 posti, undici più sei più undici. Verifica che il varco cada davanti alla macchina. Prova ad allungare la seconda fila, leggi la segnalazione e torna alla lunghezza precedente. Su una variante prova la disposizione automatica e identifica cosa perderebbe l’addetto alla manutenzione se accettassi ogni posto disponibile.

<a id="caso-04"></a>
## 04 · Parcheggio a due isole, carpenteria e moduli

**Incarico.** Il proprietario mostra due file di posti contrapposti e una fila separata in diagonale. Vuole usare il medesimo modulo sui due allineamenti. In `04.mer` guarda il modello da sotto. Il vuoto sotto le coperture consente di seguire il percorso dei sostegni. Un edificio chiuso con tetto inclinato produrrebbe pareti che il parcheggio non ha.

**Prima la struttura.** In Modellazione colloca una pensilina con otto posti per fila e due file, altezza libera 2,70 m, pendenza 8° e rotazione 12°. Colloca la seconda a 30 m dall’origine lungo l’asse orizzontale, sei posti, una fila e rotazione −18°. Controlla in pianta l’estremità di ogni trave e in sezione la quota sotto il lato basso. La lettura geometrica lascia al progettista strutturale la verifica di sostegni e fondazioni.

**Poi la matrice.** Passa in Impianto e richiama Moduli su pensilina… dal menu dell’oggetto. Moduli verticali, interspazio 0,02 m, sporgenza 0,20 m e bordo 0,10 m. Cerca tre superfici, 34 posti su ciascuna delle due falde della prima isola e 26 sull’altra. Se trovi due soli sottocampi verifica innanzitutto il numero di file scelto per la struttura.

**Decisione.** Osserva le ombre della palestra sulle due isole. Evidenzia la testata della fila più vicina e seguila nelle diverse ore. Se vuoi ruotare l’intera isola, modifica la struttura in una revisione distinta. Verifica anche come arriva il cavo all’altra isola prima di proporre un ingresso condiviso.

<a id="caso-05"></a>
## 05 · Vivaio, tavoli distribuiti a terra

**Incarico.** Una corsia interrompe due schiere e un lotto più piccolo si trova a nord-est. Il rilievo dà tre punti di partenza, (0, 0), (27, 0) e (58, 29). Il primo controllo in `05.mer` è proprio l’assenza di edifici. Se cerchi una falda per appoggiare il tavolo hai già introdotto un riferimento di troppo.

**Ricostruzione.** Usa Tavoli fissi a terra, due moduli in altezza e otto lungo il tavolo, in orizzontale. Imposta pendenza 18°, passo 6 m e luce libera 0,90 m. Ripeti il tavolo quattro, tre e due volte. Un tavolo contiene 16 posti. Controlla 64 + 48 + 32 = 144 moduli. Per localizzare le tre serie quando il nome si ripete, selezionale nell’albero e osserva quale si evidenzia in pianta.

**Controprova.** Misura il passo tra spigoli omologhi di due file successive. Lo spazio libero tra bordo alto e bordo basso è più piccolo. Su una copia aumenta il passo conservando il numero di file. Controlla se l’ultima invade la corsia. Per conservare un confine anziché il numero di tavoli, traccia invece l’area disponibile e studia la posa a terra entro quel poligono. Confronta a parità di orientamento.

<a id="caso-06"></a>
## 06 · Campus, quaranta fabbricati da IFC

**Incarico.** Il coordinatore BIM consegna un modello ruotato. Occorre collocarlo nella pianta, riconoscere i supporti e restituire un disegno sovrapponibile. Tieni separati `06.ifc`, il file di partenza, e `06.mer`, lo stato dopo la lettura. Se li carichi entrambi nello stesso documento rischi di raddoppiare il contesto.

**Ingresso controllato.** In un nuovo progetto usa Importa un modello IFC. Controlla origine, unità e orientamento prima di confermare. Il file porta il nord reale a 30°. Nel riferimento del laboratorio l’origine importata è collocata in (330, −170) m. Una rotazione ripetuta a mano oltre a quella già letta altererebbe esposizione e sovrapposizione. Per ripetere una prova numerica usa la copia preparata.

**Verifica a campione.** Il modello iniziale comprende dieci gruppi di quattro edifici. In ciascun gruppo cerca una copertura piana, una a falda unica, una a due falde e una a padiglione. Attendi 40 corpi e 120 ostacoli. Per il primo e l’ultimo gruppo seleziona un volume tecnico, un camino e uno sfiato. Controlla in sezione che la base poggi sulla copertura pertinente. Un buon conteggio complessivo può convivere con un singolo appoggio errato.

**Avanza per lotti.** Scegli una falda, isola la zona in 3D e costruisci una prima area di posa interna. Verifica il piano prima di riempirla. Se il supporto importato è frammentato, rileva quota e inclinazione su più punti. Usa il piano ausiliario solo se i punti appartengono davvero a una superficie assimilabile a un piano. Un solaio interno selezionato al posto della copertura richiede di rivedere la selezione.

**Restituzione.** Esporta la pianta in DXF una volta nel riferimento locale e una volta in quello importato. Riapri i due file e confronta separatamente le distanze e le coordinate di due vertici lontani. Distanza corretta con origine diversa suggerisce un problema di riferimento. Se il rapporto tra le distanze è mille, verifica le unità prima di toccare i vertici. Conserva nel verbale il sistema richiesto dal destinatario.

<a id="caso-07"></a>
## 07 · Polo logistico, 104 stringhe e consegna per settori

**Incarico.** Gli installatori lavorano su quattro capannoni separati. La direzione vuole poter identificare i circuiti anche con stampe monocromatiche. In `07.mer` ogni copertura contiene 468 moduli da 450 W. L’intero impianto comprende 1.872 moduli, 842,40 kWp nominali, 104 stringhe da 18 e undici unità didattiche da dieci ingressi. I prodotti e gli abbinamenti sono sintetici e richiedono una verifica elettrica indipendente.

**Inizia dall’eccezione.** Nell’ultima unità cerca quattro ingressi occupati e sei liberi. Confronta il totale con 11 × 10 − 104. Ora passa al confine tra il primo e il secondo edificio. Ogni tetto contiene 26 stringhe. L’inverter che raccoglie i circuiti da 21 a 30 riceve moduli di due fabbricati. Prima di considerare questa ripartizione accettabile, ricostruisci i tragitti. Nessuna tabella di potenza evidenzia da sola la necessità di attraversare un piazzale.

**Prova di consegna.** Chiedi il DXF con le stringhe. Nel modello CAD trova `FV-S100` e confronta la relativa sigla con il registro. Spegni il layer su una copia. Cerca residui lungo il percorso, riaccendilo e controlla la continuità con lo schema. Cambia colore a una stringa vicina dello stesso gruppo. Il confronto deve restare possibile per sigla anche quando la palette si ripete.

Per stampare, controlla prima la generale e poi il settore che attraversa il limite del sottocampo. Distingui il conteggio locale dal totale generale. Se il registro prosegue in altre tavole, segui la continuazione. Misura un riferimento noto nel modello e verifica la scala indicata nel layout. Sospendi la consegna se sul foglio non si distingue l’ultimo richiamo.

<a id="caso-08"></a>
## 08 · Mercato, falde opposte nello stesso circuito

**Incarico.** Un file già cablato sembra completo. Apri `08.mer`, guarda l’orientamento della copertura ruotata di 17° e individua le coppie est-ovest. In pianta segui una stringa di dodici moduli. Il progettista precedente è salito lungo sei moduli su un lato ed è tornato sugli altri sei. Annota il cambio di esposizione, anche quando il percorso materiale è breve.

**Conta per tipo di percorso.** Sei stringhe da dodici e tre da sei danno 90 moduli. Segui una delle tre corte fino al passaggio tra coppie adiacenti. Controlla i valori elettrici e le condizioni di temperatura separatamente per le due lunghezze. In una nuova variante raggruppa per esposizione, poi ricontrolla ingressi, lunghezze e moduli residui. Se il nuovo insieme lascia un modulo fuori, esplicitalo nel confronto.

**Esito di riferimento.** Con i collegamenti originali e il meteo sintetico il motore restituisce circa 52.621,49 kWh su 40,50 kWp. Ripeti il calcolo dopo la correzione, mantenendo lo stesso anno e lo stesso profilo di consumi. Un numero di energia è disponibile anche per uno schema da rivedere. Prima di proporlo leggi le verifiche di ingresso.

<a id="caso-09"></a>
## 09 · Filatura, ricostruire gli shed per falde libere

**Incarico.** La pianta è un rettangolo di 42 × 24 m. La sezione mostra tre denti da 8 m. Se costruisci un’unica falda da 24 m ottieni la stessa proiezione e un’altezza finale sbagliata. In `09.mer` osserva il profilo da un lato corto con il riquadro di sezione.

**Costruzione.** Parti dall’involucro, poi definisci tre falde libere larghe 42 m. I lati inferiori sono sulle ordinate 0, 8 e 16 m. A ogni nuova falda riparti da 7 m e assegna 16°. La salita su ciascun dente è circa 2,29 m. Se la seconda falda parte a 9,29 m hai propagato la quota alta della prima. Controlla anche quale bordo hai indicato come gronda.

**Posa e critica.** Traccia su ogni falda un campo complanare di 40 × 6 m arretrato di un metro in proiezione. In A, B e C risultano 66 moduli per campo. Sul lato ovest l’archivio è più alto della filatura. Verifica prima l’ombra da un dente sul successivo, poi quella del fabbricato vicino. Vecchio disegno troppo schematico? Chiedi la sezione del serramento e del raccordo prima di rappresentarlo come volume opaco.

<a id="caso-10"></a>
## 10 · Biblioteca, la stessa bolletta e due orari di apertura

**Incarico.** Il gestore prevede di prolungare l’apertura serale. Sa che il consumo rimarrà vicino a 35 MWh, ma vuole capire quanta energia comprerà ancora. Apri `10.mer`. La curva d’ufficio iniziale è una stima. I due file importabili rappresentano scenari di occupazione costruiti per isolare l’effetto dell’orario.

**Dal rilievo alla stringa.** La biblioteca misura 18 × 14 m, gronda a 7 m e falda a 18°. C’è una torre a sud-ovest. Nel rettangolo utile da (1, 1) a (17, 13) individua le quattro file di dieci. Le loro ordinate iniziali sono 1,4, 4,4, 7,4 e 10,4 m. Parti a 2 m da sinistra e termina a 13,7 m. Provando a iniziare l’ultima a 11 m, il programma ha rifiutato i dieci moduli che uscivano dal campo. Correggi la posizione della fila e conserva il margine.

**Controllo prima del calcolo.** I 40 moduli da 450 W danno 18 kWp. Sul prodotto fittizio `LAB-20` trovi due ingressi, ciascuno con una stringa di venti. Verifica il tragitto sul tetto e leggi i messaggi associati. In Producibilità premi Calcola, attendi la fine del lavoro e controlla il badge della fonte. Il riscontro con il meteo sintetico è 24.760,59 kWh annui. Se hai scaricato un anno diverso recupera il file originale.

**Due copie separate.** In Consumi importa `10-A-UTC.csv` in kWh. L’ora è locale con scostamento UTC esplicito, compreso il cambio dell’ora. Hai 8.760 intervalli, otto da 8 kWh tra le 08 e le 16 e sedici da 2 kWh in un giorno ordinario. La giornata di controllo totalizza 96 kWh. Salva il caso A e ricomincia dal file di partenza per `10-B-UTC.csv`. Il carico alto passa alle 16–24. I consumi sono comuni alle varianti dello stesso progetto.

**Bilancio senza accumulo e senza limite di immissione.** In A il programma calcola 19.739,43 kWh di autoconsumo diretto, 5.021,16 immessi e 15.300,57 prelevati. In B risultano 9.032,70 autoconsumati, 15.727,89 immessi e 26.007,30 prelevati. Somma sempre autoconsumo e prelievo per ritrovare 35.040 kWh. Somma autoconsumo e immissione per ritrovare la produzione. Accetta gli scarti di arrotondamento solo dopo aver verificato questi due conti.

**Prova di scarto.** I due file brevi `10-A.csv` e `10-B.csv` simulano un portale con 24 colonne fisse al giorno, su un altro anno e senza scostamento UTC. La somma iniziale è identica a quella dei file principali. Importandoli e riallineandoli all’anno di riferimento si ottengono invece 34.994 e 35.066 kWh. Identifica prima calendario, ore civili e intervalli mancanti. Non correggere il totale modificando il rendimento dei moduli.

**Decisione da presentare.** Il cambio di orario sposta circa 10.707 kWh dagli usi diretti agli scambi con la rete. Prima di attribuire un valore economico all’accumulo, verifica su qualche giorno quanto surplus è davvero disponibile e quale richiesta lo segue. Prepara la relazione di ciascun caso con la stessa struttura, indicando in prima pagina quale curva hai adottato.

<a id="caso-11"></a>
## 11 · Dalla geometria alla decisione, ritorno alla corte

**Il committente torna.** Vuole sapere se i diciotto moduli aggiuntivi del caso 01 evitano acquisti dalla rete. Se provi a leggere soltanto la produzione di `01.mer`, il calcolo di prova ha dato zero con entrambe le pose. Il disegno contiene i moduli ma manca il collegamento. Apri invece `11.mer` e verifica la configurazione prima di confrontare le varianti.

**Vincolo comune.** In entrambe usa l’unità didattica `LAB-36` a sei ingressi. Nella variante sud verifica quattro circuiti, 16, 15, 15 e 20 moduli. Segui il quarto, che raccoglie i cinque sul braccio B e i quindici su C. Nella variante est-ovest cerca tre circuiti da quattordici per esposizione, sei in tutto. Ogni ingresso resta su un solo orientamento. Verifica nella realtà la percorribilità tra le ali, i limiti di tensione e corrente e la compatibilità dei prodotti prima di attribuire fattibilità alla soluzione.

**Fissa il perimetro del confronto.** Importa la curva `10-A-UTC.csv` del caso precedente in una copia del progetto. Entrambe le varianti la condividono. Lascia disattivato l’accumulo e non limitare l’immissione. Calcola le due soluzioni, controlla il meteo sintetico e annota sia la produzione sia la quota usata sul posto. Solo ora confronta le differenze.

**Produzione.** Con 29,70 kWp a sud si ottengono 39.568,93 kWh. Con 37,80 kWp est-ovest si ottengono 43.759,74 kWh. L’aumento è di circa 4.191 kWh. Dividendo per la potenza installata si passa da circa 1.332 a 1.158 kWh/kWp. Chi cerca il massimo di energia totale e chi cerca la migliore resa per kWp sceglierebbero varianti diverse.

**Acquisti evitati.** Con la curva A l’energia prelevata passa da 12.799,51 a 12.710,32 kWh. Il risparmio fisico aggiuntivo è di circa 89 kWh annui. Quasi tutta l’energia aggiuntiva viene immessa. Ripeti in un’altra copia con `10-B-UTC.csv`. Il prelievo passa da 24.563,81 a 23.950,49 kWh, circa 613 kWh in meno. Riporta quale profilo hai usato. Le differenze sono specifiche di questi dati.

**Consegna ragionata.** Prepara la pianta delle due pose, indica il percorso da verificare tra B e C e affianca i due bilanci. Se l’obiettivo è ridurre il prelievo nelle ore di apertura diurne, chiedi il costo completo dei diciotto posti in più, delle linee e degli eventuali adattamenti. Prima di scegliere valuta anche il valore dell’energia immessa, un tetto alle esportazioni e l’effetto dell’accumulo. Ripeti una sola variazione per volta.

<a id="verbale"></a>
## Una prova finale senza traccia

Riparti dal campus del caso 06. Scegli un edificio a due falde, uno piano con un ostacolo dominante e un terzo più distante. Documenta per ognuno la misura con cui hai controllato il modello. Costruisci una variante a massima occupazione e una con accessi più ampi e stringhe più omogenee. Scarta una proposta motivando la scelta con una vista, una verifica e un dato orario.

Consegna la copia riapribile, un PDF che espliciti le ipotesi, un DXF verificato su due punti e una serie oraria riconciliata con il bilancio. Chiedi a un collega di individuare il modulo sul quale hai cambiato decisione. Se per riuscirci deve telefonarti, manca almeno un riferimento tra gli elaborati.
