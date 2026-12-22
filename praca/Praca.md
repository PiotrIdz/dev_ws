# Analiza dokładności wizyjnego układu automatycznego naprowadzania dwuosiowego gimbala w środowisku symulacyjnym

Piotr Idźkowski

## 1. Cel i zakres pracy

Gdy obserwowany obiekt pozostaje nieruchomy, jego położenie w obrazie zmienia się podczas obrotu kamery. Współrzędne środka obiektu wyznaczone na początku tego obrotu mogą być już nieaktualne w chwili przekazania kolejnego polecenia do napędu. Wielkość tej różnicy zależy zarówno od czasu przetwarzania obrazu, jak i od ruchu kamery pomiędzy wykonaniem pomiaru a jego użyciem. W przypadku kamery pozostającej w spoczynku nawet znaczna zwłoka może mieć mały wpływ na wynik centrowania.

Celem pracy jest określenie dokładności pozycjonowania osi optycznej kamery względem nieruchomego znacznika w środowisku symulacyjnym. Interesuje mnie, jak początkowe odchylenie kamery i wiek pomiaru wykorzystywanego przez sterownik wpływają na czas centrowania i końcowy błąd kątowy. Przez wiek pomiaru rozumiem różnicę między czasem podjęcia decyzji przez sterownik a znacznikiem czasu wykorzystanej klatki. Obie wartości odnoszę do zegara symulacji.

W badaniach rozdzielam trzy wielkości. Pierwszą jest położenie znacznika wyznaczone z obrazu. Drugą jest kierunek osi optycznej wynikający z położenia modelu kamery w symulatorze. Trzecią jest położenie przegubów względem wartości zadanych. Pozwala to odróżnić przypadek, w którym zmienia się wynik detekcji przy nieruchomej kamerze, od sytuacji, w której napęd nadal wykonuje poprzednie polecenie.

## 3. Stanowisko symulacyjne

### 3.1. Tor obserwacji

Stanowisko wykorzystuje ROS 2 Jazzy i Gazebo Sim. Kamera jest zamocowana na module optycznym. Obrót platformy wokół osi pionowej zmienia azymut kamery, a przegub modułu optycznego umożliwia zmianę jej elewacji. Oś obrotu modułu jest przesunięta poprzecznie o 0,40 m względem osi obrotu platformy. Wskutek tego przy zmianie azymutu zmienia się również położenie środka kamery w przestrzeni.

Kamera generuje obrazy RGB o wymiarach 1280 × 720 pikseli. Nominalna częstotliwość generowania obrazu wynosi 30 Hz. Detektor rozdziela piksele na podstawie przedziałów wartości składowych RGB. Dla wybranego koloru wyszukuje największy spójny obszar. Odrzuca obszary o powierzchni mniejszej niż 25 pikseli i obszary stykające się z krawędzią obrazu. Wynikiem pomiaru jest środek ciężkości pozostałego obszaru.

### 3.2. Zależności czasowe

W badanej konfiguracji algorytm centrowania odczytuje ostatnią dostępną klatkę co 1,8 s. Sterownik przegubów sprawdza polecenia z częstotliwością 10 Hz. Zadany czas wykonania trajektorii wynosi 1,5 s. Z różnicy tych czasów wynika nominalny odstęp 0,3 s między końcem trajektorii rozpoczętej bez zwłoki a następną korektą. Rzeczywisty odstęp zależy od chwili odebrania polecenia i przebiegu ruchu. Z tego względu w analizie trzeba uwzględnić czas klatki użytej do korekty oraz czas wykonania ruchu.

## 4. Badania pilotażowe

### 4.1. Wrażliwość detekcji na zakłócenia obrazu

Przed rozpoczęciem serii dynamicznej sprawdziłem, w jakim stopniu zakłócenia obrazu zmieniają położenie środka wykrytego znacznika. W tym celu zapisałem jedną klatkę z symulatora, a następnie wielokrotnie przetworzyłem ją przy różnych parametrach zakłóceń. Wykorzystanie tej samej klatki pozwoliło zachować identyczną geometrię sceny i położenie kamery.

![Klatka odniesienia z symulatora](pilotaz/klatka.png)

Rys. 1. Klatka odniesienia z trzema znacznikami. Źródło własne, Gazebo Sim.

Porównałem obraz bez rozmycia z obrazem po zastosowaniu filtru Gaussa o odchyleniu standardowym 3 px. W obu wariantach dodałem do poszczególnych składowych RGB szum gaussowski o średniej równej zeru. Przyjąłem odchylenia standardowe 0, 15, 30, 45 i 60 poziomów skali ośmiobitowej. Wartości po dodaniu szumu zaokrągliłem i ograniczyłem do przedziału od 0 do 255. Podane parametry opisują szum przed ograniczeniem zakresu. Są to poziomy przyjęte do próby obciążeniowej. Nie wyznaczałem ich z pomiaru fizycznej matrycy.

Dla każdego niezerowego poziomu szumu wygenerowałem 20 realizacji. Użyłem ziaren od 0 do 19, wspólnych dla porównywanych wariantów. Dla zerowego poziomu szumu wystarczyło jedno przetworzenie każdego wariantu rozmycia. Łącznie otrzymałem 162 obrazy pochodzące z jednej klatki. Każdy obraz zawierał trzy znaczniki.

Za punkt odniesienia przyjąłem środek wyznaczony przez ten sam detektor na obrazie bez zakłóceń. Dla każdego znacznika obliczyłem pierwiastek ze średniej kwadratów odległości od punktu odniesienia.

$$
D_{RMS}=\sqrt{\frac{1}{N}\sum_{i=1}^{N}[(u_i-u_0)^2+(v_i-v_0)^2]}.
$$

Współrzędne $(u_0,v_0)$ opisują położenie odniesienia, a $(u_i,v_i)$ wynik dla i-tej realizacji zakłócenia. Liczba $N$ oznacza liczbę obrazów z wynikiem detekcji w danym wariancie. Miara opisuje zmianę wskazania względem obrazu wejściowego. Stały błąd detektora obecny również na obrazie odniesienia może pozostać niewidoczny.

### 4.2. Wyniki pilotażu

Detektor zwrócił współrzędne we wszystkich 486 przypadkach. W tabeli zestawiłem skrajne poziomy szumu. Wartości w kolumnach odpowiadają przesunięciom średniokwadratowym w pikselach.

| Rozmycie [px] | Odchylenie szumu | Różowy | Turkusowy | Żółty |
|---:|---:|---:|---:|---:|
| 0 | 0 | 0,000 | 0,000 | 0,000 |
| 0 | 60 | 0,144 | 0,176 | 0,165 |
| 3 | 0 | 0,080 | 0,084 | 0,119 |
| 3 | 60 | 0,221 | 0,292 | 0,306 |

![Przesunięcie środka dla pięciu poziomów szumu](pilotaz/wykres.png)

Rys. 2. Przesunięcie środka znacznika względem detekcji na obrazie odniesienia. Źródło własne.

Największą wartość RMS, równą 0,306 px, uzyskałem dla żółtego znacznika przy rozmyciu 3 px i odchyleniu szumu 60. Dla porównania w algorytmie centrowania przyjęto promień tolerancji 4 px. Stosunek tych wartości wynosi około 0,077. Samo porównanie RMS z progiem nie rozstrzyga, czy pojedyncze pomiary zmienią decyzję sterownika, zwłaszcza gdy znacznik znajduje się blisko granicy tolerancji.

Wszystkie realizacje pochodzą z jednego ujęcia. Znaczniki różnią się kolorem, średnicą i położeniem, dlatego różnic między nimi nie można przypisać wyłącznie odległości. W dalszej części pracy do oceny dynamiki wykorzystuję jeden znacznik. Wyniki pilotażu uzasadniają osobne sprawdzenie wpływu czasu pomiaru, który w tej próbie był stały.

## 5. Dynamika pozycjonowania osi gimbala

### 5.1. Metoda pomiaru

W pierwszej serii dynamicznej zadawałem położenie bezpośrednio na wejściu sterownika gimbala. Wyłączyłem centrowanie oparte na obrazie. W ten sposób uzyskałem przebieg odniesienia do późniejszej oceny działania pętli wizyjnej. Badanie obejmuje generator trajektorii i model przegubów z pozycyjnym interfejsem sterowania.

Osobno wymuszałem obrót platformy w azymucie i zmianę elewacji kamery. Dla każdej osi przyjąłem dwie pozycje docelowe, 0,1 i 0,2 rad. Przed kolejnym wymuszeniem sprowadzałem przegub do położenia zerowego. Polecenia wysyłałem w odstępach około 2,5 s czasu symulacji. Sekwencję czterech ruchów i czterech powrotów wykonałem trzykrotnie w jednym uruchomieniu Gazebo. Do obliczeń wykorzystałem 12 ruchów od zera. Powroty zachowałem w zapisie do kontroli warunków początkowych.

Z komunikatu stanu kontrolera trajektorii pobierałem czas, chwilową referencję, zmierzoną pozycję i prędkość. Za początek odpowiedzi przyjąłem pierwszą próbkę, w której referencja zmieniła się o więcej niż 0,000001 rad względem jej wartości sprzed ruchu. Tak zdefiniowany czas pomija oczekiwanie na przyjęcie polecenia. Pozycja docelowa zmienia się skokowo, natomiast kontroler rozkłada ruch na 1,5 s.

Czas narastania obliczyłem jako różnicę między chwilami pierwszego osiągnięcia 90% i 10% amplitudy. Czas regulacji mierzyłem do chwili, od której położenie pozostawało w paśmie ±2% amplitudy do końca obserwacji przez co najmniej 0,25 s. Przeregulowanie wyznaczyłem jako dodatnie przekroczenie wartości końcowej odniesione do amplitudy ruchu. Błąd nadążania obliczyłem jako RMS różnicy między referencją a położeniem w pierwszych 1,5 s. Dodatkowo w przedziale od 1,8 do 2,0 s obliczyłem średnią wartość bezwzględną odchylenia od pozycji docelowej.

### 5.2. Wyniki serii pomiarowej

Zarejestrowałem 12 444 komunikaty stanu. Mediana odstępu między próbkami wyniosła 5 ms, a największy odstęp 16 ms. W 52 przypadkach kolejny komunikat miał taki sam znacznik czasu jak poprzedni. W obliczeniach podstawowych uwzględniłem wszystkie próbki. W obliczeniu kontrolnym zachowałem jedynie ostatnią próbkę dla każdej wartości czasu. Czasy narastania i regulacji pozostały takie same we wszystkich próbach, a największa zmiana RMS wyniosła 0,0023 mrad po zaokrągleniu w górę.

| Oś | Ruch [rad] | Średni czas narastania [s] | Średni czas regulacji [s] | Średni RMS nadążania [mrad] |
|---|---:|---:|---:|---:|
| Azymut | 0,1 | 1,202 | 1,515 | 2,931 |
| Azymut | 0,2 | 1,200 | 1,517 | 5,862 |
| Elewacja kamery | 0,1 | 1,199 | 1,515 | 2,931 |
| Elewacja kamery | 0,2 | 1,200 | 1,515 | 5,863 |

![Przebiegi referencji i zmierzonej pozycji obu osi](dynamika/pomiar_02/odpowiedz.png)

Rys. 3. Pierwsze powtórzenie każdego warunku. Zielone pasmo wyznacza granice tolerancji. Źródło własne.

We wszystkich 12 próbach czas regulacji mieścił się między 1,513 a 1,520 s. Nie zaobserwowałem przekroczenia pozycji końcowej. Różnice średnich czasów regulacji obu osi były mniejsze od mediany odstępu między próbkami. Na tej podstawie nie rozstrzygam, która oś reaguje szybciej.

Dwukrotny wzrost amplitudy przy zachowaniu tego samego czasu ruchu wiązał się z około dwukrotnym wzrostem błędu nadążania. Po podzieleniu RMS przez amplitudę otrzymałem około 2,93% w każdym z czterech wariantów. Dla liniowej referencji przejście od 10% do 90% zajmuje 0,8 × 1,5 s, czyli 1,2 s. Zmierzone czasy narastania są bliskie tej wartości. Wynik zależy więc w dużej mierze od zadanego przebiegu trajektorii i interfejsu pozycyjnego. Nie pozwala wyznaczyć dynamiki fizycznego silnika.

W badanej konfiguracji odstęp między kolejnymi decyzjami algorytmu wizyjnego wynosi 1,8 s. Od tego odstępu do najdłuższego zmierzonego czasu regulacji pozostaje 0,28 s. Część tego czasu zajmuje przekazanie komendy i rozpoczęcie ruchu. W badaniu zamkniętej pętli trzeba sprawdzić, czy klatka wykorzystana do kolejnej decyzji pochodzi jeszcze z fazy ruchu.

### Wpływ czasu trajektorii na błąd nadążania

W pierwszej serii wraz z amplitudą zmieniała się prędkość zadana. Aby sprawdzić, czy podobny błąd wystąpi przy różnych amplitudach i tej samej prędkości, skróciłem czas trajektorii z 1,5 do 0,75 s. Zachowałem kolejność ruchów, kąty oraz liczbę powtórzeń. Dla każdej osi i amplitudy wykonałem po trzy ruchy z pozycji zerowej. Tabela zawiera średnie z tych powtórzeń. RMS obliczyłem w przedziale od początku zmiany referencji przez zadany czas trajektorii.

| Oś | Kąt [rad] | Czas zadany [s] | Prędkość zadana [rad/s] | Narastanie 10–90% [s] | Wejście w pasmo ±2% do końca obserwacji [s] | RMS [mrad] |
|---|---:|---:|---:|---:|---:|---:|
| Azymut | 0,1 | 0,75 | 0,133 | 0,600 | 0,800 | 5,721 |
| Azymut | 0,2 | 0,75 | 0,267 | 0,600 | 0,800 | 11,450 |
| Elewacja kamery | 0,1 | 0,75 | 0,133 | 0,604 | 0,801 | 5,717 |
| Elewacja kamery | 0,2 | 0,75 | 0,267 | 0,604 | 0,800 | 11,439 |

![Błąd nadążania przy jednakowej prędkości zadanej](dynamika/porownanie.png)

Rys. 4. Różnica między referencją a położeniem odczytanym w Gazebo dla prędkości zadanej 0,133 rad/s. Każdy kolor obejmuje trzy powtórzenia. Źródło własne.

Po skróceniu czasu trajektorii o połowę czas narastania zmalał z około 1,2 do 0,6 s. W obu seriach odpowiada to czasowi przejścia liniowej referencji między progami pomiarowymi. Przy stałej amplitudzie RMS wzrósł około 1,95 raza. Natomiast dla jednakowej prędkości zadanej na obu osiach błąd w środkowej części ruchu wynosił około 6 mrad mimo dwukrotnej różnicy amplitud. RMS całego ruchu wynosił odpowiednio około 5,72 i 5,86 mrad. W krótszej próbie początkowe narastanie błędu zajmowało większą część okna obliczeń.

Między 40% a 80% amplitudy obliczyłem iloraz mediany błędu i nachylenia referencji. Dla wszystkich wariantów średnie z trzech powtórzeń mieściły się w granicach 44,85–45,33 ms. Taką samą różnicę położeń dałoby przesunięcie liniowej referencji w czasie o około 45 ms. Na podstawie samego odcinka liniowego nie można rozróżnić czystego opóźnienia i bezwładności układu. Po zatrzymaniu referencji błąd zanikał stopniowo.

W seriach wystąpiły odpowiednio 52 i 50 powtórzeń znacznika czasu. Po pozostawieniu tylko pierwszej lub tylko ostatniej próbki dla każdego znacznika największa zmiana RMS względem pełnego zapisu wyniosła 0,011 mrad. Ten sposób traktowania powtórzeń nie zmienia wniosku o wzroście błędu przy szybszym ruchu.

Każdy czas trajektorii sprawdziłem w osobnym uruchomieniu symulatora, w stałej kolejności prób. Powtórzenia opisują powtarzalność w obrębie sesji. Wspólna prędkość wystąpiła tylko dla jednej pary wariantów. Wyniki dotyczą dodatnich ruchów modelu z interfejsem pozycyjnym. Nie wystarczają do oceny rzeczywistych napędów ani do ustalenia, który czas ruchu daje mniejszy błąd na obrazie kamery.

### Wrażliwość odpowiedzi położeniowej na obciążenie modułu optycznego

Sprawdziłem, czy zmiana właściwości bezwładnościowych modułu optycznego wpływa na przebieg kąta odczytanego z symulatora. Wykorzystałem serię 04 jako punkt odniesienia (A1). Następnie podwoiłem masę korpusu oraz wszystkie trzy główne momenty bezwładności względem jego środka masy (B, seria 05). Na końcu przywróciłem parametry początkowe i ponownie uruchomiłem symulację (A2, seria 06). Czas zadany wynosił 0,75 s. Każda seria obejmowała po trzy ruchy z położenia zerowego dla każdej kombinacji osi i kąta.

Kamera i dalmierz miały łącznie 0,5 kg. Po scaleniu elementów połączonych na stałe odczytałem z Gazebo masę zespołu 20,5 kg w serii B i 10,5 kg w serii A2. Dla A1 zachował się opis modelu, bez osobnego odczytu masy z symulatora. Po przeliczeniu momentu bezwładności całego zespołu ze środka masy na oś elewacji za pomocą twierdzenia Steinera otrzymałem odpowiednio 0,17368 i 0,09238 kg·m². Oznacza to wzrost o około 88%. Środek masy samego korpusu leży na osi elewacji, więc zwiększenie jego masy nie wprowadza dodatkowego momentu grawitacyjnego wokół tej osi.

| Oś i kąt | RMS A1 [mrad] | RMS B [mrad] | RMS A2 [mrad] | B względem średniej A1 i A2 [mrad] |
|---|---:|---:|---:|---:|
| Azymut 0,1 rad | 5,721 | 5,726 | 5,727 | +0,002 |
| Azymut 0,2 rad | 11,450 | 11,458 | 11,457 | +0,004 |
| Elewacja 0,1 rad | 5,717 | 5,717 | 5,719 | −0,001 |
| Elewacja 0,2 rad | 11,439 | 11,435 | 11,455 | −0,012 |

![Rozrzut błędu nadążania dla dwóch mas korpusu](dynamika/obciazenie.png)

Rys. 5. Punkty przedstawiają kolejne powtórzenia, poziome kreski oznaczają średnie. Zakresy pionowe zawężono, aby uwidocznić rozrzut. Źródło własne. Wykres wykonano w Pythonie za pomocą biblioteki Matplotlib na podstawie danych z ROS 2.

We wszystkich czterech warunkach bezwzględna różnica RMS między serią B a średnią z A1 i A2 była mniejsza od różnicy między A1 i A2. Dla czasu narastania i czasu wejścia w pasmo ±2% analogiczne różnice nie przekroczyły 2,2 ms przy medianie odstępu próbkowania 5 ms. Jest to porównanie opisowe. Sam okres próbkowania nie wyznacza granicy wykrywalności różnicy średnich.

Sprawdziłem również pierwsze 100 ms po zakończeniu rampy. Dla elewacji o 0,2 rad średni błąd bezwzględny w B był mniejszy o 0,238 mrad od średniej z A1 i A2, gdy za koniec rampy przyjąłem pierwszą próbkę osiągającą poziom docelowy z tolerancją 0,000001 rad. Po wyznaczeniu tej chwili z prostej dopasowanej do środkowej części referencji (20–80% amplitudy) różnica zmalała do 0,005 mrad. Wynik w krótkim oknie zależy więc od synchronizacji. Nie ma podstaw, aby przypisać tę poprawę dociążeniu.

W badanym zakresie nie wykazałem wyraźnego wpływu łącznej zmiany masy i bezwładności na dokładność odwzorowania trajektorii. Użyłem interfejsu pozycyjnego i nie mierzyłem momentu napędowego. Podobne kąty mogą wymagać różnych momentów. Jedna sesja z większym obciążeniem nie pozwala potwierdzić równoważności wariantów ani oddzielić wpływu masy od wpływu bezwładności.

## 6. Pilotaż wpływu wieku obrazu na centrowanie znacznika

### 6.1. Pytanie badawcze i metoda

Czy przy tym samym czasie trajektorii i okresie korekty wybór starszego obrazu zmienia czas potrzebny do wycentrowania nieruchomego znacznika? Szczególnie istotna jest pierwsza decyzja po rozpoczęciu ruchu. Wtedy bieżące ustawienie kamery może już różnić się od ustawienia, przy którym powstał analizowany obraz. Zagadnienie zmiennych opóźnień w sterowaniu wizyjnym omawiają [Bengtsson, Haage i Johansson (2002)](https://doi.org/10.1016/S1474-6670(17)33946-0). W tym doświadczeniu badam nieruchomy znacznik i prosty wybór klatki z bufora.

Wiek obrazu wyznaczyłem jako różnicę między wskazaniem zegara symulacji na początku decyzji i znacznikiem czasu z nagłówka komunikatu Image. Przyjąłem interpretację nagłówka zgodną z [definicją komunikatu w ROS 2 Jazzy](https://github.com/ros2/common_interfaces/blob/jazzy/sensor_msgs/msg/Image.msg). Czas ten nie obejmuje obliczeń wykonywanych po wyborze klatki. Osobno rejestrowałem czas pomiaru położenia przegubów.

Porównałem najnowszą dostępną klatkę z najnowszą dostępną klatką w wieku co najmniej 200 lub 300 ms. Poziomy dobrałem wstępnie na podstawie przebiegów z serii 02. Nie są to opóźnienia zmierzone na fizycznym stanowisku. Kamera obserwowała ten sam turkusowy znacznik. Dwa nominalne początkowe odchylenia w przestrzeni przegubów, 0,1 i 0,2 rad, rozłożyłem równomiernie na obie osie. Podstawę ustawiłem na wysokości 0 m, tak jak w teście projekcji. W trzech uruchomieniach symulatora wykonałem po sześć prób w cyklicznie zmienionej kolejności. Każda trwała 12 s czasu symulacji i obejmowała siedem decyzji co 1,8 s. Czas trajektorii pozostawiłem równy 1,5 s.

Za czas centrowania przyjąłem początek pierwszego odcinka trwającego co najmniej 1,8 s, w którym na kolejnych odebranych obrazach odległość środka znacznika od punktu głównego nie przekraczała 4 px. Brak detekcji lub odstęp między klatkami powyżej dwóch nominalnych okresów obrazu przerywał potwierdzanie. Położenie na wszystkich odebranych klatkach oceniałem tym samym detektorem co w sterowniku, niezależnie od wyboru klatki w buforze. Końcowy błąd kątowy obliczyłem z geometrii oraz położeń przegubów w ostatniej sekundzie. Nie dysponowałem osobnym odczytem pozy kamery z silnika symulacji.

### 6.2. Wyniki pilotażu

W 18 próbach zarejestrowałem 126 decyzji i 6434 klatki w oknach obserwacji. Na każdej odebranej klatce detektor znalazł znacznik. Wiek najnowszego dostępnego obrazu wynosił od 17 do 49 ms. Dla minimalnego wieku 200 ms uzyskałem od 201 do 232 ms, a dla 300 ms od 300 do 329 ms. Zakresy nie pokrywały się. Przed pierwszym ruchem przy każdym odchyleniu początkowym wynik detekcji był zbliżony we wszystkich wariantach wieku, odpowiednio około 114 i 230 px.

| Odchylenie [rad] | Wybór obrazu | Mediana czasu [s] | Zakres czasu [s] | Mediana liczby poleceń | Mediana końcowego błędu [px] |
|---|---|---:|---:|---:|---:|
| 0,1 | najnowszy | 1,511 | 1,505–1,532 | 1 | 2,33 |
| 0,1 | ≥ 200 ms | 1,544 | 1,505–1,578 | 1 | 2,33 |
| 0,1 | ≥ 300 ms | 4,911 | 4,744–6,744 | 3 | 0,56 |
| 0,2 | najnowszy | 2,368 | 2,333–2,398 | 2 | 0,06 |
| 0,2 | ≥ 200 ms | 4,143 | 4,120–4,166 | 2 | 0,15 |
| 0,2 | ≥ 300 ms | 4,976 | 4,963–5,071 | 3 | 0,73 |

![Błąd na kolejnych obrazach dla sześciu warunków doświadczenia](opoznienia/seria_01/przebiegi.png)

Rys. 6. Błąd centrowania na bieżących klatkach. Każda linia przedstawia jedną próbę. Zielone pole oznacza pasmo tolerancji. Skala pionowa jest liniowa do 4 px i logarytmiczna powyżej tej wartości. Źródło własne, Python i Matplotlib.

Przy odchyleniu 0,2 rad i minimalnym wieku 200 ms we wszystkich trzech blokach podczas drugiej decyzji sterownik uznał położenie za wystarczająco dokładne. Na dwóch obrazach sąsiadujących w czasie z tą decyzją błąd przekraczał jednak 4 px. W pierwszym bloku wybrany obraz miał 231 ms, a stan przegubów 5 ms. Błąd na wybranym obrazie wynosił 3,24 px. Klatki kontrolne wskazały 5,67 i 5,70 px. Kolejne polecenie wysłano dopiero po upływie następnego okresu decyzji. Liczba poleceń pozostała taka sama jak dla najnowszego obrazu. Różnica median czasu wyniosła 1,775 s.

Przy odchyleniu 0,1 rad i minimalnym wieku 300 ms we wszystkich blokach wystąpiła odwrotna sytuacja. Sterownik zlecił ruch, chociaż obie klatki kontrolne wskazywały błąd poniżej 4 px. Kamera ponownie wyszła poza pasmo przed potwierdzeniem centrowania. W tym wariancie końcowy błąd był mniejszy niż przy najnowszym obrazie, jednak osiągnięcie wyniku trwało dłużej. Przy odchyleniu 0,2 rad i wieku co najmniej 300 ms sama zgodność decyzji o przekroczeniu progu nie gwarantowała prawidłowej wielkości korekty. W bloku 1 wybrana klatka wskazywała 17,97 px wobec około 5,6 px na klatkach kontrolnych.

### 6.3. Ograniczenia i decyzja o dalszych badaniach

W każdej próbie potwierdziłem centrowanie przed końcem obserwacji. Po potwierdzeniu nie odnotowałem kolejnego wyjścia poza pasmo. W jednej próbie przy odchyleniu 0,1 rad i wieku co najmniej 300 ms przerwa w rejestracji wpłynęła na wyznaczony czas. Po zwiększeniu dopuszczalnej luki do 100 ms wynik zmienił się z 6,744 na 4,533 s, a mediana tego wariantu z 4,911 na 4,744 s. W pozostałych 17 próbach czasy się nie zmieniły. Wartość podstawową zachowałem zgodnie z przyjętym wcześniej kryterium.

W ostatniej sekundzie różnica między położeniem środka znacznika z rzutu geometrycznego i z detekcji wynosiła około 0,65–0,81 px. Z tego względu różnic rzędu setnych części piksela nie interpretuję jako potwierdzenia dokładności bezwzględnej. Wyniki dotyczą jednego znacznika, jednego kierunku początkowego odchylenia i trzech powtórzeń każdego warunku. Zmierzone czasy obejmują działanie konkretnego sterownika z okresem decyzji 1,8 s. Nie wyznaczają uniwersalnej granicy stabilności.

W badaniu głównym warto sprawdzić, czy zależność utrzyma się po zmianie fazy początku próby względem zegarów kamery i sterownika. Do weryfikacji pozostaje również pomiar orientacji bezpośrednio w symulatorze. Pilotaż wskazuje, że końcowy błąd sam w sobie nie opisuje kosztu dodatkowego ruchu ani oczekiwania na kolejną decyzję.

[Dane, procedura i skrypty analizy](opoznienia/README.md) · [Literatura](Literatura.md)

## 7. Wpływ fazy rozpoczęcia próby na wynik centrowania

### 7.1. Plan doświadczenia

W pilotażu moment pierwszej decyzji wynikał z chwili zakończenia przygotowania stanowiska. W serii głównej sprawdziłem, czy obserwowane zjawiska powtórzą się po zmianie położenia tej decyzji w cyklu sterownika przegubów. Przez fazę rozumiem tutaj czas od poprzedniego wywołania funkcji sprawdzającej żądanie ruchu. Przy nominalnym okresie 100 ms wybrałem fazy 15 i 75 ms. Do następnego wywołania pozostaje wtedy odpowiednio około 85 i 25 ms. Różnica 60 ms może zmienić etap ruchu zarejestrowany na zdjęciu wykorzystanym w kolejnej decyzji. Nie sterowałem niezależnie zegarem kamery.

Połączyłem oba ustawienia fazy z dwoma początkowymi odchyleniami oraz trzema wariantami wyboru obrazu. Każde uruchomienie Gazebo stanowiło jeden blok zawierający wszystkie 12 kombinacji w wylosowanej kolejności. Zastosowałem zasadę [blokowania i losowania kolejności doświadczeń](https://www.itl.nist.gov/div898/handbook/pri/section3/pri332.htm). Wewnątrz każdego bloku porównałem czasy dla starszych obrazów z czasem dla najnowszego obrazu przy tym samym odchyleniu i tej samej fazie. W dalszej części podaję medianę trzech takich różnic. Wcześniejszy pilotaż służył do wyboru warunków i nie wchodzi do tego zestawienia.

### 7.2. Weryfikacja osi obserwacji

Dodałem do symulatora wtyczkę, która co 5 ms po kroku symulacji odczytuje położenie i orientację encji sensora za pomocą [worldPose](https://gazebosim.org/api/sim/8/namespacegz_1_1sim.html). Rejestruję pozycję środka kamery oraz kierunek jej lokalnej osi X wyrażone w świecie. Wektor ten odpowiada osi Z w [konwencji ramki optycznej ROS](https://github.com/ros-infrastructure/rep/blob/master/rep-0103.rst). W ten sposób mogę sprawdzić kierunek obserwacji bez korzystania z wyniku detekcji. Oba odczyty nadal dotyczą jednego modelu symulacyjnego.

Niech $a$ oznacza jednostkowy kierunek patrzenia kamery, $C$ jej środek, a $P$ środek znacznika. Błąd kątowy w chwili pomiaru obliczam jako

$$
\alpha=\operatorname{atan2}(\lVert a\times(P-C)\rVert, a\cdot(P-C)).
$$

Oddzielnie porównuję kierunek z Gazebo z kierunkiem wyznaczonym z odczytów przegubów. Kąty przegubów interpoluję liniowo do chwil pomiaru sensora. Przy powtórzeniu znacznika czasu pozostawiam pierwszy odczyt. W przypadku ruchu przesunięcie podstawy czasu może wpływać na to porównanie. Dlatego osobno oceniam początkowe 1,8 s próby i ostatnią sekundę.

W pierwszych 1,8 s maksymalna różnica między osiami w całej serii wyniosła 0,545 mrad, a w ostatniej sekundzie żadnej próby nie przekroczyła 0,003 mrad. Zgodność po ustaleniu wspiera poprawność modelu geometrycznego. Porównanie nie potwierdza dokładności fizycznego urządzenia ani idealnej synchronizacji obrazu ze stanem sensora.

### 7.3. Wyniki serii głównej

Zarejestrowałem 36 prób, 252 decyzje oraz 12 941 klatek w oknach obserwacji. Wszystkie próby spełniły kryterium centrowania w ciągu 12 s. W żadnej nie wystąpiło ponowne wyjście poza pasmo po potwierdzeniu. We wszystkich odebranych klatkach detektor odnalazł znacznik. W 300 ms przed pierwszą decyzją rozstęp długości błędu na 8 lub 9 obrazach w każdej próbie wynosił zero. Zmierzone fazy mieściły się w przedziałach 15–21 i 73–80 ms. Wiek obrazu w kolejnych wariantach wynosił odpowiednio 18–74, 201–265 i 300–332 ms.

| Odchylenie [rad] | Faza [ms] | Najnowszy [s] | ≥ 200 ms [s] | ≥ 300 ms [s] | Zmiana dla 200 ms [s] | Zmiana dla 300 ms [s] |
|---|---:|---:|---:|---:|---:|---:|
| 0,1 | 15 | 1,584 | 1,571 | 4,733 | +0,002 | +3,148 |
| 0,1 | 75 | 1,511 | 1,495 | 4,264 | −0,024 | +1,349 |
| 0,2 | 15 | 2,396 | 4,194 | 5,103 | +1,797 | +2,707 |
| 0,2 | 75 | 2,335 | 4,133 | 4,808 | +1,799 | +2,474 |

Czasy w trzech środkowych kolumnach są medianami z trzech prób. Dwie ostatnie kolumny przedstawiają mediany różnic obliczonych wewnątrz bloków. Z tego powodu wartości te mogą się różnić od wyniku odejmowania median w tym samym wierszu.

![Czas centrowania i obrót kamery od chwili rejestracji zdjęcia do drugiej decyzji](faza/seria_01/fazy.png)

Rys. 7. Pełne punkty przedstawiają kolejne bloki od lewej do prawej, a poziome linie ich mediany. Puste punkty wskazują zmianę wyniku po dopuszczeniu luk do 100 ms. Źródło własne.

Dla odchylenia 0,2 rad i wieku co najmniej 200 ms we wszystkich sześciu próbach wybrana klatka wskazywała błąd do 4 px, podczas gdy obrazy sąsiadujące z drugą decyzją wskazywały przekroczenie progu. Dopiero przy kolejnej decyzji wysłano polecenie korekty. Czas względem najnowszej klatki wydłużył się o 1,783–1,800 s przy fazie 15 ms oraz o 1,795–1,800 s przy fazie 75 ms. Wynik odpowiada w przybliżeniu jednemu okresowi decyzji. Przy odchyleniu 0,1 rad i tym samym wariancie wieku żadna z sześciu prób nie wykazała takiej rozbieżności.

Dla odchylenia 0,1 rad i wieku co najmniej 300 ms dodatkowa korekta przy aktualnym obrazie w paśmie wystąpiła w trzech próbach przy fazie 15 ms i w dwóch przy fazie 75 ms. Szczególnie duży rozrzut wystąpił w drugiej grupie, od 1,491 do 4,411 s. W dwóch z tych prób wiek klatki przy drugiej decyzji wynosił dokładnie 314 ms.

![Przykład dwóch różnych decyzji dla klatek w jednakowym wieku](faza/seria_01/prog.png)

Rys. 8. Przykład wybrany po analizie wyników. Po lewej przebiegi wokół drugiej decyzji. Po prawej wartości użyte do porównania z progiem. Źródło własne.

W próbie 9 bloku 2 detektor wskazał 3,822 px. W próbie 5 bloku 3 wynik wyniósł 4,002 px. Na sąsiednich klatkach kontrolnych w obu przypadkach odczytano około 2,29 i 2,32 px. W pierwszej próbie wystarczyło jedno polecenie, w drugiej wysłano trzy. Czasy centrowania wyniosły 1,491 oraz 4,264 s. Wskazanie powyżej granicy o 0,002 px zmieniło wynik porównania w programie. Ta liczba nie określa dokładności pomiaru optycznego. Nie można też przypisać różnicy czasu wyłącznie fazie, ponieważ oba przypadki pochodzą z różnych uruchomień tego samego wariantu.

### 7.4. Wrażliwość wyniku i ograniczenia

Dopuszczenie przerw do 100 ms zmieniło czas w trzech z 36 prób. W bloku 1 w próbie 12 wynik zmalał z 3,062 do 1,511 s. Dla tej samej próby z ciągłego zapisu kierunku sensora otrzymałem 1,486 s przy granicy kątowej odpowiadającej 4 px. Wynik podstawowy uwzględnia brak ciągłości obserwacji. Z tego powodu nie interpretuję go jako czasu samego ruchu. Pozostałe zmiany wyniosły 0,330 i 0,891 s. Żadna nie dotyczyła porównania 0,2 rad i 200 ms z najnowszym obrazem. Dla 0,1 rad przy fazie 75 ms pojedyncza luka w wariancie odniesienia wpłynęła na różnice sparowane. Nie ma podstaw do wnioskowania o przyspieszeniu centrowania na podstawie ujemnej wartości −0,024 s.

W analizie dodatkowej opracowanej po obejrzeniu części danych porównałem dwa opisy przesunięcia środka znacznika od wykonania zdjęcia do drugiej decyzji. Współrzędne w chwili decyzji interpolowałem z sąsiednich obrazów odległych od siebie najwyżej o 33 ms. Do pierwszej prostej z wyrazem wolnym jako zmienną objaśniającą wprowadziłem wiek zdjęcia, a do drugiej obrót osi kamery odczytany z Gazebo. Każdorazowo dopasowywałem prostą na dwóch blokach i sprawdzałem ją na trzecim. Średni błąd bezwzględny na trzech kolejnych blokach testowych wynosił odpowiednio 3,10–3,46 px i 0,041–0,046 px.

![Zależność przesunięcia środka od wieku zdjęcia i obrotu kamery](faza/seria_01/przesuniecie.png)

Rys. 9. Po jednym punkcie z drugiej decyzji każdej próby. Niektóre punkty nakładają się. Źródło własne.

Dla nieruchomego znacznika ruch obrazu jest bezpośrednio związany z ruchem kamery. Wynik stanowi kontrolę spójności geometrycznej. Nie oznacza, że w chwili wykonywania zdjęcia można było przewidzieć późniejszy obrót ani że taki model przewiduje czas centrowania. Wniosek o odroczeniu korekty przy 0,2 rad i 200 ms powtórzył się dla obu badanych faz. Zachowanie przy 0,1 rad i 300 ms zależało od wyniku porównania z progiem. Trzy bloki, jeden kierunek odchylenia, jedna scena i ustalony okres 1,8 s ograniczają możliwość uogólnienia tych obserwacji.

[Protokół](faza/Protokol.md) · [Dane, definicje miar i odtworzenie](faza/README.md)
