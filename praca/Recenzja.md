# Krytyczna ocena roboczej wersji pracy

Materiał do przygotowania pracy i obrony. Ocena dotyczy [tekstu](Praca.md), [wersji do konsultacji](../output/pdf/Praca_robocza.pdf), programów pomiarowych i zapisów w repozytorium. Nie jest opinią wystawioną przez uczelnię.

## Ocena problemu badawczego

Praca ma sens jako badanie doświadczalne konkretnego układu sterowania wizyjnego. Samo stwierdzenie, że starsza informacja może opóźniać reakcję, byłoby zbyt słabym wynikiem. O wartości pracy decyduje możliwość wskazania, dlaczego w jednych warunkach zmiana wieku obrazu o około 200 ms prawie niczego nie zmieniła, w innych przesunęła korektę o około 1,8 s, a w kolejnych wiązała się z dodatkowym poleceniem. Można to sprawdzić w zapisach współrzędnych z obrazów, kątów i decyzji. Mocną stroną jest też udokumentowanie sytuacji, w której pierwsza interpretacja okazała się zbyt szeroka.

Tytuł roboczy trafnie ogranicza zakres do centrowania nieruchomego znacznika w Gazebo. Przed przyjęciem pracy trzeba uzgodnić to brzmienie i zakres z promotorem oraz z dokumentacją tematu. Do obrony pozostaje pytanie, czy taki zakres jest wystarczający. Za jego przyjęciem przemawiają zaplanowane porównania w blokach, własny pomiar orientacji oraz sprawdzenie dwóch wersji programu w zamkniętej pętli. Wyniki nie obejmują śledzenia ruchomego obiektu ani doświadczeń sprzętowych.

## Trzy wyniki, które warto umieć sprawdzić

| Pytanie recenzenta | Co wynika z danych | Gdzie sprawdzić |
|---|---|---|
| Skąd prawie 1,8 s różnicy przy zmianie warunku o 200 ms? | Dla 0,2 rad różnice w parach wyniosły od 1,783 do 1,800 s przy fazie 15 ms i od 1,795 do 1,800 s przy 75 ms. Gdy sterownik pominął korektę, następną decyzję mógł podjąć dopiero po 1,8 s. | [Warunki serii głównej](faza/seria_01/warunki.csv), rozdz. 7.3 |
| Czy starsza klatka przyspieszyła ruch o ponad sekundę? | Dla 0,1 rad, fazy 75 ms i pierwszego bloku różnica wyniosła −1,567 s z obrazu, +0,001 s z orientacji i −0,016 s po dopuszczeniu przerwy do 100 ms przy ponownej ocenie. Pierwszej liczby nie można przypisać zmianie dynamiki. | [Różnice, próby 3 i 1](dyskusja/roznice.csv), rozdz. 9.4 |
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

Wtyczka Gazebo daje dodatkową obserwację kierunku, niezależną od wyznaczania środka maski. Odczyt położenia sensora i obraz powstają w tym samym modelu. Różnice chwil próbkowania w ruchu wymagają ostrożności. Zapisano przy tym publikacje wartości zadanych, a nie historię akceptacji celów przez kontroler trajektorii. Do pełnego rozdzielenia oczekiwania, realizacji rampy i uchybu nadążania brakuje synchronicznego przebiegu odniesienia z prób wizyjnych.

Dla eksperymentów dynamicznych nie zachowano wszystkich klatek RGB. Da się odtworzyć obliczenia od zarejestrowanych współrzędnych. Dopiero nowa rejestracja pozwoliłaby przetestować inny detektor na sekwencji ruchu. Zachowane [obrazy statyczne](weryfikacja/README.md) i [klatka z pilotażu](pilotaz/klatka.png) umożliwiają osobne sprawdzenie segmentacji.

## Uwagi do poszczególnych rozdziałów

| Rozdział | Ocena i zalecenie |
|---|---|
| 1. Cel | Pytanie jest mierzalne. Wiek obrazu jest zdefiniowany względem chwili decyzji. Faza i strona startu służą ocenie zakresu wniosku. |
| 2. Literatura i teoria | Wyprowadzenie dla kuli ma zastosowanie w rozdziałach 7 i 8. Najsłabiej powiązana z badaniami jest ogólna teoria maksymalnego czasu reakcji. W razie skracania tekstu ograniczyć ją do rozróżnienia definicji. Uzupełnić lekturę pełnych tekstów pozycji oznaczonych w [notatkach](Literatura.md) jako znane ze streszczeń, zwłaszcza gdy mają stanowić podstawę porównania metod. |
| 3. Stanowisko | Schematy oraz rozdzielenie okresów kamery, decyzji, obsługi żądania i aktualizacji kontrolera poprawiają odtwarzalność. Załącznik A wskazuje wersję danych. Trzeba jeszcze zapewnić recenzentowi dostęp do plików poza odsyłaczami w PDF. |
| 4. Detekcja | Dobrze rozdzielono rozrzut i błąd względem geometrii. Jedno ujęcie nie pozwala ocenić odporności na zmianę oświetlenia ani na zasłonięcie. W przypadku ograniczenia objętości przenieść szczegóły pilotażu do dodatku. |
| 5. Dynamika | Pomiar rampy wyjaśnia czas odpowiedzi. Warianty A1, B, A2 zmieniają łącznie masę i bezwładność. Jeden blok B i brak zapisu momentu ograniczają wniosek do położenia w tym modelu. |
| 6. Pilotaż | Przydatny do uzasadnienia doboru warunków i rozpoznania wpływu luk. Nie łączyć 18 prób z serią główną w jedno oszacowanie efektu. |
| 7. Seria główna | Najmocniejsza część metodyczna. Wcześniejszy protokół, pełne bloki, jawne przypadki odstające i porównanie z orientacją kamery. Analiza regresji ma charakter pomocniczy. Obrót z całego przedziału jest znany dopiero po jego zakończeniu. |
| 8. Weryfikacja | Weryfikacja ujawniła inny przebieg przy tym samym nominalnym ustawieniu. Kierunek startu sprawdzono na jednej przekątnej. Brakuje podstaw do twierdzenia o symetrii całego obszaru pracy. |
| 9. Dyskusja | Ponowną ocenę tych samych przebiegów uzupełniono o nowe ruchy obu wersji. Na wykresie warto wskazać krótkie pierwsze przejście przez pasmo i odróżnić je od wejścia potwierdzonego. Porównanie z literaturą dotyczy mechanizmów i sposobu pomiaru. Nie da się porównać liczb bez wspólnego stanowiska i kryteriów. |
| 10. Wnioski | Wyniki odpowiadają na pytanie o czas i kąt końcowy. Wnioski o wersji B ograniczyć do trzech bloków w jednym ustawieniu. Nie utożsamiać wcześniejszego wejścia do pasma ze zmianą dynamiki napędu. |

## Kontrola przed oddaniem

W oddzielnej kopii repozytorium odtworzono wyniki pilotażu zakłóceń, czterech serii dynamiki, pilotażu wieku obrazu, serii głównej i weryfikacji. Ponownie wygenerowane tabele i wykresy były zgodne z zapisanymi plikami. Kontrola dotyczy obliczeń na zapisanych danych. Nie oznacza powtórzenia pomiarów w nowej sesji symulatora.

Obecna wersja zawiera streszczenia, słowa kluczowe, spisy i załącznik. Przed przekazaniem pracy do oceny trzeba porównać opis wkładu własnego z przebiegiem prac, zweryfikować wykorzystane źródła oraz potwierdzić temat. Dwie pozycje omówiono na podstawie streszczeń. W przypadku artykułu Zhanga wykorzystano również osobno dostępny raport. W [notatkach do literatury](Literatura.md) zaznaczono zakres lektury. [Lista przed złożeniem](Do_zlozenia.md) obejmuje też przygotowanie właściwej strony tytułowej i karty pracy.

**Ocena końcowa.** Wyniki uzasadniają pracę badawczo-inżynierską o dynamice centrowania w określonym modelu. Najsilniejszą podstawę ma wniosek o wzroście czasu przy odchyleniu 0,2 rad i minimum wieku 200 ms. Najsłabszą miałoby twierdzenie o uniwersalnej granicy opóźnienia lub jakości fizycznego napędu. Przy obecnym zakresie priorytetem jest dopracowanie interpretacji i źródeł. Rozbudowa scenerii nie rozwiąże żadnego z głównych zastrzeżeń.
