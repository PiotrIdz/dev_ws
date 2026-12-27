# Pilotaż ręczny z kamerą USB

Dla stanowiska z silnikiem obowiązuje [osobny plan porównania jednej osi z Gazebo](../jedna_os/README.md). Poniższe czynności służą wyłącznie do sprawdzenia obrazu i detektora.

Plan pilotażu przed rejestracją. Na początek wystarczy sprawdzić postój i jeden ruch. Pełna seria dziewięciu nagrań ma sens wyłącznie jako kontrola pracy kamery i analizy obrazu. Nie jest wymagana do zamknięcia badań symulacyjnych.

## Co ogranicza interpretację wyniku

Jeżeli znacznik wychodzi z pasma tylko raz i już do niego nie wraca, bieżący obraz wskazuje wyjście wcześniej niż obraz z bufora. Przy równomiernym próbkowaniu i jednym przekroczeniu odpowiednio daleko od końców okna czas rozbieżności jest w przybliżeniu równy odstępowi między wybranymi klatkami. W oknie czterosekundowym daje to około 0,2/4 = 5% i 0,3/4 = 7,5%. Ten wynik można przewidzieć bez pomiaru prędkości kamery.

Poniższe wartości pochodzą z [testu obliczeniowego](test_usb.py) dla idealnych współrzędnych przy 30 Hz, bez szumu i brakujących klatek. Wszystkie ruchy zaczynają się po 2 s. W ostatnim wariancie współrzędna pozioma wynosi kolejno 0, 10, 0 i 50 px w chwilach 2,00, 2,45, 3,05 i 4,00 s. Między punktami zmienia się liniowo. To przykłady działania wskaźnika, a nie pomiary kamery USB.

| Przebieg w obrazie | Liczba przekroczeń progu | Niezgodne pary przy 200 ms | Niezgodne pary przy 300 ms |
|---|---:|---:|---:|
| Postój w środku | 0 | 0/120 | 0/120 |
| 50 px w 2 s | 1 | 6/120 | 9/120 |
| 50 px w 0,5 s | 1 | 6/120 | 9/120 |
| Wyjście, powrót i ponowne wyjście | 3 | 18/120 | 27/120 |

Przy czterokrotnie większej prędkości 95. percentyl przesunięcia dla 200 ms wzrasta z 5 do 20 px, choć odsetek niezgodnych ocen się nie zmienia. Z kolei powrót przez próg zmienia liczbę niezgodnych ocen. Przy ruchu ręcznym warto obejrzeć przebieg i policzyć przekroczenia. Rozrzutu między powtórzeniami nie można przypisać wyłącznie kamerze.

Do sprawdzenia powtarzalności ruchu kamery wystarczyłoby stanowisko z jedną osią obrotu i pomiarem jej położenia. Samo odtworzenie zadanych kątów nie potwierdza zgodności przebiegów rzeczywistych. Taka próba wymaga osobnego planu. Weryfikacja czasu centrowania wymagałaby dodatkowo zamknięcia pętli sterowania na podstawie bieżącego obrazu.

### Kiedy przydałby się napęd

Dla już zarejestrowanego ruchu każdy wariant korzysta z dokładnie tego samego materiału. Do takiego porównania nie trzeba budować napędu. Ma on sens dopiero przy pytaniu o powtarzalność oceny dla zadanego ruchu. Przykładowo można sprawdzić, czy w kolejnych przejściach przez środek kadru wynik porównania z progiem zmienia się w tej samej fazie ruchu. Wtedy potrzebny jest wspólny sygnał początku ruchu i zapis czasu klatek.

Dla samej kamery wystarczyłaby obrotowa podstawa z jedną osią. Przed pomiarami warto porównać położenie znacznika po kilku dojazdach do tej samej pozycji z jednej strony, a następnie z przeciwnej. Różnica między kierunkami może wynikać m.in. z luzu przekładni. Nie da się na tej podstawie przypisać całej różnicy przekładni ani utożsamić liczby kroków z pomiarem kąta. Bez niezależnego pomiaru osi można ocenić powtarzalność obrazu w pikselach. Błąd mechaniczny wymaga odniesienia po stronie wyjściowej napędu. Wpływ luzu na pomiar omawia [Oriental Motor](https://www.orientalmotor.com/stepper-motors/technology/cvd-fully-closed-loop-driver-development.html). Parametrów z przykładów producenta nie przyjmuję dla własnej przekładni.

## Pytanie

Czy podczas ręcznego obrotu kamery wybór wcześniejszej klatki zmienia ocenę, czy środek nieruchomego koła mieści się w promieniu 4 px od środka kadru? Jak często to samo zdarza się przy nieruchomej kamerze?

Porównuję klatki z jednego zapisu. Ręczny ruch nie musi być identyczny w kolejnych podejściach, bo wszystkie trzy warianty wyboru obrazu analizuję na tym samym przebiegu. Przed przekroczeniem progu obie klatki mogą pokazywać koło w paśmie, po zakończeniu ruchu obie mogą pokazywać je poza pasmem. Najbardziej interesujący jest odcinek przejściowy. Samo wystąpienie rozbieżności przy przekroczeniu progu jest przewidywalne. Wartość pomiaru polega na sprawdzeniu, czy rozbieżności podczas ruchu można odróżnić od wahań detekcji na postoju oraz czy rzeczywisty rytm odbioru pozwala wiarygodnie dobrać klatki.

W każdym porównaniu program odtwarza tylko odpowiedź „w paśmie” lub „poza pasmem”. Nie wydaje poleceń ruchu. Nie sprawdza czasu centrowania, zachowania po kolejnej korekcie, kalibracji kątowej ani wyniku 1,8 s. Czasy pochodzą z zegara komputera po odebraniu obrazu. Nie są czasami ekspozycji. Nie mierzą też opóźnienia USB.

## 1. Stanowisko

1. Ustaw jedną kamerę USB na stabilnej podstawie, którą da się lekko obrócić na stole. Wystarczy książka z przyklejoną podstawką kamery. Kabel powinien leżeć luźno. Drukarka 3D i silniki są zbędne.
2. Przygotuj czarne koło o średnicy około 5 cm na białej kartce A4. [Wzorzec](kolo.html) można wydrukować w skali 100% bez nagłówków albo wyświetlić na drugim ekranie w trybie pełnoekranowym. Klawisze + i − zmieniają wielkość na ekranie. Wystarczy też wycięte koło z czarnego papieru. Jeśli na ekranie pojawiają się pasy lub migotanie, użyj kartki.
3. Umieść wzorzec pionowo, około 1 m od kamery, na wysokości obiektywu. Kartka musi być nieruchoma, oświetlona równomiernie. W otoczeniu koła zostaw białe tło. Wyłącz dostępną stabilizację, śledzenie twarzy i automatyczne kadrowanie. Jeśli można, po ustawieniu ostrości zablokuj ekspozycję i ostrość. Zapisz model kamery, sposób mocowania, odległość, średnicę koła, oświetlenie i użyte ustawienia.
4. Używaj przez całą serię tej samej kamery, portu, rozdzielczości i odległości. Zamknij inne programy wykorzystujące kamerę. W razie zmiany stanowiska zacznij osobny katalog serii. Jedna seria zajmie około 210 MB przy 30 klatkach na sekundę.

## 2. Uruchomienie na Ubuntu

Z katalogu głównego projektu wykonaj w terminalu

```bash
cd /home/pi/Documents/ChatGPT/Mgr/dev_ws
ls -l /dev/video*
python3 -m unittest discover -s praca/usb
python3 praca/usb/usb.py --kamera 0
```

Dla urządzenia /dev/video2 podaj 2 zamiast 0. Nie każdy numer urządzenia odpowiada strumieniowi obrazu. Jeżeli kamera nie otwiera się, sprawdź drugi numer i uprawnienia do urządzenia. Potrzebne są Python 3, OpenCV z obsługą okien, NumPy i Matplotlib. W razie braku pakietów można użyć `sudo apt install python3-opencv python3-numpy python3-matplotlib`. Program nie wymaga uruchamiania ROS ani Gazebo.

W oknie widać środkowe 400 × 320 px obrazu w powiększeniu dwukrotnym. Wskazania liczone są w oryginalnych pikselach. Program prosi o 1280 × 720 przy 30 Hz. Faktyczne wymiary wyświetla w oknie i zapisuje w pliku. Zadbaj, aby koło w podglądzie miało średnicę mniej więcej równą połowie odległości między bocznymi krzyżykami. Odpowiada to około 50 px na oryginalnym obrazie. Detektor dopuszcza rozmiary od 24 do 120 px. Jeśli program wyświetla BRAK JEDNEGO KOLA, sprawdź oświetlenie, rozmiar i obecność innych ciemnych obiektów.

Detektor szuka jednego ciemnego obszaru o jasności do 90 w skali 0–255. Odrzuca obszary dochodzące do krawędzi wycinka, o niewłaściwym rozmiarze, proporcjach lub wypełnieniu. To prosty detektor dla przygotowanego wzorca. Nie rozpoznaje turkusowej kuli z symulacji. Środek kadru wyznaczono jako środek między środkowymi pikselami. Nie zakładam, że jest to skalibrowany punkt główny obiektywu.

## 3. Jedna próba

1. Skieruj kamerę tak, aby środek koła znalazł się w małym zielonym okręgu. Postaraj się o r poniżej 2 px. Próg dopuszczający start to 4 px. Zostaw kamerę nieruchomą przez kilka sekund. Upewnij się, że krzyżyk detektora leży na kole.
2. Kliknij okno podglądu i naciśnij 1, 2 albo 3 na klawiaturze. Po dwóch sekundach przygotowania zaczyna się sześć sekund rejestracji. Q lub Esc przerywa bez zapisu. Po rozpoczęciu serii zapisz w notatkach każde przerwanie i jego przyczynę.
3. **1, postój.** Przez pełne sześć sekund nie dotykaj kamery ani kartki.
4. **2, obraz koła w lewo.** Przez pierwsze dwie sekundy trzymaj kamerę nieruchomo. Od komunikatu PRZESUN do 4 s obróć ją powoli tak, żeby obraz koła znalazł się na lewym niebieskim krzyżyku. Przez ostatnie dwie sekundy nie ruszaj kamerą. Zwykle oznacza to obrót kamery w prawo. Kieruj się obrazem.
5. **3, obraz koła w prawo.** Wykonaj taki sam ruch do prawego krzyżyka. Nie wracaj na środek, dopóki okno się nie zamknie.
6. Program zapisze osobny katalog i zakończy działanie. Dla każdej kolejnej próby uruchom ponownie ostatnie polecenie i wróć do środka. W polu kontrola sprawdź komunikaty o jakości nagrania.

## 4. Kolejność przed pomiarem

| Blok | Pierwsza próba | Druga próba | Trzecia próba |
|---|---|---|---|
| 1 | 1 postój | 2 lewo | 3 prawo |
| 2 | 2 lewo | 3 prawo | 1 postój |
| 3 | 3 prawo | 1 postój | 2 lewo |

Przed serią można przećwiczyć obsługę z argumentem `--katalog /tmp/proba_usb`. Nie przenoś prób treningowych do właściwej serii. Zapisz wszystkie podejścia właściwe. Powtórz od razu tę samą próbę, jeśli program zgłosi problem techniczny. Nie powtarzaj poprawnej próby z powodu nieoczekiwanego wyniku. Jeśli nie da się uzyskać stabilnej detekcji na postoju, zakończ serię i opisz to. Taki wynik podważa przydatność progu 4 px w danych warunkach.

## 5. Co liczy program

Dla każdej odebranej klatki w przedziale od 1 s włącznie do 5 s bez prawego końca program wyszukuje ostatnią klatkę odebraną przynajmniej 200 ms wcześniej. Następnie osobno powtarza rachunek dla 300 ms. Przykładowo dla klatki z 2,400 s i minimum 200 ms poszukuje klatki z 2,200 s lub wcześniejszej. Jeśli najbliższa spełniająca warunek ma czas 2,181 s, odstęp wynosi 219 ms. Program nie cofa się o stałą liczbę klatek.

Porównanie dotyczy każdej dostępnej chwili odbioru w tym oknie. Nie odtwarza harmonogramu decyzji co 1,8 s. To samo przesunięcie o 4 px może odpowiadać różnym kątom w obu kamerach.

- **starsza_w_pasmie** oznacza, że wcześniejszy obraz wskazuje odchylenie do 4 px, a bieżący powyżej 4 px.
- **starsza_poza** oznacza sytuację odwrotną.
- **zgodne** oznacza taką samą stronę progu. Oba obrazy mogą być poza pasmem.
- **brak** oznacza nieważną parę. Od wcześniejszej do bieżącej klatki nie może wystąpić brak detekcji ani przerwa ponad 2/30 s.

Wskaźnik pomocniczy to suma obu rodzajów rozbieżności podzielona przez liczbę poprawnych par, w procentach. Plik zawiera też medianę faktycznego odstępu i 95. percentyl odległości między położeniami koła w parze. To odsetek klatek, a nie odsetek czasu ani prawdopodobieństwo błędu sterownika. Szybkość ręcznego ruchu, rozmycie, niejednakowe odstępy odbioru i drgania mogą go zmieniać.

**Kryteria techniczne ustalone przed próbą.** Rejestracja trwa przynajmniej 6 s. Detekcja obejmuje co najmniej 95% obrazów. Mediana odstępu wynosi najwyżej 50 ms, a największa przerwa najwyżej 100 ms. Dla obu porównań wymagane jest minimum 90% ważnych par. Między 1 a 2 s co najmniej 90% klatek ma pokazywać koło w paśmie. Między 4 a 5 s mediana przesunięcia poziomego w próbie ruchowej powinna wynosić od 30 do 70 px we właściwym kierunku, a pionowego do 12 px co do modułu. Dla postoju wektor median końcowych ma długość do 10 px. Kryteria te ograniczają porównanie do poprawnie rozpoczętych prób. Z tego względu trzeba pokazać również liczbę i przyczyny odrzuceń. Ręcznie sprawdź na wykresie, czy ruch nastąpił w zaplanowanym czasie.

## 6. Wynik serii

```bash
cd /home/pi/Documents/ChatGPT/Mgr/dev_ws
python3 praca/usb/zestawienie.py
xdg-open /home/pi/Documents/ChatGPT/Mgr/Pomiary_USB
```

Każde podejście ma własny katalog z plikami opis.json, czas_ns.npy, wycinki.npy, klatki.csv, pary.csv, wynik.csv i przebieg.png. Czas pochodzi z chwili zakończenia odczytu obrazu. Plik wycinki.npy zawiera środkowe fragmenty klatek w skali szarości bez oznaczeń podglądu. Możesz powtórzyć analizę przez `python3 praca/usb/usb.py --analiza ŚCIEŻKA_DO_PRÓBY`. To nadpisze tylko obliczone tabele i wykres danej próby.

W katalogu Pomiary_USB plik podejscia.csv zachowuje wszystkie zakończone rejestracje, również oznaczone zastrzeżeniami. Plik zestawienie.csv podaje osobno dla każdego kierunku oraz postoju medianę, minimum i maksimum odsetka niezgodnych ocen z pierwszych trzech prób z kontrolą OK. Przy niepełnym zestawie pozostawia puste pola. Jednostką powtórzenia jest ruch lub postój, nie każda para obrazów. Zachowaj też wykresy i własne notatki. Surowe obrazy pozostają lokalnie poza repozytorium.

Najpierw porównaj ruch z postojem dla każdego minimum wieku, potem oba kierunki i obie wartości wieku. Jeżeli rozbieżności na postoju są podobne do tych w ruchu, nie przypisuj efektu samemu ruchowi. Jeżeli są wyraźnie mniejsze w kolejnych powtórzeniach, można opisać taką obserwację dla tej kamery i tego wzorca. Nie ma wymogu, aby wynik dla 300 ms był większy niż dla 200 ms. Każdy z dziewięciu przebiegów należy ocenić przed decyzją o włączeniu próby do pracy.
