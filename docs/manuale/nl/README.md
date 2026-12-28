<a id="manuale-di-meridiana"></a>
# Handleiding voor Meridiana

**Begin met de stukken van de opdrachtgever.** Met een maatvaste plattegrond en een doorsnede kun je aan het model beginnen. Zijn alleen een energierekening en het gewenste vermogen bekend, schat dan alvast het verbruik en houd het legplan voorlopig. Controleer bij een IFC-bestand eerst het coördinatenstelsel. Ga bij een bestaand project na wat al berekend is voordat je iets wijzigt.

Oefen in het [ontwerpatelier](laboratorio.md). Zoek een handeling op in het [opdrachtenoverzicht](comandi.md). Raadpleeg bij een melding op de tekening de [controles](verifiche.md). Lees voor je een externe assistent inschakelt de uitleg over de [MCP-server](#server-mcp-in-sola-lettura).

<a id="inizio"></a>
## Een eerste baan, van enquête tot uitspraak

**Begin met een werkrecord.** Voor elke input note bron, datum, eenheid en vertrouwen. onderscheid de lengte van de slop van de horizontale projectie, hoogte boven een dak van de hoogte boven de grond en naamplateer de energie van de energie over een interval. Verzoek om gebrek aan niveaus van de inspecteur. Als het werk moet worden voortgezet, dan moet u opnemen welke variant of herziening de aanname bevat.

**Kies bestand > Nieuw.** Naam het project, locatie van de site, controleer het regelgevende profiel en beslist welke diensten informatie kunnen ontvangen. Link de lokale baan indien nodig. Save de eerste `.mer` Voor het tekenen. Voor een inkomend document, controleer de naam, locatie, variant en weerbron. Gebruik Save om te werken op een kopie.

**Stel de meningen op.** In Modeling houdt u het plan en 3D aan de kant. Kies een gebouw in het boom, bekijk de opgemerkte outline en lees Properties. Verbergen van een panel tijdelijk als de ruimte dicht is. Isoleer een gebied met de sectie-box om een hoogteverschil te lezen. Als een item verdwijnt, reset de doos en passen de tekening aan voordat u het herstelt.

**Verplaatsen tussen fasen.** Gebruik de tabs of de rol over hen. In Plant vergelijk geplaatst modules, aangesloten modules en inputs. In Productie controleer het weerjaar en de oorzaken van verlies. In consumptie controleer de ladingbron. In Balance en Economics vergelijkt u de wisselkoersen, opslag en financiële veronderstellingen. In het rapport beoordelen waarschuwingen en open de geëxporteerde PDF. Een zichtbaar resultaat kan bij een eerdere ronde behoren. Wacht tot de update is voltooid.

<a id="copie"></a>
### Variant, kopie en herziening

**Een variant** Alternatieven vergelijken op dezelfde site. Vanaf de huidige configuratie kies New variant van deze, noem het na de verandering en verander één inputfamilie op een gegeven moment. Layout, producten, circuits en economieën kunnen verschillen. Bouw, uitsluiting, consumptie en rapportage instellingen worden gedeeld. Het veranderen van de hindernis die twee velden schaduwen verandert de basis van beide alternatieven.

**Een revisie** een nieuwe gemeenschappelijke basislijn opnemen of een probleem verkouderen. Gebruik Save als een nieuwe herziening en controleer de titel. Bewaar twee bestanden om verschillende ladingprofielen te testen. Record inputdatums en programma versie in de vergelijking. Wanneer u een gesloten sessie herstelt zonder de verwachte opslag, controleer welke versie u opent voordat u herstel accepteert. Speel de herstelde kopie afzonderlijk en vergelijk de nieuwste wijzigingen.

<a id="disposizione"></a>
### Layout en keyboard

Het Projectpanel helpt om objecten te identificeren en te selecteren. Eigenschappen veranderen het actieve object. Het sluiten van de boom blijft door de fasen veranderen binnen het raam. Bij heropening, Project en eigenschappen terug op hun respectieve zijden of samen aan de rechterkant in een smalle venster. Kolom breedte en handmatige per-fase checks keuzes kunnen worden hersteld van het lokale profiel. Check filters en de huidige volgorde behouden tot het raam. Vertrouw niet op twee windows synchroniseren voorkeuren in real time.

Voor herhaalde werk, schrijf de bestellingnaam en de kortschakeling op. In een tekstveld kan Undo het ontwerp beïnvloeden dat wordt bewerkt. Bevestig of verlaat het veld voordat geometrie wordt afgesloten. Als een kortschot inactief verschijnt, lees dan eerst de opgeslagen combinatie en controleer dan focus, fase en selectie.

<a id="i-capitoli"></a>
## De hoofdstukken

1. [Modelleren](1-modello.md): de site, gebouwen, ondergebieden, uitsluiten, module-lijst.
2. [Installatie](2-impianto.md)Omvormers en stringen.
3. [Productie](3-producibilita.md): het jaar uur per uur, resultaten, verliezen.
4. [Verbruik](4-consumi.md)Waar consumptie vandaan komt en de vorm ervan.
5. [Balans en kosten](5-bilancio.md): zelfconsumptie, factuur, cash flows.
6. [Rapport](6-relazione.md)De leverbaarheid.
7. [Controles](verifiche.md)Niveaus, bronnen en fix.
8. [Design workshop](laboratorio.md) Met elf praktijken.
9. [Command Referentie](comandi.md) met de default shortcuts.
10. [Handboek voor agenten](agente.md) Voor Meridio en MCP klanten.

<a id="come-chiedere-aiuto"></a>
## Hoe om hulp te vragen

- **Contextuele hulp** Klik op de vraag markering naast een Properties groep of een resultaat. De hulpbox verklaart het item en toont de bron wanneer beschikbaar. Als Meridio is ingeschakeld, **Vraag Meridio** De gesprekken worden geopend met een ontwerpvraag. U kunt het bewerken voordat u het verzendt.
- Voor meer details, kies een hoofdstuk uit de inhoud van deze handleiding. Om een berekening te volgen, open **Hoe dit wordt berekend** op de resultatenpagina. De hulpbox heeft geen directe links naar een van de bestemmingen.
- **F1** Verduidelijking van het veld met keyboard focus, door het raam.
- **Shift+F1** (Wat is dit?) verandert de indicator in een vraagmerk: de volgende klik legt uit wat het aanraakt.
- **Ctrl+?** Open de keyboard shortcuts lijst.

De drie commands staan ook in het Helpmenu. Een F-key is nooit de enige route (op laptops zijn F-key vaak media-key).

**View > Volledige scherm** (F11) vult het scherm zonder de ramen en taakbalk. F11 herstelt de venster opnieuw zoals het was, geoptimaliseerd of in zijn positie. Esc laat geen volledige scherm achter, omdat de tools het gebruiken. Het venster begint nooit op volle scherm.

<a id="menu-del-testo"></a>
## Tekst menu

In een veld, open het menu met de rechter muisknop, de menu-toets of Shift+F10.
Een lange pers is beschikbaar wanneer het platform het erkent. Het menu biedt u,
Redo, Cut, Copy, Paste, Delete en Select all; ontoegankelijke bestellingen zijn uitgeschakeld.
Delete geldt voor de selectie. Tijdens het bewerken werken kortschriften op de tekst;
Het menu opent het ontwerp. Passworden kunnen niet worden gecopierd.

In het lezen van tekst kun je een extract selecteren. Kopieer het selectieverein of het hele
tekst wanneer er geen selectie is. Met een gedeeltelijke selectie, Kopieer al of Kopieer het bericht
Ook beschikbaar is. De kortgestelde waarden worden in volledige vorm gecopierd. In Meridio bubbles Kopieer
produceren leesbaar tekst; Kopieer als Markdown verschijnt alleen wanneer de boodschap een
geformateerde bron en kopieert de al aangegeven boodschap. De tekst is vastgesteld
wanneer het menu wordt geopend, zelfs als een antwoord nog steeds aankomt.

Voor cijfers accepteren Paste en Ctrl+V een decimal comma of punt en de eenheid van het veld.
Het suffix. Eenhedenconversies, zoals centimeter tot meter, en uitdrukkingen zijn
beschikbaar in hoeveelheid velden die ze al ondersteunen. Een ambiguur van dergelijke waarde
als 1.500, een incompatibele eenheid, meerdere lijnen of een out-of-range nummer wordt afgewezen
zonder het veld te veranderen. Een geldig past kan niet worden verkocht met één Undo.

Tabel kopieert een cel met zijn eenheid of geselecteerde rijen als TSV, in de getoonde volgorde.
Charts kopiëren het actieve punt met zijn series en eenheden; formules bieden Copie formule
en LaTeX. Checks behoudt Ask Meridio; het kopiëren van een rij bevat zijn details en bron,
zonder duplicaten.

<a id="impostazioni"></a>
## Instellingen

Openen **Bestanden > Settings** met `Ctrl+,`. Edit één waarde op een gegeven moment. De voorkeuren zijn onmiddellijk van toepassing. Gebruik Undo laatste wijziging om terug te gaan. Hersteldefalen beïnvloeden de huidige sectie en vereisen bevestiging. De lokale profielinstellingen kunnen verschillen op een andere computer.

<a id="scrivania"></a>
### Aansluiting, navigatie en toetsenbord

In **Uiterlijk** Selecteer thema, accent, achtergronden, lettertype, tekstgrootte en lijstdichtheid. Verhoog de typegrootte terwijl u een tabel met lange eenheden bekijkt, dan controleer u de leesbaarheid. Ikonen aanpassen stroke, kleur en tweede kleur. Op een laptop overwegen we de fase toolbar positie, menu bar en ruimte voor Help. Verminder beweging of faseovergang als nodig. Het verschil van de strengen onderscheidt van elektrische toewijding.

In **Navigatie** Probeer de muis stijl, orbitale en orbitale centrum op een hoek. Met de pivot die op de hover wordt weergegeven, zoom in en controleer de referentie onder de indicator. De aardkaart gebruikt de kaartdienst. In **Toetsenbord** Vind een actie per naam, toewijzen haar kortschoenen, conflicten oplossen en testen na het verlaten van het zoekveld.

<a id="consensi"></a>
### Privaciteit, vergunningen en externe bronnen

**Beslist voordat u opent.** Voor lokale werkzaamheden, bekijk de wereldwijde site lookup, het weer, de schijven en de update switches in Privacy. Gebruik een reserveerde project. Uitschakelt externe verbindingen en werkt met gecontroleerde lokale inputs. Reserveerd is een aanvraag toegangsbeleid. Om geëxporteerde kopieën en gedeelde mappen te beschermen, moet u ook bestemmingen en toelaten controleren.

**Adres van .** Zoek stuurt de ingediende tekst naar Nominatim. In een reserve project komen coördinaten lokaal in. Bekijk de site vooruitzicht voordat je begint. De naam die aan een project wordt gegeven, bepaalt niet de positie ervan.

**Kaartjes van.** Kaart service-verzoeken tonen het gebied op het scherm. Als de kaarten wereldwijd ontbreekt, is een projectvergunning alleen ontoereikend. Een reserveerde project heeft ook zijn eigen toestemming nodig. Een gesleurde vlek kan na herroeping zichtbaar blijven. In Maps kies de oorspronkelijke bron, controleer de mapbronnen en aanpast de kaartvel voor line contrast. Vermijd het delen van aangepaste URL's met credentials.

**Het weer.** De PVGIS ontvangt coördinaten. Om alleen deze service te verlenen op een reserveerd project, houden de kaarten af en zorgen voor zowel weer-toegang als projectvergunning. OneBuilding Fallback heeft ook zijn eigen toestemming. De selectie van de station vindt plaats lokaal en de provider ziet de archiefverzoek. Controleer de afkomst op het resultaat. Met een bestaande EPW vergelijkt de periode en afstand voordat u deze vervangt.

**De assistenten.** Het onderscheidt het lokale model, cloudprofiel en MCP-client. Kaartvergunning maakt geen van hen mogelijk. Controleer de lezingen, bijlagen en ontvangers zelfs wanneer een client op dezelfde pc loopt. Een klant kan content overdragen naar een afstandsbedrijf. Het weigeren van toestemming beperkt toekomstige communicatie zonder dat we gegevens die al zijn verzonden terugtrekken.

<a id="operativo"></a>
### Conversatie, verslag en prestaties

In **Assistent** Beslist of Meridio op start moet voorbereiden en de gesprekken met de panelen zal aanpakken. Voor een vloeibare bubbel aanpassen breedte en hoogte voordat u twee uitzichten beoordeelt. Controleer het lokale model en servertype, cloudprofielen en toestemmingen. Als gesproken antwoorden zijn ingeschakeld, kies dan de stemmotor, spreker, pitch en snelheid. Voor lokale Kokoro, check the model and Python interpreter. Test met een zin zonder projectgegevens.

In **Rapport** het profiel van de ontwerper te gebruiken voor projecten zonder hun eigen selectie. Controleer de heading in het open project. Designer details, regulatorisch profiel en hoofdstuk selectie zijn drie afzonderlijke instellingen.

In **Prestaties** Begin met automatische geheugenbeheer. Probeer voor een grote campus geheugenbesparing en controleer de 3D-kwaliteit afzonderlijk. Voor de achtergrondjaar berekeningen bepaal je de idle tijd voor het starten en het aantal processen. Op een laptop controleer je ook de wacht op de batterij. Om het effect te meten, herhaal dezelfde actie zonder de geometrie of het weer te veranderen tussen pogingen.

<a id="clienti-e-commesse"></a>
## Klanten en taken

**Bestand > Cliënten en banen** verschijnt in drie kolommen: klanten, banen en details met gerelateerde projecten en mappen. **Nieuwe klant** en **Nieuwe taak** Voeg ze toe zonder afzonderlijke ramen. De werkcode heeft vijf cijfers en blijft tekst, behoudt de toonaangevende zero's. Het register is een SQLite-database op de PC, met transacties en een `.bak` Kopieer bijgewerkt na elke schrijving. Als de database niet kan worden geopend, waarschuwt Meridiana zonder het te overwinnen en gebruikt een tijdelijk register, zodat projecten nog steeds gebruikbaar blijven.

In **Bestand > Nieuw**, onder optionele gegevens, kies een klant en werk. De klantnaam gaat in het rapport. Een reserveerde baan stopt met online zoeken en schijft zodra je het kiest. Op het besparen, Meridiana koppelt de bestand aan de baan en schrijft de serie ID's in het project, van formaat 18. Het besparen van R02 en het openen van R01 behoudt dezelfde link.

**Bestanden > Open** Open een Meridiana project (.mer) of een PVsyst project (.PRJ, ook met Ctrl+I). Het PVsyst-project en zijn varianten worden een nieuw project; Meridiana zegt eerst wat het nader was of niet kon vinden. Andere bestanden worden geïmporteerd waar nodig: het IFC-model in Modeling (Building button dropdown, Van IFC), PVsyst modules (.PAN) en omvormers (.OND) uit hun catalogi in Plant (Import van PVsyst...), het PVGIS typische jaar en horizon in Productie, de lading curve in Consumptie, een afbeelding onder het tekenen van het achtergrondmenu op de planbalk.

<a id="registro"></a>
### Registratie en gedeelde mappen

Op de registerspagina, **Map koppelen…** voegt een bestaande map toe aan het werk zonder bestanden te bewegen. Elke map heeft zijn eigen checkbox. Alleen wanneer het is ingeschakeld, schrijft Meridiana en updateert `.meridiana-commessa.json`. Het ontgrendelen van het manifeste verwijdert het manifest en zijn kopie. Een gereserveerde baan heeft nooit een manifest. Als een map niet bereikbaar is, wordt de fout weergegeven en wordt de operatie teruggetrokken op de volgende schrijfplaats zonder andere mappen te stoppen.

**Exporteer register…** een JSON van klanten, banen, projecten en mappen creëert. Als het reserveerde banen bevat, waarschuwt Meridiana dat de bestand niet is gecodeerd voordat het wordt geschreven. Folder toestemmingen niet reizen in de bestand: ze blijven lokaal en een geïmporteerde map begint altijd zonder een manifest. Een verandering in de weg of werk vereist nieuwe toestemming. **Importeer register…** eerste nieuwe, bijgewerkte, onveranderd en conflicterende records. **Import toepassen** wordt samengevoegd door ID en houdt records afwezig van de bestand. Onbeleefde codes, paden of velden blokkeren alles, zonder stil duplicaten of gedeeltelijke schrijvers.

<a id="posa-pensiline-e-modello-bim"></a>
## Layout, kanopies en BIM model

De **Modelleren** Fase is alleen voor het model: Edit, Draw (bouw, van een template, canopy, pitch, ridge, exclusie) en Precision. Modules worden in de **Installatie** fase, in de volgorde modules, omvormers, opslag. De modules heeft één knop, **Poseren** (S), die het subveld met zijn modules trekt. Het menu heeft ook **Rij modules** en L , **Zone met automatische legplanning** (een gebied gevuld met automatische layout met margins, brand brigade regels en doelmacht, dezelfde ingang als een dak met een rechterklik), **Vullen** en **Legen** (voor het geselecteerde onderveld, zoals in het menu).

Voor oost-westpaars, kies de oost-westpaars die in het subveld Properties worden opgeheven, dan **Vullen** of **Rij modules**. De elektrische voorstel scheurt de twee richting.

**Overkapping** draagt de structuur: ruimtes per rij, één of twee rijen, ruimtes breedte en diepte, heldere hoogte, slop, rotatie en kolommen (cantilevered op een rij of op twee rijen). Kolommen en schijntjes verschijnen in de 3D-visie, schaduwen, verslag en IFC. Plaats de modules vervolgens in Plant door rechts op de kanop te klikken (op het plan of in de 3D-visie): **Modules op een ombrière…**. Structuurchecks zijn niet opgenomen.

De **Hulpvlak** kan ook op een bestaande onderveld worden ingeschakeld: de centrale hoogte, de tilt en de azimuth zijn onafhankelijk van de rand van het ontvangen model. Wanneer deze niet beschikbaar zijn, blijven ze opgeslagen en de oorspronkelijke bouw/pitch-referentie wordt opnieuw toegepast. Het bewegen en draaien van het subveld verplaatst ook het vliegtuig. Tijdens de IFC-importie genereren oppervlakken die niet precies kunnen worden vertegenwoordigd door de plotgrens uitdrukkelijk bijzondere gebieden in de samenvatting, in het begin zonder modules.

De geëxporteerde IFC4 behoudt module-identificatoren, typen en catalogus/layout/plant eigenschappen. Auxiliaire vliegtuigen zijn virtuele referenties, gescheiden van gebouwde elementen. IFC-eigenschappen komen niet automatisch tot de inheemse Revit parametrische families. De `.mer` Het project bevat gegevens en middelen; schema 20 behoudt BIM-identiteiten, ondersteunende vliegtuigen en fysieke groepen modules op optimisatoren.

<a id="dimensionamento-e-limiti-del-calcolo"></a>
## De grootte en de berekening grens

**Grootte** zoek naar omvormers en stringen in een annulbare taak. Als u het project tussentijds wijzigt, wordt de vorige voorstel niet toegepast. Het criterium voorziet in minder omvormers, dan minder modellen, dan de dichtstbijzijnde DC/AC-verhouding. De zoekopdracht controleert de wereldwijde toewijzing binnen de aangeboden beperkingen en catalogus, met een aangekondigd budget. Als het niet voltooid is, geldt het ook niet voor een keuze als optimale en verklaart het ook niet voor een oplossing onmogelijk. **Voorstel** en **Voltooien** ook in annulbare taken uitvoeren en verbindingen houden totdat de nieuwe zoekopdracht is voltooid en wordt gecontroleerd. Als de inputs onvoldoende zijn, kunnen ze een aantal modules verbinden en rapporteren hoeveel er ontbindingen blijven; **Grootte** In plaats daarvan vereist het een oplossing voor alle modules. MPPT-telling, fysieke koppelingen en gedeelde huidige limieten zijn onderscheidende informatie. Inputs op dezelfde MPPT delen de werkende spanning. Beperkte grenzen op string count worden toegepast wanneer aanwezig is in het modeldatasheet.

Een onverbindende module draagt geen bijdrage aan de productie. Schaduw beïnvloedt de gewone stroom van de straling: het schakelt niet alle modules uit na de schaduw. De berekening combineert bemonsterde stroom-spanningscurven van celgroepen, bypassdiodes, strings en MPPT’s. Wanneer het interne diagram van de fabrikant ontbreekt, worden celposities en verbindingen aangegeven vooronderstellingen. Hotspots, reverse avalanche en proprietaire firmware worden niet geïmplementeerd; numerische vergelijkingen vervangen geen experimentele metingen.

Twee modules op één optimizer delen hun MPPT. In het string menu, **Modules per optimaliser** onderscheid tussen koppels en enkele modules. Groepen worden bewaard na verwijderingen en string reversal. Ondersteunde SolarEdge-modellen passen gedocumenteerde uur-input- en uitlaatgrens toe. Er zijn tekort aan gegevens en niet-ondersteunde architectuur. Elke omvormer heeft zijn eigen conversie en beperking: de spare capaciteit op een andere eenheid vergoedt niet voor zijn clipping. Het rapport en CSV geven resultaten per omvormer; veronderstellingen blijven in **Hoe het wordt berekend > Wat het model niet bevat**.

<a id="prodotti"></a>
### Catalogue gegevens en opslag

Catalogue-vensters laten u persoonlijke producten toevoegen, een kopiëren om het te corrigeren en twee tot vier rijen vergelijken. Elke persoonlijke gegevensverwijzing vereist essentiële gegevens en een bron. De menselijke beoordeling erft geen eerdere bevestiging dat waarden zijn gecontroleerd. Aanvullende technische velden zijn momenteel in JSON met uitdrukkelijke eenheden te bewerken. Een onverenigbaar record kan niet worden geselecteerd.

Configureer opslag in de plant, naast de omvormers. AC-verbinding vereist zijn eigen converter; DC-verbinding vereist een hybride omvormer, een gedocumenteerde verbinding en spanning, stroom, stroom en hoeveelheidgrens. De brand alleen kan geen compatibiliteit bewijzen. Parallele hoeveelheden vereisen een aangegeven limiet. Een onbedoelde wijziging in de registers. De resultaten blijven in de energie- en economische balans. Het huidige model maakt gebruik van een AC-bus-equivalent en een algemene efficiëntie die door de ontwerper is ingediend: het herstelt niet de verloren PV-energie om op de DC-zijde te klinken.

<a id="esportazione-della-variante-fv"></a>
## De PV variant uitvoer

**Bestand > Exporteer de PV variant (JSON)** bewaart een afzonderlijke kopie van de actieve variant in open PV-core 0.1.0. Om een andere variant uit te brengen, selecteer het en voer de opdracht opnieuw uit, door een nieuwe bestand te kiezen. De JSON bevat de geplaatste modules, layoutgroepen, geconfigureerde omvormers en representatieve verbindingen, in Meridiana's string traversal order. Deze order certificeert niet de terminalpolariteit.

De documentuitbreiding bevat de lijst met dekking en omschrijvingen, waaronder andere variëteitgegevens, structuren, optimisatoren, resultaten en bijlagen. Fixed racks worden vertegenwoordigd door hun module rijen. In andere subgebieden, elke wisselkoerstafel overeenkomt met een rij en zijn gezicht. De `.mer` Het project behoudt de werkgegevens.

De volgende exports gebruiken de `pv-export-identities` registratie in de Meridiana profielgegevens. Houd het register vast om te blijven exporteren met dezelfde ID's. Automatisch geplaatst modules worden geïdentificeerd door hun netwerkslots. Identische, onverwiste omvormers kunnen alleen als getalde eenheden worden onderscheiden. Identiteiten die het inheemse formaat niet kan onderscheiden, zoals een vervanging met dezelfde sleutel tussen exporten, moeten tegen het bronproject worden gecontroleerd.

Met de bronvariant geopend in een gered `.mer` Project, gebruik **Bestanden > Importeren PV verbindingen (JSON)** een voorstel te vergelijken met de herziening die uit hetzelfde profiel is uitgevoerd. De voorbeeld toont de omvang, veranderingen in MPPT-bestemmingen en serieorden voor bestaande strengen en conflicten. Elke lijn behoudt zijn modules. Wanneer het voorstel geen conflicten heeft, **Projectkopie opslaan…** de wijzigingen samen in een nieuw bestand toepassen.

De herexport van de kopie behoudt compatibele optionele uitbreidingen en draagt ontvangen resultaten als historische records met hun invoervergiften. Een onverenigbare afhankelijkheid, een onbekende kritische uitbreiding of een bestandwijziging na de voorbeeld blokkeert de spaar.

<a id="profili-della-relazione"></a>
## Berichten profielen

In combinatie met Full en Compact, kies **Presentatie voor de klant**, **Electrische ontwerpreview** of **Energie en aannames**En dan de hoofdstukken aanpassen. De drie nieuwe profielen houden controles vast. Tellen herhalen hun header over pagina's en de ledger staat formules, inputs, eenheden, bronnen en resultaten.

<a id="come-leggere-i-numeri"></a>
## Hoe de cijfers te lezen

Elk nummer zegt waar het vandaan komt, met een van de zes brontypen: een waarde die u hebt ingevoerd; een Meridiana standaard, als zodanig geïdentificeerd; gegevens (PVGIS, een datablad, een catalogus); een standaard met editie, artikel en pagina; een gepubliceerd model (Perez 1990, het PVsyst thermisch model); het resultaat van een eerdere stap. Hoe het wordt berekend, op elke resultatenpagina, toont stappen met formules. Het PDF-rapport bevat ze en lijst waarden nog steeds op hun standaard aan het einde.

<a id="meridio-lassistente"></a>
## Meridio, de assistent

Om Meridio te proberen, selecteer een object en vraag “Welke invoer in deze check is nog steeds een schatting?” Open de genoemde bron en vergelijk het met het veld in het venster. Voor een voorgestelde wijziging, vraag het object, huidige waarde en nieuwe waarde. Controleer de verschil voordat u het toepast.

- **Meridio** Op de statusbar wordt de karakter gesneden. Deze optie wordt gedeeld met Settings en herinnerd op herstart.
- **Ctrl+L**, of een klik op de personage, opent de gesprekken. Meridio leest het project (checks, resultaten, regels, handleiding) en antwoorden met bronnen. Als een cijfer komt van een standaard of schatting, zegt het dat. Het verandert niets door zichzelf: het stelt voor, en u toepast het voorstel met een klik en vernietigt het met Ctrl+Z.
- **Waar het standaarden en grenzen krijgt**: alleen van bronnen gebonden met het programma, namelijk regels en checks met hun bronnen, de 80 activiteiten in Allegato I van DPR 151/2011, dit handboek en documenten u toevoegt. Het antwoordt eerst op de vraag, dan zegt het wat het hangt af en welke projectgegevens het leest. Als het antwoord afhankelijk is van de ontbrekende gegevens, legt het elk geval uit en vraagt om die gegevens. Als geen bron het antwoord heeft, zegt het dat en noemt het document dat het zou verstrekken. Het schrijft geen cijfer uit het geheugen.
- **Een model kiezen.** Meridio gebruikt het lokale model op uw PC door standaard. In **Settings > Assistant** U kunt een cloudprofiel instellen voor GPT / OpenAI, Claude / Anthropic, Qwen / Alibaba Cloud, Gemini / Google, Kimi / Moonshot, Mistral of DeepSeek. Controleer het model en de API-adres, voer uw sleutel in en geef toestemming aan de geselecteerde provider. Voor een reserveerd project gebruikt Meridio alleen het lokale model.

<a id="allegati"></a>
### Documenten en beelden in een gesprek

Meridio accepteert pdf’s met tekst en TXT-, MD- en CSV-bestanden in UTF-8, ook via slepen. Maximaal vier bestanden, 10 MB per bestand, 40 pagina’s per pdf en in totaal 60.000 tekens. Extractie is lokaal; scans vereisen OCR eerst. De tekst wordt alleen met de boodschap verzonden. Cloud gebruik vereist specifieke toestemming, zelfs wanneer een later bericht documenten al in de gesprekken verzendt. De bewaard gebaseerde projecten blijven lokaal. Wanneer een gesprek documenten bevat, worden de tools die op het project actief zijn, uitgeschakeld: een nieuwe gesprek starten om ze opnieuw te gebruiken. Een voorgestelde kaart blijft een ontwerp om te worden herzien.

Meridio ziet ook afbeeldingen (PNG, JPEG, WebP, GIF): gebruik Attach..., trek ze in de chat of paste met Ctrl+V in het veld. De beeldknop naast Attach... toont het de fase-visie zoals je het ziet, zonder de bubbel en ramen. Voordat het wordt verzonden, wordt het beeld op de PC verminderd (lengste pagina 1568 px, geen metadata, tot maximaal 5 MB). De cloud vraagt om toestemming elke keer: een screenshot kan adressen en namen tonen die de alliaties niet dekken. Lokale gebruik vereist modellen met visie (Gemma 4, Qwen VL, LLaVA); als het model niet kan zien, zegt Meridio dat.

<a id="progetti-e-attività-locali"></a>
### Lokale projecten en taken

- Meridio zoeken `.mer` bestanden in mappen die verbonden zijn met banen. De index blijft op de PC en updates in de achtergrond. Zoek per tekst, werk, client, type, stroom, datum of afstand. "De laatste vergelijkbare schot" toont slechts één geldig revision per serie en verklaart type, stroom, montage, tilt, afstand en revision. Het helpt u te zoeken; het is geen technische evaluatie.
- Voordat het openbaar is, geeft Meridio een kaart met de route en de herziening. Alleen **Openen** het rendement, met de gebruikelijke snelheid om onbeheerde werk te redden of te ontkennen. **Annuleren** In die tijd houdt zowel het project als de kaart.
- **Lijst taken** Lees tekst, geschikte datum en status van het lokale register. Creatie en voltooiing gaan altijd door een bevestigingskarte. Meridio doet niet zelf de taken.
- De index blijft op uw pc. Voor zoekopdrachten met een cloudmodel, Meridio uitsluit reserveerde projecten uit de resultaten en vervangt er herkend namen, paden en werkcode's met aliases. Vragen over gereserveerde projecten blijven op uw pc. Wanneer u van een lokale model naar de cloud gaat of cloudprovider of API-adressen wijzigt, begint uw eerste bericht een nieuwe gesprek zonder het vorige geschiedenis te sturen.

<a id="un-modello-locale-in-pochi-passi"></a>
### Een lokale model in een paar stappen

Bestanden > Settings > Assistant > **Lokale modellen op deze PC** automatisch modellen-servingsprogramma's (Ollama, LM Studio, llama.cpp, Jan, Lemonade, Docker Model Runner, elke OpenAI-compatible server) vinden. Het zegt welke werken en welke alleen worden geïnstalleerd, lijst modellen en aanbevolen een lichtgewicht model dat gereedschappen kan gebruiken: onder de geschikte modellen het voorkeur een die past in grafisch geheugen of laat meer RAM gratis.
- **Gebruiken** Plaats de server, model en server type in de velden. De keuze geldt en wordt onmiddellijk opgeslagen.
- **Testen** Vraag een korte vraag: het moet een tooloproep terugbrengen, zoals die Meridio gebruikt. De eerste keer dat het model uit de schijf loopt, kan dit een minuut duren.
- **Als er niets is geïnstalleerd**, de pagina geeft stappen met commando's om te kopiëren: installeren Ollama (van ollama.com/download, of `winget install Ollama.Ollama`(en download het model dat geschikt is voor de PC, bijvoorbeeld `ollama pull qwen3.5:9b` op een pc met 32 GB RAM en een 8 GB grafische kaart. Ollama heeft geen andere setup nodig: Meridiana vraagt om de context en heeft zichzelf ontbrekende redenering.
- Als u liever llama.cpp: `winget install llama.cpp`En dan `llama-server -hf unsloth/Qwen3.5-9B-GGUF:Q4_K_M -c 16384` (Port 9931 is de standaard van Meridio).
- Als het lokale model niet beantwoordt terwijl u een vraag vraagt, vindt Meridio een ander model op de PC en biedt het met een klik.

- De standaard aanbeveling is **Qwen3.5-9B**, een downloads van ongeveer 6.6 GB, geschat om een 8 GB grafische kaart te passen; met weinig geheugen suggereert het de 4B. Een uitdrukkelijke, gered keuze wordt behouden. Grotere modellen blijven beschikbaar om te kiezen.
- Opening van Meridio of het richten van het vraagveld bereidt het lokale model in de achtergrond voor als het niet al is geladen. **Model voorbereiden…** verschijnt in het veld: u kunt invoeren en sturen; de vraag wacht op voorbereiding. Als het vrije geheugen onvoldoende is of niet kan worden gelezen, wordt de voorbereiding overgegaan en het veld verklaart waarom; je kunt nog steeds een vraag sturen.
- **Meridio voorbereiden bij het opstarten van het programma**In Settings > Assistant wordt de standaard uitgeschakeld. Wanneer het is ingeschakeld, begint het werk drie seconden na het raam te openen, met een laag prioriteit in de werkruimte, met dezelfde gratis geheugencheck.
- Windows maakt het model op dezelfde server. Ollama houdt het gedurende 30 minuten opgeladen; het sluiten van Meridiana verwijdert het niet omdat een ander venster het kan gebruiken.

<a id="installare-e-aggiornare"></a>
## Installatie en updating

- **Windows**: de `meridiana-setup-vX.Y.Z-windows-x64.exe` installator van versies op GitHub installeert het programma alleen voor u, zonder administratorrechten, en opent `.mer` De gegevens met Meridiana. De draagbare zip is hetzelfde programma in een map. Settings blijven in `%APPDATA%\Meridiana`, herstel kopieën en cache's in `%LOCALAPPDATA%\Meridiana`: het ontgrendelen heeft geen invloed op hen.
- **Linux** · Voor Flatpak controleer u de oorsprong van de repository en de stabiele tak. Gebruik voor een nieuwe installatie uit de gedeelde pakketbron de externe pakketbron `neitela` met het descriptorbestand `https://flatpak.neitela.com/neitela.flatpakrepo`. Als de externe pakketbron `neistar` al is ingesteld, blijf die gebruiken zonder `neitela` toe te voegen. De identificatie van de branche is `io.github.daniel_g_carrasco.meridiana//stable`.
- **Meridio.** Het maakt gebruik van het lokale model voor gereserveerde projecten. Als u een cloudmodel kiest, geeft u de API-kern en toestemming, stuurt Meridio de gesprekken en de gegevens die het leest om te beantwoorden, zoals samenvattingen, checks en resultaten, naar de geconfigureerde API-adres voor niet-reserveerde projecten. Het vervangt herkend identificatoren met aliases en vraagt voordat het gesignaleerde documenttext en bijgevoegde beelden verzendt, inclusief wanneer het ze in hetzelfde gesprek verzendt. De afbeeldingen kunnen namen of adressen tonen. Meridio stuurt dit inhoud zonder het projectbestand te uploaden.
- **MCP klanten** De [Lees alleen server](#server-mcp-in-sola-lettura) - de klanten toestaan om door handeling opgenomen projecten te lezen, onder voorwaarde van toegangsvergunningen voor bewaardsprojecten. De samenvatting kan de naam van het project, site-adres en bouwnamen omvatten. De klant kan gegevens overdragen naar externe diensten, waaronder clouddiensten. Veranderingen vereisen een [Open het Meridiana-venster](#sessione-aperta-di-meridiana) met bewerkingsvergunning toegestaan voor de sessie. Op standaard vraagt Meridiana u om elke actie te bevestigen. U kunt vertrouwen geven voor de sessie binnen de daar beschreven grenzen.

<a id="aggiornamenti-documenti-e-assistenza"></a>
## Updates, documenten en ondersteuning

In Settings > Privacy kunt u updateschecks en, op geïnstalleerde Windows, automatisch instellen van ondertekende updates toestaan. Een project met onbeheerde veranderingen blokkeert de installatie; u kunt het downloaden of het toestemming intrekken. Portable en source versies worden handmatig bijgewerkt. Flatpak volgt het geconfigureerde repository en het softwarecentrum van het systeem: een nieuwe versienummer op GitHub bewijst niet dat er een installatievriendelijke Flatpak bestaat.

In Help of File > Help kunt u de gidstour starten en een probleemverslag voorbereiden. Meridio erkent ook "Start the guided tour" en "Report a bug" zonder verbinding met een model. De tour kan worden gespaard, gespaard en herhaald; het verandert het project niet. Probeer het zonder het menu: `meridiana --tour 5` opent het op de vijfde stap (het nummer of de naam van de stap); `meridiana --tour nuovo` Simuleer de eerste start. Ze gebruiken tijdelijke instellingen en raken niet aan uw. Het rapport van de uitgave toont een bewerkbaar ontwerp, met optionele systeemgegevens, context en geselecteerde diagnostische lijnen. De voorbeeldmaskers herkennen paden en credentials: altijd controleren. Open GitHub ontwerp opent een openbaar formulier zonder het verslag te sturen. U kunt het ontwerp in plaats daarvan kopiëren of opslaan in een nieuw bestand.

<a id="server-mcp-in-sola-lettura"></a>
## MCP server

Het lezen van een geautoriseerde bestand onderscheidt van het verbinden met het open venster. Voordat u een operationele brief schrijft, lees dan de [Handboek van agent](agente.md).

<a id="lettura-del-progetto-salvato"></a>
### Lees een gered project

Van een broncheckout, installeren de optionele afhankelijkheden met `python -m pip install ".[mcp]"`. Configureer de klant om te beginnen `python -B -m meridiana.app.mcp` Als een aparte stdio-proces. Absolute paden door `--profile` en `--allowlist`. Gebruik een bestaande profiel buiten de geautoriseerde projectdirecties. De server leest de voorkeuren van `quick-profile/config/config.json` In dat profiel.

Maak een privé JSON-lijst voor die door uw account en systeemadministratoren te lezen is. Lijst van individuele bestanden om te machtigen. Maak elke handeling met `python -c "import secrets; print(secrets.token_hex(16))"` en vervang de waarde in het voorbeeld van Windows.

`{"version": 1, "projects": [{"handle": "4591fe12c4ec5f2cb025f8df87af504a", "path": "C:\\MCP\\documents\\example.mer"}]}`

Linux beperkt de toelating met `chmod 600`. Op Windows verwijder ACL-heritage alleen op de lijst, geef je account toegang tot het lezen en houd het als eigenaar. De server weigert gedeelde lijsten en lijsten met onverwijld toestaan.

Geef de klant de handleiding. `get_active_project` opent de snapshot op het schijf en herstelt zijn herziening, `headless_read_only` mode, beschikbaarheid en `dirty=false`. `project_summary`, `read_checks`, `read_selection`, `read_results` en `read_pedigree` Het vereist de handeling en herziening. `search_manual` het openbare handboek lezen met behulp van het in de verzoek vermelde profiel, `it` voor Italië, `at`, `be`, `ch`, `de`, `es`, `fr`, `gb`, `nl`, `pt`, `generic` voor standaard of `pl` Voor Polen. Het profiel bepaalt welke secties u kunt vinden, ongeacht de handmatige taal. `read_more` Gebruik het antwoord-ID, paginanummer en originele context. Pages blijven binnen 16 KiB, verstrijken na vijf minuten en kunnen door het afgifteproces worden gelezen.

Verlies van jaarresultaten en berekening van de reinkomsten `not_computed`. Onbeheerde checks terug `pending`. Selectie is leeg met reden `headless_no_selection`. De beschikbare cijfers behoudt hun eenheden en ratio's.

In **Settings > Privacy > MCP-toegang tot bewaardprojecten**, **Vragen** Het is de default. De klant moet de bevestiging ondersteunen. De toestemming is van toepassing op het proces, de behandeling en de herziening. Als de klant ondersteuning ontbreekt, komt de server terug `consent_required`. **Altijd blokkeren** Verwijder de gereserveerde lezingen. **Altijd toestaan** Grants lezen toegang tot reserveerde projecten op de lijst. De waarschuwing verklaart dat de klant gegevens kan overdragen naar externe diensten of de cloud.

De server registreert elk project dat in `mcp-audit.log` Voor het retourneren van gegevens. De auditregisters verborgen ID's, tools, protocol en resultaten. Als de logging faalt, ontkent de server de lezing. Het wijzigen van de bestand, lijst of beleid herroept subsidies en pagina's. A `stale_context` Het antwoord vraagt om opnieuw te worden geopend. Het sluiten van de klant of stdin eindigt het proces.

<a id="sessione-aperta-di-meridiana"></a>
### Open venster van Meridiana

Open het project in Meridiana en kies **Help > Verbind een assistent aan ...**. Kies wat de assistent kan doen: **Alleen lezen**Of **Lezen, navigeren en wijzigen**. Meridiana kopieert een lijn met de sessiecode naar het clipboard. De eerste keer, gebruik **Kopiëren voor Claude Code** of **Kopiëren voor Codex**, de lijn in een terminal in te vullen en de client opnieuw te starten. Bij latere verbindingen **Code kopiëren** Een herstart van de server in de klant is voldoende. De code dient één client en stopt met werken wanneer het venster ontbindt. Meridiana schrijft nooit in de bestanden van de klant.

Van een broncheckout, installeren de optionele afhankelijkheden met `python -m pip install ".[mcp]"`. De client start de lancer Meridiana houdt in zijn gegevensmap: het loopt `python -m meridiana --mcp --window clipboard` Met dezelfde installatie als het raam. Met de **Flatpak** De lancering loopt `flatpak run --command=meridiana io.github.daniel_g_carrasco.meridiana` De kanaal staat onder `$XDG_RUNTIME_DIR/app/io.github.daniel_g_carrasco.meridiana`.

De klant leest het open project, inclusief onverzadigde wijzigingen. Door standaard, voordat u een voorstel toepast, een stap afwijkt of opnieuw doet, wordt de Meridiana de operaties en de voor- en nawaarden in het raam weergegeven. Kiezen **Ja** om te vooruitgaan. **Nee** Het is op default geselecteerd. Drukken op Enter of Esc of 60 seconden doorlaten zonder te antwoorden, telt ook als Nee.

Om de volgende edities te verlenen, tick **Toestaan voor deze sessie** in het Meridiana-venster voordat u kiest **Ja**. De klant zelf accepteert alleen Ja of Nee. Een open padlock verschijnt op de statusbar terwijl het vertrouwen actief is. Klik op het om vertrouwen te weigeren. Meridiana vraagt nog steeds om bevestiging om een handmatige stap te doen of te herstellen. Het vraagt ook opnieuw na 30 automatisch goedgekeurde verzoeken in 60 seconden of 500 in de sessie.

Voor een reserveerde project, de keuzes in **Settings > Privaciteit** toepassen . **Altijd blokkeren** Een verbinding voorkomen. met **Vragen**Lees de waarschuwing voordat u besluit. **Help > Verbind een assistent aan ...** Ook aanbiedingen **Vertrouwen intrekken** en **Ontkoppelen**. Door een ander project te openen, wordt de assistent ontbindt.

| Werktuig | Open-window operatie |
| --- | --- |
| `open_document` | De handleiding, herziening en samenvatting van het open project. |
| `project_summary`, `read_selection`, `read_checks`, `read_results`, `read_pedigree` | Lees het project, selectie, checks, resultaten en hun afkomst in herinnering. |
| `search_manual`, `read_more` | Zoek de handleiding en herhalen de pagina's van een lange antwoord. |
| `edit`, `fix` | Voorzien een toegestane bewerking (gebouwen, ondergebieden, uitsluiten, energie, consumptie, economie) of een directe fix van een check. |
| `propose_group` | Een bestelde groep van `edit` en `fix`. |
| `apply_change` | Voer het voorstel als één stap na bevestiging of onder de vertrouwen die voor de zitting is verleend. |
| `change_status` | Lees het resultaat van een voorstel. |
| `undo`, `redo` | Undo of redo een stap onder de bevestigingsklausules van de sessie. |

Als het project verandert tussen de voorbeeld en de bevestiging, is het antwoord `stale_context`Lees het weer en maak een nieuw voorbeeld. MCP-wijzigingen gaan in het verhaal van het venster. Gebruik **Opslaan**, **Save als** of **Als nieuwe revisie opslaan** (Ctrl+Shift+R), die een nieuw bestand naast het schrijft met de suffix `_R01`, `_R02`En laat de vorige zoals het was. De technische log `mcp-audit.log`, in de statusmap van het profiel, opgenomen veranderingen en antwoorden zonder project titels, paden of waarden. Requests tot 32 KiB, antwoorden tot 16 KiB. Fixes die commando's, berekeningen of netwerkverzoeken bevatten blijven Windows-activiteiten.
