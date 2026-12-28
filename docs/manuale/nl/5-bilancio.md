<a id="5-bilancio-ed-economia"></a>
# 5. Balans en kosten

In een distributiecentrum met oost-op-op-loadingbanden en een west-op-op-lag, kan het hoogste-op-op-design nog steeds de ochtendvervoerder start-up afhankelijk van het netwerk laten. Begin met een variant zonder opslag of een exportbeperking. Compoteer productie met het gekozen weer, controleer de wijzigingen onder [Verbruik](4-consumi.md) en open **Balans en kosten** met Ctrl+5. Na elke wijziging selecteer **Berekenen** en de variëteit, bron en berekende plantresumentie te controleren voordat u cijfers vergelijkt.

<a id="autoconsumo"></a>
## Eigen verbruik

Dit cijfer beantwoordt de vraag van een producent. Hoeveel van alle energie die wordt gegenereerd bereikt lokale lading, rechtstreeks of vanuit de batterij? Zonder opslag geeft een uur met 6 kWh van productie en 2 kWh van vraag 2 kWh van lokale gebruik en 4 kWh van uitvoer. Als de volgende uur geen zon of opslag heeft en nog 3 kWh nodig heeft, levert het netwerk die 3 kWh. Zelfverbruik in beide uren is 2 van 6, ongeveer 33%. Het negeren van twee maanden vraag tegen generatie zou deze uitwisseling verbergen.

In **Balans**Begin met de maandelijkse productieverval. Met opslag vertegenwoordigt het zelfgebruikte segment van de bar direct gebruik en **Naar de batterij** vertegenwoordigt de lading. Het percentage tile telt de energie die in feite teruggaat naar laden naast directe gebruik. Het toevoegen van zowel lading als ontlading als nuttige energie zou dezelfde energie twee keer tellen.

<a id="autosufficienza"></a>
## Zelfvoorziening

Van het perspectief van de gebruiker, de 2 kWh geleverd in het voorbeeld bedekt 40% van de 5 kWh vraag. In de tweede **Balans** breuk, toevoegen van directe levering, batterij ontlading en netwerk-invoer voor elke maand. Het bedrag moet overeenkomen met de maandelijkse consumptie. Als zelfconsumptie hoog is, maar zelfzuiverheid laag, kijk dan naar uitbreiding op ongebruikt dakplaatjes. Als u al zwaar exportt en nog steeds de aandrijving koopt, probeer dan een latere generatie profiel of verander de vraag voordat u opslaggrootte vergroot.

In **Jaar**, elke kolom vertegenwoordigt een dag en elke rij een uur van de energie die op de site wordt gebruikt. Lees licht en donkere gebieden tegen de grafische schaal. Om een weekend lull te interpreteren, vergelijk dezelfde periode in **Verkoop > Jaar**. Als de vraag naar koelkast blijft, maar de zonnevoorziening afneemt, controleer dan het urenregistre. Als de vraag ook afneemt, is de site-operatie de beperking.

<a id="imporre-un-limite-allo-scambio"></a>
### Een exportgrens vaststellen

In de economische eigenschappen onder **Ingevoerde energie**onderscheidt **geen limiet** van nul in **Exportgrens**. Zero voorkomt alle export. Voer de limiet in kW in, recompteer en zoek de gesneden kWh in de details. In de 6 kWh uur boven, zonder een batterij en met een 1 kW-limit, worden 2 kWh gebruikt, 1 uitgevoerd en 3 gesneden. De productie blijft 6 kWh. Binnenkorting naast de barsegmenten om het totaal te verzoenen.

De limiet geldt na direct gebruik en opladen. Als een parkeerplaats slechts wekelijks laden levert, inspecteer de zomer zondag afzonderlijk. Een batterij die al op zaterdag vol is, kan het overbod onbepaalde tijd niet absorberen. De horloge steunt een energie-analyse. Het transit gedrag en de prestaties van de exportcontroller vereisen afzonderlijke gegevens en controles.

<a id="configurare-una-batteria-reale"></a>
### Een echte batterij configureren

In **Installatie > Opslag > Configure**, gebruik **Accu kiezen…**. Identificeer het complete systeem en zijn gebruikbare energie. Voor een retrofit met een onafhankelijke converter kies dan AC-verbinding en een batterij die voor dat gebruik is aangegeven. Voor DC-verbinding selecteer de hybride omvormer van het project onder **Opslagomvormer**. Als de verwachte eenheid ontbreekt, controleer eerst de omvormers die in de variant zijn geïnstalleerd.

Geef het aantal **Batterijsystemen parallel afwerken**. Twee systemen met 5 kWh gebruikbaar elk biedt 10 kWh als het koppel dat toelaat. Voer niet het aantal interne modules in één systeem in. Een gedeelde converter kan de kracht beperken, zelfs als de capaciteit toeneemt. Efficiëntie moet een volledige AC rondreis bedekken, ofwel uitdrukkelijk op die basis in het datablad of door de ontwerper ingediend. De efficiëntie van het opladen alleen is ontoereikend.

Lees het resultaat voordat u zich aanmelde. Voor **Incompatibele configuratie**, het koppelen, model of hoeveelheid corrigeren. Voor **Onbekende compatibiliteit**, zoeken naar bewijzen die de exacte modellen dekken, zelfs binnen één merk. Een gedocumenteerde koppeling kan nog steeds gebrek aan spanning, stroom, lading of loslating-energiegrens of de toegestane hoeveelheid. Als de berekening stopt, verstrekken we gedocumenteerde gegevens of wijzen we terug naar het geval zonder opslag. Verwijder de batterij na het vervangen van een hybride omvormer. Gebruik **Opslag verwijderen** om het systeem uit het ontwerp te halen van deze dialoog.

Kiezen **Opslagconfiguratie toepassen** En kijk dan het model, **Hoeveel** en geïnstalleerde kosten per gebruikbare kWh onder **Economie en balans > Opslag**. U kunt ook de catalogus opnieuw openen of kiezen **Geen batterij** Hier is. Als u de hoeveelheid wijzigt, herleent u de grenzen in de plant. Na computing, vergelijk de capaciteit en energie die wordt geleverd met laden in de samenvatting. De capaciteit bepaalt hoeveel u op een gegeven moment kunt opslaan. De tweede cijfer voegt de vergoedingen over het jaar toe.

<a id="controllare-il-ciclo-giornaliero"></a>
### De dagelijkse cyclus controleren

De balans begint met een lege opslag. Het belastingen van overtollige PV en ontladingen tegen residuele vraag binnen de kracht- en capaciteitsgrens. Als een check, in een volledige cyclus 4 kWh ingetrokken bij 90% rond-trip efficiëntie kan 3.6 kWh terugkeren met voldoende vraag en tijd. Laat de energie nog op het einde van de periode opgeslagen. Vergelijk gevallen uit dezelfde initiële staat en controleer de eerste actieve uren in het register.

Het programma maakt gebruik van AC-productie en toepast gelijkwaardige rond-trip efficiëntie op één keer, zelfs met DC-copping. Het geeft geen credit voor het herstellen van omvormer clipping. Het resultaat vertegenwoordigt geen tarief arbitrage, overnachtingsnetwerkloading of backup autonomie. Als opslag weinig bijdraagt, kijk dan eerst voor overtollige uren en dan voor de volgende netwerkverzoek. Een school die wekenlang gesloten is, kan de tweede voorwaarde ontbreken.

<a id="il-primo-anno"></a>
## Het eerste jaar

Openen **Factuur** en vergelijk de kolommen met en zonder het systeem maand per maand. De berekening bedekt de variabele component aan de invoerde prijzen. Het vermijden van 100 kWh bij €0.25/kWh bespaart €25. Verkoop van 40 kWh bij €0.10/kWh over dezelfde periode verdient een afzonderlijke €4. Verwijder het niet opnieuw uit de kolom met het systeem. De maandelijkse verschillen verzamelen en vergelijken met **Besparing, eerste jaar**En dat het om rond te laten.

<a id="simulare-una-comunità-energetica"></a>
### Modellen voor een energiegemeenschap

Onder het Italiaanse profiel, houd een baseline variant en mogelijk **Het systeem bevindt zich in een gemeenschap (CER)** In de andere. Voer het gedeelde percentage, verwachte zoneprijs in €/MWh, TRASE in €/kWh en het kapitaalverleningssteun. Controleer de zone die is afgeleid van de adres of selecteer Noord, Centrum of Zuid en eilanden uitdrukkelijk. In **Hoe dit wordt berekend**, controleer de zone, tarieven en incentiven apart van de verkoop.

Met 1,000 kWh geëxporteerd, een 60% aandeel geeft 600 kWh van gemodelleerde gedeelde energie. De schatting is van toepassing op het percentage voor de jaarlijkse uitvoer zonder de urale invoer van de andere leden te herstructureren. Een export- of opslaggrens kan deze basis verminderen. Het model geldt voor de premium tarief en TRASE component voor gedeelde energie voor de eerste twintig jaar van de analyse. De subsidie beïnvloedt de tariefbehandeling en wordt niet automatisch uit de investering afgebroken. Documenten en de basis voor de aannames afzonderlijk.

<a id="valore-attuale-netto"></a>
## Netto huidige waarde

Onder **Financiële parameters** de term, kortingssteun, energieprijzengroei, kostengroei en moduleverlaging. Het Italiaanse profiel begint op 25 jaar, met een kortingssnelheid van 4% en een jaarlijkse groei van 2% voor beide series. Minus één voor degradatie vereist de datasheet waarde. In afwezigheid gebruikt de berekening 0.4% per jaar. De afname verlaagt de productie van twee jaar. Houd het apart van de eerste lichtinducte vervorming.

In netto huidige waarde (NPV) wordt de eerste uitgaven in volle waarde berekend. Bij 4%, is een netto ontvangst van € 104 per jaar vanaf nu 100 € waard vandaag. Het programma bedraagt de gediscontineerde stroom en deelt de eerste outlay af. Een positieve NPV geeft een overmaat aan onder de genoemde aannames. Om de afhankelijkheid van prijsgroei te testen, dupliceren en de prijsgroei tot nul vaststellen, waardoor alles anders onveranderd wordt. Controleer het verschil in NPV naast energie in kWh, wat onveranderd moet blijven in dit test.

<a id="il-rendimento"></a>
## Retour

Onder **Investerings- en exploitatiekosten** Kies tussen de turnkey kosten per kWp en een totale quotatie. Een positieve totale neemt voorrang en wordt aangenomen dat de batterij wordt opgenomen. Zonder een totaal, neem bijvoorbeeld 10 kWp bij € 1,300/kWp plus 5 gebruikbare kWh bij € 650/kWh. De **Investering** De tile moet € 16,250 ton tonen. Met een all-inclusive quotatie van €15,000 zou het €15,000 moeten tonen. Bij het verwijderen van de opslag, update ook de totale quotatie.

In het Italiaanse profiel beginnen de kosten van de uitvoering bij €20/kWp per jaar. Omvormer vervangingsdefault tot 12 jaar bij €150/kW van AC-power. Stel het jaar en de kosten uit de quotatie, of gebruik het jaar nul om het evenement te uitsluiten. Met 8 kW AC, zoek dan een vervanging van € 1,200 in het gekozen jaar. De optionele **Fiscale aftrek over 10 jaar** De investering wordt verdeeld in tien gelijke installaties. Zet het alleen als een gedocumenteerde aanname.

In **Jaarlijks** zoeken naar een afname in netto cash flow wanneer de omvormer wordt vervangen en voor het effect van deducties eindigt. In **Kasstroom**Zie waar de cumulatieve cashflow de investering herstelt. Verwijder eenvoudige betaling terug van gedecontroleerde betaling terug in de details. Als de herstel buiten de studieperiode valt, meld het als zodanig. De analyse verandert de economische aanname.

De **Interne rentabiliteitspercentage** Het is de snelheid die NPV nul maakt. Als het programma het niet kan bepalen, inspecteer de tekenen van de cash flows en gebruik NPV op de aangegeven tarief. **Gemiddelde kostprijs** de huidige waarde van investeringen, operationele en vervangende activiteiten door afschotte productie te delen. Het omvat alle generaties, inclusief energie die geen aankopen verplaatst. Met beperkte export, check de korting en daadwerkelijke besparingen ook.

<a id="prezzi"></a>
## Prijzen

Onder **Energie gekocht** de vermijdbare variabele kosten voor F1, F2 en F3, met inbegrip van de toepasselijke belastingen. Verwijder vaste tarieven die blijven, zelfs zonder invoer. Voor een flat tarief treedt dezelfde waarde drie keer. Onder **Ingevoerde energie** De verkoopwaarde per kWh invoeren. Een prijs van €100/MWh is €0.10/kWh. Als de verkoop onverwachts de NPV domineert, controleer dan eerst deze conversie.

De initiële Italiaanse prijzen van €0.25/kWh voor aankopen en €0.10/kWh voor verkoop zijn indicatief. Overzicht over de resterende gebrekkingen in **Hoe dit wordt berekend** en **Controles**. Voor een workshop met een avondswisseling, verander alleen F2 en controleer of de wijziging in besparingen weerspiegelt de kWh die in die band wordt geleverd. Een batterijverzetting 's avonds vermijdt aankopen tegen de prijs van de verzettingsaart.

<a id="dalle-curve-di-taglia-alle-varianti"></a>
## Van grootte curves tot varianten

Openen **Grootte**. Vergelijk zelfconsumptie en zelfzuiverheid als kWp verandert, lees dan NPV in dezelfde horizontale positie. De referentie markeren het huidige ontwerp. De schuim schaal generatie, beoordeelde krachten en elke totale quotatie proportioneel. Het houdt de lading en opslagconfiguratie. Een tweede noordelijke dak met een hoge parapet heeft een ander profiel. Voordat u het graf maximum aanvaardt, leg dan die plafond uit in een variant en herzien de schaduw.

Onder **Opslag** Vergelijk zelfzuivering en NPV tegen capaciteit in plaats daarvan. Deze curves verkennen generieke batterijen met een kracht in kW gelijk aan de helft van hun capaciteit in kWh, 90% ronde-trap efficiëntie en de aangegeven eenheidskosten. Voor een totale quotatie vervangt de vergelijking de oorspronkelijke batterij, met schatting van de kosten op dezelfde prijs. Als de bedekking van de platen en de NPV tussen 5 en 10 kWh valt, controleer dan het kleinere commerciële model en de werkelijke kracht ervan.

<a id="confrontare-due-progetti-realizzabili"></a>
### Vergelijk twee bouwbare ontwerpen

Kiezen **Varianten > Nieuwe variant van deze een...** Ctrl+Shift+N). Geef de opties duidelijke namen zoals “East bays without storage” en “East bays with storage”. U kunt de actieve variant van het menu hernoemen. Selecteer de die u wilt bewerken op de bar. De site, gebouwen, obstakels en consumptie worden gedeeld. Subgebieden, apparatuur, verbindingen, verliezen en economie onderscheiden de opties. Gebruik afzonderlijke herzieningen om verschillende bouwgeometries of schijfpatronen te vergelijken.

Rennen **Varianten > Vergelijk de varianten ...** Ctrl+Shift+C). Wacht tot elke kolom om de computing te voltooien. Als een fout waarden vervangt, dan terug naar die variant en de oorzaak correct. Vergelijk de capaciteit, het rendement en de schaduw eerst, vervolgens de omzet, investeringen, NPV en de terugbetaling. De beste waarde van elke rij kan bij een ander ontwerp behoren. Kopieer de tabel en registreer het weer, het ladingprofiel en de quotatiedatums. Om een variant te verwijderen, ga eerst naar een andere en controleer de naam te verwijderen.
