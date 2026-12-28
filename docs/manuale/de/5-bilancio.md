<a id="5-bilancio-ed-economia"></a>
# 5. Bilanz und Wirtschaftlichkeit

In einem Vertriebszentrum mit Ost-Front-Ladebäumen und einem West-Front-Lager, kann das höchste Zeilen-Design den Morgen-Transport-Start-Up immer noch auf dem Netz abhängig lassen. Beginnen Sie mit einer Variante ohne Speicher oder eine Exportgrenze. Produktion mit dem gewählten Wetter auswählen, Schwankungen unter [Verbrauch](4-consumi.md) und öffnen **Bilanz und Wirtschaftlichkeit** mit Ctrl+5. Nach jeder Änderung wählen Sie **Berechnen** und prüfen Sie die Variante, Quelle und berechnete Anlage-Summary vor der Vergleich von Zahlen.

<a id="autoconsumo"></a>
## Eigenverbrauch

Diese Figur antwortet die Frage eines Herstellers. Wie viel von der generierten Energie erreicht die lokalen Ladungen, direkt oder aus der Batterie? Ohne Lagerung gibt eine Stunde mit 6 kWh Generation und 2 kWh Nachfrage 2 kWh lokaler Nutzung und 4 kWh Export. Wenn die nächste Stunde keine Sonne oder Speicher hat und weitere 3 kWh benötigt, liefert das Netz diese 3 kWh. Selbstverbrauch in beiden Stunden beträgt 2 von 6, etwa 33%. Die Verweigerung von zwei Monaten Nachfrage gegen Generation würde diesen Austausch verbergen.

In **Bilanz**Beginnen Sie mit der monatlichen Produktionsabbreitung. Mit Speicher stellt das selbstverbrauchte Segment der Bar die direkte Verwendung und **In die Batterie** Vertreter der Ladung. Der Prozentsatz von Tile berechnet die tatsächlich zurückgegebene Energie in Lasten zusätzlich zu direkter Nutzung. Wenn man sowohl die Ladung als auch die Entladung als nützliche Energie hinzufügt, wird die gleiche Energie zweimal berechnet.

<a id="autosufficienza"></a>
## Autarkiegrad

Aus der Perspektive des Benutzers decken die in dem Beispiel bereitgestellten 2 kWh 40 % der 5 kWh Nachfrage ab. In der zweiten **Bilanz** Abbrechen, hinzufügen direktes Liefer, Batterie-Ausladung und Netzimport für jeden Monat. Die Summe sollte den monatlichen Verbrauch entsprechen. Wenn die Selbstverbrauchsrate hoch ist, aber die Selbstzufuhr niedriger ist, dann überprüfen Sie die Ausdehnung auf ungenutzte Dachplätze. Wenn Sie bereits schwer exportieren, aber noch in der Nacht Strom kaufen, versuchen Sie ein späteres Generation-Profil oder wechseln Sie die Nachfrage vor der Größe der Speicherung.

In **Jahr**, jede Spalte repräsentiert einen Tag und jede Reihe eine Stunde von Energie auf dem Standort verwendet. Lesen Sie Licht und Dunkelflächen gegen die Chart-Skala. Um einen Wochenende-Lull zu interpretieren, vergleichen Sie die gleiche Zeit in **Verbrauch > Jahr**. Wenn die Kühlung Nachfrage fortgesetzt, aber die Sonnenversorgung verschwindet, überprüfen Sie das Uhrzeitregister. Wenn auch Nachfrage abnimmt, ist die Standort-Betriebsführung die Einschränkung.

<a id="imporre-un-limite-allo-scambio"></a>
### Einführung einer Exportgrenze

In den wirtschaftlichen Eigenschaften unter **Eingespeiste Energie**zu unterscheiden **ohne Grenze** Von Null in **Exportgrenze**. Zero verhindert alle Exporte. Geben Sie die Grenze in kW ein, rechnen Sie wieder und suchen Sie nach der abgeschnittenen kWh in den Details. In den 6 kWh Stunden oben, ohne Batterie und mit einer 1 kW-Limite, 2 kWh werden verwendet, 1 exportiert und 3 abgeschnitten. Die Produktion bleibt 6 kWh. Inkludieren Sie die Kurtierung neben den Barsegmenten, um das Gesamt zu vereinigen.

Die Grenze gilt nach direktem Gebrauch und Ladung. Wenn ein Parkplatz nur Wochentaglastung bereitstellt, überprüfen Sie die Sommerwochen separat. Eine Batterie, die bereits am Samstag gefüllt ist, kann das Überfluss nicht unendlich absorbieren. Die Stunde-Schritte unterstützen eine Energie-Erwartung. Transitionelle Verhaltensweisen und Exportkontrollerleistungen erfordern separate Daten und Überprüfungen.

<a id="configurare-una-batteria-reale"></a>
### Einrichtung einer echten Batterie

In **Anlage > Speichern > Konfigurieren**, Gebrauch **Batterie wählen…**. Identifizieren Sie das komplette System und seine nutzbare Energie. Für einen Retrofit mit einem unabhängigen Konverter wählen Sie AC-Kopplung und eine für diesen Einsatz angegebenen Batterie. Für DC-Kopplung wählen Sie den Hybrid-Wechselrichter des Projekts unter **Speicherwechselrichter**. Wenn die erwartete Einheit fehlt, prüfen Sie zunächst die Wechselrichter, die in der Variante installiert sind.

Geben Sie die Zahl der **Vollständige Batteriesysteme parallel**. Zwei Systeme mit 5 kWh benutzerfähig, jede bietet 10 kWh, wenn das Paar es erlaubt. Geben Sie nicht die Anzahl der internen Module in ein einziges System ein. Ein geteilter Konverter kann die Leistung einschränken, auch wenn die Kapazität erhöht wird. Die Effizienz muss eine vollständige AC-Rundfahrt abdecken, entweder ausdrücklich auf dieser Grundlage in der Datenspeicher oder vom Designer eingegeben. Die Entladungseffizienz allein ist unzureichend.

Lesen Sie das Ergebnis vor der Anwendung. Für **Unverträgliche Konfiguration**, die Pauschal, Modell oder Menge korrigieren. Für **Kompatibilität unbekannt**, suchen Sie nach Beweisen, die die genauen Modelle abdecken, auch innerhalb eines Marks. Eine dokumentierte Paarung kann noch fehlen Spannungs-, Strom-, Ladungs- oder Entladungsleistungsgrenze oder die erlaubte Menge. Wenn die Berechnung aufhört, geben Sie dokumentierte Daten oder wenden Sie sich an den Fall ohne Speicherung. Die Batterie wird nach dem Ersatz eines Hybrid-Wechselrichter neu eingesetzt. Verwenden **Speicher entfernen** das System aus dem Design aus diesem Dialog zu entziehen.

Wählen **Speicherkonfiguration anwenden** Und überprüfen Sie das Modell, **Wie viele** und installiert Kosten pro benutzerdefinierte kWh unter **Balance und Wirtschaft > Lagerung**. Sie können auch den Katalog neu öffnen oder wählen **Keine Batterie** Hier ist. Wenn Sie die Menge ändern, wenden Sie die Grenzen in der Pflanze zurück. Nach der Computing vergleichen Sie die Kapazität und die Energie, die auf Lasten geliefert wird, im Zusammenhang. Die Kapazität messen, wie viel Sie gleichzeitig speichern können. Die zweite Figur ergänzt Entlastungen im Laufe des Jahres.

<a id="controllare-il-ciclo-giornaliero"></a>
### Überprüfen des täglichen Zyklus

Die Balance beginnt mit leerem Speicher. Es belastet von Überfluss PV und Entlastungen gegen Rückstand Nachfrage innerhalb von Leistungs- und Kapazitätsgrenzwerten. Als Überprüfung kann in einem vollständigen 4 kWh-Zyklus bei 90% Runde-Trip-Effizienz zurückkehren 3.6 kWh mit ausreichender Nachfrage und Zeit. Erlauben Sie, dass die Energie am Ende der Zeit noch in Speicher ist. Vergleichen Sie Fälle aus demselben ursprünglichen Zustand und überprüfen Sie die ersten aktiven Stunden im Register.

Das Programm verwendet AC-Produktion und gilt gleichmäßige Runde-Trip-Effizienz einmal, auch mit DC-Koppelung. Es gibt keinen Kredit für die Wiederherstellung von Wechselrichter-Clipping. Das Ergebnis stellt keine Zollarbitrage, Übernachtungsnetz-Laden oder Backup-Autonomie dar. Wenn Speicher wenig beiträgt, suchen Sie zuerst für Überstunden und dann für die anschließende Netznachfrage. Eine Schule, die für Wochen geschlossen ist, kann den zweiten Zustand fehlen.

<a id="il-primo-anno"></a>
## Das erste Jahr

Öffnen **Rechnung** und vergleichen Sie die Spalten mit und ohne das System Monat für Monat. Die Berechnung deckt den variablen Komponenten an den eingegebenen Preisen ab. Vermeiden 100 kWh bei €0.25/kWh spart €25. Der Verkauf von 40 kWh bei €0.10/kWh im gleichen Zeitraum gewinnt einen separaten €4. Entfernen Sie es nicht wieder aus der Spalte mit dem System. Die monatlichen Unterschiede zu vergleichen und zu **Einsparung, erstes Jahr**Erlaubt das Runden.

<a id="simulare-una-comunità-energetica"></a>
### Modellieren einer Energiewendung

Unter dem italienischen Profil halten Sie eine Baseline-Variante und ermöglichen **Die Anlage ist in einer Energiegemeinschaft (CER)** in der anderen. Geben Sie den gemeinsamen Prozentsatz, den erwarteten Zonepreis in €/MWh, TRASE in €/kWh und den Kapitalunterstützungsprozent ein. Schauen Sie sich die von der Adresse abgeführte Zone an oder wählen Sie ausdrücklich Nord, Zentrum oder Süd und Inseln aus. In **Rechenweg**, überprüfen Sie die Zone, Tarife und Anreize separat von den Verkaufsleistungen.

Mit 1,000 kWh exportiert, eine 60% Anteile gibt 600 kWh von modeliertem geteilten Energie. Die Prozentsatz-Schätzung gilt für die jährlichen Exporte ohne die Rekonstruktion der Stundenimport der anderen Mitglieder. Ein Export- oder Lagergrenz kann diese Basis reduzieren. Das Modell gilt den Premium-Tarif und die TRASE-Komponente für die gemeinsame Energie für die ersten zwanzig Jahre der Analyse. Die Subvention beeinflusst die Tarifansprüfung und wird nicht automatisch von der Investition abgezogen. Dokumentenfähigkeit und die Grundlage für die Annahmen separat.

<a id="valore-attuale-netto"></a>
## Kapitalwert

Unter **Finanzparameter** Bestimmung des Termines, der Rabattrate, der Energiepreiswachstum, der Kostenwachstum und der Modulvernichtung. Das italienische Profil beginnt bei 25 Jahren, mit einem Rabatt von 4% und einem jährlichen Wachstum von 2% für beide Serien. Ein Minus für die Abbau erfordert den Datenblattwert. Bei Abwesenheit verwendet die Berechnung 0.4% pro Jahr. Die Abnahme reduziert die Produktion von zwei Jahren. Halten Sie es von der ursprünglichen Lichtinduktionsdegradation abgesehen.

In der Netto-Tätigkeitswert (NPV) wird die ursprüngliche Ausgaben in vollem Wert berechnet. Bei 4 % ist ein nettes Einkommen von 104 € pro Jahr ab heute 100 € wert. Das Programm summt abgeschnittene Flüsse und deduziert den ursprünglichen Ausgang. Ein positives NPV zeigt einen Übergang unter den angegebenen Annahmen an. Um die Abhängigkeit von Preiswachstum zu testen, verdoppeln Sie das Design und setzen Sie Preiswachstum auf Null, was alles andere unverändert lässt. Überprüfen Sie den Unterschied in NPV neben Energie in kWh, die in diesem Test unverändert bleiben sollte.

<a id="il-rendimento"></a>
## Rendite

Unter **Investition und Betriebskosten** Wählen Sie zwischen der Turnkey-Kosten pro kWp und einer Gesamtquota. Ein positives Gesamt nimmt Vorrang und wird angenommen, dass die Batterie enthalten wird. Ohne insgesamt, nehmen Sie zum Beispiel 10 kWp bei € 1,300/kWp plus 5 benutzerfähige kWh bei € 650/kWh. Die **Investition** Die Tile sollte 16,250 Euro zeigen. Mit einer all-inclusive Quote von €15,000 sollte es €15,000 zeigen. Wenn Sie Speicher entfernen, aktualisieren Sie auch die Gesamtquoten.

Im italienischen Profil beginnen die Betriebskosten bei 20 €/kWp pro Jahr. Wechselrichter-Speicher-Default bis zum Jahr 12 bei 150 €/kW AC-Power. Setzen Sie das Jahr und die Kosten aus der Zitate, oder verwenden Sie das Jahr Null, um das Event zu ausschließen. Mit 8 kW AC suchen Sie im ausgewählten Jahr nach einer 1,200 Ersatz. Die optionale **Steuerabzug über 10 Jahre** die angegebenen Anteil der Investition in zehn gleiche Anlagen unterteilt. Geben Sie es nur als dokumentierte Annahme ein.

In **Jahr für Jahr** Suche nach einem DIP in der Netto-Geldfluss, wenn der Wechselrichter ersetzt wird und für den Effekt der Abzug endet. In **Zahlungsstrom**Sieh, wo der kumulative Cashflow die Investition zurückhält. Unterscheidung von einfachen Zahlungsvorgängen von abgeschnittenen Zahlungsvorgängen in den Details. Wenn die Erholung außerhalb der Studienperiode fällt, melden Sie sie als solcher. Die Analyse verändert die wirtschaftliche Annahme.

Die **Interner Zinsfuß** Es ist die Rate, die NPV null macht. Wenn das Programm es nicht feststellen kann, überprüfen Sie die Zeichen der Cashflows und verwenden Sie NPV zu dem angegebenen Rate. **Stromgestehungskosten** die gegenwärtige Wert der Investition, der Betrieb und der Ersatz durch abgeschnittene Produktion teilen. Es umfasst alle Generationen, einschließlich Energie, die keine Einkaufsverkehr verlässt. Mit begrenzten Exporten, überprüfen Sie die Abschnitts- und tatsächliche Einsparungen auch.

<a id="prezzi"></a>
## Preise

Unter **Energie gekauft** die vermeidbare Variabelkosten für F1, F2 und F3 einschließlich der geltenden Steuern enthalten. Erlauben Sie festen Gebühren, die auch ohne Einfuhr bleiben. Für einen Flachtaufwand treten die gleichen Werte dreimal ein. Unter **Eingespeiste Energie** Sie geben den Verkaufswert pro kWh ein. Ein Preis von €100/MWh ist €0.10/kWh. Wenn die Verkäufe unerwartet NPV dominieren, prüfen Sie diese Konvertierung zuerst.

Die ursprünglichen italienischen Preise von €0.25/kWh für Einkauf und €0.10/kWh für Verkauf sind indikativ. Überprüfung der verbleibenden Defekte in **Rechenweg** und **Prüfungen**. Für ein Workshop mit einer Abendwechsel, ändern Sie nur F2 und überprüfen Sie, dass die Änderung der Sparungen die tatsächlich in diesem Band bereitgestellte kWh widerspiegeln. Eine Batterie-Ausladung am Abend vermietet die Einkaufsleistungen zu dem Preis der Ausladungsstunde.

<a id="dalle-curve-di-taglia-alle-varianti"></a>
## Von Größenkurven bis zu Varianten

Öffnen **Größe**. Vergleichen Sie Selbstverbrauch und Selbstzuwesen, wie sich kWp ändert, lesen Sie dann NPV in der gleichen horizontalen Position. Die Referenz zeigt das aktuelle Design. Die Schweißskala erzeugt, bewertete Kräfte und jede Gesamtquote verhältnismäßig. Es bewahrt die Ladung und Speicherkonfiguration. Ein zweites Nordseite-Gebäude mit einem hohen Parapet wird ein anderes Profil haben. Bevor Sie das Chart maximum annehmen, legen Sie diesen Dach in einer Variante aus und recomptute die Schatten.

Unter **Speicher** Vergleich der Selbstzufuhr und NPV gegen Kapazität stattdessen. Diese Kurven erforschen generische Batterien mit Leistung in kW gleich halb ihrer Kapazität in kWh, 90% Runde-Trip-Effizienz und den angegebenen Einheitskosten. Für eine Gesamtzuführung ersetzt die Vergleichsweise die ursprüngliche Batterie, wobei die Kosten bei demselben Einheitspreis geschätzt werden. Wenn die Deckungskleidung und NPV zwischen 5 und 10 kWh fallen, überprüfen Sie das kleinere kommerzielle Modell und seine tatsächliche Leistung.

<a id="confrontare-due-progetti-realizzabili"></a>
### Vergleich von zwei konstruierbaren Designs

Wählen **Varianten > Neue Variante aus diesem ...** Die Ctrl+Shift+N). Geben Sie die Optionen klare Namen wie „East Bays Without Storage“ und „East Bays with Storage“. Sie können die aktive Variante aus dem Menü neu benennen. Wählen Sie die, die auf der Bar zu bearbeiten. Standort, Gebäude, Hindernisse und Verbrauch sind geteilt. Unterfelder, Ausrüstung, Verbindungen, Verluste und Wirtschaft unterscheiden die Optionen. Verwenden Sie separate Reviews, um verschiedene Gebäudegeometrien oder Schaltmuster zu vergleichen.

Rennen **Varianten > Vergleiche die Varianten ...** Die Ctrl+Shift+C). Warten Sie auf jede Spalte, um die Computing zu beenden. Wenn ein Fehler Werte ersetzt, kehren Sie zurück zu dieser Variante und korrigieren Sie die Ursache. Vergleichen Sie Kapazität, Rendite und Schatten zuerst, dann Abdeckung, Investition, NPV und Rückzahlung. Der hervorgehende beste Wert jeder Reihe kann einem anderen Design gehören. Kopieren Sie die Tabelle und registrieren Sie das Wetter, das Ladeprofil und die Zitatdaten. Um eine Variante zu löschen, wechseln Sie zu einer anderen zuerst und prüfen Sie, ob der Name entfernt wird.
