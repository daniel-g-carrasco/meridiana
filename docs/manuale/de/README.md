<a id="manuale-di-meridiana"></a>
# Handbuch zu Meridiana

**Sichten Sie zuerst die Unterlagen.** Ein bemaßter Grundriss und ein Schnitt reichen für den Einstieg in die Modellierung. Liegen zunächst nur eine Stromrechnung und die gewünschte Leistung vor, können Sie den Verbrauch abschätzen und die Modulbelegung vorerst offenlassen. Prüfen Sie beim IFC-Import zuerst das Bezugssystem. Klären Sie bei einem übernommenen Projekt vor jeder Änderung, auf welchen Annahmen die bisherigen Ergebnisse beruhen.

Übungen finden Sie in der [Planungswerkstatt](laboratorio.md). Für einzelne Schritte nutzen Sie die [Befehlsübersicht](comandi.md). Bei einem Hinweis in der Zeichnung helfen die [Prüfungen](verifiche.md). Lesen Sie vor dem Anschluss eines externen Assistenten den Abschnitt [MCP-Server](#server-mcp-in-sola-lettura).

<a id="inizio"></a>
## Eine erste Arbeit, von Umfrage bis zur Herausforderung

**Beginnen Sie mit einem Job Record.** Für jede Einführung Notizen Quelle, Datum, Einheit und Vertrauen. Unterscheidung der Schlange Länge von horizontaler Projektion, Höhe über einem Dach von Höhe über dem Boden und Nameplate Kraft von Energie über einen Intervall. Erfordert fehlende Ebenen vom Aufsichtsbeamten. Sollte die Arbeit fortgesetzt werden, dann schreibt die Variante oder die Revision die Annahme enthält.

**Wählen Sie Datei > Neues.** Name des Projekts, lokalisieren Sie die Standort, überprüfen Sie das Regulierungsprofil und entscheiden Sie, welche Dienste Informationen erhalten können. Link der lokalen Arbeit, wenn angemessen. Erste zu retten `.mer` Vor dem Zeichnen. Für ein Eingangshandbuch überprüfen Sie den Namen, den Standort, die Variante und die Wetterquelle. Verwenden Sie Save, um auf einer Kopie zu arbeiten.

**Stellen Sie die Sichtweise fest.** In Modellierung halten Sie den Plan und 3D Seite an Seite. Wählen Sie ein Gebäude im Baum, prüfen Sie seine hervorgehobene Auszeichnung und lesen Sie Eigenschaften. Schließen Sie ein Panel vorübergehend, wenn der Raum fest ist. Isolieren Sie eine Gegend mit der Abschnittbox, um eine Höheunterschiede zu lesen. Wenn ein Element verschwindet, setze die Box neu und passt das Zeichnen vor der Wiederherstellung an.

**Bewegung zwischen Phasen.** Verwenden Sie die Tabs oder das Rad über sie. Im Werk vergleichen Sie gelegene Module, verbundene Module und Einträge. In Produktion überprüfen Sie das Wetterjahr und die Ursachen der Verluste. In der Verbrauchsverarbeitung überprüfen Sie die Ladekilde. In Balance und Wirtschaft vergleichen Sie Austausch, Lagerung und Finanzannahmen. In Report überprüfen Sie die Warnungen und öffnen Sie das ausgeführte PDF. Ein sichtbares Ergebnis kann zu einem vorherigen Rennen gehören. Warten Sie auf die Update bis zum Ende.

<a id="copie"></a>
### Variant, Kopie und Revision

**Eine Variante** Alternativen im gleichen Ort vergleichen. Wählen Sie aus der aktuellen Konfiguration Neue Variante aus dieser, nennen Sie sie nach dem Wechsel und variieren Sie eine Einträge-Familie zu einer Zeit. Layout, Produkte, Kreise und Wirtschaftsweisen können sich unterscheiden. Gebäude, Ausnahmen, Verbrauch und Berichtsinstellungen werden geteilt. Die Veränderung der Hindernis, die zwei Felder schließt, ändert die Grundlage beider Alternativen.

**Eine Revision** Erstmals wird eine neue gemeinsame Basis aufgeführt oder ein Problem abgelehnt. Verwenden Sie Save als neue Revision und prüfen Sie den Titel. Halten Sie zwei Dateien, um verschiedene Ladeprofile zu testen. Erfassung der Eingabedates und der Programmversion im Vergleich. Wenn Sie eine gesperrte Sitzung ohne die erwartete Speicherung wiederherstellen, überprüfen Sie, welche Version Sie öffnen, bevor Sie die Wiederherstellung akzeptieren. Speichern Sie die wiederhergesetzte Kopie separat und vergleichen Sie die neuesten Änderungen.

<a id="disposizione"></a>
### Layout und Keyboard

Das Projektpanel hilft, Objekte zu identifizieren und zu wählen. Eigenschaften ändern das aktive Objekt. Die Schließung des Baumes hält über Phasenänderungen innerhalb des Fensters. Bei der Wiederöffnung kommen Projekt und Eigenschaften auf ihren jeweiligen Seiten oder zusammen rechts in einem engen Fenster zurück. Kolumnenweite und manuelle pro-phase-Checks-Wahls können aus dem lokalen Profil wiederhergestellt werden. Check-filter und aktuelle Reihe gehören zum Fenster. Vertrauen Sie sich nicht auf zwei Fenster, die Ihre Präferenzen in Echtzeit synchronisieren.

Für wiederholbare Arbeiten schreiben Sie den Befehlnamen sowie die Schnittstelle ein. In einem Textfeld kann Undo das Entwurf beeinflussen, das geändert wird. Bestätigen oder verlassen Sie das Feld, bevor Sie die Geometrie verpassen. Wenn ein Kurzgeschnitten inaktiv erscheint, lesen Sie die gespeicherte Kombination und prüfen Sie zuerst Fokus, Phase und Auswahl.

<a id="i-capitoli"></a>
## Die Kapitel

1. [Modellierung](1-modello.md): der Site, Gebäude, Unterfelder, Ausnahmen, Modul-Layout.
2. [Anlage](2-impianto.md)Wechselrichter und Strings.
3. [Ertrag](3-producibilita.md): das Jahr Stunde nach Stunde, Ergebnisse, Verluste.
4. [Verbrauch](4-consumi.md)Woher der Verbrauch kommt und seine Form.
5. [Bilanz und Wirtschaftlichkeit](5-bilancio.md): Selbstverbrauch, Rechnung, Cashflows.
6. [Bericht](6-relazione.md)und Lieferbar ist.
7. [Prüfungen](verifiche.md): Niveaus, Quellen, Fix
8. [Design Workshop](laboratorio.md) mit elf Praktiken.
9. [Befehl Referenz](comandi.md) mit default shortcuts.
10. [Betriebsmanual für Agenten](agente.md) Für Meridio und MCP-Kunden.

<a id="come-chiedere-aiuto"></a>
## Wie man um Hilfe bitten

- **Kontexthilfe zu finden.** Klicken Sie auf die Frage markieren neben einer Properties Gruppe oder ein Ergebnis. Die Hilfsbox erklärt das Element und zeigt die Quelle an, wenn verfügbar. Wenn Meridio aktiviert ist, **Meridio fragen** Eröffnet die Gespräche mit einem Vorschlag von Fragen. Sie können es vor der Sendung bearbeiten.
- Für weitere Details wählen Sie ein Kapitel aus den Inhalten dieses Handbuchs aus. Um eine Berechnung zu folgen, öffnen **Rechenweg** auf der Ergebnisseseite. Die Hilfsbox hat keine direkten Links zu jedem Ziel.
- **F1** Erläutert das Feld mit Tastaturfokus, im gesamten Fenster.
- **Shift+F1** (Was ist das?) verwandelt den Indikator in eine Fragemarke: Der nächste Klick erklärt, was es berührt.
- **Ctrl+?** Öffnen Sie die Keyboard Shortcuts-Liste.

Die drei Befehlsätze sind auch im Help-Menü. Ein F-Schlüssel ist nie der einzige Weg (auf Laptops sind F-Schlüssel oft Medienschlüssel).

**View > Vollbildschirm** (F11) füllt den Bildschirm ohne das Fensterframe und die Taskbar. F11 wiederholt das Fenster, wie es war, maximiert oder in seiner Position. Esc verlässt keinen vollständigen Bildschirm, da die Tools es verwenden. Das Fenster startet nie auf vollem Bildschirm.

<a id="menu-del-testo"></a>
## Text Menü

In einem Feld öffnen Sie das Menü mit dem rechten Maus-Taste, dem Menü-Taste oder Shift+F10.
Eine lange Presse ist verfügbar, wenn die Plattform sie erkennt. Das Menü bietet undo,
Redo, Cut, Copy, Paste, Delete und Select all; unzugängliche Befehlsätze sind ausgeschaltet.
Delete gilt für die Auswahl. Während der Redaktion handeln Schnittstellen auf dem Text;
Das Menü öffnet das Entwurf. Passwörter können nicht kopiert werden.

In dem Lesentext können Sie ein Extrakt auswählen. Kopieren verwendet die Auswahl oder das ganze
Text, wenn keine Auswahl besteht. Mit einer teilweisen Auswahl, Kopieren Sie alle oder Kopieren Sie die Nachricht
Auch verfügbar ist. Die abgeschnittenen Werte werden in vollständiger Form kopiert. In Meridio Bubbles Kopieren
erzeugt lesbares Text; Kopieren als Markdown erscheint nur, wenn die Nachricht eine
Formatiert Quelle und kopiert die gesamte bereits angezeigte Nachricht. Der Text ist festgelegt
wenn das Menü geöffnet wird, auch wenn eine Antwort noch ankommt.

Für Zahlen akzeptieren Paste und Ctrl+V eine Decimalkomma oder Punkt und die Feld-Einheit
und suffix. Einheitskonvertierungen, wie z. B. Zentimeter in Meter, und Ausdrucksformen sind
in quantitativen Feldern verfügbar, die sie bereits unterstützen. Eine ambiguierte Wertschätzung
als 1.500, eine unvereinbarer Einheit, mehrere Linien oder eine Aus-of-Range-Nummer wird abgelehnt
ohne den Feld zu ändern. Eine gültige Pasta kann mit einem Undo entzündet werden.

Tabel kopieren eine Zelle mit ihrer Einheit oder ausgewählte Zeilen als TSV, in der angezeigten Reihenfolge.
Charts kopieren das aktive Punkt mit seiner Serie und Einheiten; Formeln bieten Kopieren Formel
und LaTeX. Checks behalten Ask Meridio; Kopieren einer Reihe enthält seine Details und Quelle,
ohne Duplikate.

<a id="impostazioni"></a>
## Einstellungen

Öffnen **Datei > Einstellungen** mit `Ctrl+,`. Einen Wert zu einer Zeit zu bearbeiten. Die Vorlieben gelten sofort. Verwenden Sie Undo letzte Änderung, um zurückzukehren. Wiederherstellungsdefizite beeinflussen den aktuellen Abschnitt und erfordert Bestätigung. Die lokalen Profilinstellungen können sich auf einem anderen Computer unterscheiden.

<a id="scrivania"></a>
### Aussehen, Navigation und Keyboard

In **Darstellung** Wählen Sie Theme, Accent, Hintergrund, Schrift, Textgröße und Listedichte aus. Erhöhen Sie die Typgröße während der Ansicht einer Tabelle mit langen Einheiten, dann überprüfen Sie die Lesbarkeit. Anpassen Sie die Ikon-Strack, Farbe und zweite Farbe. Auf einem Laptop berücksichtigen Sie die Phase-Toolbar-Position, Menübar und Raum für Hilfe. Reduzieren Sie Bewegungs- oder Phasenübergangszeiten, wie erforderlich. Unterscheidung der Ausstellung von Strängen von elektrischen Anweisungen.

In **Navigation** Versuchen Sie den Mäuse-Stil, die Orbit und das Orbitzentrum auf einem Winkel. Mit dem Pivot, der auf dem Hover angezeigt wird, zoomieren Sie in und überprüfen Sie, dass die Referenz unter dem Indikator bleibt. Die Landkarte verwendet die Kartedienst. In **Tastatur** Finden Sie eine Aktion nach Namen, zählen Sie die Schnittstelle, lösen Sie Konflikte und testen Sie sie nach dem Verlassen des Suchfelds.

<a id="consensi"></a>
### Datenschutz, Genehmigungen und externe Quellen

**Entscheiden Sie vor der Öffnung.** Für lokale Arbeiten prüfen Sie die globale Standort-Searchup, Wetter, Teller und Aktualisierungsschalter in Datenschutz. Verwenden Sie ein reserviertes Projekt. Offenlegung externer Verbindungen und Arbeit mit verifizierten lokalen Eingaben. Reserviert ist eine Anwendung Zugangspolitik. Um exportierte Kopien und geteilte Ordner zu schützen, müssen Sie auch Ziele und Genehmigungen kontrollieren.

**Adresse zu finden.** Such sendet den eingegebenen Text an Nominatim. In einem reservierten Projekt werden koordinate lokalerweise eingeführt. Überprüfen Sie die Vorstellung der Standort vor Beginn. Der Name, der einem Projekt gegeben wird, bestimmt seine Position nicht.

**Die Karte .** Die Karte-Service-Anfragen zeigen das Gebiet auf dem Bildschirm. Wenn die Karten weltweit in Behinderung stehen, ist eine Projektunterstützung allein unzureichend. Ein reserviertes Projekt braucht auch seine eigene Erlaubnis. Eine verankerte Flasche kann nach der Rückgabe sichtbar bleiben. Wählen Sie in Maps die ursprüngliche Quelle aus, prüfen Sie die Quellen der Karte und passen Sie die Karte-Vel für den Kontrast der Zeile an. Vermeiden Sie die Teilen von angepassten URLs, die Credentials enthalten.

**Wetter ist.** Der PVGIS erhält Koordinaten. Um nur diesen Service auf einem reservierten Projekt zu ermöglichen, halten Sie die Karten off und ermöglichen sowohl den Wetterzugang als auch die Projektgaben. OneBuilding Fallback hat auch seine eigene Erlaubnis. Die Station-Sektion erfolgt lokal und der Anbieter sieht die Archivantragung. Überprüfen Sie die Herkunft auf dem Ergebnis. Mit einem bestehenden EPW vergleichen Sie die Zeit und die Entfernung, bevor Sie sie ersetzen.

**Die Assistenten .** Unterschied zwischen dem lokalen Modell, Cloud-Profil und MCP-Client. Die Karte-Erlaubnis ermöglicht keiner von ihnen. Überprüfen Sie Lesungen, Anhänge und Empfänger auch wenn ein Client auf demselben PC läuft. Ein Kunde kann Inhalte an einen Fernlieferanten übertragen. Die Rücknahme des Einverständnisses beschränkt die zukünftige Kommunikation ohne Rückzug der bereits gesandten Daten.

<a id="operativo"></a>
### Gespräch, Bericht und Leistung

In **Assistent** Entscheiden, ob Sie Meridio auf Start-up vorbereiten und den Gespräch mit den Panels anklicken. Für eine fließende Bublade, die Breite und Höhe angepasst, bevor Sie zwei Aussichten überprüfen. Überprüfen Sie das lokale Modell und den Server-Typ, Cloud-Profile und Zustimmungen. Wenn sprachliche Antworten aktiviert sind, wählen Sie den Stimmmotor, Sprachsprecher, Platz und Geschwindigkeit aus. Für lokalen Kokoro überprüfen Sie das Modell und den Python-Interpreter. Test mit einer Satzung ohne Projektdaten.

In **Bericht** Setze das Designerprofil für Projekte ohne eigene Auswahl zu verwenden. Überprüfen Sie die Leitung im offenen Projekt. Designer-Details, Regulierungsprofil und Kapitelwahl sind drei separate Einstellungen.

In **Leistung des Programms** Beginnen Sie mit automatischer Speichermanagement. Für einen großen Campus versuchen Sie Speicher-Sparen und 3D-Einheitqualität separat zu überprüfen. Für die Hintergründjahrrechnungen festlegen Sie die Idle-Type vor Beginn und die Anzahl der Prozesse. Auf einem Laptop überprüfen Sie auch die Wartung auf der Batterie. Um den Effekt zu messen, wiederholen Sie die gleiche Aktion ohne Geometrie oder Wetter zwischen Versuchen zu ändern.

<a id="clienti-e-commesse"></a>
## Kunden und Aufträge

**Datei > Kunden und Jobs** Zeigt drei Spalten an: Kunden, Jobs und Details mit verbundenen Projekten und Ordner. **Neuer Kunde** und **Neuer Auftrag** Sie werden ohne separate Fenster hinzugefügt. Der Jobcode hat fünf Zahlen und bleibt Text, bewahrt führende Zero. Das Register ist eine SQLite-Datenbank auf dem PC, mit Transaktionen und `.bak` Kopie aktualisiert nach jedem Schreiben. Wenn die Datenbank nicht öffnet, warnt Meridiana ohne Überwältigung und verwendet ein vorübergehendes Register, so dass Projekte weiterhin benutzt werden.

In **Datei > Neues**, unter optionalen Daten, wählen Sie einen Kunden und einen Job. Der Name des Kunden geht in den Bericht ein. Eine reservierte Arbeit stoppt die Online-Suche und fliegt, sobald Sie sie auswählen. Auf der Speicherung verbindet Meridiana die Datei mit der Arbeit und schreibt die Serien-IDs in das Projekt aus Format 18. Die R02 und die R01 wieder öffnen bewahren den gleichen Link.

**Datei > Öffnen** Öffnet ein Meridiana-Projekt (.mer) oder ein PVsyst-Projekt (.PRJ, auch mit Ctrl+I). Das PVsyst-Projekt und seine Varianten werden zu einem neuen Projekt; Meridiana sagt zunächst, was es nahe hat oder nicht finden konnte. Andere Dateien werden dort importiert, wo erforderlich ist: das IFC-Modell in Modellierung (Building button dropdown, Von IFC), PVsyst-Module (.PAN) und Wechselrichter (.OND) aus ihren Katalogen in Pflanze (Import von PVsyst...), das PVGIS typische Jahr und Horizont in Produktion, die Ladekurve in Verbrauch, ein Bild unter dem Zeichnen aus dem Hintergrundmenü auf der Planbar.

<a id="registro"></a>
### Registrierung und gemeinsame Ordner

Auf der Registrierungsseite, **Ordner verknüpfen…** fügt eine vorhandene Ordnung an die Arbeit hinzu, ohne Dateien zu bewegen. Jede Folie hat ihre Checkbox. Nur wenn es aktiviert ist, schreibt und aktualisiert Meridiana `.meridiana-commessa.json`. Die Deaktivierung des Manifestes entfernt das Manifest und seine Kopie. Eine reservierte Arbeit hat nie ein Manifest. Wenn eine Ordnung unzugänglich ist, wird die Fehler angezeigt und die Operation wird auf dem nächsten Schreiben zurückgezogen, ohne andere Ordner zu stoppen.

**Verzeichnis exportieren…** Erstellt eine JSON von Kunden, Jobs, Projekten und Ordner. Wenn es reservierte Jobs enthält, warnt Meridiana, dass die Datei nicht verschlüsselt wird, bevor sie geschrieben wird. Folder-Glaubensweisen reisen nicht in der Datei: Sie bleiben lokal und ein importierter Folder beginnt immer ohne Manifest. Eine Veränderung des Weges oder der Arbeit erfordert neue Zustimmung. **Verzeichnis importieren…** Erst zeigt neue, aktualisierte, unveränderte und konfliktreiche Aufzeichnungen an. **Import anwenden** fusioniert durch ID und hält die Aufzeichnungen aus dem Datei fehlen. Unwahrscheinliche Codes, Paths oder Felder blockieren alles, ohne stillen Duplikate oder teilweise Schreiben.

<a id="posa-pensiline-e-modello-bim"></a>
## Layout, Kanopien und BIM-Modell

Die **Modellierung** Phase ist nur für das Modell: Edit, Draw (Building, aus einem Template, Canopy, Pitch, Ridge, Exclusion) und Precision. Module werden in der **Anlage** Phase, in der Ordnung Module, Wechselrichter, Speicher. Die Module Gruppe hat einen Button, **Belegen** (S), die das Unterfeld mit seinen Modulen zieht. Das Menü hat auch **Modulreihe** und L **Fläche mit automatischer Belegung** (eine Fläche, die mit automatischer Layout mit Margen, Feuerbrigachtregeln und Zielleistung gefüllt ist, die gleiche Einführung wie ein Dach mit rechts klicken), **Füllen** und **Leeren** (für das ausgewählte Unterfeld, wie in seinem Menü).

Für Ost-West-Paare wählen Sie die Ost-West-Paare in den Unterfeldern Properties, dann **Füllen** oder **Modulreihe**. Die elektrische Vorschlag trennt die beiden Orientierungen.

**Überdachung** die Struktur zieht: Räume pro Reihe, eine oder zwei Reihen, Raumbreite und Tiefe, klarer Höhe, Schlange, Rotation und Spalten (zantileveriert auf einer Reihe oder auf zwei Reihen). Kolonnen und Schleifen erscheinen im 3D-Show, Schatten, Bericht und IFC. Legen Sie die Module dann in Plant durch rechten Klicken auf die Knoffel (auf dem Plan oder im 3D-Show): **Module auf einer Überdachung…**. Strukturelle Kontrollen sind nicht eingeschlossen.

Die **Zusätzliche Auflageebene** Sie können auch auf einem vorhandenen Unterfeld aktiviert werden: Zentrale Höhe, Tilt und Azimuth sind unabhängig von den Rand des erhaltenen Modells. Wenn sie nicht funktioniert, bleiben sie gespeichert und die ursprüngliche Gebäude/Pitch-Referenz gilt erneut. Bewegung und Drehung des Unterfelds bewegt auch das Flugzeug. Während der IFC-Importe erzeugen Oberflächen, die nicht genau durch die Plattengrenze dargestellt werden können, ausdrücklich Hilfsbereiche im Zusammenhang, zunächst ohne Module.

Der exportierte IFC4 bewahrt Modulidentifikatoren, Typen und Katalog/Layout/Planta-Eigenschaften. Hilfsflugzeuge sind virtuelle Referenzen, die von gebauten Elemente getrennt sind. IFC-Eigenschaften berechnen nicht automatisch die innigen Revit-Parametrikfamilien. Die `.mer` Projekt integriert Daten und Ressourcen; Schema 20 bewahrt BIM-Identitäten, unterstützte Flugzeuge und physische Module auf Optimisatoren.

<a id="dimensionamento-e-limiti-del-calcolo"></a>
## Größe und Berechnungslimi

**Größe** Suchen Sie nach Invertern und Streifen in einer löslichen Aufgabe. Wenn Sie das Projekt im Laufe der Zeit ändern, wird das vorherige Vorschlag nicht angewendet. Das Kriterium bevorzugt weniger Wechselrichter, dann weniger Modelle, dann das näherste DC/AC-Verhältnis. Die Suche überprüft die globale Auftragsvergabe innerhalb der angebotenen Einschränkungen und Katalog, mit einem deklarierten Budget. Wenn es nicht fertig ist, gilt es weder eine Wahl als optimale und noch erklärt eine Lösung unmöglich. **Vorschlagen** und **Vervollständigen** auch in annullierbaren Aufgaben ausgeführt und verbindungen beibehalten, bis die neue suche fertig ist und verifiziert wird. Wenn die Einträge nicht ausreichen, können sie einige Module verbinden und berichten, wie viele von ihnen unverbindet bleiben; **Größe** Es erfordert eine Lösung für alle Module. MPPT-Zahlung, physische Verbindungspaare und gemeinsame aktuelle Grenzen sind unterschiedliche Informationen. Die Einträge auf dem gleichen MPPT teilen die Betriebsspannung. Bedingte Grenzen auf String-Zahl werden angewendet, wenn sie im Modelldatablad vorhanden sind.

Ein unverbindter Modul trägt nicht zur Produktion bei. Schatten beeinflusst den üblichen Strom des Strings: Es schaltet nicht alle Module nach dem schattierten. Die Berechnung kombiniert samplte Strom-Wendungs-Kurven von Zellgruppen, Bypassen, Streifen und MPPTs. Wenn das interne Diagramm des Herstellers fehlt, werden Zellpositionen und Verbindungen als Annahmen erklärt. Hotspots, reverse avalanche und proprietäre firmware werden nicht simuliert; numerische Vergleichsweisen ersetzen keine experimentellen Messungen.

Zwei Module auf einem Optimizer teilen seinen MPPT. Im String-Menü **Module je Optimierer** Es unterscheidet Paare und einzelne Module. Gruppen werden nach Entfernen und String-Reversal bewahrt. Unterstützte SolarEdge-Modelle setzen dokumentierte Stundeinput- und Ausgangsgrenze an. Fehlende Daten und nicht unterstützte Architektur werden berichtet. Jeder Wechselrichter hat seine eigene Konversion und Einschränkung: Die Ersatzkapazität auf einer anderen Einheit ersetzt nicht die Klappung. Das Bericht und CSV geben Ergebnisse pro Wechselrichter; die Annahmen bleiben in **Wie es berechnet wird > Was das Modell nicht enthält**.

<a id="prodotti"></a>
### Katalogdaten und Speicherung

Katalogfenster lassen Sie persönliche Produkte hinzufügen, kopieren Sie eine, um es zu korrigieren und vergleichen Sie zwei bis vier Zeilen. Jede persönliche Aufzeichnung erfordert wesentliche Daten und eine Quelle. Die menschliche Überprüfung erzeugt keine vorherige Beweise, dass Werte verifiziert wurden. Zusätzliche technische Felder sind derzeit in JSON mit explicit-Einheiten bearbeitet werden. Ein unvereinbares Rekord kann nicht ausgewählt werden.

Konfigurieren Sie die Speicherung in der Pflanze, neben den Wechselrichter. AC-Koppeln benötigen einen eigenen Konverter; DC-Koppeln benötigen einen Hybrid-Wechselrichter, eine dokumentierte Paarung und Spannungsgrenze, Strom, Strom und Menge. Die Marke allein zeigt keine Kompatibilität. Parallelle Mengen erfordern eine angekündigte Grenze. Ein unerwünschter Veränderung aufzeichnen. Die Ergebnisse bleiben in der Energie- und wirtschaftlichen Balance. Das aktuelle Modell verwendet einen AC-Buss-Equivalent und eine von dem Designer eingegebene Gesamtleistung: Es erholt nicht die verlorene PV-Energie, um auf der DC-Seite zu klettern.

<a id="esportazione-della-variante-fv"></a>
## Ausfuhren der PV Variante

**Datei > Exportieren Sie die PV Variante (JSON) ...** speichert eine einzelne Kopie der aktiven Variante in offenem PV-Kern 0.1.0. Um eine andere Variante auszuüben, wählen Sie sie aus und führen Sie die Kommande erneut aus, indem Sie eine neue Datei auswählen. Die JSON enthält die eingerichteten Module, Layout-Gruppen, konfigurierte Wechselrichter und repräsentative Verbindungen, in Meridiana's String-Trousal-System. Diese Bestellung zertifiziert keine Terminalpolarität.

Die Dokumenterweiterung enthält Abdeckungen und Vernachlässigungslisten, einschließlich anderer Variantendaten, Strukturen, Optimisatoren, Ergebnisse und Anhänge. Festte Rachen werden durch ihre Modulraden vertreten. In anderen Unterfeldern entspricht jeder Austauschstab eine Reihe und sein Gesicht. Die `.mer` Das Projekt bewahrt die Arbeitsdaten.

Nachfolgende Exporte nutzen die `pv-export-identities` Registrierung in den Meridiana-Profildaten. Halten Sie das Register, um weiterhin mit den gleichen IDs zu exportieren. Automatisch platzierte Module werden durch ihre Netzwerkslots identifiziert. Identische, unwrittenen Wechselrichter können nur als numerierte Einheiten unterschieden werden. Identitäten, die das indische Format nicht unterscheiden kann, wie eine Ersatz mit dem gleichen Schlüssel zwischen den Exporten, müssen gegen das Quellprojekt überprüft werden.

Mit der Quellvariante in einem gesparten `.mer` Projekt , Nutzung **Datei > Importierung PV Verbindungen (JSON)** eine Vorschlag mit der von demselben Profil ausgeführten Revision vergleichen. Die Vorsicht zeigt die Abdeckung, Änderungen an MPPT-Destinationen und Serie-Orden für bestehende Stränge und Konflikte. Jede String bewahrt seine Module. Wenn das Vorschlag keine Konflikte hat, **Projektkopie speichern…** die Änderungen in einem neuen Datei zusammen anwenden.

Die erneute Exportung der Kopie bewahrt kompatible optionale Erweiterungen und trägt erhaltene Ergebnisse als historische Aufzeichnungen mit ihren Eingangsverdauern. Eine unvereinbarer Abhängigkeit, eine unbekannte kritische Erweiterung oder eine Dateiänderung nach der Vorsicht blockiert die Speicherung.

<a id="profili-della-relazione"></a>
## Berichte Profile

Kompakte und komplette, wählen Sie **Kundenpräsentation**, **Prüfung der Elektroplanung** oder **Energie und Annahmen**Dann die Kapitel anpassen. Die drei neuen Profile halten Checks auf. Tabel wiederholen ihre Header über Seiten und die Leder-Standformeln, Einträge, Einheiten, Quellen und Ergebnisse.

<a id="come-leggere-i-numeri"></a>
## Wie man die Zahlen liest

Jede Zahl sagt, woher sie stammt, mit einem der sechs Quelltypen: ein Wert, den Sie eingegeben haben; ein Meridiana-Defekt, identifiziert als solcher; Daten (PVGIS, ein Datensatzblatt, ein Katalog); ein Standard mit Ausgabe, Artikel und Seite; ein veröffentlichtes Modell (Perez 1990, das PVsyst-Thermalmodell); das Ergebnis eines vorherigen Schritten. Wie es berechnet wird, auf jeder Ergebnisseseite zeigt Schritt mit Formeln. Der PDF-Bericht enthält sie und auflistet die Werte noch an ihren Standorten am Ende.

<a id="meridio-lassistente"></a>
## Meridio, der Assistant

Um Meridio zu versuchen, wählen Sie ein Objekt aus und fragen Sie "Wer Eingang in diesem Check ist immer noch eine Schätzung?" Öffnen Sie die zitierte Quelle und vergleichen Sie es mit dem Feld im Fenster. Für eine vorgeschlagene Änderung bitten Sie um das Objekt, die aktuelle und neue Wert. Überprüfen Sie den Unterschied, bevor Sie ihn anwenden.

- **Meridio** Auf der Statusbar wird der Charakter angezeigt. Diese Option wird mit Settings geteilt und beim Wiederstart erinnert.
- **Ctrl+L**, oder ein Klick auf den Charakter öffnet die Gespräche. Meridio liest das Projekt (Checks, Ergebnisse, Regeln, Handbuch) und antwortet mit Quellen. Wenn eine Figur aus einem Defekt oder einer Schätzung stammt, sagt es das. Es ändert nichts von selbst: es schlägt vor, und Sie verwenden das Vorschlag mit einem Klick und verhindern es mit Ctrl+Z.
- **Wo die Standards und Grenzen erreicht werden**: nur aus den mit dem Programm verbundenen Quellen, nämlich Regeln und Überprüfungen mit ihren Quellen, die 80 Aktivitäten im Allegato I der DPR 151/2011, dieses Handbuch und Dokumente, die Sie hinzufügen. Er antwortet zunächst auf die Frage, dann sagt er, auf was es sich auf und welche Projektdaten er las. Wenn die Antwort auf fehlenden Daten abhängt, erklärt sie jeden Fall und fordert diese Daten. Wenn keine Quelle die Antwort hat, sagt sie so und nennt das Dokument, das es bereitstellt. Es schreibt keine Figur aus dem Gedächtnis.
- **Eine Modellwahl zu wählen.** Meridio verwendet das lokale Modell auf Ihrem PC nach Vorwahl. In **Einstellungen > Assistant** Sie können ein Cloud-Profil für GPT / OpenAI, Claude / Anthropic, Qwen / Alibaba Cloud, Gemini / Google, Kimi / Moonshot, Mistral oder DeepSeek konfigurieren. Überprüfen Sie das Modell und die API-Adresse, geben Sie Ihren Schlüssel ein und geben Sie den gewählten Anbieter Zustimmung. Für ein reserviertes Projekt verwendet Meridio nur das lokale Modell.

<a id="allegati"></a>
### Dokumente und Bilder in einer Gespräche

Meridio akzeptiert Text-PDFs und UTF-8 TXT/MD/CSV-Dateien, auch durch Entladung und Entladung: bei maximal vier Dateien, 10 MB pro Datei, 40 Seiten pro PDF und 60,000 Zeichen insgesamt. Die Extraction ist lokal; Scans benötigen zunächst OCR. Text wird nur mit der Nachricht gesendet. Cloud-Nutzung erfordert spezifische Zustimmung, auch wenn eine spätere Nachricht bereits in der Gesprächsarbeit Dokumente übermittelt. Reservierte Projekte bleiben lokal. Wenn ein Gespräch Dokumente enthält, werden die Werkzeuge, die auf dem Projekt handeln, deaktiviert: Beginnen Sie eine neue Gespräch, um sie wieder zu verwenden. Eine vorgeschlagene Karte bleibt ein Entwurf, das zu prüfen ist.

Meridio sieht auch Bilder (PNG, JPEG, WebP, GIF): Verwenden Sie Attach..., ziehen Sie sie in den Chat oder klicken Sie mit Ctrl+V im Feld. Die Bildknapp neben Attach... zeigt es die Phase-View, wie Sie es sehen, ohne die Bublade und Fenster. Vor der Sendung wird das Bild auf dem PC reduziert (langste Seite 1568 px, keine Metadaten, bis zu 5 MB). Die Cloud fordert jedes Mal Zustimmung: Ein Bildschirmschirm kann Adressen und Namen anzeigen, die Aliases nicht abdecken. Lokale Nutzung braucht Modelle mit Vision (Gemma 4, Qwen VL, LLaVA); wenn das Modell nicht sieht, sagt Meridio so.

<a id="progetti-e-attività-locali"></a>
### Lokale Projekte und Aufgaben

- Meridio Suche `.mer` Dateien in Ordner, die mit Jobs verbunden sind. Der Index bleibt auf dem PC und aktualisiert im Hintergrund. Such nach Text, Job, Client, Typ, Strom, Datum oder Entfernung. „Die neueste ähnliche Schieß“ zeigt nur eine gültige Revision pro Serie und erklärt Typ, Strom, Montage, Tilt, Entfernung und Revision. Es hilft Ihnen, zu suchen; es ist keine technische Bewertung.
- Vor der Öffnung zeigt Meridio eine Karte mit dem Weg und der Revision. Nur **Öffnen** Erstmals mit dem üblichen Tempo, um ungesäubte Arbeit zu retten oder abzuhalten. **Abbrechen** In diesem Moment halten sowohl Projekt als auch Karte.
- **Liste Aufgaben** Lesen Sie Text, Datum und Status aus dem lokalen Register. Die Erstellung und Vollendung gehen immer durch eine Bestätigungskarte. Meridio führt die Aufgaben nicht selbst aus.
- Der Index bleibt auf Ihrem PC. Bei Suchanfragen mit einem Cloud-Modell schließt Meridio reservierte Projekte aus den Ergebnissen aus und ersetzt anerkannte Namen, Pfad und Arbeitscodes mit Aliasen. Fragen zu reservierten Projekten bleiben auf Ihrem PC. Wenn Sie von einem lokalen Modell zum Cloud wechseln oder Cloud-Anbieter oder API-Adressen ändern, beginnt Ihre erste Nachricht eine neue Gespräch ohne die vorherige Geschichte zu senden.

<a id="un-modello-locale-in-pochi-passi"></a>
### Ein lokales Modell in wenigen Schritten

Datei > Einstellungen > Assistant > **Lokale Modelle auf diesem PC** automatisch Modelserving-Programme (Ollama, LM Studio, llama.cpp, Jan, Lemonade, Docker Model Runner, jeder OpenAI-kompatible Server) finden. Es sagt, welche funktionieren und welche nur installiert sind, erlässt Modelle und empfiehlt ein leichte Modell, das Werkzeuge verwenden kann: unter geeigneten Modellen bevorzugt es einen, der in Graphik-Memory passt oder mehr RAM frei lässt.
- **Verwenden** Sie legt den Server, das Modell und den Server-Typ in die Felder. Die Wahl gilt und speichert sich sofort.
- **Testen** Es stellt eine kurze Frage: Es muss eine Toolschall zurückgeben, wie die Meridio verwendet. Das erste Mal laden das Modell vom Disk; dies kann eine Minute dauern.
- **Wenn nichts installiert wird**, die Seite gibt Schritte mit Kommandien zu kopieren: installieren Ollama (von ollama.com/download, oder `winget install Ollama.Ollama`und herunterladen das Modell, das für den PC geeignet ist, zum Beispiel `ollama pull qwen3.5:9b` auf einem PC mit 32 GB RAM und einer 8 GB Grafikkarte. Ollama braucht keine andere Einstellung: Meridiana fordert den Kontext und ist in der Lage, sich selbst zu begründen.
- Wenn Sie lieber llama.cpp: `winget install llama.cpp`Dann dann `llama-server -hf unsloth/Qwen3.5-9B-GGUF:Q4_K_M -c 16384` (Port 9931 ist Meridio's default)
- Wenn das lokale Modell nicht antwortet, während Sie eine Frage stellen, findet Meridio ein anderes Modell auf dem PC und bietet es mit einem Klick an.

- Die default Empfehlung ist **Qwen3.5-9B**, eine Download von etwa 6.6 GB, geschätzt, dass ein 8 GB Grafikkarte passt; mit geringer Speicher weist es auf die 4B hin. Eine ausdrückliche, gerettetes Wahl wird erhalten. Großer Modelle bleiben zur Auswahl verfügbar.
- Mit dem Öffnen von Meridio oder dem Fokus des Fragebogenfelds bereitet sich das lokale Modell im Hintergrund vor, wenn es nicht bereits geladen ist. **Das Modell wird vorbereitet…** erscheint im Feld: Sie können einstellen und senden; die Frage wartet auf Vorbereitung. Wenn freie Speicher unzureichend ist oder nicht gelesen werden kann, wird die Vorbereitung verschwunden und das Feld erklärt, warum; Sie können immer noch eine Frage senden.
- **Meridio beim Programmstart vorbereiten**, in Settings > Assistant, ist nach Vorwahl ausgeschaltet. Wenn aktiviert, beginnt die Arbeit drei Sekunden nach dem Öffnen des Fensters, mit geringer Priorität in der Arbeitslaufbahn, mit dem gleichen freien Speicherprüfung.
- Windows teilt das Modell auf demselben Server. Ollama hält es 30 Minuten laden; Schließen Meridiana nicht losladen, weil ein anderes Fenster kann es verwenden.

<a id="installare-e-aggiornare"></a>
## Installation und Updates

- **Windows**: die `meridiana-setup-vX.Y.Z-windows-x64.exe` Der Installator von Releases auf GitHub installiert das Programm nur für Sie, ohne Administratorrechte und öffnet `.mer` Die Daten von Meridiana. Der Portable Zip ist das gleiche Programm in einer Ordnung. Settings bleiben `%APPDATA%\Meridiana`, Recovery Kopien und Cache in `%LOCALAPPDATA%\Meridiana`: Uninstallation berührt sie nicht.
- **Linux** · Für Flatpak überprüfen Sie die Herkunft des Repositorys und den stabilen Zweig. Für eine Neuinstallation aus dem gemeinsamen Repository verwende die Paketquelle `neitela` mit der Beschreibungsdatei `https://flatpak.neitela.com/neitela.flatpakrepo`. Wenn die Paketquelle `neistar` bereits eingerichtet ist, verwende sie weiter, ohne `neitela` hinzuzufügen. Der Branchidentifikator ist `io.github.daniel_g_carrasco.meridiana//stable`.
- **Meridio.** Sie verwendet das lokale Modell für reservierte Projekte. Wenn Sie ein Cloud-Modell wählen, geben Sie den API-Schlüssel und Zustimmung, sendet Meridio das Gespräch und die Daten, die er lesen wird, um zu beantworten, wie Zusammenfassungen, Prüfungen und Ergebnisse, zur konfigurierten API-Adresse für nicht reservierte Projekte. Es ersetzt erkannte Identifikatoren mit Aliasen und fragt vor der Sendung von extrahierten Dokumenttext und angeführten Bilder, auch wenn es sie in derselben Gespräch übermittelt. Bilder können Namen oder Adressen anzeigen. Meridio sendet diesen Inhalt ohne das Projektdatei hochzuladen.
- **MCP Kunden zu finden.** Die [Lesen Sie nur Server](#server-mcp-in-sola-lettura) ermöglicht es Kunden, die aufgeführten Projekte durch Handhabung zu lesen, unter der Erlaubnis für reservierte Projekte zugreifen. Die Zusammenfassung kann den Projektnamen, die Standort-Adresse und die Gebäudennamen enthalten. Der Kunde kann Daten an externe Dienste, einschließlich Cloud-Dienste, übertragen. Veränderungen erfordern eine [Meridiana Fenster geöffnet](#sessione-aperta-di-meridiana) mit der Redaktion für die Sitzung erlaubt. Standardmäßig bitten Sie Meridiana, jede Aktion zu bestätigen. Sie können Vertrauen für die Sitzung innerhalb der dort beschriebenen Grenzen gewähren.

<a id="aggiornamenti-documenti-e-assistenza"></a>
## Aktualisierungen, Dokumente und Unterstützung

In Settings > Privacy können Sie Updateschecks und auf installierten Windows automatisch unterschriebene Updates installieren. Ein Projekt mit ungesäubten Änderungen blockiert die Installation; Sie können die Download- oder Rückgabe-Zustellung widerrufen. Portable und Quellversionen werden manuell aktualisiert. Flatpak folgt dem konfigurierten Repository und dem Software-Zentrum des Systems: Eine neue Versionnummer auf GitHub beweist nicht, dass ein installierbares Flatpak existiert.

Von Hilfe oder Datei > Hilfe können Sie die geführte Tour starten und einen Problembericht vorbereiten. Meridio erkennt auch "Start the guided tour" und "Report a bug" ohne mit einem Modell verbunden zu sein. Die Tour kann geschaltet, aufgehoben und wieder aufgenommen werden; sie ändert nicht das Projekt. Um es ohne das Menü zu versuchen: `meridiana --tour 5` öffnet sie im fünften Schritt (die Zahl oder Name des Schritten); `meridiana --tour nuovo` Das erste Startup simuliert. Sie verwenden vorübergehende Einstellungen und berühren nicht Ihre. Der Entwurf zeigt ein bearbeitbares Entwurf mit optionalen Systemdaten, Kontext und ausgewählten Diagnose-Linien. Die Vor-View-Masken erkennen Wege und Bestätigungen: Sie überprüfen sie immer. Open GitHub Entwurf öffnet ein öffentliches Formular ohne den Bericht zu senden. Sie können stattdessen das Entwurf kopieren oder in eine neue Datei speichern.

<a id="server-mcp-in-sola-lettura"></a>
## MCP Server

Unterscheidung von Lesen eines autorisierten Dateien von der Verbindung zum offenen Fenster. Bevor Sie eine Operationsbericht schreiben, lesen Sie die [Agent Handbuch](agente.md).

<a id="lettura-del-progetto-salvato"></a>
### Lesen eines gesparten Projekts

Von einem Quellscheck, installieren Sie die optionalen Abhängigkeiten mit `python -m pip install ".[mcp]"`. Konfigurieren Sie den Kunde, um zu starten `python -B -m meridiana.app.mcp` als separates Stdio-Prozess. Absolute Wege zu `--profile` und `--allowlist`. Verwenden Sie ein vorhandenes Profil außerhalb der autorisierten Projektdirektionen. Der Server liest die Vorlieben von `quick-profile/config/config.json` In diesem Profil.

Bereiten Sie eine private JSON-Liste vor, die von Ihrem Konto und Systemadministratoren gelesen werden kann. Liste einzelner Dateien zu autorisieren. Erzeugen Sie jede Handlung mit `python -c "import secrets; print(secrets.token_hex(16))"` und ersetzen Sie den Wert im Beispiel von Windows.

`{"version": 1, "projects": [{"handle": "4591fe12c4ec5f2cb025f8df87af504a", "path": "C:\\MCP\\documents\\example.mer"}]}`

Linux beschränkt die Berechtigungen `chmod 600`. Auf Windows entfernen Sie ACL-Erbe auf der Liste allein, geben Sie Ihrem Konto Zugriff auf Lesen und halten Sie es als Eigentümer. Der Server verweigert gemeinsame Listen und Listen mit unverprüfbaren Erlaubnissen.

Geben Sie dem Kunden die Handlung. `get_active_project` öffnet das Snapshot auf dem Disk und kehrt seine Revision zurück, `headless_read_only` Mode, Verfügbarkeit und `dirty=false`. `project_summary`, `read_checks`, `read_selection`, `read_results` und `read_pedigree` Es erfordert die Handhabung und die Revision. `search_manual` Lesen Sie das öffentliche Handbuch mit dem in der Anfrage angegebenen Profil, `it` Für Italien, `at`, `be`, `ch`, `de`, `es`, `fr`, `gb`, `nl`, `pt`, `generic` Standard oder `pl` Für Polen. Das Profil bestimmt, welche Abschnitte Sie finden können, unabhängig von der manuellen Sprache. `read_more` Verwenden Sie die Antwort-ID, die Seitenummer und den ursprünglichen Kontext. Seiten bleiben innerhalb von 16 KiB, verschwinden nach fünf Minuten und können durch den Ausgabesprozess gelesen werden.

Vermisstes jährliches Ergebnis und Berechnung der Rate `not_computed`. Unschützte Check-in zurück `pending`. Die Wahl ist leer mit Gründen `headless_no_selection`. Die verfügbaren Zahlen behalten ihre Einheiten und Raten.

In **Einstellungen > Privatsphäre > MCP Zugang zu reservierten Projekten**, **Fragen** Das ist die Default. Der Kunde muss die Bestätigung unterstützen. Einwilligung gilt für den Prozess, die Handlung und die Revision. Wenn der Kunde Unterstützung fehlt, kehrt der Server zurück `consent_required`. **Immer sperren** Sie verweigern reservierte Lesungen. **Immer erlauben** Grants lesen Zugang zu reservierten Projekten auf der Liste. Die Warnung erklärt, dass der Kunde Daten an externe Dienste oder die Cloud übertragen kann.

Der Server registriert jedes Projekt, das in `mcp-audit.log` Vor der Rückgabe der Daten. Die Audit-Rekorde verblüffenden IDs, Tools, Protokolle und Ergebnisse. Wenn die Logging nicht funktioniert, verweigert der Server den Lesen. Die Änderung der Datei, Liste oder Richtlinie widerruft Zuschüsse und Seiten. A `stale_context` Die Antwort erfordert eine Wiederöffnung. Das Abschließen des Kunden oder Stdin beendet den Prozess.

<a id="sessione-aperta-di-meridiana"></a>
### Das offene Fenster von Meridiana

Öffnen Sie das Projekt in Meridiana und wählen Sie **Hilfe > Verbindung zu einem Assistenten ...**. Wählen Sie aus, was der Assistant tun kann: **Nur lesen**oder **Lesen, navigieren und ändern**. Meridiana kopiert eine Zeile mit dem Sitzungscode auf die Klipplatte. Zum ersten Mal, verwenden Sie **Für Claude Code kopieren** oder **Für Codex kopieren**, legen Sie die Linie in einen Terminal und starten Sie den Client neu. Nachfolger Verbindungen **Code kopieren** Ein Wiederstart des Server im Client reicht aus. Der Code dient einem Client und stoppt, wenn das Fenster abnetzt. Meridiana schreibt niemals in den Dateien des Kunden.

Von einem Quellscheck, installieren Sie die optionalen Abhängigkeiten mit `python -m pip install ".[mcp]"`. Der Kunde startet den Start-Update Meridiana in seiner Datenmappe hält: es läuft `python -m meridiana --mcp --window clipboard` mit der gleichen Installation wie das Fenster. Mit dem **Flatpak** Der Startmann läuft `flatpak run --command=meridiana io.github.daniel_g_carrasco.meridiana` Und der Kanal ist unter `$XDG_RUNTIME_DIR/app/io.github.daniel_g_carrasco.meridiana`.

Der Kunde läßt das offene Projekt, einschließlich ungesäubter Änderungen, lesen. Vor der Anwendung eines Vorschlags, der Ablehnung oder der Erstellung eines Schritten zeigt Meridiana die Operationen und die vor- und nachwertungen in seinem Fenster an. Wählen **Ja** zu fortfahren. **Nein** Sie werden durch Default ausgewählt. Wenn Sie Enter oder Esc drücken oder 60 Sekunden ohne Antworten verlässt, wird auch als Nein bezeichnet.

Um nachfolgende Veröffentlichungen zu erlauben, tick **Für diese Sitzung erlauben** in der Fenster Meridiana vor der Wahl **Ja**. Der Kunde selbst akzeptiert nur Ja oder Nein. Auf der Statusbar erscheint ein offenes Padlock, während Vertrauen aktiv ist. Klicken Sie darauf, um Vertrauen zu widerrufen. Meridiana verlangt immer noch die Bestätigung, um ein manuelles Schritt zu unternehmen oder neu zu machen. Es fragt auch nach 30 automatisch genehmigten Anfragen innerhalb von 60 Sekunden oder 500 in der Sitzung.

Für ein reserviertes Projekt, die Entscheidungen in **Einstellungen > Privatsphäre** Anwendung zu. **Immer sperren** Verhindert eine Verbindung. mit **Fragen**Lesen Sie die Warnung vor der Entscheidung. **Hilfe > Verbindung zu einem Assistenten ...** Auch Angebote **Vertrauen beenden** und **Trennen**. Mit der Öffnung eines weiteren Projekts wird der Assistant abgeschaltet.

| Werkzeug | Open-Window Operation |
| --- | --- |
| `open_document` | Die Handlung, Überarbeitung und Zusammenfassung des offenen Projekts. |
| `project_summary`, `read_selection`, `read_checks`, `read_results`, `read_pedigree` | Lesen Sie das Projekt, die Auswahl, die Prüfe, die Ergebnisse und ihre Herkunft in der Erinnerung. |
| `search_manual`, `read_more` | Suchen Sie nach dem Handbuch und erhalten Sie die Seiten einer langen Antwort. |
| `edit`, `fix` | Vorsehen Sie eine erlaubte Einstellung (Buildings, Unterfelder, Ausnahmen, Energie, Verbrauch, Wirtschaft) oder eine direkte Fixierung eines Checks. |
| `propose_group` | Vorherige Ansicht einer bestellten Gruppe von `edit` und `fix`. |
| `apply_change` | Anwenden Sie das Vorschlag als ein undo Schritt nach Bestätigung oder unter dem für die Sitzung gewährten Vertrauen. |
| `change_status` | Lesen Sie das Ergebnis eines Vorschlags. |
| `undo`, `redo` | Undo oder redo ein Schritt nach den Bestätigungsregeln der Sitzung. |

Wenn das Projekt zwischen der Vorstellung und der Bestätigung ändert, ist die Antwort: `stale_context`: Lesen Sie erneut und bereiten Sie einen frischen Vorschau vor. MCP-Veränderungen geben die Geschichte des Fensters ein. Verwenden **Speichern**, **Sparen Sie als** oder **Als neue Revision speichern** (Ctrl+Shift+R). Dadurch entsteht daneben eine neue Datei mit dem Suffix `_R01`, `_R02`... und verlässt die vorherige, wie es war. Der technische Log `mcp-audit.log`, in der Statusfolger des Profils, die Änderungen und Antworten ohne Projekt-Titel, Paths oder Werte aufzeichnen. Anfragen bis zu 32 KiB, Antworten bis zu 16 KiB. Fixes, die Kommandos, Berechnungen oder Netzwerkforschungen beinhalten, bleiben Windows-Betrieb.
