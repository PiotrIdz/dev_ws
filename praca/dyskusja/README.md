# Kontrola wyników do rozdziałów 7 i 9

Analizę wykonałem po zakończeniu rejestracji. Nie zmieniałem pierwotnych kryteriów w rozdziałach 6, 7 i 8. Poniższe obliczenia są dodatkowym sprawdzeniem ich wpływu na interpretację.

## Odtworzenie

Z katalogu głównego repozytorium z zainstalowanymi bibliotekami NumPy i Matplotlib można uruchomić

```bash
python3 praca/dyskusja/przyklad.py
python3 praca/dyskusja/sprawdzenie_oceny.py
python3 praca/dyskusja/kontrola_czasu.py
python3 praca/dyskusja/wejscia.py
python3 -m unittest discover -s praca/dyskusja
python3 praca/schematy/rysunki.py
```

Skrypt [kontrola_czasu.py](kontrola_czasu.py) czyta zapisane klatki w formacie CSV skompresowanym gzip, dzienniki decyzji i tabele prób. Najpierw odtwarza czas pierwotny dla każdej z 48 prób i porównuje z opublikowaną wartością. Następnie do każdej składowej odchylenia dodaje 0,5 px i powtarza obliczenie czasu. Dwa limity przerwy to 2/30 s i 100 ms. Promień pasma 4 px i czas potwierdzenia 1,8 s są stałe. Zachowano pierwotny ruch i czas każdej klatki.

- [Różnice w parach](roznice.csv) obejmują 24 porównania serii głównej i 6 weryfikacyjnej. W obrębie serii, bloku, odchylenia ze znakiem i fazy od wyniku przy starszym obrazie odejmuję wynik dla najnowszego obrazu. Kolumny proba_ref i proba_starsza wskazują numery źródłowych prób. Pierwsze cztery różnice dotyczą czasu w sekundach, ostatnia końcowego kąta w mrad. Kolumny os_gz_s i kat_koncowy_mrad korzystają z odczytu Gazebo przeliczonego w analizach źródłowych. Do tabeli 14 wybrałem wartość bezwzględną odchylenia 0,2 rad i minimum wieku 200 ms. Każda seria daje po sześć różnic. W tabeli podaję ich minimum i maksimum.
- [Próg drugiej decyzji](prog.csv) obejmuje wszystkie 48 prób. Skrypt porównuje pierwotną kwalifikację ze stanem zapisanym w dzienniku. Wartość 1 w ostatniej kolumnie oznacza, że po przeliczeniu tej samej klatki odległość znalazła się po drugiej stronie progu. W tej analizie nie zmieniałem sterownika. Jego dwie wersje sprawdziłem później w [osobnym doświadczeniu](../wspolrzedne/README.md). Nie rekonstruuję kolejnych ruchów na podstawie zmienionej decyzji.
- [Źródło schematów](../schematy/rysunki.py) generuje pięć plików SVG, w tym plan doświadczeń z rys. 7. Rysunki geometrii, pętli i konwencji współrzędnych mają charakter poglądowy. Diagram czasowy czyta rzeczywiste czasy klatek, decyzji, stanu i cykli obsługi z pierwszej próby pierwszego bloku serii głównej. Przerywany prostokąt oznacza założony przedział realizacji rampy. Nie zapisano chwili przyjęcia tego polecenia przez kontroler trajektorii.

## Zapis osi kamery

Skrypt [wejscia.py](wejscia.py) oblicza kąt między osią kamery i kierunkiem do środka kuli z plików poza_*.csv.gz. Odczytuje 36 prób głównych, 12 weryfikacyjnych i 12 z porównania wersji programu. Wymaga pełnego okna 12 s z próbkami co 5 ms. Pierwsza próbka może przypaść między początkiem próby a następnym krokiem pomiaru. Próg wynosi arctan(4/1108,7654) rad. Wynik przy wymaganym czasie potwierdzenia 1,8 s skrypt porównuje z tabelą źródłową każdej serii.

W pliku [wejscia.csv](wejscia.csv) czasy podano względem pierwszej decyzji. Kolumny pierwszy_ms, potwierdzony_ms i ostatni_ms oznaczają pierwsze wejście, początek pierwszego pobytu trwającego co najmniej 1,8 s i początek końcowego pobytu bez wyjścia przed końcem obserwacji. Czas pierwszego pobytu liczony jest od pierwszej do ostatniej próbki w paśmie. Na [rysunku 11](wejscia.png) pokazano tylko serię główną dla 0,2 rad i minimum wieku 0 lub 200 ms. Zero oznacza wybór najnowszej klatki.

Kolumny lewa_ms i prawa_ms wskazują próbki kąta przy rejestracji obrazu użytego do drugiej decyzji. Jeżeli czas rejestracji pokrywa się z pomiarem orientacji, obie kolumny wskazują ten sam pomiar. W pozostałych przypadkach podano wartości przed i po rejestracji bez interpolacji. Dla tej samej serii, bloku i próby w [prog.csv](prog.csv) można sprawdzić odległość na obrazie przed przeliczeniem współrzędnych i po nim. Plik prog.csv obejmuje dwie pierwsze serie z zapisem osi.

## Kontrola na przykładzie

Program [przyklad.py](przyklad.py) wymaga tylko Pythona 3. Odtwarza tabelę 7 z trzech plików pierwszego bloku. Odległość w pikselach wyznacza z dwóch składowych, a kąt z iloczynu skalarnego kierunku osi i kierunku do środka kuli. Ostatnie trzy wiersze pokazują, co zmienia odczyt osi zamiast obrazu oraz jak zmienia się ocena tego samego ruchu przy tolerancji 7 px.

Program [sprawdzenie_oceny.py](sprawdzenie_oceny.py) korzysta z NumPy. Sprawdza zgodność 546 decyzji z zapisanymi klatkami, 12 zdjęć początkowych dla minimum 300 ms w serii głównej i czasy potwierdzonego pobytu w paśmie. Dla każdego wiersza tabeli 15 wypisuje różnice w poszczególnych parach, liczbę poleceń i wynik drugiej decyzji w próbie ze starszym obrazem. Zakres w tabeli to minimum i maksimum pierwszej liczby każdej trójki. Brak potwierdzenia nie oznacza zerowej różnicy. Kontrola nie odtwarza całej zawartości bufora w chwili decyzji, ponieważ w próbach centrowania nie zapisywano czasu odbioru każdej klatki.

W pierwszym bloku serii głównej dla 0,2 rad i fazy 15 ms próba 4 jest odniesieniem dla próby 1. Pierwotne czasy wynoszą odpowiednio 2,396 i 4,193 s. Ich różnica to 1,797 s. Po przeliczeniu współrzędnych uzyskuję 1,764 s różnicy, a z pomiaru osi 1,794 s. Każdy z tych wyników dotyczy tej samej pary trajektorii.

Surowe pliki i zasady obliczeń opisano w [serii głównej](../faza/README.md) oraz [serii weryfikacyjnej](../weryfikacja/README.md). Pełne klatki RGB nie były zapisywane podczas ruchu. Powtórzenie analizy rozpoczyna się od zarejestrowanych współrzędnych środka.
