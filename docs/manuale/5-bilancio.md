<a id="5-bilancio-ed-economia"></a>
# 5. Bilancio ed economia

Per un centro logistico con baie di carico rivolte a est e magazzino a ovest, la soluzione che produce di più può lasciare scoperto l'avvio dei nastri al mattino. Parti dalla variante senza batteria e senza vincolo di immissione. Calcola la produzione con il meteo scelto, verifica i turni in [Consumi](4-consumi.md) e apri **Bilancio ed economia** con Ctrl+5. Dopo ogni modifica usa **Calcola** e controlla la variante, la fonte e il riepilogo dell'impianto calcolato prima di confrontare le cifre.

<a id="autoconsumo"></a>
## Autoconsumo

L'indicatore risponde a una domanda del produttore. Di tutta l'energia prodotta, quanta arriva ai carichi locali, direttamente o dalla batteria? Senza accumulo, in un'ora da 6 kWh prodotti e 2 kWh richiesti si usano sul posto 2 kWh e si immettono 4 kWh. Se nell'ora successiva mancano il sole e l'accumulo e servono altri 3 kWh, quei 3 kWh vengono dalla rete. Sulle due ore l'autoconsumo è 2 su 6, circa il 33%. Sottrarre consumi e produzione del bimestre nasconderebbe questo scambio.

In **Bilancio** leggi per prima la ripartizione mensile della produzione. Con accumulo la parte autoconsumata della barra indica l'uso diretto e **In batteria** indica la carica. Nel riquadro percentuale conta invece l'energia effettivamente restituita ai carichi oltre a quella diretta. Non sommare carica e scarica come due impieghi utili della stessa energia.

<a id="autosufficienza"></a>
## Autosufficienza

Dal lato dell'utenza, i 2 kWh coperti nell'esempio soddisfano il 40% dei 5 kWh richiesti. Nella seconda ripartizione di **Bilancio** somma, per ogni mese, l'apporto diretto, quello dalla batteria e quello dalla rete. Devi ritrovare il consumo del mese. Se l'autoconsumo è alto ma l'autosufficienza bassa, esamina l'ampliamento sulle falde ancora libere. Se vendi già molto mentre acquisti la sera, prova un orientamento più tardivo o lo spostamento dei carichi prima di dimensionare l'accumulo.

In **Anno** ogni colonna rappresenta un giorno e ogni riga un'ora di energia usata sul posto. Una zona chiara o scura va letta sulla scala del grafico. Per interpretare una pausa nel fine settimana confronta lo stesso periodo con **Consumi > Anno**. Se i frigoriferi continuano ad assorbire e manca l'apporto solare, controlla il registro orario. Se cala anche la domanda, il limite è l'utilizzo del sito.

<a id="imporre-un-limite-allo-scambio"></a>
### Imporre un limite allo scambio

Nelle proprietà economiche, sotto **Energia immessa**, distingui **nessun limite** da zero nel **Limite di immissione**. Zero esclude ogni immissione. Inserisci il vincolo in kW, ricalcola e cerca il dettaglio dei kWh tagliati. Nell'ora da 6 kWh dell'esempio, senza batteria e con limite di 1 kW, si usano 2 kWh, se ne immette 1 e se ne tagliano 3. La produzione disponibile resta 6 kWh. Per chiudere il conto devi aggiungere il taglio alle parti della barra.

Il limite interviene dopo il consumo diretto e la carica. Se una pensilina per parcheggio alimenta ricariche solo nei feriali, controlla separatamente le domeniche estive. Una batteria già piena al sabato non può assorbire indefinitamente il surplus. Il passo orario consente una stima energetica. Per valutare transitori e regolazione del dispositivo di limitazione occorrono dati e verifiche separati.

<a id="configurare-una-batteria-reale"></a>
### Configurare una batteria reale

In **Impianto > Accumulo > Configura** usa **Scegli batteria…**. Identifica il sistema completo e la sua energia utilizzabile. Per un intervento su impianto esistente con convertitore indipendente scegli il collegamento AC e una batteria dichiarata per tale uso. Per il collegamento DC seleziona l'inverter ibrido del progetto in **Inverter dell'accumulo**. Se non compare quello previsto, controlla prima gli inverter installati nella variante.

Indica quanti **Sistemi batteria completi in parallelo** sono previsti. Due sistemi da 5 kWh utilizzabili danno 10 kWh se l'abbinamento lo consente. Non usare il numero dei moduli interni del singolo sistema. Un convertitore condiviso può limitare la potenza anche quando cresce la capacità. Per il rendimento serve il dato di ciclo completo riferito al lato AC, dichiarato nella scheda su questa base o inserito dal progettista. Un rendimento di sola scarica è insufficiente.

Leggi l'esito prima di applicare. Con **Configurazione incompatibile** correggi collegamento, modello o quantità. Con **Compatibilità sconosciuta** cerca evidenza per i modelli esatti, anche a parità di marca. Anche un abbinamento documentato può mancare dei limiti di tensione, corrente, potenza di carica o scarica o della quantità ammessa. Se il calcolo si ferma, completa i dati documentati oppure torna al caso senza accumulo. Dopo la sostituzione di un inverter ibrido rifai l'associazione. Per disattivare il sistema dalla stessa finestra usa **Rimuovi accumulo**.

Premi **Applica configurazione accumulo** e verifica in **Bilancio ed economia > Accumulo** il modello, **Quanti** e il costo installato per kWh utilizzabile. Da qui puoi anche richiamare il catalogo o scegliere **Nessuna batteria**. Se cambi la quantità, ricontrolla i limiti in Impianto. Dopo il calcolo confronta capacità ed energia fornita ai carichi nel riepilogo. La prima misura quanto puoi immagazzinare in una volta, la seconda somma le scariche dell'anno.

<a id="controllare-il-ciclo-giornaliero"></a>
### Controllare il ciclo giornaliero

Il bilancio parte con accumulo vuoto. Carica sull'eccedenza fotovoltaica e scarica sulla domanda residua entro i limiti di potenza e capacità. In un ciclo completo ideale per la verifica, 4 kWh assorbiti con rendimento di ciclo del 90% possono restituire 3,6 kWh, se vi sono domanda e tempo sufficienti. A fine periodo considera anche la carica rimasta. Nel confronto usa lo stesso stato iniziale e verifica le prime ore utili nel registro.

Il programma usa produzione AC e rendimento equivalente di ciclo applicato una sola volta anche con collegamento DC. Non accredita il recupero del taglio dell'inverter. Non attribuire al risultato arbitraggio sui prezzi, carica notturna dalla rete o autonomia in emergenza. Se la batteria rende poco, cerca prima ore di eccedenza, poi ore di prelievo successive. In una scuola chiusa per settimane può mancare proprio la seconda condizione.

<a id="il-primo-anno"></a>
## Il primo anno

Apri **Bolletta** e confronta mese per mese le colonne senza e con impianto. Il calcolo riguarda la parte variabile valorizzata ai prezzi immessi. Con 100 kWh evitati a 0,25 €/kWh il risparmio è 25 €. Se nello stesso periodo vendi 40 kWh a 0,10 €/kWh, i 4 € di vendita sono un ricavo distinto. Non sottrarli di nuovo dalla colonna con impianto. Somma le differenze mensili e confrontale con **Risparmio, primo anno**, tenendo conto degli arrotondamenti.

<a id="simulare-una-comunità-energetica"></a>
### Simulare una comunità energetica

Con il profilo italiano conserva una variante di riferimento e attiva **L'impianto è in una comunità (CER)** nell'altra. Specifica quota condivisa, prezzo zonale atteso in €/MWh, TRASE in €/kWh e contributo in conto capitale in percentuale. Controlla la zona ricavata dall'indirizzo o scegli esplicitamente Nord, Centro o Sud e isole. In **Come è calcolato** verifica zona, tariffa e incentivo separatamente dalla vendita.

Su 1.000 kWh immessi, una quota del 60% dà 600 kWh condivisi nel modello. La stima applica la quota alle immissioni annue, senza ricostruire ora per ora i prelievi degli altri membri. Un limite di immissione o un accumulo possono ridurre questa base. Il modello applica la tariffa premio e la componente TRASE all'energia condivisa per i primi vent'anni dell'analisi. Il contributo incide sulla correzione della tariffa e non viene automaticamente sottratto dall'investimento. Documenta a parte l'ammissibilità e l'origine delle ipotesi.

<a id="valore-attuale-netto"></a>
## Valore attuale netto

In **Parametri finanziari** definisci durata, tasso di attualizzazione, crescita del prezzo dell'energia, crescita dei costi di gestione e degrado dei moduli. Per il profilo italiano i valori iniziali sono 25 anni, 4% di attualizzazione e 2% annuo per entrambe le crescite. Il valore meno uno nel degrado richiede il dato di scheda. Se manca, il calcolo usa lo 0,4% annuo. Il degrado riduce la produzione dal secondo anno. Tienilo distinto dalla perdita iniziale per esposizione alla luce.

Nel valore attuale netto (VAN) il costo iniziale pesa per intero. Un incasso netto di 104 € fra un anno al 4% vale oggi 100 €. Il programma somma i flussi attualizzati e sottrae l'esborso iniziale. Un VAN positivo indica margine alle condizioni scelte. Per capire se la decisione dipende dalla crescita dei prezzi, ripeti il calcolo in una variante con crescita nulla, lasciando invariato il resto. Controlla la differenza di VAN insieme ai kWh, che in questa prova devono restare gli stessi.

<a id="il-rendimento"></a>
## Il rendimento

In **Investimento e costi di gestione** scegli tra costo chiavi in mano per kWp e totale dell'offerta. Un totale positivo prevale e si intende comprensivo della batteria. Senza totale, a 10 kWp per 1.300 €/kWp si aggiungono, per esempio, 5 kWh utilizzabili a 650 €/kWh. Il riquadro **Investimento** deve indicare 16.250 €. Con un'offerta completa da 15.000 € deve indicare 15.000 €. Quando rimuovi l'accumulo aggiorna anche il totale dell'offerta.

Nel profilo italiano la gestione parte da 20 €/kWp annui. La sostituzione dell'inverter parte dall'anno 12 a 150 €/kW di potenza AC. Imposta anno e costo secondo l'offerta, oppure anno zero per escludere l'evento. Con 8 kW AC cerca 1.200 € di sostituzione nell'anno scelto. L'eventuale **Detrazione fiscale in 10 anni** ripartisce la percentuale dell'investimento in dieci quote uguali. Inseriscila soltanto come ipotesi documentata.

In **Anno per anno** cerca la flessione del flusso netto quando si sostituisce l'inverter e l'effetto della fine delle detrazioni. In **Flusso di cassa** osserva dove il cumulato recupera l'investimento. Distingui il tempo di ritorno semplice da quello attualizzato indicato nel dettaglio. Se il recupero cade fuori dall'orizzonte, riportalo come tale. Allungare l'analisi cambia l'ipotesi economica.

Il **Tasso interno di rendimento** è il tasso che annulla il VAN. Se il programma non lo determina, esamina i segni dei flussi e usa il VAN al tasso dichiarato. Il **Costo livellato** rapporta investimento, gestione e sostituzione attualizzati alla produzione attualizzata. Riguarda tutti i kWh prodotti, anche quelli che non evitano un acquisto. Con immissioni limitate controlla quindi anche il taglio e il risparmio effettivo.

<a id="prezzi"></a>
## Prezzi

In **Energia acquistata** immetti per F1, F2 e F3 il costo variabile evitabile, comprese le imposte pertinenti. Tieni fuori gli importi fissi che restano anche senza prelievo. Con un prezzo unico inserisci lo stesso valore tre volte. In **Energia immessa** inserisci il valore di vendita per kWh. Un prezzo di 100 €/MWh equivale a 0,10 €/kWh. Se la vendita domina inspiegabilmente il VAN, ricontrolla prima questa conversione.

I prezzi iniziali italiani di 0,25 €/kWh in acquisto e 0,10 €/kWh in vendita sono indicativi. Controlla in **Come è calcolato** e in **Verifiche** le voci ancora predefinite. Per un'officina con turno serale, modifica soltanto F2 e verifica che la variazione di risparmio dipenda dai kWh effettivamente coperti in quella fascia. Una batteria che li restituisce la sera evita acquisti al prezzo dell'ora di scarica.

<a id="dalle-curve-di-taglia-alle-varianti"></a>
## Dalle curve di taglia alle varianti

Apri **Taglia**. Confronta autoconsumo e autosufficienza al variare dei kWp, poi leggi il VAN alla stessa ascissa. Il riferimento indica il progetto attuale. La prova scala proporzionalmente produzione e potenze, e anche l'eventuale offerta totale. Mantiene il carico e la configurazione di accumulo. Una seconda copertura a nord con parapetto alto avrà un profilo diverso. Prima di adottare il massimo del grafico, disegna quella posa in una variante e ricalcola le ombre.

In **Accumulo** confronta invece autosufficienza e VAN secondo la capacità. Le curve esplorano batterie generiche con potenza in kW pari a metà della capacità in kWh, rendimento di ciclo del 90% e costo unitario impostato. Il confronto sostituisce la batteria dell'eventuale offerta stimandone il costo con lo stesso prezzo unitario. Se passando da 5 a 10 kWh il guadagno di copertura si appiattisce e il VAN scende, verifica il modello commerciale più piccolo e la sua potenza effettiva.

<a id="confrontare-due-progetti-realizzabili"></a>
### Confrontare due progetti realizzabili

Usa **Varianti > Nuova variante da questa…** (Ctrl+Maiusc+N). Dai nomi leggibili alle alternative, per esempio «Baie est senza accumulo» e «Baie est con accumulo». Puoi rinominare la variante attiva dal menu. Seleziona quella da modificare nella barra. Sito, edifici, ostacoli e consumi sono condivisi. Sottocampi, apparecchi, collegamenti, perdite e dati economici distinguono le alternative. Per confrontare due diverse geometrie dell'edificio o due turnazioni usa revisioni separate.

Esegui **Varianti > Confronta le varianti…** (Ctrl+Maiusc+C). Attendi la conclusione del calcolo di tutte le colonne. Un errore al posto dei valori richiede di tornare alla variante e correggere la causa. Confronta prima potenza, resa e ombre, poi copertura, investimento, VAN e ritorno. Il miglior valore evidenziato per riga può appartenere ogni volta a una soluzione diversa. Copia la tabella e annota meteo, profilo e data delle offerte. Per eliminare una variante passa prima a un'altra e controlla il nome da rimuovere.
