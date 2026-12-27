# Krytyczna ocena roboczej wersji pracy

Materiał do przygotowania pracy i obrony. Ocena dotyczy [tekstu](Praca.md), [wersji do konsultacji](../output/pdf/Praca_robocza.pdf), programów pomiarowych i zapisów w repozytorium. Nie jest opinią wystawioną przez uczelnię.

## Czy praca jest gotowa do oceny

Tekst można przekazać promotorowi do czytania. Przed złożeniem najważniejsze jest uzgodnienie, czy zatwierdzony temat obejmuje wykonane badania. Cała część doświadczalna dotyczy ustawiania kamery względem nieruchomej kuli w symulatorze. Jeżeli w karcie pozostanie szersze zadanie, recenzent będzie miał podstawę do zarzutu, że praca realizuje je tylko częściowo. Zwiększenie liczby prób w obecnym układzie tego nie zmieni.

## Ocena problemu badawczego

Praca ma sens jako badanie doświadczalne konkretnego układu sterowania wizyjnego. Samo stwierdzenie, że starsza informacja może opóźniać reakcję, byłoby zbyt słabym wynikiem. O wartości pracy decyduje możliwość wskazania, dlaczego w jednych warunkach zmiana wieku obrazu o około 200 ms prawie niczego nie zmieniła, w innych przesunęła korektę o około 1,8 s, a w kolejnych wiązała się z dodatkowym poleceniem. Można to sprawdzić w zapisach współrzędnych z obrazów, kątów i decyzji. Mocną stroną jest też udokumentowanie sytuacji, w której pierwsza interpretacja okazała się zbyt szeroka.

Tytuł roboczy trafnie ogranicza zakres do centrowania nieruchomego znacznika w Gazebo. Przed przyjęciem pracy trzeba uzgodnić to brzmienie i zakres z promotorem oraz z dokumentacją tematu. Do obrony pozostaje pytanie, czy taki zakres jest wystarczający. Za jego przyjęciem przemawiają zaplanowane porównania w blokach, własny pomiar orientacji oraz sprawdzenie dwóch wersji programu w zamkniętej pętli. Wyniki nie obejmują śledzenia ruchomego obiektu ani doświadczeń sprzętowych.

## Co wnosi dodatkowy obrót jednej osi

Na pytanie, czy po wcześniejszym zakończeniu ruchu klatki z postoju dadzą ten sam wynik, odpowiedź jest przewidywalna. To kontrola działania metody. Ciekawsze są dwa przypadki z serii z obrazem. W pierwszej parze zdjęcie wykonano jeszcze w czasie zmiany wartości zadanej, lecz dotarło ono do programu już po jej zatrzymaniu. W technicznym powtórzeniu tej pary oba terminy wyboru wcześniejszego obrazu prowadziły do tego samego zdjęcia. Jeżeli w opisie podać tylko nominalne 200 i 300 ms, oba zjawiska łatwo przeoczyć.

Najpoważniejsze ograniczenie tej dodatkowej serii to liczba przerw w odbiorze. Trzeba odróżnić kompletność wybranych klatek od ciągłości całego okna. Porównanie odebranych obrazów da się odtworzyć także wtedy, gdy brakuje klatki w trakcie rozruchu. Nie uzasadnia to uznania całej próby za ciągłą. Wnioski z otwartej pętli pozostają pomocnicze. Do oceny zachowania regulatora służą wcześniejsze doświadczenia z rzeczywistymi decyzjami programu.

Wartość 45 ms ma uzasadnienie w modelu interfejsu pozycyjnego. Sprawdzenie na nowych przebiegach wykorzystuje wzmocnienie przyjęte wcześniej oraz odczytaną trajektorię zadaną. Zbieżność przebiegów przemawia za tym wyjaśnieniem, ale nie oznacza identyfikacji parametrów silnika. Brak zapisu aktywnego wzmocnienia ogranicza pewność przypisania przyczyny.

## Czy wynik 1,8 s był z góry przesądzony

Po pominięciu korekty program czeka do następnej decyzji. Przy okresie 1,8 s wielkość takiej zwłoki można przewidzieć bez symulacji. Trudniejsze pytanie brzmi, kiedy sterownik pominie potrzebną korektę i czy widać to w ruchu osi, jeśli usunie się wymóg potwierdzania wyniku przez 1,8 s.

Na rys. 10 widać, że różnica czasu pierwszego wejścia mieściła się w granicach jednego odstępu próbkowania. W tych samych sześciu parach ostatnie wejście następowało przy starszym obrazie o 1,790 do 1,800 s później. Ostatnie wejście wyznaczono bez wymogu minimalnego czasu pobytu, na podstawie próbek do końca dwunastej sekundy. To kontrola wykonana po badaniach. Nie jest kolejnym niezależnym doświadczeniem.

Najlepszym przykładem do obrony jest [próba 3 z drugiego bloku serii głównej](dyskusja/wejscia.csv). W chwili wykonania zdjęcia kamera była odchylona o 4,127 mrad przy limicie 3,608 mrad. Na [tym samym obrazie](dyskusja/prog.csv) algorytm wyznaczył 3,81 px przy limicie 4 px. Już w chwili pomiaru obie oceny różniły się. Przypisanie wszystkich odroczeń ruchowi kamery w czasie oczekiwania na decyzję byłoby nieuprawnione. Dla porównania w pierwszej próbie pierwszego bloku obie oceny były zgodne, a po wykonaniu zdjęcia oś opuściła pasmo.

Na rys. 9 dwie klatki mają po 314 ms. Ich wiek jest taki sam, ale czas od początku próby do wykonania zdjęcia i późniejszy obrót kamery są różne. Po obu stronach progu znalazły się dwa wyniki obliczeń. Nie ustalono jednej fizycznej przyczyny tej różnicy. Przekroczenie progu o 0,002 px nie świadczy o takiej dokładności pomiaru.

## Trzy wyniki, które warto umieć sprawdzić

| Pytanie recenzenta | Co wynika z danych | Gdzie sprawdzić |
|---|---|---|
| Skąd prawie 1,8 s różnicy przy zmianie warunku o 200 ms? | Dla 0,2 rad różnice w parach wyniosły od 1,783 do 1,800 s przy fazie 15 ms i od 1,795 do 1,800 s przy 75 ms. Gdy sterownik pominął korektę, następną decyzję mógł podjąć dopiero po 1,8 s. | [Warunki serii głównej](faza/seria_01/warunki.csv), rozdz. 7.3 |
| Czy starsza klatka przyspieszyła ruch o ponad sekundę? | Dla 0,1 rad, fazy 75 ms i pierwszego bloku różnica wyniosła −1,567 s z obrazu, +0,001 s z orientacji i −0,016 s po dopuszczeniu przerwy do 100 ms przy ponownej ocenie. Pierwszej liczby nie można przypisać zmianie dynamiki. | [Różnice, blok 1, próby 3 i 12](dyskusja/roznice.csv), rozdz. 9.4 |
| Czy usunięcie rozbieżności o około 0,7 px rozwiązało problem czasu? | W sześciu parach A i B zmalał kąt końcowy, ale przy starszej klatce w obu wersjach pozostawało odroczenie. Badanie objęło tylko +0,2 rad i fazę 75 ms. | [Porównania w blokach](wspolrzedne/seria_01/pary.csv), rozdz. 9.5 |

## Najpoważniejsze zastrzeżenia

### 1. Przesunięcie początku współrzędnych występuje wewnątrz pętli

Przeliczenie współrzędnych o pół piksela zmienia wynik porównania z progiem dla 4 z 36 drugich decyzji serii głównej i 3 z 12 weryfikacyjnych. W szczególności dotyczy wszystkich trzech powtórzeń warunku 0,2 rad, 75 ms i minimum 200 ms w serii głównej. Zobacz [wyniki dla każdej próby](dyskusja/prog.csv). Utrzymywanie, że konwencja wpływa wyłącznie na zapis wykresu, byłoby błędem.

**Co można obronić.** Wydłużenie czasu zarejestrowanych ruchów pozostaje widoczne po zmianie sposobu ich oceny i przy pomiarze względem kierunku z Gazebo. Odtworzenie tych samych klatek nie rozstrzyga, jak działałby program po zmianie współrzędnych wewnątrz pętli.

**Wynik dodatkowego badania.** W [12 nowych próbach](wspolrzedne/README.md) zmieniono obliczenia już przy pierwszej decyzji. Przy odchyleniu +0,2 rad i fazie 75 ms wszystkie trzy pary ze starszym obrazem wykazały odroczenie w obu wersjach. W każdej z sześciu par wersja B uzyskała mniejszy błąd końcowy. To istotne uzupełnienie, bo samo przeliczenie trzech zdjęć z A sugerowało wydanie wcześniejszego polecenia. Wybór warunku na podstawie poprzednich wyników ogranicza zakres wniosku. Przy drugiej decyzji rzeczywiste wieki zdjęć w A i B różniły się systematycznie. Osobnego wpływu tej różnicy na odczyt z wybranego zdjęcia nie da się ustalić. Doświadczenie nie obejmuje fazy 15 ms, przy której obserwowano dodatkowy ruch. Zgodność trzech odroczeń nie dowodzi równoważności obu programów.

### 2. Zmieniany jest sposób wyboru zdjęcia

Wartość 200 ms oznacza dolne ograniczenie wieku. Wcześniejszy i późniejszy eksperyment dla 0,2 rad i fazy 15 ms wykorzystały w drugiej decyzji różne przedziały rzeczywistego wieku zdjęcia. Nie wolno przypisać rozbieżności między seriami wyłącznie zmianie strony startu. Po obu stronach w nowych próbach wystąpił także dodatkowy ruch. Z żadnej tabeli nie wynika granica stabilności ani dopuszczalne opóźnienie sprzętu.

### 3. Czas centrowania zależy od definicji jego końca

Próg 4 px i czas potwierdzenia 1,8 s mają uzasadnienie operacyjne. Nie wynikają z wymagań konkretnego odbiorcy. Czas potwierdzenia jest powiązany z okresem decyzji. Jeśli po krótkim wejściu w pasmo kolejna korekta wyprowadzi kamerę poza nie, pierwsze wejście zostanie pominięte. To uzasadnia równoległą prezentację kąta końcowego, liczby poleceń i wrażliwości na luki. W rozdziale 9 pokazano także przypadek, w którym pojedyncza luka zmienia interpretację wyniku.

### 4. Powtórzenia i zakres wnioskowania

W serii głównej jest 36 prób, ale tylko trzy powtórzenia każdego warunku i trzy uruchomienia Gazebo. Weryfikacja obejmuje kolejne trzy bloki w węższym zakresie. Porównania dla 200 i 300 ms mają wspólną próbę odniesienia. Liczba klatek nie stanowi liczebności próby statystycznej. Mediany i rozstępy są właściwe do opisu zebranych danych. Nie można z nich wyprowadzić częstości występowania zjawiska w populacji urządzeń ani równoważności wariantów. Wynik 2 z 6 opisuje wyłącznie sześć rozpatrywanych prób.

### 5. Trafność odniesienia i możliwość odtworzenia

Wtyczka Gazebo daje dodatkową obserwację kierunku, niezależną od wyznaczania środka maski. Odczyt położenia sensora i obraz powstają w tym samym modelu. Różnice chwil próbkowania w ruchu wymagają ostrożności. Program zapisał początek decyzji i jej wynik, bez dokładnej chwili publikacji polecenia i bez potwierdzenia przyjęcia przez kontroler trajektorii. Do pełnego rozdzielenia oczekiwania, realizacji rampy i uchybu nadążania brakuje synchronicznego przebiegu odniesienia z prób wizyjnych.

Dla eksperymentów dynamicznych nie zachowano wszystkich klatek RGB. Da się odtworzyć obliczenia od zarejestrowanych współrzędnych. Dopiero nowa rejestracja pozwoliłaby przetestować inny detektor na sekwencji ruchu. Zachowane [obrazy statyczne](weryfikacja/README.md) i [klatka z pilotażu](pilotaz/klatka.png) umożliwiają osobne sprawdzenie segmentacji.

## Ocena rozdziałów po zmianach

- **Rozdziały 1 i 2.** Pytanie badawcze jest mierzalne. Przy ocenie literatury warto oddzielić badania dynamiki sterowania wizyjnego od dokumentacji oprogramowania. Pierwsze uzasadniają przyjęte rozróżnienia, druga pozwala sprawdzić działanie stanowiska. W bibliografii pozostało 12 publikacji i 10 pozycji dokumentacyjnych.
- **Rozdziały 3 i 4.** Model i pomiar rampy wyjaśniają wybór chwil wykonania zdjęć. Wnioskowanie o rzeczywistym napędzie byłoby za daleko idące. Analiza szumu na jednej klatce, zmiana masy razem z bezwładnością oraz dopasowanie do już znanego obrotu pozostały w [materiałach pomocniczych](Proby_pomocnicze.md). Żadna z tych prób nie rozstrzyga głównego pytania.
- **Rozdziały 5 i 6.** Definicje czasu, kąta i odroczenia poprzedzają wyniki. Pilotaż posłużył do sformułowania przewidywań. Jego 18 prób nie należy dodawać do powtórzeń serii głównej.
- **Rozdziały 7 i 8.** Najważniejszy jest wynik weryfikacji. Wydłużenie czasu się powtórzyło, a przewidywane odroczenie wystąpiło tylko w dwóch z sześciu prób. W pozostałych czterech pojawiła się dodatkowa korekta. Drugi kierunek ruchu sprawdzono wzdłuż tej samej przekątnej.
- **Rozdziały 9 i 10.** Ograniczenia porównania wersji programu powinny pozostać we wnioskach. Wynik przeliczenia jednej klatki nie pozwala odtworzyć odpowiedzi zmienionego programu, który już od pierwszej decyzji prowadzi kamerę po innej trajektorii. W próbach obu wersji różnił się też rzeczywisty wiek zdjęć.

## Co udało się odtworzyć

W rozpakowanej kopii archiwum z 27 grudnia 2026 r. ponownie przeliczono pomiary dynamiki i cztery serie centrowania obejmujące kolejno 18, 36, 12 i 12 prób. Po uruchomieniu poleceń z [instrukcji](Odtworzenie.md) wyniki były zgodne bajt po bajcie z archiwum. Wszystkie 21 testów zakończyło się powodzeniem. W 60 próbach z zapisem orientacji czas potwierdzonego wejścia osi pokrywał się z czasem ostatniego wejścia przed końcem obserwacji. Nie uruchamiano ponownie Gazebo.

Załącznik B zawiera 24 różnice czasu z serii głównej i sześć porównań obu wersji programu. W tabeli 12 wynik dodatni oznacza dłuższe centrowanie przy starszej klatce. W tabeli 13 ujemne różnice czasu i błędu przemawiają na korzyść B.

## Co pozostało przed złożeniem

1. Uzgodnić temat, zakres i tytuły w obu językach. Jeżeli zakres zostanie zaakceptowany, pozostawiłbym badania zamknięte.
2. Przeczytać wykorzystane fragmenty publikacji i sprawdzić, czy odwołania oddają sens źródeł. W [notatkach do literatury](Literatura.md) lektury dodatkowe oddzielono od bibliografii.
3. Na podstawie plików z załącznika A samodzielnie odtworzyć przykład z pierwszego rozdziału i jedną parę z tabeli 13. Wyjaśnić własny udział w projekcie, kodzie, analizie i redakcji oraz faktyczny zakres wykorzystania narzędzi pomocniczych.
4. Uzyskać uwagi promotora, potwierdzić dostęp do danych, uzupełnić dokumentację i sprawdzić skład po wstawieniu właściwej strony tytułowej i karty pracy. Szczegóły zawiera [lista przed złożeniem](Do_zlozenia.md).

Dodatkowe doświadczenie miałoby sens przy odrębnym pytaniu o to, czy wersja B ogranicza liczbę korekt przy fazie 15 ms. W dotychczasowym zakresie wystarczy zaznaczyć, że tego nie sprawdzono.
