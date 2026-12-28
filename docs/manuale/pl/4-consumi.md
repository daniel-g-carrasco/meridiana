<a id="4-consumi"></a>
# 4. Zużycie

Ile energii będzie wykorzystywać warsztat podczas generowania układu dachowego? Dwa witryny korzystające z 12,000 kWh rocznie mogą dać bardzo różne odpowiedzi. Jeden pracuje od poniedziałku do piątku, drugi prowadzi zimne sklepy przez całą noc. Przed rozmiarem systemu ustal, kiedy strona przyciąga moc i sprawdź, czy symulacja odzwierciedla godziny zamknięcia.

<a id="da-dove-vengono"></a>
## Skąd pochodzi

Otwórz **Zużycie** Ctrl+4 i wybierz **Podstawa**. Wykorzystaj fakturę, aby zidentyfikować punkt dostawy. Wejdź do **Kod POD**Wybierz **Zasilanie** z Domowego, Inne zastosowania przy niskim napięciu i średnim napięciu, a następnie **Moc umowna** w kw. Jeśli kod jest oznaczony, sprawdź sekwencję IT, trzy cyfry, E i osiem cyfr. To sprawdza format. Wprowadzanie kodu nie otrzymuje czytania metrów.

Określ granicę obciążenia. Jeśli dach dostarcza tylko warsztat, zostaw oddzielny metr biurowy. W przypadku gdy generator jest już w pracy, importowanie sieci może pominąć popyt spełniony na miejscu. Rekonstruuj zapotrzebowanie na interwale dopasowania z dostępnych rekordów przed modyfikacją zastępstwa. Jeśli masz tylko importowane czytania, zidentyfikuj dokładnie, jakie obciążenie modelujesz.

<a id="scegliere-la-base-e-conservare-le-misure"></a>
### Wybór bazy i utrzymanie czytania

Użyj czytania, jeśli obejmują reprezentatywne operacje, miesięczne rachunki, jeśli znasz sezonowy wzór, lub roczne zespoły, jeśli wszystko, co masz, to spadek taryf. W jednym sumie można zbadać kilka plausywnych harmonogramów. Zapisz okres i odróżnij rzeczywiste czytania od szacunków i dostosowania. Dodanie dwunastu faktur z datami przepływu liczy część obciążenia dwa razy.

Zapisz przegląd przed zmianą podstawy. Przełączanie się z pomiarowej kurwy usuwa czytania z obliczeń i bieżących danych. Powrót do rocznego całkowitego wyczyści się z najgorszych rozpadów. Nie wprowadź zmiany natychmiast, aby je odzyskać, lub ponownie otworzyć przegląd lub ponownie importować oryginalny plik. Warianty w tym samym projekcie dzielą dane o konsumpcji.

<a id="dal-totale-annuo-a-una-settimana-di-lavoro"></a>
### Od tygodnia roboczego do tygodnia roboczego

Wybierz **Roczny łączny**, wprowadź 12,000 pod **Roczne zużycie** Wybierz A **Typowy profil**. Z **biuro**, sprawdź **Tydzień** Różnica między tygodniowym popołudniem a niedzielą. Switch do **stałe** Nie zmieniając całkowitej liczby i odliczając. Średnia ładunek pozostaje około 1.37 kW, lub 12,000 kWh podzielony przez 8,760 godzin. W drugim przypadku kurwa długości staje się horyzontalna. Jeśli całkowita zmiana również, sprawdź, czy pole jest nadal ustawione do automatycznego.

W przypadku domu, odróżniać zajęcia w ciągu dnia od nieobecności w godzinach pracy. Dla branży porównaj jeden dzień tygodniowy, dwa zmiany, w tym sobotnia poranka i ciągły ruch. Sklepy, szkoły i hotele mają każdy swój własny profil. Wagi kształtu godziny, dni i miesięcy są różne. Nawet jeśli łączna kwota pochodzi z rachunku, wynikający szczyt godziny jest nadal szacunkiem.

W ramach włoskiego profilu zero w rocznym polu nazywa automatyczną szacunek. Do 20 kWp program przejmie dom. Nad tą wielkością przewiduje jednorazowy biznes z popytem opartym na produkcji, gdzie jest dostępna, lub szacowany z pojemności systemu. Jest to modelowanie konwencji. W przypadku magazynu podobna roczna produkcja i konsumpcja mogą być zatem konsekwencją samej szacunku. Sprawdź wyjaśnienie poniżej pola i źródła przed wyciągnięciem wniosków na temat operacji witryny.

<a id="ripartire-le-bollette-senza-perdere-la-stagionalità"></a>
### Zachowanie sezonowej zapotrzebowania przy włożeniu rachunków

Pod **Roczny, według stref**Spróbuj 6,000 kWh dla F1, 4,000 dla F2 i 2,000 dla F3. Wybierz **Oblicz**, sprawdź całkowity 12,000 kWh i porównaj trzy sumy w **Miesiące** Z stołu . Zmiana profilu przekazuje energię w każdym pasku, zachowując jednocześnie wszystkie trzy sumy energii. Zespół pozostawiony na zerie wraz z dwoma zakończonymi zespołami nie przyczynia się do niczym. Zdobądź brakującą czytanie przed przyjęciem podziału.

Jeśli warsztat zakończy się w sierpniu, przełącz się na **Miesięcznie i według stref (rachunki)**. Sieć może początkowo zawierać okrągłe liczby z wcześniej obliczonego obciążenia. Zastąpić je wszystkie, miesiąc z rzędu, potwierdzając każdą komórkę. Porównaj trzy komórki sierpnia wraz z konsumpcją stałą, a następnie dwanaście kolejek z rocznym raportem. Wskaźnik zachowuje teraz każdy miesiąc i kombinację zespołu. Profil nadal określa, jakie godziny w każdej kombinacji liczą na te kWh.

<a id="preparare-il-csv-del-contatore"></a>
### Przygotowanie metru CSV

Praca na kopii z jednym rzędu nagłówków i jednym punktem pomiaru. Wprowadź dzień przed miesiącem i użyj godziny rozpoczęcia każdego intervalu. Jeśli dostawca wskaże czytania na koniec przerw, przesuń każde czytanie do jego początku, w tym do północy czytania. Utrzymuj oryginał, aby sprawdzić granice dnia. Czytelnik rozpoznaje taby, kommy i półkolony. W przypadku dziesięciokimalnej kommy użyj jednego z dwóch innych delimetrów.

**Jeden wiersz na przedział.** Utrzymuj datę i czas razem lub w dwóch kolumnach, a także jedną kolumnę wartości. Na przykład, z tytułem `Data,Ora,kW`i kolejki `15/01/2025,08:15,4` Średnia wartość wynosi 4 kW. Usuń konty, sumy, energię reakcyjną i eksporty z kopii. Czytelnik może traktować ostatnią kolumnę numeryczną jako czytanie i łączyć inne pola z datą. Tylko całkowita liczba nie może zidentyfikować właściwej kolumny.

**Jedna kolejka dziennie.** Utrzymuj datę, a następnie 24, 48 lub 96 kolumn liczbowych w kolejności, przez godziny, pół godziny lub kwartały godzin, od południa. Usuń dzienną kolumnę całkowitą. Sprawdź, czy liczba czytania jest spójna. W dniach z częstym czasem, preferuj indywidualne linie interfejsu z wyraźnymi offsetami UTC.

<a id="importare-e-controllare-le-unità"></a>
### Jednostki importowe i sprawdzające

Wybierz **Pomiary (CSV)**. Przed wyborem **Importuj CSV…**, ustawienie **energia na przedział (kWh)** lub **średnia moc (kW)**. Możesz również otworzyć piksel plików **Krzywa** lub **Komputer > Importowanie kurwy obciążenia ...**. Sprawdź liczbę przywożonych wartości i oblicz rok. Liczba odnosi się do uznanych czytania, które mogą liczyć wyniki godzin.

Cztery kolejne kwadraty średnio 4 kW, każdy reprezentuje 1 kWh około, lub 4 kWh w sumie. Jeśli godzina pokazuje 16 kWh, prawdopodobnie czytasz kW jako kWh. Jeśli w pliku pojawiły się cztery odczyty o 1 kWh, wybór kW dałby tylko 1 kWh w sumie. Napraw jednostkę i znowu importować. W kolejkach z czasem program konwertuje moc za pomocą średniego spaceru między odrębnymi chwilami. Standardyzuj dane najpierw, jeśli częstotliwość próbki się zmienia.

<a id="verificare-calendario-e-lacune"></a>
### Sprawdź kalendarz i brakuje czytania

Czytania w tym samym czasie są dodawane razem. Podwójne rzędy mogą wzbudzać popyt, podczas gdy brakuje kwartału może go zmniejszyć bez opuszczania brakującej godziny. Sprawdź duplikaty, negatywne znaki, luky i zmiany skal przed importowaniem. Jeśli nie znaleziono ważnych par, sprawdź nagłówek, delimiter, datę i dziesięciokrotny oddzielnik na zwykłej kolejce i jeden z wartościami frakcyjnymi.

Gdy zegarek wraca, dwa lokalne czytania o godzinie 02:00 mogą stanowić różne chwile. Czasowe wyświetlacze, takie jak `2025-10-26T02:00:00+02:00` i `2025-10-26T02:00:00+01:00` Niech program ich odróżnia. Bez opóźnień mogą być zagubione niejasne godziny, a nieistniejące godziny wiosny mogą się ruszać w przód. Tylko spadek w kalendarzu jest niewystarczającym dowodem na zamknięcie.

Mapa obliczeń przedstawia dni w roku odniesienia, biorąc pod uwagę blisko każdego daty na ten sam dzień tygodnia. Odrzuca zakrzywkę, jeśli po zharmonizowaniu brakuje ponad 20% godzin. W tym granicy interpoluje luky i może rozszerzać wartości na końcówkach. Ta tolerancja nie daje gwarancji jakości danych. Jeśli brakuje szczytu, odzyskaj ten okres lub użyj rachunków i ujawnij przybliżenie.

<a id="ricostruire-il-carico-di-un-sito-misto"></a>
### Rekonstrukcja popytu na mieszanym miejscu użytkowania

Zastanów się nad pokrytym rynkiem z nieustannie prowadzonymi sklepami zimnymi i kanopami PV nad basenami. Jeśli chłodzenie i ładowanie dzielą się metrem, sprawdź, czy główna kurwa metrów zawiera już ładowarki przed dodaniem czytania. W kwartale z 6 kWh na głównym metrze, w tym 2 na ładowarkach, zużycie miejsca jest nadal 6 kWh. Dodanie ich ponownie zwiększy to do 8 kWh dokładnie wtedy, gdy chcesz ocenić pokrycie słoneczne.

Aby modelować nowe ładowarki, przygotuj oddzielną serię wzrostów prognozy poza programem, dostosuj je do interfejsów pomiarowych i wprowadź kwotę do oddzielnej przeglądu. w **Tydzień** Sprawdź wzrost, gdy pojazdy wracają, a następnie sprawdź, czy nadnocna opłata bazowa jest niezmieniona, jeśli ładowanie kończy się w ciągu dnia. Jeśli popyt wzrasta również w niedziele, kiedy pojazdy są z dala, sprawdź kalendarz używany do budowy serii.

W szkole z wykończonym dachem i wieczornym salą sportową, sala może pozostać otwarta, gdy pokoje klasowe są zamknięte. Porównaj profil szkoły z pasami taryfowymi w miesiącu urlopowym i miesiącu nauczania. Jeśli wieczorne korzystanie jest znaczne, należy przynajmniej zachować miesięczne rachunki i stwierdzić, że godziny szkolenia pozostają szacowane. Decydując, czy zachodnia placa służy tej obciążeniu, wymagają czytania, które odróżniają późny popołudnie od wieczoru.

<a id="i-risultati"></a>
## Wyniki

w **Sposób obliczania**Zidentyfikuj faktycznie wykorzystywane podstawy. Jeśli syntetyczny profil nadal pojawia się, gdy oczekujesz czytania, sprawdź, czy import jest gotowy i że nie zmieniłeś trybów. Dla wspólnej kontroli i kopii poleceń zobacz [Charty](3-producibilita.md#leggere-e-conservare-un-grafico).

<a id="consumo-allanno"></a>
### Spożycie rocznie

Porównaj tablicę z deklaracją podaży i **Miesiące** z indywidualnymi rachunkami. W przypadku danych mierzonych należy również zbadać różnice wynikające z mapowania kalendarza. w **Rok**Każda kolumna jest dniem, a każda kolejka godziną. Silna linia horyzontalna sugeruje powtarzające się użycie. Zaznaczono, że kolumna jest oddzielna i sprawdza czytania tego dnia. **Typowy dzień** Średnia na godzinę i miesiąc, rozluźniając te wyjątki.

W każdym dniu w 24 kolejkach, **Rok** Matryca średnia powtarzająca się godzina jesieni i interpoluje brakującą godzinę wiosną od sąsiadów. Roczna matryca energii wykorzystywanej na miejscu jest zgodna z tą samą konwencją. Aby uzgodnić całkowitymi liczby, użyj serii godzinowej z offsetami UTC i unikać sumowania komórek mapowych.

<a id="le-fasce"></a>
### Zespół

W kalendarzu włoskim, **F1** Obejmuje dni robocze od poniedziałku do piątku od 08:00 do, ale z wyjątkiem 19:00. **F2** obejmuje od 07:00 do 08:00 i od 19:00 do 23:00 w tych dniach oraz od 07:00 do 23:00 w soboty. W niedzielę, w niedzielę i w święta publiczne, w **F3**. Kontrola rozpoczyna się o godz. 07:00 i 08:00 w zwykłym wtorku. Różnica dotyczy oszczędności, gdy [Ceny](5-bilancio.md#prezzi) różni się.

<a id="la-forma-dei-consumi"></a>
### Kształt spożycia

Odczytaj **Najwyższa godzina** Najwyższy czas oznacza siłę. Krótki start-up może przekroczyć. **Podstawowe obciążenie** Jest to piąty procentyl, poziom spełniony lub przekroczony przez około 95% godzin. Średnia obciążenie 2 kW i szczyt 8 kW daje **Korzystny współczynnik** z 25 proc. **Czas trwania** Zaczyna się od czasu spadku ładunku. Powyższy punkt po lewej, a następnie długi niski punkt wskazuje na kilka wymagających godzin, ale nie mówi, kiedy się pojawiają.

Powrót do **Tydzień** Znajdują się one w przeciętnym tygodniu. Porównaj **Między 8 a 18** i **Weekendy i święta** z ustalonymi godzinami otwarcia. Te akcje mogą się przekroczyć. W sobotę o godzinie 10:00 należy do obu. Jeśli strona działa tylko w nocy, a wykres wzrasta o południu, sprawdź profil i strefę czasową przed przejściem do równowagi.
