<a id="3-producibilità"></a>
# 3. Produkcja

Niezamknięty dach, płaski dach z wyciągniętym paskiem i kanopy obok budynku mogą mieć taką samą moc oceny. Różnią się w tym, kiedy otrzymują światło słoneczne, jak gorąca ich komórka biega i jak cienie poruszają się przez paski. Aby wyjaśnić różnicę w produkcji, zachować wariant bazowy i zmienić jeden stan naraz.

Otwórz **Produkcja** z Ctrl+3. W nieruchomościach, przegląd arany przez orientację, chłodzenie, inverterów i strat. Sprawdź pogoda, a następnie wybierz **Oblicz** Wystarczy naciśnij F5. Śledź postępy w barze statusu. Po zakończeniu, sprawdź obliczone podsumowanie roślin i **Źródło**. Jeśli edycja sprawia, że wyniki są przestarzałe, dowolne liczby nadal widoczne opisują poprzednie bieżące. Jeśli wystąpi błąd, przeczytaj szczegóły i rozwiąż przyczynę przed ich zapisaniem.

<a id="collegamento-dei-moduli"></a>
## Moduł połączenia

Zacznij od liczby poniżej **Arry**. Dla każdej orientacji porównaj liczenie modułów, kWp, tilt i azimuth z rozkładem. Dwa placówki dachu mogą dać dwa oddzielne wkłady. Wschodnie-zachodnie układ na jednym dachu może zrobić to samo. Jeśli spodziewasz się dwóch kierunków i widzisz tylko jedną, sprawdź rozkład i orientację w **Instalacja** Przed zmianą współczynnika straty.

Następnie porównaj moduły połączone z modułami umieszczonymi. Tylko moduły w łańcuchu połączone z wejściem inwertera obecnego w projekcie generują energię. Bez modułów nie ma żadnego sposobu na obliczenie. W przypadku modułów, ale bez połączenia, produkcja jest zero. Porównanie PVGIS uwzględnia również połączenia. Moduł poza łańcuchem pozostaje na planie, przyczynia się do zainstalowanej zdolności DC i może wyrzucić cienie.

Jeśli dodasz kolejkę poza światłem dachowym, wybierz **Przejdź do instalacji** Znajdują się one w modułach nieprzekazanych. Sprawdź inwerter i wejście, wypełnij paski, jeśli konfiguracja to pozwala lub odtworzyć dotknięte połączenie. recenzja **Weryfikacja** Wystarczy naciśnij F5. Jeśli pojemność pozostaje taka sama, podczas liczenia modułów połączonych i wzrostu kWh, wprowadziliście część istniejącego układu do obsługi. Zapisz wszystkie moduły, które zostały umyślnie pozostawione złączone.

<a id="il-meteo-del-sito"></a>
## Pogoda na miejscu

Hover nad **Źródło** powyżej wyników. Przeczytaj pochodzenie i okres oraz, dla EPW, dworzec i odległość. Rozróżnić wybrane dla następnego rzędu pogody z źródła przymocowanego do liczby na wyświetlaczu. Sprawdź także ostatnie **Bilans i ekonomika**i w **Zużycie** gdy zapotrzebowanie jest szacowane z produkcji, w **Instalacja** w warunkach wynikających z roku i w legendzie mapy. Zidentyfikuj syntetyczną pogodę wyraźnie.

Typowy rok łączy godzinne promieniowanie słoneczne, temperaturę i wiatr i może łączyć miesiące z różnych lat. Użyj go do porównania projektów na tej samej podstawie pogody. Wyjaśnienie czytania metrów na konkretny miesiąc zeszłego wymaga również tego miesiąca pogody i rzeczywistych warunków operacyjnych. Nieporozumienie z typowym rokiem nie może jedynie ustalić winy.

<a id="pvgis"></a>
### PVGIS

Sprawdź lokalizację mapy i dostępną wysokość najpierw. Z pozwoleniem, Meridiana może już zwrócić się o dane. Wybierz **Z PVGIS** aby je aktualizować. Wspólne Centrum Badań Komisji Europejskiej zapewnia typowy rok i oddzielnie profil odległego horyzonta. W przypadku tych dwóch zestawów danych program testuje wersję 5.3 i, jeśli to konieczne, 6 beta.

Jeśli rok przychodzi, ale horyzont nie działa, pogoda może nadal być użyteczna. W dolinie, dokładnie sprawdzić źródło horyzontów przed oceną wczesnej porannej produkcji. Tick umożliwia korzystanie z dostępnego profilu. Nie może samodzielnie odbudowywać rzeki. Otwórz **Szczegóły** na pasku stanu, aby odróżnić utrzymanie, problemy z połączenia i brakujące dane. Użyj **Ponów** Wtedy, gdy usługa zostanie ponownie dostępna.

Rok ważny dla witryny pozostaje dostępny w przypadku niepowodzenia aktualizacji. Zdobytych danych pozostaje w cache i są włączone, gdy zapisujesz projekt, umożliwiając offline ponowne obliczenie na innym komputerze. Jeśli przeniesisz stronę, sprawdź, czy nowe dane zostały uzyskane. Program nie ponownie wykorzystuje pogody z starego miejsca na nowy punkt. Pod **Archiwum > Ustawienia > Prywatność** Możesz wyłączyć dostęp do sieci ze względu na pogodę.

<a id="scegliere-una-stazione-e-importare-un-epw"></a>
### Wybór stacji i import EPW

Dla dachu przemysłowego na wybrzeżu porównaj stację i miejsce ekspozycji wiatru, wysokość i odległość od morza. Blisko położona stacja na rzece może być mniej reprezentatywna niż odległa stacja na tym samym wybrzeżu. Utrzymuj racjonalność i przegląd z poprzednią pogodą. Pogoda należy do wspólnej strony, więc sama nowa wersja nie może oddzielić dwóch zestawów danych.

Wybierz **Z EPW…** Wybierz lokalny plik. Importowane obsługuje undo i działa bez zezwolenia sieciowego. Wymaga on pełnego okresu godzinowego od stycznia do grudnia z kolejkami danych 8,760 w porządku kalendarzowym. Jeśli odrzucone, sprawdź nagłówek, częstotliwość, wartości brakujące i dodatkowe dni. Zdobądź spójny plik bez wypełniania luk zerowych. Sprawdź stację, odległość i okres po F5 i ponownie w raporcie. Jeśli brakuje lat źródłowych, utrzymuj tę kwalifikację w kwalifikacji dostawczej.

Horyzont pozostaje oddzielony od EPW. W strefach czasowych jedna przerwa produkcyjna może przekroczyć dwie godziny zużycia. Jeśli 2 kWh przestrzeń równych porcji każdego, równowaga przydziela 1 kWh na każdą godzinę, przyjmując stałą średnią moc w ciągu intervalu. Porównaj przerwy w tym samym czasie podczas sprawdzania rejestru.

<a id="gestire-la-riserva-onebuilding"></a>
### Zarządzanie Fallback OneBuilding

w **Nowy projekt** lub witryny **Właściwości**umożliwia **OneBuilding** Wystarczy wyłączyć Fallback EPW. Opcja zaczyna się od Zaufany projekt wymaga również zezwolenia na PVGIS. Wyłączenie pogody w ustawieniach prywatności w Internecie utrzymuje oba usługi.

Gdy PVGIS nie może dostarczyć roku i witryna brakuje dostępnych danych, program wyszukuje lokalny europejski katalog najbliższej stacji w ciągu 30 km. Ten promień jest ustawieniem programu do wyboru stacji. W wyszukiwarce są używane dokładne koordynacje na komputerze. Zapytanie o archiwum z climate.onebuilding.org ujawnia obszar dworca. Jeśli nie ma odpowiedniej stacji, użyj sprawdzonego lokalnego EPW.

Dzięki pogody w użyciu i umożliwieniu zezwoleń program sprawdza PVGIS ponownie przy ponownym otwarciu i co 30 minut. **Zachowaj EPW** Zachowuje się liczby. **Użyj PVGIS** Zmiana roku i rozpoczęcie recalculation. **Cofnij** Odzyskiwanie poprzednich danych. Przegląd wyboru z **Z PVGIS**. Ręcznie importowany EPW nie powoduje okresowych kontroli.

<a id="interpretare-il-secondo-parere"></a>
### Interpretacja drugiego zdania

Gdy jest dostępny, **PVGIS, druga opinia** Wyświetla wynik PVcalc obok symulacji. Przeczytaj okres wyświetlany na tile, technologii crystSi2025 i średnią 2005-2023 z bazy danych SARAH3. Porównanie wykorzystuje swój własny model i gromadzi straty. Wieloletnie średnie mogą różnić się od typowego roku nawet z identyczną geometrią. Brak reakcji porównawczej nie zniesie lokalnej symulacji.

Jeśli Meridiana daje 10,500 kWh w stosunku do 10,000 kWh, różnica względna do PVGIS wynosi +5%. Użyj **Miesiące** aby go lokalizować. Zima nieporozumienia dla magazynu za wysokim budynkiem sugeruje sprawdzenie cień w niskich kątach słońca. Jednolita różnica wymaga, aby najpierw sprawdzić podłączone zdolności i przypuszczenia straty. Testuje te przewodniki, zmieniając jeden wpis w kopii porównawczej.

<a id="ombre-e-mappa-di-irraggiamento"></a>
## Mroże i mapa słońca

Użyj widoku 3D, aby zidentyfikować obiekt wyrzucający cień, mapę, aby znaleźć jej efekt na odpowiednim planecie i roczne obliczenia, aby kwantyfikować konsekwencję elektryczną. Na tarasie dachowej z schodem, najpierw sprawdź, czy objętość rzeczywiście projektuje się powyżej poziomu dachu. Wyłączanie bez wysokości może utrzymać moduły czyste bez reprezentowania objętości, która interceptuje światło słoneczne.

<a id="seguire-una-giornata-e-leggere-i-piani"></a>
### Po dniu i czytanie samolotów

Na pasku słonecznika widoku 3D otwórz kalendarz od daty, wybierz dzień i przenieść czasowy ślad do początku zmiany. Przeczytaj czas zegarka. Rozpocznij odtwarzanie, zatrzymaj się, gdy cienie osiąga pierwszą kolejkę i porównaj rano i wieczorem. Powtarzamy w zimie i lato z tego samego punktu widzenia. Jeśli słońce jest poniżej horyzonta, to zmienia czas. Przed naprawieniem cienia na nieoczekiwanej stronie sprawdź północ, lokalizację i orientację importowanego modelu.

Na planie lub w 3D, zadzwoń **Widok > Mapa Słońca** z I. Czekaj na przegląd, a następnie szczegółowy wynik. Gdyby legenda mówiła **do aktualizacji**, pozwól, aby przetwarzanie zostało zakończone lub sprawdź pogoda przed czytaniem wartości. Pod **Kolor**Wybierz **Dachy** do badania dostępnych powierzchni przed umieszczeniem lub **Moduły** W celu oceny rzeczywistej lokalizacji. Jeśli moduły nie zostały jeszcze umieszczone, przełącz się z powrotem na dach.

w **Automatycznie** w trybie, w którym moduły odciągają się od dachu, roczna mapa promieniowania daje pierwszeństwo płaszczyźnie modułu. Aby porównać rozkład flush z balastowanym, przeczytaj samolot, jednostkę i źródło w legendzie i przepływaj w tych samych miejscach. Podobne kolory na różnych skalach mogą reprezentować różne wartości.

Na modelu IFC z nieregularnym płyciem, niektóre moduły mogą siedzieć na pomocnym podłogie wsparcia. W sekcji sprawdź wysokość środkowa i wklej relatywnie do importowanego dachu. Jeśli mapy modułu wyświetlają pasek cienia, którego nie można zidentyfikować na dachu, sprawdź, który samolot cienia przekraża i w jakiej wysokości. Popraw geometrii odniesienia w przeglądzie i porównaj te same moduły z nieodmienną pogodą i połączenia.

<a id="scegliere-la-grandezza-da-confrontare"></a>
### Wybierając co porównać

Pod **Pokaż**Wybierz **Strata %** - izolowanie skutków przeszkód w stosunku do tego samego punktu bez ich skutków. Jeśli lokalizacja otrzyma 1,000 kWh/m² i otrzymuje 900, strata wynosi 10%. Nie należy stosować 10% do wydania całej paska. Switch do **kWh/m²** Porównanie rocznej energii słonecznej na każdym samolocie. Łatwo odcieniany teren może nadal otrzymywać mniej energii niż lepszy zorientowany.

Z **Godzin słonecznych**Wybierz 21 grudnia, 21 czerwca lub referencję equinox 20 marca. Porównaj krawędź obok parapetu z centrum pola. Czas trwania dostępu słonecznego opisuje obrzęk geometryczny w wybranym dniu. Dwie godziny słonecznego nie dostarczają tej samej energii jak dwie godziny w pobliżu południa. Powrót do rocznej promieniowania i ponowne obliczenie wariantów przed dokonaniem ostatecznego wyboru.

<a id="separare-orizzonte-ostacoli-e-file"></a>
### Oddzielający horyzont, przeszkody i kolejki

w **Straty** Zapisz ustawienia dla **Cieniowanie dalekiego horyzontu** i **Cieniowanie przeszkód sceny**. W opcji diagnostycznej wyłącz tylko ten ostatni, odtwarzaj i rejestruj różnicę kWh. Zacznij od tego, zanim przetestujesz horyzont. Pierwszy test obejmuje takie obiekty jak parapety, struktury dachu i sąsiednie budynki, drugi odległy profil terenu. Rury mogą nadal się wzajemnie odświeżać z niepełnosprawnymi przeszkodami.

Dla wykończonych linii podłogowych porównaj dwa pola z tym samym modelem wykończeniowym i modułem. Sprawdź, czy szerokie przestrzenie kosztuje całą kolejkę. Na dachu wschodnie-zachodniej sprawdza obie kierunki w przeciwieństwie do dnia. W przypadku kanopy przechodzonej diagonalnie przez cienie wieży, porównaj dwa układy pasków z tymi samymi modułami. Obszar ciemny może pozostać identyczny, podczas gdy zmiana utraty energii elektrycznej. Zawsze sprawdź, czy przeglądane połączenia są możliwe.

<a id="i-risultati"></a>
## Wyniki

Przeczytaj cztery główne liczby razem. Podczas porównania dwóch układów na tym samym budynku, również rejestrować podłączone moduły, daty pogody, straty i moc AC. To oddziela wyższy wynik na kWp od efektu instalacji więcej modułów.

<a id="energia-allanno"></a>
### Energia rocznie

Tile pokazuje typowo roczną energię AC w kWh na metrze po symulowanych stratach. To jest punkt wyjścia dla równowagi. Sprzedaż wciąż zależy od granic popytu, magazynu i eksportu. w **Miesiące**Sprawdź, czy miesięczne energii dodają do całkowitej w obiegu. **Typowy dzień** Zamiast tego pokazuje średnią mocy na godzinę i miesiąc. Wyższa poranna kurwa może wyjaśnić preferencję piekarnika dla północy wschodniej.

<a id="producibilità-specifica"></a>
### Uzysk jednostkowy

Podziel roczną energię według oceny kWp. Z 12,000 kWh i 10 kWp otrzymasz 1,200 kWh/kWp. Wariant 9 kWp produkujący 11,250 kWh osiąga 1,250 kWh/kWp, ale dostarcza 750 kWh mniej rocznie. Jeśli rozszerzasz zakres kolejności, porównaj całkowitą energię i samodzielną konsumpcję przed wyborem drugiej opcji.

<a id="indice-di-prestazione"></a>
### stosunek wydajności

PR porównuje konkretny wynik z incydentową energią słoneczną na samolocie modułowym, wagi z możliwością rozładowania. Z 1,200 kWh/kWp i 1,500 kWh/m² na pokładzie samolotu w odniesieniu do 1 kW/m², stosunek jest 0.80 lub 80%. W przypadku wielokrotnych orientacji użyj kwoty wagi **Sposób obliczania**. Dane o stacji horyzontalnej lub jedna wartość dachu dałyby różne denominatory.

<a id="potenza"></a>
### Moc

Czytaj moduł kWp w standardowych warunkach testowych (STC), inwerter AC kW i stosunek DC/AC. Z 10 kWp na 8 kW AC stosunek jest 1.25. Aby kwantyfikować klipy, szukaj straty nadmiernej obciążenia i indywidualnych danych inwertera. Średnia miesięczna w ciągu danej godziny może ukryć kilka godzin, gdy jeden inverter jest nasycony, a drugi biega poniżej pojemności.

<a id="leggere-e-conservare-un-grafico"></a>
### Czytanie i oszczędzanie mapy

Przejdź przez pasek, punkt lub komórkę, aby przeczytać jej kategorię, serię i wartość. W kilku serii kliknij wpis legendy, aby go ukryć i kliknij ponownie, aby go odzyskać. W podzielonej tabie nagłówek przełącz się z **Wykres** do **Tabela** do odczytu wartości z boku na boku i kopiowania wybranych kolejek. Sprawdź, czy kolumny reprezentują energię, średnie lub procenty przed dodaniem.

Na długich skrzyżowaniach, takich jak **Czas trwania** w zużyciu, użyj koła nad punktem zainteresowania lub wyciągnij lewym przyciskiem, aby zoom do zakresu. Wejdź przyciskem środkowym do panu i kliknij dwukrotnie lub wybierz **Pokaż wszystko** Wymień zakres odnowienia. Na wykresach bez zoomu koła skręca stronę.

Aby skopiować z klawiaturą, kliknij punkt i naciśnij Ctrl+C. Menu lub Shift+F10 otwiera menu. Kliknij prawym punktem i wybierz **Kopiuj wartości** w celu przeprowadzenia kontroli, **Zapisz SVG…** wektorowe, wektorowe lub **Zapisz PNG…** Dla jednego obrazu. Sprawdź najpierw zespół i widoczne serię. Ponownie otwórz obraz i sprawdź tytuł, jednostki i zakres przed umieszczeniem go w raporcie zewnętrznym. W celu uzyskania pełnych danych czasowych wykorzystuje się [Rejestracja](6-relazione.md#esportare-le-serie-orarie).

<a id="perdite"></a>
## Straty

Użyjmy **Straty** Wykres, aby śledzić kroki od światła słonecznego do metrów. Każda zmiana dotyczy własnego kroku. Na przykład, stracić 10% z 100 a następnie 10% z pozostałych 90 liści 81. Dodanie dwóch procentów błędnie dałoby 80. Aby wyjaśnić różnicę między wariantami, znajdź pierwszy krok, w którym wartości różnią się.

<a id="trasposizione-riflessione-e-temperatura"></a>
### Transpozycja, odbiór i temperatura

**Model transpozycji** Oferuje Perez 1990 jako punkt wyjścia, Hay i Davies oraz izotropowy model. Porównaj je z identyczną pogodą, jeśli promieniowanie rozprzestrzeniane ma znaczenie przy wyborze między fasadą do wyprzedzania a dachem. **Refleksja podłoża (albedo)** Zaczyna się od 0.20 i jest frakcją. Wyższe zmiany wartości odzwierciedlają promieniowanie. Nie oblicza generacji tylnej strony dla modułu bifacyjnego.

W przypadku odzwierciedlenia szkła sprawdź, czy moduł ma profil modyfikatoru kąta incydentu (IAM), na przykład z pliku PAN. W przeciwnym razie model ASHRAE zaczyna się od b0 z 0.05. Przed przypisaniem porannej nieporozumienia do podłogowego, sprawdź zachowanie przy incydentie gryzienia.

Pod **Arry**, ustaw chłodzenie tylne dla każdego podłogi, aby dopasować szczegół budowy. Model termiczny oferuje swobodny przepływ powietrza (Uc 29), wentylowany dukt za modułami równoległymi dachami (Uc 20) lub zintegrowany izolowany tylny (Uc 15). W przypadku otwartej kanopy i zintegrowanej dachu porównaj temperatury komórkowe w godzinach wysokiego promieniowania. Więcej izolowanych pleców rozprowadza mniej ciepła. Sprawdź stratę temperatury i aktualne warunki w lokalizacji.

<a id="distinguere-le-perdite-elettriche"></a>
### Rozróżnienie strat elektrycznych

Śledź sekwencję od światła, które dotykają komórek do mocy DC. Program oddziela efekt poziomu promieniowania od poziomu temperatury. Jedno moduł może otrzymywać takie same roczne promieniowanie jak inne, ale spędza więcej czasu w niskim świetle. Przed przypisaniem różnicy do typu modułu sprawdź zachowanie opisane w krokach i wszelkie przybliżenia zgłaszane dla dostępnej arkusza danych.

W przypadku budynku stopniowego identyfikuj strzałkę przekraczoną przez cienie górnej dziury. Utrata światła i elektryczna konsekwencja dla modułów w serii są oddzielnymi wkładami. Podstawowo obliczenie stosuje się do pełnego efektu elektrycznego cięcia. Podczas oceny optymistów sprawdź, które moduły dzielą się z każdym urządzeniem i porównaj energię netto po konwersji. Utrata urządzenia lub późniejsze wyciekanie może wchłaniać część zysku upstream.

<a id="impostare-le-perdite-di-esercizio"></a>
### Ustawienie operacyjnych strat

w **Straty** Zacznij od wartości przedstawionych w projekcie. Nowa konfiguracja zaczyna się od 2% gruntu, zero modułu utraty jakości i 1% nieprzygodności. Złamanie jakości to zysk. Dokumenty na każdą zmianę. Dla dymnej depozytu porównaj dwa roczne przypuszczenia gruntu bez traktowania czytania po miesiącach suszy jako niezawodnego średniego rocznego.

Zachowaj **LID z karty katalogowej modułu** Wybrane do korzystania z zgłoszonej straty pierwszego roku lub 1% spadku w przypadku braku. Aby określić procent, wyczyść pole, wprowadź liczbę i sprawdź jej pochodzenie w krokach obliczeniowych. Nie należy ich ponownie liczyć w rocznej degradacji wykorzystanej do bilansu.

Początkowe straty przewodu to 1.5% DC w STC i 1% AC w ocenie mocy AC. Są to warunki referencyjne. Roczne straty zależą od godzinowego ładowania. W przypadku kanopy z dala od substacji wprowadź szacunki z obliczeń kabli w odpowiednich warunkach. Niewygodność zaczyna się od zerowej i stanowi ogólne zmniejszenie. W przypadku planowanego zamknięcia środkowego lata, ocenić określone godziny oddzielnie.

<a id="come-è-calcolato"></a>
## Sposób obliczania

Otwórz zakładkę tego nazwy lub postępuj zgodnie z linkem z panelu pomocy do odpowiedniego kroku. Przeczytaj formułę, wyjaśnienie, liczby i jednostki, pochodzenie każdego wpisu, wynik i odniesienie. Rozróżnić wybory projektantów od standardów, daty, źródeł pogodowych i ilości modelowanych. Przy wielu rzędach sprawdź, do jakiej orientacji każdy krok odnosi się, zanim porównasz go z łączną.

Kiedy krok zawiera numeryczny przykład, zidentyfikuj godzinę lub rozdzielaj jej kwestię i porównaj wartości zastąpione z ilościami poniżej formuły. Kliknij prawym przyciskiem i wybierz **Kopiuj wzór (LaTeX)** aby zachować źródło. Włącz wartości, jednostki i źródła podczas cytowania w notatce obliczeniowej.

Koniec z **Czego model nie obejmuje**. Jeśli projekt zależy od śniegu, reakcji spektralnej, zysku bifacyjnego lub straty transformatorów, zidentyfikuj to, co faktycznie objęte jest w obliczu, a dodatkowe obliczenia pozostają oddzielone. W falowniku z wieloma wejściami sprawdź dane każdego wejścia przed zastosowaniem wyniku ogólnego do poszczególnych układów MPPT. Stosuj wszelkie podejścia, które mogłyby wpłynąć na wybór w dostawnym.
