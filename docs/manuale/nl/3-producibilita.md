<a id="3-producibilità"></a>
# 3. Productie

Een onbestuurde dakplaat, een vlak dak met gesneden lijnen en een kanop naast een gebouw kunnen dezelfde beoordeelde kracht hebben. Ze verschillen in wanneer ze zonlicht ontvangen, hoe warm hun cellen lopen en hoe schaduwen zich over strengen bewegen. Om een verschil in productie te verklaren, houd een baseline variant en verander één toestand tegelijk.

Openen **Productie** met Ctrl+3. In de eigenschappen, beoordelen array's door oriëntatie, koeling, omvormers en verliezen. Controleer het weer en selecteer vervolgens **Berekenen** Of druk op F5. Volg de vooruitgang op de statusbar. Nadat het is voltooid, bekijk de berekende plantresumatie en **Bron**. Als een bewerking de resultaten veroudert, beschrijven alle cijfers nog zichtbaar de vorige loop. Als er een fout optreedt, lees de details en los de oorzaak voordat u ze opnemen.

<a id="collegamento-dei-moduli"></a>
## Module verbinding

Begin met het tellen onder **Arreys**. Voor elke oriëntatie vergelijk module count, kWp, tilt en azimuth met de layout. Twee dakplaatjes kunnen twee afzonderlijke bijdragen geven. Een oost-west-lijst op één dak kan hetzelfde doen. Als je twee richtingen verwacht en slechts één ziet, bekijk dan de layout en de oriëntatie in **Installatie** Voor het veranderen van de verliescoëfficiënten.

Vergelijk vervolgens verbonden modules met modules. Alleen modules in een straling verbonden met een input van een omvormer aanwezig in het ontwerp genereren energie. Met geen modules is er geen aanleiding om te berekenen. Met modules geplaatst maar geen verbonden, is productie nul. De PVGIS-vergelijking houdt ook rekening met verbindingen. Een module buiten een string blijft op het plan, draagt bij aan de geïnstalleerde DC-capaciteit en kan een schaduw gooien.

Als u een rij boven een daklicht toevoegt, selecteert u **Ga naar de PV-installatie** en de onverbindende modules te vinden. Controleer de omvormer en input, voltooit de strengen als de configuratie dit toelaat of herstelt de getroffen verbinding. Review van **Controles** En dan ook F5. Als de capaciteit hetzelfde blijft terwijl de verbonden module telt en kWh stijgt, hebt u een deel van de bestaande layout in dienst gebracht. Herhaal alle modules die opzettelijk ontbindd zijn.

<a id="il-meteo-del-sito"></a>
## Het weer van de site

Over Hover **Bron** boven de resultaten. Lees de oorsprong en de periode en, voor een EPW, de station en afstand. Het weer dat voor de volgende ronde is geselecteerd onderscheidt van de bron die aan de cijfers op het display is aangesloten. Bekijk ook de laatste in **Balans en kosten**In de **Verbruik** wanneer de vraag wordt berekend van productie, in **Installatie** voor de omstandigheden die voortvloeien uit het jaar en in de kaart legende. Identificeer synthetisch weer uitdrukkelijk.

Een typisch jaar combineert urale zonlicht, temperatuur en wind en kan maanden van verschillende jaren samenbrengen. Gebruik het om ontwerpen te vergelijken op dezelfde weersomstandigheden. Het verklaren van een meter lezen voor een bepaalde vorige maand zou ook vereisen dat maand weer en werkelijke operationele omstandigheden. Een discrepantie tegen een typisch jaar alleen kan geen fout vaststellen.

<a id="pvgis"></a>
### PVGIS

Bekijk eerst de locatie van de kaart en de beschikbare hoogte. Met toestemming toegestaan, kan Meridiana al de gegevens hebben gevraagd. Kiezen **Uit PVGIS** om ze te bijwerken. Het Joint Research Centre van de Europese Commissie levert het typische jaar en, afzonderlijk, het afstandshorizonprofiel. Voor deze twee dataset proeft het programma de versie 5.3 en, indien nodig, 6 beta.

Als het jaar aankomt maar de horizon niet doet, kan het weer nog steeds nuttig zijn. In een vallei, specifiek de horisondergrond te controleren voordat u vroeg in de ochtend productie beoordeelt. Een tick maakt gebruik van het beschikbare profiel mogelijk. Het kan de rijk zelf niet herstellen. Openen **Details** op de statusbar om onderhoud, verbindingsproblemen en gebrek aan gegevens te onderscheiden. Gebruik **Opnieuw proberen** wanneer de service weer beschikbaar wordt.

Een geldig jaar voor de site blijft beschikbaar als een update mislukt. De verworven gegevens blijven in de cache en worden opgenomen wanneer u het project bewaart, waardoor offline herberekening op een andere computer mogelijk is. Als u de site verplaatst, controleer dan of nieuwe gegevens zijn verkregen. Het programma gebruikt het weer niet opnieuw van de oude locatie voor het nieuwe punt. Onder **Bestanden > Privaciteit > Privacy** U kunt de toegang tot het netwerk voor het weer uitbreiden.

<a id="scegliere-una-stazione-e-importare-un-epw"></a>
### Een station kiezen en een EPW importeren

Voor een industriële dak op de kust vergelijkt station en plaats wind blootstelling, hoogte en afstand van de zee. Een nabijgelegen station over een rijge kan minder representatief zijn dan een ver weggelegen station op dezelfde kust. Houd de redenering en een herziening met het voorgaande weer. Het weer behoort tot de gedeelde site, dus alleen een nieuwe variant kan de twee dataset niet scheiden.

Kiezen **Uit EPW…** Kies de lokale bestand. De invoer ondersteunt en werkt zonder netwerkvergunning. Het vereist een volledige uurperiode van januari tot december met 8,760 gegevenslijnen in kalenderordre. Als weigerd, controleer dan de header, frequentie, vermiste waarden en extra dagen. Een consistente bestand verkrijgen zonder de vlekken met nul te vullen. Controleer de station, afstand en tijd na F5 en weer in het rapport. Als de bronnen jaren ontbreken, behouden deze kwalificatie in de leverbare.

De horizon blijft gescheiden van de EPW. In fractietijdzonen kan één productieinterval twee consumptietijden overschrijden. Als 2 kWh gelijkwaardige porties van elk bereikt, wordt de balans 1 kWh aan elke uur toegewezen, waarbij constant gemiddelde kracht binnen het interval wordt aangenomen. Vergelijk de intervallen op dezelfde tijdstip bij het controleren van het register.

<a id="gestire-la-riserva-onebuilding"></a>
### Het beheer van de OneBuilding Fallback

In **Nieuw project** of site **Eigenschappen**mogelijk **OneBuilding** Een Fallback EPW. De optie begint uit. Een vertrouwelijk project vereist ook toestemming voor PVGIS. Het onlinetijd in privacy-instellingen te ontbinden houdt beide diensten af.

Wanneer PVGIS het jaar niet kan leveren en de site geen gebruikbare gegevens ontbreekt, zoekt het programma binnen 30 km naar het lokale Europese catalogus voor de dichtstbijzijnde station. Deze radius is een programma voor de selectie van station. De zoekopdracht gebruikt nauwkeurige coördinaten op de computer. Het verzoeken van het archief van climate.onebuilding.org onthult het stationgebied. Als er geen geschikte station beschikbaar is, gebruik dan een gecontroleerde lokale EPW.

Met de terugval weer in gebruik en de toestemming geactiveerd, het programma controleert PVGIS opnieuw op heropening en elke 30 minuten. **EPW behouden** Behoud de cijfers. **PVGIS gebruiken** Het jaar verandert en de recalculatie begint. **Ongedaan maken** herstellen van de eerdere gegevens. Herzien de keuze met **Uit PVGIS**. Een handmatig ingevoerde EPW triggerert geen periodieke controles.

<a id="interpretare-il-secondo-parere"></a>
### De tweede mening interpreteren

Wanneer beschikbaar is, **PVGIS, tweede mening** Het PVcalc resultaat wordt naast de simulatie weergegeven. Lees de periode die op de tile, de crystSi2025-technologie en het gemiddelde van 2005-2023 wordt weergegeven uit de SARAH3-database. De vergelijking maakt gebruik van zijn eigen model en verzamelt verliezen. De multi-jaar gemiddelde kan van het typische jaar verschillen, zelfs met een identieke geometrie. Een gebrek aan vergelijkingsrespons vernietigt de lokale simulatie niet.

Als Meridiana 10,500 kWh tegen 10,000 kWh geeft, is de verschil met betrekking tot PVGIS +5%. Gebruik **Maanden** om het te lokaliseren. Een winterverschillen voor een magazijn achter een hoge gebouw suggereert het controleren van schaduw in lage zonnehoeken. Een uniform verschil vraagt om eerst de aangesloten capaciteit en verlies-aanvallen te controleren. Test deze leidingen door één invoer op een gegeven moment in de vergelijkende kopie te wijzigen.

<a id="ombre-e-mappa-di-irraggiamento"></a>
## Schaduwen en de zon kaart

Gebruik de 3D-visie om het object te identificeren dat de schaduw gooien, de kaart om zijn effect op het relevante planeet te lokaliseren en de jaarlijkse berekening om de elektrische consequentie te kwantificeren. Op een dakterras met een trapvergrendel, eerst controleren of het volume eigenlijk boven het dakniveau wordt ontworpen. Een uitsluiting zonder hoogte kan modules helder houden zonder het volume te vertegenwoordigen dat zonlicht intercepteert.

<a id="seguire-una-giornata-e-leggere-i-piani"></a>
### Een dag volgen en de vliegtuigen lezen

Op de zonnetje van de 3D-uitzicht opent u de kalender vanaf de datum, kiest u de dag en verplaatst u de tijdslider naar het begin van de wisseling. Lees de site horloge. Start de afspelen, stop wanneer de schaduw de eerste rij bereikt en vergelijk de ochtend en de middag. Herhaal in de winter en de zomer vanuit hetzelfde perspectief. Als de zon onder het horizon ligt, verandert de tijd. Voordat u een schaduw op een onverwachte kant correct maakt, controleer u het noorden, de locatie van de site en de geïmporteerde modeloriëntie.

Op het plan of in 3D, bel op **Bekijk > Zonnemap** met I. Wacht op de voorbeeld en dan het gedetailleerde resultaat. Als de legende zegt **te updaten**, laat de verwerking aflopen of controleer het weer voordat u de waarden leest. Onder **Kleur**, kies **Daken** om de beschikbare oppervlakken te bestuderen vóór de plaatsing of **Modules** Om de werkelijke layout te beoordelen. Als er nog geen modules zijn geplaatst, ga dan terug naar de dak.

In **Automatisch** mode, waar modules van de plafond aflopen, geeft de jaarlijkse verlichtingskarte de prioriteit aan het moduleplan. Om een flush-lijst met een ballast-een te vergelijken, lees de planeet, eenheid en bron in de legende en hover over dezelfde locaties. Een soortgelijke kleur op verschillende schaal kan verschillende waarden vertegenwoordigen.

Op een IFC-model met een onregelmatige plafond kunnen sommige modules op een bijbehorende ondersteuningsplank zitten. In de sectie bekijk de centrale hoogte en lijm in relatie tot de ingevoerde plafond. Als de module kaart een band van schaduw toont die je niet kunt identificeren op het dak, controleer dan welk vliegtuig de schaduw kruist en op welke hoogte. Correcteer de referentiegemeterij in een herziening en vergelijk dezelfde modules met het weer en verbindingen onveranderd.

<a id="scegliere-la-grandezza-da-confrontare"></a>
### Kies wat te vergelijken

Onder **Weergeven**, kies **Verlies %** de effecten van hindernissen in relatie tot hetzelfde punt zonder hun effect te isoleren. Als een locatie 1,000 kWh/m² ontvangt en 900 ontvangt, is de verlies 10%. Gebruik deze 10% niet voor de uitkomst van de hele reeks. Switch naar **kWh/m²** De jaarlijkse zonne-energie vergelijken op elk vliegtuig. Een licht schaduwde plek kan nog steeds minder energie ontvangen dan een beter gericht.

met **Zonuren**, kies 21 december, 21 juni of de equinox referentie van 20 maart. Vergelijk de rand naast de parapet met het centrum van de pad. De duur van de zonne-toegang beschrijft de geometrische obstruatie op de gekozen dag. Twee uur lage zon levert niet dezelfde energie als twee uur in de buurt van de middag. Terug naar de jaarlijkse straling en herzien de variant voordat u een definitieve keuze maakt.

<a id="separare-orizzonte-ostacoli-e-file"></a>
### Separatie horizon, obstakels en rij schaduw

In **Verliezen** De instellingen voor **Schaduwwerking van de verre horizon** en **Schaduwwerking van de obstakels in de scène**. In een diagnostische variant schakelt u alleen de laatste uit, herkent en registreert u het verschil in kWh. Herstel het voordat je het horizon test. De eerste test omvat objecten zoals parapets, dakstructuur en naburige gebouwen, de tweede de afgelegen terreinprofiel. Roten kunnen nog steeds elkaar schaduwen met scène-hindernissen ontbreekt.

Voor gesneden grond-mounted rijen vergelijk twee lagen met dezelfde gesneden en module model. Controleer of een breder ruimte een hele rij kost. Op een oost-west dak inspecteert beide richtingen op tegenovergestelde tijden van de dag. Voor een kanop die diagonale door een toren schaduw wordt gekroost, vergelijk twee strengen met dezelfde modules. Het schaduwgebied kan hetzelfde blijven terwijl elektrische verlies verandert. Controleer altijd of de herziende verbindingen haalbaar zijn.

<a id="i-risultati"></a>
## De resultaten

Lees de vier belangrijkste cijfers samen. Bij het vergelijken van twee opstellingen op hetzelfde gebouw, ook de verbonden modules, weersgegevens, verliezen en AC-kracht op te slaan. Dit scheurt een hogere rendement per kWp van het effect van het installeren van meer modules.

<a id="energia-allanno"></a>
### Energie per jaar

De tile toont typisch jaar AC-energie in kWh bij de meter na geïmplementeerde verliezen. Dit is het beginpunt voor de balans. De verkoop is nog steeds afhankelijk van de vraag, opslag en exportgrens. In **Maanden**, controleer of de maandelijkse energieën tot het totale binnen de ronding toevoegen. **Typische dag** In plaats daarvan geeft hij gemiddelde kracht per uur en maand. Een hogere ochtend curve kan de voorkeur van een bakkerij uitleggen voor de oost-achtige pad.

<a id="producibilità-specifica"></a>
### Specifieke opbrengst

Verdeling van de jaarlijkse energie door de beoordeelde kWp gelegd. Met 12,000 kWh en 10 kWp krijg je 1,200 kWh/kWp. Een 9 kWp variant die 11,250 kWh produceert bereikt 1,250 kWh/kWp maar levert 750 kWh minder per jaar. Als u de rangspacing vergroot, vergelijk de totale energie en zelfverbruik voordat u de tweede optie kiest.

<a id="indice-di-prestazione"></a>
### Prestatiequotiënt

PR vergelijkt specifieke rendement met incidentele zonne-energie op de module vliegtuigen, gewogen door de aanhangcapaciteit. Met 1,200 kWh/kWp en 1,500 kWh/m² op het vliegtuig bij een referentie van 1 kW/m², is de ratio 0.80 of 80%. Voor meerdere oriëntatieën gebruik je de gewogen cijfer in **Hoe dit wordt berekend**. Horizontale stationgegevens of een enkele dakwaarde zouden verschillende denominatoren geven.

<a id="potenza"></a>
### Vermogen

Lees de module kWp onder standaard testvoorwaarden (STC), omvormer AC kW en de DC/AC ratio. Met 10 kWp op 8 kW AC is het ratio 1.25. Om de clipping te kwantificeren, zoek dan overbelastingverlies en individuele invertergegevens. Een rond maandelijkse gemiddelde voor een gegeven uur kan de paar uur verbergen wanneer een omvormer verzadigd is terwijl een ander onder de capaciteit loopt.

<a id="leggere-e-conservare-un-grafico"></a>
### Lees en bespaar een kaart

Over een bar, punt of cel om de categorie, serie en waarde te lezen. Met meerdere serijen klikt u op een legende-invoer om het te verbergen en klikt u opnieuw om het te herstellen. In de gedeelde tab schakelt de header van **Grafiek** om te **Tabel** om de waarden kant op kant te lezen en geselecteerde lijnen te kopiëren. Controleer of kolommen energie, gemiddelen of percentages vertegenwoordigen voordat ze worden toegevoegd.

Op lange curves zoals **Duur** in consumptie, gebruik de wielen boven het punt van belang of trek met de linker knop om zoom in een ronde. Draai met de middelste knop naar pan en dubbelklik of kies **Alles weergeven** Om de randen te herstellen. Op grafieken zonder zoom draait de wheel de pagina.

Om met de toetsenbord te kopiëren, klik dan op het punt en druk op Ctrl+C. Menu of Shift+F10 opent het menu. Klik rechts op een punt en kies **Kopiëren van waarden** voor een spot check, **SVG opslaan…** voor een vector draaien of **PNG opslaan…** Voor een afbeelding. Check zoom en zichtbare series eerst. Opnieuw het beeld openen en de titel, eenheden en bereik bekijken voordat u het in een externe verslag plaatst. Voor volledige uurgegevens gebruik je de [Registratie](6-relazione.md#esportare-le-serie-orarie).

<a id="perdite"></a>
## Verliezen

Gebruik de **Verliezen** grafiek om de stappen van zonlicht naar de meter te volgen. Elke verandering is te maken met zijn eigen stap. Bijvoorbeeld, het verliezen van 10% van 100 en vervolgens 10% van de resterende 90 bladeren 81. Als je de twee percentages onjuist toevoegt, dan geeft je 80 procent. Om een verschil tussen varianten te verklaren, vind je de eerste stap waar waarden verschillen.

<a id="trasposizione-riflessione-e-temperatura"></a>
### Transpositie, reflectie en temperatuur

**Transpositiemodel** Perez 1990 als het uitgangspunt, Hay en Davies en het isotropische model. Vergelijk ze met hetzelfde weer als diffuse straling belangrijk is bij het kiezen van een slopende facade en een dak. **Grondreflectie (albedo)** Het begint bij 0.20 en is een fractie. Een hogere waarde verandert weerspiegelt straling. Het berekent niet achterzijde generatie voor een bifacial module.

Voor glasreflectie, controleer of de module een incidence angle modifier (IAM) profiel heeft, bijvoorbeeld uit een PAN-bestand. Anders begint het ASHRAE-model met b0 van 0.05. Voordat u een ochtend discrepantie aan het bodem toevoegt, controleer het gedrag bij grazing incidentie.

Onder **Arreys**, installeer achter koeling voor elk onderveld om de bouwdetectie te passen. Het thermische model biedt vrije luchtcirculatie (Uc 29), een geïnduleerde duct achter dakparallelmodules (Uc 20) of een geïntegreerde geïsoleerde rug (Uc 15). Voor een open kanop en een geïntegreerde plafond, vergelijk de celtemperaturen tijdens hoge straling uren. Een meer geïsoleerde rug verspreidt minder warmte. Controleer de temperatuurverlies en bijgewerkte omstandigheden in Plant.

<a id="distinguere-le-perdite-elettriche"></a>
### Distinctie elektrische verliezen

Volg de volgorde van licht bereikt de cellen naar DC-kracht. Het programma scheurt het effect van de straling van de temperatuur. Een module kan dezelfde jaarlijkse straling ontvangen als een andere, maar meer tijd doorbrengt in lage licht. Voordat u de verschil aan het module-type toevoegt, controleert u het gedrag dat wordt beschreven in de stappen en alle benaderingen die worden vermeld voor de beschikbare datablad.

Voor een stapelgebouw, identificeer een straling die door de schaduw van de bovenste schaduw wordt gekroost. Verlies van licht en de elektrische consequentie voor modules in series zijn afzonderlijke bijdragen. De berekening is standaard van toepassing op de volledige elektrische effect van schaduw. Wanneer u de optimisatoren beoordeelt, controleert u welke modules elk apparaat delen en vergelijkt u netto-energie na conversie. Geregebruik verliezen of latere clipping kan een deel van een upstream winst absorberen.

<a id="impostare-le-perdite-di-esercizio"></a>
### Operatieverlies opzetten

In **Verliezen** Begin met de waarden die in het project zijn vermeld. Een nieuwe configuratie begint met 2% bodem, nul module kwaliteit verlies en 1% mismatch. Een negatieve kwaliteit verlies is een winst. Documenteren elke verandering. Voor een stofdepte vergelijk twee jaarlijkse bodemonderstellingen zonder een lezing na maanden droogte te behandelen als een betrouwbare jaarlijkse gemiddelde.

Behouden **LID uit het moduledatasheet** de aangegeven eerste jaarverlies of de 1% terugbetaling als afwezig. Om een percentage te bepalen, verwijder de doos, voer de cijfer in en controleer de oorsprong ervan in de berekeningsstappen. Vermijd het opnieuw te tellen in de jaarlijkse afbraak die wordt gebruikt voor de balans.

De eerste draadverliezen zijn 1.5% DC bij STC en 1% AC bij gewaardeerde AC-kracht. Dit zijn referentiebedragen. De jaarlijkse verliezen zijn afhankelijk van de urenloading. Voor een kanopie ver van de substatie, voer schattingen uit de kabelberekeningen in de overeenkomstige omstandigheden. Onvermogen begint bij nul en is een totale afname. Voor een geplande midden zomerverstop, beoordel de specifieke uren afzonderlijk.

<a id="come-è-calcolato"></a>
## Hoe dit wordt berekend

Open de tab van deze naam of volg de link van het Helppanel naar de relevante stap. Lees de formule, uitleg, cijfers en eenheden, oorsprong van elke invoer, resultaat en verwijzing. Ontwerpkeuzes onderscheiden van standaard, datasets, weersbronnen en gemodelleerde hoeveelheden. Met meerdere rijen, controleer welke oriëntatie elk stap verwijst naar voordat het vergeleken met het totale.

Wanneer een stap een getalige voorbeeld bevat, identificeer de uren of volg de relevante waarden en vergelijk de vervangende waarden met de hoeveelheden onder de formule. Klik rechts op de uitdrukking en kies **Kopiëren van formule (LaTeX)** om de bron te behouden. Inclusief waarden, eenheden en bronnen bij het citen ervan in een berekeningsnote.

eindigen met **Wat het model niet omvat**. Als het ontwerp afhankelijk is van sneeuw, spectrale reactie, bifacial win of transformator verliezen, identificeer wat de berekening eigenlijk omvat en houd aanvullende berekeningen gescheiden. Controleer bij een omvormer met meerdere ingangen de gegevens voor elke ingang voordat je het totaalresultaat toepast op afzonderlijke MPPT’s. Stel alle benaderingen die de keuze in de leverbare kunnen beïnvloeden.
