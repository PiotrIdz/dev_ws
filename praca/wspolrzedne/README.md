# Czy ujednolicenie współrzędnych zmienia przebieg centrowania?

[Plan sprzed pomiaru](Protokol.md) · [Wyniki 12 prób](seria_01/proby.csv) · [Różnice w blokach](seria_01/pary.csv) · [Analiza](porownanie.py) · [Wykres](wykres.py)

Wykonałem trzy uruchomienia Gazebo, w każdym po cztery osobne ruchy kamery. Wersja A używała indeksów detektora względem połowy szerokości i wysokości obrazu. W wersji B dodałem do obu indeksów po 0,5 px i odjąłem współrzędne punktu głównego z CameraInfo. Zmiana obowiązywała od pierwszej decyzji przy sprawdzaniu progu i wyznaczaniu obu kątów. W badanej kamerze punkt główny miał współrzędne (640, 360) px. Przesunięcie wynika z [kontroli na osi](../weryfikacja/README.md) dla tej kamery i tego detektora.

Plan i [kolejność prób](plan_ab.py) zapisałem w rewizji 22bbc4b. W każdym bloku losowałem kolejność z ziarnem 1600 powiększonym o numer bloku. Odchylenie +0,2 rad i fazę 75 ms wybrałem po wcześniejszej analizie progu. W nowej serii nie wykorzystuję żadnego wcześniejszego ruchu jako odniesienia. Zmierzone fazy wyniosły od 75 do 81 ms. Zachowałem wszystkie próby. W 12 oknach po 12 s zarejestrowałem 4281 klatek z poprawną detekcją w rozumieniu programu. Nie oznacza to, że kamera dostarczyła każdą oczekiwaną klatkę.

## Wyniki

Czas liczę od pierwszej decyzji do początku pierwszego pobytu w paśmie 3,608 mrad trwającego co najmniej 1,8 s. Kąt między osią a kierunkiem do środka kuli wyznaczam z pozy kamery co 5 ms. Wynik końcowy to mediana kąta w ostatniej sekundzie próby. W tabeli podaję mediany trzech prób i zakres wieku obrazu w drugiej decyzji.

| Wersja | Wybór obrazu | Wiek [ms] | Czas [s] | Kąt końcowy [mrad] | Odroczenia |
|---|---|---:|---:|---:|---:|
| A | najnowszy | 42 do 52 | 2,509 | 0,616 | 0/3 |
| B | najnowszy | 27 do 36 | 2,327 | 0,023 | 0/3 |
| A | minimum 200 ms | 210 do 221 | 4,300 | 0,558 | 3/3 |
| B | minimum 200 ms | 227 do 232 | 4,122 | 0,096 | 3/3 |

Różnice obliczam przed zaokrągleniem, w obrębie tego samego uruchomienia. W nawiasach podaję minimum i maksimum. Wartości ujemne oznaczają wcześniejsze wejście lub mniejszy kąt w pierwszym z porównywanych wariantów.

| Porównanie | Mediana różnicy czasu [ms] | Mediana różnicy kąta [mrad] |
|---|---:|---:|
| B minus A, najnowszy | −182 (−185 do −181) | −0,592 (−0,611 do −0,573) |
| B minus A, minimum 200 ms | −180 (−184 do −178) | −0,463 (−0,463 do −0,462) |
| Starszy minus najnowszy, A | 1793 (1788 do 1793) | −0,057 (−0,076 do −0,054) |
| Starszy minus najnowszy, B | 1795 (1790 do 1795) | 0,072 (0,056 do 0,073) |

![Błąd ustawienia osi w czterech próbach pierwszego bloku](seria_01/porownanie.png)

Pionowe linie oznaczają nominalne chwile drugiej i trzeciej decyzji. Punkty oznaczają początek potwierdzonego pobytu w paśmie. Pierwsze krótkie przejście przez pasmo podczas obrotu nie spełniało warunku czasu. Wykres przedstawia fragment ruchu. Pełne okno pomiaru obejmuje 12 s.

## Kontrola interpretacji

W każdej próbie program opublikował dwa polecenia centrowania. W sześciu próbach ze starszym obrazem druga decyzja nie wywołała ruchu, choć obie klatki sąsiadujące z nią w czasie wskazywały ponad 4 px. Stan przegubów miał w tej decyzji od 1 do 10 ms we wszystkich 12 próbach. Obraz w B był przy drugiej decyzji o 15 do 16 ms młodszy dla najnowszej klatki i o 11 do 21 ms starszy przy minimum 200 ms niż w A. Nie można wydzielić wpływu samej zmiany współrzędnych na odczyt z tych zdjęć.

Po rejestracji porównałem dodatkowo trzy wielkości dla zdjęcia wybranego z minimalnym wiekiem 200 ms.

| Blok | Odczyt A [px] | Zdjęcie z A przeliczone jak w B [px] | Odczyt w osobnej próbie B [px] |
|---|---:|---:|---:|
| 1 | 3,803 | 4,507 | 3,007 |
| 2 | 3,719 | 4,423 | 2,847 |
| 3 | 3,457 | 4,160 | 2,563 |

W środkowej kolumnie próg 4 px zostaje przekroczony trzy razy. W ostatniej ani razu. W chwili drugiej decyzji oś w B była już bliżej kierunku do znacznika. Od początku decyzji, przy której wysłano drugie polecenie, do wejścia w pasmo upłynęło w A od 700 do 712 ms, a w B od 516 do 526 ms. Dla najnowszej klatki była to decyzja druga, dla starszej trzecia. Program odczytuje czas przed wyborem obrazu. Nie zapisuje dokładnych chwil publikacji polecenia i przyjęcia go przez kontroler trajektorii.

W bloku 2 w próbie 2 luka od 4,807 do 4,906 s przerwała potwierdzanie na podstawie obrazu. W bloku 3 w próbie 2 stało się to od 5,542 do 5,641 s. Przy limicie przerwy 2/30 s różnice B minus A dla starszych zdjęć wyniosły kolejno −219, +577 i −1499 ms. Przy zaplanowanej kontroli z limitem 100 ms otrzymałem −219, −182 i −179 ms. Odczyt osi był ciągły w każdej próbie. Wniosek o wcześniejszym wejściu w B dotyczy przede wszystkim tego odczytu.

## Odtworzenie obliczeń

Polecenia wykonuję z katalogu dev_ws. Do analizy wystarczą Python 3, NumPy i Matplotlib. Testy sterownika wymagają również środowiska ROS 2 Jazzy i OpenCV.

```bash
python3 praca/wspolrzedne/porownanie.py praca/wspolrzedne/seria_01
python3 praca/wspolrzedne/wykres.py praca/wspolrzedne/seria_01
source /opt/ros/jazzy/setup.bash
python3 -m unittest discover -s praca/wspolrzedne
```

Dzienniki decyzji zawierają surowe odchylenia du, dv i użyte przez program uzyte_du, uzyte_dv. Czasy zapisuję w nanosekundach symulacji. Pliki obrazy zawierają współrzędne detekcji, stany zawierają odczyty przegubów, poza zawiera położenie i kierunek kamery, a timer chwile obsługi żądań. Do analizy wystarczają kopie gzip. Nie zapisywałem sekwencji RGB.

W tabeli prób odroczenie przyjmuje 1 dla zaniechania korekty mimo dwóch pomiarów poza pasmem, 0 dla braku tego zjawiska i −1 dla braku rozstrzygnięcia. Kolumny obraz_s i obraz100_s opierają się na wspólnym przeliczeniu B wszystkich odebranych klatek. Cztery ostatnie kolumny dodałem po pomiarze. Opisują przeliczenie wybranego zdjęcia, kąt interpolowany na chwilę drugiej decyzji, początek decyzji skutkującej drugim poleceniem (polecenie2_s) i odstęp od początku tej decyzji do wejścia w pasmo (po_poleceniu2_s). W tabeli par odjemna i odjemnik wskazują numery prób w bloku. Cztery różnice w bloku korzystają z tych samych czterech ruchów.

## Powtórzenie w Gazebo

W sesji graficznej z Gazebo Sim 8 i wolnymi domenami ROS 95, 96 i 97 wybieram nowy katalog. Skrypt przełącza wersję [sterownika](../../src/rws_1/scripts/center_camera.py) przed każdą próbą. Poza porównaniem parametr ROS 2 `pixel_centers` ma domyślną wartość `false`, aby można było odtworzyć wcześniejsze serie. Wartość `true` wybiera wersję B.

```bash
source /opt/ros/jazzy/setup.bash
colcon build --packages-select rws_1 rws_control rws_ballistics
MGR_COMPARE=1 bash praca/opoznienia/uruchom.sh seria_02
for blok in 1 2 3; do
    python3 praca/faza/archiwum.py praca/wspolrzedne/seria_02 "$blok"
done
python3 praca/wspolrzedne/porownanie.py praca/wspolrzedne/seria_02
python3 praca/wspolrzedne/wykres.py praca/wspolrzedne/seria_02
```
