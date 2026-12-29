# Krytyczna ocena roboczej wersji pracy

Materiał do przygotowania pracy i obrony. Ocena dotyczy [tekstu](Praca.md), [wersji do konsultacji](../output/pdf/Praca_robocza.pdf), programów pomiarowych i zapisów w repozytorium. Nie jest opinią wystawioną przez uczelnię.

## Ponowna ocena z 29 grudnia 2026 r.

Najwięcej do obrony daje porównanie dwóch ruchów, po których kamera po raz pierwszy przechodzi przez pasmo niemal jednocześnie, lecz wraca do niego w różnym czasie. Warto postawić we wstępie pytanie, kiedy obraz z końca obrotu daje inną podstawę do podjęcia decyzji niż obraz dostępny później. Odpowiedź wymaga odróżnienia trzech rzeczy. Są to położenie osi w chwili zdjęcia, wynik detekcji na zdjęciu oraz położenie osi w chwili decyzji.

Najtrudniejsze pytanie recenzenta dotyczy celowego doboru czasów. Rampa trwa 1,5 s, a program ponawia ocenę co 1,8 s. Sięgnięcie o 300 ms wstecz wypada blisko końca rampy już z założenia. Taki dobór pozwala zbadać przypadek graniczny. Nie wiadomo, jak często podobne warunki występują w innych urządzeniach. Kamera pracuje nominalnie z częstotliwością 30 Hz, ale między decyzjami upływa około 54 okresów kamery. Warto nazwać ten sposób pracy serią oddzielnych korekt położenia. W [pracy Liu i współautorów, część 2](https://www.mdpi.com/1424-8220/24/14/4626) analizowano wielokrotne wykorzystanie informacji w szybszej pętli i przewidywanie zmian cech obrazu. Tu program ma wiele nowych obrazów i na potrzeby doświadczenia wybiera jeden z nich. To istotna różnica przy odnoszeniu wyników do literatury.

### Co wynika z ponownego odczytu danych

[Skrypt kontroli](dyskusja/sprawdzenie_oceny.py) korzysta z dzienników decyzji, wyników detekcji i zapisów położenia kamery. W katalogu głównym projektu wystarczy uruchomić `python3 praca/dyskusja/sprawdzenie_oceny.py` z zainstalowaną biblioteką NumPy. Obliczenia nie zmieniają plików z wynikami.

- W 78 próbach sprawdzono 546 decyzji. Zapisane wskazania odpowiadają wybranym klatkom i regule porównania z progiem. Czasy z obrazów zgadzają się z zestawieniami. Dla 60 prób z zapisem osi potwierdzono również czas z geometrii oraz medianę kąta końcowego. Kontrola zaczyna się od wyników detekcji. Bez historii czasu odbioru każdej klatki w tych seriach nie można niezależnie odtworzyć pełnej zawartości bufora w chwili decyzji.
- W sześciu parach serii głównej dla 0,2 rad rzeczywista różnica wieku przy drugiej decyzji wynosiła 163 do 185 ms. Oznaczenie 200 ms określa dolną granicę wieku w jednym wariancie. Przy opisie przykładu z rozdziału 1 warto podać także wynik odniesienia z próby 4 tego samego bloku. Wiek wynosił tam 31 ms wobec 214 ms w próbie 1.
- W dwunastu próbach serii głównej przy minimum 300 ms pierwsza wybrana klatka miała 307 do 326 ms. Kontrola postoju w ostatnich 300 ms przed decyzją nie obejmowała więc tej klatki. Dodatkowe porównanie obu współrzędnych na wybranym zdjęciu ze wszystkimi klatkami z tego okna dało maksymalną różnicę 0 px. Potwierdza to zgodność wskazań na starcie w tych zapisach.

### Jak silnie wniosek zależy od wymaganej dokładności

Po zapoznaniu się z wynikami zmieniono wyłącznie wymaganie przy ocenie już zapisanych kierunków osi. Dla promienia r w pikselach granica kąta wynosi arctan(r/1108,7654). Czas potwierdzenia pozostał równy 1,8 s. Każdy ruch wykonano ze stałym progiem sterownika 4 px. Z tej analizy nie wynika, jakie polecenia wydałby program z inną nastawą.

Różnice poniżej dotyczą czasu wejścia przy minimalnym wieku 200 ms po odjęciu czasu dla najnowszej klatki. Każda kolumna obejmuje sześć par. Weryfikacja obejmuje oba kierunki startu. Wartości podano w milisekundach, od najmniejszej do największej różnicy.

| Promień oceny | Seria główna, 0,1 rad | Seria główna, 0,2 rad | Weryfikacja, ±0,2 rad |
|---|---:|---:|---:|
| 3 px | brak potwierdzenia w obu wariantach | 1780 do 1797 | 1792 do 2142 |
| 4 px | −5 do 5 | 1790 do 1800 | 1797 do 2242 |
| 5 px | −5 do 5 | 1794 do 1802 | 1797 do 2342 |
| 6 px | −5 do 1 | 1799 do 1808 | 0 do 2677 |
| 7 px | −5 do 5 | −2 do 2 | −3 do 2738 |

Dla każdej próby serii głównej wybrano ostatnią próbkę osi ze znacznikiem czasu nie późniejszym niż początek drugiej decyzji. Odchylenie odpowiadało 3,08 do 3,12 px dla startu z 0,1 rad oraz 6,34 do 6,41 px dla 0,2 rad. Podano zakresy ze wszystkich 18 prób dla każdego odchylenia. Są to przeliczone kąty, a nie odczyty detektora. Granica 4 px leży między tymi zakresami. Przy szerszym paśmie 7 px po pierwszym ruchu także większe odchylenie spełniało wymaganie. Mimo późniejszej korekty różnica czasu spadła wtedy poniżej okresu próbkowania osi wynoszącego 5 ms.

W weryfikacji przy 7 px w dwóch parach z odroczeniem różnice wyniosły −3 i 0 ms. W pozostałych czterech parach, w których program wysłał trzecie polecenie, wyniosły od 2530 do 2738 ms. Sama rozpiętość w prawej kolumnie ukrywa tę różnicę. Podział według liczby poleceń powstał po wykonaniu prób. Nie były to oddzielnie losowane warunki. Wyniki uzasadniają opis dwóch przebiegów, bez szacowania częstości ich występowania.

### Decyzje dotyczące zakresu i tekstu

1. **Zachować serię główną, weryfikację i porównanie wersji programu.** W streszczeniach dopisać wynik porównania A i B wraz z ograniczeniem do jednej fazy i jednego kierunku. Wariant B nadal odraczał korektę we wszystkich trzech próbach ze starszą klatką. Zmienione współrzędne i różny rzeczywisty wiek zdjęć nie pozwalają przypisać całej poprawy jednej przyczynie.
2. **Uporządkować rozdziały 3, 5 i 9.** Przedstawić w jednym miejscu plan czterech serii, miary główne, dane rejestrowane w każdej serii oraz sposób parowania prób. Oddzielić elementy opracowane w projekcie od gotowych funkcji Gazebo, ROS 2 i OpenCV. Przenieść opis metody i wyników A/B z dyskusji do części doświadczalnej. W dyskusji wyjaśnić, dlaczego ponowne przeliczenie jednej klatki prowadziło do innego przewidywania niż pełna próba.
3. **Uściślić rozdziały 7 i 10.** Dodać sprawdzenie początkowej klatki oraz krótką kontrolę tolerancji, oznaczoną jako analiza po pomiarach. Zastąpić niejednoznaczne określenie „druga korekta” przez „drugie polecenie” lub „pierwsza korekta po ruchu początkowym”. Ograniczyć opis wyniku 45 ms do modelu interfejsu pozycyjnego. [Dokumentacja wersji Jazzy](https://control.ros.org/jazzy/doc/gz_ros2_control/doc/index.html#notes-on-the-command-interface) podaje domyślne wzmocnienie i zależność prędkości od uchybu. Aktywnej wartości w trakcie prób nie zapisano.
4. **Skrócić opis jednej osi.** Zostawić przykład wyboru innego zdjęcia według czasu odbioru i czasu wykonania. W czterech z pięciu par przy pierwszym podejściu tylko odstępy między odbiorami przekroczyły limit w oknie kontroli. Tylko w trzeciej parze wykryto także odstęp ponad limit między znacznikami zdjęć. Widać to w [dzienniku luk](jedna_os/obraz/luki.csv) po wyborze serii 03, bloków 1 do 5 i kolumny okno równej 1. Nie każdą taką przerwę można nazwać utratą klatki. Po powtórzeniach tylko jedna para spełniła oba kryteria. Szczegóły techniczne mogą trafić do załącznika.
5. **Pozostawić budowę osi USB jako możliwość.** Bez niezależnego pomiaru kąta i bez pętli wizyjnej można sprawdzić powtarzalność położenia znacznika na odbieranych obrazach. Taka próba nie potwierdzi wartości 1,8 s ani dokładności dwóch osi. Nie ma uzasadnienia do dokładania testów masy, szumu, ruchomego obiektu ani rozbudowy scenerii na potrzeby obecnego pytania.

Powyższe uwagi odnoszą się do tekstu z 28 grudnia. Nie zostały jeszcze wprowadzone do rozdziałów ani do PDF. Zestawienie tolerancji jest materiałem do dyskusji, bez zmiany protokołu, pierwotnych tabel i archiwum z 28 grudnia.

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

W próbach centrowania nie zachowano sekwencji RGB. Obliczenia można odtworzyć od zarejestrowanych współrzędnych. Pełne klatki z ruchu są dostępne w osobnej serii jednoosiowej, w której obraz nie wpływał na przebieg ruchu. Zachowane [obrazy statyczne](weryfikacja/README.md) i [klatka z pilotażu](pilotaz/klatka.png) umożliwiają osobne sprawdzenie segmentacji.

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
