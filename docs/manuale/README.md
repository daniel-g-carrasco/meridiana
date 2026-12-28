<a id="manuale-di-meridiana"></a>
# Manuale di Meridiana

**Inizia dal documento che hai ricevuto.** Con una sagoma quotata e una sezione puoi partire dal modello. Con una bolletta e una potenza richiesta puoi già preparare le ipotesi di consumo, lasciando provvisorie le scelte di posa. Con un IFC verifica prima il riferimento spaziale. Se hai ereditato un progetto, ricostruisci cosa è stato calcolato prima di toccare un parametro.

Per imparare lavorando, vai al [Laboratorio di progettazione](laboratorio.md). Per cercare un gesto, apri il [Repertorio dei comandi](comandi.md). Per una segnalazione sul disegno, inizia da [Verifiche](verifiche.md). Se affidi parte del lavoro a un assistente esterno, leggi prima [Server MCP](#server-mcp-in-sola-lettura).

<a id="inizio"></a>
## Una prima commessa, dal rilievo alla consegna

**Apri una scheda di lavoro.** Per ciascun dato registra la fonte, la data, l’unità e quanto è attendibile. Distingui sempre una lunghezza inclinata dalla proiezione orizzontale, l’altezza sopra il tetto dalla quota da terra, la potenza di targa dall’energia prodotta in un intervallo. Se manca una quota, chiedila a chi ha fatto il rilievo. Se devi proseguire, indica in quale variante o revisione l’hai ipotizzata.

**Apri File > Nuovo.** Assegna un nome, individua il sito, verifica il profilo normativo e decidi quali servizi possono ricevere informazioni. Collega l’eventuale commessa locale. Salva il primo `.mer` prima di lavorare sul disegno. Su un documento ricevuto verifica nome, sito, variante e fonte meteo. Usa Salva come per lavorare su una copia.

**Imposta le viste.** In Modellazione lascia pianta e 3D affiancati. Scegli un edificio nell’albero, controlla il contorno evidenziato e leggi le Proprietà. Se manca spazio nascondi temporaneamente un pannello. Per leggere un dislivello isola la zona con il riquadro di sezione. Se un elemento scompare, ripristina il riquadro e inquadra il disegno prima di ricrearlo.

**Passa tra le fasi.** Usa le linguette o la rotella sopra di esse. In Impianto confronta moduli posati, moduli collegati e ingressi. In Producibilità controlla l’anno usato e le cause di perdita. In Consumi verifica l’origine della curva. In Bilancio ed economia confronta scambi, accumulo e ipotesi economiche. In Relazione rileggi le avvertenze e apri il PDF esportato. Un risultato già visibile può riferirsi al calcolo precedente. Aspetta la fine dell’aggiornamento.

<a id="copie"></a>
### Variante, copia e revisione

**Una variante** confronta alternative sullo stesso sito. Dalla configurazione corrente usa Nuova variante da questa, scrivi nel nome il fattore che cambia e modifica una sola famiglia di dati alla volta. Posa, prodotti, schema ed economia possono differire. Edifici, esclusioni, consumi e impostazione della relazione sono condivisi. Se cambi l’ostacolo che fa ombra a due campi hai cambiato la base di entrambe le alternative.

**Una revisione** serve quando si aggiorna la base comune o si congela una consegna. Usa Salva come nuova revisione e verifica il nome nel titolo. Se devi provare due diversi profili di carico, conserva due file. Nel confronto annota anche la data dei dati di partenza e la versione del programma. Per riprendere una sessione chiusa senza il salvataggio atteso controlla quale versione stai aprendo prima di accettare un recupero. Salva la copia recuperata a parte e confrontane le ultime modifiche.

<a id="disposizione"></a>
### Disposizione e tastiera

Il pannello Progetto serve a riconoscere e selezionare, Proprietà modifica l’oggetto attivo. Nella stessa finestra la chiusura dell’albero si conserva cambiando fase. Alla riapertura Progetto e Proprietà tornano disponibili, sui rispettivi lati oppure insieme a destra se la finestra è stretta. La larghezza delle colonne e le scelte manuali di Verifiche per fase possono essere ripristinate dal profilo locale. Filtri e riga corrente delle verifiche appartengono alla finestra. Evita di usare due finestre come se sincronizzassero le preferenze in tempo reale.

Per una prova ripetibile annota il nome del comando, oltre alla combinazione di tasti. In un campo di testo Annulla può intervenire sulla bozza in corso. Conferma o lascia il campo prima di annullare una modifica geometrica. Se una scorciatoia sembra inattiva leggi la combinazione salvata e verifica prima il fuoco, la fase e la selezione.

<a id="i-capitoli"></a>
## I capitoli

1. [Modellazione](1-modello.md): il sito, gli edifici, i sottocampi, le esclusioni, la posa dei moduli.
2. [Impianto](2-impianto.md): gli inverter e le stringhe.
3. [Producibilità](3-producibilita.md): l'anno ora per ora, i risultati, le perdite.
4. [Consumi](4-consumi.md): da dove vengono i consumi e che forma hanno.
5. [Bilancio ed economia](5-bilancio.md): autoconsumo, bolletta, flussi di cassa.
6. [Relazione](6-relazione.md): gli elaborati.
7. [Verifiche](verifiche.md): i livelli, le fonti, «Correggi».
8. [Laboratorio di progettazione](laboratorio.md) con undici file di esercitazione.
9. [Repertorio dei comandi](comandi.md) con i tasti predefiniti.
10. [Manuale operativo per l’agente](agente.md) per Meridio e i client MCP.

<a id="come-chiedere-aiuto"></a>
## Come chiedere aiuto

- **Aiuto contestuale.** Apri il «?» accanto a un gruppo delle Proprietà o a un risultato. Il riquadro mostra la spiegazione e, quando disponibile, la fonte. Se Meridio è attivo, **Chiedi a Meridio** apre la conversazione con la domanda già scritta. Puoi modificarla prima di inviarla.
- Per approfondire, scegli il capitolo nell’indice di questo manuale. Per seguire un calcolo, apri **Come è calcolato** nella pagina dei risultati. Il riquadro di aiuto non offre collegamenti diretti a queste due destinazioni.
- **F1** spiega il campo che ha la tastiera, in tutta la finestra.
- **Maiusc+F1** («Che cos'è?») trasforma il puntatore in un punto di domanda: il clic successivo spiega ciò che tocca.
- **Ctrl+?** apre l'elenco delle scorciatoie da tastiera.

I tre comandi stanno anche nel menu Aiuto: un tasto F non è mai l'unica via (sui portatili i tasti F sono spesso tasti multimediali).

**Vista > Schermo intero** (F11) porta la finestra su tutto lo schermo, senza cornice e barra delle applicazioni; F11 di nuovo la riporta com'era, ingrandita o al suo posto. Esc non esce dallo schermo intero, perché serve agli strumenti. All'avvio la finestra non parte mai a schermo intero.

<a id="menu-del-testo"></a>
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

<a id="impostazioni"></a>
## Impostazioni

Apri **File > Impostazioni** con `Ctrl+,`. Modifica un valore per volta. Le preferenze si applicano subito. Per tornare indietro usa Annulla l’ultima modifica. Il ripristino dei valori predefiniti riguarda la sezione aperta e richiede conferma. Una scelta salvata nel profilo locale può essere diversa su un altro computer.

<a id="scrivania"></a>
### Aspetto, navigazione e tastiera

In **Aspetto** scegli tema, colore, fondi, carattere, dimensione del testo e densità degli elenchi. Aumenta il testo davanti a una tabella con unità lunghe, poi controlla che i valori si leggano. Regola tratto, colore e secondo colore delle icone. Sul portatile valuta la posizione della barra della fase, la barra dei menu e l’ingombro dell’aiuto. Riduci il movimento o le animazioni nel cambio di fase secondo necessità. Distingui la rappresentazione delle stringhe dalla loro assegnazione elettrica.

In **Navigazione** prova lo stile del mouse, l’orbita e il centro dell’orbita su uno spigolo. Con Mostra il perno al passaggio attivo, ingrandisci e controlla che il riferimento resti sotto il puntatore. La mappa sul terreno usa il servizio cartografico. In **Tastiera** cerca un’azione per nome, assegna la combinazione, risolvi eventuali conflitti e riprovala dopo aver lasciato la casella di ricerca.

<a id="consensi"></a>
### Riservatezza, autorizzazioni e fonti esterne

**Decidi prima dell’apertura.** Se il mandato richiede un lavoro locale, controlla in Riservatezza gli interruttori generali di ricerca del sito, meteo, tasselli e aggiornamenti. Lavora con progetto riservato. Disabilita i collegamenti esterni e usa dati locali verificati. L’indicazione Riservato è una regola d’accesso del programma. Per proteggere le copie esportate e la cartella condivisa devi curare anche destinazione e permessi.

**Indirizzo.** La ricerca invia a Nominatim il testo cercato. Nel progetto riservato inserisci le coordinate localmente. Controlla l’anteprima del sito prima di iniziare. Il nome dato al progetto non determina la sua posizione.

**Cartografia.** Le richieste ai servizi delle mappe rivelano l’area visualizzata. Se le mappe sono disattivate in generale, un permesso locale non basta. Se il progetto è riservato serve anche il consenso specifico. Una tessera già in cache può restare visibile dopo la revoca. In Mappe scegli la fonte iniziale, controlla le fonti della mappa e regola il velo sulla mappa per distinguere il disegno. Evita di condividere URL personalizzati che contengano credenziali.

**Meteo.** PVGIS riceve le coordinate. Se devi consentire soltanto questo servizio su un progetto riservato, lascia spente le mappe e abilita separatamente meteo e consenso del progetto. Anche il ripiego su OneBuilding ha il suo consenso. La scelta della stazione avviene localmente e il fornitore vede la richiesta dell’archivio scelto. La provenienza va verificata sul risultato. Con un EPW già disponibile confronta periodo e distanza prima di sostituirlo.

**Assistenti.** Distingui il modello locale, il profilo cloud e il client MCP. Il permesso per la cartografia non abilita nessuno di questi. Verifica letture, allegati e destinatario anche se usi un client sullo stesso PC. Un client può inoltrare contenuti a un fornitore remoto. Revocare un consenso limita le comunicazioni successive, senza ritirare ciò che è già stato trasmesso.

<a id="operativo"></a>
### Conversazione, relazione e prestazioni

In **Assistente** decidi se preparare Meridio all’avvio e se agganciare la conversazione ai pannelli. Se la lasci mobile, regola larghezza del fumetto e altezza del fumetto prima di iniziare una revisione a due viste. Verifica modello e tipo di server locale, profili cloud e consensi. Se attivi la lettura delle risposte scegli voce, chi parla, tono e velocità. Per il motore locale Kokoro controlla modello di Kokoro e Python per Kokoro. Prova con una frase priva di dati di progetto.

In **Relazione** imposta il profilo del progettista da usare per i progetti che non ne scelgono uno. Esamina poi l’intestazione nel progetto aperto. Il profilo del professionista, il profilo normativo e la scelta dei capitoli sono tre impostazioni diverse.

In **Prestazioni** parti dalla memoria automatica. Con un campus esteso prova il risparmio di memoria e controlla la qualità dei bordi nel 3D separatamente. Se ricalcoli l’anno in sottofondo, imposta i secondi senza modifiche prima di cominciare e il numero di processi da usare. Su un portatile verifica anche l’attesa a batteria. Per misurare l’effetto ripeti lo stesso gesto e non cambiare geometria o meteo tra i due tentativi.

<a id="clienti-e-commesse"></a>
## Clienti e commesse

**File > Clienti e commesse** mostra tre colonne: clienti, commesse e dettaglio con progetti e cartelle collegati. **Nuovo cliente** e **Nuova commessa** li aggiungono senza finestre separate. Il codice commessa è di cinque cifre e resta testo, quindi conserva gli zeri iniziali. Il registro è un database SQLite sul PC, con transazioni e una copia `.bak` aggiornata dopo ogni scrittura. Se il database non si apre, Meridiana avvisa senza sovrascriverlo e usa un registro temporaneo, così i progetti restano utilizzabili.

In **File > Nuovo**, nei dati facoltativi, scegli cliente e commessa. Il nome del cliente va nella relazione; una commessa riservata ferma ricerca online e tessere già quando la scegli. Al salvataggio Meridiana collega il file alla commessa e scrive nel progetto gli id della serie, dal formato 18: salvare R02 e riaprire R01 conserva lo stesso collegamento.

**File > Apri** apre un progetto Meridiana (.mer) o un progetto PVsyst (.PRJ, anche con Ctrl+I): il progetto PVsyst e le sue varianti diventano un progetto nuovo, e Meridiana dice prima che cosa ha approssimato o non ha trovato. Gli altri file si importano dove servono: il modello IFC in Modellazione (tendina del pulsante Edificio, «Da IFC»), i moduli (.PAN) e gli inverter (.OND) di PVsyst dai rispettivi cataloghi in Impianto («Importa da PVsyst…»), anno tipo e orizzonte di PVGIS in Producibilità, la curva di carico in Consumi, un'immagine sotto il disegno dal menu Sfondo della barra della pianta.

<a id="registro"></a>
### Registro e cartelle condivise

Nella pagina del registro, **Collega cartella** aggiunge una cartella esistente alla commessa senza spostare file. Ogni cartella ha la sua casella: solo quando la attivi Meridiana scrive e aggiorna `.meridiana-commessa.json`. Disattivarla rimuove il manifesto e la sua copia. Una commessa riservata non ha mai un manifesto. Se una cartella non è raggiungibile, l'errore viene mostrato e l'operazione viene ritentata alla scrittura successiva, senza fermare le altre cartelle.

**Esporta registro** crea un JSON di clienti, commesse, progetti e cartelle. Se contiene commesse riservate, Meridiana avvisa che il file non è cifrato prima di scriverlo. I consensi delle cartelle non viaggiano nel file: restano locali e una cartella importata parte sempre senza manifesto. Cambiando percorso o commessa serve un nuovo consenso. **Importa registro** mostra prima nuovi, aggiornati, invariati e conflitti. **Applica importazione** unisce per id e conserva i record che non sono nel file; codici, percorsi o campi non validi bloccano tutto, senza doppioni silenziosi o scritture parziali.

<a id="posa-pensiline-e-modello-bim"></a>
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

<a id="dimensionamento-e-limiti-del-calcolo"></a>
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

<a id="prodotti"></a>
### Dati di catalogo e accumulo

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

<a id="esportazione-della-variante-fv"></a>
## Esportazione della variante FV

**File > Esporta la variante FV (JSON)…** salva una copia autonoma della variante attiva nel nucleo FV 0.1.0. Per esportarne un'altra, selezionala e ripeti il comando scegliendo un file nuovo. Il JSON contiene i moduli effettivamente posati, i gruppi di posa, gli inverter configurati e i collegamenti rappresentabili, nell'ordine della stringatura di Meridiana. L'ordine non certifica la polarità ai morsetti.

L'estensione del documento elenca la copertura e le omissioni, tra cui altri dati delle varianti, strutture, ottimizzatori, risultati e allegati. I rack fissi sono descritti dalle proprie file di moduli. Negli altri sottocampi il tavolo di scambio corrisponde alla fila e alla sua faccia. Il progetto `.mer` conserva tutti i dati di lavoro.

Gli identificativi delle successive esportazioni si appoggiano al registro `pv-export-identities` nei dati del profilo Meridiana. Conserva quel registro per proseguire le esportazioni con gli stessi ID. Le pose automatiche identificano le posizioni della griglia. Gli inverter uguali e scollegati sono distinguibili solo come unità numerate. Le identità che il formato nativo non distingue, per esempio una sostituzione con la stessa chiave tra due esportazioni, richiedono un riscontro nel progetto di origine.

Con la variante di origine aperta in un progetto `.mer` salvato, usa **File > Importa i collegamenti FV (JSON)…** per confrontare una proposta con la revisione esportata dallo stesso profilo. L’anteprima indica la copertura, i cambi di destinazione MPPT e di ordine in serie delle stringhe esistenti e gli eventuali conflitti. Le stringhe mantengono i propri moduli. In assenza di conflitti, **Salva la copia del progetto…** applica insieme le modifiche in un nuovo file.

La riesportazione della copia conserva le estensioni facoltative compatibili e riporta gli eventuali risultati ricevuti come storici, con l’impronta del loro ingresso. Il salvataggio si blocca se una dipendenza è incompatibile, un’estensione sconosciuta è critica o i file sono cambiati dopo l’anteprima.

<a id="profili-della-relazione"></a>
## Profili della relazione

Oltre a Completa e Compatta, puoi scegliere **Presentazione al cliente**, **Revisione del progetto elettrico**
oppure **Energia e ipotesi di calcolo**, poi adattare i capitoli. I tre nuovi profili mantengono le verifiche.
Le tabelle ripetono l'intestazione tra pagine e il registro esplicita formule, ingressi, unità, fonti e risultati.

<a id="come-leggere-i-numeri"></a>
## Come leggere i numeri

Ogni numero dice da dove viene, con uno di sei tipi di fonte: un valore scritto da te; un valore predefinito di Meridiana, detto come tale; un dato (PVGIS, una scheda tecnica, un catalogo); una norma con edizione, articolo e pagina; un modello pubblicato (Perez 1990, il modello termico di PVsyst); il risultato di un passo precedente. «Come è calcolato», in ogni pagina dei risultati, mostra i passi con le formule; la relazione PDF li riporta e in fondo elenca i valori ancora predefiniti.

<a id="meridio-lassistente"></a>
## Meridio, l'assistente

Per provare Meridio seleziona un oggetto e chiedi «Quale dato di questa verifica è ancora una stima?». Apri la fonte citata e confronta il valore con il campo nella finestra. Per una proposta di modifica chiedi di identificare oggetto, valore attuale e nuovo valore. Controlla la differenza prima di applicarla.

- **Meridio** nella barra di stato accende e spegne il personaggio. Il pulsante indica lo stato e il suggerimento dice quale azione esegue. La scelta vale anche in Impostazioni > Assistente e viene ricordata al riavvio.
- **Ctrl+L**, o un clic sul personaggio, apre la conversazione. Se Meridio è spento, Ctrl+L lo accende e apre la conversazione. Meridio legge il progetto (verifiche, risultati, regole, il manuale) e risponde con le fonti; se una cifra viene da un valore di serie o da una stima lo dice; non cambia niente da solo: propone, e la proposta si applica con un clic e si annulla con Ctrl+Z.
- **Da dove prende norme e soglie**: solo dalle fonti che il programma porta con sé, cioè le regole e le verifiche con le loro fonti, le 80 attività dell'Allegato I del DPR 151/2011, questo manuale e i documenti che gli alleghi. Risponde prima alla domanda, poi dice su che cosa si fonda e quali dati del progetto ha letto; se la risposta dipende da un dato che non ha, dice che cosa succede in ogni caso e chiede quel dato. Se nessuna fonte ha la risposta lo dice e nomina il documento che la darebbe: una cifra a memoria non la scrive.
- **Scelta del modello.** Meridio usa il modello locale del PC come impostazione iniziale. In **Impostazioni > Assistente** puoi configurare un profilo cloud per GPT / OpenAI, Claude / Anthropic, Qwen / Alibaba Cloud, Gemini / Google, Kimi / Moonshot, Mistral o DeepSeek. Verifica il modello e l’indirizzo API, inserisci la chiave e autorizza il fornitore scelto. Per un progetto riservato Meridio usa solo il modello locale.

<a id="allegati"></a>
### Documenti e immagini in conversazione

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

<a id="progetti-e-attività-locali"></a>
### Progetti e attività locali

- Meridio cerca nei file `.mer` delle cartelle collegate alle commesse. L'indice resta sul PC e si aggiorna in secondo piano. Puoi cercare per testo, commessa, cliente, tipo, potenza, data o distanza. «L'ultimo capannone simile» mostra una sola revisione valida per serie e spiega tipo, potenza, montaggio, inclinazione, distanza e revisione: è un aiuto alla ricerca, non una valutazione tecnica.
- Prima di aprire, Meridio mostra una scheda con percorso e revisione. Solo **Apri** prosegue, con la solita richiesta di salvare o scartare il lavoro non salvato. **Annulla** in quella richiesta conserva progetto e scheda.
- **Elenca attività** legge testo, scadenza e stato dal registro locale. Creazione e completamento passano sempre da una scheda di conferma; Meridio non completa attività da solo.
- L’indice resta sul PC. Per le ricerche tramite un modello cloud, Meridio esclude i progetti riservati dai risultati e sostituisce con alias i nomi, i percorsi e i codici di commessa riconosciuti. Le domande sui progetti riservati restano sul PC. Quando passi dal modello locale al cloud o cambi fornitore o indirizzo API nel cloud, il primo invio avvia una nuova conversazione senza trasmettere la cronologia precedente.

<a id="un-modello-locale-in-pochi-passi"></a>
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

<a id="installare-e-aggiornare"></a>
## Installare e aggiornare

- **Windows**: l'installer `meridiana-setup-vX.Y.Z-windows-x64.exe` delle versioni pubblicate su GitHub installa il programma solo per te, senza diritti di amministratore, e apre i file `.mer` con Meridiana; lo zip portabile è lo stesso programma in una cartella. Le impostazioni restano in `%APPDATA%\Meridiana`, le copie di ripristino e le cache in `%LOCALAPPDATA%\Meridiana`: la disinstallazione non le tocca.
- **Linux** · Per l’installazione Flatpak verifica la provenienza del deposito e il ramo stabile. Per una nuova installazione dal deposito condiviso, usa il remoto `neitela` con il descrittore `https://flatpak.neitela.com/neitela.flatpakrepo`. Se hai già configurato il remoto `neistar`, continua a usarlo senza aggiungere `neitela`. L’identificatore del ramo è `io.github.daniel_g_carrasco.meridiana//stable`.
- **Meridio.** Per un progetto riservato usa il modello locale. Se scegli un modello cloud, fornisci la chiave API e dai il consenso, per i progetti non riservati Meridio invia all'indirizzo API configurato la conversazione e i dati letti per rispondere, come riepiloghi, verifiche e risultati. Sostituisce con alias gli identificativi riconosciuti e chiede conferma per inviare il testo estratto dai documenti e le immagini allegate, anche quando li reinvia nella stessa conversazione. Le immagini possono mostrare nomi o indirizzi. Meridio invia questi contenuti senza caricare il file del progetto.
- **Client MCP.** Il [server in sola lettura](#server-mcp-in-sola-lettura) consente al client di leggere i progetti in elenco tramite il rispettivo handle, secondo i permessi per i riservati. Il riepilogo può includere nome del progetto, indirizzo del sito e nomi degli edifici. Il client può inoltrare i dati a servizi esterni, anche nel cloud. Le modifiche richiedono una [sessione aperta di Meridiana](#sessione-aperta-di-meridiana) abilitata alla scrittura. Di norma Meridiana chiede conferma per ogni intervento. Puoi autorizzare la sessione entro i limiti descritti in quella sezione.

<a id="aggiornamenti-documenti-e-assistenza"></a>
## Aggiornamenti, documenti e assistenza

In Impostazioni > Riservatezza puoi consentire il controllo degli aggiornamenti e, su Windows installato,
l’installazione automatica di aggiornamenti firmati. Un progetto con modifiche da salvare blocca
l’installazione; puoi annullare il download o disattivare il consenso. Le versioni portatili e da sorgenti
si aggiornano manualmente. Flatpak segue il repository configurato e il centro software del sistema:
un nuovo numero di versione su GitHub non dimostra che esista un Flatpak installabile.

Da Aiuto o File > Aiuto puoi avviare la visita guidata e preparare una segnalazione. Meridio riconosce
anche «Avvia la visita guidata» e «Segnala un bug» senza collegarsi a un modello. La visita può essere
saltata, sospesa e ripresa; non modifica il progetto. Per provarla senza passare dal menu: `meridiana --tour 5` la apre al quinto passo (il numero o il nome del passo), `meridiana --tour nuovo` simula il primo avvio; usano impostazioni temporanee e non toccano le tue. La segnalazione mostra una bozza modificabile,
con dati di sistema facoltativi, contesto e righe diagnostiche scelti. L’anteprima oscura percorsi e
credenziali riconosciuti: controllala sempre. Apri bozza su GitHub apre un modulo pubblico, senza
inviare la segnalazione. Puoi invece copiare o salvare la bozza in un nuovo file.

<a id="server-mcp-in-sola-lettura"></a>
## Server MCP

Distingui la lettura di un file autorizzato dalla connessione alla finestra. Prima di scrivere un mandato operativo leggi il [manuale per l’agente](agente.md).

<a id="lettura-del-progetto-salvato"></a>
### Lettura del progetto salvato

Da un checkout installa le dipendenze opzionali con `python -m pip install ".[mcp]"`. Configura il client per avviare `python -B -m meridiana.app.mcp` come processo separato su stdio. Passa percorsi assoluti a `--profile` e `--allowlist`. Usa un profilo già esistente, esterno alle cartelle dei progetti autorizzati. Il server legge le preferenze da `quick-profile/config/config.json` in quel profilo.

Prepara un elenco JSON privato, leggibile dal tuo account e dagli amministratori di sistema. Indica i singoli file da autorizzare. Genera ogni handle con `python -c "import secrets; print(secrets.token_hex(16))"` e sostituisci il valore nell’esempio Windows.

`{"version": 1, "projects": [{"handle": "4591fe12c4ec5f2cb025f8df87af504a", "path": "C:\\MCP\\documents\\example.mer"}]}`

Su Linux restringi i permessi con `chmod 600`. Su Windows rimuovi l’ereditarietà dall’ACL del solo elenco, assegna la lettura al tuo account e mantienilo come proprietario. Il server rifiuta elenchi condivisi o con permessi non verificabili.

Passa al client l’handle. `get_active_project` apre la fotografia su disco e restituisce revisione, modalità `headless_read_only`, disponibilità e `dirty=false`. `project_summary`, `read_checks`, `read_selection`, `read_results` e `read_pedigree` richiedono handle e revisione. `search_manual` consulta il manuale pubblico con il profilo indicato nella richiesta, `it` per Italia, `at`, `be`, `ch`, `de`, `es`, `fr`, `gb`, `nl`, `pt`, `generic` per Standard o `pl` per Polonia. Il profilo determina quali sezioni puoi trovare, indipendentemente dalla lingua del manuale. `read_more` usa l’ID di risposta, il numero di pagina e il contesto originale. Le pagine occupano al massimo 16 KiB, scadono dopo cinque minuti e sono accessibili dal processo che le ha emesse.

I risultati annuali e la genealogia di calcolo assenti tornano `not_computed`. Le verifiche non salvate tornano `pending`. La selezione è vuota con motivo `headless_no_selection`. I numeri disponibili conservano unità e rapporti.

In **Impostazioni > Riservatezza > Accesso MCP ai progetti riservati**, **Chiedi** è il valore iniziale. Il client deve supportare la conferma. Il consenso vale per processo, handle e revisione. In assenza di supporto, il server risponde con `consent_required`. **Blocca sempre** nega ogni lettura riservata. **Consenti sempre** autorizza la lettura dei riservati presenti nell’elenco. L’avviso indica che il client potrebbe inoltrare i dati a servizi esterni o nel cloud.

Il server registra ogni lettura di progetto in `mcp-audit.log` prima di consegnare i dati. L’audit contiene identificativi opachi, strumento, protocollo ed esito. Se la registrazione fallisce, il server nega la lettura. Cambiare file, elenco o politica revoca consensi e pagine. La risposta `stale_context` richiede una nuova apertura. Chiudere il client o stdin termina il processo.

<a id="sessione-aperta-di-meridiana"></a>
### Sessione aperta di Meridiana

Apri il progetto in Meridiana e scegli **Aiuto > Collega un assistente…**. Scegli che cosa può fare l’assistente: **Sola lettura** oppure **Lettura, navigazione e modifiche**. Meridiana copia negli appunti una riga con il codice della sessione. La prima volta usa **Copia per Claude Code** o **Copia per Codex**, incolla la riga in un terminale e riavvia il client. Alle connessioni successive basta **Copia il codice** e riavviare il server nel client. Il codice vale per un solo client e smette di funzionare quando la finestra si scollega. Meridiana non scrive mai nei file del client.

Da un checkout installa le dipendenze opzionali con `python -m pip install ".[mcp]"`. Il client avvia il lanciatore che Meridiana tiene nella sua cartella dei dati: esegue `python -m meridiana --mcp --window clipboard` con la stessa installazione della finestra. Con il **Flatpak** il lanciatore esegue `flatpak run --command=meridiana io.github.daniel_g_carrasco.meridiana` e il canale sta in `$XDG_RUNTIME_DIR/app/io.github.daniel_g_carrasco.meridiana`.

Il client legge il progetto aperto, comprese le modifiche ancora da salvare. Per impostazione iniziale, prima di applicare una proposta, annullare o ripetere un passo, Meridiana mostra nella finestra le operazioni e i valori prima e dopo. Scegli **Sì** per procedere. **No** è preselezionato. Anche Invio, Esc o 60 secondi senza risposta equivalgono a No.

Per autorizzare le successive operazioni di modifica, spunta **Consenti per questa sessione** nella finestra di Meridiana prima di scegliere **Sì**. Dal modulo del client puoi rispondere solo Sì o No. Finché la fiducia è attiva, nella barra di stato compare un lucchetto aperto. Fai clic sul lucchetto per revocarla. Meridiana chiede comunque conferma per annullare o ripetere un passo eseguito a mano. Torna a chiederla dopo 30 richieste autorizzate automaticamente in 60 secondi o 500 nella sessione.

Per un progetto riservato valgono le scelte in **Impostazioni > Riservatezza**. Con **Blocca sempre** il collegamento è precluso. Con **Chiedi** leggi l’avviso prima di scegliere. **Aiuto > Collega un assistente…** offre anche **Togli la fiducia** e **Scollega**. Aprire un altro progetto scollega l’assistente.

| Strumento | Operazione nella sessione aperta |
| --- | --- |
| `open_document` | Handle, revisione e riepilogo del progetto aperto. |
| `project_summary`, `read_selection`, `read_checks`, `read_results`, `read_pedigree` | Leggono progetto, selezione, verifiche, risultati e provenienza in memoria. |
| `search_manual`, `read_more` | Consultano il manuale e le pagine di una risposta lunga. |
| `edit`, `fix` | Mostrano l’anteprima di una modifica consentita (edifici, sottocampi, esclusioni, energia, consumi, economia) o della correzione diretta di una verifica. |
| `propose_group` | Mostra l’anteprima di un gruppo ordinato di `edit` e `fix`. |
| `apply_change` | Applica la proposta come un solo passo di Annulla, dopo la conferma o in base alla fiducia concessa alla sessione. |
| `change_status` | Legge l’esito di una proposta. |
| `undo`, `redo` | Annullano o ripetono un passo secondo le regole di conferma della sessione. |

Se il progetto cambia tra anteprima e conferma, la risposta è `stale_context`: rileggi e prepara una nuova anteprima. Le modifiche MCP entrano nello storico della finestra. Per scriverle su disco usa **Salva**, **Salva con nome** oppure **Salva come nuova revisione** (Ctrl+Maiusc+R), che scrive un file nuovo accanto con il suffisso `_R01`, `_R02`… e lascia il precedente com’era. Il registro tecnico `mcp-audit.log`, nella cartella di stato del profilo, annota modifiche e risposte senza titoli, percorsi o valori di progetto. Richieste fino a 32 KiB, risposte fino a 16 KiB. Le correzioni che lanciano comandi, calcoli o richieste di rete restano nella finestra.
