<a id="4-consumi"></a>
# 4. Verbruik

Hoeveel energie zal de workshop gebruiken terwijl de dakoppervlak wordt gegenereerd? Twee sites die 12,000 kWh per jaar gebruiken, kunnen heel verschillende antwoorden geven. De ene werkt maandag tot vrijdag, de andere loopt de hele nacht koude winkels. Voordat u het systeem hebt gemeten, bepaal wanneer de site de kracht trekt en controleer of de simulatie zijn afsluitingstijden weerspiegelt.

<a id="da-dove-vengono"></a>
## Waar het vandaan komt

Openen **Verbruik** met Ctrl+4 en kies **Basis**. Gebruik een factuur om het aanbodpunt te identificeren. Blijf in de **POD-code**, kies **Aansluiting** van Home, Andere gebruikten bij lage spanning en Medium spanning, en **Afgesloten vermogen** In de kW. Als de code is gevlaggen, controleer dan de IT-sequentie, drie cijfers, E en acht cijfers. Dit controleert het format. Het invoeren van de code ontvangt geen meter lezingen.

Definieer de ladinggrens. Als de dak alleen de workshop levert, laat de afzonderlijke kantoormeter buiten. Waar een generator al werkt, kan de netto-importen de vraag op de site vermijden. Herstructureren van de vraag over de overeenkomstige intervals van de beschikbare records voordat een vervanging wordt gemodelleerd. Als je alleen import lezingen hebt, identificeer dan precies welke lading je modelleert.

<a id="scegliere-la-base-e-conservare-le-misure"></a>
### Een basis kiezen en lezen behoud

Gebruik lezingen als ze representatieve activiteiten, maandelijkse facturen als je het seizoenspatroon kent, of jaarlijks bands als alles wat je hebt is een tariefbreuk. Met één totaal kun je verschillende plausibele schema's verkennen. Herhaal de periode en onderscheid werkelijke lezingen van schattingen en aanpassingen. Het toevoegen van twaalf facturen met overlappingdatums telt een deel van de lading twee keer.

Bewaar een herziening voordat u de basis wijzigt. Het afwisselen van een gemeten curve verwijdert de lezingen uit de berekening en de huidige gegevens. Terug naar een jaarlijkse totale verlicht de finere breuken. Undo de wijziging onmiddellijk om ze te herstellen, of de herziening opnieuw te openen of de oorspronkelijke bestand weer te importeren. Varianten in hetzelfde project delen consumptiedaten.

<a id="dal-totale-annuo-a-una-settimana-di-lavoro"></a>
### Van een jaarlijkse totale tot een werkweek

Kiezen **Jaarlijks totaal**12,000 onder de **Jaarlijks verbruik** Kies een **Typisch profiel**. met **Kantoor**, check **Week** Het verschil tussen een weekdagmiddag en zondag. Switch naar **Constant** zonder het totaal te veranderen en te herbergen. De gemiddelde lading blijft ongeveer 1.37 kW, of 12,000 kWh verdeeld door 8,760 uren. In het tweede geval wordt de duur curve horizontale. Als de totale wijzigingen ook zijn, controleer dan of het veld nog steeds automatisch is ingesteld.

Voor een huis, onderscheid dagtijd bezetting van afwezigheid tijdens de werktijden. Voor de industrie vergelijkt u een wekelijks wisselkoers, twee wisselkoers, waaronder zaterdagmorgen en continu werk. Scholen, winkels en hotels hebben elk een eigen profiel. De vorm weegt uren, dagen en maanden anders. Zelfs als het totaal afkomstig is van een factuur, is de resulterende piektijd nog steeds een schatting.

Onder het Italiaanse profiel, nul in het jaarlijkse veld verwijst naar de automatische schatting. Tot 20 kWp neemt het programma een huis aan. Boven die grootte neemt het een enkelomvangende onderneming aan met vraag gebaseerd op productie waar beschikbaar is, of geschat uit systeemcapaciteit. Dit is een modelconvention. Op een opslag kan derhalve een vergelijkbare jaarlijkse productie en consumptie een gevolg zijn van de schatting zelf. Bekijk de verklaring onder de velden en de bron voordat u conclusies maakt over de site-operaties.

<a id="ripartire-le-bollette-senza-perdere-la-stagionalità"></a>
### Behoud van seizoensgebonden vraag bij het invoeren van facturen

Onder **Jaarlijks, per band**Probeer 6,000 kWh voor F1, 4,000 voor F2 en 2,000 voor F3. Selecteren **Berekenen**, controleer het totaal van 12,000 kWh en vergelijk de drie bedragen in de **Maanden** De tafel. Het veranderen van het profiel redistribueert energie binnen elk band terwijl het behoud van de drie energie-totalen. Een band die op nul achtergelaten is naast twee voltooide bands, levert niets aan. Krijg de ontbrekende lezing voordat je de scheiding accepteert.

Als de workshop in augustus afsluit, wisselen we naar **Maandelijks en per band (facturen)**. Het netwerk kan in eerste instantie rond getallen van de eerder berekende lading bevatten. Vervang ze allemaal, één maand per keer, bevestigen elke cel. Vergelijk de drie augustuscellen samen met standby consumptie, dan de twaalf ronden met de jaarverslag. De berekening behoudt nu elke maand en bandcombinatie. Het profiel bepaalt nog steeds welke uren binnen elke combinatie voor die kWh rekenen.

<a id="preparare-il-csv-del-contatore"></a>
### Het voorbereiden van de CSV meter

Werk op een kopie met één headerlijn en één meteringspunt. Plaats de dag voor de maand en gebruik de starttijd van elk interval. Als de leverancier op het einde van de intervallen lezingen stampt, verplaats dan elke lezing naar zijn begin, inclusief het middernacht lezen. Houd de originele om de daggrens te controleren. De lezer herkent tabs, commas en semicollen. Met een decimal comma, gebruik een van de andere twee delimiters.

**Eén rij per interval.** Houd de datum en tijd samen of in twee kolommen, plus een enkele waardekolom. Bijvoorbeeld, met de header `Data,Ora,kW`De rij `15/01/2025,08:15,4` Een gemiddelde van 4 kW. Verwijder de rekeningen, totalen, reactieve energie en exporten van de kopie. De lezer kan de laatste getal column als het lezen behandelen en andere velden met de datum combineren. Een plausible total kan de juiste kolom niet identificeren.

**Een rij per dag.** Houd de datum gevolgd door 24, 48 of 96 numerieke kolommen in volgorde, voor uren, half uur of kwartaal uur respectievelijk, beginnend middernacht. Verwijder de dagelijkse totale kolom. Controleer dat het aantal lezingen consistent is. Voor dagen met herhaalde uren, voorkeur individuele intervallijnen met uitdrukkelijke UTC offset.

<a id="importare-e-controllare-le-unità"></a>
### Importeren en controleren van eenheden

Selecteren **Gemeten curve (CSV)**. Voordat je kiest **CSV importeren…**, set **energie per interval (kWh)** of **gemiddeld vermogen (kW)**. U kunt ook de file picker openen met **Curve** of **Computatie > Import een lading curve ...**. Controleer het aantal geïmporteerde waarden en berekent het jaar. De tellen verwijzen naar herkenbare lezingen, die de resulterende uren kunnen uittellen.

Vier opeenvolgende vier kwartiers met een gemiddelde van 4 kW, elk 1 kWh circa, of 4 kWh in totaal. Als de uur 16 kWh toont, lees je waarschijnlijk kW als kWh. Als de bestand al vier lezingen van 1 kWh toont, dan zou het kiezen van kW slechts 1 kWh in totaal geven. Correcteer de eenheid en import opnieuw. Voor tijdslijnen converteert het programma de stroom met behulp van de gemiddelde ruimte tussen verschillende momenten. Standaardiseren de gegevens eerst als de samengestelde frequentie verandert.

<a id="verificare-calendario-e-lacune"></a>
### Check de kalender en missende lezingen

De lezingen in dezelfde uur worden gezamenlijk toegevoegd. Duplicate lijnen kunnen de vraag inflateren, terwijl een ontbrekende kwartaal het kan verminderen zonder een ontbrekende uur te laten. Controleer voor duplicaten, negatieve tekens, vallen en schaalwijzigingen voordat u invoert. Als er geen geldig paar is gevonden, controleer dan de header, delimiter, datum en decimal separator op een gewone rij en een met fractiele waarden.

Wanneer de uren teruggaan, kunnen twee lokale lezingen om 02:00 verschillende momenten vertegenwoordigen. ISO timestamps zoals `2025-10-26T02:00:00+02:00` en `2025-10-26T02:00:00+01:00` Laat het programma ze onderscheiden. Zonder offset kan ambiguur worden verloren en onbepaalde lenteuren kunnen vooruit gaan. Een kloof in de kalender alleen is onvoldoende bewijs van een sluiting.

De berekeningskaart geeft dagen naar het referentiegebied door bij elke datum voor dezelfde weekdag te kijken. Het weigert een curve als meer dan 20% van de uren na aanpassing verdwijnen. Binnen die limiet interpolert het gapen en kan de waarden aan de uiteinden uitbreiden. Deze tolerantie geeft geen garantie op de kwaliteit van de gegevens. Als de top seizoen is ontbreken, herstel dan die periode of gebruik facturen en openbaar de aanpak.

<a id="ricostruire-il-carico-di-un-sito-misto"></a>
### Herstel van de vraag op een gemengde gebruikte site

Overweeg een bedekt markt met voortdurend koude winkels en PV-kanopies boven de vanbanden. Als koeling en lading een meter delen, controleer dan of de hoofdmeter curve al de lader bevat voordat u lezingen toevoegt. In een kwartaal met 6 kWh bij de hoofdmeter, waaronder 2 bij de laden, is de siteverbruik nog steeds 6 kWh. Het toevoegen ervan opnieuw zou het verhogen tot 8 kWh precies wanneer u zonnecovering wilt beoordelen.

Om nieuwe laden te modelen, bereid u een aparte reeks voorspellingen buiten het programma voor, aanpassen met meterintervallen en het bedrag invoeren in een afzonderlijke herziening. In **Week** Zoek de verhoging wanneer voertuigen terugkeren, dan controleer dat overnachtingsbasisbelasting onveranderd is als de lading gedurende de dag eindigt. Als de vraag ook op zondag stijgt wanneer voertuigen weg zijn, controleer dan de kalender die gebruikt is om de serie te bouwen.

In een school met een gevangen dak en een avondsporthal, kan de hal open blijven wanneer de klasruimten gesloten zijn. Vergelijk het schoolprofiel met tariefbanden in een vakantie en een leermaand. Als het avondgebruik aanzienlijk is, behoud dan tenminste de maandelijkse facturen en wijst u dat de trainingsachten verwachte blijven. Het bepalen of de westelijke plafond dien dat lading vereist lezingen die laatmiddag van 's avonds onderscheiden.

<a id="i-risultati"></a>
## De resultaten

In **Hoe dit wordt berekend**Identificeer de werkelijk gebruikte basis. Als een synthetisch profiel nog steeds verschijnt wanneer u verwacht dat de lezingen worden gelezen, controleer dan dat de invoer is voltooid en dat u de modes niet hebt gewisseld. Voor de gedeelde inspectie en kopieerbevelen zie [Charts](3-producibilita.md#leggere-e-conservare-un-grafico).

<a id="consumo-allanno"></a>
### Verbruik per jaar

Vergelijk de lijst met de aanbodverklaring en **Maanden** Met individuele facturen. Voor gemeten gegevens, ook onderzoek verschillen als gevolg van kalender mappen. In **Jaar**Elke kolom is een dag en elke volgorde een uur. Een sterke horizontale band suggereert herhaalde gebruik. Een geïsoleerde kolom garandeert dat de lezingen van die dag worden gecontroleerd. **Typische dag** gemiddeld per uur en maand, verzachten deze zeer uitzonderingen.

Om elke dag in 24 rijs te tonen, de **Jaar** matrix gemiddeld de herhaalde herfst uur en interpoleren de ontbrekende lente uur van zijn buren. De jaarlijkse matrix van de energie die op de site wordt gebruikt volgt dezelfde conventie. Om totalen te verzoenen, gebruik de uren serie met UTC offset en vermijd het samenvullen van kaartcellen.

<a id="le-fasce"></a>
### De bands

In het Italiaanse kalenderprogramma, **F1** De werkdagen zijn maandag tot vrijdag van 08:00 tot en met 19:00, maar niet uitgesloten. **F2** de omvang van 07:00 tot 08:00 en 19:00 tot 23:00 op die dagen en 07:00 tot 23:00 op zaterdag. Andere uren, zondag en openbare vakantie vallen in **F3**. Check start op 07:00 en 08:00 op een gewone dinsdag. Het verschil beïnvloedt besparingen wanneer [Prijzen](5-bilancio.md#prezzi) verschillen is.

<a id="la-forma-dei-consumi"></a>
### Vorm van het verbruik

Lees **Hoogste uur** De hoogste uren betekent kracht. Een korte start-up kan het overschrijden. **Basisbelasting** Het is de vijfde procent, een niveau dat met of overschreden is voor ongeveer 95% van de uren. Een gemiddelde lading van 2 kW en een piek van 8 kW geven een **Belastingfactor** van 25 procent. **Duur** De uren worden door de dalende lading gerangschikt. Een top aan de linker gevolgd door een lange lage sectie geeft aan een paar verzoekende uren, maar vertelt u niet wanneer ze optreden.

Terug naar **Week** Om ze te vinden in de gemiddelde week. Vergelijken **Tussen 8 en 18** en **Weekenden en feestdagen** met de aangegeven openingsaarten. Deze aandelen kunnen overlappen. Zaterdag bij 10:00 behoort aan beide. Als de site alleen 's nachts werkt en het graf om middernacht opkomt, controleer dan het profiel en de tijdzone voordat u naar de balans gaat.
