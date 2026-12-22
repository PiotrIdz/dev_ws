# Seria główna. Początek decyzji względem cyklu sterownika

[Protokół](Protokol.md) · [Wszystkie próby](seria_01/proby.csv) · [Zestawienie warunków](seria_01/warunki.csv) · [Wykres](seria_01/fazy.png) · [Notatki do nauki](../Nauka.md)

## Powtórzenie analizy

W katalogu dev_ws, bez uruchamiania ROS 2. Potrzebne są Python 3, NumPy i Matplotlib. W repozytorium znajdują się bezstratnie skompresowane dzienniki. NumPy czyta je bez rozpakowywania. W lokalnym katalogu z uruchomienia skrypt preferuje wersję nieskompresowaną, jeśli jest dostępna.

```bash
python3 -m unittest discover -s praca/opoznienia
python3 -m unittest discover -s praca/faza
python3 praca/faza/ocena.py praca/faza/seria_01
python3 praca/faza/kontrola.py praca/faza/seria_01
python3 praca/faza/wykres.py praca/faza/seria_01
python3 praca/faza/przypadek.py
```

## Powtórzenie pomiarów

Na stanowisku z ROS 2 Jazzy i Gazebo Sim 8, po zainstalowaniu zależności pakietów, w sesji graficznej z nową nazwą katalogu

```bash
source /opt/ros/jazzy/setup.bash
colcon build --packages-select rws_1 rws_control rws_ballistics
MGR_PHASE=1 bash praca/opoznienia/uruchom.sh seria_02
python3 praca/faza/ocena.py praca/faza/seria_02
python3 praca/faza/kontrola.py praca/faza/seria_02
python3 praca/faza/wykres.py praca/faza/seria_02
for blok in 1 2 3; do
    python3 praca/faza/archiwum.py praca/faza/seria_02 "$blok"
done
```

Domeny ROS 95–97 powinny być wolne. Bez MGR_PHASE skrypt odtwarza pilotaż. Nie zmieniono domyślnej trajektorii ani ustawień kontrolera. Parametry pomiaru dotyczą świata i modelu z tego repozytorium, w szczególności znacznika middle i spawn_z równego zero. Archiwizacja jest opcjonalna. Po spakowaniu skrypt sprawdza zgodność bajtów. W repozytorium przechowywana jest jedna kopia każdego dużego dziennika. Pełne obrazy nie są archiwizowane.

## Od protokołu do danych

W uruchomieniu bloku b lista par (odchylenie, minimalny wiek) pochodzi z pilotażu. Każda para jest łączona z fazami 15 i 75 ms. Kod losuje kolejność przy użyciu random.Random(800+b) z Pythona 3.12. Skrypt oceny odtwarza ten plan, sprawdza etykiety, mierzy uzyskaną fazę z dziennika oraz sprawdza pokrycie czasowe. W pierwszej serii przedział 300 ms przed decyzją służy wyłącznie do kontroli statycznej. Próby nie są usuwane ze względu na rezultat.

### Źródła

Pliki obrazy, stany oraz decyzje mają [format pilotażu](../opoznienia/README.md). Numer bloku jest w nazwie pliku. Wszystkie wartości czasu źródłowego zapisano w nanosekundach symulacji. Rejestrator zbiera również krótki odcinek przed próbą.

- timer_N.txt to kolejne rozpoczęcia funkcji on_timer kontrolera w zegarze ROS. Ten zapis nie wskazuje chwili wykonania polecenia przez napęd.
- poza_N.csv.gz zawiera pozycję sensora w metrach oraz wektor jednostkowy kierunku patrzenia w świecie (fx, fy, fz). [Wtyczka](../../src/rws_1/src/camera_pose.cpp) pobiera stan sensora rws_camera po kroku symulacji co 5 ms, kiedy ustawiono ścieżkę MGR_CAMERA_POSE. Rejestracja osi nie wymaga detekcji ani wiadomości JointState. Nie mierzy obrotu kamery wokół osi optycznej. Na stanowisku badamy kierunek patrzenia.

### Dodatkowe kolumny w proby.csv

| Kolumny | Znaczenie |
|---|---|
| faza_ms, zmierzona_ms, poza_faza | Wariant, odstęp od poprzedniego cyklu i flaga przekroczenia tolerancji 10 ms |
| do_cyklu_ms | Czas do kolejnego wywołania funkcji sterownika |
| klatka_start_ms | Odstęp od poprzedniej zarejestrowanej klatki przed pierwszą decyzją. To przybliżenie fazy kamery, zależne również od luk |
| klatki_statyczne, rozstep_px | Liczba klatek i rozstęp długości błędu w ciągu 300 ms przed pierwszą decyzją |
| obrot2_mrad | Kąt między kierunkami sensora z Gazebo w chwili obrazu użytego w drugiej decyzji i jej rozpoczęcia |
| gz_start_mrad, gz_koniec_mrad | Błąd względem kierunku do środka znacznika przy pierwszej próbce oraz mediana ostatniej sekundy |
| gz_wejscie_s | Czas wejścia według geometrii sensora i kąta równoważnego 4 px przy ogniskowej 1108,7654 px. Kryterium pomocnicze, odmienne od detekcji barwnego obszaru |
| os_ruch_p95_mrad, os_ruch_max_mrad | Percentyl 95 i maksimum odległości kątowej między osią z Gazebo i z kinematyki w pierwszych 1,8 s |
| os_koniec_max_mrad | Maksymalna różnica osi w ostatniej sekundzie |
| kat_roznica_mrad | Mediana bezwzględnej różnicy błędu względem znacznika obliczonego z dwóch źródeł w ostatniej sekundzie |

Wektory kierunków sensora w chwilach pośrednich interpoluję składowo. Kąt liczę z długości iloczynu wektorowego i iloczynu skalarnego. Dla kontroli zgodności interpoluję również kąty przegubów do chwil zapisu sensora. Przy powtórzonym czasie wybieram pierwszy stan. Nie porównuję danych poza wspólnym zakresem. Kolumny ruch2_mrad z pilotażu oraz obrot2_mrad mają różne definicje i różne chwile końcowe.

W tabeli warunki.csv każdy wiersz obejmuje trzy uruchomienia. Dla każdego bloku oddzielnie odejmuję czas dla najnowszej klatki przy tej samej fazie i odchyleniu. Kolumny para_s, para_min_s i para_max_s zawierają medianę, minimum i maksimum tych trzech różnic. Wartość dodatnia oznacza dłuższy czas. Rozbieżność drugiej decyzji oznacza inną stronę progu na wybranym obrazie niż na obu sąsiednich klatkach. Nie stanowi miary wielkości ani znaku korekty.

## Analiza dodatkowa po obejrzeniu części danych

W kontroli porównuję dwa modele opisowe tej samej wielkości. Jest nią odległość między pozycją środka na obrazie wykorzystanym w drugiej decyzji a pozycją interpolowaną z dwóch sąsiednich klatek do chwili decyzji. Obliczam długość różnicy wektorów w pikselach. Różnica ich długości mogłaby ukryć przejście przez środek obrazu. Skrypt zachowuje odstęp między sąsiednimi klatkami w kontrola.csv.

Pierwsza prosta z wyrazem wolnym wykorzystuje wiek obrazu w ms, druga obrót osi z Gazebo w mrad. Każdorazowo dopasowuję współczynniki metodą najmniejszych kwadratów na dwóch blokach i obliczam MAE oraz RMSE w pozostałym bloku. Każdy blok trafia raz do oceny. Wyniki znajdują się w porownanie.csv. Ten sam ruch obserwujemy na obrazie i w zapisie sensora, więc ich związek ma uzasadnienie geometryczne. Mniejszy błąd opisu przesunięcia nie dowodzi lepszego przewidywania decyzji ani czasu centrowania. W obu przypadkach korzystamy z danych już zakończonego doświadczenia. Porównanie ma charakter eksploracyjny i nie zmienia głównej miary w protokole.
