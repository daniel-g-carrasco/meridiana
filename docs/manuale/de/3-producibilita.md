<a id="3-producibilità"></a>
# 3. Ertrag

Eine unberührte Dachplatte, ein flaches Dach mit geschnittenen Zeilen und eine Knoffel neben einem Gebäude können dieselbe bewertete Kraft haben. Sie unterscheiden sich in der Zeit, in der sie Sonnenlicht erhalten, wie heiß ihre Zellen laufen und wie Schatten über Stränge bewegen. Um eine Unterschiede in der Produktion zu erklären, halten Sie eine Baseline-Variante und ändern Sie eine Bedingung zur Zeit.

Öffnen **Ertrag** mit Ctrl+3. In den Eigenschaften, die Überprüfung von Aräys durch Orientierung, Kühlung, Umwandler und Verluste. Überprüfen Sie das Wetter und wählen Sie dann **Berechnen** oder F5 Druck. Folgen Sie den Fortschritt auf der Statusbar. Nach Abschluss, überprüfen Sie die berechneten Anlagenzusammenfassung und **Quelle**. Wenn eine Bearbeitung die Ergebnisse veraltet, beschreibt jede noch sichtbare Figur die vorherige Runde. Wenn ein Fehler auftritt, lesen Sie die Details und lösen Sie die Ursache vor der Aufzeichnung.

<a id="collegamento-dei-moduli"></a>
## Modulverbindung

Beginnen Sie mit der Zahlen unter **Schuss**. Für jede Orientierung vergleichen Sie Module zählen, kWp, tilt und azimuth mit der Layout. Zwei Dachplätze können zwei separate Beiträge geben. Ein East-West-Layout auf einem Dach kann das gleiche tun. Wenn Sie zwei Richtungen erwartet und nur eine sehen, überprüfen Sie die Layout und Orientierung in **Anlage** bevor die Verlustkoeffizienten geändert werden.

Dann vergleichen Sie verbundene Module mit gelagten Modulen. Nur Module in einer String, die mit einem Input eines Wechselrichter verbunden sind, die im Design vorhanden sind, generieren Energie. Mit keinem Modul gibt es keine Anzahl zu berechnen. Mit Modulen, die aufgelegt sind, aber keine verbunden sind, ist die Produktion null. Der PVGIS-Vergleich berücksichtigt auch Verbindungen. Ein Modul außerhalb eines Strings bleibt auf dem Plan, trägt zur installierten DC-Kapazität bei und kann einen Schatten werfen.

Wenn Sie eine Reihe über ein Dachlicht hinzufügen, wählen Sie **Zur Anlage** und die unverbindten Module zu finden. Überprüfen Sie den Wechselrichter und den Eingang, füllen Sie die Stränge ab, wenn die Konfiguration es erlaubt oder die betroffene Verbindung neu drehen. Überprüfung **Prüfungen** Drucken Sie F5. Wenn die Kapazität während der Anzahl der verbundenen Module und der Anstieg von kWh gleich bleibt, haben Sie einen Teil der bestehenden Layout in den Service gebracht. Aufzeichnen Sie alle Module, die absichtlich unverbindet gelassen sind.

<a id="il-meteo-del-sito"></a>
## Wetter der Standort

Hover über **Quelle** über die Ergebnisse. Lesen Sie die Herkunft und die Zeit und, für einen EPW, die Station und die Entfernung. Unterscheidung des für den nächsten Rennen ausgewählten Wetter aus der Quelle, die an die Zahlen auf dem Display angeschlossen ist. Schauen Sie sich auch die letzte in **Bilanz und Wirtschaftlichkeit**In der **Verbrauch** wenn die Nachfrage von der Produktion geschätzt wird, in **Anlage** für die Bedingungen, die aus dem Jahr und in der Karte Legende abgeleitet sind. Identifizieren Sie synthetisches Wetter ausdrücklich.

Ein typisches Jahr kombiniert stündliche Sonnenstrahlung, Temperatur und Wind und kann Monate aus verschiedenen Jahren zusammenbringen. Verwenden Sie es, um Designs auf der gleichen Wetterbasis zu vergleichen. Eine Meter-Lehenserklärung für einen bestimmten letzten Monat würde auch das Wetter und die tatsächlichen Betriebsbedingungen des Monats erfordern. Ein Unterschied gegen ein typisches Jahr allein kann keine Fehler feststellen.

<a id="pvgis"></a>
### PVGIS

Prüfen Sie zunächst die Lage der Karte und die verfügbare Höhe. Mit Erlaubnis erlaubt, hat Meridiana die Daten möglicherweise bereits beantragt. Wählen **Von PVGIS** um sie zu aktualisieren. Der gemeinsame Forschungszentrum der Europäischen Kommission bietet den typischen Jahr und separat das Fernhorizontprofil. Für diese beiden Datenstücke versucht das Programm Version 5.3 und, falls erforderlich, 6 Beta.

Wenn das Jahr ankommt, aber der Horizont nicht, kann das Wetter noch benutzt werden. In einem Tal, speziell die Horizonquelle zu überprüfen, bevor Sie früh morgendliche Produktion bewerten. Ein Tick ermöglicht die Nutzung des verfügbaren Profils. Sie kann die Risse nicht selbst rekonstruieren. Öffnen **Details** auf der Status-Bar, um Wartung, Verbindungsprobleme und fehlende Daten zu unterscheiden. Verwenden **Erneut versuchen** wenn der Service wieder zur Verfügung steht.

Ein gültiges Jahr für die Standort bleibt verfügbar, wenn eine Aktualisierung nicht funktioniert. Erworbene Daten bleiben im Cache und werden eingeschlossen, wenn Sie das Projekt speichern, wodurch Offline-Recalculation auf einem anderen Computer erlaubt wird. Wenn Sie die Standort bewegen, überprüfen Sie, dass neue Daten erworben wurden. Das Programm nimmt keine Wiederverwendung des Wetteres von der alten Lage für den neuen Punkt. Unter **Datei > Einstellungen > Privatsphäre** Sie können den Netzwerkzugang für Wetter ausgeschaltet haben.

<a id="scegliere-una-stazione-e-importare-un-epw"></a>
### Wählen Sie eine Station und importieren Sie eine EPW

Für einen industriellen Dach auf der Küste vergleichen Sie die Station und den Standort Windentzündung, Höhe und Entfernung vom Meer. Eine nahe gelegene Station über eine Ride kann weniger repräsentativ sein als eine weit entfernte Station auf der gleichen Küste. Halten Sie die Gründe und eine Überprüfung mit dem vorherigen Wetter. Das Wetter gehört zum geteilten Site, so dass eine neue Variante allein die beiden Datensätze nicht trennen kann.

Wählen **Aus EPW…** Wählen Sie die lokalen Datei aus. Importieren unterstützt und funktioniert ohne Netzwerkverlaubnis. Es erfordert einen vollständigen Zeitraum von Januar bis Dezember mit 8,760 Datenräumen in Kalenderordnung. Wenn Sie abgelehnt werden, überprüfen Sie den Titel, die Frequenz, die vermissten Werte und zusätzliche Tage. Erhalten Sie eine konsistente Datei ohne Fülle mit Nullen zu füllen. Überprüfen Sie die Station, Entfernung und Zeit nach F5 und wieder im Bericht. Wenn die Quelljahre fehlen, bewahren Sie diese Qualifikation in der erreichbaren.

Der Horizont bleibt von der EPW getrennt. In fractionalen Zeitzonen kann ein Produktionsintervall zwei Verbrauchstunden überschreiten. Wenn 2 kWh gleichmäßig an jeder Portion abstreckt, wird der Gleichgewicht 1 kWh pro Stunde verteiligt, wobei die konstante mittlere Leistung innerhalb des Intervalls angenommen wird. Vergleichen Sie die Intervallen auf der gleichen Zeitbasis, wenn Sie das Register überprüfen.

<a id="gestire-la-riserva-onebuilding"></a>
### Die Verwaltung des OneBuilding Fallback

In **Neues Projekt** oder Standort **Eigenschaften**und ermöglicht **OneBuilding** Eine Fallback EPW zu erlauben. Die Option beginnt ab. Ein vertrauliches Projekt erfordert auch die Genehmigung für PVGIS. Die Deaktivierung des Online-Wetter in den Datenschutz-Einstellungen hält beide Dienstleistungen ab.

Wenn PVGIS das Jahr nicht bereitstellen kann und der Standort keine benutzerdefinierten Daten fehlt, sucht das Programm innerhalb von 30 km den lokalen europäischen Katalog für die nächste Station. Dieser Strahl ist ein Programm für die Stationenwahl. Die Suche verwendet genaue Koordinaten auf dem Computer. Die Archivverfrage von climate.onebuilding.org zeigt die Station. Wenn keine geeigneten Bahnhof verfügbar ist, verwenden Sie eine überprüfte lokale EPW.

Mit Fallback-Wetter in Betrieb und Erlaubnisse aktiviert, überprüft das Programm PVGIS erneut bei der Wiederöffnung und alle 30 Minuten. **EPW behalten** Die Zahlen bewahren. **PVGIS verwenden** Das Jahr ändert sich und die Rekonstruktion beginnt. **Rückgängig** Wiederherstellen der vorherigen Daten. Überprüfen Sie die Wahl mit **Von PVGIS**. Ein manuell importierter EPW führt nicht zu regelmäßigen Überprüfungen.

<a id="interpretare-il-secondo-parere"></a>
### Auslegung der zweiten Meinung

Wenn verfügbar, **PVGIS, zweite Meinung** zeigt das PVcalc-Resultat neben der Simulation an. Lesen Sie die auf der Tile, der crystSi2025-Technologie und das Durchschnitt 2005-2023 aus der SARAH3-Datenbank angegebenen Zeit. Die Vergleichsweise verwendet ihr eigenes Modell und aggregiert Verluste. Die Mehrjahresminder kann sich von dem typischen Jahr auch mit identischer Geometrie unterscheiden. Eine fehlende Vergleichsreaktion nulliert die lokale Simulation nicht.

Wenn Meridiana 10,500 kWh gegen 10,000 kWh gibt, ist der Unterschied gegenüber PVGIS +5%. Verwenden **Monate** um es zu lokalisieren. Eine Winterunterschiedung für einen Lager hinter einem hohen Gebäude bedeutet, dass Sie Schatten in niedrigen Sonnenangeln überprüfen. Eine einheitliche Differenz fordert die Prüfung der verbundenen Kapazität und Verlust-Annahmen zuerst. Test diese Leitungen durch Änderung eines Eingangs zu einer Zeit in der Vergleichskopie.

<a id="ombre-e-mappa-di-irraggiamento"></a>
## Schatten und die Sonnenkarte

Verwenden Sie den 3D-View, um das Objekt zu identifizieren, das die Schatten werfen, die Karte, um seinen Effekt auf dem betreffenden Plan zu lokalisieren und die jährliche Berechnung, um die elektrische Konsequenz zu quantieren. Auf einer Dachterrasse mit einem Treppenverbindung, prüfen Sie zunächst, ob der Volumen tatsächlich über dem Dach-Level entworfen ist. Eine Ausschluss ohne Höhe kann Module klar halten, ohne den Volumen zu repräsentieren, der Sonnenlicht interziert.

<a id="seguire-una-giornata-e-leggere-i-piani"></a>
### Ein Tag nach und lesen die Flugzeuge

Auf der 3D-Solbar öffnen Sie den Kalender ab dem Datum, wählen Sie den Tag und bewegen Sie den Zeitschlag zum Beginn der Schaltung. Lesen Sie die Uhrzeit der Standort. Start playback, stoppen, wenn die Schatten die erste Reihe erreicht und vergleichen morgens und nachmittags. Im Winter und Sommer aus demselben Standpunkt wiederholen. Wenn die Sonne unter dem Horizont liegt, ändert sich die Zeit. Bevor Sie eine Schatten auf einer unerwarteten Seite korrigieren, überprüfen Sie Nord, Standort und die Orientierung des importierten Modells.

Auf dem Plan oder in 3D, rufen Sie **Ansicht > Sonnenkarte** Mit I. Warten Sie auf die Vorabsicht und dann das detaillierte Ergebnis. Wenn die Legende sagt **zu aktualisieren**, lassen Sie die Verarbeitung beenden oder überprüfen Sie das Wetter vor dem Lesen von Werte. Unter **Farbe**, wählen **Dächer** die verfügbaren Oberflächen vor der Einrichtung zu untersuchen oder **Module** die tatsächliche Layout zu bewerten. Wenn keine Module noch eingestellt sind, wechseln Sie zurück zu den Dachen.

In **Automatisch** Modus, wo Module vom Dach abhängen, die jährliche Strahlungskarte gibt den Modulplan Priorität. Um eine Flush-Layout mit einer ballastierten zu vergleichen, lesen Sie das Flugzeug, die Einheit und die Quelle in der Legende und hover über die gleichen Orte. Ähnliche Farben auf verschiedenen Skalien können unterschiedliche Werte darstellen.

Auf einem IFC-Modell mit einer unregelmäßigen Plage können einige Module auf einem Hilfs-Support-Plan sitzen. In Abschnitt überprüfen Sie die Zentralhöhe und die Haltung im Verhältnis zum importierten Dach. Wenn die Modulkarte eine Schattenband zeigt, die Sie nicht auf dem Dach identifizieren können, prüfen Sie, welches Flugzeug die Schatten überquert und an welcher Höhe. Korrekt die Referenzgeometrie in einer Revision und vergleichen Sie die gleichen Module mit Wetter und unveränderten Verbindungen.

<a id="scegliere-la-grandezza-da-confrontare"></a>
### Wählen Sie, was zu vergleichen

Unter **Anzeigen**, wählen **Verlust %** die Auswirkungen von Hindernissen im Bezug auf das gleiche Punkt ohne deren Auswirkung isolieren. Wenn ein Standort 1,000 kWh/m² erhält und 900 erhält, ist der Verlust 10%. Geben Sie diese 10% nicht auf die Ausgabe der gesamten String an. Schalter zu **kWh/m²** Jährliche Sonnenenergie auf jedem Flugzeug zu vergleichen. Ein leicht geschwarzer Platz kann noch weniger Energie erhalten als ein besser orientiertes.

mit **Sonnenstunden**, wählen Sie den 21. Dezember, den 21. Juni oder die equinox Referenz für den 20. März. Vergleichen Sie den Rand neben dem Paraphet mit dem Zentrum des Pistes. Die Dauer des Sonnenzugangs beschreibt die geometrische Obstruktion am gewählten Tag. Zwei Stunden niedriger Sonne liefern nicht die gleiche Energie wie zwei Stunden in der Nähe des Mittags. Zurück zur jährlichen Strahlung und neu die Variante zu zählen, bevor Sie eine endgültige Wahl treffen.

<a id="separare-orizzonte-ostacoli-e-file"></a>
### Separation Horizon, Hindernis und Rennschatten

In **Verluste** Aufzeichnen Sie die Einstellungen für **Verschattung durch den fernen Horizont** und **Verschattung durch die Hindernisse der Szene**. In einer Diagnosevariante wechseln Sie nur die letzte aus, rechnen und registrieren Sie den kWh Unterschied. Wiederherstellen Sie es, bevor Sie den Horizont testen. Der erste Test umfasst Objekte wie Parapets, Dachstrukturen und nahe gelegenen Gebäuden, der zweite das abgelegenen Bodenprofil. Die Wellen können sich immer noch gegenseitig schatten, wenn die Haltbarrieren eingeschränkt sind.

Für die geschnittenen Boden-Monte-Rennen vergleichen Sie zwei Plätze mit dem gleichen Schnitts- und Modulmodell. Überprüfen Sie, ob eine breite Spazierung eine ganze Reihe kostet. Auf einem Ost-West-Grand prüfen beide Orientierungen in gegenseitigen Zeiten des Tages. Für eine Kanopie, die diagonalerweise durch einen Turmschatten übertroffen wird, vergleichen Sie zwei String-Layouts mit den gleichen Modulen. Das schattige Gebiet kann identisch bleiben, während sich die elektrische Verluste ändern. Überprüfen Sie immer, ob die überarbeiteten Verbindungen möglich sind.

<a id="i-risultati"></a>
## Die Ergebnisse

Lesen Sie die vier Hauptfiguren zusammen. Wenn Sie zwei Layouts auf dem gleichen Gebäude vergleichen, können Sie auch die verbundenen Module, Wetterdaten, Verluste und AC-Strom aufzeichnen. Dies trennt einen höheren Rendite pro kWp vom Effekt der Installation mehr Module.

<a id="energia-allanno"></a>
### Energie im Jahr

Die Tile zeigt typisch jährliche AC-Energie in kWh am Meter nach simulierten Verluste. Das ist der Ausgangspunkt für die Balance. Die Verkäufe hängen immer noch von Nachfrage, Lagerung und Exportgrenzwerte ab. In **Monate**, überprüfen Sie, ob die monatlichen Energien bis zum Gesamt innerhalb der Runde hinzufügen. **Typischer Tag** Stattdessen zeigt die durchschnittliche Leistung pro Stunde und Monat. Eine höhere Morgenkurve kann die Vorliebe eines Bakers für den östlich gegenüber gelegenen Platz erklären.

<a id="producibilità-specifica"></a>
### Spezifischer Ertrag

Teilen Sie die jährliche Energie durch den geschätzten kWp. Mit 12,000 kWh und 10 kWp erhalten Sie 1,200 kWh/kWp. Eine 9 kWp Variante, die 11,250 kWh produziert, erreicht 1,250 kWh/kWp, aber liefert 750 kWh weniger pro Jahr. Wenn Sie die Spaziergänge vergrößern, vergleichen Sie die Gesamtenergie und den Selbstverbrauch, bevor Sie die zweite Option wählen.

<a id="indice-di-prestazione"></a>
### Performance Ratio

PR vergleicht spezifische Ertrag mit incidentalen Sonnenenergien auf den Modulflugzeugen, gewichtig durch die Reihenkapazität. Mit 1,200 kWh/kWp und 1,500 kWh/m² auf dem Flugzeug bei einer Beziehung von 1 kW/m² ist der Verhältnis 0.80 oder 80%. Für mehrere Orientierungen verwenden Sie die gewogenen Figur in **Rechenweg**. Horizontale Stationsdaten oder ein einzelnes Dachwert würden verschiedene Denominatoren geben.

<a id="potenza"></a>
### Leistung

Lesen Sie die Module kWp unter Standardtestbedingungen (STC), den Wechselrichter AC kW und den DC/AC-Ratio. Mit 10 kWp auf 8 kW AC ist das Verhältnis 1.25. Um die Clipping zu kwantitieren, suchen Sie nach Überlastverlust und individuellen Wechselrichter-Daten. Ein rundes monatliches Durchschnitt für eine bestimmte Stunde kann die wenigen Stunden verbergen, wenn ein Wechselrichter sich verzätzt, während der andere unter der Kapazität läuft.

<a id="leggere-e-conservare-un-grafico"></a>
### Lesen und speichern Sie einen Chart

Über eine Bar, Punkt oder Zelle zu lesen, um ihre Kategorie, Serie und Wert zu lesen. Mit mehreren Serien klicken Sie auf eine Legende-Eintrag, um sie zu verbergen und klicken Sie erneut, um sie wiederherzustellen. In der geteilten Tab-Header wechseln Sie von **Diagramm** zu **Tabelle** Werte Seite für Seite lesen und ausgewählte Zeilen kopieren. Überprüfen Sie, ob Kolumne Energie, Durchschnittswerte oder Prozentsätze darstellen, bevor Sie sie hinzufügen.

Auf langen Kurven wie **Dauerlinie** in Verbrauch, verwenden Sie das Rad über den Punkt des Interesses oder ziehen Sie mit dem linken Button zum Zoom in eine Range. Drücken Sie mit dem mittleren Button auf Pan und doppelt klicken oder wählen Sie **Alle anzeigen** Um die Range wieder zu setzen. Auf Zeichnungen ohne Zoom dreht sich die Winde die Seite.

Um mit der Tastatur zu kopieren, klicken Sie auf den Punkt und drücken Sie Ctrl+C. Das Menü oder Shift+F10 öffnet das Menü. Rechteck ein Punkt und wählen Sie **Werte kopieren** für einen Spot Check, **SVG speichern…** für ein Vektor-Druck oder **PNG speichern…** Für ein Bild. Schauen Sie sich zum ersten Mal auf Zoom und sichtbare Serien an. Öffnen Sie das Bild erneut und prüfen Sie den Titel, die Einheiten und das Bereich vor dem Einlegen in einen externen Bericht. Für die vollständigen Stundendaten verwenden Sie die [Registrierung](6-relazione.md#esportare-le-serie-orarie).

<a id="perdite"></a>
## Verluste

Verwenden Sie die **Verluste** Diagramm, um die Schritte von Sonnenlicht bis zum Meter zu folgen. Jede Veränderung bezieht sich auf sein eigenes Schritt. Zum Beispiel verlieren Sie 10% von 100 und dann 10% der übrigen 90 Blätter 81. Wenn die beiden Prozentsätze falsch hinzugefügt werden, würde es 80 geben. Um eine Unterschied zwischen Varianten zu erklären, finden Sie den ersten Schritt, wo Werte sich unterscheiden.

<a id="trasposizione-riflessione-e-temperatura"></a>
### Transposition, Reflexion und Temperatur

**Transpositionsmodell** Perez 1990 als Ausgangspunkt, Hay und Davies und das isotropische Modell. Vergleichen Sie sie mit identischem Wetter, wenn diffuse Strahlung wichtig ist, wenn Sie zwischen einer Schleimfasade und einem Dach wählen. **Bodenreflexion (Albedo)** Beginnt mit 0.20 und ist eine Fraktion. Eine höhere Wertänderung spiegelt Strahlung. Es berechnet nicht die Rückseite-Generation für einen Bifa-Modul.

Für Glasreflex überprüfen, ob der Modul ein Infektionswinkelmodifierer (IAM) Profil hat, zum Beispiel aus einer PAN-Datei. Andernfalls beginnt das ASHRAE-Modell mit b0 von 0.05. Bevor Sie eine morgendliche Diskrepanz an die Bodenung zuweisen, überprüfen Sie das Verhalten bei grazing incidence.

Unter **Schuss**, Set Back-Kühlung für jedes Unterfeld, um den Baudetails zu entsprechen. Das Thermalmodell bietet freie Luftkreislauf (Uc 29), einen ventilierten Dukt hinter Dach-Parallel-Module (Uc 20) oder einen integrierten isolierten Rücken (Uc 15). Für eine offene Kanopie und ein integriertes Dach vergleichen Sie die Zelltemperaturen während der hohen Strahlungsstunden. Ein isolierter Rücken verschleiert weniger Hitze. Überprüfen Sie den Temperaturverlust und aktualisierte Bedingungen in der Anlage.

<a id="distinguere-le-perdite-elettriche"></a>
### Unterscheidung von elektrischen Verluste

Folgen Sie der Folge von Licht, die die Zellen zur DC-Power erreichen. Das Programm trennt den Effekt des Strahlungsniveaus von dem der Temperatur. Ein Modul kann die gleiche jährliche Strahlung wie ein anderes erhalten, aber mehr Zeit in niedriger Licht verbringen. Bevor Sie den Unterschied zum Modultyp zuweisen, überprüfen Sie das Verhalten, das in den Schritten beschrieben ist, und alle Angaben für die verfügbare Datenspeicher.

Für ein steigendes Gebäude identifizieren Sie eine String, die durch den Schatten des oberen Lagerhauses übertragen wird. Die verlorene Licht und die elektrische Folge für Module in Serien sind separate Beiträge. Standardmäßig gilt die Berechnung für den vollständigen elektrischen Effekt der Schatten. Bei der Bewertung von Optimisatoren überprüfen Sie, welche Module jedes Gerät teilen und vergleichen Sie die Nettoenergie nach der Konvertierung. Geräteverluste oder anschließende Klippen können einen Teil eines Upstream-Gewinns absorbieren.

<a id="impostare-le-perdite-di-esercizio"></a>
### Betriebsverluste zu steuern

In **Verluste** Beginnen Sie mit den im Projekt angegebenen Werte. Eine neue Konfiguration beginnt mit 2% Bodenverlust, Zero-Modulqualitätverlust und 1% Missmatch. Eine negative Qualität verliert ein Gewinn. Dokumentation für jede Veränderung. Für einen Staubschutz vergleichen Sie zwei jährliche Bodenvermutungen, ohne eine Lesung nach Monaten Dürre als zuverlässiges jährliches Durchschnitt zu behandeln.

Behalten **LID laut Datenblatt des Moduls** die angegebenen ersten Jahresverlust oder den 1% Fallback, wenn sie fehlt, verwenden. Um eine Prozentsatz zu bestimmen, schließen Sie die Box aus, geben Sie die Figur ein und prüfen Sie ihre Herkunft in den Berechnungsstappen. Vermeiden Sie, es wieder in der jährlichen Abbau zu zählen, die für den Gleichgewicht verwendet wird.

1.5% DC bei STC und 1% AC bei geschätzter AC Strom. Das sind die Referenzbedingungen. Die jährlichen Verluste hängen von der Stundenladung ab. Für eine Kanopie weit vom Substanz entfernt, geben Sie die Schätzungen aus den Kabelrechnungen unter den entsprechenden Bedingungen ein. Die Unverträglichkeit beginnt bei Null und stellt eine Gesamtreduktion dar. Für einen geplanten Mitternachtschließung bewerten Sie die spezifischen Stunden separat.

<a id="come-è-calcolato"></a>
## Rechenweg

Öffnen Sie die Tab dieses Namens oder folgen Sie dem Link aus dem Help Panel zum entsprechenden Schritt. Lesen Sie die Formel, Erklärung, Zahlen und Einheiten, Herkunft jedes Eingangs, Ergebnis und Referenz. Unterscheidung von Designer-Wähigkeiten von Standard-, Datensätze, Wetterquellen und Modellmengen. Mit mehreren Strecken, überprüfen Sie, welche Orientierung jedes Schritt bezieht sich auf, bevor sie mit dem Gesamt vergleicht.

Wenn ein Schritt ein numerisches Beispiel enthält, identifizieren Sie die Uhr oder sortieren Sie die betreffende Uhr und vergleichen Sie die ersetzten Werte mit den Mengen unter der Formel. Recht klicken Sie auf die Ausdruck und wählen Sie **Formel kopieren (LaTeX)** Um seine Quelle zu erhalten. Inkludieren Sie Werte, Einheiten und Quellen, wenn Sie sie in einer Berechnungsnotation zitieren.

Endet mit **Was das Modell nicht enthält**. Wenn das Design auf Schnee, Spektralanspruch, Bifacial-Gewinn oder Transformationsverluste abhängt, identifizieren Sie, was die Berechnung tatsächlich umfasst und halten Sie die zusätzlichen Berechnungen getrennt. Für einen Multi-Input-Wechselrichter prüfen Sie die verfügbaren Daten für jeden Eingang vor der Erweiterung eines Gesamtergebnisses auf einzelne MPPTs. Stell jede Umschließung fest, die die Wahl in der Lieferbar beeinflussen könnte.
