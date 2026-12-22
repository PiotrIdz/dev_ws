# Odpowiedź osi gimbala na zmianę położenia

Z katalogu dev_ws po zbudowaniu pakietów wykonuję kolejno

```bash
bash praca/dynamika/uruchom.sh kolejna_seria
python3 praca/dynamika/analiza.py praca/dynamika/kolejna_seria
```

Dla kolejnej serii wybieram nową nazwę katalogu. Rejestrator uruchamia serwer Gazebo w sesji graficznej z programowym renderowaniem, w lokalnej domenie ROS 118. W czasie pomiaru w tej domenie działa tylko jedna symulacja. Po zakończeniu rejestracji skrypt zatrzymuje uruchomiony serwer. Do ponownego przeliczenia istniejących danych wystarczy drugie polecenie ze wskazaniem katalogu pomiar_02.

Plik stany.csv zawiera czas z nagłówka komunikatu controller_state w nanosekundach, pozycję referencyjną, pozycję odczytaną z symulatora oraz prędkość każdego przegubu. Kolumna pitch dotyczy modułu kamery. Plik polecenia.csv zawiera czas ostatniego stanu dostępnego przed publikacją, nazwę osi, pozycję docelową i numer powtórzenia. Czas ten jest przybliżeniem chwili wysłania polecenia. Nie służy do pomiaru opóźnienia sieci.

Plik miary.csv obejmuje ruchy od zera do dodatniego kąta. Wszystkie powroty są w surowym zapisie. Wykres przedstawia pierwsze powtórzenie każdego warunku. Zielone pasmo odpowiada tolerancji 2% amplitudy. Czasy są liczone od pierwszej zmiany referencji przekraczającej 0,000001 rad. Brak trwałego wejścia w pasmo daje wartość NaN. Ruchy o czasie 1,5 s są zadawane przez kontroler trajektorii. Zmiana pozycji docelowej jest skokowa, a referencja przegubu zmienia się stopniowo.

## Porównanie czasów ruchu

Po zmianie pliku launch trzeba przebudować pakiet rws_1. Drugi argument skryptu określa czas trajektorii w sekundach. Domyślna wartość wynosi 1,5 s. Stałe okno rejestracji ogranicza zakres tego protokołu do 0,3–1,5 s. Przykład nowej serii i odtworzenie porównania zapisanych pomiarów z katalogu dev_ws

```bash
source /opt/ros/jazzy/setup.bash
colcon build --packages-select rws_1
bash praca/dynamika/uruchom.sh nowa_seria 0.75
python3 praca/dynamika/analiza.py praca/dynamika/nowa_seria
python3 praca/dynamika/analiza.py praca/dynamika/pomiar_02
python3 praca/dynamika/analiza.py praca/dynamika/pomiar_04
python3 praca/dynamika/porownanie.py
```

W pomiarze 02 czas odtworzono z konfiguracji pierwotnego eksperymentu. Od pomiaru 04 skrypt zapisuje parametr w czas_s.txt. Analiza sprawdza czas narastania referencji względem 0,8 czasu ruchu z tolerancją dwóch największych odstępów między próbkami w danej próbie. Przerwa powyżej 25 ms przerywa analizę. To kryterium jakości zapisu odpowiada pięciu nominalnym okresom kontrolera.

RMS liczony jest po próbkach od początku zmiany referencji przez zadany czas ruchu. Kolumna speed_rad_s zawiera nachylenie prostej dopasowanej do referencji między 40% a 80% amplitudy. W tym samym zakresie dzielę medianę różnicy położeń przez nachylenie i przeliczam wynik na milisekundy (lag_equiv_ms). To czas potrzebny na pokonanie tej różnicy przy danej prędkości. Nie rozdziela on wpływu regulatora, symulatora i próbkowania.

Skrypt porownanie.py zestawia wszystkie trzy powtórzenia dla dwóch ruchów o tej samej prędkości. Sprawdza też zmianę RMS po pozostawieniu tylko pierwszej albo tylko ostatniej próbki o tym samym czasie. Dane źródłowe pozostają bez zmian.

## Zmiana obciążenia modułu optycznego

Trzeci argument uruchom.sh wybiera mnożnik masy i tensora bezwładności korpusu. Wariant 1.0 zachowuje 10 kg, wariant 2.0 daje 20 kg. Kamera i dalmierz pozostają bez zmian. Po przebudowaniu rws_1 można wykonać nowe próby z katalogu dev_ws.

```bash
bash praca/dynamika/uruchom.sh ciezki 0.75 2.0
bash praca/dynamika/uruchom.sh kontrolny 0.75 1.0
```

W pliku modul.txt znajduje się odczyt z działającego Gazebo po scaleniu członów połączonych na stałe. Porównanie archiwalnych serii 04, 05 i 06 można odtworzyć bez uruchamiania ROS 2. Wykresy tworzy Matplotlib 3.6.3, obliczenia wykonuje NumPy 1.26.4 w Pythonie 3.12. Skrypt nie korzysta z modeli generatywnych ani usług sieciowych.

```bash
python3 praca/dynamika/obciazenie.py
```

Skrypt przelicza także miary i wykresy poszczególnych serii. Nazwy katalogów można zmienić w SERIES. Pierwszą serię wykonano przed dodaniem odczytu parametrów z Gazebo. Wariant początkowy wynika z ówczesnego pliku Xacro. Dla drugiej i trzeciej serii skrypt sprawdza masę i zmianę momentu bezwładności z modul.txt.

W obciazenie.csv kolumny z nazwami serii zawierają średnie z trzech prób. B_minus_mean_A to wynik wariantu ciężkiego pomniejszony o średnią z dwóch sesji podstawowych. A2_minus_A1 pokazuje różnicę między sesjami podstawowymi. Nie jest to przedział ufności.

Dodatkowe miary start_mae_mrad i stop_mae_mrad opisują średni w czasie błąd bezwzględny w oknach 100 ms od pierwszej zmiany referencji oraz od osiągnięcia przez nią wartości docelowej z tolerancją 0,000001 rad. Całkę obliczam metodą trapezów z interpolacją na końcach okna. Dla tych dwóch miar pozostawiam pierwszy odczyt przy powtórzonym czasie. Przesunięcie granicy o jeden okres próbkowania może zmienić wynik, szczególnie po zakończeniu rampy.

W ramach kontroli wrażliwości miary z przedrostkiem fit_ wykorzystują drugą metodę synchronizacji. Dopasowuję linię prostą do odcinka referencji między 20% a 80% amplitudy i wyznaczam chwile jej przecięcia z poziomem zerowym i końcowym. Te chwile wyznaczają początek odpowiednich okien 100 ms. Wyniki obu metod pozostają w tabeli.
