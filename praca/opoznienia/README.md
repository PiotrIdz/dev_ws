# Pilotaż wieku obrazu w pętli kamery

[Jak czytać dane](../Nauka.md) · [Literatura](../Literatura.md) · [Tabela prób](seria_01/wyniki.csv) · [Wykres](seria_01/przebiegi.png)

## Odtworzenie analizy

Z katalogu dev_ws, w Pythonie 3 z NumPy i Matplotlib, bez ROS 2 i bez połączenia z siecią

```bash
python3 -m unittest discover -s praca/opoznienia
python3 praca/opoznienia/analiza.py praca/opoznienia/seria_01
python3 praca/opoznienia/podsumowanie.py praca/opoznienia/seria_01
```

Powstaną ponownie wyniki.csv, warunki.csv i przebiegi.png. Zapis obejmuje współrzędne wykryte na odebranych klatkach. Ponowne uruchomienie analizy nie powtarza segmentacji pikseli, ponieważ seria nie przechowuje pełnych obrazów RGB.

## Nowa seria

W terminalu Ubuntu z sesją graficzną, ROS 2 Jazzy i zainstalowanymi zależnościami projektu, w katalogu dev_ws

```bash
source /opt/ros/jazzy/setup.bash
colcon build --packages-select rws_1 rws_control rws_ballistics
bash praca/opoznienia/uruchom.sh seria_02
python3 praca/opoznienia/analiza.py praca/opoznienia/seria_02
python3 praca/opoznienia/podsumowanie.py praca/opoznienia/seria_02
```

Użyj nowej nazwy. Drugi argument skryptu opcjonalnie wskazuje pierwszy brakujący blok (2 lub 3) w istniejącym katalogu. Zapis nie zastępuje częściowo zapisanych plików. Skrypt tworzy oddzielne sesje Gazebo i używa kolejno lokalnych domen ROS 91, 92, 93. Nie uruchamiaj w nich innych symulacji w trakcie pomiaru. W bloku 1 serii 01 użyto domeny 119. Po jego zapisie serwer nie zamknął się poprawnie. Przy próbie kolejnego uruchomienia wystąpił konflikt kontrolerów przed rejestracją. Bloki 2 i 3 otrzymały osobne domeny. Nie połączono danych z różnych uruchomień w obrębie jednego bloku.

## Protokół

W świecie z podstawą na wysokości 0 m obserwujemy turkusowy znacznik w (5, −0,35, 1,25) m. Pozycja kamery wynika z modelu w robot_core.xacro. Stałe w optical_error dotyczą wyłącznie tej konfiguracji. Kamera ma 1280 × 720 px, nominalnie 30 Hz, punkt główny (640, 360) px oraz ogniskowe około 1108,77 px. Skrypt korzysta z ostatniej odebranej, stałej kalibracji. Podgląd obrazu i osobny węzeł centrowania są wyłączone. Pilot wywołuje tę samą funkcję decyzyjną CenterCamera.step co węzeł roboczy. Pozostały przegub zachowuje bieżącą pozycję. Badanie dotyczy tylko kamery.

Trzy bloki po sześć warunków. Kolejność przesunięto cyklicznie o dwa miejsca między blokami. Dwa nominalne odchylenia w przestrzeni przegubów rozłożono po równo na obie osie względem przybliżonej pozycji centralnej. Rzeczywiste początkowe odchylenie w obrazie mierzy kolumna start_px. Po ustawieniu pozycji czekamy 2,6 s. Czas trajektorii wynosi 1,5 s. Każda próba trwa 12 s czasu symulacji i obejmuje siedem decyzji co 1,8 s. Wybieramy najnowszą już odebraną klatkę o czasie nie późniejszym niż czas decyzji pomniejszony o zadany wiek. To minimalny wiek, a nie liczba milisekund dodana do naturalnego opóźnienia. Próg 4 px jest ustawieniem programu.

## Co zawierają dane

- obrazy_N.csv obejmuje każdą odebraną klatkę, jej czas i przesunięcie środka względem środka obrazu w pikselach. Brak detekcji ma wartość NaN. stany_N.csv zawiera czasy i pozycje obu osi w radianach. Początkowa część obu plików poprzedza pierwszą decyzję, aby można było sprawdzić klatkę z bufora.
- decyzje_N.csv zawiera czas rozpoczęcia decyzji ns, czas obrazu obraz_ns, czas pomiaru przegubów stan_ns, przesunięcia, wynik i opublikowane wartości zadane. Wszystkie czasy źródłowe są w nanosekundach zegara ROS. Czas rozpoczęcia decyzji nie uwzględnia czasu późniejszego obliczenia i publikacji. Liczba publikacji nie jest potwierdzeniem wykonania ruchu.
- W wyniki.csv końcówka 2 oznacza drugą decyzję, pierwszą po rozpoczęciu ruchu. ruch2_mrad to norma zmiany dwóch kątów przegubów między czasem klatki i czasem użytego stanu. Przy powtórzonym czasie wybieramy pierwszy odczyt. Stosujemy interpolację liniową. To przybliżenie ruchu, nie pełny kąt przestrzenny. kontrola2_px oraz po2_px pochodzą z ostatniej klatki o czasie nie późniejszym od decyzji i z kolejnej. Są dobierane po zakończeniu rejestracji, więc nie musiały być wtedy dostępne sterownikowi.
- rozbieznosc2 wynosi 1, gdy obie klatki kontrolne wskazują inną stronę progu niż wybrana. Wartość 0 oznacza zgodność. Wartość −1 oznacza niepewność, w tym lukę powyżej dwóch okresów. Jest to kontrola czasowa tym samym detektorem.
- wejscie_s to początek pierwszego nieprzerwanego pobytu w promieniu 4 px przez przynajmniej 1,8 s. Brak detekcji lub odstęp powyżej 66,67 ms przerywa potwierdzanie. NaN oznacza brak potwierdzenia w ciągu 12 s. wyjscie sygnalizuje późniejsze przekroczenie progu. Dodatkowo przeliczamy wynik z limitem luki 100 ms jako kontrolę wrażliwości.
- koniec_px oraz koniec_mrad to mediany z ostatniej sekundy. Kąt liczymy z położeń przegubów oraz geometrii modelu, niezależnie od detektora. Nie odczytano bezpośrednio pozy kamery z silnika Gazebo. Zmiana geometrii wymaga aktualizacji i weryfikacji obliczenia. Na wykresie oś pionowa jest liniowa do 4 px, wyżej logarytmiczna.
- projekcja_px mierzy odległość między medianami współrzędnych środka znacznika z detektora i z rzutu geometrycznego w ostatniej sekundzie. Do rzutu użyto ogniskowej 1108,7654 px odczytanej z CameraInfo w serii 01. Środek rzutu punktu przestrzennego i środek ciężkości barwnego obszaru nie muszą się pokrywać. Nie jest to kalibracja sprzętowa.
