<a id="2-impianto"></a>
# 2. Instalacja

w **Instalacja**Zacznij od faktycznie wyprodukowanych modułów. Dla szkoły z głównym dachem, siłowni w innym kierunku i kanopią, najpierw sprawdź każdy [Podziemne](1-modello.md#il-sottocampo). Następnie wybierz składniki, przydzielaj paski do wejściów i sprawdź połączenia na planie. Zmiana układu kolejki może pozostawić moduły odłączone nawet wtedy, gdy całkowity kWp odpowiada celowi.

Rozróżnić moduł poza paskiem od paska bez wejścia. W pierwszym przypadku moduł nie ma miejsca w sekwencji połączenia. W drugim kolejce istnieje i można go odzyskać przez przypisanie przeznaczenia. Rozwiąż obie przed obliczaniem. **Odłączony moduł nie przyczynia się do produkcji**Choć może to zajmować przestrzeń i wyrzucać cienie. Utrzymuj wariant z oryginalnym przewódkiem, aby ocenić efekt zmian.

<a id="il-pannello-di-destra"></a>
## Panel po prawej stronie

Drukowanie Ctrl+2. Przeczytaj podsumowanie zainstalowanej mocy szczytowej z modułem i liczeniami strun, mocy AC z liczeniem inwerterów oraz stosunek DC/AC z używanymi wejściami. Wybierz podłogę, a następnie strzałkę. Nazwa identyfikuje aktualny obiekt. W krótkim oknie liczba selekcji może zastąpić łączną liczbę. Przejdź do kolumny dla szczegółów. Jeśli pojawi się ostrzeżenie o odłączeniu, należy zauważyć zarówno liczenie, jak i moc dotknięta. Energia wykończona wymaga wyniku obliczeń.

Otwórz **Moduły**, **Falownik** lub **Magazyn** W zależności od wartości do edycji. Kliknij ponownie tytuł, aby rozbić sekcję. w **Moduły**, z żadnym podpolem wybranym, zdefiniujesz **Domyślne rozmieszczenie**. Aby naprawić istniejący dach, kliknij jego obszar i sprawdź nazwę przed zmianą modułu lub orientacji. Aby dodać kolejkę innego produktu obok, użyj **Rząd w nowym obszarze** Jak opisano w [Rzeki za rękę](1-modello.md#le-file-a-mano).

<a id="quote-nella-scheda-moduli"></a>
### Rozmiar w panelu modułów

Porównaj typowy plan i sekcję. Dni rzędu na planie odpowiada lewym rzędzie w sekcji. Przybywa punkt dolny, zaczynając od przeciwnych stron rzeki dla par wschodnie-zachodnie. Jedno z nich pojawia się w sobie. Dla wielu kolejek diagram pokazuje parę, aby wyjaśnić ich relację. Przeczytaj ogólny numer na podłogach.

Przechodzisz przez wymiar, aby podkreślić jego zakres. Sprawdź znaky końcowe, nawet gdy liczba znajduje się na linii rozszerzeń. Kliknij edytowalną wymiar, wpisz w wyświetlonej jednostce i naciśnij przycisk Enter. SC zachowuje wartość poprzednią. Złamanie liczby to wyniki. Aby zwiększyć wyraźną lukę wyświetloną w wyniku, edytować parametr kontrolny, na przykład [odstęp między wierszami](1-modello.md#passo-delle-file). Sprawdź nową sekcję i odcisk.

<a id="prodotti-del-progetto-e-dei-sottocampi"></a>
### Projekt i produkty podłogowe

w **Produkty**Użyjmy tego **Moduł**, **Falownik** lub **Bateria** Rzeszów Wpisz mak, część nazwy lub ocenę mocy i wybierz pełny wynik. Jeśli dwa modele różnią się tylko przez suffix, otwórz arkusz danych przed podjęciem decyzji. Dla modułu sprawdź długość, szerokość i moc oceniana również. Dwie klasy w tej samej rodzinie mogą dać tę samą sieć z różnymi napięciami i przepływami.

Aby zastąpić panele szkolne podczas utrzymania paneli kanopy, najpierw wybierz podłogę kanopy i wyraźnie przypisać jej produkt. Następnie zmienić moduł projektu. Podmioty ustawione do **Jak w projekcie** Postępuj zgodnie z nowym wyborem. Wyraźnie przypisany model pozostaje w stanie wykończeni, nawet jeśli tymczasowo odpowiada ogólnemu modelu. Sprawdź pierwsze i ostatnie moduły na każdej powierzchni po aktualizacji układu. Jeśli zmiana dotarła do zbyt wielu obszarów, naciśnij klawisz Ctrl+Z, sprawdź, które obszary śledzą projekt i powtórz.

W tym **Falownik** Sprawdź tick przed wyszukiwaniem. Zaznacza model, który należy zastąpić. W przypadku większej ilości identycznych jednostek, zmienimy ilość. Aby dodać inną jednostkę, wybierz **Dodaj model**. **Jeden model więcej** Natychmiast wykaz wybranego produktu i jego produktów. Zostawmy propozycję zmiany producentów. Sprawdź, czy pierwsza jednostka pozostaje wymieniona i czy zasilanie AC odpowiada zamierzonym jednostkom. Dodanie jednostki nie przypisuje jej wiązek.

i The **Bateria** Liczba liczba systemów równolegle. Otwórz **Magazyn** i sprawdź połączenie AC z niezależnym konwerterem lub połączenie DC z hybrydowym inwerterem. W przypadku połączenia DC sprawdź model inwertera i ogłoszone limity akumulatora. Jeśli konfiguracja jest nieprawidłowa, przeczytaj element zapobiegający aplikacji i naprawić komponent lub liczbę systemów. Sprawdź podsumowanie po zastosowaniu konfiguracji i kontynuuj [autokonsumpcja](4-consumi.md) Ocenić wykorzystanie magazynów.

<a id="il-catalogo-dei-prodotti"></a>
## Katalog produktów

Otwórz **Katalog produktów…** Trzymaj okno obok planu. Wybierz zakładkę typu produktu przed wyszukiwaniem. Aby zbadać zastępstwo zawieszonego modułu, postępuj zgodnie z tymi krokami.

1. Sprawdź filtry początkowe i filtry statusu. Były model może być brakujący, gdy ogranicza się do obecnych produktów dla Europy. Wyświetl wszystkie produkty i wyszukaj dokładnej nazwy. Usuń niepotrzebne słowa, ponieważ terminy wyszukiwania muszą odpowiadać.
2. Rozszerz rodzinę i sprawdź **Klasy mocy**. Wartość uprzednio wybraną może być klasy średniej. Wybierz jeden z dokumentów. Jeśli klasa brakuje podstawowych danych, przeczytaj, dlaczego nie jest ona dostępna. Jeśli filtr zakresu zwraca mniej produktów niż oczekiwano, usunąć limit i sprawdzić nieznane wartości.
3. Wybierz odpowiednią liczbę kandydatów i wybierz odpowiednią liczbę kandydatów. Użyj **Porównaj** Przegląd do czterech produktów po stronie. Najpierw sprawdź wymiary, a następnie napięcia, przepływy, współczynniki temperatury i referencje na arkuszu danych. Puste pole nie może ustalić równowagi.
4. Powrót do wymaganej klasy i produktu. **Użyj** włączamy moduł lub baterię oraz **Dodaj** Wprowadź wkładkę Inverter. Sprawdź wynik w odpowiednim rzędzie i panelu. Dla optymatora otwórz katalog z zamierzonego inwertera, aby ocenić zgodność w kontekście.

<a id="schede-personali-e-importazione-da-pvsyst"></a>
### Dane osobiste i import PVsyst

dla niewypisanej jednostki otwartej **Nowy produkt…** pod właściwym typem. Redaktor odróżnia moduły, inwertery, mikroinwertery, optymalizatory i akumulatory. Zacznij od dokładnego producenta i modelu. Zapisz źródło i przegląd arkusza danych. Wprowadź wartości w wskazanych jednostkach. Jeśli arkusz obejmuje kilka rozmiarów, postępuj zgodnie z tym samym kolumniem przez całą stronę i sprawdź notatki na podstawie wyjątków. Tylko kategoria katalogów nie gwarantuje wsparcia obliczeniowego dla każdej architektury.

Jeśli masz arkusz danych, wkładaj go do określonego obszaru lub używaj **Wybierz arkusz danych…**. Czytanie przygotowuje pola do przeglądu. Sprawdź stronę i zaufanie do wyciągniętych wpisów, zwłaszcza, gdy jedna komórka tabeli przepływa kilka modeli. Dokonuje poprawnych danych i pozostawia nieokumentowane limity opcjonalne nieznane. Jeśli brakuje podstawowego wejścia do obliczeń, zatrzymaj się i uzyskaj odpowiednią listę.

Wybierz składnik pliku **Import z PVsyst…**. Użyj `.PAN` dla modułu i `.OND` Dla Inwertera Porównaj nazwę i notatki importowane przed przyjęciem produktu. Podczas importu do osobistego redaktora można naprawić pola przed oszczędzaniem. W przypadku strony i wariantów, należy [Projekt PVsyst](1-modello.md#riprendere-un-progetto-pvsyst) w procedurze .

Sprawdź cel w osobistym katalogu. W przypadku podwójnego wpisu najpierw sprawdź nazwę i przegląd istniejącego wpisu. **Zapisz i użyj** rejestruje produkt i stosuje go w kontekście pochodzącym. Sprawdź osobiste listy i wybór projektu oddzielnie. Projekt przechowuje kopię danych, które wykorzystuje. Aby przyjąć przeglądany arkusz, sprawdź przypisany produkt i powtórz rozkład i kontrolę przewodu.

<a id="leggere-i-dati-degli-ingressi"></a>
### Czytanie danych wejściowych

Zastanów się nad inwerterem z kilkoma parami przełączników przypisanymi do tego samego MPPT. Użyj arkusza danych, aby zidentyfikować niezależne śledźce, podłączniki dzielące każdy śledźca i limity, które mają zastosowanie w agregatach. W edytorze rozróżnia się pary wejściowe DC, pasy na MPPT, maksymalna strumień na wejście, limit śledzącego i ogólny limit. Zapisz źródło granic i wszelkie określone warunki na podstawie liczby pasów równoległych.

Zestawnik na tym samym śledzniku nie zapewnia drugiego niezależnego punktu operacyjnego. Strumień dzieli napięcie operacyjne i ich strumienia dodają. Jeśli dokument daje tylko maksymalny, nie podaj go arbitralnie przez śledźców. Sprawdź krótkowzroczne przepływy i okno MPPT oddzielnie od bieżącego przepływu i maksymalnego napięcia DC. Rozwiązywanie nieznanych ostrzeżeń o danych, nawet po zakończeniu diagramu przewodu.

<a id="dimensionare-gli-inverter"></a>
## Rozmiar Inverterów

Sprawdź profil aplikowany na stronę. **Standardowy** nie dostarcza automatycznych rozmiarów elektrycznych ani automatycznych propozycji łańcuchowych. wykorzystanie danych o wyznaczonych urządzeniach oraz [ręczne rysowanie](#disegnare-una-stringa-a-mano). W miejscu, w którym wyszukiwanie jest dostępne, wypełnij rozkład nowej instalacji i poczekaj na aktualizowane liczby. w **Falownik**, ustawienie **Chciane stosunek DC/AC**, stosunek mocy modułu do mocy nominalnej inwertera AC. Porównaj to z obecnym stosunkiem w podsumowaniu. Wprowadzenie wartości zmienia cel wyszukiwania. Istniejące jednostki pozostają w miejscu, więc można porównać te dwie wartości.

1. Otwórz **Wybierz falowniki automatycznie…**. Znajdź producenta i sprawdź, czy jego dostępne rekordy obsługują rozmiar. Gwiazda dodaje makijażu do ulubionych. Jeśli nie pojawiają się kandydaci, sprawdź filtr i dostępność ograniczeń elektrycznych.
2. Sprawdź, czy wyszukiwanie obejmuje całą instalację lub tylko moduły rozłączone. Przy odtwarzaniu całej rośliny, pozwalają na zastąpienie jednostek i pasków. Potwierdź wykonanie i śledź wyszukiwanie na pasku pracy. Jeśli podczas wyszukiwania odwołujesz lub edytujesz projekt, przestarzała propozycja zostanie usunięta.
3. Inspektor **Falowniki rozmiarowe** i **Inne poprawne propozycje** Kiedy jest dostępny. Porównaj ilości, modele i stosunek na jednostkę. W ramach paska stosunku docelowego, wyszukiwarka preferuje mniej inwerterów, a następnie mniej modeli i zbliżenia do stosunku. Wybierz alternatywę **Użyj tego** i odwołuje się do przydziału. Aby przywrócić poprzednią konfigurację, w razie potrzeby użyj Ctrl+Z.

W pełnym rozmiarze poszukuje rozwiązania dla każdego modułu. Sam stosunek może sugerować jednostkę o wystarczającej mocy, ale zbyt mało śledzących do siłowni i dwóch łopatek. Jeśli nie znaleziono kombinacji, sprawdź, czy problem dotyczy możliwych długości, fizycznych wpisów, przepływów lub brakujących danych. Czas lub limit wyszukiwania nie ustala elektrycznej niemożności. Zrób to wstępnie i zbadać ograniczenia. Jeśli program nieustannie zatrzymuje się w czasie wyszukiwania, zapisuj krok i wiadomość **Pomoc > zgłaszać problem ...**.

Jeśli zmiana celu umieszcza konfigurację poza grupą, **Dobierz falowniki ponownie** Wyglądają Dzięki zarejestrowanej wielkości producenta polecenie może bezpośrednio ponownie uruchomić wyszukiwanie. W przeciwnym razie otwiera dialog selekcyjny. Po rocznym obliczeniu sprawdza się skali dla każdej jednostki. Nieużywany pojemność na inwerterze siłowni nie może odzyskać energii wciśniętej na inwerterze szkolnym.

<a id="ampliare-un-impianto-già-collegato"></a>
### Rozszerzenie instalacji wiodących

Aby dodać aretę bez odwracania istniejących pasków, najpierw sprawdź, czy jedynymi modułami poza paskami są zamierzone. Kliknij prawym kliknięciem na plany **Instalacja** i wybierz **Zaproponuj falowniki i łańcuchy dla modułów poza łańcuchem**. Sprawdź liczbę w skrzynce poświęconym. Aby ograniczyć wyszukiwanie do ulubionych, gwiazda, która jest uprawniona. Jeśli nie ma preferowanego wykonania, wyjaśnij ograniczenie i dostosuj wybór.

Przeczytaj, jak wykorzystano rezerwy na istniejących jednostkach i jakie jednostki zostały dodane. W tym poszukiwaniu **Zatrzymaj wyszukiwanie** Wniosek o najlepszą propozycję, jak dotąd, jeśli jest dostępny. **Anuluj** Zostawmy się z poszukiwań. Porównaj co najmniej jedną istniejącą pasek przed i po i odtwarzaj pozostałe bezpłatne moduły. Aby używać tylko zainstalowanych inwerterów, zacznij od [Uzupełnij łańcuchy](#le-stringhe-sono-tue).

<a id="schede-degli-inverter-e-numerazione"></a>
### Inwerter karty i numerowanie

Wybierz inwerter z karty lub z **Łańcuchy** Wybór Wybór jednej z jej pasków również wprowadza go do koncentracji w panelu. Kompaktne karty pokazują liczbę, nazwę, moc, strunę i użyteczną liczbę wejściową oraz symbol stanu. Kliknij pozycję rozszerzyć lub upadnąć. Karty z błędy pozostają otwarte. Rozszerzenie to ustawienie widoku i nie jest zapisywane jako dane o projekcie elektrycznym.

W przypadku identycznych jednostek, ponownie nazwać każdy z F2 lub menu karty i sprawdzić **Arkusz danych…**. Wciągnij numer przez poddany ręcznik do linii wkładowej lub skup się na karcie i naciśnij Alt+Up lub Alt+Down wielokrotnie. Każdy krok może być niewłaściwy. Strumień śledzi ich jednostkę, a pierwsze liczby w ich nazwach zmieniają się. Po ponownym wyrównaniu, dopasuj nazwy przed porównaniem starego druku z projektem.

<a id="tre-viste-delle-stringhe-e-degli-mppt"></a>
### Trzy widoki łańcuchów i układów MPPT

w **Łańcuchy**, wybierz jednostkę i otwórz menu widokowe. Wybór widzenia jest zapamiętany. Podczas przełączania widoków sprawdź, który inwerter jest wyświetlany i postępuj zgodnie z tą samą paską według nazwy. Imię takie jak `1.3.2` identyfikuje numer sekwencji wskaźnika, wejścia i paska na tym wejściu, w tym kolejności.

- **Wprowadzanie jako karty**. Aby rozdzielić paski między śledźcami, przeczytaj każdy tytuł karty, symbol najgorszego stanu i poniższe połączenia. Nieużywany wpis jest oznaczony za darmo. Dodatkowy znak pojawia się tam, gdzie jest miejsce dla kolejnej paska. Jeśli nie, sprawdź pojemność i limity przed wyborem innego MPPT. Kliknij symbol stanu, aby otworzyć odpowiedni check, gdy jest dostępny.
- **Schemat jednowęzłowy w miniaturze**. Każda rzęda stanowi wkład. Bary używają kolorów planu, a ich długości reprezentują liczby modułów. W przypadku równoległych pasków szukaj nierównych długości, kliknij każdą pasek i porównaj liczby. Kliknij dwukrotnie, aby odtworzyć lub kliknij prawym przyciskiem do menu. Zacznij strzałkę w wolnym pudełku. Diagram nie pokazuje długości kabli.
- **Tabela**. Aby odnaleźć wyjątki na liście porównaj pasek, moduły, Uoc, Umpp i stan. Przewiń horyzontalnie, jeśli kolumna stanu jest niewidoczna. Wybierz kolejkę dla szczegółów i kliknij dwukrotnie, aby tylko odtworzyć. Podsumowanie wskazuje na liczbę strun i modułów poza nimi.

w **Wybrany łańcuch**, sprawdź ilość energii elektrycznej w stosunku do ich granic na pasach, a następnie docelowy i trasy. Dla paska blisko kontroli granicznej, która warunek wyprodukował wartość. Jeśli wpis wciąż wyświetla alarm po naprawie jednej paska, otwórz paski równoległe i przeczytaj łączny kontrolnik.

<a id="le-stringhe-sono-tue"></a>
## Struny są Twoje

Nowy układ, zmiana modułu lub dodatkowy inwerter nie nakazuje programowi ponownego przygotowania przewodu. Zbawione paski pozostają punktem wyjścia. Nawet w projektach, które przynoszą format 14, wcześniej zaproponowane wiersze są utrzymywane na otwarciu bez wprowadzania zmiany. Rozróżnić wybór rozmiarów, który obejmuje połączenia od po prostu dodawania produktu katalogowego.

W panelu użycie **Łańcuch automatycznie…** W celu uzyskania nowej dystrybucji w dostępnych inverterach. W historii edycji można zidentyfikować zmianę przez **Zaproponuj łańcuchy** Następnie podążał drogą. Z możliwością zastąpienia, wiązki w zakresie są odbudowane. Aby utrzymać połączenia **Uzupełnij łańcuchy** z automatycznego menu strzyżenia na pasku narzędzi. W wyszukiwarce uwzględnia się bezpłatne moduły i pozostałe pojemności, w tym wszelkie pomieszczenia dla kompatybilnych pasków równoległych. Jeśli wszystkie wybrane moduły są przewrotne, nie ma nic do ukończenia.

Pełna wyszukiwanie może pozostawić niektóre moduły za darmo, jeśli wpisy są niewystarczające. Sprawdź resztę w tabeli i na planie. Niezamknięte wyszukiwanie lub przesunięte przez edycję pozostawia w miejscu poprzednie przewody. Aby celowo wyczyścić wszystkie przewody, wybierz **Usuń wszystkie łańcuchy** Czytaj dalej Potwierdzenie. Layout pozostaje intaktny. Ctrl+Z przywraca połączenia.

<a id="delimitare-la-proposta"></a>
### ustalenie zakresu propozycji

Otwórz **Łańcuch automatycznie…**. Sprawdź **Na czym** i **Istniejące łańcuchy** Przed presją **Łańcuch**. W ramach wolnych modułów dialog może już sugerować tylko zakończenie. Możesz wybrać moduły w planie, podczas gdy dialog jest otwarty. Aby pracować w siłowni, wybierz jego moduły i sprawdź **Wybrane moduły**. Z możliwością zastąpienia, przechodząc strunę wybór może być dotknięty w całości. Sprawdź także moduły poza wybranym elementem.

Aby przeglądać paski jednej jednostki, otwórz jej menu i wybierz **Przypisz łańcuch do tego falownika…**. Potwierdź zakres przed zastąpieniem. Aby określić przyszły cel, wybierz obszar na planie i w **Wybrane podpole** Zestaw **Falownik z propozycji** i opcjonalnie **Wejście z propozycji**. Automatyczne wybory pozostawiają otwarte przydziały. Jeśli wyraźna zadania prowadzi do nieodpowiedniego wpisu, popraw go przed ponownym próbą. Zmiana istniejącego zastosowania strun **Przesuń do…**.

Pod **Twarze dachu**, określić, czy trasa może kontynuować się na innej stronie tego samego budynku. Początkowo oddziela się nieobstrzymywana twarz od jednej, która jest odciana przez pomieszczenie roślinne. Aby ocenić kontynuację, przeglądaj powiadomienia o różnych ekspozycjach. Dzięki optymistom tryb pojedynczy twarzy umożliwia kontynuację, gdy jest to konieczne. Tylko bliskość na planie nie może ustalić zgodności.

<a id="scegliere-il-percorso-delle-stringhe"></a>
### Wybór ścieżki strumieniowej

Pod **Ścieżka łańcuchów**Zacznij od geometrii kolejowej. Pozostaw **Moduły w szeregu** w **zalecane** Widać rozwiązanie pochodzącego z wejściów. Aby porównać go z długością projektu, wpisz liczbę i sprawdź pozostałości i limity ponownie. Zaproponowane ustawienia wpływają na nowe połączenia. Sprawdź wynikową trasę dla każdej strategii.

- **Przód i tył wzdłuż rzędów** Następnie następuje jeden rzęs i wraca w następnym rzędzie. Spróbuj, gdzie chmony przerwa kolejkę, a następna kolejka może zakończyć bieganie. Sprawdź, gdzie połączenie zmienia kolejność.
- **Jeden rząd na łańcuch** Każda sekwencja jest w kolejce. Długa kolejka może trzymać kilka kompletnych pasków. Jeśli podział zostawia resztę, sprawdź wolne moduły na końcach i porównaj inną długość.
- **U na dwóch rzędach** Przechodzi połowę paska w jednej kolejce i wraca wzdłuż drugiej. Aby doprowadzić obie końce do tej samej strony, porównaj sąsiednie wiersze o podobnej długości i równomierne liczenie serii. Jedno z nich jest traktowane oddzielnie. Sprawdź nadmiar modułów, jeśli jedna kolejka jest krótsza.
- **Jeden rząd na MPPT** Celem jest zbieranie pasków kolejności na tym samym wejściu. Gdy odcienie różni się między kolejkami, porównaj przydzielanie śledźców w diagramu. Jeśli kolejka wymaga zbyt wielu połączeń równoległych, sprawdź podział lub jednostkę.

<a id="condizioni-delle-verifiche"></a>
### Warunki sprawdzania

Otwórz **Warunki sprawdzania** i wejść **Najniższa temperatura lokalizacji** z danych projektowania. Sprawdź wartość początkową lokalizacji. Profil, który dostarcza warunków projektowania, używa ich przed rocznym obliczeniem. Z **Standardowy** W tym etapie niektóre dane mogą być brakujące. Następnie sprawdź szczegóły paska, aby zidentyfikować ekstremy temperatury komórkowej pobrane z roku i wartości nadal określone wyraźnie. Utrzymuj te same warunki podczas porównania dwóch konfiguracji i sprawdź, czy wyniki są aktualne.

W przypadku zwiastunów, otwartych **Wybrany łańcuch** i porównać następujące wartości z kolei z elementem arkusza danych i źródłem w [Weryfikacja](verifiche.md).

1. **Ciepłe napięcie otwartych obwodów**. Porównaj Uoc z Inverterem i Maksymalizacją Moduła. Jeśli jest to nadmierne, sprawdź model i liczenie serii. Spróbuj rozdzielić moduły na krótsze paski i odzyskać gorące napięcie.
2. **Zakres napięcia MPPT**. Porównaj obie ekstremy Umpp. Strzałka skrócona, aby spełnić granicę zimna może teraz spadać pod okno, gdy jest gorąco. Jeśli żadna długość nie spełnia obu warunków, oceni odpowiednio ocenioną alternatywną pozycję lub inny model.
3. **Strumień i strumień równoległy**. Sprawdź przepływy operacyjne i krótkoterminowe oddzielnie dla wejścia, MPPT i jednostki, gdzie są dostępne. Alarm pojawiający się dopiero po drugim połączeniach może dotyczyć kwoty lub limitu warunkowego. Przenieś jedną łańcuch do niezależnego śledzącego i sprawdź zarówno źródło, jak i cel.
4. **Kompatybilność i ochrona**. Przeczytaj powiadomienia o długościach, orientacjach, ochronie pasów równoległych i granicach producenta. Brak informacji wymaga weryfikacji wobec rzeczywistej części. Tick potwierdza tylko kontrolę przeprowadzoną z dostępnymi danymi.

<a id="disegnare-una-stringa-a-mano"></a>
## Rysowanie struny ręcznie

Aby ruszyć wokół niebieskiego światła między nierównymi kolejkami, zoom do obszaru. w **Instalacja** Właściwie już widoczne są sznurki. W innych fazach z planem użytkowania **Łańcuchy na rzucie** w ) Zidentyfikuj inwerter i wejście do **Wprowadzanie jako karty**. Jeśli jednostka jest zagubiona, najpierw dodaj ją z katalogu.

1. Naciśnij znak plus wejścia, aby ustawić cel. **Narysuj łańcuch** na pasku narzędzi ponownie wprowadza wybrany pasek lub szuka pierwszego darmowego wejścia na aktywnym inwerterze, spadając z powrotem do pierwszego wymienionego wejścia. Sprawdź kartę przed pierwszym modułem.
2. Kliknij pierwszy moduł i postępuj zgodnie z poleceniem połączenia. Na regularnych biegach przejeżdża się przez centra panelu. Użyj indywidualnych kliknięć w pobliżu otwierania. Sprawdź liczby sekwencji, podkreślony ostatni moduł i liczenie w stosunku do zakresu wejściowego. Zacznij od nieoczekiwanego skoku, zanim zaczniesz.
3. Jeśli moduł należy do innej wierszy, wiadomość identyfikuje go. Aby przekazać go celowo, kliknij Shift-click. Po potwierdzeniu sprawdź również oryginalną strzałkę, ponieważ może być teraz zbyt krótka. Nie można dodać tego samego modułu dwa razy w kolejności.
4. Backspace usuwa ostatni moduł. Wprowadź lub dwukliknij kończy trasę, podczas gdy Esc odrzuca projekt. Podczas przygotowania menu kontekstowego **Zamknij strzałkę**, **Wróć do ostatniego modułu** i **Podaj strzałkę**. Po dokonaniu zmiany, Ctrl+Z przywraca poprzednie przewody.

<a id="ridisegnare-invertire-o-cambiare-ingresso"></a>
### Odtwarzanie, odwrócenie lub zmiana wejścia

Jeśli droga jest poprawna, ale działa niewłaściwą drogą, prawym kliknięciem na pasek na karcie lub wykresie i wybierz odwrotny. Sprawdź, który moduł teraz nosi pierwsze numer. Aby zmienić początek, koniec lub środkowy sekcja, wybierz **Narysuj ponownie** w **Wybrany łańcuch** lub dwukrotnie kliknij pasek w panelu. Śledź wszystkie moduły do przechowywania w zamierzonym zamówieniu, przestając każdy, aby wyjść. Wystarczy nacisnąć Esc do wyjścia niezmienionego. Potwierdzenie pustych odcieni może usunąć pasek.

Aby poprawić tylko cel, użyj **Przesuń do…** Wybierz jednostkę i wejście. Śledź nową nazwę na planie i sprawdź, czy utworzysz połączenie równoległe. Aby usunąć trasę, wybierz pasek na liście i naciśnij przycisk Usunąć lub użyj polecenia karty. Dzięki skupieniu się na wybranych modułach w planie, Delete może usunąć panele z układu. W takim przypadku natychmiast odłącz i powtórz z panelu.

<a id="togliere-una-macchina-conservando-i-percorsi"></a>
### Usunięcie jednostki podczas utrzymania tras

W przypadku zastąpienia jednostki podczas utrzymania porządku serii, rozróżnić **Usuń z instalacji** od **Wyczyść jego łańcuchy** w menu Inverter. Pierwszy usuwa jednostkę i pozostawia jej paski bez wejścia. Drugi trzyma jednostkę i oczyszcza jej paski. Po usunięciu jednostki samodzielnie wybierz każdą niewyznaczoną pasek i przypisać ją do nowej jednostki. Sprawdź liczby jednostek, ponieważ następne inwertery mogą być ponownie wymienione.

Aby pracować z planu, wybierz **Usuń łańcuch**, **Usuń falownik** lub **Usuń falownik i jego łańcuchy**. Sprawdź przycisk modułu przełączonego do zamierzonego modułu i kliknij ten moduł. Ostatni dowód wpływa również na inne wiązki jednostki. Naciśnij Esc do wyjścia. Moduł poza paskiem brakuje połączenia niezbędnego do identyfikacji inwertera. W przypadku paska bez wejścia, usunąć pasek sam lub odzyskać go z panelu.

<a id="confrontare-collegamenti-importati"></a>
### Porównanie importowanych połączeń

Aby przeglądać inny przydział MPPT otrzymany w formacie JSON, otwórz wersję źródłową w zapisanej `.mer` Projekt wykorzystywany do **Archiwum > Eksportowanie wariantów PV (JSON) ...**. Wybierz **Plik > Importowane połączenia PV (JSON) ...**. Sprawdź pokrycie propozycji w przeglądzie wstępnym i przeglądaj zmiany wstępne oddzielnie od serii zmian zamówienia. Zespół posiada własne moduły. Aby zmienić członkostwo w pasku, praca na rysunku.

Jeśli przegląd różni się, wniosek jest niekompletny lub istnieją konflikty, zatrzymaj i sprawdź używany wariant i profil. Nie edytuj identyfikatorów, aby zmusić mecz. Jeśli porównanie pozwala Ci przejść, wybierz **Zapisz kopię projektu…** I nowe imię. Ponownie otwórz kopię i sprawdź zmienioną pasek w diagramu i na planie.

<a id="ottimizzatori-singoli-doppi-e-parziali"></a>
### Optimizacja pojedyncza, podwójna i częściowa

Otwórz **Optymalizatory…** na kartce jednostkowej i sprawdź proponowany model, kompatybilne komponenty i **Arkusz danych…**. Zestaw maksymalnych modułów na optymalizator, jeśli jest to oferowane. Model określa, czy para jest połączona w serii lub równolegle. Sprawdź limity wejścia, wydajności i mocy, liczby urządzeń i warunki określone dla inwertera. Jeśli zwracasz się do propozycji programu, sprawdź, który produkt został wybrany dla modułu.

W przypadku kolejki przerwanej przez otwieranie, otwórz menu z optymalizowaną paską i wybierz **Moduły na każdym optymalizatorze…**. Zacznij od **Jeden moduł na każdy** lub, gdy jest to dozwolone, **Pary w kolejności łańcuchów**. Złącz się z tym modułem do poprzedniego. Wyczyść punkt na pierwszym panelu po otwarciu, jeśli należy rozpocząć nową grupę. Sprawdź urządzenie i modulować całość, a następnie naciśnij **Zastosuj**. Jeżeli liczba dopuszczona jest przekroczona, podziel się grupą nadmierną. Odzyskuj utrzymane grupy fizyczne po odwróceniu łańcucha lub usunięciu modułu.

Dwa moduły na jednym optymizatorze dzielą swój MPPT. Sprawdź model, orientację i przyczepę obu. W celu częściowej optymalizacji wybierz moduły na planie i kliknij prawym kliknięciem, aby dodać lub usunąć optymalizatory lub ograniczyć je do modułów, które są ukryte przez przeszkody. Sprawdź wskazówki, aby zidentyfikować układ paneli. Jeśli kombinacja wymaga oprogramowania producenta, brakuje danych lub używa nieopieranej architektury, zatrzymaj się przy dostępnym sprawdzeniu. W przypadku wspieranych modeli SolarEdge obliczenie uwzględnia dokumentowane limity godzinowe. Nie ma w nim własnego firmwaru.

<a id="sulla-pianta"></a>
## Na plan

Przekroczone przez moduł na planie lub w 3D. Przeczytaj mak, model, moc w Wp, podłogę, pozycję strumienia, inwerter i wejście. W przypadku nieprzekonanej modułu szukaj jej identyfikatorów i **Poza łańcuchem**. Przy widoczne przewody, sprawdzaj moduły oznaczone czerwoną granicą. Jeśli wskaźnik identyfikuje strunę, ale nie jednostkę, wyszukaj **Bez wejścia** w panelu przed próbą ukończenia.

Kolor odróżnia bliskie paski nawet w kolejkach sąsiadujących. Usuwanie jednej paska zachowuje inne kolory. Śledź nazwę w pobliżu pierwszego modułu i jego przewodnika do lokalizacji. Zielona strzałka wskazuje na poprawny wynik, żółty trójkąt apeluje o przegląd, a czerwony symbol wskazuje na błąd, taki jak napięcie poza oknem lub brakującego wejścia. Etykiety śledzą kierunek struny, podczas gdy symbol pozostaje w prosty sposób. Zaznaczone nazwy znikają, gdy są zoomowane. Zacznij lub użyj przycisku. liczby krągłe rozszerzają się na liczne cyfry w **Weryfikacja** I też .

Wybierz pasek, aby go podkreślić i przeczytać jego polecenie. Moduły sąsiednie mają bezpośredni link. Własny arkusz identyfikuje skok nawet podczas rysowania. Śledź liczby przed i po arku, aby odróżnić umyślny skok od pominięcia. Dzięki optymalizatorom sprawdź również linki między urządzeniami. Ruta pokazuje sekwencję elektryczną. Długość rzeczywista, zmiany poziomu i polarność końcową wymagają oddzielnej weryfikacji.

Zanim przejdą do [Produkcja](3-producibilita.md)Porównaj zainstalowane i podłączone moduły, sprawdź jednostki bez pasków i rozwiąż brakujące wpisy. Po obliczeniu przeglądasz łańcuchy najbliżej ich granic i kliknij na każdym inwerterze. Łączna roczna kwota łączy wkłady z poszczególnych jednostek i może ukryć nierówne obciążenie.
