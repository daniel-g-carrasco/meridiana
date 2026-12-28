<a id="manuale-di-meridiana"></a>
# Podręcznik programu Meridiana

**Zacznij od dokumentacji otrzymanej od klienta.** Zwymiarowany rzut i przekrój wystarczą, by rozpocząć modelowanie. Jeśli masz tylko rachunek za energię i docelową moc, oszacuj zużycie, pozostawiając rozmieszczenie modułów do późniejszego ustalenia. W przypadku pliku IFC najpierw sprawdź układ odniesienia. W przejętym projekcie ustal, co już obliczono, zanim zmienisz jakikolwiek parametr.

Przejdź do [warsztatów projektowych](laboratorio.md). Konkretne działanie znajdziesz w [spisie poleceń](comandi.md). Jeśli na rysunku jest ostrzeżenie, otwórz [kontrole](verifiche.md). Zanim powierzysz zadanie zewnętrznemu asystentowi, przeczytaj rozdział [serwer MCP](#server-mcp-in-sola-lettura).

<a id="inizio"></a>
## Pierwsza praca, od ankiety do wyjaśnienia

**Zacznij od rejestru pracy.** Dla każdego wejścia notatki źródło, data, jednostka i zaufanie. Rozróżnić długość śruby od projekcji horyzontalnej, wysokość powyżej dachu od wysokości powyżej gleby i nazwać moc od energii w ciągu intervalu. Wniosek o brak poziomu od obserwatorów. Jeśli praca musi się kontynuować, zapis, która wersja lub przegląd zawiera przypuszczenie.

**Wybierz pozycję „File” > Nowy.** Nazwij projekt, znajdź stronę, sprawdź profil regulacyjny i zdecyduj, które usługi mogą otrzymywać informacje. Połączyć lokalną pracę, jeśli to konieczne. Zostaw pierwszą `.mer` Przed rysowaniem. W przypadku dokumentu przybycia sprawdź nazwę, miejsce, wersję i źródło pogody. Użyj zastrzeżenia, aby pracować na kopii.

**Zróbmy zdanie.** W Modeling trzymaj plan i 3D z boku na boku. Wybierz budynek w drzewie, sprawdź jego podkreślony wyciąg i przeczytaj Właściwości. Zamknij panel tymczasowo, jeśli przestrzeń jest mocna. Wystarczy oddzielić obszar z pudełkiem sekcji, aby przeczytać różnicę wysokości. Jeśli przedmiot zniknie, ponownie ustawić pudełko i dostosować rysunek przed jego odtworzeniem.

**Przeprowadź się między etapami.** Użyj kart lub koła nad nimi. W zakładzie porównaj umieszczone moduły, podłączone moduły i wejścia. W Produkcji sprawdź rok pogody i przyczyny strat. W konsumpcji sprawdź źródło ładunku. W Balance i ekonomii porównaj wymiany, przechowywanie i przypuszczenia finansowe. W raporcie przeglądaj ostrzeżenia i otwórz wyeksportowaną plik PDF. Widać wyniki mogą należeć do poprzedniego kursu. Czekaj aż aktualizacja się skończy.

<a id="copie"></a>
### Variant, kopia i przegląd

**Wariant** Porównaj alternatywy na tej samej stronie. Z bieżącej konfiguracji wybierz nową wersję z tej, nazw ją po zmianie i odmienisz jedną rodzinę wejściową na raz. Rozkład, produkty, obwody i ekonomia mogą się różnić. Budynki, wykluczenia, zużycie i ustawienia raportów są dzielone. Zmiana przeszkody, która łączy dwa pola zmienia podstawę obu alternatyw.

**Nowa wersja** Zapisywanie nowej wspólnej bazy lub zamrożenie problemu. Użyj zapisy jako nowej recenzji i sprawdź tytuł. Trzymaj dwa pliki, aby przetestować różne profile ładowania. Zapisz daty wejścia i wersję programu w porównaniu. Przy odzyskaniu sesji zamkniętej bez oczekiwanego oszczędności sprawdź, która wersja jest otwarta przed przyjęciem odzyskiwania. Zapisz odzyskany kopię oddzielnie i porównaj najnowsze zmiany.

<a id="disposizione"></a>
### Rozkład i klawiatura

Panel projektu pomaga identyfikować i wybrać obiekty. Właściwości zmieniają aktywny obiekt. Zamknięcie drzewa trwa przez fazy zmian wewnątrz okna. Po ponownym otwarciu, Projekt i Właściwości powrócą na ich odpowiednich stronach lub razem po prawej stronie w krótkim oknie. Szerokość kolumny i ręcznie na etapie Opcje sprawdzania można przywrócić z lokalnego profilu. Filtry kontrolne i bieżąca kolejność należą do okna. Nie polegać na dwóch oknach synchronizujących preferencje w czasie rzeczywistym.

W przypadku powtarzalnej pracy zapisuje nazwę polecenia, a także skrót. W polu tekstowym Undo może wpływać na projekt, który jest edytowany. Potwierdź lub opuścz pole przed odstawieniem geometrii. Jeśli skrót pojawia się nieaktywny, przeczytaj przechowywane połączenie i sprawdź najpierw skupienie, fazę i wybór.

<a id="i-capitoli"></a>
## Rozdziały

1. [Modelowanie](1-modello.md): miejsce, budynki, podłogi, wykluczenia, rozkład modułów.
2. [Instalacja](2-impianto.md)Inwerter i struny.
3. [Produkcja](3-producibilita.md)Zegarek roku, godziny na godzinę, wyniki, straty.
4. [Zużycie](4-consumi.md)gdzie pochodzi konsumpcja i jej forma.
5. [Bilans i ekonomika](5-bilancio.md)• samodzielna konsumpcja, rachunki, przepływy pieniężne.
6. [Raport](6-relazione.md)i dostawcy .
7. [Weryfikacja](verifiche.md)Źródła, źródła i poziom.
8. [warsztat projektowy](laboratorio.md) z jedenastoma plikami ćwiczeniowymi.
9. [Odniesienie do polecenia](comandi.md) z default shortcuts.
10. [Podręcznik operacyjny dla agentów](agente.md) dla klientów Meridio i MCP.

<a id="come-chiedere-aiuto"></a>
## Jak poprosić o pomoc

- **Pomoc kontekstowa** Kliknij znak pytania obok grupy właściwości lub wyniku. Pudełko pomocy wyjaśnia element i pokazuje źródło, gdy jest dostępne. Jeśli Meridio jest dołączony, **Zapytaj Meridio** Otwórz rozmowę z projektem pytania. Możesz ją edytować przed wysłaniem.
- Aby uzyskać więcej szczegółów, wybierz rozdział z treści tego podręcznika. Aby przeprowadzić obliczenie, otwórz **Sposób obliczania** Na stronie wyników. Pudełko pomocy nie ma bezpośrednich linków do żadnego z celów.
- **F1** Wyjaśnia pole z naciskiem klawiatury, w całym oknie.
- **Shift+F1** (Co to jest?) przekształca wskaźnik w znak zapytania: następny kliknięcie wyjaśnia, co dotyka.
- **Ctrl+?** Otwórz listę krótkich klawiatur.

Trzy polecenia znajdują się również w menu Pomocy. Klucz F nigdy nie jest jedyną drogą (na laptopach klucze F są często kluczami medialnymi).

**Widok > pełny ekran** (F11) wypełnia ekran bez ramki okiennej i paska zadań. F11 ponownie przywraca okno tak, jak było, maksymalizowane lub w jego pozycji. Esc nie pozostawia pełnego ekranu, ponieważ narzędzia używają go. Okno nigdy nie zaczyna się na pełnym ekranie.

<a id="menu-del-testo"></a>
## Tekst menu

W polu otwórz menu prawym przyciskiem myszy, kluczem menu lub Shift+F10.
Długa prasa jest dostępna, gdy platforma ją rozpoznaje. Menu oferuje węgiel,
Redo, Cut, Copy, Paste, Delete i Select all; nie dostępne polecenia są wyłączone.
Wymagania dotyczące wyboru są stosowane do wyboru. Podczas edycji, krótkie wpisy działają na tekście;
Otwarcie menu zachowuje projekt. Pisma nie mogą być kopiowane.

W tekście czytania można wybrać ekstrakt. Kopiowanie wykorzystuje wybór lub całość
Tekst, gdy nie ma wyboru. Z częściowym wyborem, Kopiuj całość lub Kopiuj wiadomość
Jest również dostępny. W skrócie wartości są kopiowane w całości. W Meridio Bubbles Kopiuj
tworzy czytelny tekst; Kopiowanie jako Markdown pojawia się tylko wtedy, gdy wiadomość ma
Formatuje źródło i kopiuje całą już wyświetloną wiadomość. Tekst jest ustawiony
gdy menu się otwiera, nawet w czasie, gdy odpowiedź nadal przychodzi.

W przypadku liczb, pas i Ctrl+V akceptują dziesiątkową komę lub punkt oraz jednostkę pola
W sumie suffix. Konwersje jednostkowe, takie jak centymetry do metrów, a ekspresje są
Dostępne w ilościach, które już ich wspierają. Niepodległa wartość takiego
jako 1.500, niekompatybilna jednostka, wiele linii lub liczba poza zakresem jest odrzucona
Bez zmiany pola. Właściwą paskę można wyłączyć z jednym Undo.

Tabele kopiują komórkę z jej jednostką lub wybrane rzędy jako TSV, w wyświetlonym porządku.
Charty kopiują aktywny punkt z jego serii i jednostek; formuły oferują formułę kopiowania
i LaTeX. Sprawdź zapamiętaj Ask Meridio; kopiowanie kolejki zawiera jego szczegóły i źródło,
Bez duplikatów

<a id="impostazioni"></a>
## Ustawienia

Otwórz **Archiwum > ustawienia** z `Ctrl+,`. Wyznacz jedną wartość w jednym czasie. Preferencje obowiązują natychmiast. Użyj ostatniej zmiany, aby wrócić. Odzyskiwanie deficytów wpływa na bieżący sekcja i wymaga potwierdzenia. Lokalne ustawienia profilu mogą się różnić w innym komputerze.

<a id="scrivania"></a>
### Wyświetlanie, nawigacja i klawiatura

w **Wygląd** Wybierz temat, akcent, tło, czcionkę, rozmiar tekstu i gęstość listy. Zwiększ rozmiar typu podczas przeglądania tabeli z długimi jednostkami, a następnie sprawdź czytelność. Dostosuj ikonę, kolor i drugi kolor. Na laptopie rozważ pozycję paska narzędzi, pasek menu i pomieszczenie dla Pomocy. Zmniejszanie ruchu lub przejścia fazowe, w razie potrzeby. Rozróżnić wyświetlacz pasów od zadania elektryczne.

w **Nawigacja** Spróbuj styl myszy, orbity i centrum orbity w jednym rogu. Z pivotem wyświetlonym na poduszce, zoom i sprawdź, czy odniesienie pozostaje pod wskazującym. Mapa ziemi wykorzystuje usługę mapy. w **Klawiatura** Znajdź działanie według nazwy, przypisuj jego skrót, rozwiąż konflikty i przetestuj je po opuszczeniu pola wyszukiwania.

<a id="consensi"></a>
### Prywatność, pozwolenia i zewnętrzne źródła

**Rozstrzygnij przed otwarciem.** W przypadku lokalnej pracy sprawdź globalny przegląd witryny, pogoda, płyty i aktualizacje switches w Privacy. Wykorzystaj projekt rezerwowany. Wyłącz zewnętrzne połączenia i pracuj z sprawdzonymi lokalizacjami. Rezerwacja to polityka dostępu do aplikacji. Aby chronić eksportowane kopie i udostępnione foldery, musisz również kontrolować miejsca docelowe i zezwolenia.

**Adresy .** W wyszukiwarce wpisany tekst jest wysyłany do Nominatim. W projekcie rezerwowym wchodzą koordynacje lokalnie. Sprawdź przegląd strony przed rozpoczęciem. Nazwa danego projektu nie określa jego pozycji.

**Mapy .** Wnioski o obsługę mapy ujawniają obszar na ekranie. Jeśli mapy są globalnie niepełnosprawne, tylko grant projektu jest niedostateczny. Projekt potrzebuje także własnej zgody. Włókna może pozostać widoczna po odwołaniu. W mapach wybierz źródło początkowe, sprawdź źródła mapy i dostosuj wiązek mapy do kontrastu linii. Unikaj udostępniania przystosowanych adresów URL zawierających autentyki.

**Pogoda .** PVGIS otrzymuje współrzędne. Aby umożliwić tę usługę tylko na rezerwowanym projekcie, utrzymaj mapy i umożliwiaj dostęp do pogody oraz grant projektu. OneBuilding Fallback ma również własne zezwolenie. Wybór stacji odbywa się lokalnie, a dostawca widzi zapytanie o archiwum. Sprawdź pochodzenie na wyniku. W przypadku istniejącego EPW porównaj okres i odległość przed jego zastąpieniem.

**asystentów .** Rozróżnić lokalny model, profil chmury i klient MCP. Wniosek o pozwolenie na mapę nie pozwala na żadną z nich. Sprawdź czytania, załączniki i odbiorcę nawet wtedy, gdy klient działa na tym samym komputerze. Klient może przekazać treści do odległego dostawcy. Odwołanie zgody ogranicza przyszłe komunikacje bez odwołania danych już wysłanych.

<a id="operativo"></a>
### Rozmowa, sprawozdanie i wydajność

w **Asystent** Decyduje się, czy przygotować Meridio na startu i dotknąć rozmowy z paneli. Dla pływacej bąbelki dostosuj szerokość i wysokość przed przeglądaniem dwóch widoków. Sprawdź lokalny model i typ serwera, profily chmury i zgody. Jeśli odpowiedzi mówione są włączone, wybierz silnik dźwiękowy, głośnik, punkt i prędkość. Dla lokalu Kokoro sprawdź model i tłumacza Python. Test z wypowiedzią bez danych projektu.

w **Raport** ustaw profil projektanta do użytku dla projektów bez własnego wyboru. Sprawdź kierunek w otwartym projekcie. Szczegóły projektanta, profil regulacyjny i wybór rozdziału to trzy oddzielne ustawienia.

w **Wydajność** Zacznij od automatycznego zarządzania pamięcią. Dla dużego kampusu spróbuj oszczędzać pamięć i sprawdź jakość 3D krawędzi oddzielnie. Dla kalkulacji roku tła ustaw się czas idle przed rozpoczęciem i liczba procesów. Na laptopie sprawdź również czekanie na baterii. Aby zmierzyć efekt powtarza się ten sam czyn bez zmiany geometrii lub pogody między próbami.

<a id="clienti-e-commesse"></a>
## Klienci i zadania

**Archiwum > Klienci i prace** wyświetla trzy kolumny: klienci, prace i szczegóły z powiązanych projektów i folderów. **Nowy klient** i **Nowe zlecenie** Dodaj je bez oddzielnych okien. Kod pracy ma pięć cyfr i pozostaje tekstem, zachowując wiodące zery. Rejestr jest bazą SQLite na komputerze, z transakcjami i `.bak` Kopiowanie aktualizowane po każdym pisaniu. Jeśli baza danych nie może być otwarta, Meridiana ostrzega bez przesłuchania i używa tymczasowego rejestru, więc projekty pozostają w stanie użyć.

w **Archiwum > Nowy**, pod opcjonalnymi danymi, wybierz klienta i pracę. Nazwa klienta wchodzi w raport. Zastrzegona praca zatrzymuje wyszukiwanie online i wyświetla się, jak tylko ją wybierzesz. O oszczędności Meridiana łączy plik z pracą i wpisuje identyfikator serii do projektu, z formatu 18. Oszczędzanie R02 i ponowne otwarcie R01 zachowuje ten sam link.

**Archiwum > Otwarte** Otwarcie projektu Meridiana (.mer) lub projektu PVsyst (.PRJ, również przy użyciu Ctrl+I). Projekt PVsyst i jego warianty stają się nowym projektem; Meridiana najpierw mówi, co zbliżał lub nie mógł znaleźć. Inne pliki są importowane w razie potrzeby: model IFC w Modeling (z budowy przycisk spadek, Z IFC), moduły PVsyst (.PAN) i inwerterów (.OND) z ich katalogów w Plant (Import z PVsyst...), typowy rok PVGIS i horyzont w Produkcji, kurwa obciążenia w Konsumpcji, obraz pod rysunkiem z menu tła na pasku planu.

<a id="registro"></a>
### Rejestracja i udostępniane foldery

Na stronie rejestru, **Połącz folder…** Dodaj istniejącą folder do pracy bez przeniesienia plików. Każdy folder ma swoją skrzynkę kontrolną. Tylko wtedy, gdy jest on włączony, Meridiana pisze i aktualizuje `.meridiana-commessa.json`. Wyłączanie go usuwa manifest i jego kopię. Praca rezerwowana nigdy nie ma manifestu. Jeśli folder jest niedostępny, zostanie wyświetlony błąd i operacja zostanie wycofana na następnym wpisie bez zatrzymania innych folderów.

**Eksportuj rejestr…** Tworzy JSON klientów, miejsc pracy, projektów i folderów. Jeśli zawiera zastrzeżone prace, Meridiana ostrzega, że plik nie jest szyfrowany przed jego napisaniem. Pliki zgody nie podróżują w pliku: pozostają lokalne, a importowana folder zawsze zaczyna się bez manifestu. Zmiana pracy i pracy wymaga nowego zgody. **Importuj rejestr…** Pierwszy pokazuje nowe, aktualizowane, nie zmieniane i konfliktowe rekordy. **Zastosuj import** Złącza się identyfikatorem i utrzymuje rekordy nieobecne z pliku. Nieprawidłowe kody, ścieżki lub pola blokują wszystko, bez milczących duplikatów lub częściowych pisania.

<a id="posa-pensiline-e-modello-bim"></a>
## Rozkład, kanopy i model BIM

i The **Modelowanie** Faza jest tylko dla modelu: edycja, rysunek (budowanie, z szablonu, kanopy, płyta, rysunek, wykluczenie) i precyzja. Moduły są włączone do **Instalacja** w fazie, w modułach porządku, wrodzonych, przechowywania. Grupa Modułów ma jeden przycisk, **Układ** (S), który przyciąga podłogę z jej modułami. Menu ma również **Rząd modułów** i L , **Obszar z automatycznym rozmieszczeniem** (obszar wypełniony automatycznym układem z marginesami, zasadami straży pożarnej i mocą docelową, tym samym wejściem jak kliknięcie prawym na dach), **Wypełnij** i **Opróżnij** (w wybranym podpolu, jak w jego menu).

Dla par wschodnie-zachodnie wybierz pary wschodnie-zachodnie, które gromadzą się w podłogi Właściwości, a następnie **Wypełnij** lub **Rząd modułów**. Projekt elektryczny oddziela dwie kierunki.

**Zadaszenie** Struktura ta jest wyciągania: przestrzeni na rzędy, jednej lub dwóch rzęs, szerokości i głębokości przestrzeni, jasnej wysokości, śruby, obrotowej i kolumn (zaczerpane na jednej rzędzie lub na dwóch rzędach). Kolumny i błyskawice pojawiają się w widoku 3D, cieniach, raporcie i IFC. Następnie umieścić moduły w zakładce prawym kliknięciem na kanopy (na planie lub w widoku 3D): **Moduły na kabinie…**. Kontrole strukturalne nie są włączone.

i The **Płaszczyzna pomocnicza** Można go również włączyć na istniejącym podłogie: wysokość centrum, wzdęcia i azimuth są niezależne od krawędzi otrzymanej modeli. Po niepełnosprawności pozostają przechowywane, a oryginalna referencja budynku/piczu ponownie obowiązuje. Poruszanie się i obrotowanie podłogi również porusza samolot. Podczas importu IFC powierzchnie, które nie mogą być dokładnie reprezentowane przez granicę pola, generują wyraźne obszary pomocnicze w podsumowaniu, początkowo bez modułów.

Eksportowany IFC4 zachowuje identyfikatory modułów, typy i właściwości katalogu/layout/plantu. Auxiliary to wirtualne referencje, oddzielone od elementów zbudowanych. Właściwości IFC nie są automatycznie obliczane na rodziny parametryczne Revit. i The `.mer` Projekt zawiera dane i zasoby; schemat 20 zachowuje tożsamość BIM, wspierające samoloty i fizyczne grupy modułów na optymalizatorach.

<a id="dimensionamento-e-limiti-del-calcolo"></a>
## Ograniczenia rozmiaru i obliczeń

**Rozmiar** Wyszukiwanie inwersów i strun w wykluczonej pracy. Jeśli w tym czasie zmienisz projekt, wówczas wcześniejsze propozycje nie będą realizowane. Kryterium preferuje mniej inverterów, a następnie mniej modeli, a następnie najbliższy stosunek DC/AC. W wyszukiwarce sprawdzają się globalne zadania w ramach dostarczonych ograniczeń i katalogu, z ogłoszonym budżetem. Jeśli nie skończy, nie stosuje ani opcji jako optymalnej, ani nie deklaruje rozwiązania niemożliwego. **Zaproponuj** i **Uzupełnij** również wykonywać zlecane zadania i utrzymywać połączenia do momentu zakończenia nowego wyszukiwania i jest sprawdzony. Jeśli wtyczki są niewystarczające, mogą one połączyć niektóre moduły i zgłosić, ile pozostaje odłączone; **Rozmiar** Wymaga to rozwiązania dla wszystkich modułów. Liczba MPPT, fizyczne pary łączników i wspólne limity bieżące to odrębne informacje. Wprowadzenia na tym samym MPPT dzielą napięcie operacyjne. Ograniczenia warunkowe na liczbie strun są stosowane, gdy są obecne w arkuszu danych modelu.

Nieprzekazany moduł nie przyczynia się do produkcji. Shade wpływa na powszechny przepływ łańcucha: nie wyłącza wszystkich modułów po tym, jak jest w ciemności. Obliczenia łączą próbkowane charakterystyki prądowo-napięciowe grup ogniw, diod obejściowych, łańcuchów i układów MPPT. W przypadku braku wewnętrznego wykresu producenta, pozycje komórkowe i połączenia są deklarowane przypuszczenia. Hot spots, reverse avalanche i własny firmware nie są symulowane; porównania numeryczne nie zastępują pomiarów eksperymentalnych.

Dwa moduły na jednym optymizatorze dzielą swój MPPT. w menu strumieniowym, **Moduły na każdym optymalizatorze** Rozróżnia pary i pojedyncze moduły. Grupa jest zachowana po usunięciu i odwróceniu struny. Wspierane modele SolarEdge stosują dokumentowane limity wejścia i wyjścia na godzinę. Nieobecne dane i nieoparte architektury są zgłaszane. Każdy inwerter ma swoją konwersję i ograniczenie: pojemność rezerwa na innej jednostce nie kompensuje jej klizny. Raport i CSV dają wyniki na inwerter; przypuszczenia pozostają w **Jak jest obliczany > Co model nie zawiera**.

<a id="prodotti"></a>
### Katalog danych i przechowywanie

Okna katalogowe pozwalają dodać osobiste produkty, skopiować jeden, aby go poprawić i porównać dwa do czterech kolejek. Każdy zapis osobisty wymaga podstawowych danych i źródła. Human Review nie dziedziczy wcześniejszych świadectw, że wartości zostały sprawdzone. Dodatkowe pola techniczne są obecnie edytowane w JSON z wyjaśnionymi jednostkami. Nie można wybrać niezgodnego z rekordem.

Ustaw układ w zakładzie, obok inwerterów. Złączenie AC wymaga własnego konwertera; Złączenie DC wymaga hybrydowego konwertera, udokumentowanego parowania i napięcia, przepływu, mocy i ilości. Sam marka nie jest kompatybilna. W przypadku równoległych ilości wymagają ogłoszonego limitu. Zostaw rekordy jednej nie do przyjęcia zmiany. Wyniki pozostają w równowadze energetycznej i gospodarczej. Obecny model wykorzystuje równowartość AC-bus i ogólną wydajność wprowadzoną przez projektanta: nie odzyskuje utraconego energii PV, aby sklipać się na stronie DC.

<a id="esportazione-della-variante-fv"></a>
## Wywożenie PV

**Archiwum > Eksportowanie wariantów PV (JSON) ...** Zostawia niezależną kopię aktywnej warianty w otwartym jądro PV 0.1.0. Aby wyeksportować inną wersję, wybierz ją i uruchom kolejną polecenie, wybierając nowy plik. JSON zawiera umieszczone moduły, grupy rozmiaru, konfigurowane inwertery i reprezentatywne połączenia, w kolejności przepływowej linii Meridiana. Ten rozkaz nie potwierdza polarności terminalnej.

Rozszerzenie dokumentu zawiera listę pokrycia i pominięcia, w tym inne dane, struktury, optymalizatory, wyniki i załączniki. Stałe raki są reprezentowane przez ich modularne linie. W innych podpolach każda tabela wymiany odpowiada kolejce i jej twarzy. i The `.mer` Projekt przechowuje dane o pracy.

Następne wywody wykorzystują `pv-export-identities` rejestr w danych profilu Meridiana. Utrzymuj rejestr, aby kontynuować eksport z tymi samymi identyfikatorami. Automatycznie umieszczone moduły są identyfikowane przez ich sloty sieciowe. Identyczne, niewierzone wrogi mogą być rozróżniane tylko jako liczone jednostki. Identyfikacje, których format nie może odróżnić, takie jak zastąpienie tym samym kluczem między eksportami, muszą być sprawdzone wobec projektu źródłowego.

W przypadku otwarcia wariantów źródłowych w uratowanym `.mer` projekt, wykorzystanie **Plik > Importowane połączenia PV (JSON) ...** porównanie wniosku z przeglądem wyeksportowanym z tego samego profilu. Przegląd pokazuje pokrycie, zmiany do celów MPPT i porządek serii dla istniejących pasków i konfliktów. Każdy strzałek zachowuje swoje moduły. Jeżeli nie ma żadnych konfliktów, **Zapisz kopię projektu…** Zmiany wprowadzamy do nowego pliku.

Ponowne eksportowanie kopii zachowuje zgodne z opcjonalnymi rozszerzeniami i przynosi otrzymane wyniki jako historyczne rekordy z ich wstępnymi trawnikami. Niezgodna zależność, nieznana krytyczna rozszerzenie lub zmiana pliku po przeglądzie zapobiega blokowaniu.

<a id="profili-della-relazione"></a>
## Raport profili

W pełni i kompaktowo, wybierz **Prezentacja dla klienta**, **Przegląd projektu elektrycznego** lub **Energia i założenia**Następnie dostosowuj rozdziały. Trzy nowe profily utrzymują kontrolę. Tabele powtarzają swój tytuł na stronach, a listy stanowią formuły, wpisy, jednostki, źródła i wyniki.

<a id="come-leggere-i-numeri"></a>
## Jak czytać liczby

Każda liczba mówi, skąd pochodzi, z jednym z sześciu typów źródłowych: wartość wprowadzona; standard Meridiana, zidentyfikowany jako taki; dane (PVGIS, arkusz danych, katalog); standard z edycją, artykułem i stroną; opublikowany model (Perez 1990, termiczny model PVsyst); wynik poprzedniego kroku. Jak jest obliczany, na każdej stronie wyników, pokazuje kroki z formułami. Raport PDF zawiera je i zawiera wartości nadal na ich wady na końcu.

<a id="meridio-lassistente"></a>
## Meridio, asystent

Aby spróbować Meridio, wybierz obiekt i zapytaj „Który wpis w tym sprawdzeniu jest nadal szacunkiem?” Otwórz cytowany źródło i porównaj go z pola w oknie. W przypadku proponowanej zmiany, poproś o obiekt, aktualną wartość i nową wartość. Sprawdź różnicę przed jej zastosowaniem.

- **Meridio** Na pasku statusowym rozciąga się postać. Ta opcja jest udostępniana w ustawieniach i zapamiętana przy ponownym uruchomieniu.
- **Ctrl+L**, lub kliknięcie na postać, otwiera rozmowę. Meridio czyta projekt (kontroly, wyniki, zasady, podręcznik) i odpowiedzi z źródłami. Jeśli liczba pochodzi z deficytu lub szacunku, to tak mówi. Nie zmienia się nic samodzielnie: proponuje, a zastosujesz propozycję jednym kliknięciem i odwołujesz ją Ctrl+Z.
- **gdzie są standardy i granice**: tylko z źródeł połączonych z programem, a mianowicie przepisów i kontroli ze swoimi źródłami, 80 działań w Allegato I DPR 151/2011, niniejszy podręcznik i dokumenty dołączone do Ciebie. Odpowiada najpierw na pytanie, a następnie mówi, na co polega i na jakich danych projektu czyta. Jeśli odpowiedź zależy od brakujących danych, wyjaśnia każdy przypadek i prosi o te dane. Jeśli nie ma źródła, to tak mówi i nazwa dokumentu, który go dostarczy. Nie pisze z pamięci żadnej figury.
- **Wybierając model.** Meridio wykorzystuje lokalny model na komputerze podanym. w **Ustawienia > Asystent** Możesz skonfigurować profil w chmurze dla GPT / OpenAI, Claude / Anthropic, Qwen / Alibaba Cloud, Gemini / Google, Kimi / Moonshot, Mistral lub DeepSeek. Sprawdź model i adres API, wprowadź klucz i udziel zgody wybranemu dostawcy. W przypadku rezerwowanego projektu Meridio wykorzystuje tylko lokalny model.

<a id="allegati"></a>
### Dokumenty i obrazy w rozmowie

Meridio obsługuje dokumenty PDF z tekstem oraz pliki TXT, MD i CSV w UTF-8. Można je przeciągać do okna. Obowiązują limity czterech plików, 10 MB na plik, 40 stron na PDF i łącznie 60 000 znaków. Ekstrakcja jest lokalna; skanowanie wymaga OCR najpierw. Tekst jest wysyłany tylko z wiadomości. Używanie chmury wymaga konkretnego zgody nawet wtedy, gdy późniejsza wiadomość przesyła dokumenty już w rozmowie. Projekty pozostają lokalne. Kiedy rozmowy zawierają dokumenty, narzędzia działające na projekcie są wyłączone: rozpocznij nową rozmowę, aby je ponownie używać. Zaproponowana karta pozostaje projektem do przeglądu.

Meridio widzi również obrazy (PNG, JPEG, WebP, GIF): użyj Attach..., wyciągnij je do czatu lub wklej Ctrl+V w polu. Przycisk obrazu obok Attach... pokazuje widok fazy, jak go widzisz, bez bąbelki i okien. Przed wysłaniem obraz jest zmniejszony na komputerze (najdłuższa strona 1568 px, brak metadanych, maksymalnie 5 MB). Chmura prosi o zgodę za każdym razem: zdjęcie ekranu może wyświetlać adresy i nazwy, które aliasy nie obejmują. Lokalne użytkowanie wymaga modeli z wizją (Gemma 4, Qwen VL, LLaVA); jeśli model nie może zobaczyć, Meridio tak mówi.

<a id="progetti-e-attività-locali"></a>
### Lokalne projekty i zadania

- Meridio wyszukiwania `.mer` pliki w folderach powiązanych z pracami. Indeks pozostaje na komputerze i aktualizuje się w tle. Wyszukiwanie według tekstu, pracy, klienta, typu, mocy, daty lub odległości. „Najnowszy podobny strzał” pokazuje tylko jedną ważną recenzję na serię i wyjaśnia typ, moc, montaż, wklejanie, odległość i recenzję. Pomaga Ci wyszukiwać; nie jest to ocena techniczna.
- Przed otwarciem Meridio pokazuje kartę z ścieżką i przegląd. Tylko **Otwórz** Zwyczajnie przyjmuje się dochodów, z zwykłym tempem do ratowania lub odrzucenia niewybawionej pracy. **Anuluj** W tym momencie zachowuje się zarówno projekt, jak i karta.
- **Lista zadań** czyta tekst, datę i stan z lokalnego rejestru. Tworzenie i ukończenie zawsze przechodzi za pomocą karty potwierdzenia. Meridio nie wykonuje zadań samodzielnie.
- Indeks pozostaje na Twoim PC. W przypadku wyszukiwań za pomocą modelu chmury Meridio wyklucza z wyników zastrzeżone projekty i zastępuje uznane nazwy, ścieżki i kody pracy aliazjami. Pytania dotyczące projektów rezerwowanych pozostają na komputerze. Kiedy przechodzisz z lokalnego modelu na chmury lub zmieniaj dostawców chmury lub adresy API, Twoja pierwsza wiadomość rozpoczyna nową rozmowę bez przesłania poprzedniej historii.

<a id="un-modello-locale-in-pochi-passi"></a>
### Lokalny model w kilku krokach

Archiwum > Ustawienia > Asystent > **Lokalne modele na tym komputerze** automatycznie znajdą programy obsługijące modele (Ollama, LM Studio, llama.cpp, Jan, Lemonade, Docker Model Runner, wszelkie serwery zgodne z OpenAI). Powiedział, które są w bieżąco i które są tylko zainstalowane, wykazuje modele i zaleca lekki model, który może używać narzędzi: wśród odpowiednich modeli preferuje ten, który pasuje do pamięci graficznej lub pozostawia więcej RAM wolne.
- **Użyj** Wprowadza typ serwera, model i typ serwera do pola. Wybór jest aktualny i natychmiast się zaoszczędza.
- **Test** zadaje krótkie pytanie: musi zwrócić połączenie narzędzia, jak te Meridio używa. Pierwszy raz model ładuje się z dysku; może to zająć minutę.
- **Jeśli nic nie jest zainstalowane**, strona daje kroki z poleceniami do kopiowania: zainstalować Ollama (z ollama.com/download, lub `winget install Ollama.Ollama`i pobierz model odpowiedni dla komputera, na przykład `ollama pull qwen3.5:9b` na komputerze z 32 GB pamięci RAM i 8 GB karty graficznej. Ollama nie potrzebuje innego ustawienia: Meridiana wymaga kontekstu i nie jest w stanie rozmyślać siebie.
- Jeśli chcesz mieć plakat.cpp: `winget install llama.cpp`A potem `llama-server -hf unsloth/Qwen3.5-9B-GGUF:Q4_K_M -c 16384` (portu 9931 jest default Meridio).
- Jeśli lokalny model nie odpowiada podczas zadawania pytania, Meridio znajdą inny model na komputerze i oferują go za jednym kliknięciem.

- Zalecenie default jest **Qwen3.5-9B**, pobieranie około 6.6 GB, szacuje się, że pasuje do karty graficznej 8 GB; z niewielką pamięci sugeruje 4B. Został zachowany wyraźny wybór. Większe modele są dostępne do wyboru.
- Otwieranie Meridio lub skupienie pola zapytania przygotowuje lokalny model w tle, jeśli nie jest już ładowany. **Przygotowywanie modelu…** pojawia się w polu: można wpisać i wysłać; pytanie czeka na przygotowanie. Jeśli wolna pamięć jest niewystarczająca lub nie może być odczytana, przygotowanie jest przestałe i pole wyjaśnia dlaczego; nadal można wysłać pytanie.
- **Przygotuj Meridio po uruchomieniu programu**W ustawieniach > Asystent jest wyłączony pod standardem. Po zainstalowaniu, praca rozpoczyna się trzy sekundy po otwarciu okna, przy niskim priorytetem w skrzyni roboczej, z tym samym kontrolą pamięci wolnej.
- Windows udostępnia model na tym samym serwerze. Ollama utrzymuje ładowanie przez 30 minut; zamknięcie Meridiana nie odładuje, ponieważ inne okno może go używać.

<a id="installare-e-aggiornare"></a>
## Instalacja i aktualizacja

- **Windows**• The `meridiana-setup-vX.Y.Z-windows-x64.exe` Instalator z publikacji na GitHub instaluje program tylko dla Ciebie, bez praw administratora, i otwiera `.mer` Pliki z Meridiana. Przenośny zip to ten sam program w folderze. ustawienia pozostają w `%APPDATA%\Meridiana`, odzyskiwanie kopii i cache w `%LOCALAPPDATA%\Meridiana`Odinstalowanie nie dotyka ich.
- **Linux** · W przypadku Flatpak sprawdź pochodzenie magazynu i stabilny oddział. W przypadku nowej instalacji ze wspólnego repozytorium użyj zdalnego repozytorium `neitela` z plikiem opisu `https://flatpak.neitela.com/neitela.flatpakrepo`. Jeśli repozytorium `neistar` jest już skonfigurowane, korzystaj z niego dalej bez dodawania `neitela`. Identyfikator oddziału jest `io.github.daniel_g_carrasco.meridiana//stable`.
- **Meridio.** Wykorzystuje lokalny model dla projektów rezerwowanych. Jeśli wybierzesz model w chmurze, dostarczysz klucz API i zgodę, Meridio wysyła rozmowę i dane, które czyta do odpowiedzi, takie jak podsumowania, kontrole i wyniki, do konfigurowanego adresu API dla projektów nie rezerwowanych. Zastępuje rozpoznawane identyfikatory z aliazami i pyta przed wysłaniem wyciągniętego tekstu dokumentu i załączonych obrazów, w tym kiedy ich przesyła w tym samym rozmowie. Zdjęcia mogą wyświetlać nazwy lub adresy. Meridio wysyła ten treść bez przesyłania pliku projektu.
- **Klienci MCP** i The [Czytanie tylko serwer](#server-mcp-in-sola-lettura) umożliwia klientom czytanie wykazanych projektów poprzez obsługę, pod warunkiem zezwoleń na dostęp do projektów rezerwowanych. Podsumowanie może zawierać nazwę projektu, adres witryny i nazwy budynków. Klient może przekazywać dane do usług zewnętrznych, w tym usług w chmurze. Zmiany wymagają [Otwarte okno Meridiana](#sessione-aperta-di-meridiana) z edycją dołączona do sesji. Podstawowo Meridiana prosi o potwierdzenie każdej akcji. Możesz zaufać sesji w granicach opisanych tam.

<a id="aggiornamenti-documenti-e-assistenza"></a>
## Aktualizacje, dokumenty i wsparcie

W ustawieniach > Prywatność można umożliwić sprawdzenie aktualizacji i, na zainstalowanym systemie Windows, automatyczną instalację podpisanych aktualizacji. Projekt z niewypłaconymi zmianami blokuje instalację; można anulować pobieranie lub wycofać zgodę. Portable i źródłowe wersje są aktualizowane ręcznie. Flatpak śledzi skonfigurowany magazyn i centrum oprogramowania systemu: nowy numer wersji na GitHub nie udowadnia istniejącego instalowanego Flatpak.

W pomieszczeniu Pomoc lub Archiwum > Pomoc można rozpocząć prowadzoną trasę i przygotować raport problemowy. Meridio rozpoznaje również "Start the guided tour" i "Report a bug" bez połączenia z modelem. Turniej można przerwać, przerwać i ponownie odtworzyć; nie zmienia projektu. Aby spróbować bez menu: `meridiana --tour 5` otwiera się w piątym kroku (numer lub nazwa kroku); `meridiana --tour nuovo` Zaczyna się od pierwszego startu. Używają ustawień tymczasowych i nie dotykają ich. Raport wyścigu pokazuje edytowalny projekt, z opcjonalnymi danymi systemowymi, kontekstem i wybranym liniami diagnostycznymi. Maski wstępne rozpoznają ścieżki i potwierdzenia: zawsze sprawdź. Projekt Open GitHub otwiera formularz publiczny bez przesłania sprawozdania. Możesz skopiować lub zapisać projekt w nowym pliku.

<a id="server-mcp-in-sola-lettura"></a>
## Serwer MCP

Rozróżnić odczyt z autoryzowanego pliku od połączenia z otwartym oknem. Przed napisaniem pisma operacyjnego, przeczytaj [Rękawiczka agenta](agente.md).

<a id="lettura-del-progetto-salvato"></a>
### Czytanie projektu zbawionego

Z czekiwania źródłowego, zainstaluj opcjonalne zależności z `python -m pip install ".[mcp]"`. Ustaw klient do rozpoczęcia `python -B -m meridiana.app.mcp` jako oddzielny proces stdio. Absolutne ścieżki do `--profile` i `--allowlist`. Użyj istniejącego profilu poza autoryzowanymi katalogami projektów. Serwer czyta preferencje od `quick-profile/config/config.json` W tym profilu.

Przygotuj prywatną listę JSON, która jest czytelna przez administratorów konta i systemu. Wykaz indywidualnych plików do zezwolenia. Wprowadź każdą obsługę `python -c "import secrets; print(secrets.token_hex(16))"` i zastąpić wartość w przykładzie Windows.

`{"version": 1, "projects": [{"handle": "4591fe12c4ec5f2cb025f8df87af504a", "path": "C:\\MCP\\documents\\example.mer"}]}`

Linux ogranicza licencje `chmod 600`. W systemie Windows usunąć dziedzictwo ACL tylko z listy, dać konto do czytania dostępu i utrzymać go jako właściciela. Serwer odmawia udostępnianych list i list z nieodpowiedzialnymi zezwoleń.

Zapewnij klientowi rękę. `get_active_project` otwiera zdjęcie na dysku i zwraca jego przegląd, `headless_read_only` dostępność, dostępność i `dirty=false`. `project_summary`, `read_checks`, `read_selection`, `read_results` i `read_pedigree` Wymaga to przeprowadzenia i przeglądu. `search_manual` czyta publiczny podręcznik za pomocą profilu określonego w prośbie, `it` dla Włoch, `at`, `be`, `ch`, `de`, `es`, `fr`, `gb`, `nl`, `pt`, `generic` Standardowe lub `pl` Dla Polski . Profil określa, które sekcje można znaleźć, niezależnie od języka ręcznego. `read_more` Używa identyfikatorów odpowiedzi, numer strony i oryginalny kontekst. Strony pozostają w 16 KiB, wygasają po pięciu minutach i mogą być odczytane przez proces wydania.

Brak rocznych wyników i obliczenia zwrotu `not_computed`. Niewypłacone kontrole powrotu `pending`. Wybór jest pusty z powodem `headless_no_selection`. Dostępne liczby zachowują swoje jednostki i proporcje.

w **Ustawienia > Prywatność > MCP dostęp do projektów zastrzeżonych**, **Zapytaj** To jest default. Klient musi popierać potwierdzenie. Zgadzenie dotyczy procesu, zarządzania i przeglądu. Jeśli klient brakuje wsparcia, serwer powraca `consent_required`. **Zawsze blokuj** Nie ma zastrzeżonych czytania. **Zawsze zezwalaj** Dotacje do odczytu dostępu do projektów rezerwowanych na liście. W ostrzeżeniu wyjaśniono, że klient może przekazywać dane do usług zewnętrznych lub chmury.

Serwer rejestruje każdy projekt, który jest odczytany w `mcp-audit.log` przed zwrotem danych. Audyt rejestruje niewidoczne identyfikatory, narzędzia, protokoły i wyniki. Jeśli logowanie się nie powiodło, serwer odmawia czytania. Zmiana pliku, listy lub polityki odwołuje dotacje i strony. A `stale_context` Odpowiedź wymaga ponownego otwarcia. Zamknięcie klienta lub stdin kończy proces.

<a id="sessione-aperta-di-meridiana"></a>
### Otwarte okno Meridiana

Otwórz projekt w Meridiana i wybierz **Pomoc > Podłącz asystenta ...**. Wybierz co może zrobić asystent: **Tylko odczyt**lub **Odczyt, nawigacja i zmiany**. Meridiana kopiuje linię z kodem sesji do klawiatury. Pierwszy raz używa **Kopiuj dla Claude Code** lub **Kopiuj dla Codex**, wklej linie w terminale i ponownie uruchomić klienta. W późniejszych połączeniach **Kopiuj kod** Wystarczy też ponowne uruchomienie serwera w klientze. Kod służy jednym klientowi i przestaje działać, gdy okno jest odłączone. Meridiana nigdy nie pisze w plikach klienta.

Z czekiwania źródłowego, zainstaluj opcjonalne zależności z `python -m pip install ".[mcp]"`. Klient rozpoczyna uruchomienie, które Meridiana przechowuje w folderze danych: działa `python -m meridiana --mcp --window clipboard` Z taką samą instalacją jak okno. Z tym **Flatpak** Startujący biegnie `flatpak run --command=meridiana io.github.daniel_g_carrasco.meridiana` Kanał jest pod `$XDG_RUNTIME_DIR/app/io.github.daniel_g_carrasco.meridiana`.

Klient czyta otwarty projekt, w tym nieprzekazywane zmiany. Podstawowo, przed zastosowaniem propozycji, odrzuceniem lub przygotowaniem kroku, Meridiana pokazuje operacje i wartości przed i po w jego oknie. Wybierz **Tak** Aby kontynuować. **Nie** Wybierane są na default. Naciśnienie Enter lub Esc lub pozwolenie 60 sekund przejść bez odpowiedzi również liczy się jako Nie.

Aby uzyskać następne edytucje, tick **Zezwól w tej sesji** w oknie Meridiana przed wyborem **Tak**. Właściwy formularz klienta akceptuje tylko tak lub nie. Na pasku statusu pojawia się otwarty podkładek, podczas gdy zaufanie jest aktywne. Kliknij, aby odwołać zaufanie. Meridiana wciąż prosi o potwierdzenie, aby undo lub przygotować krok ręczny. Ponownie zapyta po 30 automatycznie zatwierdzonych wnioskach w ciągu 60 sekund lub 500 w trakcie sesji.

W przypadku projektu, wybór w **Ustawienia > Prywatność** Aplikuje się . **Zawsze blokuj** Zapobiegają one połączenia. Z **Zapytaj**Przeczytaj ostrzeżenie przed podjęciem decyzji. **Pomoc > Podłącz asystenta ...** Oferta również **Cofnij zaufanie** i **Rozłącz**. Otwieranie innego projektu odłącza asystenta.

| Narzędzie | Operacja otwartych okien |
| --- | --- |
| `open_document` | Przegląd, przegląd i podsumowanie otwartego projektu. |
| `project_summary`, `read_selection`, `read_checks`, `read_results`, `read_pedigree` | Przeczytaj projekt, wybór, kontrole, wyniki i ich pochodzenie w pamięci. |
| `search_manual`, `read_more` | Wyszukaj podręcznik i odzyskaj strony długiej odpowiedzi. |
| `edit`, `fix` | Przeglądaj dopuszczone edycje (budowle, podłogi, wykluczenia, energia, konsumpcja, ekonomia) lub bezpośrednie naprawy czeku. |
| `propose_group` | Znajdują się one w grupie zamówionych `edit` i `fix`. |
| `apply_change` | Wniosek należy zastosować jako jeden krok po potwierdzeniu lub w ramach zaufania przyznanego na sesję. |
| `change_status` | Przeczytaj wyniki wniosku. |
| `undo`, `redo` | Nie poddawaj się lub wykonaj jeden krok zgodnie z zasadami potwierdzenia sesji. |

Jeśli projekt zmienia się między przeglądem a potwierdzeniem, odpowiedź jest `stale_context`Czytaj dalej i przygotuj nowy przegląd. Zmiany MCP wprowadzają historię okna. Użyj **Zapisz**, **Zachowaj jak** lub **Zapisz jako nową rewizję** (Ctrl+Shift+R). Obok poprzedniego pliku powstanie nowy z przyrostkiem `_R01`, `_R02`... i zostawia poprzednie, jak było. Log techniczny `mcp-audit.log`W folderze stanu profilu zapisuje zmiany i odpowiedzi bez tytułów, ścieżek lub wartości projektu. Wnioski do 32 KiB, odpowiedzi do 16 KiB. Okresy zawierające polecenia, obliczenia lub zapytania sieciowe pozostają operacjami okien.
