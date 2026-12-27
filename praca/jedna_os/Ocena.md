# Czy do porównania z Gazebo potrzebuję enkodera?

Ocena przed budową stanowiska. Późniejsze pomiary opisuje [seria z obrazem](obraz/README.md). Przeliczyłem sześć istniejących zapisów. Nie wykonywałem kolejnej serii w Gazebo ani pomiarów sprzętowych.

## Decyzja o zakresie

Jedna oś bez przekładni wystarczy do próby wizyjnej. Chcę sprawdzić, o ile zmieni się wskazanie położenia nieruchomego znacznika przy wyborze starszej klatki z tego samego nagrania pod koniec ruchu. Taką różnicę widać bezpośrednio w obrazie. Dodatkowy czujnik byłby potrzebny do niezależnego sprawdzenia kąta osi, gdybym chciał oddzielić błąd wykonania ruchu od błędu obserwacji. Enkoder jest jednym z możliwych rozwiązań. Samo liczenie impulsów nie mierzy ruchu.

W [pierwotnym planie](README.md) porównałem kąt z symulacji i przesunięcie w obrazie po podzieleniu przez zakres każdego ruchu. Przy takim przeliczeniu obroty o 5° i 6° mogą dać identyczne wykresy. Ustawienie połowy ruchu w tej samej chwili usuwa też stałe przesunięcie w czasie. Na podstawie takiego porównania nie potwierdzę dokładności pozycjonowania ani czasu reakcji. Nawet z enkoderem trzeba by uwzględnić, że w symulacji nie odwzorowałem silnika krokowego ani jego sterownika.

## Dlaczego w symulacji przegub pozostaje za wartością zadaną

[Konfiguracja](../../src/rws_1/config/controllers.yaml) przewiduje 200 aktualizacji na sekundę i zadawanie położenia. [Wtyczka](../../src/rws_1/description/gazebo_control.xacro) korzysta z interfejsu pozycyjnego. Według [dokumentacji gz_ros2_control dla Jazzy](https://control.ros.org/jazzy/doc/gz_ros2_control/doc/index.html#notes-on-the-command-interface) w tym trybie wtyczka wyznacza prędkość proporcjonalną do różnicy położeń. Domyślne wzmocnienie wynosi 0,1. W plikach konfiguracji projektu nie znalazłem innej wartości. Nie zachował się odczyt tego parametru z chwili prób.

Przyjąłem, że w ciągu jednego cyklu przegub pokonuje 10% odległości do kolejnej wartości zadanej. Do sprawdzenia tej hipotezy wystarczą położenie początkowe i kolejne wartości zadane r z zapisu. Dalszych odczytów położenia q używam wyłącznie do porównania.

    q̂[0] = q[0]
    q̂[i] = q̂[i−1] + 0,1 · (r[i] − q̂[i−1])

Po zatrzymaniu wartości zadanej po dziesięciu cyklach powinno pozostać 0,9¹⁰ ≈ 35% początkowego uchybu. W [pierwszym ruchu A](../dynamika/pomiar_02/stany.csv) w chwili 4,204 s zadano już 0,100 rad, a odczytano 0,097015 rad. Uchyb wynosił 2,985 mrad. Dziesięć zapisów później, po 51 ms, pozostało 1,041 mrad, czyli 34,9%. Po 101 ms pozostało 0,363 mrad. Różnica narastała w trakcie obrotu i malała po jego zakończeniu bez konieczności dodawania losowego szumu.

W środkowej części liniowego ruchu przyrost zadania na cykl jest prawie stały. Jeśli wynosi h, to po wykonaniu kroku uchyb spełnia zależność e[i] = 0,9 · (e[i−1] + h). Po ustaleniu e ≈ 9h. Przy cyklu 5 ms odpowiada to drodze przebytej w 45 ms. Dla A daje około 3 mrad, dla B około 6 mrad. Te 45 ms wynikają z przyjętej kolejności próbek i nie są pomiarem opóźnienia transmisji.

## Sprawdzenie na zapisach

[Program](kontrola.py) wykonuje jeden krok na wiersz komunikatu, również przy powtórzonym czasie. To przybliżenie, ponieważ plik nie zawiera niezależnego licznika cykli. Do interpolacji po czasie zostaje pierwszy wiersz dla danej chwili. Stop oznacza pierwszą wartość zadaną co najmniej 0,1 − 10⁻⁸ rad. RMS różnicy między modelem a odczytem liczę od przekroczenia 10⁻⁶ rad przez zadanie do 200 ms po jego zatrzymaniu. Dane obejmują tylko dodatnie ruchy azymutu o 0,1 rad.

Mediany trzech powtórzeń. D200 opisuje zmianę położenia w oknie 200 ms według punktu 5 [pierwotnego planu](README.md). Dla każdego przebiegu chwila oceny zależy od przejścia przez połowę zakresu. Nie pokrywa się z drugą decyzją w próbach centrowania.

| Czas ruchu | D200 z przegubu | D200 z modelu | RMS różnicy położeń |
|---|---:|---:|---:|
| 1,50 s | 1,153% | 1,152% | 5,50 µrad |
| 0,75 s | 2,298% | 2,303% | 12,52 µrad |

W [sześciu próbach](kontrola.csv) największa bezwzględna różnica D200 między modelem i odczytem wyniosła 0,014 punktu procentowego po zaokrągleniu. Zgodność z prostym modelem tłumaczy znaczną część obserwowanego przebiegu. Do obliczeń wykorzystałem tę samą zarejestrowaną trajektorię zadaną. To kontrola spójności wykonana po obejrzeniu danych. Nie jest to niezależna prognoza zachowania fizycznego silnika.

Sprawdziłem również, co się stanie po próbkowaniu tego samego zapisu kątowego w równych odstępach przy 30 i 60 Hz. Dla każdej częstotliwości przesuwałem początek siatki od 0 do 99% okresu co 1%. Położenie między odczytami interpolowałem liniowo. W pierwszym ruchu A różnica D200 względem rampy próbkowanej przy 30 Hz mieściła się od 0,659 do 1,156 p.p. Zmieniłem wyłącznie chwile próbkowania. W tej kontroli nie ma renderowania obrazu, ekspozycji ani transmisji USB. Sto przesunięć siatki jest analizą wrażliwości jednego ruchu.

Odtworzenie z katalogu głównego repozytorium

```bash
python3 praca/jedna_os/kontrola.py
python3 -m unittest discover -s praca/jedna_os
```

## Osobny problem różnicy około 0,7 px

W [próbie statycznej](../weryfikacja/seria_02/os.csv) punkt główny z CameraInfo miał współrzędne (640, 360), a środek płytki lub kuli z indeksów pikseli wypadał w (639,5, 359,5). Odległość tych punktów wynosi 0,707 px. Po dodaniu pół piksela do obu współrzędnych detekcji mediana odległości od geometrycznego środka sylwetki w końcowych oknach [12 prób](../weryfikacja/seria_02/geometria.csv) zmalała z 0,736 do 0,041 px. W rozdziale 8 opisano ograniczenia tej kontroli. Stałe przesunięcie znika przy odejmowaniu dwóch położeń na tym samym obrazie odniesienia, ale może zmienić wynik porównania z progiem bezwzględnym. Nie przenoszę poprawki automatycznie na kamerę USB.

## Poprawiony plan pilotażu

1. Najpierw w Gazebo wykonać obrót samego azymutu z nieruchomym znacznikiem. Zapisać współrzędne z obrazów, czas odbioru klatki i czas komendy na wspólnej osi czasu symulacji. Osobno zachować czas zdjęcia z nagłówka i kąt przegubu do kontroli. Archiwum ruchów 02 i 04 zawiera jedynie dane przegubów. Serie z obrazem dotyczą ruchu obu osi. Żadna z tych serii nie zastępuje nowego zapisu.
2. Na stanowisku USB zachować ten sam kierunek, zbliżony zakres widoczny w kadrze, profil zadany i częstotliwość rejestracji. Obserwować nieruchome koło. Zmierzyć postój oraz wykonać próbny ruch i powrót zgodnie z punktem 3 pierwotnego planu. Zapisywać każdą detekcję i czas odbioru według tego samego zegara co komendę. Różnice geometrii, kształtu znacznika, detektora i buforowania pozostają ograniczeniem.
3. Zacząć od ruchu 1,50 s. W obu zapisach wybrać chwilę 1,80 s od wysłania komendy. Wziąć ostatnią odebraną do tej chwili klatkę i ostatnie odebrane do 1,60 oraz 1,50 s. Zapisać faktyczne odstępy odbioru. Nie interpolować klatek na potrzeby tej oceny. Nie zastępować brakującego pomiaru ostatnią poprawną detekcją. To porównanie dostępności obrazów według czasu odbioru. W głównej serii w Gazebo wiek liczono od czasu wykonania obrazu. Bez czasu ekspozycji USB nie odtworzę ściśle tej reguły.
4. Policzyć bezwzględne różnice poziome między najnowszym a każdym z dwóch wcześniejszych wskazań. Podać piksele i procent zaobserwowanego przesunięcia od początku do końca próby. Zachować amplitudy przed przeliczeniem. Sprawdzić również ocenę o 33,3 ms wcześniej i później. Dla postoju powtórzyć tę samą regułę doboru klatek w przesuwanych oknach i podać 95. percentyl różnic. Jest to tło do interpretacji, a nie formalny test statystyczny.
5. Jeżeli przy 1,80 s wszystkie klatki pochodzą z postoju lub różnice mieszczą się w wahaniach postoju, opisać ten wynik i zakończyć pilotaż. Nie przesuwać chwili oceny w poszukiwaniu efektu. Wariant 0,75 s może posłużyć jako kontrola z dłuższym postojem do chwili oceny. Jeżeli obserwacja jest rozróżnialna i zapisy kompletne, wykonać pięć bloków z punktu 4 pierwotnego planu. Pokazać wszystkie wyniki, w tym niespójne. Próby wstępne zachować oddzielnie.

Wynik może pokazać, czy wybór wcześniejszej klatki zmienia odczyt w podobnych warunkach obserwacji. Najnowsza klatka też może być opóźniona. Nie znam z niej prawdziwego położenia w chwili decyzji. Nie potwierdzę w ten sposób dodatkowego cyklu 1,8 s ani dokładności dwóch osi. Jeśli nie będzie porównywalnych nagrań, pozostawię stanowisko jako osobną próbę pomocniczą. Program porownanie.py nadal odtwarza tylko pierwotną analizę z interpolacją. Nowego pomiaru obrazowego jeszcze nie przeprowadzono.
