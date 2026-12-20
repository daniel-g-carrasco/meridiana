# Manuale di Meridiana

Il manuale è disponibile in italiano (`docs/manuale`) e in inglese
(`docs/manuale/en`). Ogni modifica si apporta in tutte e due le lingue; le prove
controllano struttura, ancore, comandi e termini dell'interfaccia.

Il manuale accompagna il programma: si apre da Aiuto > Manuale e dai collegamenti «Manuale ›» del riquadro d'aiuto, che portano al paragrafo giusto. C'è un capitolo per fase, nell'ordine della riga delle fasi (si passa da una fase all'altra con un clic sulla sua linguetta o con la rotella del mouse sopra le linguette); le Verifiche hanno un capitolo a sé perché valgono in tutte le fasi.

Bozza del 24/10/2026 (compito 17d), scritta dai calcoli e dalle regole del programma: la sostanza tecnica e le fonti sono da rileggere con Daniel.

## Come chiedere aiuto

- **Il riquadro d'aiuto**, in fondo al pannello di destra, in ogni fase: spiega il campo del pannello che ha il fuoco, o il riquadro di risultato sotto il puntatore. Tre righe di testo, la fonte e tre collegamenti: «Manuale ›» (questo manuale, al paragrafo giusto), «Come è calcolato ›» (la pagina dei calcoli, al passo giusto), «Chiedi a Meridio ›» (l'assistente, con la domanda già scritta). Un clic sul titolo lo piega e lo riapre; resta come lo lasci. Se il pannello è più basso di 480 px il riquadro sparisce da solo e i «?» aprono lo stesso testo in un riquadro a comparsa.
- **Il «?»** accanto al titolo di un gruppo delle Proprietà o di un riquadro di risultato apre il riquadro d'aiuto su quel punto.
- **F1** spiega il campo che ha la tastiera, in tutta la finestra.
- **Maiusc+F1** («Che cos'è?») trasforma il puntatore in un punto di domanda: il clic successivo spiega ciò che tocca.
- **Ctrl+?** apre l'elenco delle scorciatoie da tastiera.

I tre comandi stanno anche nel menu Aiuto: un tasto F non è mai l'unica via (sui portatili i tasti F sono spesso tasti multimediali).

**Vista > Schermo intero** (F11) porta la finestra su tutto lo schermo, senza cornice e barra delle applicazioni; F11 di nuovo la riporta com'era, ingrandita o al suo posto. Esc non esce dallo schermo intero, perché serve agli strumenti. All'avvio la finestra non parte mai a schermo intero.

## Menu del testo

Nei campi apri il menu con il tasto destro, il tasto Menu o Maiusc+F10. La pressione
lunga è disponibile quando la piattaforma la riconosce. Il menu offre Annulla,
Ripeti, Taglia, Copia, Incolla, Elimina e Seleziona tutto; i comandi non disponibili
sono spenti. Elimina riguarda la selezione. Durante la modifica, le scorciatoie
agiscono sul testo; aprire il menu conserva la bozza. Le password non si copiano.

Nei testi di lettura puoi selezionare un estratto. Copia usa la selezione, oppure
l'intero testo quando non c'è selezione. Con una selezione parziale compare anche
Copia tutto o Copia messaggio. I valori abbreviati si copiano completi. Nei fumetti
di Meridio Copia produce testo leggibile; Copia in Markdown compare soltanto se
il messaggio ha una sorgente formattata e copia il messaggio intero già mostrato.
Il testo viene fissato all'apertura del menu, anche durante una risposta in corso.

Nei numeri, Incolla e Ctrl+V accettano virgola o punto decimale e il suffisso del
campo. Le conversioni fra unità, come centimetri in metri, e le espressioni sono
disponibili nei campi di quantità che già le supportano. Un valore ambiguo come
1.500, un'unità incompatibile, più righe o un numero fuori limite vengono rifiutati
senza cambiare il campo. Un incolla valido si annulla con un solo Annulla.

Le tabelle copiano la cella con l'unità oppure le righe selezionate in formato TSV,
nell'ordine visualizzato. I grafici copiano il punto attivo con le sue serie e unità;
le formule offrono Copia formula (LaTeX). Nelle Verifiche resta Chiedi a Meridio;
la copia della riga comprende dettaglio e fonte, senza duplicati.

## Impostazioni

**File > Impostazioni** riunisce Aspetto, Navigazione, Tastiera, Assistente, Relazione, Mappe e Riservatezza nella finestra principale. Ogni modifica vale e si salva subito. **Annulla l'ultima modifica** torna indietro; **Ripristina i valori predefiniti di questa sezione** chiede conferma nella pagina, senza finestre modali. Il comando si apre anche con Ctrl+,.

## Clienti e commesse

**File > Clienti e commesse** mostra tre colonne: clienti, commesse e dettaglio con progetti e cartelle collegati. **Nuovo cliente** e **Nuova commessa** li aggiungono senza finestre separate. Il codice commessa è di cinque cifre e resta testo, quindi conserva gli zeri iniziali. Il registro è un database SQLite sul PC, con transazioni e una copia `.bak` aggiornata dopo ogni scrittura. Se il database non si apre, Meridiana avvisa senza sovrascriverlo e usa un registro temporaneo, così i progetti restano utilizzabili.

In **File > Nuovo**, nei dati facoltativi, scegli cliente e commessa. Il nome del cliente va nella relazione; una commessa riservata ferma ricerca online e tessere già quando la scegli. Al salvataggio Meridiana collega il file alla commessa e scrive nel progetto gli id della serie, dal formato 18: salvare R02 e riaprire R01 conserva lo stesso collegamento.

**File > Apri** apre un progetto Meridiana (.mer) o un progetto PVsyst (.PRJ, anche con Ctrl+I): il progetto PVsyst e le sue varianti diventano un progetto nuovo, e Meridiana dice prima che cosa ha approssimato o non ha trovato. Gli altri file si importano dove servono: il modello IFC in Modellazione (tendina del pulsante Edificio, «Da IFC»), i moduli (.PAN) e gli inverter (.OND) di PVsyst dai rispettivi cataloghi in Impianto («Importa da PVsyst…»), anno tipo e orizzonte di PVGIS in Producibilità, la curva di carico in Consumi, un'immagine sotto il disegno dal menu Sfondo della barra della pianta.

## Esportazione della variante FV

**File > Esporta la variante FV (JSON)…** salva una copia autonoma della variante attiva nel nucleo FV 0.1.0. Per esportarne un'altra, selezionala e ripeti il comando scegliendo un file nuovo. Il JSON contiene i moduli effettivamente posati, i gruppi di posa, gli inverter configurati e i collegamenti rappresentabili, nell'ordine della stringatura di Meridiana. L'ordine non certifica la polarità ai morsetti.

L'estensione del documento elenca la copertura e le omissioni, tra cui altri dati delle varianti, strutture, ottimizzatori, risultati e allegati. I rack fissi sono descritti dalle proprie file di moduli. Negli altri sottocampi il tavolo di scambio corrisponde alla fila e alla sua faccia. Il progetto `.mer` conserva tutti i dati di lavoro.

Gli identificativi delle successive esportazioni si appoggiano al registro `pv-export-identities` nei dati del profilo Meridiana. Conserva quel registro per proseguire le esportazioni con gli stessi ID. Le pose automatiche identificano le posizioni della griglia. Gli inverter uguali e scollegati sono distinguibili solo come unità numerate. Le identità che il formato nativo non distingue, per esempio una sostituzione con la stessa chiave tra due esportazioni, richiedono un riscontro nel progetto di origine.

Con la variante di origine aperta in un progetto `.mer` salvato, usa **File > Importa i collegamenti FV (JSON)…** per confrontare una proposta con la revisione esportata dallo stesso profilo. L’anteprima indica la copertura, i cambi di destinazione MPPT e di ordine in serie delle stringhe esistenti e gli eventuali conflitti. Le stringhe mantengono i propri moduli. In assenza di conflitti, **Salva la copia del progetto…** applica insieme le modifiche in un nuovo file.

La riesportazione della copia conserva le estensioni facoltative compatibili e riporta gli eventuali risultati ricevuti come storici, con l’impronta del loro ingresso. Il salvataggio si blocca se una dipendenza è incompatibile, un’estensione sconosciuta è critica o i file sono cambiati dopo l’anteprima.

## Posa, pensiline e modello BIM

La fase **Modellazione** serve solo al modello: Modifica, Disegna (edificio, da modello, pensilina, falda, colmo,
esclusione) e Precisione. I moduli si posano nella fase **Impianto**, nell'ordine moduli, inverter, accumulo:
il gruppo Moduli ha un solo pulsante, **Posa** (S), che disegna il sottocampo con i suoi moduli. Il suo menu ha
anche **Fila di moduli** (L), **Area con posa automatica** (un'area che la posa automatica riempie con i margini, le
regole di prevenzione incendi e la potenza obiettivo, la stessa voce del clic destro sul tetto), **Riempi** e
**Svuota** (per il sottocampo selezionato, come nel suo menu).

Per le coppie est-ovest si sceglie il montaggio «Coppie est-ovest» nelle Proprietà del sottocampo, poi **Riempi** o
**Fila di moduli**. La proposta elettrica separa i due orientamenti.

**Pensilina** disegna la struttura: posti per fila, una o due file, larghezza e profondità del posto, altezza
libera, pendenza, rotazione e pilastri (a sbalzo su una fila, o su due file). Pilastri e travi compaiono nella
vista 3D, nelle ombre, nella relazione e nell'IFC. I moduli si posano dopo, in Impianto, con il clic destro sulla
pensilina (in pianta o nella vista 3D): **Moduli su pensilina…**.
Le verifiche strutturali non sono comprese.

Il **piano di posa ausiliario** può essere attivato anche su un sottocampo esistente: quota al centro, inclinazione
e azimut sono indipendenti dai bordi del modello ricevuto. Disattivandolo restano memorizzati e torna valido
il riferimento originario a edificio/falda. Spostamento e rotazione del sottocampo muovono anche il piano.
Durante l'importazione IFC, superfici non rappresentabili esattamente dal bordo della falda generano aree
ausiliarie esplicite nel riepilogo, inizialmente senza moduli.

L'IFC4 esportato conserva identificativi dei moduli, tipi e proprietà di catalogo/posa/impianto. I piani ausiliari
sono riferimenti virtuali, distinti dagli elementi costruiti. Le proprietà IFC non equivalgono automaticamente
a famiglie parametriche native di Revit. Il progetto `.mer` incorpora dati e risorse; lo schema 20 conserva
identità BIM, piani di posa e gruppi fisici di moduli sugli ottimizzatori.

## Dimensionamento e limiti del calcolo

**Dimensiona** cerca inverter e stringhe in un'attività annullabile; se modifichi il progetto nel frattempo,
la proposta precedente non viene applicata. Il criterio preferisce meno inverter, poi meno modelli e poi
il rapporto DC/AC più vicino. La ricerca controlla l'assegnazione globale entro i vincoli e il catalogo forniti,
con un budget dichiarato: se non termina, non applica una scelta come ottima né dichiara impossibile una soluzione.
Anche **Proponi** e **Completa** lavorano in un'attività annullabile e conservano i collegamenti finché la nuova
ricerca non è conclusa e verificata. Se gli ingressi non bastano, possono collegare una parte dei moduli,
segnalando quanti restano scollegati; **Dimensiona** richiede invece una soluzione per tutti i moduli.
Numero di MPPT, coppie di connettori fisici e limiti di corrente comuni sono informazioni
distinte; gli ingressi sullo stesso MPPT condividono la tensione di lavoro. I limiti condizionati al numero
di stringhe vengono applicati quando presenti nella scheda del modello.

Un modulo non collegato non contribuisce alla produzione. L'ombra influenza la corrente comune della stringa:
non spegne tutti i moduli che vengono dopo quello in ombra. Il calcolo ricompone curve corrente-tensione
campionate di gruppi di celle, bypass, stringhe e MPPT. Dove manca lo schema interno del costruttore,
posizioni delle celle e collegamenti sono ipotesi dichiarate. Non vengono simulati punti caldi, valanga inversa
o firmware proprietari; i confronti numerici non sostituiscono misure sperimentali.

Due moduli su un ottimizzatore condividono il suo MPPT. Dal menu della stringa, **Moduli su ciascun ottimizzatore**
permette di distinguere coppie e singoli; i gruppi sono conservati anche dopo rimozioni e inversione della stringa.
I modelli SolarEdge supportati applicano i limiti orari documentati di ingresso e uscita. Dati assenti e
architetture non supportate sono segnalati. Ogni inverter ha conversione e limitazione proprie: la capacità
libera di un'altra unità non compensa il suo taglio di potenza. La relazione e il CSV riportano i risultati
per inverter; le ipotesi rimangono in **Come è calcolato > Cosa il modello non comprende**.

## Profili della relazione

Oltre a Completa e Compatta, puoi scegliere **Presentazione al cliente**, **Revisione del progetto elettrico**
oppure **Energia e ipotesi di calcolo**, poi adattare i capitoli. I tre nuovi profili mantengono le verifiche.
Le tabelle ripetono l'intestazione tra pagine e il registro esplicita formule, ingressi, unità, fonti e risultati.

Nella pagina del registro, **Collega cartella** aggiunge una cartella esistente alla commessa senza spostare file. Ogni cartella ha la sua casella: solo quando la attivi Meridiana scrive e aggiorna `.meridiana-commessa.json`. Disattivarla rimuove il manifesto e la sua copia. Una commessa riservata non ha mai un manifesto. Se una cartella non è raggiungibile, l'errore viene mostrato e l'operazione viene ritentata alla scrittura successiva, senza fermare le altre cartelle.

**Esporta registro** crea un JSON di clienti, commesse, progetti e cartelle. Se contiene commesse riservate, Meridiana avvisa che il file non è cifrato prima di scriverlo. I consensi delle cartelle non viaggiano nel file: restano locali e una cartella importata parte sempre senza manifesto. Cambiando percorso o commessa serve un nuovo consenso. **Importa registro** mostra prima nuovi, aggiornati, invariati e conflitti. **Applica importazione** unisce per id e conserva i record che non sono nel file; codici, percorsi o campi non validi bloccano tutto, senza doppioni silenziosi o scritture parziali.

## Meridio, l'assistente

Meridio ha sempre l'aspetto adesivo, con il bordo bianco. Le Impostazioni non offrono una scelta di disegno; anche i profili precedenti usano l'adesivo.

- **Meridio** nella barra di stato accende e spegne il personaggio. Il pulsante indica lo stato e il suggerimento dice quale azione esegue. La scelta vale anche in Impostazioni > Assistente e viene ricordata al riavvio.
- **Ctrl+L**, o un clic sul personaggio, apre la conversazione. Se Meridio è spento, Ctrl+L lo accende e apre la conversazione. Meridio legge il progetto (verifiche, risultati, regole, il manuale) e risponde con le fonti; se una cifra viene da un valore di serie o da una stima lo dice; non cambia niente da solo: propone, e la proposta si applica con un clic e si annulla con Ctrl+Z.
- **Da dove prende norme e soglie**: solo dalle fonti che il programma porta con sé, cioè le regole e le verifiche con le loro fonti, le 80 attività dell'Allegato I del DPR 151/2011, questo manuale e i documenti che gli alleghi. Risponde prima alla domanda, poi dice su che cosa si fonda e quali dati del progetto ha letto; se la risposta dipende da un dato che non ha, dice che cosa succede in ogni caso e chiede quel dato. Se nessuna fonte ha la risposta lo dice e nomina il documento che la darebbe: una cifra a memoria non la scrive.
- **Dove pensa**: con il modello locale del PC, attivo di serie, o con Claude, se lo scegli, con la tua chiave e il tuo consenso. Per un progetto riservato Meridio usa sempre il modello locale. L’accesso dei client esterni segue le regole del server MCP descritte più avanti.

### Progetti e attività locali

- Meridio cerca nei file `.mer` delle cartelle collegate alle commesse. L'indice resta sul PC e si aggiorna in secondo piano. Puoi cercare per testo, commessa, cliente, tipo, potenza, data o distanza. «L'ultimo capannone simile» mostra una sola revisione valida per serie e spiega tipo, potenza, montaggio, inclinazione, distanza e revisione: è un aiuto alla ricerca, non una valutazione tecnica.
- Prima di aprire, Meridio mostra una scheda con percorso e revisione. Solo **Apri** prosegue, con la solita richiesta di salvare o scartare il lavoro non salvato. **Annulla** in quella richiesta conserva progetto e scheda.
- **Elenca attività** legge testo, scadenza e stato dal registro locale. Creazione e completamento passano sempre da una scheda di conferma; Meridio non completa attività da solo.
- Con Claude non vanno l'indice, i progetti riservati, nomi, percorsi o codici commessa. Il programma filtra prima e usa alias; una domanda sui riservati va al modello locale. Passando da una conversazione locale a Claude, la conversazione riparte: la storia locale non viene esportata.

### Un modello locale in pochi passi

File > Impostazioni > Assistente > **Modelli locali su questo PC** cerca da sola i programmi che servono modelli (Ollama, LM Studio, llama.cpp, Jan, Lemonade, Docker Model Runner, ogni server compatibile con OpenAI), dice quali sono avviati e quali solo installati, elenca i modelli e consiglia un modello leggero capace di usare gli strumenti: fra quelli adatti preferisce quello che sta nella scheda video o lascia più RAM libera.
- **Usa questo** mette server, modello e tipo di server nei campi; la scelta vale e si salva subito.
- **Prova** fa una domanda breve: deve tornare come chiamata di uno strumento, come quelle di Meridio. La prima volta il modello si carica dal disco: può volerci un minuto.
- **Se non c'è niente**, la pagina dà i passi con i comandi da copiare: installare Ollama (da ollama.com/download, oppure `winget install Ollama.Ollama`) e scaricare il modello adatto al PC, per esempio `ollama pull qwen3.5:9b` su un PC con 32 GB di RAM e una scheda da 8 GB. Con Ollama non serve impostare altro: Meridiana gli chiede da sé il contesto e il ragionamento spento.
- Chi preferisce llama.cpp: `winget install llama.cpp`, poi `llama-server -hf unsloth/Qwen3.5-9B-GGUF:Q4_K_M -c 16384` (la porta 9931 è quella di serie di Meridio).
- Se il modello locale non risponde mentre gli fai una domanda, Meridio cerca da sé un altro modello sul PC e te lo propone con un clic.

- Il suggerito di serie è **Qwen3.5-9B**, circa 6,6 GB da scaricare, stimato per una scheda da 8 GB; con poca memoria propone il 4B. Una scelta esplicita già salvata viene conservata. I modelli più grandi restano selezionabili.
- Aprendo Meridio, o entrando nella casella, il modello locale viene preparato in secondo piano se non è già caricato. **Preparo il modello…** compare nella casella: puoi scrivere e inviare, la domanda aspetta la preparazione. Con memoria libera insufficiente o non rilevabile la preparazione viene saltata e il suggerimento lo spiega; puoi comunque inviare una domanda.
- **Prepara Meridio all'avvio del programma**, in Impostazioni > Assistente, è disattivata di serie. Se la attivi e Meridio è acceso, il lavoro parte tre secondi dopo l'apertura della finestra, con priorità bassa nella coda dei lavori e lo stesso controllo della memoria libera.
- Le finestre condividono il modello sullo stesso server. Ollama lo conserva per 30 minuti; chiudere Meridiana non lo scarica, perché un'altra finestra potrebbe usarlo.

## I capitoli

1. [Modello](1-modello.md): il sito, gli edifici, i sottocampi, le esclusioni, la posa dei moduli.
2. [Impianto](2-impianto.md): gli inverter e le stringhe.
3. [Producibilità](3-producibilita.md): l'anno ora per ora, i risultati, le perdite.
4. [Consumi](4-consumi.md): da dove vengono i consumi e che forma hanno.
5. [Bilancio ed economia](5-bilancio.md): autoconsumo, bolletta, flussi di cassa.
6. [Relazione](6-relazione.md): gli elaborati.
7. [Verifiche](verifiche.md): i livelli, le fonti, «Correggi».

## Installare e aggiornare

- **Windows**: l'installer `meridiana-setup-vX.Y.Z-windows-x64.exe` delle versioni pubblicate su GitHub installa il programma solo per te, senza diritti di amministratore, e apre i file `.mer` con Meridiana; lo zip portabile è lo stesso programma in una cartella. Le impostazioni restano in `%APPDATA%\Meridiana`, le copie di ripristino e le cache in `%LOCALAPPDATA%\Meridiana`: la disinstallazione non le tocca.
- **Aggiornamenti**: una volta al giorno, un minuto dopo l'avvio, il programma per Windows chiede a GitHub se è uscita una versione più recente (non invia niente di te né dei tuoi progetti); Aiuto > Cerca aggiornamenti chiede subito. Se c'è, una finestra dice che cosa porta: il programma installato scarica l'installer, lo confronta con il checksum che GitHub pubblica e con la firma del progetto (minisign) e, dopo averti chiesto di salvare il progetto, lo avvia; Meridiana si chiude e si riapre aggiornata. Lo zip portabile apre la pagina della versione. Il controllo si spegne in File > Impostazioni > Riservatezza, «Aggiornamenti».
- **Linux**: il Flatpak, costruito dal manifest dei sorgenti finché un repository non lo pubblica; i suoi aggiornamenti arriveranno dal centro software del desktop.
- **Che cosa esce dal PC.** Con i rispettivi interruttori attivi in File > Impostazioni > Riservatezza, Nominatim di OpenStreetMap riceve l'indirizzo cercato, PVGIS riceve le coordinate del sito, i server delle mappe ricevono le richieste per l'area in vista e GitHub riceve la richiesta sulle versioni. Per i progetti riservati la ricerca su Nominatim è disattivata e le mappe online e PVGIS richiedono anche il consenso per quel progetto.
- **Meridio.** Per un progetto riservato usa il modello locale. Se scegli un modello cloud, fornisci la chiave API e dai il consenso, per i progetti non riservati Meridio invia all'indirizzo API configurato la conversazione e i dati letti per rispondere, come riepiloghi, verifiche e risultati. Sostituisce con alias gli identificativi riconosciuti e chiede conferma per inviare il testo estratto dai documenti e le immagini allegate, anche quando li reinvia nella stessa conversazione. Le immagini possono mostrare nomi o indirizzi. Meridio invia questi contenuti senza caricare il file del progetto.
- **Client MCP.** Un client può leggere i progetti presenti nell’elenco di accesso se ha l’handle e ottiene il permesso per i riservati. Il riepilogo può includere il nome del progetto, l’indirizzo del sito e i nomi degli edifici. Il client autorizzato può inoltrare i dati a servizi esterni, anche nel cloud. Se abiliti la scrittura, confermi ogni modifica nella finestra. Vedi [Server MCP](#server-mcp-in-sola-lettura).

## Come leggere i numeri

Ogni numero dice da dove viene, con uno di sei tipi di fonte: un valore scritto da te; un valore predefinito di Meridiana, detto come tale; un dato (PVGIS, una scheda tecnica, un catalogo); una norma con edizione, articolo e pagina; un modello pubblicato (Perez 1990, il modello termico di PVsyst); il risultato di un passo precedente. «Come è calcolato», in ogni pagina dei risultati, mostra i passi con le formule; la relazione PDF li riporta e in fondo elenca i valori ancora predefiniti.

In questo manuale i valori predefiniti sono indicati con il file del programma che li fissa, le norme con la regola di `rules.py` o la verifica di `checks.py` che le cita. I numeri dati come «ordine di grandezza» non sono valori di norma: servono a riconoscere un risultato strano.


## Aggiornamenti, documenti e assistenza

In Impostazioni > Privacy puoi consentire il controllo degli aggiornamenti e, su Windows installato,
l’installazione automatica di aggiornamenti firmati. Un progetto con modifiche da salvare blocca
l’installazione; puoi annullare il download o disattivare il consenso. Le versioni portatili e da sorgenti
si aggiornano manualmente. Flatpak segue il repository configurato e il centro software del sistema:
un nuovo numero di versione su GitHub non dimostra che esista un Flatpak installabile.

Meridio accetta PDF con testo e file TXT/MD/CSV UTF-8, anche trascinati: massimo quattro file, 10 MB per
file, 40 pagine per PDF e 60.000 caratteri complessivi. L’estrazione è locale; per scansioni serve prima
l’OCR. Il testo parte solo con il messaggio. Per il cloud viene chiesto consenso specifico anche quando
un messaggio successivo reinvia documenti già nella conversazione. Progetti riservati restano locali.
Quando la conversazione contiene documenti, gli strumenti che agiscono sul progetto sono disattivati:
avvia una nuova conversazione per usarli di nuovo. Una scheda proposta resta una bozza da rivedere.

Meridio vede anche le immagini (PNG, JPEG, WebP, GIF): «Allega…», trascinale nella chat o incollale con Ctrl+V
nel campo; il pulsante con l’immagine accanto ad «Allega…» gli mostra la vista della fase così come la vedi,
senza il fumetto e le finestre. Prima dell’invio l’immagine è ridotta sul PC (lato maggiore 1568 px, senza
metadati, al massimo 5 MB) e il cloud chiede il consenso ogni volta: una schermata può mostrare indirizzo e nomi,
che gli alias non coprono. Con un modello locale servono modelli con la vista (Gemma 4, Qwen VL, LLaVA): se il
modello non vede, Meridio lo dice.

Le finestre di catalogo consentono di aggiungere prodotti personali, copiarne uno da correggere e
confrontare da due a quattro righe. Ogni scheda personale richiede dati essenziali e fonte; la revisione
umana non eredita una precedente attestazione di verifica dei valori. I campi tecnici aggiuntivi sono
attualmente modificabili in JSON con unità esplicite. Una scheda incoerente non può essere selezionata.

L’accumulo si configura in Impianto, accanto agli inverter. Il collegamento CA richiede il proprio
convertitore; il collegamento CC richiede inverter ibrido, abbinamento documentato e limiti di tensione,
corrente, potenza e quantità. Il marchio da solo non prova compatibilità. Le quantità in parallelo
richiedono un limite dichiarato. Applica registra una sola modifica annullabile. I risultati restano
nel bilancio energetico ed economico. Il modello attuale usa l’equivalente sul bus CA e un rendimento
complessivo inserito dal progettista: non recupera l’energia FV tagliata dal clipping sul lato CC.

Da Aiuto o File > Aiuto puoi avviare la visita guidata e preparare una segnalazione. Meridio riconosce
anche «Avvia la visita guidata» e «Segnala un bug» senza collegarsi a un modello. La visita può essere
saltata, sospesa e ripresa; non modifica il progetto. Per provarla senza passare dal menu: `meridiana --tour 5` la apre al quinto passo (il numero o il nome del passo), `meridiana --tour nuovo` simula il primo avvio; usano impostazioni temporanee e non toccano le tue. La segnalazione mostra una bozza modificabile,
con dati di sistema facoltativi, contesto e righe diagnostiche scelti. L’anteprima oscura percorsi e
credenziali riconosciuti: controllala sempre. Apri bozza su GitHub apre un modulo pubblico, senza
inviare la segnalazione. Puoi invece copiare o salvare la bozza in un nuovo file.


<a id="server-mcp-in-sola-lettura"></a>

## Server MCP

### Lettura del progetto salvato

Da un checkout installa le dipendenze opzionali con `python -m pip install ".[mcp]"`. Configura il client per avviare `python -B -m meridiana.app.mcp` come processo separato su stdio. Passa percorsi assoluti a `--profile` e `--allowlist`. Usa un profilo già esistente, esterno alle cartelle dei progetti autorizzati. Il server legge le preferenze da `quick-profile/config/config.json` in quel profilo.

Prepara un elenco JSON privato, leggibile dal tuo account e dagli amministratori di sistema. Indica i singoli file da autorizzare. Genera ogni handle con `python -c "import secrets; print(secrets.token_hex(16))"` e sostituisci il valore nell’esempio Windows.

`{"version": 1, "projects": [{"handle": "4591fe12c4ec5f2cb025f8df87af504a", "path": "C:\\MCP\\documents\\example.mer"}]}`

Su Linux restringi i permessi con `chmod 600`. Su Windows rimuovi l’ereditarietà dall’ACL del solo elenco, assegna la lettura al tuo account e mantienilo come proprietario. Il server rifiuta elenchi condivisi o con permessi non verificabili.

Passa al client l’handle. `get_active_project` apre la fotografia su disco e restituisce revisione, modalità `headless_read_only`, disponibilità e `dirty=false`. `project_summary`, `read_checks`, `read_selection`, `read_results` e `read_pedigree` richiedono handle e revisione. `search_manual` consulta il manuale pubblico con profilo `it` o `generic`. `read_more` usa l’ID di risposta, il numero di pagina e il contesto originale. Le pagine occupano al massimo 16 KiB, scadono dopo cinque minuti e sono accessibili dal processo che le ha emesse.

I risultati annuali e la genealogia di calcolo assenti tornano `not_computed`. Le verifiche non salvate tornano `pending`. La selezione è vuota con motivo `headless_no_selection`. I numeri disponibili conservano unità e rapporti.

In **Impostazioni > Privacy > Accesso MCP ai progetti riservati**, **Chiedi** è il valore iniziale. Il client deve supportare la conferma. Il consenso vale per processo, handle e revisione. In assenza di supporto, il server risponde con `consent_required`. **Blocca sempre** nega ogni lettura riservata. **Consenti sempre** autorizza la lettura dei riservati presenti nell’elenco. L’avviso indica che il client potrebbe inoltrare i dati a servizi esterni o nel cloud.

Il server registra ogni lettura di progetto in `mcp-audit.log` prima di consegnare i dati. L’audit contiene identificativi opachi, strumento, protocollo ed esito. Se la registrazione fallisce, il server nega la lettura. Cambiare file, elenco o politica revoca consensi e pagine. La risposta `stale_context` richiede una nuova apertura. Chiudere il client o stdin termina il processo.

### Sessione aperta di Meridiana

Apri il progetto in Meridiana e scegli **Aiuto > Collega un assistente…**. Scegli che cosa può fare l’assistente: **Sola lettura** oppure **Lettura, navigazione e modifiche**. Meridiana copia negli appunti una riga con il codice della sessione. La prima volta usa **Copia per Claude Code** o **Copia per Codex**, incolla la riga in un terminale e riavvia il client. Alle connessioni successive basta **Copia il codice** e riavviare il server nel client. Il codice vale per un solo client e smette di funzionare quando la finestra si scollega. Meridiana non scrive mai nei file del client.

Da un checkout installa le dipendenze opzionali con `python -m pip install ".[mcp]"`. Il client avvia il lanciatore che Meridiana tiene nella sua cartella dei dati: esegue `python -m meridiana --mcp --window clipboard` con la stessa installazione della finestra. Con il **Flatpak** il lanciatore esegue `flatpak run --command=meridiana io.github.daniel_g_carrasco.meridiana` e il canale sta in `$XDG_RUNTIME_DIR/app/io.github.daniel_g_carrasco.meridiana`.

Il client legge il progetto della finestra, anche con modifiche da salvare. Ogni modifica, Annulla o Ripeti chiede conferma nella finestra, con le operazioni e i valori prima e dopo: **No** (il pulsante con il fuoco; valgono No anche Invio, Esc e nessuna risposta entro 60 secondi) oppure **Sì**. Per non sentirti più chiedere, spunta **Consenti per questa sessione** prima di Sì: un lucchetto aperto compare nella barra di stato finché dura la fiducia, e un clic sul lucchetto la toglie. Dal modulo del client arrivano solo Sì o No: la fiducia per la sessione si dà solo nella finestra. Anche in fiducia, Annulla e Ripeti di un passo fatto a mano chiedono sempre, e oltre 30 richieste al minuto o 500 nella sessione torna la domanda. Un progetto riservato segue **Impostazioni > Privacy**: con **Blocca sempre** la finestra non offre nulla, con **Chiedi** mostra l’avviso prima della scelta. Lo stesso comando offre **Togli la fiducia** e **Scollega**. Aprire un altro progetto scollega l’assistente.

| Strumento | Operazione nella sessione aperta |
| --- | --- |
| `open_document` | Handle, revisione e riepilogo del progetto aperto. |
| `project_summary`, `read_selection`, `read_checks`, `read_results`, `read_pedigree` | Leggono progetto, selezione, verifiche, risultati e provenienza in memoria. |
| `search_manual`, `read_more` | Consultano il manuale e le pagine di una risposta lunga. |
| `edit`, `fix` | Mostrano l’anteprima di una modifica consentita (edifici, sottocampi, esclusioni, energia, consumi, economia) o della correzione diretta di una verifica. |
| `propose_group` | Mostra l’anteprima di un gruppo ordinato di `edit` e `fix`. |
| `apply_change` | Chiede la conferma nella finestra e applica la proposta come un solo passo di Annulla. La risposta arriva quando l’operatore decide. |
| `change_status` | Legge l’esito di una proposta. |
| `undo`, `redo` | Chiedono la conferma nella finestra, poi annullano o ripetono un passo. |

Se il progetto cambia tra anteprima e conferma, la risposta è `stale_context`: rileggi e prepara una nuova anteprima. Le modifiche MCP entrano nello storico della finestra. Per scriverle su disco usa **Salva**, **Salva con nome** oppure **Salva come nuova revisione** (Ctrl+Maiusc+R), che scrive un file nuovo accanto con il suffisso `_R01`, `_R02`… e lascia il precedente com’era. Il registro tecnico `mcp-audit.log`, nella cartella di stato del profilo, annota modifiche e risposte senza titoli, percorsi o valori di progetto. Richieste fino a 32 KiB, risposte fino a 16 KiB. Le correzioni che lanciano comandi, calcoli o richieste di rete restano nella finestra.
