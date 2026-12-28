<a id="5-bilancio-ed-economia"></a>
# 5. Bilans i ekonomika

W centrum dystrybucyjnym z wschodnie strony ładowarki i zachodnie skrzynki, najwyższy wzór węzłów może nadal pozostawić poranny start-up przewoźnika zależny od sieci. Zacznij od wariantów bez magazynu lub limitu eksportu. Spójrz na produkcję z wybraną pogodą, sprawdź zmiany poniżej [Zużycie](4-consumi.md) i otwierają **Bilans i ekonomika** z Ctrl+5. Po każdej zmianie wybierz **Oblicz** Sprawdź wariant, źródło i obliczone podsumowanie roślin przed porównaniem liczb.

<a id="autoconsumo"></a>
## Autokonsumpcja

Ten numer odpowiada na pytanie producenta. Ile energii wytwarzane osiąga ładunki lokalne, bezpośrednio lub z akumulatora? Bez przechowywania, godzina z 6 kWh produkcji i 2 kWh popytu daje 2 kWh lokalnego użytku i 4 kWh eksportu. Jeśli następna godzina nie ma słońca ani magazynu i wymaga kolejnych 3 kWh, sieć dostarcza te 3 kWh. Samodzielna konsumpcja w ciągu dwóch godzin wynosi 2 z 6, około 33%. Niech dwa miesiące popytu na pokolenie ukryłyby tę wymianę.

w **Bilans**Zacznij od miesięcznego spadku produkcji. Przy przechowywaniu, samodzielnie zużyte segment baru reprezentuje bezpośrednie wykorzystanie i **Do baterii** reprezentuje ładowanie. Procent tile liczy energię faktycznie zwrócona do ładunków oprócz bezpośredniego użytkowania. Dodanie zarówno ładowania, jak i wyładowania jako użytecznej energii liczy się dwa razy tyle samo energii.

<a id="autosufficienza"></a>
## Autoprodukcja

Z perspektywy użytkownika, 2 kWh dostarczone w przykładanym przykładzie pokrywa 40% popytu 5 kWh. W drugiej **Bilans** rozpad, dodać bezpośrednie dostawy, wyładowanie akumulatora i importowanie sieci na każdy miesiąc. Wartość ta powinna odpowiadać miesięcznemu zużyciu. Jeśli samodzielna konsumpcja jest wysoka, ale samoszczędność jest niska, sprawdź rozszerzenie na nieużywane placówki dachowe. Jeśli już eksportujesz ciężko, ale kupuj energię wieczorem, spróbuj późniejszej generacji profilu lub zmienić zapotrzebowanie przed rozmiarem magazynu.

w **Rok**Każda kolumna reprezentuje jeden dzień, a każda kolejka godzinę energii wykorzystywanej na miejscu. Czytaj światło i ciemne obszary przeciwko skalie wykresu. Aby interpretować weekend lull, porównaj ten sam okres w **Konsumpcja > Rok**. Jeśli zapotrzebowanie na chłodzenie trwa, ale podaż słoneczna zniknie, sprawdź rejestr godzinowy. Jeśli popyt również spada, operacja lokalizacji jest ograniczona.

<a id="imporre-un-limite-allo-scambio"></a>
### Ustawienie limitu eksportu

W gospodarce nieruchomości pod **Zainjektowana energia**rozróżniają **bez limitu** Z zerowej w **Limit eksportu**. Zero zapobiega wszystkim eksportowom. Wprowadź limit w kW, odtwarzaj i szukaj skróconego kWh w szczegółach. W 6 kWh powyżej, bez baterii i z limitem 1 kW, 2 kWh są używane, 1 eksportowane i 3 wycięte. Produkcja pozostaje 6 kWh. Włącz skrócenie obok segmentów pasów, aby uzgodnić całkowity.

Limit obowiązuje po bezpośrednim użyciu i ładowaniu. Jeśli parkingowy kanopy dostarcza tylko tygodniowe ładowanie, sprawdź letnie niedziele oddzielnie. Akumulator już wypełniony w sobotę nie może wchłaniać nadwyżki na czas nieokreślony. Krok godzinowy wspiera szacunek energii. Transyjne zachowanie i wydajność kontrolera eksportu wymagają oddzielnych danych i kontroli.

<a id="configurare-una-batteria-reale"></a>
### Konfiguracja rzeczywistej baterii

w **Start > Sklep > Konfiguracja**, używać **Wybierz akumulator…**. Zidentyfikuj cały system i jego wykorzystywane energii. W przypadku retrofit z niezależnym konwerterem wybierz akumulator AC i baterię określoną do tego zastosowania. W przypadku połączenia DC wybierz hybrydowy inwerter projektu pod **Falownik magazynowy**. Jeśli oczekiwana jednostka jest zagubiona, sprawdź najpierw warianty zainstalowane w wariantzie.

Wprowadź numer **Kompletny system akumulatorów w konfiguracji równoległej**. Dwa systemy z 5 kWh do użytku, każda dostarcza 10 kWh, jeśli parowanie to pozwala. Nie wprowadź liczby modułów wewnętrznych w jednym systemie. Udostępniony konwerter może ograniczyć moc nawet w miarę zwiększenia pojemności. Efektywność musi obejmować pełną podróż AC, albo wyraźnie określona na tej podstawie w arkuszu danych lub wprowadzona przez projektanta. Jedynie efektywność wyładowania jest niewystarczająca.

Przeczytaj wynik przed aplikacją. Dla **Niekompatybilna konfiguracja**, poprawienie połączenia, modelu lub ilości. Dla **Nieznana kompatybilność**Szukaj dowodów, które obejmują dokładne modele, nawet w jednym znaku. Dokonane pary mogą nadal brakować ograniczeń napięcia, prądu, ładowania lub wyładowania lub dopuszczonej ilości. Jeśli obliczenia się zatrzymują, dostarczają udokumentowane dane lub zwracają się do przypadku bez przechowywania. Po wymianie baterii należy zastąpić hybrydowy inwerter. Użyj **Usuń magazynowanie** Wymień projekt z tego dialogu.

Wybierz **Zastosuj konfigurację magazynowania** Sprawdź model, **Ile sztuk** i zainstalowane koszty na użytecznym kWh poniżej **Równowaga i gospodarka > magazynowanie**. Możesz również ponownie otworzyć katalog lub wybrać **Brak akumulatora** Tutaj . Jeśli zmienisz ilość, odtworz granice w zakładzie. Po komputerze porównaj pojemność i energię dostarczoną do ładunków w podsumowaniu. Kapacytet mierzy, ile można przechowywać jednocześnie. Drugie dane dodają zwrotów w ciągu roku.

<a id="controllare-il-ciclo-giornaliero"></a>
### Sprawdź cykl dzienny

Rozpoczęcie rozliczenia rozpoczyna się od pustego przechowywania. Obciąża on nadwyżkę PV i zwolnienia z reszty popytu w granicach mocy i pojemności. Jako sprawdzenie, w pełnym cyklu 4 kWh wprowadzony w 90% efektywność okrągłego podróży może zwrócić 3.6 kWh pod warunkiem wystarczającej zapotrzebowania i czasu. Pozwolenie na przechowywanie energii w trakcie okresu. Porównaj przypadki z tego samego stanu początkowego i sprawdź pierwsze godziny aktywne w rejestrze.

Program wykorzystuje produkcję AC i stosuje równowartość wydajności obrotowej raz, nawet przy podłączeniu DC. Nie daje kredytu na odzyskanie klapy inverterowej. Wynik nie reprezentuje arbitrażu taryfowego, nakładania przez noc sieci lub autonomii kopii zapasowej. Jeśli przechowywanie przyczynia się niewiele, najpierw sprawdź nadmiar godzin, a następnie kolejną zapotrzebowanie na sieć. Szkoła zamknięta przez kilka tygodni może brakować drugiego warunku.

<a id="il-primo-anno"></a>
## Pierwszy rok

Otwórz **Faktura** i porównać kolumny z i bez systemu miesiąc po miesiącu. Obliczanie obejmuje zmienną część w cenach wprowadzonych. Unikanie 100 kWh przy €0.25/kWh oszczędza €25. Sprzedaż 40 kWh za €0.10/kWh w tym samym okresie zarabia oddzielny €4. Nie odciąć go ponownie z kolumny z systemem. Podsumuj różnice miesięczne i porównaj je z **Oszczędność, pierwszy rok**Pozwalając na okrągłość.

<a id="simulare-una-comunità-energetica"></a>
### Modeliwanie społeczności energetycznej

W ramach włoskiego profilu, utrzymaj wariant bazowy i umożliwiaj **System znajduje się w społeczności (CER)** W drugiej części. Wprowadź podzielony odsetek, oczekiwany cenę strefową w €/MWh, TRASE w €/kWh i odsetek dotacji kapitałowych. Sprawdź obszar podany z adresu lub wybierz wyspy i wyspy wyraźnie na północ, środek lub południe. w **Sposób obliczania**Sprawdź strefę, taryfę i zachętę oddzielnie od sprzedaży.

Z 1,000 kWh eksportowane, udział 60% daje 600 kWh z modelowanej podzielonej energii. Szacunek dotyczy procent rocznych eksportu bez restrukturyzacji przywozu godzinowego innych członków. Ograniczenie eksportu lub przechowywania może zmniejszyć tę bazę. Model stosuje taryfę premium i składnik TRASE do podzielonej energii w ciągu pierwszych dwudziestu lat analizy. Grantu wpływa dopasowanie taryfowe i nie jest automatycznie odliczane z inwestycji. Dokumenty kwalifikujące się i podstawy przypuszczeń oddzielnie.

<a id="valore-attuale-netto"></a>
## Wartość obliczeniowa netto

Pod **Parametry finansowe** ustaw termin, stopę zniżki, wzrost cen energii, wzrost kosztów bieżących i degradacja modułu. Włoski profil zaczyna się od 25 lat, z 4% zniżką i 2% rocznym wzrostem dla obu serii. Minus one dla degradacji wymaga wartości arkusza danych. W przypadku braku, obliczenie wykorzystuje 0.4% rocznie. Wskaźnik produkcji zmniejsza się o dwa lata. Trzymaj je oddzielone od początkowej degradacji wywołanej światłem.

W wartości obecnej netto (NPV) początkowe wydatki liczą w całości. W 4%, netto dochód w wysokości 104 € rocznie od teraz jest wart 100 € dzisiaj. Program obniża zniżki i odciąga początkowy wydajność. Pozytywny NPV wskazuje na nadwyżkę pod wymienionymi przypuszczeniach. Aby przetestować zależność od wzrostu cen, podwoić projekt i ustawić wzrost cen do zerowej, pozostawiając wszystko inne niezmienione. Sprawdź różnicę w NPV wraz z energią w kWh, która powinna pozostać niezmieniona w tym badaniu.

<a id="il-rendimento"></a>
## Zwrot

Pod **Koszty inwestycyjne i eksploatacyjne** Wybierz między kosztem klucza obrotowego na kWp a całkowitą cytatą. Pozytywny łącznik ma pierwszeństwo i jest założony, że zawiera baterię. Bez łącznej ilości, wziąć na przykład 10 kWp w wysokości € 1,300/kWp plus 5 użytecznych kWh w wysokości € 650/kWh. i The **Inwestycja** Płyta powinna wyświetlać €16,250. Z całkowitą kwotą 15,000 powinien on wyświetlać €15,000. Po usunięciu magazynu, aktualizuj również całkowitą kwotę.

W włoskim profilu koszty bieżące zaczynają się od 20 €/kWp rocznie. Inwerter zamienny deficyty do roku 12 w wysokości 150 €/kW energii AC. Ustaw rok i koszt z cytatu lub użyj roku zero, aby wykluczyć wydarzenie. Z 8 kW AC, szukaj zastąpienia 1,200 w wybranym roku. Opcjonalne **Ulga podatkowa na 10 lat** Podzielamy określony odsetek inwestycji na dziesięć równych instalacji. Wprowadź ją tylko jako udokumentowaną przypuszczenie.

w **Rok po roku** Szukaj odwrotu w przepływie gotówki netto, gdy inwerter jest zastąpiony i efekt odliczeń kończy. w **Przepływ pieniężny**Zobacz, gdzie kumulacyjny przepływ gotówki odzyskuje inwestycję. Rozróżnić zwrot płatności od zwrotu płatności z rabatem w szczegółach. Jeśli odzysk spada poza okres studiów, zgłaszać go jako taki. Przez dłuższy czas analizy zmienia się założenie gospodarcze.

i The **Wewnętrzna stopa zwrotu** Jest to prędkość, która sprawia, że NPV jest zero. Jeśli program nie może go ustalić, sprawdź oznaki przepływów pieniężnych i użyj NPV w określonej stawce. **Uśredniony koszt** podzielają obecną wartość inwestycji, operacji i zastępowania przez produkcję z rabatem. Obejmuje wszystkie pokolenia, w tym energię, która nie przeniesie żadnych zakupów. Z ograniczonymi eksportacjami sprawdź również skrócenie i rzeczywiste oszczędności.

<a id="prezzi"></a>
## Ceny

Pod **Energia kupiona** wprowadzanie unikanych kosztów zmiennych dla F1, F2 i F3, w tym obowiązujących opłat. Wypłacamy stałe opłaty, które pozostają nawet bez przywozu. W przypadku płaskiego taryfy wchodzi ta sama wartość trzykrotnie. Pod **Zainjektowana energia** Wprowadź wartość sprzedaży na kWh. Cena 100/MWh wynosi €0.10/kWh. Jeśli sprzedaż nieoczekiwanie dominuje NPV, sprawdź tę konwersję najpierw.

Początkowe ceny Włoch w wysokości €0.25/kWh na zakupy i €0.10/kWh na sprzedaż są wskazujące. Wskaźnik pozostałych deficytów w **Sposób obliczania** i **Weryfikacja**. W przypadku warsztatów z wieczornym przeniesieniem, zmień tylko F2 i sprawdź, czy zmiana oszczędności odzwierciedla kWh faktycznie dostarczany w tej grupie. Wyładowanie baterii w nocy unika zakupów w cenie godziny wyładowania.

<a id="dalle-curve-di-taglia-alle-varianti"></a>
## Od rozmiarów do wariantów

Otwórz **Rozmiar**. Porównaj samodzielną konsumpcję i samodzielną wystarczającą ilość, gdy zmienia się kWp, a następnie przeczytaj NPV w tej samej pozycji horyzontalnej. Wskaźnik wskazuje na obecny design. Skala rozciąga generację, oceniane mocy i wszelkie całkowite cytaty proporcjonalnie. Utrzymuje konfigurację ładunku i magazynu. Drugi północny dach z wysokim parapetem będzie miał inny profil. Przed przyjęciem maksymalnego wykresu, wyciągnij ten dach w wersji i odtworzyć odcienie.

Pod **Magazyn** Porównaj samodzielność i NPV w stosunku do zdolności. Kurwy te badają generyczne akumulatory o mocy w kW równej połowie ich pojemności w kWh, 90% wydajności obrotowych i określonej koszty jednostki. Dla całkowitej kwoty porównanie zastępuje pierwotną baterię, szacując jej koszt w tej samej cenie jednostkowej. Jeśli pokrywa płytki i NPV spada między 5 a 10 kWh, sprawdź mniejszy model komercyjny i jego rzeczywistej mocy.

<a id="confrontare-due-progetti-realizzabili"></a>
### Porównanie dwóch konstrukcji

Wybierz **Nowe wersje z tej wersji...** Ctrl+Shift+N). W opcji podać jasne nazwy, takie jak „Wschodnie łupież bez przechowywania” i „Wschodnie łupież z przechowywania”. Możesz zmienić aktywną wersję z menu. Wybierz jeden do edycji w barze. Miejsce, budynki, przeszkody i konsumpcja są dzielone. Podziemia, sprzęt, połączenia, straty i ekonomia wyróżniają opcje. Użyj oddzielnych przeglądów, aby porównać różne geometry budowlane lub wzory przemiany.

bieg **Warianty > Porównaj warianty ...** Ctrl+Shift+C). Czekaj na każdą kolumnę, aby zakończyć komputer. Jeśli błąd zastępuje wartości, powróć do tej warianty i naprawić przyczynę. Porównaj pojemność, zyski i odbiór najpierw, a następnie pokrycie, inwestycje, NPV i zwrot. Najlepsza wartość każdego rzędu może należeć do innego projektu. Kopiuj tabelę i zapisuj datę pogody, profil ładowania i cytaty. Aby usunąć jedną z wersji, przejdź do drugiej najpierw i sprawdź nazwę, która ma zostać usunięta.
