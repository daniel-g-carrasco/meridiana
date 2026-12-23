# 6. Relazione

La Relazione raccoglie gli elaborati. Il pannello di destra li elenca con il loro stato: fatto (con il file e l'ora), da rifare perché il progetto è cambiato, da fare, non disponibile (e perché), non ancora (quale compito lo porta).

- **La relazione PDF** (File > Esporta la relazione (PDF)…, Ctrl+E): producibilità, stringhe, consumi ed economia con ogni calcolo, le formule e le fonti; in fondo i valori ancora predefiniti, da sostituire, e ciò che il modello non calcola.
- **Le note per la relazione** (File > Copia le note per la relazione): i paragrafi delle regole che si applicano all'impianto, con le loro fonti, da incollare nella relazione tecnica. Le regole vengono dalla libreria «Utilità Fotovoltaico R02» di Daniel (`rules.py`).
- **Chi firma la relazione**: i profili dell'autore (nome e titolo, albo, studio, indirizzo, contatti, logo) si scrivono una volta in File > Impostazioni > Relazione; nel programma non c'è nessun nome, e i profili restano nelle impostazioni del PC. Quando salvi, il profilo in uso e il suo logo entrano anche nel file del progetto: chi lo riceve vede la stessa firma senza avere le tue impostazioni.
- **Quale profilo firma questo progetto**: si sceglie nella colonna destra della fase Relazione, alla voce «Firma». «Predefinito» è il profilo indicato in Impostazioni > Relazione, alla voce «Per i progetti che non ne scelgono uno»; il primo profilo che crei diventa il predefinito, e se esiste un solo profilo un progetto senza scelta usa quello. «Nessuno» lascia solo il progetto e la data, e resta così finché non lo cambi. «Come salvato» è il profilo già nel file del progetto, quando sul PC non ne è stato scelto un altro; se sul PC c'è un profilo con lo stesso nome, vale quello scritto nelle Impostazioni.
- **Il logo, dalla barra della fase Relazione**: nel gruppo Firma, **Logo** chiede il file e lo mette nel profilo che firma il progetto (se nessuno lo firma, nel predefinito; se non esiste alcun profilo ne crea uno, «Il mio profilo», e lo apre per completarlo). L'anteprima si aggiorna subito. **Profilo** apre Impostazioni > Relazione sul profilo in uso; il tasto Indietro riporta alla Relazione. Gli stessi comandi sono nel menu File. Con più profili e nessuno in uso Meridiana chiede prima di sceglierne uno in «Firma».
- **Formati del logo**: PNG, JPEG, GIF, WebP e SVG. Un file che non si legge o è danneggiato viene rifiutato con un messaggio, e il profilo resta com'era.
- **Se il logo non si vede**: controlla in «Firma» quale profilo firma il progetto. Quando metti un logo in un profilo che il progetto non usa, Meridiana lo dice con una riga e offre «Usalo per questo progetto»: la firma già scelta non cambia da sola. Una scelta che porta a un profilo rinominato o rimosso appare in «Firma» come «(non nelle Impostazioni)».
- **Gli allegati PDF** vengono incorporati nel progetto quando lo salvi. Puoi quindi spostare o inviare il solo file `.mer` senza perdere schede e certificati; all'apertura Meridiana li ricostruisce nella propria cache. Se un allegato non è mai stato incorporato e il file originale non si trova più, l'avviso lo dice chiaramente.
- **Le varianti a confronto** (Varianti > Confronta le varianti…, Ctrl+Maiusc+C): producibilità, autoconsumo ed economia di ogni variante, una accanto all'altra.

Prima di consegnare, nella fase Relazione le [Verifiche](verifiche.md) aggiungono a ciò che è da correggere e da controllare i valori ancora predefiniti; le stime ancora in uso sono tra le voci.

Con **File > Esporta la pianta in DXF…** scegli il riferimento delle coordinate e i contenuti. Per sovrapporre il progetto al disegno originale scegli il riferimento importato e controlla l’unità. Per ricevere solo il modello 1:1 togli la spunta alle tavole A0.

Apri FV-A per la pianta e FV-B per la posa e lo schema dei collegamenti. Quando occorrono altri fogli, FV-C contiene le tabelle integrative e FV-D il seguito degli schemi. Nel registro trovi ogni stringa con la stessa sigla che compare in pianta. Ad esempio, S03 corrisponde al layer FV-S03. Spegnendolo nascondi anche i relativi morsetti e ottimizzatori. Il segno di interruzione nello schema abbrevia una stringa lunga. Il registro indica il numero effettivo dei moduli.

Stampa i layout in A0 al 100%, senza adattare al foglio. Ogni vista ha la propria scala. Lo spazio in basso a destra accoglie il cartiglio A4 verticale. Le quote sono in metri. Se modifichi il progetto rigenera le tavole per aggiornare anche quote e registri.

## Navigare nell'anteprima

L'Indice accanto ai fogli elenca capitoli e paragrafi. Un clic porta all'inizio
della loro pagina; mentre scorri, la voce in vista si evidenzia. Le frecce
dell'albero aprono o chiudono i paragrafi. La croce chiude l'Indice; il pulsante
Indice lo riapre. Il programma ricorda la scelta anche al prossimo avvio.

La barra fissa mostra «Pagina n di N». Nel campo accanto scrivi un numero fra
1 e N e premi Invio. Con il fuoco sull'anteprima, PagSu/PagGiù passano alla pagina
precedente o successiva; Inizio/Fine e Ctrl+Inizio/Fine portano alla prima o
all'ultima. Rotella e touchpad scorrono come prima; Ctrl+rotella cambia lo zoom.
I tasti di navigazione restano locali all'anteprima: nei campi servono a modificare
il testo. Se il report si rigenera, ritrovi il capitolo o paragrafo in vista alla
sua nuova pagina. Se è stato rimosso, resta il capitolo o la pagina più vicina.

## Copiare il testo di una pagina

Sul foglio della relazione, il tasto destro, Menu o Maiusc+F10 offre Copia testo
pagina e Leggi testo pagina… Il primo copia il testo della pagina; il secondo apre
un riquadro selezionabile per scegliere un estratto e non cambia gli appunti.
L'estrazione avviene in sottofondo. Se chiudi o cambi anteprima, un risultato
vecchio non viene copiato.

Una pagina solo immagine può non contenere testo selezionabile: il programma lo
segnala e disabilita la copia dopo la verifica. Non esegue OCR. L'ordine estratto
dipende dal PDF: tabelle e formule possono richiedere un controllo rispetto al foglio.
Le esportazioni della relazione restano disponibili.

## Ambito del profilo normativo

Il profilo normativo è salvato nel progetto ed è distinto dal profilo professionale che firma la relazione.
Cambiare lingua o firma non cambia i calcoli. I progetti dei formati precedenti usano Italia.

Con il profilo IEC generico la relazione riporta: «Profilo IEC generico: calcoli fisici e dati dichiarati;
obblighi locali e conformità normativa non valutati». Le verifiche elettriche riguardano soltanto i dati fisici
conosciuti; i dati mancanti sono indicati e non danno un esito positivo di conformità.

Il generico conserva geometria, sole, ombre, simulazione, accumulo e conti finanziari comuni. Richiede stringhe
manuali e dati dichiarati degli apparecchi. Senza consumo esplicito usa zero; i totali dichiarati sono distribuiti
uniformemente sulle ore effettive, mentre una curva oraria importata è conservata. Usa una sola fascia ALL e,
se manca un fuso esplicito, UTC. Non inserisce festività o distanze antincendio nazionali.

Prezzi e costi non dichiarati sono zero: inserire bolletta e offerta prima di valutare l'investimento.
Non applica CER, TRASE, contributi o detrazioni nazionali, anche se quei valori sono conservati nel file.
I riferimenti IEC sono bibliografici; la relazione non attesta la conformità a essi né l'autorizzazione a costruire.
La verifica degli obblighi locali resta da svolgere separatamente. Non è stato introdotto un nuovo selettore di profilo.
