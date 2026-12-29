# Jak działa wizyjne pozycjonowanie kamery

## Od czego zacząć, jeśli liczby się mieszają

Zacznij od dwóch ruchów tej samej kamery. W obu przypadkach znacznik jest nieruchomy. Wyobraź sobie, że przesuwasz telefon w prawo. W pewnej chwili fotografowany przedmiot znajdzie się na środku ekranu. Jeśli ręka przesunie się jeszcze trochę, na kolejnym zdjęciu przedmiot będzie już z boku. Co się stanie, jeśli program oceni ustawienie telefonu z pierwszego zdjęcia?

W symulacji tę sytuację można odtworzyć z dwóch prób. Z głównego katalogu repozytorium uruchom jedno polecenie.

```bash
python3 praca/dyskusja/przyklad.py
```

Program czyta [dziennik decyzji](faza/seria_01/decyzje_1.csv), [zapis wykrytych środków](faza/seria_01/obrazy_1.csv.gz) i [zapis osi kamery](faza/seria_01/poza_1.csv.gz). Nie wymaga instalacji ROS. Najpierw porównaj dwa wiersze z napisem „wybrana”. Są to różne ruchy wykonane w pierwszym bloku serii głównej. W obu pierwsza decyzja uruchomiła obrót, a następna nastąpiła 1800 ms później.

| Co sprawdzić | Próba 4 | Próba 1 |
|---|---:|---:|
| Reguła wyboru | Najnowsza klatka | Klatka mająca przynajmniej 200 ms |
| Czas drugiej decyzji od uruchomienia symulacji | 51 215 ms | 6716 ms |
| Czas zdjęcia według tego samego zegara | 51 184 ms | 6502 ms |
| Wiek, czyli różnica powyższych czasów | 31 ms | 214 ms |
| Jak daleko od środka był znacznik na wybranym zdjęciu | 5,54 px | 1,70 px |
| Czy wynik przekraczał 4 px | Tak | Nie |
| Po jakim czasie od początku próby program zlecił kolejny ruch | 1,8 s | 3,6 s |
| Kiedy według obrazów znacznik wszedł do pasma i już w nim został | 2,396 s | 4,193 s |

**Skąd 1,70 px?** W drugiej decyzji próby 1 środek turkusowej plamy był przesunięty o 1,46981 px w lewo i 0,85182 px w górę względem punktu zadanego. Te odległości tworzą przyprostokątne trójkąta. Pierwiastek z sumy ich kwadratów to 1,69880 px. Program porównuje wynik przed zaokrągleniem z progiem 4 px. Średnia współrzędnych wielu pikseli może dać ułamek piksela.

**Skąd wiadomo, że zdjęcie wprowadziło program w błąd?** W próbie 1 zdjęcie powstało 1586 ms po pierwszej decyzji. Na obrazach z chwil 1784 i 1817 ms znacznik był już oddalony o 5,60 i 5,63 px. Chwila decyzji, 1800 ms, leży między nimi. Drugi obraz stał się dostępny później. Służy wyłącznie do sprawdzenia przebiegu.

**Skąd 4,193 s?** W tej próbie pierwsza decyzja przypadła w chwili 4916 ms zegara symulacji. Odcinek spełniający kryterium rozpoczął się w chwili 9109 ms. Różnica wynosi 4193 ms. Dopiero po obejrzeniu 56 klatek tego odcinka można potwierdzić, że trwał dostatecznie długo. Ostatnia z nich pochodzi z chwili 6,008 s od początku próby. To dwie różne chwile. W tabeli podajemy początek odcinka.

**Ile kosztował wybór starszego zdjęcia?** Wiek zdjęć różnił się o 214 − 31 = 183 ms. Czas centrowania wzrósł o 4,193 − 2,396 = 1,797 s. Duża część tego czasu to oczekiwanie na kolejną decyzję. W tym przykładzie wystarczyły dwa polecenia w obu próbach. Porównaj też odczyt osi na [rysunku z pierwszym i ostatnim wejściem](dyskusja/wejscia.png). Dla tych samych ruchów różnica wynosi 4,366 − 2,572 = 1,794 s. Oś i detektor oceniają położenie inaczej.

### Co można sprawdzić, zmieniając jedno wymaganie

Popatrz na ostatnie trzy wiersze z programu. Wszystkie dotyczą tej samej pary z tabeli 7 na stronie z podrozdziałem 7.3. Za każdym razem odejmujemy czas próby 4 od czasu próby 1.

| Co obserwujemy | Kiedy uznajemy wynik za dobry | Rachunek w milisekundach |
|---|---|---:|
| Środek kolorowej plamy na obrazie | Do 4 px od punktu zadanego | 4193 − 2396 = 1797 |
| Kierunek osi odczytany w Gazebo | Odchylenie odpowiada najwyżej 4 px | 4366 − 2572 = 1794 |
| Ten sam zapis kierunku osi | Odchylenie odpowiada najwyżej 7 px | 1551 − 1552 = −1 |

W każdej z tych ocen wymagamy, aby położenie utrzymało się przez co najmniej 1,8 s. Po co więc program podaje osobno pierwsze i ostatnie wejście? Wyobraź sobie dwa okręgi narysowane wokół środka kadru. Jeden ma promień 4 px, drugi 7 px. Śledź punkt odpowiadający kierunkowi do kuli.

1. W próbie 1 po 1571 ms punkt wszedł do mniejszego koła. Po chwili wyszedł. Od pierwszej do ostatniej próbki w tym krótkim przejściu minęło tylko 65 ms.
2. Przy drugiej decyzji punkt był między okręgami. Przy wymaganiu 7 px takie ustawienie wystarczało. Przy 4 px trzeba było jeszcze skorygować położenie.
3. Po powrocie do mniejszego koła punkt pozostał w nim do końca próby. Dopiero ten powrót spełnił wymaganie przy 4 px. Zobacz, jak przesuwa się pełny punkt względem pustego na rys. 11.
4. Odstęp próbek osi wynosił 5 ms. Różnicy −1 ms z ostatniego wiersza nie interpretujemy jako przyspieszenia.

**Co było z góry wiadome?** Gdy program przepuścił jedną okazję do korekty, na następną musiał poczekać około 1,8 s. Wynika to z harmonogramu.

**Co trzeba było sprawdzić?** Czy na wybranym zdjęciu kamera wyglądała na dobrze ustawioną, czy w chwili decyzji nadal była dobrze ustawiona i jak długo trwał skutek tej decyzji. Przy pierwszym przejściu przez środek wystarczało kilka setnych sekundy, żeby ocena się zmieniła. W niektórych próbach weryfikacyjnych program od razu zlecił ruch, po którym potrzebował jeszcze jednego. Dlatego nie wolno tłumaczyć wszystkich wyników czekaniem na następną decyzję.

**Czego nie zrobiliśmy w tym rachunku?** Nie uruchomiliśmy sterownika z progiem 7 px. Zmieniliśmy tylko sposób oceniania już zarejestrowanych ruchów. Gdyby program miał inny próg, mógłby wydać inne polecenia. Wyniki dla pozostałych par są w tabeli 15 w podrozdziale 9.5.

### Które liczby były znane przed doświadczeniem

| Liczba | Skąd się wzięła |
|---|---|
| 30 Hz i około 33,3 ms | Kamera ma wykonać 30 zdjęć w sekundę. 1000 ms podzielone przez 30 daje nominalny odstęp. |
| 1,5 s | Czas zadanej trajektorii. Rzeczywiste położenie może jeszcze się zmieniać po tym czasie. |
| 1,8 s | Ustawiony okres decyzji. Tyle samo przyjęto do potwierdzenia, że znacznik pozostał w paśmie. |
| 100 ms | Program obsługi poleceń sprawdza je 10 razy na sekundę. |
| 200 i 300 ms | Minimalny wiek wybieranych zdjęć. Różnica 1800 − 1500 wynosi 300 ms, a oczekiwanie na obsługę może pochłonąć około 100 ms. |
| 15 i 75 ms | Dwie zaplanowane chwile startu wewnątrz cyklu 100 ms. Do następnego sprawdzenia zostaje nominalnie 85 lub 25 ms. |
| 4 px | Umowny promień koła wokół punktu zadanego. Zmiana tego wymagania zmienia ocenę czasu. |
| 0,1 i 0,2 rad | Dwie zadane wielkości odchylenia rozłożone równomiernie na dwa przeguby. Przy 0,2 rad na każdy przypada około 0,1414 rad. |
| 5 ms i około 45 ms | Aktualizacja 200 Hz daje 5 ms na cykl. Przy założonym wzmocnieniu 0,1 uchyb za rampą po kroku odpowiada dziewięciu takim odcinkom. To odrębne zjawisko od wieku obrazu. |
| 0,707 px | Odległość między punktami różniącymi się o pół piksela w obu kierunkach. Zmiana początku układu współrzędnych zmienia porównanie liczb. |

**Sprawdzenie zrozumienia.** Czy na podstawie samego wieku 214 ms wiadomo, że pomiar jest zły? Na postoju idealna kamera może widzieć to samo przez cały ten czas. Podczas przejścia przez środek obrazu sytuacja może zmienić się w ciągu kilku klatek. Właśnie dlatego porównujemy mierzone położenie, czas i decyzję. Do rozdziałów o geometrii można wrócić po prześledzeniu tej jednej pary.

### Jak samemu sprawdzić wniosek na innej parze

Otwórz [zestawienie wersji A i B](wspolrzedne/seria_01/proby.csv). Odszukaj blok 1, próby 1 i 2. Oba ruchy wykonano z najnowszym zdjęciem. Zasłoń na razie [gotowe różnice](wspolrzedne/seria_01/pary.csv).

- Z kolumny `gz_wejscie_s` odczytaj 2,507 s dla A i 2,326 s dla B. Odejmij A od B i pomnóż przez 1000. Wynik −181 ms oznacza wcześniejsze wejście w B.
- Z kolumny `gz_koniec_mrad` odczytaj 0,61226479 i 0,03942239 mrad. Odejmij w tej samej kolejności. Po zaokrągleniu różnica wynosi −0,573 mrad.
- Sprawdź `wiek2_ms`. Otrzymasz 42 i 27 ms. Wiek też się zmienił. Ta para pokazuje różnicę między przebiegami, ale nie pozwala obliczyć, jaka część poprawy wynikała wyłącznie ze zmiany współrzędnych.
- Porównaj to z pierwszym wierszem tabeli 18 w załączniku B. Potem spróbuj samodzielnie odtworzyć wynik dla prób 3 i 4. Tym razem zdjęcie w B było starsze.

Do samodzielnego sprawdzenia zostają także opis własnego udziału w przygotowaniu stanowiska i tekstu oraz fragmenty lektur wskazane w [notatkach do literatury](Literatura.md). Warto umieć wskazać w projekcie, od którego momentu obliczenia są własne, co robi gotowa biblioteka i z jakiej pomocy korzystano.

## Dalsza lektura

Te notatki można czytać bez uruchamiania ROS 2. Wszystkie przykłady liczbowe oznaczone jako pomiary pochodzą z tego repozytorium. Przykłady rachunkowe służą do przećwiczenia pojęć. Pełne dane są w [pilotażu](opoznienia/seria_01/) i [serii głównej](faza/seria_01/). Zacznij od jednego wiersza danych, potem wróć do teorii.

| Co chcę zrozumieć | Gdzie zacząć |
|---|---|
| Jak z pojedynczego zdjęcia powstaje decyzja | Rozdziały 1–5. Przykład z pilotażu |
| Dlaczego cztery piksele to nie zawsze taki sam kąt | Rozdziały 6–8. Kamera, geometria i detektor |
| Skąd bierze się dodatkowe 1,8 s | Rozdziały 9–12. Sprzężenie zwrotne i czas |
| Co symulujemy, a czego nie sprawdziliśmy | Rozdziały 13–15. Napęd i wiarygodność pomiaru |
| Jak samodzielnie obronić wynik | Rozdziały 16–20. Doświadczenie, dane, zadania i pytania |
| Jak czytać serię główną | Rozdział 21. Porównanie faz po zakończeniu pomiarów |

**Spróbuj najpierw odpowiedzieć bez zaglądania do danych.** Kamera widzi nieruchomy znacznik. Obraz dociera 230 ms po wykonaniu. Czy położenie znacznika na obrazie jest jeszcze aktualne? Brakuje jednej informacji. Trzeba wiedzieć, co robiła kamera przez te 230 ms. Ta obserwacja prowadzi do pytania badawczego całej pracy.

Na początek otwórz [wykres](opoznienia/seria_01/przebiegi.png), [decyzje w bloku 1](opoznienia/seria_01/decyzje_1.csv) oraz [zestawienie prób](opoznienia/seria_01/wyniki.csv). Wybierz drugą próbę pierwszego bloku. W tabeli decyzji odpowiada mu siedem wierszy o numerze próby 2.

## 1. Co mierzy kamera

Dla obrazu 1280 × 720 punkt główny z CameraInfo wynosi (640, 360) px. Detektor wyznacza środek turkusowego obszaru. Różnice względem punktu głównego zapisujemy jako du i dv. Odległość od środka obrazu to długość wektora tych różnic.

$$
e = \sqrt{du^2 + dv^2}
$$

W drugiej decyzji próby 2 składowe wyniosły 1,971 i 2,573 px. Po podstawieniu otrzymasz 3,24 px. Program przyjmuje wynik do 4 px za wystarczający. Próg dotyczy promienia koła. Gdy obie składowe wynoszą 3 px, wynik to 4,24 px i próg jest przekroczony.

## 2. Jak stara jest informacja

W tej samej decyzji czas zegara symulacji wynosił 21,385 s. Sterownik użył obrazu z chwili 21,154 s oraz odczytu przegubów z 21,380 s. Odejmij czasy.

| Wielkość | Obliczenie | Wynik |
|---|---|---:|
| Wiek obrazu | 21,385 − 21,154 | 231 ms |
| Wiek stanu przegubów | 21,385 − 21,380 | 5 ms |
| Różnica czasu pomiarów | 21,380 − 21,154 | 226 ms |

W pliku źródłowym wszystkie czasy są w nanosekundach. Aby otrzymać milisekundy, różnicę dzielimy przez milion. Wiek 231 ms obejmuje wybór starszego obrazu. Nie jest to pomiar przepustowości sieci ani czasu działania OpenCV.

## 3. Dlaczego nieruchomy znacznik zmienia pozycję

Kiedy obraca się kamera, obraz nieruchomego znacznika przesuwa się na matrycy. W chwili wykonania wybranego zdjęcia błąd wynosił 3,24 px. Na ostatniej zarejestrowanej klatce o czasie nie późniejszym niż decyzja wynosił już 5,67 px. Przy kolejnej decyzji, około 1,8 s później, program zlecił korektę. Sprawdź kolumnę wynik w trzecim wierszu próby 2.

Teraz odszukaj próbę 3. Tam starszy obraz wskazywał 8,69 px, podczas gdy klatka kontrolna wskazywała 2,28 px. Ten sam mechanizm może więc zarówno odroczyć potrzebną korektę, jak i spowodować dodatkowy ruch. Przekroczenie progu w pojedynczej klatce nie rozstrzyga jeszcze, czy układ się ustalił.

## 4. Jak czytać czas centrowania

W pierwszej próbie kamera weszła do pasma po 1,532 s. Można to potwierdzić dopiero po odczekaniu co najmniej 1,8 s i sprawdzeniu kolejnych klatek. W tabeli podajemy czas początku takiego odcinka. Przerwa w obserwacji może wydłużyć pomiar nawet przy nieruchomej kamerze. Porównaj kolumny wejscie_s i wejscie_100ms_s.

Dla tej samej próby błąd na końcu może być mniejszy niż w innej próbie, choć proces trwał dłużej. Dlatego osobno oceniamy czas, liczbę poleceń i dokładność końcową. Użycie samego błędu końcowego ukryłoby dodatkowe ruchy.

## 5. Pytania kontrolne przed rozmową z promotorem

- **Czy 30 Hz oznacza 30 korekt na sekundę?** Kamera generuje około 30 obrazów na sekundę, a decyzje zapadają co 1,8 s. W jednym okresie sterownik otrzymuje nominalnie około 54 obrazów.
- **Czy opóźnienie zawsze pogarsza wynik?** Przy nieruchomej kamerze i nieruchomym znaczniku kolejne obrazy mogą być prawie identyczne. Znaczenie ma to, jak zmieniła się scena między pomiarem a decyzją.
- **Czy 300 ms to granica stabilności?** Nie. Przetestowaliśmy trzy warianty jednego sterownika. Nie wyznaczaliśmy granicy stabilności.
- **Czy zebraliśmy tysiące niezależnych doświadczeń?** Nie. Kolejne obrazy przedstawiają ten sam ruch. Porównujemy próby w trzech oddzielnych uruchomieniach.
- **Czy znamy rzeczywisty błąd fizycznego urządzenia?** Wynik dotyczy modelu. Położenie przegubów i geometria pozwalają sprawdzić wynik bez detektora, ale nie zastępują pomiaru sprzętowego.

Dalsza lektura jest opisana w [notatkach bibliograficznych](Literatura.md). [Instrukcja odtworzenia](opoznienia/README.md) wyjaśnia znaczenie wszystkich kolumn.

## 6. Trzy różne znaczenia słowa „położenie”

Wyobraź sobie telefon na statywie. Obracasz go w lewo. Kubek stoi na stole w tym samym miejscu, a na ekranie przesuwa się w prawo. Gdy pytasz o położenie kubka, możesz mieć na myśli współrzędne na stole, kierunek patrzenia z telefonu albo numer piksela na zdjęciu. Każda odpowiedź jest poprawna tylko w określonym układzie odniesienia.

| Układ | Co opisuje | Typowa jednostka |
|---|---|---|
| Świat Gazebo | Pozycję środka znacznika i pozycję kamery w tej samej przestrzeni | m |
| Przeguby | Obrót podstawy i pochylenie modułu względem jego mocowania | rad |
| Układ optyczny | Położenie przestrzenne względem środka kamery | m |
| Obraz | Kolumnę i wiersz wskazane przez detektor | px |

W ROS w układzie optycznym oś X biegnie w prawo, Y w dół, Z do przodu. W układzie korpusu typowa konwencja to X do przodu, Y w lewo i Z w górę. Sprawdź [REP 103](https://github.com/ros-infrastructure/rep/blob/master/rep-0103.rst) oraz [definicję ramki optycznej](../src/rws_1/description/robot_core.xacro). Gdy wektor w świecie wskazuje w przód korpusu, w ramce optycznej opisuje dodatnią głębokość. To samo położenie zapisaliśmy za pomocą innych współrzędnych.

**Położenie a kierunek.** Punkt ma współrzędne w metrach. Wektor jednostkowy określający kierunek ma długość jeden. Jeśli przesuniesz cały statyw o metr bez obracania, kierunek jego osi pozostanie taki sam, a kierunek od kamery do bliskiego kubka może wyraźnie się zmienić. Dlatego w naszym stanowisku rejestrujemy pozycję i orientację. Kamera jest odsunięta od osi obrotu. Podczas obrotu zmienia się też jej pozycja.

**Co oznaczają 0,1 i 0,2 rad w tabelach?** To nominalne długości wektora odchylenia w przestrzeni dwóch przegubów. Przy wartości 0,1 każda składowa ma wartość około 0,07071 rad. Z twierdzenia Pitagorasa długość wynosi 0,1 rad. Rzeczywisty kąt przestrzenny odczytujemy osobno. Położenie startowe jest tylko przybliżeniem położenia centralnego, a obroty przestrzenne składamy w określonej kolejności.

## 7. Jak powstaje obraz i skąd wiemy, ile wynoszą 4 px

W uproszczonym modelu kamery otworkowej promień przechodzący przez środek kamery łączy punkt sceny z jego obrazem. Z podobieństwa trójkątów wynika, że przesunięcie w obrazie zależy od ilorazu odległości poprzecznej i głębokości. Dla punktu w układzie optycznym o współrzędnych X, Y, Z i dodatnim Z otrzymujemy

$$
u = c_x + f_x X/Z, \qquad v = c_y + f_y Y/Z.
$$

Wartości $f_x$ i $f_y$ są ogniskowymi wyrażonymi w pikselach. Para $(c_x,c_y)$ to punkt główny. Obie wielkości odczytujemy z macierzy K w [CameraInfo](https://github.com/ros2/common_interfaces/blob/jazzy/sensor_msgs/msg/CameraInfo.msg). Tutaj punkt główny pokrywa się z przyjętym środkiem obrazu. Po zmianie kalibracji warto to sprawdzić ponownie. W prawdziwej kamerze mogą wystąpić przesunięcia punktu głównego i zniekształcenia obiektywu.

### Przykład ze stanowiska

Przy poziomym polu widzenia 1,047 rad i szerokości 1280 px połowa kadru ma szerokość 640 px. Ogniskową dla modelu symetrycznego można sprawdzić z zależności

$$
f_x=\frac{1280}{2\tan(1{,}047/2)}\approx 1108{,}77\ \mathrm{px}.
$$

Wartość zgadza się z odczytem CameraInfo. Dla przesunięcia wyłącznie w poziomie od środka o 4 px mamy

$$
\alpha=\arctan(4/1108{,}77)\approx 0{,}003608\ \mathrm{rad}
=3{,}608\ \mathrm{mrad}\approx 0{,}207^\circ.
$$

Przy bardzo małym kącie można zastąpić arctan(x) przez x, jeżeli wynik ma być w radianach. Sprawdź na kalkulatorze tryb RAD. Dla dużego przesunięcia albo innej ogniskowej trzeba wykonać pełne obliczenie. Przesunięcie o 4 px między dwiema kolumnami przy brzegu kadru odpowiada innej zmianie kąta niż 4 px od środka.

### Dlaczego nie trzeba znać odległości, żeby przesunąć obraz do środka

Punkty (0,1 m, 0 m, 2 m) i (0,2 m, 0 m, 4 m) mają ten sam iloraz X/Z. W idealnym modelu oba pojawią się w tej samej kolumnie i tym samym wierszu. Pojedynczy piksel wyznacza kierunek obserwacji. Nie pozwala samodzielnie rozstrzygnąć, który punkt był źródłem obrazu. W doświadczeniu oceniamy błąd obrazowy. Położenie przestrzenne znacznika jest wykorzystywane do kontroli wyniku poza sterownikiem.

## 8. Co detektor rzeczywiście mierzy

W [camera_markers.py](../src/rws_1/scripts/camera_markers.py) obraz jest dzielony według przedziałów składowych RGB. Dla turkusowego znacznika szukamy pikseli z małą składową czerwoną i dużymi zieloną oraz niebieską. Z tego powstaje maska, czyli obraz z informacją, które piksele spełniają warunek.

1. Piksele spełniające warunek są łączone w spójne obszary.
2. Detektor wybiera największy taki obszar. Może się pomylić, jeśli tło zawiera większą plamę tego samego koloru.
3. Mały obszar lub obszar dotykający krawędzi jest odrzucany. W drugim przypadku nie wiemy, jak duża część znacznika znajduje się poza kadrem.
4. Średnie współrzędne pikseli tworzą środek ciężkości obszaru. Jeśli połowa pikseli leży w kolumnie 640, a połowa w kolumnie 641, średnia wyniesie 640,5. To wyjaśnia ułamkowe wartości w CSV.

**Czy 0,06 px oznacza dokładność do sześciu setnych piksela?** Oznacza taką odległość środka wykrytego obszaru od wybranego punktu obrazu. Wynik obliczenia może mieć wiele cyfr, mimo że sam pomiar ma błąd systematyczny. W pilotażu porównanie rzutu środka kuli z położeniem wyznaczonym przez detektor wykazało różnice około 0,65–0,81 px. To różne definicje środka. Wpływ mogą mieć perspektywa, sposób rasteryzacji oraz próg segmentacji. Z pomiaru łącznego nie można ustalić udziału każdego z tych źródeł.

**Powtarzalność i zgodność z odniesieniem.** Jeśli dziesięć razy odczytasz 641 px, a położenie odniesienia to 640 px, rozrzut jest zerowy i błąd wynosi 1 px. Powtarzalny wynik może być obciążony. Podobnie w [pilotażu zakłóceń](pilotaz/) odnosimy obrazy zaszumione do wyniku detektora na czystej klatce. Badamy wrażliwość na zakłócenie. Wspólny dla obu obrazów błąd może zniknąć przy odejmowaniu.

### Ćwiczenie z projekcji

Otwórz [camera_projection.csv](../camera_projection.csv). Dla środkowego znacznika przewidywano około (628,59, 200,30) px. Detektor wskazał około (628,06, 199,65) px. Oblicz długość wektora różnic i porównaj ją z error_px. Powinno wyjść około 0,84 px. W tej kolumnie punktem odniesienia jest przewidywany rzut. W doświadczeniu centrowania odniesieniem jest środek obrazu. Nie porównuj tych liczb, jakby mierzyły ten sam błąd.

## 9. Gdzie zamyka się pętla sterowania

W pierwszej części badań podawaliśmy gotową pozycję przegubów i obserwowaliśmy ruch. Sterownik przegubu korzystał z własnego sprzężenia. Nie było wtedy zewnętrznej korekty z kamery. W drugiej części każdy ruch zmienia następne zdjęcie. Powstały dwie współpracujące pętle.

```text
środek obrazu jako wartość zadana
              ↓
        błąd w pikselach ← detektor ← obraz z kamery
              ↓                             ↑
      decyzja o korekcie                    │
              ↓                             │
       pozycja zadana                       │
              ↓                             │
      generator trajektorii                 │
              ↓                             │
    regulacja położenia przegubów → ruch kamery
              ↑                        │
              └──── stan przegubów ────┘
```

Wewnętrzna pętla odpowiada za realizację ruchu. Zewnętrzna ocenia, czy po wykonaniu ruchu obserwowany obiekt znalazł się tam, gdzie oczekiwaliśmy. Jeśli podasz raz współrzędne i później nie sprawdzisz obrazu, kolejne klatki nie mogą wpłynąć na ruch.

**Co to jest sterowanie wizyjne?** Obraz dostarcza informacji wykorzystywanej w sprzężeniu zwrotnym. W podejściu obrazowym (IBVS) błąd opisuje się za pomocą cech obrazu, przykładowo współrzędnych punktu. W podejściu pozycyjnym (PBVS) z obserwacji odtwarza się położenie i orientację w przestrzeni, a następnie używa ich w prawie sterowania. W projekcie błąd jest obrazowy, a korekta uproszczona. Nie rozwiązujemy pełnego zadania przestrzennego dla sześciu stopni swobody. Zobacz [Chaumette i Hutchinson, 2006](https://doi.org/10.1109/MRA.2006.250573).

**Dlaczego jeden punkt wystarcza do tego zadania?** Oceniamy dwie współrzędne na obrazie i możemy zmienić dwa kąty. Nie próbujemy ustalić orientacji kuli wokół jej własnej osi ani jej rozmiaru z samego zdjęcia. Liczba współrzędnych nie gwarantuje jeszcze poprawnej regulacji. Znacznik musi być widoczny, przeguby muszą mieć dostępny zakres ruchu, a lokalna zmiana każdej osi powinna wywoływać rozróżnialną zmianę obrazu.

## 10. Częstotliwość, okres i faza

Częstotliwość mówi, ile zdarzeń przypada na sekundę. Okres to czas między zdarzeniami. Dla regularnego sygnału $T=1/f$. Faza określa, w którym miejscu cyklu znajduje się inne zdarzenie. Tutaj wyrażamy ją w milisekundach od poprzedniego wywołania funkcji sterownika przegubów.

| Zdarzenie | Wartość nominalna | Co z tego wynika |
|---|---:|---|
| Krok świata Gazebo | 1 ms | Jedna sekunda symulacji obejmuje nominalnie 1000 kroków |
| Aktualizacja ros2_control | 200 Hz, czyli 5 ms | Stan przegubów może zmienić się wielokrotnie między klatkami |
| Obraz kamery | 30 Hz, czyli ok. 33,33 ms | Nie wybierzemy dowolnej chwili zdjęcia z ciągłej osi czasu |
| Sprawdzenie żądania ruchu | 10 Hz, czyli 100 ms | Polecenie może poczekać do kolejnego wywołania |
| Nowa decyzja na podstawie obrazu | 1,8 s, czyli ok. 0,556 Hz | Opuszczenie jednej korekty może kosztować niemal 1,8 s |

### Dlaczego przesunięcie o 60 ms może mieć znaczenie

W przykładzie zegar sterownika wywołuje funkcję w chwilach 0, 100, 200 ms. Pierwsza decyzja wizyjna zapada w chwili 15 ms. Do wywołania w 100 ms pozostaje 85 ms. Przy decyzji w chwili 75 ms pozostaje 25 ms. Ruch może więc mieć o około 60 ms więcej czasu do następnego pomiaru liczonego względem decyzji. Obie próby mają takie same okresy. Różni je wzajemne położenie zdarzeń w czasie.

```text
wywołania sterownika   0 ms                        100 ms
                       |------------------------------|
wariant pierwszy            ↑ 15 ms  ···············→ |
wariant drugi                                 ↑ 75 ms → |
```

Te 85 i 25 ms dotyczą oczekiwania na następne wywołanie. Samo wykonanie ruchu może zacząć się później. Odczyt timera nie jest potwierdzeniem przyjęcia żądania przez kontroler trajektorii.

Okres 1,8 s obejmuje 18 nominalnych okresów 100 ms i 54 nominalne okresy kamery. Przy idealnych zegarach wzajemne położenie zdarzeń może powtarzać się przez całą próbę. Wielokrotne uruchomienie eksperymentu w identycznej fazie może więc dać bardzo podobne wyniki i ukryć wrażliwość na początek próby. To powód wprowadzenia drugiej fazy w serii głównej.

## 11. Cztery czasy, które warto narysować na jednej osi

| Symbol | Chwila | Skąd ją znamy |
|---|---|---|
| $t_i$ | Utworzenie obrazu według nagłówka | obraz_ns |
| $t_q$ | Pomiar położeń przegubów | stan_ns |
| $t_d$ | Początek decyzji wizyjnej | ns w pliku decyzji |
| $t_c$ | Wywołanie funkcji sterownika | timer w serii głównej |

Wiek obrazu wynosi $t_d-t_i$, wiek stanu $t_d-t_q$, a różnica czasów pomiaru $t_q-t_i$. Ostatnia wielkość ma znak. Jeśli stan pochodzi ze starszego pomiaru niż obraz, wynik jest ujemny. W głównej serii dodatkowo zapisujemy kierunek kamery z symulatora. Pozwala on sprawdzić, jaki obrót rzeczywiście zaszedł w czasie od zdjęcia do decyzji.

**Co oznacza ustawienie 200 ms?** Przy chwili decyzji 10,000 s kwalifikują się klatki o czasie co najwyżej 9,800 s. Jeśli mamy obrazy z 9,781 i 9,814 s, użyjemy pierwszego z nich. Wiek wyniesie 219 ms. W pliku z wynikami trzeba odróżniać warunek eksperymentu od uzyskanej wartości.

**Czy wiek jest opóźnieniem sieci?** Nie można tego stwierdzić na podstawie tych danych. By odróżnić czas transmisji od oczekiwania w kolejce i obliczeń, potrzebne byłyby znaczniki na wejściu i wyjściu każdego etapu, ze wspólną podstawą czasu. Wybór starszej klatki symuluje skutek dostępności przeterminowanej informacji. Nie odtwarza całej pracy przeciążonego komputera.

**Zmienność odstępów czasowych** bywa nazywana jitterem. Średnia 30 Hz nie gwarantuje, że każda kolejna klatka dotrze po 33,33 ms. Dlatego sprawdzamy przebieg znaczników i największą lukę. Odstęp około 99 ms odpowiada mniej więcej trzem okresom. Sam zapis odbiorcy nie ujawnia, na którym etapie zabrakło ramek.

## 12. Jak czytać ROS 2 w tym projekcie

Węzeł to uruchomiony element programu realizujący określoną funkcję. Temat jest nazwanym kanałem przesyłania komunikatów. Typ komunikatu określa pola i ich znaczenie. Akcja służy do zlecania zadania trwającego w czasie, które może zwracać informację o postępie i wyniku.

| Składnik | Rola w doświadczeniu |
|---|---|
| Gazebo Sim | Aktualizuje świat, położenie ogniw, stan kamery i obrazy |
| Xacro i URDF | Opisują geometrię, przeguby, powiązania i parametry modelu |
| ros_gz_bridge | Przekazuje wybrane komunikaty przez granicę Gazebo i ROS 2 |
| /clock | Dostarcza czas symulacji węzłom z use_sim_time |
| /rws/camera/image | Obraz wraz z nagłówkiem |
| /rws/camera/camera_info | Parametry kamery potrzebne do interpretacji obrazu |
| /joint_states | Nazwy i odczyty przegubów |
| ros2_control | Udostępnia interfejsy przegubów i kontrolery |
| colcon | Buduje pakiety. Po zmianie źródła należy upewnić się, że uruchamiana jest właściwa wersja |

Jeżeli Gazebo wykonuje sekundę symulacji w dwie sekundy zegara ściennego, czas ruchu 1,5 s w wynikach pozostaje czasem symulacji. Funkcja time.monotonic w rejestratorze służy do wykrycia zatrzymania eksperymentu. Nie odejmujemy jej wartości od nagłówka ROS. Takie odejmowanie mieszałoby dwie różne osie czasu.

**Jak odnaleźć drogę jednego pomiaru w kodzie?**

1. [Definicja kamery](../src/rws_1/description/gazebo_sensors.xacro) określa rozdzielczość i częstość obrazów.
2. [Most](../src/rws_1/config/gz_bridge.yaml) wskazuje kierunki oraz typy wiadomości.
3. [Rejestrator](opoznienia/pomiar.py) zapisuje odebrane obrazy jako czas i wynik detekcji. Bufor obejmuje do 32 klatek. Przy nominalnych 30 Hz różnica między najnowszym i najstarszym zdjęciem to około 31/30 s.
4. [Węzeł kamery](../src/rws_1/scripts/center_camera.py) sprawdza widoczność i odchylenie. Decyzja o pozostaniu w paśmie nie wymaga wysłania nowego polecenia.
5. [Analiza](opoznienia/analiza.py) ocenia ponownie przebieg na podstawie wszystkich odebranych klatek, również tych pominiętych przez sterownik.

Warto przeczytać w tej kolejności funkcje on_image, run, step, trial i confirm. Przy każdej zapisz, które dane były już znane w czasie pracy programu, a które można obliczyć dopiero po zakończeniu rejestracji. Klatki wykonanej po decyzji wolno użyć do oceny tej decyzji po eksperymencie. Sterownik w chwili decyzji nie mógł jej znać.

## 13. Dynamika przegubu a kształt zadanej trajektorii

W [serii 02](dynamika/pomiar_02/miary.csv) czas narastania wyniósł około 1,2 s. Skąd ta liczba? Wartość docelowa została przekazana jednorazowo, ale kontroler rozłożył zmianę położenia na 1,5 s. W zapisie referencji widać prawie liniowo narastającą rampę. Przejście od 10% do 90% zajmuje 80% całego odcinka, czyli 1,2 s. Odczytanie tej liczby jako stałej czasowej silnika byłoby błędem.

| Miara | Jak ją rozumiem | Na co uważać |
|---|---|---|
| Czas narastania | Różnica chwil osiągnięcia 90% i 10% zmiany | Mała różnica od czasu narastania referencji nie oznacza zerowego opóźnienia |
| Czas regulacji | Pierwsze wejście do zadanego pasma z wymaganym pozostaniem | Trzeba określić pasmo, początek czasu i długość obserwacji |
| Przeregulowanie | Maksymalne przekroczenie wartości końcowej odniesione do amplitudy | Próbkowanie może pominąć krótki szczyt |
| Błąd nadążania | Wartość zadana w danej chwili pomniejszona o odczyt pozycji | Podczas ruchu nie odejmujemy odczytu od odległej pozycji końcowej |
| Błąd końcowy | Błąd w zdefiniowanym końcowym oknie pomiaru | Może być mały mimo dużych odchyleń w trakcie ruchu |

W badaniu osi pasmo wynosiło ±2% zmiany kąta. Przy ruchu 0,1 rad odpowiada to 0,002 rad. Podczas centrowania używamy stałego promienia 4 px bez względu na początkowe odchylenie. Czasów z tych dwóch doświadczeń nie wolno utożsamiać.

### Co oznacza RMS

Dla próbek błędu $e_i$ liczymy pierwiastek ze średniej kwadratów

$$
e_{RMS}=\sqrt{\frac{1}{N}\sum_{i=1}^{N}e_i^2}.
$$

Dla błędów −2, 0 i +2 mrad średnia ze znakiem wynosi zero. Średni błąd bezwzględny wynosi 1,33 mrad, a RMS około 1,63 mrad. Średnia ze znakiem ujawnia stałe przesunięcie, ale potrafi ukryć odchylenia w obie strony. RMS silniej reaguje na pojedyncze duże wartości. Gdy próbki przychodzą nierównomiernie, zwykła średnia daje większą wagę chwilom, w których zapisano więcej próbek. Dlatego w krótkich oknach w badaniu obciążenia stosujemy też całkowanie po czasie.

### Co naprawdę oznaczało 45 ms

Na środkowym odcinku ruchu przy prędkości około 0,133 rad/s błąd wynosił około 0,006 rad. Podzielenie błędu przez prędkość daje około 0,045 s. To czas, w którym referencja przebywa odległość równą zaobserwowanemu błędowi. Nie wynika z tego, że sieć przesyłała komunikat przez 45 ms.

Dwa układy mogą podobnie zachowywać się na odcinku o stałej prędkości. Pierwszy dokładnie odtwarza sygnał po czasie zwłoki. Drugi reaguje od razu, lecz stopniowo dochodzi do zadanej wartości. Gdy rampa się kończy, pierwszy układ jeszcze przez chwilę powtarza wcześniejszą linię, a drugi stopniowo zmniejsza błąd. Warto obejrzeć początek i koniec [wykresu błędu nadążania](dynamika/porownanie.png).

### Dlaczego wychodzi akurat dziewięć okresów sterownika

Weź ruch o 0,1 rad w 1,5 s. W jednym cyklu 5 ms wartość zadana rośnie o 0,333 mrad. Wyobraź sobie, że po poprzednim kroku brakuje dokładnie 3 mrad. Przed kolejnym krokiem zadanie odsuwa się o dalsze 0,333 mrad. Jeżeli w ciągu cyklu przegub pokona 10% całej różnicy, to przesunie się o 0,333 mrad. Ile zostanie? Znowu 3 mrad. W ten sposób przy stałej prędkości może utrzymywać się stały uchyb.

Podziel 3 mrad przez 0,333 mrad na cykl. Otrzymasz około 9 cykli. Przy 200 Hz trwa to 45 ms. Gdy obserwujesz uchyb przed krokiem, dzielisz 3,333 mrad przez 0,333 i wychodzi 10 cykli. To tłumaczy różnicę między 45 a 50 ms. Nie zamieniaj tych wielkości z czasem od wydania polecenia do początku obrotu.

Po zatrzymaniu wartości zadanej przegub ma do pokonania coraz mniejszy odcinek. Po dziesięciu krokach zostaje około 35% początkowej różnicy. Sprawdź [pierwszy wiersz obliczeń](jedna_os/kontrola.csv). Podziel 1,041 przez 2,985 i porównaj z 0,9 podniesionym do dziesiątej potęgi. To sprawdzenie wykorzystuje tylko dwa miejsca tego samego przebiegu. W [programie](jedna_os/kontrola.py) można sprawdzić również różnicę w każdym wierszu.

### Dlaczego jedna milisekunda może zmienić wynik o kilka pikseli

W [piątym ruchu A](jedna_os/obraz/seria_03/5A/obrazy.csv) ostatnia klatka odebrana do 1,600 s od komendy dotarła w 1,561 s. Program wyznaczył 632,82 px. Kolejną odebrał w 1,601 s, z wynikiem 635,34 px. Przy terminie 1,600 s druga klatka była jeszcze niedostępna. Przesunięcie terminu o 1 ms w tym konkretnym zapisie zmieniłoby wybór o całą klatkę. Nie oznacza to przemieszczenia o 2,52 px w ciągu milisekundy. Obrazy wykonano w różnych chwilach i trzeba sprawdzić ich nagłówki.

Odczytaj [czas komendy](jedna_os/obraz/seria_03/5A/komenda.txt), odejmij go od wartości odbior_ns i podziel przez miliard. Powtórz obliczenia dla zdjecie_ns. Zwróć uwagę, że są to czasy w symulacji. [Rysunek z pierwszej pary](jedna_os/obraz/klatki.png) pokazuje inne podejście przy tej samej zadanej fazie. W nim klatka ze współrzędną około 635,34 px zdążyła dotrzeć przed terminem.

## 14. Dlaczego cięższy moduł nie musiał poruszać się wolniej

W najprostszym modelu obrotu wokół stałej osi wypadkowy moment sił jest iloczynem momentu bezwładności i przyspieszenia kątowego. Przy takim samym wypadkowym momencie większa bezwładność oznacza mniejsze przyspieszenie. W naszym doświadczeniu nie narzucaliśmy tej samej wartości momentu. Ten warunek jest kluczowy.

**Masa i moment bezwładności.** Dwa moduły mogą ważyć tyle samo i mieć różne momenty bezwładności. Wkład małej masy do momentu bezwładności wynosi $m r^2$, gdzie r to odległość prostopadła od osi. Przesunięcie masy dwa razy dalej zwiększa jej wkład czterokrotnie. Dla całego ciała przy przejściu między równoległymi osiami stosujemy twierdzenie Steinera

$$
J_O=J_C+m d^2.
$$

Symbol C oznacza oś przechodzącą przez środek masy, a d to odległość między osiami. Weź [odczyt dla wariantu podstawowego](dynamika/pomiar_06/modul.txt). Wstaw 10,5 kg, 0,006667 m i 0,091916 kg·m². Otrzymasz około 0,09238 kg·m² względem osi elewacji. W wariancie ciężkim otrzymaliśmy 0,17368 kg·m². Wzrost wynosi około 88%, mimo że masa samego korpusu wzrosła o 100%. Kamera i dalmierz pozostały takie same.

**Dlaczego nie wystarczy spojrzeć na wpisy PID w YAML?** Plik może zawierać parametry, które nie biorą udziału w wybranym trybie pracy. Najpierw sprawdź aktywny interfejs. W [konfiguracji kontrolera](../src/rws_1/config/controllers.yaml) zadawana jest pozycja. W [dokumentacji gz_ros2_control](https://control.ros.org/jazzy/doc/gz_ros2_control/doc/index.html) odszukaj Position Command Interface. W tej konfiguracji ruch może być prawie identyczny mimo różnicy obciążeń. Nie zarejestrowano ani momentu wymaganego przez silnik, ani poboru prądu. Badanie nie dowodzi obojętności masy w prawdziwym mechanizmie.

## 15. Jak sprawdzamy kierunek kamery bez korzystania z detektora

W serii głównej są trzy drogi obserwacji.

| Droga | Dane wejściowe | Co może ujawnić |
|---|---|---|
| A. Obraz | Kolorowe piksele i środek kadru | Zachowanie faktycznego algorytmu detekcji |
| B. Kinematyka | Odczyty przegubów oraz wymiary modelu | Czy obliczenia geometryczne przewidują kierunek kamery |
| C. Gazebo | Pozycja sensora i jego kierunek w układzie świata | Czy wynik drogi B zgadza się ze stanem modelu bez odtwarzania łańcucha przegubów w Pythonie |

Drogi B i C są niezależne obliczeniowo, ale korzystają z tego samego modelu. Jeśli wymiary zbudowanego kiedyś urządzenia będą inne, obie drogi mogą zgadzać się ze sobą i jednocześnie różnić od urządzenia. To jest różnica między weryfikacją spójności implementacji a walidacją względem sprzętu.

### Jak z wektorów otrzymać kąt

Niech $C$ będzie pozycją kamery, a $P$ środkiem znacznika w świecie. Wektor $b=P-C$ wskazuje od kamery ku znacznikowi. Wektor $a$ jest kierunkiem patrzenia kamery odczytanym w tym samym układzie. Używamy zależności

$$
\alpha=\operatorname{atan2}(\lVert a\times b\rVert, a\cdot b).
$$

Iloczyn skalarny zawiera cosinus kąta, a długość iloczynu wektorowego sinus kąta. Oba zawierają ten sam czynnik będący iloczynem długości wektorów. Zastosowanie atan2 pozwala pominąć ten czynnik i dobrze rozróżnia małe kąty. Dla dwóch zgodnie skierowanych wektorów dostaniemy 0, dla prostopadłych około 1,571 rad. Gdy kamera i znacznik znajdują się w tym samym punkcie, kierunek do znacznika jest nieokreślony. W naszym stanowisku nie zachodzi taka sytuacja.

[Wtyczka Gazebo](../src/rws_1/src/camera_pose.cpp) pobiera pozycję sensora przez worldPose w PostUpdate. Obraca lokalny wektor (1, 0, 0) zgodnie z orientacją sensora Gazebo. Pozwala to odczytać kierunek w świecie. W kolumnach fx, fy, fz pliku poza zapisujemy właśnie ten wektor. Litera f oznacza tutaj forward. Te kolumny nie są ogniskowymi z CameraInfo.

### Co sprawdza porównanie w ruchu

Odczyt sensora i odczyt przegubów nie muszą wypadać w tych samych chwilach. Dla dwóch sąsiednich odczytów przegubu interpolujemy kąt do czasu pomiaru z Gazebo. Przy zmianie ze 100 do 101 mrad w czasie od 20 do 25 ms interpolacja daje 100,4 mrad w chwili 22 ms. Jeśli między odczytami nastąpiło gwałtowne przyspieszenie, prosta jest tylko przybliżeniem.

Przy prędkości 0,2 rad/s przesunięcie znacznika czasu o 1 ms odpowiada zmianie o 0,2 mrad. W spoczynku taki sam błąd czasu praktycznie nie zmieni wyniku. Dlatego sprawdzamy osobno ruch i ostatnią sekundę. Mała różnica po zatrzymaniu nie jest pełnym dowodem synchronizacji podczas ruchu.

## 16. Jak zaplanować doświadczenie, żeby wynik dało się obronić

**Pytanie badawcze** powinno wskazywać, co zmieniasz, co obserwujesz i w jakich warunkach. „Czy kamera działa dobrze?” nie określa ani miary, ani punktu odniesienia. „Jak zmieni się czas utrzymanego wejścia w promień 4 px po wybraniu starszej klatki przy dwóch fazach startu?” pozwala wskazać konkretne kolumny tabeli.

### Plan doświadczenia

| Rola | Co do niej należy w serii głównej |
|---|---|
| Czynniki zmieniane celowo | Nominalne odchylenie, minimalny wiek klatki, faza początku |
| Wielkości obserwowane | Czas centrowania, liczba poleceń, błąd na końcu, zgodność drugiej decyzji |
| Warunki utrzymywane | Znacznik, kamera, czas trajektorii, próg i okres decyzji |
| Blok | Jedna sesja symulatora zawierająca wszystkie 12 kombinacji |
| Zmienne kontrolne w zapisie | Faktyczny wiek, odstęp między klatkami, zmierzona faza, stan przed ruchem |

Liczba kombinacji wynosi $2\times3\times2=12$. W każdym z trzech uruchomień wszystkie kombinacje występują po jednym razie. Daje to 36 prób. Pilotaż obejmował 18 prób według innej procedury. Nie dopisujemy ich do serii głównej jako dodatkowych powtórzeń.

**Po co losować kolejność?** Jeśli najpierw wykonasz wszystkie krótkie opóźnienia, a później długie, zmiana obciążenia komputera może pomieszać się z wpływem wieku obrazu. Losowanie kolejności pomaga ograniczyć ten problem. W każdym bloku użyto innego zapisanego ziarna generatora. Ziarno pozwala odtworzyć kolejność prób, ale nie gwarantuje identycznego harmonogramu pracy systemu operacyjnego.

**Dlaczego porównujemy parami?** Wyobraź sobie, że każde uruchomienie ma trochę inny narzut. W jednym bloku odejmujemy czas wariantu podstawowego od czasu wariantu ze starszą klatką przy tej samej fazie i odchyleniu. Następnie oglądamy trzy takie różnice. W ten sposób porównujemy warunki wewnątrz tego samego uruchomienia. Szczegóły idei blokowania opisuje [NIST, rozdział 5.3.3.2](https://www.itl.nist.gov/div898/handbook/pri/section3/pri332.htm).

### Co to jest interakcja czynników

Załóżmy, że zmiana wieku obrazu o tę samą wartość wydłuża czas o 0,03 s przy małym odchyleniu i o 1,77 s przy dużym. Wtedy opis „starszy obraz wydłuża czas średnio o 0,90 s” maskuje najciekawszą informację. Wpływ wieku zależy od warunków początkowych. Taką zależność nazywamy interakcją. W pilotażu różnice median dla wariantu 200 ms wyniosły 0,033 i 1,775 s. Ich różnica wynosi 1,742 s. To opis obserwacji, nie wynik testu istotności.

W serii głównej dokładamy trzeci czynnik. Jeżeli różnice między wariantami wieku są podobne dla obu faz, obserwacja jest mniej wrażliwa na te dwa ustawienia początku. Jeśli się różnią, trzeba opisać, w jakich warunkach wystąpił efekt. Dwie wartości fazy nie opisują całego zakresu 0–100 ms.

## 17. Jak czytać wynik bez naciągania statystyki

### Mediana i zakres

W pilotażu dla 0,1 rad i 300 ms uzyskaliśmy 4,744, 6,744 i 4,911 s. Po uporządkowaniu jest to 4,744, 4,911, 6,744. Mediana to środkowa liczba, czyli 4,911 s. Średnia wynosi około 5,466 s. Rozstęp to 6,744 − 4,744 = 2,000 s. Podanie samej mediany ukryłoby najdłuższą próbę, dlatego warto pokazywać wszystkie trzy punkty.

### Różnica median a mediana różnic

Weź wymyślone czasy A = [1, 2, 5] oraz B = [3, 5, 6] s. Odejmowanie median daje 5 − 2 = 3 s. Po odjęciu wyników wewnątrz kolejnych bloków otrzymasz [2, 3, 1] s. Mediana tych różnic to 2 s. W obu rachunkach nie ma błędu. Pierwszy opisuje dwa zestawy osobno, drugi zachowuje informację o parowaniu. W tabeli serii głównej para_s oznacza drugi rachunek.

### Dlaczego nie traktujemy 6434 klatek jak 6434 niezależnych eksperymentów

Kolejne zdjęcia dotyczą tego samego ruchu. Stan z jednej chwili wpływa na następną. Gdybyśmy skopiowali każdy wiersz dziesięć razy, nie uzyskalibyśmy nowych powtórzeń ruchu. W pilotażu wykonaliśmy po trzy próby dla warunku. W serii głównej również po trzy dla każdej kombinacji wszystkich czynników. To wystarcza do obejrzenia powtarzalności i rozrzutu, lecz słabo opisuje rzadkie zdarzenia. Nie deklarujemy niezawodności 100% na podstawie kompletu powodzeń w małej próbie.

### Jak odróżnić czas ruchu od czasu potwierdzenia

1. Znajdź pierwszą bieżącą klatkę z błędem nie większym niż 4 px.
2. Obserwuj kolejne klatki. Jeśli błąd przekroczy próg, szukaj początku od nowa.
3. Jeżeli brakuje pomiaru lub przerwa jest większa niż 66,67 ms, nie mamy ciągłego potwierdzenia. Rozpoczynamy nowy odcinek.
4. Po uzyskaniu 1,8 s ciągłej obserwacji zapisz czas początku odcinka. Potwierdzenie stało się dostępne później.
5. Sprawdź również, czy po potwierdzeniu nie wystąpiło następne wyjście z pasma.

Jeśli w ciągu 12 s nie uzyskano potwierdzenia, nie wpisuj zera ani 12 s jako zmierzonego czasu. Znasz koniec obserwacji, lecz nie znasz wyniku poza oknem. Należy podać liczbę niepotwierdzonych prób i omówić przyczynę. Jeżeli nastąpiła awaria zapisu, trzeba odróżnić ją od niepowodzenia regulacji.

### Analiza wrażliwości

W podstawowym obliczeniu dopuszczamy przerwę dwóch nominalnych okresów obrazu. Pomocniczo sprawdzamy limit 100 ms. Wynik zmieniający się pod wpływem tej decyzji wymaga obejrzenia surowego przebiegu. Nie zastępujemy po fakcie kryterium takim, które daje najładniejszą tabelę. Pokazujemy oba wyniki oraz wyjaśniamy, co znaczy każdy z nich. To samo dotyczy progu 4 px. Jest to ustawienie przyjęte w programie, a nie norma dokładności dla wszystkich kamer.

## 18. Laboratorium z plikami projektu

Poniższe czynności możesz wykonać bez Gazebo. Wystarczą Python i zapisane dane. Zacznij w głównym katalogu repozytorium dev_ws.

### Zadanie A. Odtwórz decyzję z surowego pliku

```bash
python3 - <<'PY'
import csv
import math
with open('praca/opoznienia/seria_01/decyzje_1.csv') as plik:
    wiersze = [r for r in csv.DictReader(plik) if r['proba'] == '2']
for r in wiersze:
    wiek = (int(r['ns']) - int(r['obraz_ns'])) / 1e6
    blad = math.hypot(float(r['du']), float(r['dv']))
    print(f"{wiek:5.0f} ms  {blad:7.2f} px  {r['wynik']}")
PY
```

Porównaj drugi i trzeci wiersz. W którym z nich sterownik pobrał nowszy obraz w sensie mniejszego wieku? W którym obraz powstał później na osi czasu? To różne pytania. Starsza czasowo klatka może mieć mniejszy wiek w chwili swojej decyzji niż kolejna w chwili następnej decyzji.

### Zadanie B. Zmień sposób oceny bez zmieniania danych

```bash
python3 - <<'PY'
import csv
with open('praca/faza/seria_01/proby.csv') as plik:
    for r in csv.DictReader(plik):
        a = float(r['wejscie_s'])
        b = float(r['wejscie_100ms_s'])
        if abs(a - b) > 0.001:
            print(r['blok'], r['proba'], a, b, r['luka_ms'])
PY
```

Dla każdego wypisanego wiersza odszukaj gz_wejscie_s, czyli czas spełnienia zbliżonego kryterium geometrycznego przy ciągłym zapisie sensora. Nie oczekuj idealnej zgodności definicji, bo detektor i geometryczny środek znacznika różnią się. Sprawdź, czy różnica jest rzędu pojedynczych klatek czy całych sekund.

### Zadanie C. Odczytaj próbkę pozy z archiwum

```bash
python3 - <<'PY'
import csv
import gzip
import math
with gzip.open('praca/faza/seria_01/poza_1.csv.gz', 'rt') as plik:
    r = next(csv.DictReader(plik))
    a = [float(r[k]) for k in ('fx', 'fy', 'fz')]
    print('Czas w sekundach', int(r['ns'])/1e9)
    print('Długość wektora kierunku', math.hypot(*a))
PY
```

Wynik powinien być bardzo bliski jedności. Sprawdzenie długości nie wykrywa zamiany osi ani pomyłki znaku. Dlatego drugi test powinien wykorzystywać znane ustawienie kamery. W położeniu zerowym w naszym świecie kierunek obserwacji powinien być bliski (1, 0, 0).

## 19. Zadania do samodzielnego rozwiązania

Najpierw zakryj odpowiedzi. Każde zadanie dotyczy jednej pułapki interpretacyjnej z tej pracy.

1. Obraz ma 1280 × 720 px. Środek znacznika wypada w (643, 364). Czy mieści się w promieniu 4 px?
2. Decyzja przypada na 5,400 s. Zdjęcie wykonano w 5,178 s, stan przegubów odczytano w 5,391 s. Ile wynoszą oba wieki i różnica czasu pomiarów?
3. Klatki mają znaczniki 2,750, 2,783, 2,816 i 2,849 s. Którą dostępną klatkę wybierze program przy decyzji 3,000 s i minimalnym wieku 200 ms?
4. Przegub wykonuje ruch o 0,2 rad w 1,5 s ze stałą prędkością referencji. Jak duża jest zmiana referencji w ciągu 30 ms? Co stanie się z tym wynikiem po zakończeniu rampy?
5. Przez 1,2 s wszystkie klatki są w paśmie, potem błąd na jednej klatce wynosi 4,2 px. Przez następne 2 s wszystkie klatki są w paśmie. Kiedy można rozpocząć zaliczony odcinek?
6. Fabrycznie identyczny sterownik uruchomiono w dwóch sesjach. W pierwszej przy opóźnieniu 200 ms uzyskano 4 s, w drugiej 3 s. Czy wystarczy to, aby stwierdzić poprawę?
7. Kamera i znacznik są nieruchome. Zmieniasz wiek klatki z 20 do 320 ms. Czy powinieneś oczekiwać ruchu obrazu wynikającego wyłącznie z geometrii?
8. W ciągu 12 s zarejestrowano 350 obrazów. Czy można stwierdzić, że sieć zgubiła dokładnie 10 wiadomości?
9. Dwa algorytmy uzyskują na końcu 1 px błędu. Jeden osiąga pasmo po 2 s, drugi po 5 s i wykonuje dwa dodatkowe ruchy. Który wynik trzeba pokazać w pracy?
10. Program stwierdza 0,2 px błędu. Niezależny rzut geometryczny wskazuje różnicę 0,8 px względem detektora. Czy można podać rzeczywisty błąd osi jako 1,0 px?

### Odpowiedzi

1. Nie. Długość wektora (3, 4) wynosi 5 px.
2. Obraz ma 222 ms, stan 9 ms. Pomiary dzieli 213 ms.
3. Obraz z 2,783 s ma 217 ms. Następny jest za młody, choć jego czas jest bliższy 2,800 s.
4. Około 0,004 rad, czyli 4 mrad. Na stałym odcinku po zakończeniu rampy zmiana referencji wynosi zero. Przegub może jeszcze dochodzić do położenia końcowego.
5. Od pierwszej klatki w paśmie po przekroczeniu. Poprzednie 1,2 s nie jest doliczane do kolejnego odcinka.
6. Brakuje co najmniej porównania z wariantem odniesienia w obu sesjach i informacji o pozostałych warunkach.
7. Przy stałej geometrii kierunek się nie zmienia. Zmiany detekcji mogą jednak wynikać z szumu, oświetlenia lub błędów zapisu.
8. Nie. Liczba nominalna to około 360. Trzeba sprawdzić rzeczywiste czasy generacji, granice okna, dostarczanie oraz działanie odbiorcy.
9. Pokaż oba czasy, oba błędy końcowe i liczbę ruchów. Przy ocenie szybkości pierwszy wariant jest korzystniejszy. Nie masz jeszcze danych o energii lub zużyciu napędów.
10. Nie. Błędy są wektorami. Bez informacji o ich kierunkach nie można po prostu dodać długości. Same dwie odległości dopuszczają zakres od 0,6 do 1,0 px, o ile odnoszą się do tych samych punktów na tej samej klatce.

## 20. Jak obronić metodę przed recenzentem

### „Wynik jest przecież oczywisty. Stare zdjęcie jest gorsze.”

W spoczynku wiek obrazu nie musi mieć skutków geometrycznych. W ruchu ważne jest, czy błąd przekroczył próg i w jakiej chwili zapada następna decyzja. W pilotażu 200 ms dało różnicę median o 0,033 s w jednym ustawieniu i o 1,775 s w drugim. Wartość doświadczenia polega na powiązaniu konkretnego obrazu z konkretną decyzją i dalszym przebiegiem.

### „Po co Gazebo, skoro można wygenerować przesuwający się punkt w Pythonie?”

Prosty model stanowi dobry punkt kontrolny. W Gazebo kolejna obserwacja zależy od poprzedniego polecenia, trajektorii, przesunięcia kamery względem osi obrotu oraz obrazu wygenerowanego w scenie. Testujemy również przesyłanie danych i integrację z ROS 2. Gdyby celem było tylko porównanie filtrów na jednym obrazie, wystarczyłaby zapisana klatka.

### „Skąd wiadomo, że wynik nie jest skutkiem arbitralnego okresu 1,8 s?”

Jest częściowo jego skutkiem. Kamerę ustawiono na 30 klatek na sekundę. O tym, kiedy program sprawdzi położenie znacznika i ewentualnie wyda kolejne polecenie, decyduje osobny zegar. W [dodatkowej serii](okres/README.md) między decyzjami upływało nominalnie 51, 54 albo 57 okresów kamery. Krok 100 ms odpowiada jednemu cyklowi sprawdzania żądań ruchu. Pozwala przesunąć decyzję względem końca obrotu przy zachowaniu zbliżonej fazy względem obsługi żądań.

**Jak zyskać ponad sekundę, czekając na zdjęcie o 100 ms dłużej?**

Otwórz [tabelę prób](okres/seria_01/proby.csv) i wybierz drugi blok. Czas licz od pierwszej decyzji. Przy drugiej decyzji sprawdź kolumny zdjecie2_ms, wybrana_px i wynik2. Próg wynosił 4 px.

1. Przy okresie 1,8 s w próbie 1 program w chwili 1800 ms wybrał zdjęcie z chwili 1585 ms. Miało więc 215 ms. Błąd na zdjęciu wynosił 2,15 px. Znacznik właśnie przechodził blisko środka. Na dwóch zdjęciach otaczających chwilę decyzji błąd przekraczał już 5,5 px. Program poczekał do kolejnej decyzji. Oś weszła na stałe w dopuszczalne pasmo po 4367 ms. W próbie 6 z najnowszym obrazem było to 2567 ms. Różnica wyniosła 1800 ms.
2. Przy okresie 1,9 s w próbie 2 zdjęcie pochodziło z chwili 1695 ms. Miało 205 ms i pokazywało błąd 5,08 px. Program od razu zlecił korektę. Czas wejścia wyniósł 2736 ms, a w próbie 5 z najnowszym obrazem 2667 ms. Różnica wyniosła 69 ms.
3. Dla starszych zdjęć uzyskaliśmy skrócenie o 4367 − 2736 = 1631 ms. Dla najnowszych czas wzrósł o 2667 − 2567 = 100 ms. Te dwa rachunki pokazują, dlaczego mniejsza różnica w parze sama w sobie nie wystarcza do wyboru okresu.

**Policz sam wynik dla 1,7 s.** W [tabeli par](okres/seria_01/pary.csv) odejmij w każdym bloku czas dla najnowszego zdjęcia od czasu dla starszego. Po uporządkowaniu otrzymasz 756, 2340 i 2385 ms. Środkowa wartość to 2340 ms. Gdyby najpierw obliczyć mediany obu grup, wyszłoby 4912 − 2527 = 2385 ms. W pierwszym rachunku każdy wynik porównujesz z odniesieniem z tego samego uruchomienia Gazebo. Sprawdź też, dlaczego w pierwszym bloku różnica wyniosła tylko 756 ms. Tam nawet najnowsze dostępne zdjęcie pokazało 3,81 px i program odłożył korektę.

### „Co w tym projekcie jest samodzielnym wkładem inżynierskim?”

W odpowiedzi pokaż konkretne elementy, które rozumiesz i umiesz odtworzyć. Należą do nich konfiguracja modelu, ustalenie dwóch sposobów kontroli błędu, projekt macierzy doświadczenia, rejestracja zdarzeń oraz ocena wrażliwości wniosku na braki danych. Wskaż też, z jakich gotowych bibliotek i narzędzi korzystałeś. Nie przedstawiaj gotowego kontrolera ROS 2 ani podstawowych praw geometrii jako własnego wynalazku.

### „Czy wyniki da się przenieść na sprzęt?”

Można sformułować hipotezę dotyczącą wpływu rozbieżności czasu pomiarów i zaproponować procedurę jej sprawdzenia. Wartości czasów, progów i rozrzutu wymagają pomiarów na sprzęcie. Brakuje między innymi rzeczywistych czasów ekspozycji, charakterystyki napędów, luzów, wpływu obciążenia i niezależnej kalibracji.

### „Co zrobiłbyś inaczej, gdybyś zaczynał od początku?”

Od pierwszego pomiaru rejestrowałbym obok siebie czasy użytych danych i stan odniesienia, a także zachował próbki obrazów w okolicach decyzji. Obecne CSV pozwalają odtworzyć analizę współrzędnych. Bez pierwotnych obrazów nie można zastosować nowego detektora dokładnie do tych samych zdjęć. Wymagałoby to nowej rejestracji.

## 21. Jak przeczytać serię główną i pokazać ją na obronie

### Jedno zdjęcie może zmienić cały dalszy przebieg

Otwórz [wykres dwóch prób](faza/seria_01/prog.png). W obu doświadczeniach planowane odchylenie wynosiło 0,1 rad, faza 75 ms, a minimalny wiek zdjęcia 300 ms. W obu przy drugiej decyzji sterownik wykorzystał klatkę mającą dokładnie 314 ms. Sprawdź [blok 2, próbę 9](faza/seria_01/decyzje_2.csv) oraz [blok 3, próbę 5](faza/seria_01/decyzje_3.csv).

![Dwie decyzje dla zdjęć o jednakowym wieku](faza/seria_01/prog.png)

| Obserwacja | Blok 2, próba 9 | Blok 3, próba 5 |
|---|---:|---:|
| Uzyskana faza pierwszej decyzji | 76 ms | 73 ms |
| Wiek zdjęcia użytego w drugiej decyzji | 314 ms | 314 ms |
| Zmiana kierunku kamery od zdjęcia do decyzji | 5,482 mrad | 5,630 mrad |
| Błąd na wybranym zdjęciu | 3,822 px | 4,002 px |
| Błąd na klatce kontrolnej przed decyzją | 2,294 px | 2,294 px |
| Błąd na klatce kontrolnej po decyzji | 2,324 px | 2,324 px |
| Liczba opublikowanych poleceń | 1 | 3 |
| Czas centrowania | 1,491 s | 4,264 s |

W lewej części wykresu odszukaj pionową linię przy około 1,8 s. W tej chwili obie kamery obserwowały znacznik blisko środka. Po prawej pokazano wyniki detekcji na dwóch starszych zdjęciach. Program porównuje niezaokrągloną liczbę z progiem. Jeśli w dzienniku wyświetlisz tylko jedno miejsce po przecinku, zobaczysz 4,0 px i możesz błędnie uznać, że próg nie został przekroczony. Dlatego w pliku z decyzjami pozostają obie składowe pomiaru z pełną precyzją.

Po dodatkowym poleceniu w bloku 3 błąd znów wzrósł powyżej granicy. Następna korekta sprowadziła znacznik do środka. Różnica czasu centrowania między przykładami to 2,773 s. Także geometryczna kontrola z Gazebo dała różne czasy, odpowiednio 1,484 i 4,427 s. W tych dwóch próbach zmiana dopuszczalnej luki w zapisie nie zmieniła wyniku.

**Czego z tego nie wolno wywnioskować?** Zaobserwowane przekroczenie progu o 0,002 px jest faktem dotyczącym arytmetyki programu. Nie potwierdza, że kamera mierzy z dokładnością 0,002 px. Nie można też przypisać całej różnicy czasu wyłącznie trzem milisekundom różnicy uzyskanej fazy. Obserwujemy dwa oddzielne uruchomienia z nieco inną realizacją czasów. Wybraliśmy je po zebraniu danych jako ilustrację. Do wniosków zbiorczych należy wykorzystać wszystkie próby.

### Jak samemu sprawdzić to porównanie

```bash
python3 - <<'PY'
import csv
import math
for blok, proba in [(2, 9), (3, 5)]:
    with open(f'praca/faza/seria_01/decyzje_{blok}.csv') as plik:
        zapis = [r for r in csv.DictReader(plik) if int(r['proba']) == proba]
    r = zapis[1]
    blad = math.hypot(float(r['du']), float(r['dv']))
    wiek = (int(r['ns']) - int(r['obraz_ns'])) / 1e6
    print(blok, proba, wiek, blad, blad <= 4, r['wynik'])
PY
```

W Pythonie zapis[1] wybiera drugą decyzję, ponieważ numerowanie elementów listy rozpoczyna się od zera. Pierwszy wiersz powinien zakończyć się True i pasmo, a drugi False i korekta.

### Różnica między przesunięciem a zmianą odległości od środka

W pierwszej chwili środek znacznika ma współrzędne względne (−3, 0), w drugiej (+3, 0). Obie odległości od środka wynoszą 3 px. Ich różnica wynosi zero. Znacznik przesunął się jednak o 6 px. Dlatego w analizie dodatkowej najpierw odejmujemy współrzędne, a dopiero później liczymy długość wektora.

W [porównaniu dwóch prostych](faza/seria_01/porownanie.csv) próbujemy opisać przesunięcie środka jedną liczbą. Pierwsza prosta wykorzystuje wiek zdjęcia, druga zmierzony obrót kamery. W każdym podejściu dwa bloki służą do wyznaczenia współczynników, a trzeci do sprawdzenia błędu na danych niewykorzystanych w dopasowaniu. Potem zmieniamy blok testowy. MAE opisuje przeciętną bezwzględną pomyłkę w pikselach, RMSE mocniej uwzględnia duże pomyłki. Mamy po trzy oceny każdego opisu, z częściowo wspólnymi danymi do dopasowania.

Korzystamy z rzeczywistego obrotu zarejestrowanego w zakończonej próbie. Porównanie sprawdza, która wielkość lepiej opisuje obserwowany ruch obrazu w tym zbiorze. Nie jest testem nowego regulatora. Dla ruchomego znacznika kamera mogłaby stać w miejscu, a obraz nadal by się zmieniał. To ważne ograniczenie argumentu geometrycznego.

### Co warto zapamiętać z całej serii

[Wykres zbiorczy](faza/seria_01/fazy.png) pokazuje wszystkie próby. [Tabela warunków](faza/seria_01/warunki.csv) zawiera podsumowanie, a [tabela pojedynczych prób](faza/seria_01/proby.csv) umożliwia kontrolę każdego punktu. Przeczytaj najpierw dwa wiersze z odchyleniem 0,2 rad i wiekiem 200 ms. W obu fazach liczba rozbieżności wynosi 3 na 3. Mediany różnic czasu to 1,797 oraz 1,799 s. Zestaw je z okresem podejmowania decyzji 1,8 s. W ten sposób od konkretnego zdarzenia dochodzisz do mechanizmu wyjaśniającego wynik zbiorczy.

Następnie zobacz [wykres przesunięcia znacznika](faza/seria_01/przesuniecie.png). Przesunięcie obrazu przy zbliżonym wieku klatki może się wyraźnie różnić. Obrót osi odczytany z Gazebo opisuje te dane dokładniej. Powód jest geometryczny i wynika z nieruchomej sceny. Nie należy przedstawiać tego jako odkrycia nowej zależności fizycznej. Wartość eksperymentu polega na sprawdzeniu, jak geometria, czas i reguła progowa razem wpływają na pracę tego konkretnego układu.

**Propozycja przygotowania do obrony.** Najpierw odtwórz rachunek wieku zdjęcia bez skryptu. Potem na pustej kartce narysuj cykle 100 ms i 1,8 s. Na koniec pokaż rysunek z dwoma zdjęciami w wieku 314 ms i wyjaśnij, dlaczego mniejszy błąd końcowy nie musi oznaczać szybszego centrowania. Jeśli potrafisz też wskazać, czego na tej podstawie nie wiemy o rzeczywistym urządzeniu, rozumiesz sedno eksperymentu.

## 22. Dlaczego nieruchoma kamera pokazała błąd 0,707 px

Narysuj cztery kwadraty w jednym rzędzie. Podpisz ich środki liczbami 0, 1, 2 i 3. Środek całego rzędu leży między 1 a 2, czyli w punkcie 1,5. Teraz przyłóż linijkę do lewej krawędzi pierwszego kwadratu. Przy szerokości kwadratu równej jednej jednostce odczytasz 2. Zmieniło się miejsce przyłożenia zera linijki. Rysunek pozostał ten sam.

W kamerze mamy 1280 kolumn i 720 wierszy. Numer środkowej kolumny wypada pomiędzy 639 a 640, a wiersza pomiędzy 359 a 360. W [kontroli na osi](weryfikacja/seria_02/os.csv) płytka i kula pozwoliły odtworzyć wynik 639,5 i 359,5. Gdy odejmiesz od niego 640 i 360, dostajesz dwie składowe po −0,5 px. Długość wektora wynosi 0,7071 px. Przy naszej ogniskowej odpowiada to kątowi około 0,638 mrad.

**Czy po przeliczeniu kamera ustawia się z dokładnością 0,041 px?**

Wartość 0,041 px opisuje medianę różnicy między dwoma sposobami wyznaczania położenia znacznika w ostatniej sekundzie. Do oceny faktycznego ustawienia osi służy kąt z symulatora. W nowych próbach wyniósł on od 0,558 do 0,745 mrad. Można bardzo dokładnie zmierzyć położenie obiektu, który wciąż znajduje się obok osi.

**Dlaczego porównujemy współrzędne, skoro mamy już długość błędu?**

Otwórz [zestawienie prób](weryfikacja/seria_02/proby.csv). W bloku 1 w próbie 4 odczytaj du2, dv2 oraz du_przed i dv_przed. Starsza klatka wskazywała lewy górny obszar względem środka, a na klatce kontrolnej znacznik leżał po prawej stronie i niżej. Odległość w obu przypadkach przekraczała 4 px. Z samej długości można ustalić, czy program wydałby polecenie. Do sprawdzenia jego kierunku potrzebne są znaki składowych.

**Czy po zmianie początku współrzędnych można poprawić wcześniejsze czasy?**

Przeliczenie współrzędnych na zachowanym zdjęciu jest proste. Inna decyzja zmieniłaby jednak ruch kamery, a tym samym obraz dostępny później. Dlatego nie wolno podmieniać czasów na podstawie samego przeliczenia klatek. W [sześciu parach](weryfikacja/seria_02/pary.csv) porównujemy rzeczywiście wykonane próby. Sprawdź kolumnę roznica_gz_s. Znak różnicy czasu można zweryfikować bez pomiaru obrazu, korzystając z zapisanego kierunku osi kamery.

## 23. Dlaczego ponowne przeliczenie zdjęcia dało inny wynik niż nowa próba

Otwórz [wykres pierwszego bloku](wspolrzedne/seria_01/porownanie.png) i [dziennik decyzji](wspolrzedne/seria_01/decyzje_1.csv). Znajdź drugą decyzję w próbach 3 i 4. W obu program wybrał zdjęcie sprzed co najmniej 200 ms.

W próbie 3 oblicz długość wektora z kolumn du i dv. Otrzymasz 3,803 px. Dodaj do każdej składowej po 0,5 px i ponownie oblicz długość. Otrzymasz 4,507 px. Gdyby program B dostał dokładnie tę klatkę, wydałby polecenie. W próbie 4 z kolumn uzyte_du i uzyte_dv otrzymasz jednak 3,007 px. Sprawdź wartości zad_yaw i zad_pitch w pierwszym wierszu obu prób. Już pierwsze wartości zadane były różne. Porównaj też różnice ns i obraz_ns po podzieleniu przez milion. Wiek zdjęć przy drugiej decyzji wynosił 210 i 231 ms.

**Dlaczego wykres przecina granicę pasma kilka razy?**

Podczas obrotu kamera przez chwilę patrzyła prawie dokładnie w stronę środka znacznika, lecz nadal się poruszała. Po chwili błąd znowu przekroczył 3,608 mrad. Gdyby liczyć tylko pierwsze przekroczenie, można byłoby uznać ruch za zakończony jeszcze przed decyzją, która zadecydowała o dalszym przebiegu. Po potwierdzeniu przez 1,8 s zapisuję początek tego odcinka. Nie dodaję 1,8 s do podawanego czasu.

**Skąd 180 ms, jeżeli w tabeli jest 4,300 i 4,122 s?**

Odejmując mediany, uzyskasz 178 ms. W [tabeli par](wspolrzedne/seria_01/pary.csv) odszukaj trzy wiersze B-A_200. Skrócenie wynosi 184, 180 i 178 ms. Mediana tych trzech liczb to 180 ms. W ten sposób porównuję próby pochodzące z tego samego uruchomienia Gazebo. Obie metody odpowiadają na nieco inne pytania.

**Co pokazać na obronie?**

Na prawym wykresie wskaż odcinek od około 1,8 do 3,6 s. Obie krzywe leżą powyżej granicy pasma i prawie nie zmieniają wartości. Program czekał na kolejną decyzję. W tym samym czasie na lewym wykresie trwała już korekta. Następnie porównaj wysokości obu krzywych po ustaleniu. Tak można na jednym rysunku pokazać wpływ wieku zdjęcia na czas oraz wpływ sposobu liczenia współrzędnych na ustawienie osi.
