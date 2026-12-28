<a id="4-consumi"></a>
# 4. Verbrauch

Wie viel Energie wird der Workshop während der Dachschirm erzeugt? Zwei Standorts mit 12,000 kWh pro Jahr können sehr unterschiedliche Antworten geben. Die einen arbeitet Montag bis Freitag, die anderen fahren über Nacht in kalten Geschäften. Bevor Sie das System messen, stellen Sie fest, wann die Standort Strom zieht und prüfen Sie, dass die Simulation ihre Schließzeiten widerspiegelt.

<a id="da-dove-vengono"></a>
## Woher es kommt von

Öffnen **Verbrauch** mit Ctrl+4 und wählen Sie **Basis**. Verwenden Sie eine Rechnung, um den Lieferpunkt zu identifizieren. Gehen Sie in die **POD-Code**, wählen **Netzanschluss** von Home, Andere Anwendungen bei niedriger Spannung und Mediumspannung, und **Vereinbarte Leistung** in kW. Wenn der Code geflagget ist, prüfen Sie die IT-Sequenz, drei Zahlen, E und acht Zahlen. Das überprüft das Format. Einführen der Code erfasst nicht Meter Lesungen.

Definieren Sie die Lastgrenze. Wenn der Dach nur das Werkzeug liefern, lassen Sie den separaten Bürometer aus. Wenn ein Generator bereits funktioniert, können Netzimporten die Nachfrage auf dem Standort nicht erfüllen. Rekonstruieren Sie die Nachfrage über die entsprechenden Intervallen aus den verfügbaren Aufzeichnungen vor dem Modellieren einer Ersatz. Wenn Sie nur importierende Lesungen haben, identifizieren Sie genau, welche Ladung Sie modellen.

<a id="scegliere-la-base-e-conservare-le-misure"></a>
### Eine Basis wählen und Lesungen bewahren

Verwenden Sie Lesungen, wenn sie repräsentative Operationen, monatliche Rechnungen, wenn Sie das Jahresmuster kennen, oder jährliche Bands, wenn alles, was Sie haben, eine Tarifbrechung ist. Mit einem Gesamt können Sie mehrere plausible Schritte erkunden. Erzählen Sie die Periode und unterscheiden Sie tatsächliche Lesungen von Schätzungen und Anpassungen. Die Zwei Rechnungen mit Überlappungsdatums zählen doppelt an der Last.

Speichern Sie eine Revision vor dem Ändern der Basis. Durch die Abwechslung von einer gemessenen Kurve entfernen Sie die Lesungen aus der Berechnung und den aktuellen Daten. Zurück zu einem jährlichen Gesamtumfang klärt die finster Abfälle. Undo die Änderung sofort wiederherstellen, oder die Revision wieder öffnen oder die ursprüngliche Datei erneut importieren. Varianten im selben Projekt teilen Verbrauchsdaten.

<a id="dal-totale-annuo-a-una-settimana-di-lavoro"></a>
### Von einer Jahresumzahl bis zu einer Arbeitswoche

Wählen **Jahressumme**, geben Sie 12,000 unter **Jahresverbrauch** und wählen Sie eine **Typisches Profil**. mit **Büro**und Check **Woche** für den Unterschied zwischen einem Wochentag Nachmittag und Sonntag. Schalter zu **Konstant** ohne die Gesamtzahl und die Rekapitierung zu ändern. Die durchschnittliche Ladung bleibt etwa 1.37 kW, oder 12,000 kWh unterteilt durch 8,760 Stunden. In dem zweiten Fall wird die Dauerkurve horizontaler. Wenn die Gesamtänderung auch ändert, überprüfen Sie, ob das Feld noch auf das automatische angestellt ist.

Für ein Haus unterscheiden Sie die Arbeitstage von Abwesenheit während der Arbeitszeit. Für die Industrie vergleichen Sie eine Woche-Schwankungen, zwei Schwankungen einschließlich Samstagmorgen und kontinuierlicher Betrieb. Geschäfte, Schulen und Hotels haben jeweils ein eigenes Profil. Die Form weegt Stunden, Tage und Monate anders. Auch wenn der Gesamtbetrag aus einem Rechnung stammt, ist die resultierende Spitzenstunde immer noch eine Schätzung.

Unter dem italienischen Profil null im jährlichen Feld beruft sich auf die automatische Schätzung. Bis zu 20 kWp übernimmt das Programm ein Haus. Über diese Größe erwartet es ein Einzelwechsel mit Nachfrage basierend auf der Produktion, wo verfügbar ist, oder geschätzt aus der Systemkapazität. Das ist ein Modellierungskonvention. Auf einem Lager kann eine ähnliche jährliche Produktion und Verbrauch daher eine Folge der selbst geschätzten Prognose sein. Überprüfen Sie die Erklärung unten der Felder und die Quelle, bevor Sie Schlussfolgerungen über die Standort-Betriebsmöglichkeiten machen.

<a id="ripartire-le-bollette-senza-perdere-la-stagionalità"></a>
### Erhaltung der saisonalen Nachfrage beim Einführen von Rechnungen

Unter **Jährlich, nach Tarifzeit**Versuchen Sie 6,000 kWh für F1, 4,000 für F2 und 2,000 für F3. Auswählen **Berechnen**, überprüfen Sie den 12,000 kWh Gesamt und vergleichen Sie die drei Summen in der **Monate** Tisch zu machen. Die Veränderung des Profils verteilert Energie innerhalb jedes Band und bewahrt die drei Energien insgesamt. Eine Band, die auf Null neben zwei fertigstellten Bands gelassen ist, trägt nichts zu. Erhalten Sie die vermissten Lesung, bevor Sie die Trennung akzeptieren.

Wenn der Workshop im August abgeschlossen ist, wechseln Sie zum **Monat für Monat und Tarifzeit (Rechnungen)**. Das Netz kann zunächst runde Zahlen aus dem vorher berechneten Ladung enthalten. Ersetzen Sie sie alle, einen Monat nach einer Reihe, bestätigen Sie jede Zelle. Vergleichen Sie die drei Augustzellen zusammen mit standby-Verbrauch, dann die zwölf Zeilen mit der jährlichen Bericht. Die Berechnung bewahrt jetzt jeden Monat und Bandkombination. Das Profil bestimmt immer noch, welche Stunden innerhalb jeder Kombination für diese kWh zählen.

<a id="preparare-il-csv-del-contatore"></a>
### Vorbereitung des CSV-Meter

Arbeiten Sie auf einer Kopie mit einem Header-Rennen und einem Messpunkt. Stellen Sie den Tag vor dem Monat und verwenden Sie die Anfangsstunde jedes Intervalls. Wenn der Lieferant am Ende der Intervalls Lesungen präsentiert, bewegen Sie jede Lesung zu ihrem Anfang, einschließlich des Mittagessen. Halten Sie das Original, um die Tagesgrenze zu überprüfen. Der Leser erkennt Tabs, Commas und Semicolons an. Mit einer Decimalkomma verwenden Sie einen der beiden anderen Delimitierer.

**Eine Reihe pro Intervall.** Halten Sie die Datum und die Zeit zusammen oder in zwei Spalten, plus eine einzelne Wertschöpfung. Zum Beispiel mit dem Header `Data,Ora,kW`Die Runde `15/01/2025,08:15,4` Das entspricht einem Durchschnitt von 4 kW. Entfernen Sie Kontoren, Totalen, Reaktive Energie und Exporte aus der Kopie. Der Leser kann die letzte numerische Spalte als Lesung behandeln und andere Felder mit dem Datum kombinieren. Ein plausible Gesamt allein kann die richtige Spalte nicht identifizieren.

**Eine Reihe pro Tag.** Halten Sie die mit 24, 48 oder 96 numerischen Spalten folgende Datum für Stunden, Halbzeit oder Quartalstunden, die jeweils ab Mitte Nacht beginnen. Entfernen Sie die tägliche Gesamtkolonne. Überprüfen Sie, ob die Anzahl der Lesungen konsistent ist. Für Tage mit wiederholten Stunden bevorzugen Sie individuelle Intervallrunden mit explicit UTC-Offset.

<a id="importare-e-controllare-le-unità"></a>
### Einfuhr und Überprüfungseinheiten

Auswählen **Gemessener Lastgang (CSV)**. Bevor man wählt **CSV importieren…**Set Set **Energie je Intervall (kWh)** oder **mittlere Leistung (kW)**. Sie können auch den Datei-Pikern mit **Lastgang** oder **Computation > Einfuhr einer Ladekurve ...**. Überprüfen Sie die Anzahl der importierten Werte und berechnen Sie das Jahr. Die Zahlen beziehen sich auf anerkannte Lesungen, die die resultierenden Stunden auszahlen können.

Vier nachfolgende Quartale mit einem Durchschnitt von 4 kW stellen jeweils 1 kWh-Ausch oder insgesamt 4 kWh-Ausch dar. Wenn die Stunde 16 kWh zeigt, lesen Sie wahrscheinlich kW als kWh. Im Gegenteil, wenn die Datei bereits vier Lesungen von 1 kWh zeigt, würde die Auswahl von kW nur 1 kWh insgesamt geben. Korrekt die Einheit und importiere wieder. Für zeitgemäße Zeilen konvertiert das Programm die Strom mit der mittleren Spazierung zwischen verschiedenen Momenten. Standardisieren Sie die Daten zunächst, wenn sich die Probenfrequenz ändert.

<a id="verificare-calendario-e-lacune"></a>
### Überprüfen der Kalender und fehlende Lesungen

Die Lesungen in der gleichen Stunde werden zusammen hinzugefügt. Duplikate Zeilen können Nachfrage inflatieren, während ein fehlendes Viertel es reduzieren kann, ohne eine fehlende Stunde zu verlassen. Überprüfen Sie Duplikate, negative Zeichen, Lücken und Änderungen der Skala vor dem Import. Wenn keine gültigen Paare gefunden werden, prüfen Sie den Header, Delimiter, Datum und Decimalseparator auf einer gewöhnlichen Reihe und einen mit Fragmentiertewerten.

Wenn die Uhren zurückkommen, können zwei lokale Lesungen um 02:00 verschiedene Momente darstellen. ISO-Timestamps wie `2025-10-26T02:00:00+02:00` und `2025-10-26T02:00:00+01:00` Lassen Sie das Programm sie unterscheiden. Ohne Offset kann zweifelhafte Stunden verloren gehen und unexistente Frühlingszeiten können vorwärts gehen. Ein Lücken im Kalender allein ist unzureichend Beweis für eine Schließung.

Die Berechnungskarte zeigt Tage auf das Referenzjahr, indem sie jeden Termin für den gleichen Wochentag näher betrachtet. Es verweigert eine Kurve, wenn nach der Anpassung mehr als 20% der Stunden fehlen. In diesem Grenzbereich interpoliert es Gänge und kann Werte am Ende erweitern. Diese Toleranz gibt keine Garantie für die Datenqualität. Wenn die Spitzensaison fehlt, erholen Sie diese Zeit oder verwenden Sie Rechnungen und offenbaren Sie die Umschließung.

<a id="ricostruire-il-carico-di-un-sito-misto"></a>
### Rekonstruktion der Nachfrage auf einem gemischten Einsatzort

Betrachten Sie einen umfassenden Markt mit kontinuierlich laufenden Kühlgeschäften und PV-Kanopien über den Vanbäumen. Wenn Kühlung und Ladung einen Meter teilen, überprüfen Sie, ob die Hauptmeter Kurve bereits die Ladungen enthält, bevor Sie Lesungen hinzufügen. In einer Quartalstunde mit 6 kWh am Hauptmeter, einschließlich 2 bei den Ladern, ist der Standortverbrauch noch 6 kWh. Wenn Sie sie erneut hinzufügen, würde es auf 8 kWh erhöhen, genau wenn Sie die Sonnencover bewerten möchten.

Um neue Ladegeräte zu modellieren, bereiten Sie eine separate Reihe von Prognosenhöhen außerhalb des Programms vor, vereinigen Sie es mit Meterintervalls und importieren Sie die Summe in eine separate Revision. In **Woche** Suchen Sie nach der Erhöhung, wenn die Fahrzeuge zurückkehren, dann überprüfen Sie, dass die Übernachtungsbasislast unverändert ist, wenn die Ladung während des Tages endet. Wenn die Nachfrage auch am Sonntag steigt, wenn Fahrzeuge weg sind, überprüfen Sie den Kalender, der zur Konstruktion der Serie verwendet wird.

In einer Schule mit einem geschlossenen Dach und einem Abendsporthalle kann die Halle offen bleiben, wenn die Klassenzimmer geschlossen sind. Vergleichen Sie das Schulprofil mit Tarifbänder in einem Urlaubsmonat und einem Lehrmonat. Wenn die Abendverwendung signifikant ist, behalten Sie mindestens die monatlichen Rechnungen und beachten Sie, dass die Trainingszeiten geschätzt bleiben. Die Entscheidung, ob der westliche Platz diese Belastung dient, erfordert Lesungen, die spät nachmittag von abend unterscheiden.

<a id="i-risultati"></a>
## Die Ergebnisse

In **Rechenweg**Identifizieren Sie die tatsächlich verwendete Basis. Wenn ein synthetisches Profil immer noch angezeigt wird, wenn Sie Lesungen erwarten, überprüfen Sie, dass die Einfuhr abgeschlossen ist und Sie keine Modes wechseln. Für die gemeinsame Inspektion und Kopienbefehl sehen Sie [Charts](3-producibilita.md#leggere-e-conservare-un-grafico).

<a id="consumo-allanno"></a>
### Verbrauch im Jahr

Vergleichen Sie die Tile mit der Liefererklärung und **Monate** mit einzelnen Rechnungen. Für gemessene Daten untersuchen Sie auch Unterschiede aufgrund der Kalenderkarte. In **Jahr**, jede Spalte ist ein Tag und jede Reihe eine Stunde. Eine starke horizontale Band beansprucht wiederholende Verwendung. Eine isolierte Spalte garantiert, dass die Lesungen des Tages überprüft werden. **Typischer Tag** Durchschnittlich pro Stunde und Monat, die diese Ausnahmen wegschalten.

Jeden Tag in 24 Zeilen zu zeigen, die **Jahr** Matrix durchschnittlich die wiederholte Herbststunde und interpoliert die fehlende Frühlingstunde von seinen Nachbarn. Die jährliche Matrix der auf dem Standort verwendeten Energie folgt der gleichen Konvention. Um Gesamtzahl zu vereinigen, verwenden Sie die Uhrzeit mit UTC-Offset und vermeiden Sie Summing-Kartezellen.

<a id="le-fasce"></a>
### Die Bands

Im italienischen Kalender des Programms, **F1** Beschränkt die Arbeitstage Montag bis Freitag von 08:00 bis bis, außer 19:00. **F2** ab 07:00 bis 08:00 und 19:00 bis 23:00 an diesen Tagen und 07:00 bis 23:00 am Samstag. Andere Stunden, Sonntag und öffentliche Feiertage fallen in **F3**. Die Check-in beginnt um 07:00 und 08:00 am gewöhnlichen Dienstag. Die Unterschiede beeinflussen die Einsparungen, wenn [Preise](5-bilancio.md#prezzi) Differenziert ist.

<a id="la-forma-dei-consumi"></a>
### Form des Verbrauchs

Lesen **Höchste Stunde** Wie die höchste Stunde bedeutet Macht. Ein kurzer Start-up kann es überschreiten. **Grundlast** ist der fünfte Prozent, ein Niveau, das für etwa 95% der Stunden erfüllt oder überschritten wurde. Eine durchschnittliche Last von 2 kW und eine Spitze von 8 kW geben eine **Lastfaktor** von 25 Prozent. **Dauerlinie** Stunden mit Abschiebungslast. Ein Gipfel auf der linken Seite, gefolgt von einem langen niedrigen Abschnitt, zeigt einige anspruchsvollen Stunden an, aber sagt Ihnen nicht, wann sie auftreten.

Zurück zu **Woche** Sie werden in der durchschnittlichen Woche gefunden. Vergleichen **Zwischen 8 und 18 Uhr** und **Wochenenden und Feiertage** mit den angegebenen Öffnungszeiten. Diese Aktien können überlappen. Am Samstag bei 10:00 gehört beide. Wenn der Site nur in der Nacht funktioniert und das Diagramm um Mitternacht aufsteht, überprüfen Sie das Profil und die Zeitzone, bevor Sie auf die Balance gehen.
