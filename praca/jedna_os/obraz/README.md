# Obrót w azymucie z obrazem z Gazebo

[Plan przed rejestracją](Protokol.md) · [Kryterium powtórzeń](Jakosc.md) · [Zestawienie podejść](zestawienie.csv) · [Odstępy powyżej 2/30 s](luki.csv) · [Weryfikacja obrazów](kontrola_rgb.csv) · [Rysunek do pracy](klatki.png)

## Wynik

Spośród pięciu par tylko [powtórzenie piątej](pelne.csv) spełniło kryterium ciągłości w obu ruchach. Dla 1,50 s zmiany wyniosły 6,65 i 11,60 px, dla 0,75 s obie wyniosły zero. W pierwszych podejściach żadna para nie spełniała kryterium w całym oknie. W nich żaden z 30 terminów nie przypadł w przerwie odbioru dłuższej niż 2/30 s. W powtórzeniach cztery z 30 terminów przypadły w takich przerwach. Pięć pierwszych podejść podaję opisowo, bez przypisywania im statusu pełnych par.

| Blok | Faza zadana [ms] | 1,50 s, odstęp 200 ms [px] | 1,50 s, odstęp 300 ms [px] | 0,75 s, oba odstępy [px] |
|---|---:|---:|---:|---:|
| 1 | 15 | 4,11 | 11,61 | 0 |
| 2 | 75 | 1,10 | 9,27 | 0 |
| 3 | 45 | 2,16 | 9,23 | 0 |
| 4 | 75 | 1,07 | 9,19 | 0 |
| 5 | 15 | 6,66 | 11,64 | 0 |

Różnica położenia między postojami wynosiła 113,07 px. Mediany pięciu pierwszych podejść dla dłuższej rampy wynosiły 2,16 i 9,27 px, czyli 1,91% i 8,20% tego zakresu. Przy przesunięciu oceny o jeden nominalny okres obrazu wcześniej mediana dla 200 ms wzrosła do 4,28 px, przy przesunięciu później zmalała do 1,10 px. Z 26 uruchomień wraz z pilotażami zachowano 3100 klatek RGB oraz 23 220 wierszy z chwilami i współrzędnymi. Ponowna detekcja na wszystkich zarchiwizowanych obrazach dała takie same współrzędne. W każdej sesji błąd procesu Gazebo o kodzie 139 nastąpił przy zatrzymywaniu po zakończeniu rejestracji.

## Interpretacja

W tej serii detektor nie wydaje poleceń. Rejestruję odpowiedź na ten sam zadany obrót azymutu o 0,1 rad. Litery A i B oznaczają tutaj czas rampy 1,50 i 0,75 s. W podrozdziale 8.6 tymi literami oznaczono inne porównanie, dotyczące wersji programu. Pierwsza cyfra oznacza numer bloku. Zero to pilotaż. Każdy obrót wykonano w nowej sesji Gazebo.

Zapisuję ostatni obraz odebrany do 1,80 s od komendy. Porównuję go z ostatnim odebranym do 1,60 s oraz do 1,50 s. W analizie wrażliwości przesuwam wszystkie trzy terminy o ten sam czas. Obraz mógł powstać wcześniej. Różnica położeń między klatkami nie jest odległością od środka kadru, a odstęp między terminami nie jest dokładnym wiekiem obrazu.

## Kontrola dwóch reguł wyboru

Po obejrzeniu danych dodałem analizę według znacznika czasu zdjęcia. W obu wariantach w chwili oceny mogę korzystać tylko z klatek już odebranych. W pierwszym odtwarzam zawartość bufora z wcześniejszego terminu. W drugim pozwalam, aby zdjęcie dotarło później, o ile powstało do wcześniejszego terminu i dotarło do chwili oceny. Kolumny stary_wg_zdjecia, nowy_wg_zdjecia, wg_zdjecia_px oraz zmiana_metody_px pozwalają odtworzyć to porównanie. Ostatnia jest różnicą wyniku według nagłówka i wyniku według odbioru.

W pliku proby.csv dodatkowa kolumna termin_w_luce zlicza terminy, dla których między ostatnią odebraną klatką a następną upłynęło ponad 2/30 s. Dotyczy tylko terminów 1,50, 1,60 i 1,80 s. Dwa terminy mogą przypaść w tej samej luce. rozne_klatki to liczba różnych obrazów wybranych na podstawie odbioru. oczekiwanie_maks_ms określa największy odstęp między danym terminem a odbiorem wybranej klatki. Te miary dodatkowe nie zmieniają kryterium ciągłości.

## Archiwum

- seria_01 i seria_02 zawierają próbne ruchy 0A. Tylko dla serii 02 zmieniłem real_time_factor w kopii świata z 1,0 na 0,6. Obie próby miały lukę odbioru w oknie kontrolnym. Pierwsze archiwum RGB przekompresowałem po pomiarze z gzip do xz i sprawdziłem zgodność strumieni po rozpakowaniu.
- seria_03 zawiera pierwsze pełne podejście do planu. W seria_04 znajdują się powtórzenia techniczne. Pilotaż i powtórzenia nie zwiększają liczby niezależnych bloków. Dane z kolejnych uruchomień są rozdzielone.
- komenda.txt zawiera czas sprzed publikacji polecenia w ns. timer.txt to chwile wywołania funkcji obsługi poleceń. Faza jest różnicą między czasem komendy i ostatnim takim wywołaniem. To różne procesy używające zegara symulacji.
- stany.csv zawiera czas z nagłówka komunikatu kontrolera, azymut zadany, azymut odczytany, elewację kamery i kąt drugiego nieruchomego przegubu. Kąty są w radianach. Początek rampy oznacza przekroczenie zmiany 10⁻⁶ rad, koniec osiągnięcie wartości docelowej z tolerancją 10⁻⁸ rad. Względem tych granic możliwa jest różnica o okres próbki.
- obrazy.csv zawiera czas wykonania z nagłówka, czas na początku obsługi klatki w programie, poziomą i pionową współrzędną detekcji według indeksów OpenCV. Wszystkie czasy źródłowe są w ns. Wartość stała dodana do współrzędnej nie zmienia różnicy między obrazami.
- rgb.xz zawiera wszystkie odebrane klatki z okna [−1, 3] s. Każdy rekord ma czterobajtowy numer wiersza danych od zera (little endian) i 1280 × 720 × 3 bajty RGB zapisane jako XOR względem poprzedniej klatki. Pierwszą odnoszę do zerowej tablicy. Kompresja bezstratna następuje po ruchu. Skrypt klatki.py dekoduje oryginalne obrazy. Dopisanie opcji --png zapisuje je w katalogu próby.
- koniec.txt zawiera skrót dziennika z potwierdzeniami zakończenia ruchów i diagnostyką zamykania. Przed zatrzymaniem serwera program kończy pomiar, sprawdza powrót i zamyka pliki. Przy SIGINT proces Gazebo zgłaszał błąd 139, a proces sterownika błąd zamykania kontekstu ROS. Sam poprawny kod wyjścia skryptu nie wystarcza do weryfikacji. Dlatego osobno sprawdzam zakres czasu, stan przegubów, dobór klatek oraz ponawiam detekcję z archiwów RGB.
- proby.csv zawiera po jednym wierszu na obrót. Iloraz uchybu i prędkości liczę w zakresie 40–80% kąta zadanego. Pole pozostalo_proc podaje procent uchybu pozostały po dziesięciu zapisach od końca rampy. Pole rms_urad dotyczy modelu z rozdziału 4.4. To dodatkowa kontrola przeprowadzona już po rozpoczęciu serii, ze współczynnikiem przyjętym wcześniej.
- porownania.csv zawiera dwa odstępy i trzy przesunięcia czasu oceny dla każdej próby. stary i nowy to numery klatek. przed_koncem_ms ma znak dodatni, jeśli zdjęcie powstało przed końcem rampy. W tabeli zbiorczej od_konca ma znak przeciwny. Zakres w pikselach to różnica median położenia między postojami. Wahania postoju oceniam osobno dla każdego odstępu.
- zestawienie.csv obejmuje pilotaż oraz bloki 1–5 z serii 03 i 04. Litery wcz i poz oznaczają przesunięcie o 33,33 ms wcześniej i później. Ocenę ciągłości odnoszę do obu ruchów łącznie. W luki.csv wartość okno równa 1 oznacza, że przerwa przecina przedział od −0,5 do 2,4 s. Zapisuję także przerwy poza nim.

## Odtworzenie bez uruchamiania ROS

Z głównego katalogu repozytorium, w środowisku z Pythonem 3, OpenCV, NumPy i Matplotlib

```bash
python3 -m unittest discover -s praca/jedna_os/obraz
python3 praca/jedna_os/obraz/podsumowanie.py
python3 praca/jedna_os/obraz/sprawdz.py
python3 praca/jedna_os/obraz/wykres.py
```

Skrypt podsumowanie.py korzysta z nazw katalogów oryginalnego doświadczenia. Dla dowolnego nowego katalogu wystarczy analiza.py z argumentem wskazującym na ten katalog i opcją --zapisz. Program sprawdz.py weryfikuje pełną zgodność współrzędnych ponownej detekcji z zapisanymi, numery obrazów i wybór ostatniej dostępnej klatki. Przy innym wydaniu OpenCV sprawdzić również ewentualne różnice numeryczne.

## Nowa rejestracja

W zbudowanym workspace z ROS 2 Jazzy i działającym wyświetlaczem, przy wolnych domenach ROS od 102 do 113, uruchamiam najpierw próbę wstępną. Skrypt odmawia nadpisania istniejącego ruchu.

```bash
bash praca/jedna_os/obraz/uruchom.sh nowa 0A
python3 praca/jedna_os/obraz/analiza.py praca/jedna_os/obraz/nowa --zapisz
```

Po sprawdzeniu warunku kontynuacji z protokołu można wykonać pozostałe ruchy.

```bash
bash praca/jedna_os/obraz/uruchom.sh nowa 0B 1A 1B 2B 2A 3B 3A 4A 4B 5A 5B
python3 praca/jedna_os/obraz/analiza.py praca/jedna_os/obraz/nowa --zapisz
python3 praca/jedna_os/obraz/powtorz.py praca/jedna_os/obraz/nowa
```

Ostatnie polecenie wypisuje identyfikatory całych par do powtórzenia. Należy je podać w tej kolejności do uruchom.sh z nową nazwą katalogu. Zmienna dostępność klatek jest częścią wyniku. Nie należy oczekiwać odtworzenia identycznych chwil w kolejnej sesji.
