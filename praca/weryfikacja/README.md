# Seria weryfikacyjna

[Protokół](Protokol.md) · [Dwanaście prób](seria_02/proby.csv) · [Sześć par](seria_02/pary.csv) · [Porównanie geometrii](seria_02/geometria.csv) · [Pomiar na osi](seria_02/os.csv) · [Wykres](seria_02/weryfikacja.png)

Plan zapisano w rewizji 6119653 przed wykonaniem pomiarów. Pierwsze uruchomienie zatrzymało się przy inicjalizacji lokalnych połączeń ROS 2 przed pierwszą decyzją. Nie powstały dane próbne. Kompletny zapis pochodzi z trzech kolejnych bloków w katalogu seria_02. Pliki zawierają czas symulacji. Próby z poprzednich serii nie wchodzą do nowych par.

## Odtworzenie obliczeń z repozytorium

Polecenia wykonuję z katalogu dev_ws. Wystarczą Python 3, NumPy, OpenCV i Matplotlib. Skrypt odczytuje również archiwum wcześniejszej serii do osobnej kontroli median składowych.

```bash
python3 -m unittest discover -s praca/weryfikacja
python3 praca/weryfikacja/analiza_serii.py praca/weryfikacja/seria_02
python3 praca/weryfikacja/wykres.py praca/weryfikacja/seria_02
```

[Analiza](analiza_serii.py) korzysta z [miar pilotażu](../opoznienia/analiza.py), [oceny fazy i orientacji](../faza/ocena.py) oraz [modelu sylwetki](../teoria/geometria.py). Wczytuje plik CSV lub jego kopię gzip. Sprawdza plan, stan początkowy, zgodność czasów, obecność siedmiu decyzji i pokrycie czasowe zapisu sensora. Podstawowe kolumny opisano w [serii głównej](../faza/README.md). Dodatnie a oznacza dotychczasową stronę startu. Ujemne a oznacza przeciwną stronę.

- W pliku geometria.csv kolumny du_px i dv_px są różnicami median detekcji i rzutu środka elipsy w danym oknie. Kolumna punkt_px odnosi się do środka kuli, elipsa_px do środka sylwetki, a po_px dodatkowo uwzględnia zmianę współrzędnych detekcji. Okna obejmują 300 ms przed decyzją i ostatnią sekundę. Jak w serii głównej, stany kończą się przed 12 s, a obrazy uwzględniają również klatkę o czasie równym 12 s.
- W pliku proby.csv kolumna po2_konwencja_px określa długość wektora drugiej decyzji po dodaniu 0,5 px do obu składowych. Zmiana strony progu to zmiana_progu równa 1. Kolumny du2 i dv2 oraz du_przed, dv_przed, du_po i dv_po są współrzędnymi względem punktu zadanego. Ich porównanie dodałem po obejrzeniu pierwszego bloku. Odwrotny_zwrot równy 1 oznacza ujemne iloczyny skalarne z obydwoma wektorami sąsiednimi, czyli kąty większe od 90 stopni. Nie wymaga dokładnie 180 stopni. Wynik3 i trzecia_px dotyczą kolejnej decyzji.
- W pliku pary.csv podaję różnicę czasu dla starszego i najnowszego zdjęcia przy tym samym bloku i kierunku. W kolumnie odroczenie wartość 1 oznacza pozostawienie kamery bez nowego polecenia przy obu kontrolnych pomiarach poza pasmem, 0 oznacza brak takiej sytuacji, a −1 oznacza brak rozstrzygnięcia. Porównanie roznica_gz_s powstało dodatkowo z pozy sensora, bez detektora. Różnice są liczone przed zaokrągleniem.
- W pliku os.csv zapisano parametry kamery i mediany położenia z pięciu klatek po rozruchu. Osobno zachowano ostatni obraz [płytki](seria_02/plytka.png) i [kuli](seria_02/kula.png). Test odczytuje oba pliki i powtarza detekcję. W próbach dynamicznych zapisywane są współrzędne, bez pełnych obrazów RGB.

## Nowa rejestracja

W sesji graficznej z ROS 2 Jazzy i Gazebo Sim 8 korzystam z wolnych domen ROS 95, 96, 97 i 101. Do nowego uruchomienia podaję nową nazwę katalogu. Kontrola statyczna tworzy tymczasowe sceny z tym samym silnikiem renderowania OGRE, rozdzielczością i polem widzenia. Częstotliwość kamery statycznej wynosi 5 Hz. Kontrolę wykonuję po zakończeniu rejestracji dynamicznej.

```bash
source /opt/ros/jazzy/setup.bash
colcon build --packages-select rws_1 rws_control rws_ballistics
MGR_VERIFY=1 bash praca/opoznienia/uruchom.sh seria_03
python3 praca/weryfikacja/kontrola_osi.py praca/weryfikacja/seria_03
for blok in 1 2 3; do
    python3 praca/faza/archiwum.py praca/weryfikacja/seria_03 "$blok"
done
python3 praca/weryfikacja/analiza_serii.py praca/weryfikacja/seria_03
python3 praca/weryfikacja/wykres.py praca/weryfikacja/seria_03
```

Kolejne uruchomienie może różnić się chwilami dostępności obrazów. Powtarzalność obliczeń na zapisanych danych i powtarzalność doświadczenia są oceniane oddzielnie.
