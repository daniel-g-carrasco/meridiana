<a id="1-modellazione"></a>
# 1. Modellazione

Prima di occupare un tetto, identifica il piano su cui poggeranno i moduli. In **Modellazione** costruisci l'edificio, controlli le quote e distingui le superfici disponibili dagli ostacoli. Passa a **Impianto** per delimitare i sottocampi e posare le file. Se una fila sembra attraversare un colmo, torna al modello e verifica la falda prima di ridurre il numero di moduli.

Per un rilievo nuovo parti dal sito e da una misura di controllo. Se ricevi un modello, comincia dall'anteprima di importazione e verifica dove cade la copertura rispetto al rilievo. Per provare modifiche all'edificio usa un file separato. Le varianti dello stesso progetto condividono edifici e ostacoli.

<a id="verifiche-e-disposizione-dei-pannelli"></a>
## Verifiche e disposizione dei pannelli

Usa **Visualizza > Affiancate** per disegnare in pianta e vedere contemporaneamente dove cade la selezione in 3D. Ctrl+Maiusc+2 dà spazio alla pianta, Ctrl+Maiusc+3 al 3D. Ripeti il comando per tornare alle due viste. Se il modello sparisce dopo uno zoom, porta il puntatore nella vista interessata e premi F per inquadrare la selezione. Per vedere tutto, deseleziona e ripeti. Se manca la barra dei menu richiamala con Alt. Con **Pulsanti piccoli su due righe** i gruppi della barra occupano meno larghezza. Trovi quelli rimasti fuori nel menu **Altro**.

Con **Seleziona** (V) fai clic sull'oggetto e leggi l'intestazione di **Proprietà** (Ctrl+P). Se cambi oggetto e ritrovi gli stessi campi, la pagina conserva la posizione di scorrimento. Controlla il nome prima di scrivere. Il riquadro di aiuto spiega il campo attivo. F1 richiama **Aiuto sul campo**. Le lettere degli strumenti sono quelle iniziali, modificabili in **File > Impostazioni > Tastiera**. Mentre scrivi in un campo, conferma o esci prima di richiamare uno strumento.

**Verifiche** (Ctrl+J) si apre inizialmente in **Impianto**. Un clic su un conteggio nella barra di stato porta alla prima voce di quel livello. Per un oggetto preciso usa il simbolo di errore o avviso in pianta, in 3D o nel pannello dell'impianto. La fase resta la stessa e l'apertura vale fino al cambio di fase. Per una scelta stabile usa il comando della scheda o la croce. Ctrl+Maiusc+M porta alle verifiche. Leggi la voce prima di usare **Correggi la verifica in mano** (Ctrl+.) per applicare la correzione disponibile.

Meridiana ricorda le preferenze per fase e la disposizione secondo la forma della finestra. Al riavvio mostra comunque **Progetto** e **Proprietà**. Le finestre già aperte conservano ciascuna la propria disposizione. Se vedi solo il disegno, prova Ctrl+0. Ctrl+Maiusc+0 ripristina la disposizione predefinita.

<a id="il-sito"></a>
## Il sito

Il sito fissa l'origine del disegno e la posizione usata per il sole e il meteo. In **File > Nuovo** inserisci un comune, un indirizzo, coordinate o un collegamento cartografico. I suggerimenti mentre scrivi provengono dai comuni ISTAT inclusi e dai progetti recenti del PC. **Cerca** invia la ricerca dell'indirizzo a Nominatim di OpenStreetMap se consentito. Per un capannone in un'area industriale verifica dove cade il segno rispetto al fabbricato. Il centro del comune e l'ingresso carrabile possono essere lontani dal tetto.

Sono riconosciuti gradi decimali, gradi e primi decimali, gradi con primi e secondi, collegamenti Google Maps, OpenStreetMap e Apple, UTM WGS84 o ED50 e Gauss-Boaga Roma40. Confronta formato e datum sotto il campo con il cartiglio del rilievo. Se il testo è ambiguo, correggi l'indicazione segnalata. Se la posizione è plausibile ma traslata, verifica anche il sistema di riferimento. Puoi indicare il punto sulla mappa. Premi **Crea e disegna** solo dopo questo controllo. Completa lo spostamento del sito prima di disegnare, quando l'origine è ancora modificabile.

Apri **Dati facoltativi del progetto** per registrare quanto già disponibile. Il suggerimento di ogni riga chiarisce l'uso del dato. Per tensione e potenze, zero o campo vuoto riportano il dato a «non indicata». Nel profilo italiano la tensione orienta la proposta della regola di connessione. Questi campi non cambiano la posizione del sole né il meteo.

Nelle proprietà del sito leggi il paese e il **Profilo normativo** applicato. In **Automatico** contano le coordinate e i confini locali. In mare o per un paese senza profilo compare **Standard**. Controlla soprattutto coste e frontiere. La scelta esplicita resta fissa anche spostando il sito. Riaprendo un progetto precedente verifica il profilo che aveva salvato. Il **Profilo del progettista…** nel menu **File** riguarda invece chi firma la relazione. Per l'Italia controlla la regione ricavata dall'indirizzo, in particolare per la variante lombarda delle verifiche.

Per la Polonia indica il regime edilizio applicabile. Se selezioni il regolamento 2026, riporta le misure dichiarate dei settori di copertura e il metodo di arresto CC. Nelle **Verifiche** distingui il confronto numerico, accompagnato dal paragrafo, dai riscontri documentali ancora aperti. Se manca una misura, recuperala dall'elaborato di progetto.

Seleziona in Proprietà del sito il regime che si applica al progetto. Il profilo del Paese propone soltanto i casi studiati. In Austria è trattato il regolamento edilizio di Vienna, in Germania quello bavarese. Per Belgio, Francia, Paesi Bassi, Portogallo, Regno Unito, Spagna e Svizzera leggi l’ambito prima di scegliere. Un indirizzo da solo non determina l’applicabilità di una norma.

Esempio. Per una copertura industriale in Spagna dichiara il tipo di intervento e controlla le esenzioni. Se compaiono le misure dei gruppi, ricavale dalla pianta e inseriscile nelle proprietà. Lascia non dichiarato un valore che non conosci. In Verifiche apri la riga, controlla il riferimento e distingui il confronto vincolante dalla raccomandazione. Il risultato riguarda i soli dati dichiarati. Documenta separatamente connessione, condizioni di vendita e incentivi.

<a id="cartografia-e-riservatezza"></a>
### Cartografia e riservatezza

Per lavorare su un rilievo locale attiva **Progetto riservato**. La ricerca dell'indirizzo e gli allegati usati da Meridio restano sul PC. In **Nuovo** e nelle proprietà del sito puoi autorizzare separatamente mappe e PVGIS, revocare ciascun consenso e salvare. Il fornitore della carta riceve l'area inquadrata e lo zoom, PVGIS riceve le coordinate. Se disattivi la riservatezza del progetto tornano valide le preferenze generali, anche per la ricerca esterna dell'indirizzo.

In **File > Impostazioni > Riservatezza** controlla se il servizio è spento per tutti i progetti. Il consenso locale non lo riattiva. Verifica a parte l'accesso MCP, perché un assistente autorizzato può trasmettere dati letti dal progetto. Se mancano tessere, leggi la causa in pianta prima di cambiare sorgente in **Sfondo**. Puoi riusare i dati disponibili, scegliere un'altra cartografia oppure lavorare con **Nessuno** per togliere lo sfondo e i relativi avvisi. **Mappa sul terreno** usa in 3D la cartografia già scaricata. Controlla le quote su un rilievo indipendente.

<a id="mettere-in-scala-una-planimetria"></a>
### Mettere in scala una planimetria

Esempio di lavoro con un PDF quotato. Ti servono una lunghezza reale, un riferimento per il nord e un punto riconoscibile anche in pianta. Scegli un tratto lungo con estremi netti e tieni da parte una seconda quota, possibilmente trasversale, per il controllo. Una linea di gronda in proiezione e la lunghezza inclinata di una falda descrivono misure diverse.

1. Inquadra la zona e scegli **Sfondo > Importa un'immagine o PDF…**. Puoi usare PNG o JPEG. Del PDF viene letta la prima pagina come immagine. Se la pagina è un'altra o il lettore PDF manca, prepara un'immagine della tavola. L'inserimento centra il foglio nella vista con una larghezza iniziale provvisoria.
2. Nel menu dell'immagine usa **In scala con due punti…**. Clicca i due estremi sul foglio, anche lungo una diagonale, poi scrivi la distanza vera in metri. Il primo punto resta fermo e tutto il foglio cambia scala. Due punti coincidenti o una distanza non positiva vengono rifiutati.
3. Usa **Ruota…** per correggere l'orientamento. L'angolo positivo gira il foglio in senso antiorario attorno al centro. Con **Sposta con due punti…** indica prima il riferimento sull'immagine, poi dove deve arrivare. Fai la traslazione per ultima perché la rotazione può spostare il riferimento.
4. Regola **Trasparenza**, alterna **Mostra** e misura la seconda quota con D. Se il primo punto coincide e lo scarto aumenta allontanandoti, ricontrolla unità e angolo. Se torna una sola direzione, cerca una deformazione della scansione. La scala uniforme non corregge la prospettiva. Fermati prima del ricalco e procurati una base coerente.

L'immagine rimane nel progetto. Per controllare le linee senza il foglio basta nasconderlo. Per eliminarlo usa il comando di rimozione dell'immagine giusta. Se hai calibrato il foglio sbagliato, annulla la trasformazione prima di continuare. Le impronte già ricalcate sono oggetti indipendenti.

<a id="passo-delle-file-dal-sole"></a>
### Passo delle file dal sole

Per confrontare due ipotesi di occupazione dello stesso tetto piano, conserva edificio, ostacoli, modulo e inclinazione. In **Impianto** seleziona il sottocampo a file inclinate, apri **Passo delle file** e scegli **Dal sole**. Cambia la finestra di progetto in una sola variante. Leggi il passo calcolato e quante file intere entrano. Un passo più corto può lasciare ancora uno spazio insufficiente per una fila in più.

<a id="giorno-e-ore-del-sottocampo"></a>
#### Giorno e ore del sottocampo

Il **Predefinito del progetto** iniziale è il 21 dicembre dalle 10 alle 14 in tempo solare vero, con campioni ogni 10 minuti. Modificando giorno o ore imposti una finestra propria. **Usa per tutti i sottocampi** sostituisce il predefinito e cancella le finestre individuali in un solo passo annullabile. Se dovevi variare soltanto il tetto sud, annulla subito e modifica il solo sottocampo.

In un sito dell’Italia settentrionale, portando il giorno verso l'equinozio puoi ottenere un passo minore. Ricalcola la **Producibilità** e confronta le ombre tra le file nelle **Perdite**. La finestra serve al dimensionamento geometrico e al filtro delle ombre degli ostacoli. Non esclude ombre nelle altre ore dell'anno.

<a id="connessione-e-obblighi"></a>
### Connessione e obblighi

Nel profilo italiano apri **Connessione e obblighi**. Con la scelta automatica dalla potenza confronta il livello proposto con il preventivo di connessione. Se differiscono, registra il livello documentato. Per la **Potenza minima da rinnovabili** controlla il tipo di intervento, la natura pubblica dell'edificio, le impronte considerate e i dati regionali. Un corpo duplicato in importazione può alterare la superficie prima ancora del calcolo dei moduli.

Riporta **Potenza impegnata**, **Superficie dell'unità**, **Unità immobiliare** e condizioni di maggior rischio dai documenti pertinenti. Nelle [Verifiche](verifiche.md) leggi quali dati hanno determinato l'esito sul progettista e quali sono presunti perché mancanti. Una nota prudenziale in assenza di dati richiede un riscontro prima di trasferirla in relazione.
<a id="gli-edifici"></a>
## Gli edifici

Per ricalcare un'officina obliqua rispetto al nord, scegli **Edificio** (B). Clicca in successione gli spigoli esterni, compresi quelli rientranti. Guarda lunghezza, direzione e area mentre procedi. Chiudi sul primo punto o usa **Chiudi il contorno** dal menu destro dopo almeno tre vertici. Backspace ritira l'ultimo punto, Esc abbandona il disegno. Se un lato taglia il cortile, torna all'ultimo vertice certo prima di chiudere. Verifica l'impronta selezionata e il volume nel 3D.

Per una campata rettangolare attiva **Rettangolo con tre clic** (R) nello strumento di disegno. Il primo clic fissa un angolo, il secondo stabilisce il lato di riferimento, il terzo la profondità e da quale parte costruire. Se conosci la lunghezza, punta nella direzione voluta, scrivi la misura e premi Invio. Non usare il terzo clic per ritoccare la direzione del primo lato. Torna indietro e correggi quel lato.

<a id="guide-e-misure-di-controllo"></a>
### Guide e misure di controllo

Nel gruppo **Precisione** usa F3 per gli agganci e F8 per l'ortogonalità. Prima del primo lato gli assi sono est e nord. Dopo, l'ortogonalità segue il lato iniziale. Segui le guide polari, i prolungamenti, le parallele, le perpendicolari e le intersezioni. Maiusc mantiene la direzione e Ctrl libera il puntatore. Se più riferimenti sono vicini, durante la misura usa Maiusc e tasto destro e scegli per il prossimo punto, per esempio **Punto medio**. Verifica il simbolo prima del clic. Per lavorare lungo una facciata obliqua premi A, **Allinea la vista a un lato…**, e clicca il lato evidenziato. N riporta il nord in alto. L'edificio conserva l'orientamento. Per riscontrare un caposaldo, apri **Coordinate di questo punto** con il tasto destro sul punto e copia la lettura locale, UTM, geografica o decimale per GIS. Confronta dati nello stesso sistema.

Con **Misura** (D) in modalità **Distanza** clicca un angolo e termina con doppio clic all'altro. Per misurare un percorso attorno a un locale tecnico clicca anche le svolte e premi Invio. Leggi i tratti e il totale in fondo. In pianta, tornando al primo punto chiudi il poligono e leggi l'area. Per un dislivello scegli **Altezza** in 3D, indica il piede e risali sulla verticale vincolata. Confronta estremi agganciati. Un punto libero sulla falda può dare una misura approssimata.

Puoi iniziare in pianta e terminare in 3D. Distingui la proiezione dalla lunghezza in falda. Il tratto sottile ha un alone per restare visibile sul fondo. Il testo segue la linea e in 3D si dispone sulla parte visibile, se basta. Se scompare dietro un solido, cambia vista. Torna a **Seleziona** per cliccare la quota, aggiungi altre misure con Maiusc e clic, copia con Ctrl+C o togli con Canc. Con il righello ancora attivo il clic aggiunge un punto. **Togli tutte le misure** libera il disegno. Annota quelle utili prima di chiudere perché non si salvano nel progetto.

<a id="tetto"></a>
### Tetto

Scegli l'edificio, imposta **Altezza di gronda** e apri **Tetto > Tipo**. Per una copertura **Piana** scrivi l'altezza del parapetto solo se corre lungo tutto il bordo a quella quota. Il parapetto proietta ombra sulle file interne. Per un rialzo limitato a un solo lato costruisci un ostacolo con la sua estensione reale. Controlla in sezione che la quota si riferisca alla superficie finita.

Per una tettoia **A una falda** usa **Scegli in pianta** e clicca il lato basso. In **Copertura** controlla il materiale e la pendenza proposta per tegole, coppi, lamiera o pannelli. Scrivi la **Pendenza** rilevata in gradi o in percentuale nel campo corrispondente. Controlla in sezione la quota ottenuta sul lato alto. Controlla l'opzione che mantiene la quota del colmo al cambio di pendenza. Con il colmo fisso si muove la gronda, con la gronda fissa varia il colmo. Se lo scarico risulta sul lato opposto, ricontrolla il lato basso.

Per un edificio a L seleziona **A due falde** e passa il puntatore sul fabbricato per vedere i colmi in pianta. Controlla le testate proposte alle estremità dei bracci. Con **A padiglione** parti invece senza testate. Ogni **Gronda** genera una falda della stessa pendenza, ogni **Testata** prolunga il muro fino al tetto. Alterna i due stati sul lato numerato o con **Scegli in pianta**. Se conosci il punto alto, scrivi la **Quota del colmo** e leggi la pendenza ricavata. Guarda dove convergono displuvi e compluvi. Vicino a una rientranza una testata impossibile resta gronda e il pannello lo segnala. Se il contorno si intreccia, correggilo prima di giudicare il tetto rimasto piano.

Nei progetti anteriori al formato 9 con impronte irregolari, controlla l'avviso all'apertura. La copertura ora segue il contorno e l'assegnazione iniziale di ciascun sottocampo dipende dalla falda sotto il centro. Verifica le due estremità delle file lunghe.

<a id="colmi-decentrati-e-falde-libere"></a>
### Colmi decentrati e falde libere

Per due versanti di profondità diversa usa **Colmo** (C nel menu di **Falda**). Clicca l'inizio nell'edificio, indica la quota sopra la gronda e traccia il colmo dove lo riporta la sezione. Il triangolo a metà lato e la perpendicolare tratteggiata aiutano per un colmo centrato. Per decentrarlo aggancia invece il riferimento rilevato. Su una L indica anche la piega, poi termina con Invio. Se i tratti non determinano le falde, correggi l'ultimo punto con Backspace o costruisci i piani singolarmente.

Per una copertura a gradoni scegli **Falde disegnate a mano**. Con **Falda** (P) chiudi ciascun contorno dentro l'edificio. Imposta per ognuno la gronda, la quota e la pendenza oppure il colmo. Confronta la profondità indicata con la distanza trasversale rilevata. **Scambia gronda e colmo** corregge un piano rivolto dalla parte sbagliata. Se due falde devono incontrarsi attiva **Unisci le falde in un solo tetto** e verifica le quote risolte sul bordo comune. Per un vero salto di quota tieni separati i piani che non devono raccordarsi.

Con **Seleziona** scegli l'edificio e trascina un punto del colmo in pianta. Per cambiarne la quota clicca il vertice in 3D oppure trascinalo in verticale. La quota accompagna il gesto e la pianta mostra il tratteggio di anteprima. Con Ctrl o Maiusc seleziona più vertici. Una quota assoluta li porta allo stesso livello, un valore con segno conserva i dislivelli applicando lo stesso incremento. Se volevi alzare un colmo già inclinato e lo ritrovi orizzontale, annulla e usa l'incremento.

La prima modifica diretta di un colmo automatico può convertirlo in falde manuali unite. Se i vertici non sono complanari, controlla quante parti segnala il pannello e su quale si posa il sottocampo. Su una copertura piana lo spostamento di un angolo può inclinare l'intero piano. **Rimetti in piano** riporta i vertici alla gronda. Per articolare il tetto usa **Rendi a falde** dal menu contestuale. Se i vertici non compaiono, disattiva il riquadro di sezione.

Se due spigoli devono condividere l'estremità, apri il menu sul vertice da conservare, scegli **Unisci con…** e indica il secondo. Il secondo raggiunge il primo in pianta e in quota. **Stacca** conserva la posizione e consente di modificare i vertici separatamente. Se la nuova quota ha piegato una falda e il rilievo conferma un solo piano, **Riporta su un piano** elimina le quote individuali della parte piegata. Controlla gronda e pendenza risultanti. Per una traslazione verticale uniforme combina **Scegli tutti i vertici** e **Alza o abbassa di…**.

<a id="schiene-dasino-e-locali-tecnici"></a>
### Schiene d'asino e locali tecnici

Su un capannone con corsie ripetute scegli **Schiene d'asino**. Imposta **Colmo delle fasce** e **Direzione delle fasce** rispetto al nord. Per ricavare la direzione dal rilievo usa **Traccia in pianta** e clicca due punti lungo la stessa corsia. Inserisci larghezza e pendenza della fascia, larghezza del canale e profondità sotto i bordi adiacenti. Usa **Scorrimento del disegno** per far coincidere il primo canale con il rilievo. Se il primo corrisponde e l'ultimo diverge, correggi le larghezze o la direzione. Ogni fascia genera due falde, ogni canale una. Controlla il conteggio e i tagli ai bordi prima di creare aree in serie.

Per una centrale sulla terrazza disegna con B un secondo edificio interamente dentro il primo. Meridiana crea un locale tecnico. Controlla **Poggia su**, **Quota di base** e gronda, in particolare su una falda inclinata. Muovendo il fabbricato il locale lo segue e la sua impronta sottrae spazio ai moduli sottostanti. **Parte di** serve invece a raggruppare corpi sotto lo stesso nome e gli stessi dati antincendio. Se la centrale sembra partire dal terreno, correggi l'appoggio e controlla che il contorno non sporga.

<a id="edificio-da-modello"></a>
### Edificio da modello

In **Disegna > Edificio da modello…**, disponibile anche da **Modello**, scegli rettangolo, L, T, U o trapezio. Per un deposito a U imposta le dimensioni esterne e la rientranza guardando l'anteprima. Regola la rotazione finché l'apertura del cortile è rivolta dalla parte corretta. Premi **Mettilo in pianta** e clicca dove deve stare l'angolo sud-ovest. Verifica larghezza del cortile e lunghezza dei bracci in **Lati**. Per un'apertura asimmetrica correggi il singolo lato prima di impostare il tetto.

<a id="dal-modello-dellarchitetto-ifc"></a>
### Dal modello dell'architetto (IFC)

Apri **File > Importa un modello IFC…** o **Da IFC** dal menu di **Edificio**. Per un complesso con officina, passerelle e impianti prepara il file `.ifc` o `.ifczip` IFC2X3 o IFC4, una pianta di riferimento, il nord e almeno una quota certa. Segui la lettura nella barra delle attività. Puoi annullarla. Se il processo si ferma per tempo o memoria, chiedi un'esportazione ridotta con coperture, strutture e ostacoli rilevanti. Un file di soli impianti può non fornire alcun edificio. Se ricevi un `.rvt`, la finestra può identificare la versione Revit e indicare come ottenere un IFC. Non legge direttamente la geometria Revit.

1. Leggi il riepilogo di corpi, piani di copertura, ostacoli, approssimazioni e parti omesse. In assenza di tetti il lettore può ricostruire dai solai o dalle pareti. Confronta l'altezza risultante con la sezione. Un solaio interno scambiato per terrazza altererebbe tutte le quote successive.
2. Se mancano riferimenti geometrici STEP, identifica le parti escluse dalla lettura. Se la geometria non è visualizzabile, l'anteprima spiega il problema e blocca l'importazione. Anche quando puoi continuare, sospendi la posa sulla superficie interessata finché non hai verificato i vuoti.
3. Per il primo esame scegli solo le coperture e ciò che vi poggia. Per seguire macchinari complessi scegli un corpo per gruppo, oppure un corpo per elemento quando devi distinguere ostacoli vicini. Filtra edificio, impianti o insieme completo. Se disponibili, limita i piani e trascina un rettangolo sull'anteprima per isolare la zona interessata. Controlla anche gli oggetti senza piano assegnato.
4. Per le ombre scegli fra i contorni con le loro altezze, la geometria sopra i moduli entro le distanze offerte e l'intero modello. Una pensilina sporgente o una macchina sospesa può lasciare passare luce sotto di sé. Valuta se il contorno pieno rappresenta il caso. Il modello completo richiede più calcolo. Controlla separatamente la visualizzazione del terreno, specialmente se un'estensione molto ampia rimpicciolisce l'edificio nell'inquadratura.

<a id="posizionare-e-controllare-un-ifc"></a>
### Posizionare e controllare un IFC

In **Dove vanno gli edifici**, se il file è georiferito confronta la posizione proposta con il sito. Puoi mantenere il sito e usare le coordinate del modello o, quando offerto, portare il sito sul modello. In caso di discordanza fra conversione cartografica e **TrueNorth** confronta l'asse Y del file con il nord del rilievo prima di scegliere. Un indirizzo o coordinate di esempio nel modello non sono un riscontro. Senza riferimenti attendibili usa l'origine del sito o il posizionamento a mano.

Premi **Aggiungi il modello**. Se hai scelto il posizionamento a mano, segui in pianta il contorno di anteprima. Avvicinalo a un angolo noto, usa Ctrl per evitare agganci indesiderati e R o Maiusc con la rotella per orientarlo. Per una collocazione numerica premi C e verifica il sistema scelto fra UTM, latitudine e longitudine o coordinate locali. Se la distanza indicata è eccessiva ricontrolla sistema, unità e origine. Clicca per posare o premi Esc per rinunciare. Con l'anteprima rossa per sovrapposizione valuta se stai sostituendo un rilievo preliminare, affiancando un corpo o conservando davvero entrambi. Nel dubbio torna al posizionamento.

Dopo l'inserimento controlla due angoli distanti, gronde, parapetti, quote di base e terreno al piede dell'edificio. Verifica interrati e quote assolute rispetto allo zero ricostruito. Aspetta la geometria dettagliata in 3D. I piani di appoggio e gli ostacoli derivati possono restare nascosti sotto la geometria originale per evitare doppioni visivi. Controlla comunque le esclusioni in pianta e le aree ausiliarie inizialmente vuote. Ctrl+Z ritira l'importazione in un passo.

Nell'albero rinomina il modello importato con F2. Se manca un corpo nell'elenco principale, espandi **Altri corpi** prima di ripetere l'importazione. Se un complesso è arrivato in molti corpi, **I corpi del modello sono un edificio** li raggruppa sotto quello selezionato. Per correggere solo un corpo controlla prima **Si sposta con il modello importato**. Togli la spunta per svincolare il movimento e verifica l'allineamento dopo lo spostamento. Prima di restituire il lavoro con **File > Esporta il modello in IFC4…** distingui modello completo, solo impianto e aggiunta al file di origine quando disponibile. Conserva l'originale. Controlla sistema di coordinate, identificativi dei moduli e stringhe. I piani ausiliari sono riferimenti virtuali e le proprietà esportate non creano automaticamente famiglie native del software BIM.

Per identificare una macchina sospesa che sembra toccare la copertura, attiva **Proprietà IFC** nella barra 3D quando è disponibile la geometria del modello. Clicca la macchina e confronta titolo e proprietà con l'elemento atteso. Se selezioni il rivestimento davanti, sposta il taglio o cambia il punto di osservazione. Esc libera la selezione. Disattiva l'ispezione per tornare alla modifica degli oggetti di progetto. Se il pannello richiede una nuova lettura, recupera il file di origine prima di attribuire proprietà all'elemento.

<a id="riprendere-un-progetto-pvsyst"></a>
### Riprendere un progetto PVsyst

Riunisci il progetto `.PRJ` e i file delle varianti, per esempio `.VC0` e `.VC1`, nella stessa cartella. Con **File > Importa un progetto PVsyst…** (Ctrl+I) scegli il progetto e verifica le varianti selezionate. Se l'elenco è vuoto controlla nomi e cartella. Premi **Leggi le varianti**. Dopo ogni cambio della selezione ripeti la lettura. Confronta nel riepilogo sito, orientamenti, campi e componenti con la variante da riprendere. Esamina dati letti, approssimati, non importati e mancanti prima di usare **Crea il progetto**. Controlla in pianta l'eventuale scena, poi numero di moduli, inverter e perdite. Per acquisire solo una scheda usa il [catalogo](2-impianto.md#il-catalogo-dei-prodotti).

<a id="lati"></a>
### Lati

Per allungare un corpo rettangolare seleziona il contorno e modifica la lunghezza in **Lati** o fai doppio clic sulla quota in pianta. Si spostano l'estremo del lato e la parte seguente. Per arretrare invece tutta la facciata trascina il lato parallelamente a se stesso, scrivi lo spostamento e conferma con Invio. Verifica gli angoli adiacenti. Se il contorno sparirebbe o si incrocerebbe, riduci lo spostamento o modifica prima il vertice che lo impedisce.

Per aggiungere una rientranza apri il menu destro sul lato e scegli **Aggiungi vertici su questo lato**. Inseriscine uno nel punto indicato o suddividi il lato in due, tre o quattro parti uguali. Trascina i vertici verso i riferimenti del rilievo, con Ctrl per liberarli. Dopo un ricalco usa **Squadra gli angoli** (Q) sugli angoli vicini al retto. Controlla la diagonale e gli smussi intenzionali. Se la squadratura li ha alterati, annulla e correggi i soli punti interessati.

<a id="spostare-e-ruotare"></a>
### Spostare e ruotare

Con **Sposta** (M) prendi l'oggetto selezionato o clicca quello da muovere. Indica un punto base e la sua destinazione. Guarda l'anteprima prima del secondo clic. Per traslare lungo una direzione punta, digita la distanza e premi Invio. Tab passa alla direzione dal nord. Puoi anche inserire le componenti est e nord separate dal carattere punto e virgola. Il passo ordinario è un metro, Ctrl consente lo spostamento libero. Per piccoli aggiustamenti le frecce muovono di 10 cm, con Maiusc di un metro e con Ctrl di un centimetro, secondo lo schermo anche a pianta ruotata.

Dentro **Sposta**, premi R per **Ruota**. Senza punto base ruoti attorno al centro, altrimenti attorno al punto fissato. Muovi il puntatore a passi di 5°, usa Ctrl per la regolazione fine, Maiusc per quarti di giro o scrivi l'angolo. Fuori dal comando R torna al rettangolo. Puoi trascinare la maniglia centrale per spostare e quella sul lato più a nord per ruotare. In 3D usa le frecce Est e Nord, la presa XY o l'anello. Digitando una cifra apri il campo vicino alla presa. Esc annulla l'anteprima, poi esce dallo strumento.

Per copiare tieni Alt al clic finale o al rilascio, anche in 3D. In pianta puoi premere C durante lo spostamento. Controlla nell'albero che l'originale sia rimasto e che la copia contenga ciò che ti serve. Un edificio spostato porta con sé falde libere, esclusioni e sottocampi. Verifica le altre varianti. Un sottocampo ruota sul piano della falda anche in pianta e il suo azimut esplicito segue la rotazione. Se uscirebbe dalla falda, cambia centro o riduci l'angolo.

Per replicare una disposizione sull'altra falda usa **Copia** e **Incolla** dal menu destro del sottocampo. Segui l'anteprima, controlla il nome del supporto e clicca la destinazione. Esc rinuncia alla posa. Su un piano simile puoi ritrovare le file manuali, mentre una diversa inclinazione può richiedere una nuova disposizione. Le stringhe non vengono copiate. Se parte dell'area uscirebbe dal tetto, rientra con tutto il contorno prima di confermare. Per trasferire l'originale usa **Taglia** e controlla i collegamenti rimasti nella zona di partenza.

<a id="prevenzione-incendi"></a>
### Prevenzione incendi

Nel profilo italiano compila **Prevenzione incendi** sull'edificio cui si riferisce l'attività. Cerca per numero o parola, per esempio «autorimesse». Confronta la descrizione, la soglia e la pagina mostrate con la pratica. Meridiana attiva la casella di assoggettamento e rende disponibili le voci pertinenti di **Categoria**, scegliendo direttamente quella unica. Quando le alternative sono più di una servono i dati dell'attività. **Nessuna attività soggetta** cancella anche la categoria. Nei progetti anteriori al formato 24 **Soggetta, attività non specificata** conserva la spunta da completare.

Controlla nelle **Verifiche** le note per la relazione e in pianta i margini, i gruppi, i corridoi e lo spazio attorno ad aperture e impianti. Distingui la posa sopra la copertura da quella integrata. Il menu del tetto permette di aggiungere le fasce VVF come ostacoli sulla sola copertura o su tutte quelle interessate. Verifica prima l'ambito, poi le esclusioni create. **Solaio di copertura resistente al fuoco** registra il dato dichiarato. Le pareti di compartimento sottostanti non compaiono automaticamente. Se occorre riservare una fascia, riportala dall'elaborato con un'esclusione esplicita. Sezionamento, segnaletica e documentazione richiedono riscontri esterni al disegno.

<a id="controllo-in-3d-e-sezioni"></a>
### Controllo in 3D e sezioni

Per esaminare una passerella sopra una fila apri **File > Impostazioni > Navigazione** e leggi i gesti dello stile attivo. Con lo stile CAD trascina col centrale per traslare e usa centrale e sinistro per orbitare. Usa la rotella per avvicinarti. Clicca una faccia del cubo per una vista frontale, uno spigolo o un angolo per una vista obliqua. Il passaggio evidenzia la zona senza coprirne il nome. Il doppio clic adatta il disegno.

Fra i comandi della barra accanto al cubo trovi nell'ordine **Vai alla vista Home**, **Proiezione parallela**, **Inquadra il disegno** e **Imposta questa vista come Home**, poi sezione e zoom. Salva un'inquadratura obliqua con la puntina per ritrovarla con Home. Attiva la proiezione parallela per confrontare gli allineamenti, controllando che il pulsante resti premuto. Se la vista è stretta cerca la barra sotto il cubo e scorri orizzontalmente.

Attiva **Riquadro di sezione** dalla barra o con Ctrl+Maiusc+X. Avvicina le facce con le sei maniglie finché il taglio attraversa passerella e moduli. Se una maniglia è attenuata, orbita per riprenderla. Per seguire una campata obliqua attiva la rotazione del riquadro e trascina nella vista. Prima del trascinamento scegli l'asse con X, Y o Z. Se conosci l'angolo, scrivilo e premi Invio. **Guarda la sezione** orienta la vista sul taglio e **Torna alla vista precedente** recupera l'inquadratura.

Con la geometria IFC visibile scegli **Allinea a spigolo o faccia**. Per un prospetto seleziona la faccia e verifica il lato proposto in anteprima. Con **Appoggia al punto** porta il taglio sulla superficie, con **Solo orienta** cambia la direzione senza richiedere l'appoggio. Per seguire una trave scegli lo spigolo e l'asse. Se il verso è errato usa **Inverti**. Conferma la posizione e verifica le maniglie sui nuovi assi. Con il riquadro attivo nella vista 3D, Ctrl+Z e Ctrl+Y agiscono sulla cronologia del taglio.

Esc annulla il gesto in corso. **Ripristina riquadro di sezione** (Ctrl+Maiusc+Y) recupera limiti e orientamento iniziali. Disattiva il taglio per rivedere terreno, edifici, geometria IFC, moduli e mappa interi. Se un ostacolo manca solo in sezione, controlla il taglio prima di ridisegnarlo.

<a id="pensiline-per-parcheggi"></a>
### Pensiline per parcheggi

In **Disegna > Pensilina per parcheggio…** parti dalle dimensioni dello stallo e dai posti per fila. Scegli una fila con una falda per una fascia lungo il confine, due file contrapposte per un'isola centrale. Imposta altezza libera, pendenza e rotazione. Confronta i pilastri a sbalzo su una fila con quelli su due linee e imposta i pilastri per fila o controlla la proposta. Verifica in anteprima il lato di accesso e in 3D la posizione di travi e pilastri rispetto alla viabilità.

Se la maglia dei pannelli è nota usa **Inserisci moduli** e scegli il prodotto, l'orientamento e le file. Se la griglia supera lo spazio entro i margini riduci le file o cambia orientamento. Per fissare prima gli ingombri lascia la sola struttura, posizionala in pianta e passa a **Impianto**. Clic destro sulla pensilina in pianta o in 3D, **Moduli su pensilina…**, controlla il nome e scegli **Lungo la falda** o **Di traverso**. Imposta distanza fra moduli, sporgenza **Oltre la struttura** e **Bordo libero** e conferma. Esamina il sottocampo su ciascuna falda e le due esposizioni prima di proporre le stringhe. Travi e pilastri partecipano alle ombre e alla rappresentazione in relazione e in IFC. Il dimensionamento strutturale resta esterno.

<a id="terreno-e-tavoli-fissi"></a>
### Terreno e tavoli fissi

Per un lotto libero distingui il perimetro da riempire da una sequenza di strutture già definita. Nel primo caso disegna un'area a terra in **Impianto** e scegli [il montaggio](#montaggio). Nel secondo apri **Disegna > Tavoli fissi a terra…**. Parti da un tavolo, usa **Scegli modulo…**, imposta orientamento, moduli per fila, file lungo la pendenza e giunti. Verifica larghezza e profondità in anteprima. Cambiare l'orientamento scambia i lati utili e può far uscire l'ultima tavola dal lotto.

Clicca la quota del bordo basso per traslare verticalmente tutto il tavolo. Scrivi invece la quota alta per mantenere fermo il bordo basso e cambiare pendenza. Imposta l'azimut e porta **Numero di tavoli** oltre uno per attivare **Passo delle file**. Se aggiungendo file i tavoli si sovrappongono, leggi il minimo indicato e aumenta il passo. L'immagine in attesa della correzione è l'ultima valida. Decidi con **Inserisci moduli** se includerli, conferma e colloca il gruppo.

Per una revisione seleziona il gruppo e usa **Modifica tavoli fissi a terra…**. Controlla numero e passo conservati anche nei gruppi precedenti, poi i due estremi della nuova impronta e la quota inferiore. Su terreno in pendenza confronta più sezioni con le quote del rilievo. La visualizzazione del terreno IFC non garantisce che una serie regolare si adatti a ogni dislivello. Se le sezioni richiedono quote diverse, tratta i tratti separatamente e verifica fuori dal programma fondazioni e raccordi.

<a id="il-sottocampo"></a>
## Il sottocampo

Un sottocampo lega il modello di modulo e le file a una superficie. In **Impianto** decidi prima se vuoi conservare un contorno disponibile oppure fissare direttamente la griglia. Senza selezione, imposta la **Posa predefinita** per i prossimi sottocampi. Per riprendere una soluzione esistente seleziona il sottocampo campione e usa **Usa come predefinite**. Controlla il primo nuovo inserimento, in particolare se passi da tetto a terreno.

1. Per occupare una porzione precisa usa **Posa** (S). Disegna il contorno dove devono stare i moduli e controlla l'anteprima prima di chiudere. Il contorno finale aderisce ai moduli posati. Se riparti dentro un'area esistente puoi aggiungervi moduli ereditandone il prodotto e il montaggio. Quando il gesto unirebbe due aree distinte, accorcialo e lavora su una per volta.
2. Per studiare alternative apri il menu di **Posa** o il menu destro del tetto e scegli **Area con posa automatica**. Chiudi il perimetro vuoto, selezionalo e imposta modulo, montaggio, margini ed eventuale potenza. Premi **Riempi**. Con **Svuota** togli la posa conservando il perimetro. Se l'area automatica contiene posti rimossi a mano, **Riempi** può ripristinarli. Se è già piena leggi il motivo accanto al comando disattivato.
3. Per un padiglione usa **Un sottocampo per ogni falda** dal menu del tetto. Controlla le superfici triangolari, dove può non entrare una tavola intera. Se un'area attraversa due versanti, confronta la falda indicata con la sezione e usa **Dividi sul colmo** quando disponibile. Controlla entrambe le parti e i relativi orientamenti. Usa **Separa dal gruppo** se disponibile prima di muovere da solo il sottocampo.

Per più aree vuote raccolte nella stessa voce di verifica, esamina l'elenco prima di usare **Riempi tutti**. Un solo Ctrl+Z annulla l'intero riempimento. Aspetta che scompaia l'avviso di posa in aggiornamento. I valori mostrati nel frattempo possono riferirsi al disegno precedente. Leggi moduli, potenza Po,cc, azimut e inclinazione, poi passo, luce libera, angolo limite e gruppi ove presenti. Se mancano moduli controlla prima lo spazio utile e poi [le esclusioni](#le-esclusioni).

<a id="piano-di-posa-ausiliario"></a>
### Piano di posa ausiliario

Su una superficie IFC il bordo può essere corretto ma il piano ricostruito può non coincidere con le staffe. Individua l'area ausiliaria segnalata all'importazione oppure scegli un sottocampo esistente. In **Piano di posa ausiliario** attiva **Usa un piano di posa indipendente**. Inserisci quota al centro dell'area, inclinazione e azimut del piano rispetto a sud, positivo verso ovest. Una quota misurata sul bordo basso non coincide con quella centrale. Ricavala dalla sezione prima di inserirla.

Riempi l'area se è vuota e confronta in sezione le distanze ai due bordi. Se un lato penetra nella copertura, verifica segno dell'azimut, pendenza e riferimento verticale. Il piano segue traslazione e rotazione del sottocampo. Disattivandolo tornano validi edificio e falda originari, mentre i parametri restano memorizzati. Il modello ricevuto rimane invariato.

<a id="le-file-a-mano"></a>
### Le file a mano

Per completare una striscia stretta usa **Fila di moduli** (L). Clicca l'inizio del bordo anteriore e poi la fine o scrivi la lunghezza e premi Invio. Controlla da che parte si sviluppa la fila. Il tratto può essere percorso al contrario. Dentro una posa esistente la fila usa modulo e montaggio del sottocampo. Alla prima posa controlla i predefiniti. Una fila rossa può restare disegnata anche sopra un lucernario. Annulla o accorciala e verifica lo spazio su entrambi i lati.

Per affiancare un altro prodotto scegli **Fila > Fila in una nuova area**. Imposta modulo e montaggio per le nuove aree e parti su spazio libero accanto alla prima. Controlla nell'albero che i sottocampi siano distinti. Se il nuovo tratto si aggrega al precedente, annulla e riparti più lontano con il comando per la nuova area. La prima resta al suo posto.

Un clic sceglie il modulo, un altro sullo stesso modulo sceglie la fila. In alternativa usa **Seleziona la fila** dal menu destro. Trascina il quadrato terminale per allungarla o accorciarla, oppure usa il comando corrispondente del menu. Spostala con M anche in 3D e verifica che resti nell'area. **Aggiungi una fila in coda** la aggiunge dietro l'ultima al passo previsto. Prima di Canc leggi la selezione, perché togliere la fila elimina tutti i suoi posti.

La prima modifica manuale delle file conserva la disposizione raggiunta. Cambiare il passo successivamente non riallinea da solo le file. Le **Verifiche** segnalano interferenze, margini, ombre e, dove applicabili, gruppi e corridoi. **Riposa in automatico** chiede conferma perché ricostruisce le file. Le rimozioni puntuali restano dove trovano una posizione corrispondente. Se perdi una correzione necessaria usa Ctrl+Z. Al cambio di modello con dimensioni vicine il programma può adattare le file. Se propone la scelta fra adattamento e nuova posa, verifica quale conserva l'allineamento al vincolo reale.

<a id="correggere-singoli-moduli"></a>
### Correggere singoli moduli

Per liberare l'accesso a una botola seleziona i moduli con Maiusc e clic. Ctrl e clic alterna l'inclusione di un modulo. Trascina da sinistra a destra per prendere solo gli oggetti interamente compresi, da destra a sinistra per includere anche quelli toccati. Per seguire il bordo irregolare di una botola tieni premuto il tasto sinistro prima di trascinare a mano libera. Il tratto iniziale determina la regola di selezione. Per passare dai pannelli alle file usa **Seleziona le loro file** nel menu destro. Verifica il conteggio e premi Canc una volta. Nel menu destro distingui la rimozione dei moduli dall'eliminazione dell'intero sottocampo. Per recuperare un posto apri il menu sul vuoto e usa **Aggiungi un modulo qui**. Anche oltre la fine di una fila corta il comando aggiunge un solo modulo, se c'è spazio nell'area.

Per girare un singolo pannello vicino a un comignolo usa **Esplodi la fila**. **Esplodi le file** estende l'operazione al sottocampo. I posti diventano file indipendenti. Su un posto con un solo modulo usa il doppio clic o la rotazione di 90° e spostalo. Per pile e coppie verifica prima che cosa comprende il posto. Gli identificativi conservano i riferimenti di stringhe e rimozioni dove possibile. Controlla comunque il percorso elettrico dopo una modifica geometrica, specialmente se hai tolto un modulo intermedio.

<a id="montaggio"></a>
### Montaggio

Prima di cambiare **Montaggio** su un impianto già cablato usa **File > Salva come nuova revisione** e controlla la superficie. La proposta distingue terreno, tetto piano e falda inclinata. Nei predefiniti **Tetto piano fino a** governa la proposta iniziale, mentre **Falda più ripida per file inclinate ed est-ovest** limita le scelte ammesse. Se il montaggio atteso manca, verifica il piano selezionato e la pendenza misurata prima di intervenire sui predefiniti. Una facciata verticale non ha un editor di posa in elevazione.

- **Complanare alla falda**. Su una falda in lamiera scegli l'orientamento verticale o orizzontale, riempi e confronta la discesa in sezione con la gronda. La superficie determina il piano dei moduli. Per correggere una discesa invertita controlla prima il tetto.
- **Integrato nella copertura (BIPV)**. Per un tratto che sostituisce il manto delimita l'area interessata e scegli il montaggio integrato. Controlla giunti e file a filo e leggi le verifiche dedicate. Registra separatamente i tratti sovrapposti al manto, anche se hanno la stessa pendenza.
- **File inclinate, ancorate**. Su un lastrico scegli inclinazione dei moduli e azimut. Per un valore esplicito disattiva **Automatico** e leggi il verso del campo, da sud positivo verso ovest. Imposta il passo e confronta in sezione bordo alto e fila successiva. Se la fila punta altrove, verifica di non avere inserito una direzione misurata dal nord.
- **File inclinate, zavorrate**. Mantieni la stessa geometria per confrontare la soluzione zavorrata. Verifica ingombri, ombre e avviso sul trattenimento dei moduli nelle **Verifiche**. Il disegno non dimensiona le zavorre e non verifica il solaio.
- **Coppie est-ovest**. Su un tetto compatibile o a terra scegli il montaggio prima di usare **Riempi** o **Fila di moduli**. Verifica le due frecce in discesa dal colmo, la luce tra le coppie e il margine di entrambe le metà. Il calcolo usa lo spazio al colmo e il passaggio tra coppie. Per correggere una fila singola esistente cambia prima il montaggio del sottocampo. Nella proposta elettrica controlla le due esposizioni separate.
- **File a terra**. Delimita il lotto fuori dalle impronte, controlla il riferimento a terra e orienta la prima fila. Introduci le interruzioni tra tavole e verifica il passo sul tratto più stretto. Se il programma propone un montaggio da tetto, cerca un edificio sotto l'area. Per strutture quotate usa i [tavoli fissi](#terreno-e-tavoli-fissi).
- **Pensilina o carport**. Parti dalla [struttura](#pensiline-per-parcheggi), verifica il piano di ciascuna fila di posti e controlla che i moduli seguano il supporto. Per cambiare la capienza del parcheggio correggi prima gli stalli, poi verifica di nuovo le file a filo.

<a id="moduli-per-tavola-in-altezza"></a>
### Moduli per tavola, in altezza

Per una tavola 2V scegli moduli verticali e imposta due in **Moduli per tavola, in altezza**. La misura si sviluppa trasversalmente alla fila, lungo il piano dei moduli. Regola il giunto lungo la pendenza. Confronta la sezione prima e dopo, perché cambiano sia la profondità sia il dislivello e può crescere il passo dal sole.

Con **Moduli per tavola, in lunghezza** dividi invece la fila in gruppi ripetuti. Zero mantiene file continue. Inserisci il distacco **Tra le tavole** e verifica l'ultima tavola prima di un ostacolo. Se manca un gruppo intero, controlla lo spazio per il gruppo completo, inclusi i giunti. Una singola posizione residua può non bastare.

<a id="la-posa-dei-moduli"></a>
### La posa dei moduli

Nella sezione **Posa dei moduli** confronta gli allineamenti su un'area automatica trapezoidale. Con **Allineati**, scelta iniziale, le file condividono una griglia e l'origine favorisce il numero di moduli. Guarda le colonne lungo il bordo obliquo. Con **Sfalsati di mezzo modulo** una fila può recuperare spazio traslando di mezzo modulo rispetto alla vicina. Con **Liberi** ogni fila sfrutta il proprio intervallo e può distanziarsi oltre il passo. Confronta le estremità delle file e la continuità dei passaggi, oltre al totale.

Un vecchio sottocampo **Come salvato** conserva la disposizione finché non cambi modalità. Controlla le posizioni tolte a mano, che restano escluse dove il nuovo reticolo ripropone il modulo. Se l'allineamento non è modificabile verifica se le file sono manuali prima di decidere se rifare la posa.

<a id="potenza-richiesta"></a>
#### Potenza richiesta

Imposta **Potenza richiesta** in kWp per avvicinarti a un obiettivo, anche superandolo. Per esempio, con 45 kWp e moduli da 475 W il quoziente è circa 94,7. Con spazio sufficiente e posti singoli il valore più vicino è 95 moduli, pari a 45,13 kWp arrotondati. A parità di scarto prevale il valore inferiore. Se il progetto impone un massimo inderogabile controlla il risultato e riduci l'obiettivo quando necessario. Zero usa lo spazio disponibile.

Scegli da dove prendere le file. Puoi procedere dalla gronda o dal colmo per lasciare libero il lato opposto. L'opzione che privilegia le file meno in ombra confronta gruppi contigui, con l'ultima fila anche parziale, e a parità parte dal davanti. Stima le ombre degli ostacoli nella finestra di progetto e nella stessa giornata estesa di due ore per lato. Verifica poi l'anno in **Producibilità**. Tavole e moduli di uno stesso posto restano insieme. Le rimozioni manuali non contano. Se lo spazio manca leggi la capacità massima e quanti moduli mancano.

<a id="distanze-e-margini"></a>
### Distanze e margini

Apri **Distanze e margini** e identifica i due estremi della distanza da modificare. I valori iniziali ordinari sono 2 cm tra moduli, 2 cm tra file a filo, 0,5 m dal bordo dell'area e 0,3 m tra tavole. Verifica quelli effettivi del sottocampo, perché i predefiniti del progetto possono essere diversi. Se il profilo applica fasce o corridoi aggiuntivi, controlla [Prevenzione incendi](#prevenzione-incendi) prima di ridurre il margine.

<a id="dal-bordo-dellarea"></a>
#### Dal bordo dell'area

**Dal bordo dell'area** riserva spazio all'interno del poligono disponibile. **Dal perimetro della copertura** si riferisce invece al limite del tetto. Per due sottocampi affiancati controlla separatamente il confine interno e la distanza dal cornicione. Se hai disegnato direttamente i moduli, il contorno coincide con la griglia e il margine interno non agisce. Se il distacco dal perimetro esaurisce l'area, ricontrolla sagoma e unità prima di cambiare il vincolo.

<a id="tra-le-file"></a>
#### Tra le file

Sui montaggi a filo **Tra le file** è il vuoto tra file successive. Distinguilo dal giunto tra moduli della stessa tavola. Su file manuali le distanze fra moduli e fra file possono muovere i moduli selezionati oppure tutti se non ne hai selezionati. Controlla la selezione prima di confermare. Margini e suddivisione in tavole intervengono sulle nuove file o alla nuova posa secondo il tipo di contorno.

<a id="passo-delle-file"></a>
### Passo delle file

Per file inclinate singole o a terra leggi in sezione la distanza fra punti omologhi di due file successive. Il passo comprende profondità proiettata e luce libera. Con **Dal sole** la luce dipende da dislivello, orientamento e [giorno e ore](#giorno-e-ore-del-sottocampo). Con **Passo assegnato** inserisci l'interasse del progetto. Se è inferiore alla profondità, la luce calcolata non scende sotto zero. Confronta il passo effettivo con quello richiesto.

Con **Rapporto di copertura (GCR)** il programma divide la dimensione trasversale della tavola lungo la pendenza, giunti compresi, per il rapporto indicato. Il valore iniziale è 0,5. Controlla l'angolo limite dopo ogni variazione. Evita di ricavare il rapporto dividendo la superficie di tutti i moduli per l'intero lotto, che comprende anche strade e aree escluse.

<a id="fuori-dalle-ombre-degli-ostacoli"></a>
### Fuori dalle ombre degli ostacoli

Con una batteria di camini a sud, annota il conteggio iniziale e attiva **Fuori dalle ombre degli ostacoli** su un'area automatica. Confronta il vuoto creato dietro i camini nella finestra di progetto e il numero di moduli sacrificati. Su file manuali leggi gli avvisi e correggi i posti interessati. Se le **Verifiche** suggeriscono il filtro, confronta anche l'energia annua con e senza quei moduli. Una minore perdita percentuale può accompagnarsi a meno energia totale.

<a id="le-esclusioni"></a>
## Le esclusioni

Con **Esclusione** (X) traccia il perimetro di un lucernario, di un evacuatore, di un'apertura, di una macchina o di un passaggio. Scegli il tipo nelle proprietà e imposta la distanza aggiuntiva rispetto al contorno. Per una passerella a raso senza rialzi verifica che l'altezza sia nulla. Per un camino inserisci l'altezza misurata sopra la copertura. I valori proposti per tipo sono indicativi. Controlla la fascia libera in pianta e il solido in 3D. Disegnare già il contorno maggiorato e aggiungere la stessa distanza una seconda volta riduce inutilmente la superficie.

Per un canale sospeso imposta la sommità in **Altezza** e l'intradosso in **Quota di base**, entrambi riferiti alla copertura o al terreno. Il tratteggio distingue l'ostacolo rialzato. La luce può passare sotto, ma il contorno resta escluso dalla posa. Con la base alla stessa quota della sommità o più in alto il solido scompare e non fa ombra. Correggi le quote prima di interpretare la mappa.

<a id="oggetti-puntuali-e-lineari"></a>
### Oggetti puntuali e lineari

Per rappresentare una fila di alberi o una recinzione apri **Disegna > Oggetto 3D…** (O). Scegli il tipo e verifica nelle proprietà se partecipa al calcolo delle ombre. Con **Scegli e posa** clicca in pianta o in 3D sul terreno o sul tetto voluto. In pianta ogni clic posa una copia. Termina con Esc. Regola altezza, ingombro della chioma o del corpo e rotazione secondo i campi disponibili. Una persona dà la scala della scena e non oscura i moduli nel calcolo. Per un edificio vicino con più altezze costruisci invece i corpi e i tetti reali.

Per alberi regolari scegli **Lungo una linea**, imposta **Passo** e valuta **Orienta lungo la linea**. Clicca l'inizio e la fine e verifica l'ultimo esemplare. Per un gruppo irregolare scegli **Piccola famiglia**, regola **Raggio** e **Variazione** e clicca al centro del gruppo. Se hai le singole posizioni rilevate, posale una alla volta. Recinzioni, siepi e camminamenti seguono invece la linea disegnata. Clicca anche i cambi di direzione e termina il tracciato. Controlla lo spessore e l'ombra di ciascun segmento, soprattutto agli angoli. Se l'oggetto serve anche a tenere libero un accesso, controlla l'area di rispetto nella posa e disegna l'eventuale esclusione mancante senza duplicare il volume ombreggiante.

<a id="leggere-la-mappa-di-irraggiamento"></a>
### Leggere la mappa di irraggiamento

Per distinguere l'ombra di un camino da quella dell'edificio vicino, scegli giorno e ora nei comandi del sole e osserva lo spostamento dell'ombra sul tetto. Apri il calendario dalla data e usa il cursore dell'ora locale o avvia la riproduzione dall'alba al tramonto. Fermala quando l'ombra raggiunge il bordo interessato. Il ritorno al giorno di progetto porta al mezzogiorno solare della finestra generale. Verifica eventuali finestre proprie dei sottocampi. Poi attiva **Mappa di irraggiamento** (I) da **Visualizza** o dal gruppo **Analisi** in **Modellazione** e **Impianto**. Leggi la legenda comune a pianta e 3D. Passa sullo stesso punto di copertura o modulo e confronta perdita per ostacoli, irraggiamento annuo e ore di sole del giorno selezionato. Cambiando grandezza cambia anche l'unità.

Dopo una modifica la mappa precedente può restare attenuata finché non arriva il nuovo calcolo. Aspetta il risultato prima di spostare una fila. Una superficie omessa per memoria insufficiente non va letta come una zona senza perdite. Se vedi una zona troncata solo in 3D disattiva il riquadro di sezione. Spegni la mappa per ritrovare i colori delle [stringhe](2-impianto.md#sulla-pianta). La perdita locale di irraggiamento e la perdita elettrica della stringa si leggono in fasi diverse.
