# Okres decyzji i wiek obrazu. Plan przed pomiarem

Czy przy wyborze zdjęcia starszego o co najmniej 200 ms w sensie wieku od rejestracji, zamiast najnowszego dostępnego, wzrost czasu centrowania o około jeden cykl powtarza się po zmianie okresu decyzji? Sprawdzam przypadek z podrozdziału 7.3. Znacznik middle pozostaje nieruchomy, odchylenie +0,2 rad, faza 15 ms, pierwotna wersja A, próg 4 px, zadana trajektoria 1,5 s. Zmieniam wyłącznie harmonogram decyzji i regułę wyboru zdjęcia.

## Dobór okresów i przewidywania

Wszystkie okresy są wielokrotnościami 100 ms, czyli nominalnego cyklu obsługi żądań. Przy starcie 15 ms po sprawdzeniu żądań następna okazja do ich obsługi przypada po około 85 ms. Zatem przybliżony koniec rampy wypada po 1585 ms od pierwszej decyzji. Chwili przyjęcia przez kontroler trajektorii nie znam. Przegub nadal może się poruszać po końcu rampy.

| Okres [ms] | Najpóźniejszy czas zdjęcia dla minimum 200 ms [ms] | Względem 1585 ms | Przewidywanie dla starszej klatki |
|---|---:|---:|---|
| 1700 | 1500 | 85 ms wcześniej | Widać jeszcze ruch. Spodziewam się drugiego polecenia przy drugiej decyzji i co najmniej jednego dalszego. |
| 1800 | 1600 | 15 ms później | Możliwe przejście przez środek. Oczekuję odroczenia drugiego polecenia o jeden cykl jak w przykładzie, ale weryfikacja dała też inne wyniki. |
| 1900 | 1700 | 115 ms później | Spodziewam się drugiego polecenia bez odroczenia i mniejszej bezwzględnej różnicy czasu między wariantami wieku niż przy 1800 ms. |

Wartości w dwóch środkowych kolumnach są oszacowaniami dla nominalnej drugiej decyzji. Kluczowe są rzeczywiste czasy klatek. Wybór okresów wynika z wcześniejszych wyników, dlatego badanie jest lokalną kontrolą wrażliwości. Nie szukam optymalnego okresu ani nie badam sterowania po każdej klatce. Przy krótkim okresie trzeba byłoby osobno badać przerywanie trwających trajektorii.

## Wykonanie

Trzy osobne uruchomienia Gazebo. W każdym sześć kombinacji trzech okresów i dwóch minimalnych wieków (0 i 200 ms) po jednym razie. Zero oznacza najnowszą dostępną klatkę. Losowanie kolejności w każdym bloku z ziarnem 2100 plus numer bloku. Ponownie mierzę także 1800 ms. Nie łączę nowych danych z dawnymi. Po każdym ustawieniu początkowym sprawdzam pozycję i 300 ms historii obrazu. Siedem decyzji od czasu zero do sześciokrotności okresu. Okno obserwacji trwa zawsze 12 s. W każdym wariancie następna, ósma decyzja wypada po oknie lub, dla 1700 ms, w 11,9 s. Plan ograniczam do siedmiu decyzji tak jak w serii głównej. Sprawdzam, czy po siódmej pozostał błąd wymagający dalszej poprawki.

Podstawowy wynik to czas wejścia osi z Gazebo w pasmo arctan(4/1108,7654) utrzymany przez co najmniej 1800 ms. Czas potwierdzenia jest stały. Sprawdzam również pierwsze i ostatnie wejście do końca 12 s, czas z obrazu przy 4 px z limitem przerwy 2/30 s, liczbę poleceń, drugą decyzję, wiek i czas klatki, fazę, odstępy decyzji i medianę błędu kątowego w ostatniej sekundzie. Odroczenie oznacza brak korekty przy drugiej decyzji mimo obu sąsiednich klatek poza pasmem i wydanie polecenia przy trzeciej. Przy niezgodnych wskazaniach, braku detekcji lub przerwie ponad 2/30 s oznaczam ocenę z klatek jako nierozstrzygniętą.

Dla każdego okresu i bloku odejmuję czas dla najnowszego zdjęcia od czasu dla minimum 200 ms. Pokazuję wszystkie pary, medianę i zakres, dodatkowo porównuję wartości bezwzględne różnic dla 1900 i 1800 ms w tym samym bloku. Brak potwierdzenia oznacza brak wyniku czasu. Nie zastępuję go zerem ani końcem okna. Oznaczam odchylenia fazy i terminów ponad 10 ms. Nie powtarzam prób według wyniku. Niepełny technicznie blok (awaria, brak decyzji lub przerwa w zapisie osi) opisuję i powtarzam w całości. Trzy bloki pozwalają opisać ten model, bez wnioskowania o częstości zjawiska w innych układach.
