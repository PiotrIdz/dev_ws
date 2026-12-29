# Wpływ wieku obrazu na czas i dokładność centrowania nieruchomego znacznika przez dwuosiowy gimbal w środowisku Gazebo

Piotr Idźkowski

## Streszczenie

**Wpływ wieku obrazu na czas i dokładność centrowania nieruchomego znacznika przez dwuosiowy gimbal w środowisku Gazebo**

Kiedy kamera obraca się w kierunku nieruchomego znacznika, może na chwilę zarejestrować go w środku kadru, a następnie zatrzymać się w innym położeniu. Sprawdziłem, w jakich warunkach wybór zdjęcia z takiego przejścia zmienia decyzję o kolejnym ruchu, czas centrowania i końcowy błąd kątowy.

W symulatorze Gazebo przygotowałem model dwuosiowego gimbala. W pierwszych czterech seriach program w ROS 2 co 1,8 s porównywał odchylenie znacznika z progiem 4 px. Wybierał najnowszy dostępny obraz albo najnowszy spośród zdjęć wykonanych co najmniej 200 lub 300 ms wcześniej. Wiek obrazu liczyłem od rejestracji zdjęcia do początku decyzji. Położenie kamery oceniałem również na podstawie kierunku osi odczytanego z symulatora.

W serii głównej wykonałem 36 prób. Przy odchyleniu początkowym 0,1 rad wystarczało jedno polecenie zarówno dla najnowszej klatki, jak i dla minimalnego wieku 200 ms. Przy 0,2 rad w sześciu parach różnice czasu pierwszego wejścia osi w pasmo tolerancji nie przekroczyły 5 ms. Przy starszej klatce program odkładał drugie polecenie o jeden cykl. Oś wracała do pasma i pozostawała w nim do końca obserwacji o 1,790 do 1,800 s później.

W serii weryfikacyjnej czas centrowania ponownie wzrósł we wszystkich sześciu parach. W dwóch przypadkach program odłożył polecenie, a w czterech wydał dodatkowe. Kierunek zmiany końcowego błędu kątowego zależał od próby.

W osobnym porównaniu ujednoliciłem sposób liczenia współrzędnych środka znacznika i punktu głównego kamery. Błąd końcowy zmalał we wszystkich sześciu parach. Przy starszej klatce obie wersje programu nadal odkładały drugie polecenie. Porównanie objęło jeden kierunek startu i jedną fazę cyklu obsługi poleceń. W dodatkowych 18 próbach porównałem okresy decyzji 1,7, 1,8 i 1,9 s. Mediany wydłużenia czasu centrowania z pomiaru osi po wyborze starszej klatki wyniosły odpowiednio 2,340, 1,800 i 0,125 s.

**Słowa kluczowe**  sterowanie wizyjne, wiek obrazu, gimbal dwuosiowy, błąd kątowy, Gazebo

## Abstract

**Effect of Image Age on the Time and Accuracy of Centring a Stationary Marker with a Two-Axis Gimbal in Gazebo**

As a camera turns towards a stationary marker, the marker may briefly appear at the centre of the frame before the camera comes to rest elsewhere. I investigated when selecting a frame from this part of the motion affects the next decision, the time required to centre the marker and the final angular error.

I modelled a two-axis gimbal in Gazebo. In the first four series, a ROS 2 program compared the marker offset with a threshold of 4 pixels every 1.8 s. It selected either the latest available frame or the most recent frame acquired at least 200 or 300 ms earlier. Frame age was the time from acquisition to the start of the decision cycle. I also recorded the direction of the optical axis directly in the simulator.

The main series comprised 36 trials. At an initial offset of 0.1 rad, one command sufficed with both the latest frame and a minimum frame age of 200 ms. At 0.2 rad, the times at which the optical axis first entered the tolerance band differed by at most 5 ms across six pairs. With the older frame, the program deferred the second command by one cycle. The axis re-entered the band and remained there until the end of observation 1.790 to 1.800 s later than with the latest frame.

In the verification series, centring again took longer with the older frame in all six pairs. The program deferred a command in two cases and issued an additional command in four. The final angular error increased in some trials and decreased in others.

In a separate comparison, I used a common coordinate convention for the marker centroid and the camera principal point. The final error decreased in all six pairs. Both versions still deferred the second command with the older frame. This comparison covered one starting direction and one phase of the command polling cycle. In 18 further trials with decision intervals of 1.7, 1.8 and 1.9 s, the median increases in centring time with the older frame, measured from the optical axis within each pair, were 2.340, 1.800 and 0.125 s, respectively.

**Keywords**  visual servoing, image age, two-axis gimbal, angular error, Gazebo

## 1. Cel i zakres pracy

Na jednym ze zdjęć środek znacznika znajdował się zaledwie 1,70 px od punktu zadanego. Na zdjęciu wykonanym 198 ms później odległość wynosiła już 5,60 px. Przez cały ten czas znacznik stał w miejscu. Obracała się kamera.

Oba zdjęcia pochodzą z pierwszej próby serii głównej. Program miał zdecydować, czy zlecić następny ruch. Przyjąłem, że odchylenie do 4 px jest dopuszczalne. Z pierwszego zdjęcia wynikało więc, że można pozostawić kamerę w dotychczasowym położeniu. Drugie wskazywało na potrzebę korekty. W chwili decyzji pierwsze zdjęcie miało 214 ms. Program wybrał je zgodnie z regułą zapisaną na potrzeby tej próby.

### 1.1. Pytanie badawcze

W jakich warunkach wybór starszego obrazu nieruchomego znacznika zmienia decyzję o kolejnym ruchu kamery i jak wpływa na czas oraz dokładność jej ustawienia?

Przez wiek obrazu rozumiem czas od rejestracji klatki do rozpoczęcia decyzji. Centrowanie polega na takim obrocie kamery, aby środek znacznika znalazł się dostatecznie blisko środka kadru i pozostał tam po zakończeniu ruchu. Dokładność końcową określam za pomocą kąta między osią optyczną a kierunkiem do środka znacznika.

Pierwsze pytanie pomocnicze dotyczy przebiegu ruchu. Czy wybór starszej klatki zmienia już chwilę pierwszego przejścia przez dopuszczalny obszar, czy dopiero czas powrotu do niego po przekroczeniu granicy?

Drugie pytanie dotyczy wiarygodności pomiaru. Kiedy ocena z obrazu i ocena na podstawie kierunku osi kamery prowadzą do różnych wniosków?

Trzecie pytanie dotyczy dokładności. Czy po dłuższym centrowaniu kamera pozostaje dalej od właściwego kierunku?

### 1.2. Zakres pracy i opracowane rozwiązanie

W Gazebo zamodelowałem gimbal z kamerą obracaną w azymucie i elewacji. Jako znacznik wybrałem turkusową kulę o znanym położeniu. Dzięki temu mogłem obliczyć kierunek do jej środka również wtedy, gdy program podejmował decyzję na podstawie wcześniejszego obrazu. Położenie kuli w świecie służyło do przygotowania i oceny prób. W trakcie centrowania program korzystał z obrazu, parametrów kamery i odczytów przegubów.

Na potrzeby doświadczeń przygotowałem program wyboru klatek, rejestrację decyzji oraz wtyczkę zapisującą kierunek osi kamery po kroku symulacji. Powiązałem te zapisy wspólnym czasem i opracowałem sposób porównania prób w obrębie jednego uruchomienia symulatora. W rozdziale 3 opisuję, które zadania wykonują gotowe elementy środowiska, a które realizuje oprogramowanie stanowiska.

Najpierw sprawdziłem, jak przeguby wykonują zadany obrót. Na tej podstawie wybrałem zdjęcia z okolicy planowanego końca ruchu. Po pilotażu przeprowadziłem serię główną, powtórzyłem wybrane próby z dwóch stron znacznika i porównałem dwie wersje programu. Przy obrocie jednej osi kamera tylko rejestrowała obrazy. Na koniec wróciłem do sterowania dwiema osiami i zmieniłem okres decyzji.

Zakres pracy ograniczyłem do pozycjonowania względem nieruchomego obiektu w symulacji. W tych warunkach można powiązać zmianę obrazu z ruchem samej kamery. Wyznaczenie opóźnienia kamery fizycznej wymagałoby osobnego pomiaru.

## 2. Przegląd literatury i podstawy teoretyczne

### 2.1. Sterowanie położeniem kamery na podstawie obrazu

Kamera na gimbalu obraca się wraz z modułem optycznym. W trakcie obrotu obraz nieruchomego znacznika przesuwa się w kadrze. Program wizyjny wyznacza zadane kąty, a osobny sterownik przegubów odpowiada za wykonanie ruchu. Taki podział zadań odpowiada hierarchicznej strukturze sterowania, którą omawiają [Hutchinson, Hager i Corke (1996, s. 655)](https://doi.org/10.1109/70.538972).

Sposób zamocowania kamery pozostawia swobodę wyboru wielkości regulowanej. W sterowaniu wizyjnym opartym na położeniu przestrzennym (PBVS) sygnał błędu wyznacza się na podstawie parametrów przestrzennych oszacowanych z obrazu, np. położenia obiektu względem kamery. W sterowaniu opartym na cechach obrazu (IBVS) uchyb można wyznaczyć bezpośrednio ze współrzędnych punktu w kadrze. Oba podejścia opisują [Chaumette i Hutchinson (2006, s. 82)](https://doi.org/10.1109/MRA.2006.250573).

Do centrowania wystarczą dwie składowe odchylenia środka znacznika od punktu zadanego. Pojedynczy pomiar tych współrzędnych określa kierunek obserwacji. Odległość pozostaje nieznana, ponieważ wszystkie punkty leżące na tym samym promieniu wychodzącym ze środka kamery mają ten sam rzut.

W ogólnym opisie IBVS macierz interakcji wiąże prędkość kamery z szybkością zmian cech obrazu. W badanym układzie sterownik przegubów przyjmuje zadane położenia kątowe. Program przelicza więc odchylenie w pikselach na dwie poprawki kątowe i dodaje je do odczytanych położeń przegubów. Termin następnego pomiaru wynika z okresu pracy programu, niezależnie od chwili zakończenia poprzedniej trajektorii.

Istotny jest też sposób rozpoczęcia kolejnego ruchu. [Weiss (1984, rozdz. 2.4.2)](https://www.cs.cmu.edu/~lew/PUBLICATION%20PDFs/TECH%20REPORTS/CMU-RI-TR-84-16.pdf) rozróżnia dwa warianty sterowania określanego jako *look and move*. W pierwszym kolejna zmiana zadania jest możliwa po osiągnięciu poprzedniego położenia. W drugim termin aktualizacji może wynikać z zegara, niezależnie od stanu ruchu. To rozróżnienie wykorzystuję do opisu kolejności zdarzeń. W moim programie upływ ustalonego czasu wystarcza do rozpoczęcia następnej decyzji. Program nie czeka na sygnał zakończenia obrotu.

Nawet jeśli w chwili decyzji kamera już stoi, zdjęcie wybrane z bufora może pochodzić z czasu ruchu. Dlatego w analizie rozróżniam dwa pytania. Czy poprzednie polecenie zostało już wykonane? Czy obraz, na którym oparto kolejną decyzję, przedstawia położenie po wykonaniu tego polecenia? Odpowiedź na pierwsze pytanie nie przesądza o drugim.

### 2.2. Parametry kamery i położenie znacznika w obrazie

[Zhang (2000)](https://doi.org/10.1109/34.888718) przedstawił metodę wyznaczania parametrów kamery z obrazów płaskiego wzorca obserwowanego w kilku orientacjach. Uwzględnił przy tym dystorsję radialną. Na stanowisku symulacyjnym parametry wewnętrzne odczytuję z komunikatu [CameraInfo](https://github.com/ros2/common_interfaces/blob/jazzy/sensor_msgs/msg/CameraInfo.msg). Mogę w ten sposób sprawdzić zgodność rzutu obliczonego z podanych parametrów z obrazem otrzymanym z symulatora. Taki test nie mówi, z jaką dokładnością udałoby się wyznaczyć parametry kamery na podstawie zdjęć wzorca.

Do obliczenia położenia kamery na podstawie kątów przegubów potrzebne jest także położenie obu osi obrotu względem środka rzutów. [Davis i Chen (2003, rys. 2)](https://doi.org/10.1109/ICCV.2003.1238329) opisali model, w którym każda z osi obrotu może mieć dowolne położenie w przestrzeni. W gimbalu zbudowanym w Gazebo znam położenie przegubów z opisu mechanizmu. Wystarczy więc przeliczyć podane w nim przesunięcia dla aktualnych kątów. Ma to znaczenie zwłaszcza dla obrotu w azymucie, ponieważ moduł optyczny umieściłem z boku platformy.

Po wydzieleniu znacznika według barwy dysponuję zbiorem pikseli należących do jego sylwetki. Każdemu z nich przypisuję jednakową wagę. Gdybym zamiast tego uśrednił współrzędne punktów samego obrysu, wynik zależałby również od sposobu próbkowania krawędzi.

Znacznik zastosowany w symulacji ma kształt kuli. Nawet przy bezbłędnym wyznaczeniu jej konturu pozostaje pytanie, jaki punkt przestrzenny reprezentuje środek otrzymanej figury. [Luhmann (2014, s. 365)](https://doi.org/10.5194/isprsarchives-XL-5-363-2014) omawia przesunięcie środka elipsy względem rzutu środka znacznika kołowego i kulistego oraz jego wpływ na rekonstrukcję przestrzenną. W przypadku kuli promienie styczne tworzą stożek, którego oś na ogół nie pokrywa się z osią kamery. W położeniu współosiowym przesunięcie zanika. Pozwala to odróżnić wpływ perspektywy od stałego przesunięcia współrzędnych detektora. Zależność wyprowadzam w podrozdziale 2.6, aby porównać jej wartość przed wycentrowaniem i po zakończeniu ruchu.

### 2.3. Dynamika ruchu i wiek pomiaru

Od chwili wykonania zdjęcia do zakończenia ruchu upływa czas potrzebny na przetworzenie i przekazanie pomiaru, wyznaczenie poprawki oraz jej wykonanie. Podział ten ma znaczenie przy porównywaniu układów o różnych napędach. [Corke i Good (1996)](https://doi.org/10.1109/70.538973) analizowali dynamikę toru wizyjnego i manipulatora przy sterowaniu położeniem, prędkością i momentem. W badanym gimbalu czas ruchu zależy również od generatora trajektorii. Dlatego w rozdziale 4 porównuję położenie przegubu z chwilową wartością zadaną przez generator.

Czas od rejestracji obrazu do uzyskania wyniku zależy m.in. od ilości przetwarzanych danych. W modelu, który przedstawili [Henriksson i Olsson (2004, wzór 7)](https://doi.org/10.1109/RTTAS.2004.1317282), uwzględniono liczbę kamer i łączną liczbę punktów użytych do wykrywania krawędzi. W doświadczeniu z gimbalem unieruchomiłem znacznik i zachowałem te same parametry detekcji. Rzut środka kuli zmieniał położenie wyłącznie wskutek ruchu kamery.

[Yates i współautorzy (2021)](https://doi.org/10.1109/JSAC.2021.3065072) odnoszą wiek informacji do najświeższej wiadomości dostępnej u odbiorcy. W sterowniku gimbala dostępnych jest jednocześnie kilka klatek. Przykładowo, jeśli ostatni obraz ma 30 ms, a program sięga po klatkę sprzed 210 ms, do analizy decyzji przyjmuję 210 ms. Różnica 180 ms wynika w tym przykładzie z reguły odczytu bufora.

Inną wielkością jest czas reakcji całego układu. [Casini i współautorzy (2019)](https://doi.org/10.4230/LIPIcs.ECRTS.2019.6) analizowali czas odpowiedzi łańcuchów przetwarzania w ROS 2 Crystal Clemmys przy zadanym przydziale czasu procesora. W badanym układzie nie wyznaczam maksymalnego czasu obsługi komunikatu. Do czasu centrowania wliczam zarówno ruch przegubów, jak i oczekiwanie na kolejne decyzje.

[Haage (2010, s. 17)](https://www.lunduniversity.lu.se/publication/f8260536-2278-4c13-a2fb-067de37e6508) przed identyfikacją modelu ruchu wykorzystał znaczniki czasu, aby wyznaczyć położenia punktów obrazu w równych odstępach odpowiadających okresowi pracy regulatora. [Liu i współautorzy (2024)](https://doi.org/10.3390/s24144626) przewidywali zmiany tych cech na podstawie wcześniejszych obserwacji i informacji o prędkości manipulatora. W badanym programie do sterowania służy pojedyncza klatka. Po zakończeniu próby można oszacować położenie znacznika w chwili decyzji przez interpolację sąsiednich pomiarów. Takiego wyniku sterownik nie mógł wykorzystać, gdyż drugi z pomiarów pochodził już z późniejszej chwili.

Na porównanie czasów ruchu wpływa także przyjęta tolerancja. [Khan i współautorzy (2026, rys. 14)](https://doi.org/10.1155/joro/9230273) zastosowali w badaniu manipulatora w ROS 2 pasmo pięcioprocentowe. Gdybym w swoim układzie przyjął za promień pasma 5% początkowego odchylenia w obrazie, otrzymałbym 5,7 px przy odchyleniu 114 px i 11,5 px przy 230 px. Przyjąłem stały promień 4 px, aby w obu przypadkach wymagać tej samej dokładności centrowania.

### 2.4. Co można ustalić na podstawie czasu obrazu

Wynik pomiaru opóźnienia zależy od tego, które dwa zdarzenia wybrano jako początek i koniec pomiaru. [Drioli i Foresti (2015)](https://doi.org/10.1016/j.image.2015.08.003) rozpatrywali tor od pobrania obrazu do jego wyświetlenia. Zaproponowali metodę wyznaczania zmiennego opóźnienia dla kolejnych klatek. W układzie automatycznym wyświetlenie obrazu może w ogóle nie uczestniczyć w sterowaniu. Na moim stanowisku w trakcie prób wyłączyłem podgląd. Końcem mierzonego przedziału jest rozpoczęcie decyzji. Obliczenie poprawki i przekazanie polecenia następują później.

Druga trudność pojawia się przy nieregularnym dopływie pomiarów. [Kadmiry i Bergsten (2004, część II)](https://doi.org/10.1109/ISIC.2004.1387689) opisali układ z kamerą obracaną w dwóch osiach, w którym zmieniał się czas potrzebny na wyznaczenie położenia cechy obrazu. W ich modelu sygnałem wejściowym były zadane prędkości kątowe. W badanym gimbalu polecenie określa końcowe położenia przegubów, a generator rozkłada ruch w czasie. Obraz wykonany 200 ms przed decyzją może zatem pokazywać inną część ruchu zależnie od czasu zadanej trajektorii.

[Bengtsson, Haage i Johansson (2002)](https://doi.org/10.1016/S1474-6670(17)33946-0) wykorzystali znaczniki czasu i filtr Kalmana aktualizowany w nierównych odstępach do przewidywania położenia w obrazie. W doświadczeniu z chwytaniem poruszającego się przedmiotu oceniali błąd przewidywania. Dla nieruchomego znacznika w moim doświadczeniu również można uzyskać dwa różne położenia w kolejnych obrazach. Tutaj przyczyną jest zmiana położenia i orientacji kamery. Pozostawienie kuli w jednym miejscu upraszcza interpretację rozbieżności.

U [Liu i współautorów (2024, rys. 3)](https://doi.org/10.3390/s24144626) pomiędzy aktualizacjami informacji wizyjnej przypada kilka cykli sterowania robotem. Na stanowisku z gimbalem trzeba rozróżnić jeszcze jeden okres. W ciągu 1,8 s kamera pracująca z częstotliwością 30 Hz ma nominalnie 54 okresy rejestracji, a kontroler przegubów pracujący z częstotliwością 200 Hz wykonuje 360 cykli. Program wizyjny podejmuje w tym czasie jedną decyzję na podstawie wybranej klatki. Pozostałe obrazy pozwalają odtworzyć przebieg ruchu między decyzjami. Z tego względu czasu centrowania nie można bezpośrednio porównywać z czasem regulacji układu, który zmienia zadanie po każdym zdjęciu.

Zestawienie tych metod pozwala określić, co można sprawdzić w przyjętym doświadczeniu. Błąd przewidywania wymaga znajomości przewidywanego położenia i późniejszego pomiaru. Opóźnienie toru wideo wymaga obserwacji początku i końca tego toru. Do sprawdzenia decyzji progowej wystarczają wynik na wybranym obrazie, próg i zapis decyzji. Żeby ocenić jej skutek, potrzebny jest jeszcze przebieg ruchu po tej decyzji. Z tego powodu dla każdej próby łączę dziennik programu z pomiarem położenia kamery.

W doświadczeniu program wybiera z bufora zdjęcie spełniające zadany warunek wieku, nawet jeżeli ma już dostęp do nowszych zdjęć. Pozwala to zmieniać wiek pomiaru bez celowego spowalniania obliczeń. W takim doświadczeniu można prześledzić, jak położenie znacznika na wybranym zdjęciu wpływa na kolejną decyzję. Nie da się na tej podstawie ocenić wydajności komputera ani łącza kamery.

### 2.5. Położenie kamery i rzut środka znacznika

Przyjmuję układ związany z podstawą gimbala. W położeniu zerowym oś $x$ jest skierowana do przodu, $y$ w lewo, a $z$ do góry. Kąt obrotu platformy oznaczam przez $\psi$, a kąt elewacji modułu optycznego przez $\theta$. Dodatnia elewacja oznacza skierowanie kamery w górę. Macierze $R_z$ i $R_y$ opisują obroty wokół odpowiednich osi zgodnie z regułą prawej dłoni. Orientację korpusu kamery względem podstawy opisuję macierzą

$$
Q=R_z(\psi)R_y(-\theta).
$$

Położenie przegubu elewacji względem początku układu podstawy przy zerowym azymucie określa wektor $b=(0,\ -0{,}40,\ 0{,}59)^T$ m. Od przegubu do środka kamery pozostaje przesunięcie $d=(0{,}14,\ 0,\ -0{,}04)^T$ m wyrażone w układzie modułu. Położenie środka kamery $C$ i kierunek jej osi optycznej $a$ wynoszą

$$
C=R_z(\psi)b+Qd,\qquad a=Q(1,0,0)^T.
$$

Przy zerowych kątach środek kamery znajduje się w punkcie $C=(0{,}14,\ -0{,}40,\ 0{,}55)^T$ m. Ponieważ leży poza osią obrotu platformy, przy zmianie azymutu porusza się po łuku. Do wyznaczenia kierunku, pod którym kamera widzi znacznik, potrzebuję więc również aktualnego położenia $C$.

![Położenie przegubów i kamery w dwóch rzutach](schematy/geometria.svg)

Rys. 1. Geometria gimbala przy zerowych kątach. O oznacza początek układu podstawy, B początek układu przegubu elewacji, a C środek kamery. W widoku bocznym punkty O i B mają tę samą współrzędną poziomą. Przesunięcie poprzeczne widać w rzucie z góry. Źródło własne na podstawie [opisu mechanizmu](../src/rws_1/description/robot_core.xacro).

Niech $P$ będzie środkiem kuli w układzie podstawy. Najpierw wyrażam wektor do znacznika w układzie korpusu kamery, obliczając $h=Q^T(P-C)$. Zgodnie z [konwencją osi optycznych ROS](https://github.com/ros-infrastructure/rep/blob/master/rep-0103.rst) współrzędne punktu w układzie optycznym mają postać $(X,Y,Z)=(-h_y,-h_z,h_x)$. Współrzędna $X$ rośnie w prawo, $Y$ w dół, a $Z$ wzdłuż kierunku patrzenia. Głębokość $Z$ jest rzutem wektora do znacznika na oś optyczną. Jest równa odległości od środka kamery tylko dla punktu leżącego na tej osi przed kamerą.

Dla modelu kamery otworkowej bez dystorsji, przy $Z>0$, współrzędne rzutu środka kuli są równe

$$
u_0=c_x+f_x\frac{X}{Z},\qquad v_0=c_y+f_y\frac{Y}{Z}.
$$

Ogniskowe $f_x$ i $f_y$ podaję w pikselach, a przez $(c_x,c_y)$ oznaczam punkt główny. Znaki w przekształceniu można sprawdzić dla zerowych kątów gimbala. Środek turkusowej kuli ma wtedy współrzędne $X=-0{,}05$ m, $Y=-0{,}70$ m i $Z=4{,}86$ m. Jego rzut wypada nieco na lewo i wyraźnie powyżej punktu głównego.

### 2.6. Środek obszaru a rzut środka kuli

Po wydzieleniu znacznika z obrazu otrzymuję zbiór pikseli $S$. Każdemu z nich przypisuję jednakową wagę. Momenty obszaru i współrzędne jego środka obliczam ze wzorów

$$
m_{ij}=\sum_{(u,v)\in S}u^i v^j,\qquad
\hat u=\frac{m_{10}}{m_{00}},\qquad
\hat v=\frac{m_{01}}{m_{00}}.
$$

Moment $m_{00}$ jest liczbą pikseli obszaru. Wynik dzielenia może mieć część ułamkową nawet wtedy, gdy współrzędne wszystkich pikseli są całkowite. Jeżeli do obszaru zawierającego $N$ pikseli dołączy jeden piksel o współrzędnej $u_b$, to zmiana średniej wyniesie $(u_b-\hat u)/(N+1)$. Ten sam przyrost powierzchni ma więc różny wpływ na wynik zależnie od miejsca, w którym zmieniła się krawędź. Liczba cyfr po przecinku w zapisie środka nie określa dokładności pomiaru.

Aby oddzielić wpływ geometrii od skutków podziału obrazu na piksele, rozpatruję najpierw ciągły obraz całej kuli o promieniu $R$, dla której $Z>R$. W płaszczyźnie znormalizowanej oznaczam przez $w=(x,y)^T$ punkt obrazu, a przez $p=(X,Y)^T$ współrzędne poprzeczne środka kuli. Promień przechodzący przez punkt obrazu ma kierunek $(x,y,1)^T$. Na brzegu sylwetki odległość środka kuli od prostej zawierającej ten promień jest równa $R$. Po podniesieniu do kwadratu i uporządkowaniu otrzymuję równanie konturu

$$
(w^T p+Z)^2=(w^T w+1)(p^T p+Z^2-R^2).
$$

Szukam takiego punktu $w_e$, aby po podstawieniu $w=w_e+\xi$ w równaniu pozostały tylko wyrazy stałe i kwadratowe względem $\xi$. Warunek zerowania wyrazów liniowych ma postać

$$
(p^T p+Z^2-R^2)w_e=(w_e^T p+Z)p.
$$

Stąd środek elipsy wynosi $w_e=Zp/(Z^2-R^2)$, podczas gdy rzut środka kuli to $w_0=p/Z$. Środek ciężkości jednorodnie wypełnionej elipsy pokrywa się z jej środkiem symetrii. Po przeliczeniu różnicy na piksele otrzymuję

$$
(u_e-u_0,\ v_e-v_0)^T
=\frac{R^2}{Z^2-R^2}
(u_0-c_x,\ v_0-c_y)^T.
$$

Przy ustalonych $R$ i $Z$ przesunięcie środka elipsy rośnie wprost proporcjonalnie do odległości rzutu środka kuli od punktu głównego. Oba punkty leżą na tej samej półprostej wychodzącej z punktu głównego, przy czym środek elipsy leży dalej. Gdy środek kuli znajdzie się na osi optycznej, przesunięcie znika.

W [teście projekcji](../camera_projection.csv) dla środkowego znacznika otrzymałem rzut w punkcie $(628{,}593,\ 200{,}297)$ px oraz wynik detekcji $(628{,}060,\ 199{,}647)$ px. Dla $R=0{,}12$ m i nominalnej głębokości $4{,}86$ m przesunięcie środka elipsy wynosi w przybliżeniu $(-0{,}007,\ -0{,}097)$ px. Po uwzględnieniu obu składowych odległość detekcji od punktu odniesienia maleje z 0,841 do 0,763 px. Odejmowanie samych długości wektorów dałoby inny wynik, ponieważ kierunki przesunięć są różne.

### 2.7. Odchylenie w obrazie i błąd kątowy

W pierwotnej wersji programu współrzędne punktu zadanego $(u_z,v_z)$ wyznaczam jako połowy wymiarów obrazu. Daje to parę liczb $(640,360)$ px, taką samą jak wartości $(c_x,c_y)$ w komunikacie CameraInfo. Ich interpretacja zależy od przyjętego początku współrzędnych, co sprawdzam w rozdziale 8. Wektor błędu używany przez sterownik i jego długość zapisuję jako

$$
e=(\hat u-u_z,\ \hat v-v_z)^T,\qquad \rho=\lVert e\rVert_2.
$$

Jeżeli zamiast wyniku detekcji podstawię rzut środka kuli, to dla kąta $\alpha$ między osią optyczną i kierunkiem do środka kuli zachodzi

$$
\tan\alpha=\frac{\sqrt{X^2+Y^2}}{Z}
=\sqrt{\left(\frac{u_0-c_x}{f_x}\right)^2+
       \left(\frac{v_0-c_y}{f_y}\right)^2}.
$$

Dla obu osi ogniskowa po zaokrągleniu wynosi $f=1108{,}7654$ px. Okręgowi o promieniu $r$ wokół punktu głównego odpowiada wtedy stożek o kącie połówkowym $\arctan(r/f)$. Dla 4 px otrzymuję 3,608 mrad. Zależność ta dotyczy rzutu środka kuli. Sterownik mierzy natomiast położenie środka obszaru wydzielonego z obrazu. Przy granicy pasma oba pomiary mogą prowadzić do różnych decyzji.

Program oblicza poprawki w poziomie i pionie oddzielnie. Dla błędu o składowych $e_u,e_v$ oraz odczytu przegubów z chwili $t_q$ zadane kąty mają postać

$$
\psi_z=\psi(t_q)-\arctan(e_u/f_x),\qquad
\theta_z=\theta(t_q)-\arctan(e_v/f_y).
$$

Znaki wynikają z przyjętych kierunków osi. Znacznik widoczny powyżej punktu głównego ma ujemne $e_v$, a zatem poprawka elewacji jest dodatnia. Każdy z dwóch kątów opisuje odchylenie w jednej płaszczyźnie kamery. Przy jednoczesnym ruchu obu przegubów zmieniają się orientacja układu i położenie $C$. Z tego powodu nawet dla aktualnego obrazu i dokładnego wykonania zadanych kątów po pierwszym ruchu może pozostać uchyb.

### 2.8. Odpowiedź przegubu na zmianę położenia zadanego

Po wydaniu polecenia obrotu o $\Delta q$ sterownik trajektorii zmienia wartość zadaną w czasie $T_r$. W przypadku liniowego przebiegu odniesienia, licząc czas od początku jego zmiany, otrzymuję

$$
q_r(t)=q_0+v_r t,\qquad v_r=\frac{\Delta q}{T_r},\qquad 0\leq t\leq T_r.
$$

Po zakończeniu ruchu wartość zadana pozostaje równa $q_0+\Delta q$. Już dla idealnego odwzorowania takiej trajektorii czas przejścia od 10% do 90% amplitudy wynosi $0{,}8T_r$. Przy $T_r=1{,}5$ s daje to 1,2 s. Taki sam czas narastania otrzymam, jeżeli cały przebieg przesunę o stały czas. Oba przekroczenia progów nastąpią wówczas później o tę samą wartość.

Do oceny różnicy między przebiegami wprowadzam uchyb nadążania $\varepsilon(t)=q_r(t)-q(t)$. Przy czystym opóźnieniu $L$ położenie wynosi $q(t)=q_r(t-L)$. Na odcinku, na którym obie wartości odniesienia należą do rampy, uchyb jest stały i wynosi $v_r L$. Dla porównania rozpatruję człon inercyjny pierwszego rzędu o stałej czasowej $\tau$ i jednostkowym wzmocnieniu statycznym. Przy zerowym uchybie początkowym jego odpowiedź na tę samą rampę spełnia zależności

$$
\tau\dot q+q=q_r,\qquad
\varepsilon(t)=v_r\tau(1-\exp(-t/\tau)).
$$

Po upływie kilku stałych czasowych iloraz $\varepsilon/v_r$ jest bliski $\tau$. W środkowej części długiej rampy dla $L=\tau$ oba modele dają więc prawie ten sam wynik. Różnią się po zatrzymaniu wartości zadanej. Przy czystym opóźnieniu krótszym od rampy położenie zmienia się jeszcze przez czas $L$ z dotychczasową prędkością. Dla członu inercyjnego uchyb maleje wykładniczo od wartości osiągniętej w chwili $T_r$.

W [dokumentacji interfejsu pozycyjnego gz_ros2_control](https://control.ros.org/jazzy/doc/gz_ros2_control/doc/index.html) prędkość zadana przegubu jest proporcjonalna do uchybu położenia i częstotliwości aktualizacji. Dla współczynnika $k$ i częstotliwości $f_s$ zależność ma postać $\dot q_z=k f_s(q_r-q)$. Gdyby przegub dokładnie realizował tę prędkość przez okres $1/f_s$, to przy stałym odniesieniu po jednym kroku pozostałaby część $1-k$ poprzedniego uchybu. Jest to uproszczony opis działania interfejsu. W równaniu brakuje informacji o momencie wymaganym do uzyskania tej prędkości.

### 2.9. Chwila wykonania zdjęcia i chwila decyzji

Dla każdej decyzji rozróżniam czas zdjęcia $t_i$, czas odczytu położenia przegubów $t_q$ oraz czas rozpoczęcia decyzji $t_d$. Za czas zdjęcia przyjmuję znacznik z nagłówka komunikatu [Image](https://github.com/ros2/common_interfaces/blob/jazzy/sensor_msgs/msg/Image.msg). Wszystkie trzy wartości wyrażam w [czasie symulacji ROS 2](https://design.ros2.org/articles/clock_and_time.html). Wiek obrazu $A_i$, wiek stanu $A_q$ i odstęp między pomiarami są równe

$$
A_i=t_d-t_i,\qquad A_q=t_d-t_q,\qquad t_q-t_i=A_i-A_q.
$$

Przykładem jest próba 2 z pierwszego bloku pilotażu. Przy drugiej decyzji obraz miał 231 ms, a odczyt kątów 5 ms. Sterownik dodawał więc poprawkę obliczoną ze zdjęcia do położenia przegubów zmierzonego 226 ms później. Jeżeli w tym czasie kamera się obracała, położenie znacznika na zdjęciu mogło być już nieaktualne.

Niech $\mathcal B(t_d)$ oznacza zbiór znaczników czasu klatek dostępnych na początku decyzji, a $A_{\min}$ zadany minimalny wiek. Jeżeli istnieje klatka spełniająca warunek wyboru, jej czas wyznaczam jako

$$
t_i=\max\{t\in\mathcal B(t_d)\mid t\leq t_d-A_{\min}\}.
$$

Przy $A_{\min}=0$ otrzymuję najnowszy dostępny obraz. Przy częstotliwości 30 Hz kolejne zdjęcia dzieli nominalnie około 33,3 ms. Jeżeli granica wieku wypada między dwiema klatkami, do obliczeń trafia wcześniejsza z nich, o ile jest już dostępna. Brak klatki w buforze może jeszcze zwiększyć ten odstęp. Z tego względu dla każdej próby zapisuję rzeczywisty wiek wybranego obrazu.

Wpływ wieku na położenie rzutu można ocenić, różniczkując równania projekcji przy stałych parametrach kamery. Dla współrzędnej poziomej otrzymuję

$$
\dot u_0=f_x\frac{\dot X Z-X\dot Z}{Z^2},\qquad
u_0(t_d)-u_0(t_i)=\int_{t_i}^{t_d}\dot u_0(t)\,\mathrm dt.
$$

Dla współrzędnej pionowej w miejsce $X$ i $f_x$ wchodzą $Y$ i $f_y$. Nawet przy nieruchomym znaczniku w świecie wartości $X,Y,Z$ zmieniają się podczas ruchu kamery. Dwa zdjęcia w jednakowym wieku mogą więc prowadzić do różnych wyników. Jeżeli cały rozpatrywany przedział przypada na postój kamery, zmiana idealnego rzutu wynosi zero. Jeżeli obejmuje tylko końcówkę ruchu, o zmianie decyduje przebieg prędkości w tej części trajektorii.

### 2.10. Faza pierwszej decyzji względem cyklu sterownika

Kolejne decyzje wizyjne dzieli odstęp $T_d$. Program obsługujący przeguby sprawdza co $T_c$, czy otrzymał nowe polecenie. Czas od ostatniego sprawdzenia do początku pierwszej decyzji nazywam fazą $\varphi$. Jeśli polecenie dotrze przed następnym sprawdzeniem i rampa rozpocznie się w tej właśnie chwili, od początku decyzji do początku rampy upłynie $T_c-\varphi$.

Jeżeli początek pierwszej decyzji przyjmę za zero, koniec rampy wypadnie w chwili $T_c-\varphi+T_r$. Klatka użyta przy drugiej decyzji pochodzi z chwili $T_d-A_i$. Różnica tych czasów wynosi

$$
s=T_d-T_r-(T_c-\varphi)-A_i.
$$

Wartość ujemna oznacza zdjęcie wykonane przed planowanym końcem rampy. Wartość dodatnia oznacza zdjęcie wykonane po tej chwili. Do oceny położenia rzeczywistego trzeba jeszcze uwzględnić uchyb nadążania i ewentualne późniejsze rozpoczęcie trajektorii.

Dla $T_d=1800$ ms, $T_r=1500$ ms i $T_c=100$ ms obliczyłem, kiedy względem końca rampy powstaje zdjęcie dla każdej z dwóch faz. W tabeli zakładam, że rzeczywisty wiek zdjęcia jest dokładnie równy podanej wartości.

Tabela 1. Chwila rejestracji obrazu względem nominalnego końca rampy. Źródło własne.

| Faza [ms] | Oczekiwanie [ms] | Koniec rampy [ms] | $s$ dla 200 ms [ms] | $s$ dla 300 ms [ms] |
|---:|---:|---:|---:|---:|
| 15 | 85 | 1585 | 15 | −85 |
| 75 | 25 | 1525 | 75 | −25 |

Przy fazie 15 ms zdjęcie w wieku 200 ms powstaje już po planowanym końcu rampy, a zdjęcie w wieku 216 ms jeszcze w trakcie jej trwania. Różnica 16 ms jest mniejsza niż jeden nominalny okres kamery. Przy fazie 75 ms oba zdjęcia powstałyby po zakończeniu rampy. Z obliczeń wynika, dlaczego przy porównaniu prób warto sprawdzać fazę i rzeczywisty wiek każdej klatki. Sam znak $s$ nie rozstrzyga jeszcze, czy znacznik w chwili zdjęcia znajdował się w dopuszczalnym obszarze.

### 2.11. Wpływ progu na czas centrowania

Przyjmuję, że $e_i$ jest błędem na wybranej klatce, a $e_d$ błędem, jaki otrzymałbym z obrazu wykonanego dokładnie w chwili decyzji. Z nierówności trójkąta wynika

$$
\big|\lVert e_d\rVert_2-\lVert e_i\rVert_2\big|
\leq \lVert e_d-e_i\rVert_2.
$$

Jeżeli przesunięcie środka jest mniejsze od odległości wyniku pomiaru od granicy pasma, czyli $\lVert e_d-e_i\rVert_2<|\lVert e_i\rVert_2-r|$, oba pomiary prowadzą do tej samej decyzji o przekroczeniu progu $r$. Większe przesunięcie umożliwia zmianę decyzji. Znaczenie ma również jego kierunek. Dwa punkty leżące po przeciwnych stronach środka obrazu mogą mieć tę samą odległość od niego i wymagać przeciwnych poprawek.

Przy odchyleniu 3,99 px program pozostawia dotychczasowe położenia zadane, a przy 4,01 px wyznacza nowe. Jeżeli w pierwszym przypadku korekta była już potrzebna, program może ją wydać dopiero po kolejnych 1,8 s.

Chwila decyzji $t_d$ zwykle przypada między dwiema klatkami. Jeżeli tylko na jednej z nich znacznik mieści się w paśmie tolerancji, na podstawie tych zdjęć nie da się ustalić, czy przekroczył próg przed decyzją, czy po niej.

Czas centrowania liczę do początku potwierdzonego pobytu w paśmie. Jeżeli znacznik wszedł w pasmo po 1,5 s i pozostał w nim przez wymagane 1,8 s, wynik wynosi 1,5 s. Można go potwierdzić najwcześniej po 3,3 s od rozpoczęcia próby. Przerwa w rejestracji obrazów może przesunąć chwilę potwierdzenia nawet przy nieruchomej kamerze.

## 3. Stanowisko symulacyjne

### 3.1. Tor obserwacji

Model gimbala przygotowałem w Gazebo Sim 8. Przegubami sterowałem za pomocą ROS 2 Jazzy i ros2_control. Obrót platformy zmienia azymut kamery, a obrót bocznego modułu jej elewację. Przy zerowym azymucie środek kamery leży 0,40 m na prawo od płaszczyzny $xz$ podstawy (rys. 1). W próbach centrowania elewacja wyrzutni paintballowej była stała.

Przy zerowych kątach przegubów w kadrze widać trzy kule (rys. 2). Do centrowania wybrałem turkusową kulę o promieniu 0,12 m i środku w punkcie (5,00, −0,35, 1,25) m. Początek układu podstawy znajdował się na wysokości 0 m. Współrzędne kuli służyły do ustawienia pozycji początkowych i oceny kierunku kamery. Podczas ruchu sterownik korzystał z obrazu, parametrów kamery i kątów przegubów.

Kamera rejestruje obrazy RGB o wymiarach 1280 × 720 px z nominalną częstotliwością 30 Hz. Detektor wybiera największy spójny obszar pikseli o składowej czerwonej od 0 do 90 oraz zielonej i niebieskiej od 150 do 255 włącznie. Jeżeli obszar zawiera co najmniej 25 pikseli i nie styka się z brzegiem kadru, program oblicza średnie indeksy kolumn i wierszy. W przeciwnym razie zgłasza brak pomiaru.

![Stanowisko w Gazebo, moduł optyczny i obraz z kamery](stanowisko/widok.png)
![Zbliżenie modułu optycznego](stanowisko/model.png)
![Obraz z kamery gimbala](stanowisko/image.png)

Rys. 2. U góry widok ogólny stanowiska. Na dole po lewej moduł optyczny z kamerą w dolnej części obudowy, po prawej obraz z kamery. Z trzech widocznych kul do centrowania służy środkowa. Z lewej strony kadru widać fragment wyrzutni. Ujęcia wykonano w Gazebo po zakończeniu badań, przy nieruchomym modelu. Źródło własne.

![Przepływ danych między kamerą, programem centrowania i modelem przegubów](schematy/petla.svg)

Rys. 3. Pętla centrowania kamery i dwa sposoby oceny przebiegu próby. Strzałki w górnej części przedstawiają przepływ informacji i wpływ ruchu modelu na kamerę. Źródło własne na podstawie [programu pomiarowego](opoznienia/pomiar.py) oraz [konfiguracji kontrolera](../src/rws_1/config/controllers.yaml).

Obraz i parametry kamery trafiają z Gazebo do ROS 2 przez ros_gz_bridge. Wynik detekcji na każdej odebranej klatce zapisuję do późniejszej oceny ruchu. Sterownik korzysta tylko z wybranych klatek. Po pobraniu obrazu z bufora ponownie uruchamia na nim ten sam detektor i odczytuje ostatnie dostępne położenia przegubów z komunikatu JointState.

### 3.2. Parametry i budowa programu

Kamera wykonuje zdjęcia 30 razy na sekundę. W serii głównej program wizyjny decyduje o ruchu co 1,8 s. Osobny program sprawdza co 100 ms, czy pojawiło się nowe polecenie, a kontroler trajektorii aktualizuje zadane położenie co 5 ms. Tabela 2 podaje, skąd pochodzą te wartości i jakich parametrów użyłem do przeliczenia pomiarów.

Tabela 2. Parametry stanowiska w próbach centrowania i ich pochodzenie. Źródło własne.

| Wielkość | Wartość | Pochodzenie i zastosowanie |
|---|---|---|
| Obraz i pole widzenia w poziomie | 1280 × 720 px, 1,047 rad | Opis kamery w modelu Gazebo |
| Częstotliwość zdjęć | 30 Hz | Nastawa kamery, nominalnie 33,3 ms między zdjęciami |
| Ogniskowa w obu kierunkach | 1108,7654 px | Macierz K z CameraInfo, po zaokrągleniu |
| Punkt główny | (640, 360) px | Macierz K z CameraInfo |
| Minimalna powierzchnia obszaru | 25 px | Warunek przyjęcia detekcji |
| Promień tolerancji | 4 px | Nastawa programu wizyjnego |
| Okres decyzji | 1,8 s | W podrozdziale 8.7 także 1,7 i 1,9 s |
| Obsługa żądań ruchu | 10 Hz | Sprawdzenie co 100 ms |
| Minimalna zmiana kąta | 0,001 rad | Parametr uruchomienia dla centrowania |
| Czas zadanej trajektorii | 1,5 s | Czas przekazany z położeniem docelowym |
| Aktualizacja kontrolera | 200 Hz | Konfiguracja ros2_control, okres 5 ms |
| Odstęp próbek osi | 5 ms | Nastawa wtyczki pomiarowej od serii głównej |

Częstotliwość 30 Hz określa plan rejestracji. W próbie trwającej 12 s można oczekiwać około 360 obrazów. Liczbę odebranych klatek ustalałem osobno z dziennika każdej próby. Przerwa między kolejnymi obrazami ma znaczenie zwłaszcza wtedy, gdy wypada w czasie potwierdzania położenia.

Ogniskową w tabeli można sprawdzić bez uruchamiania programu. Przy poziomym polu widzenia 1,047 rad połowie szerokości obrazu odpowiada połowa tego kąta. Z geometrii trójkąta prostokątnego otrzymuję $f_x=640/\tan(1{,}047/2)$, czyli w przybliżeniu 1109 px. W obliczeniach korzystałem z wartości przekazanych przez kamerę. W pobliżu środka obrazu przesunięcie o jeden piksel odpowiada około 0,90 mrad.

### 3.3. Od odebrania zdjęcia do polecenia

Korzystałem z gotowych mechanizmów symulacji ruchu i tworzenia obrazu w Gazebo. Przesyłanie komunikatów zapewniał most ros_gz_bridge, a realizację trajektorii kontroler JointTrajectoryController z interfejsem pozycyjnym. Do wyszukania spójnych obszarów maski wykorzystałem funkcję connectedComponentsWithStats z biblioteki OpenCV. W programie stanowiska zdefiniowałem sposób wyboru obszaru, sprawdzanie jego położenia względem brzegu oraz kryterium wydania polecenia.

Na potrzeby pomiarów rozdzieliłem obsługę zdjęcia i wybór zdjęcia do decyzji. Przy odbiorze program wyznaczał środek znacznika i odkładał do bufora obraz, wynik detekcji i czas z nagłówka. Bufor mieścił 32 klatki. Przy nominalnej częstotliwości między pierwszą i ostatnią mieści się 31 odstępów, czyli około 1,03 s. Ten zapas umożliwiał wybór zdjęć sprzed 300 ms bez przechowywania całej sekwencji w pamięci.

Zanim program pobrał zdjęcie do decyzji, odczytywał zegar symulacji. Od tego czasu odejmował wymagany minimalny wiek. Spośród obrazów w buforze wybierał ostatni wykonany najpóźniej w tak obliczonej chwili. Jeżeli zdjęcie byłoby starsze od przyjętego minimum o ponad 150 ms, program przerywał pomiar. Warunek ten chronił przed użyciem dawnego obrazu po długiej przerwie w rejestracji. W pięciu seriach żaden z zapisanych wyborów nie przekroczył tego limitu.

Położenie przegubów było aktualizowane niezależnie od obrazu. Do wyznaczenia polecenia program wykorzystywał najnowszy dostępny odczyt. W efekcie poprawka obliczona ze starszego zdjęcia mogła być dodana do kąta zmierzonego już po dalszym obrocie kamery. Porównanie tych dwóch chwil jest możliwe, ponieważ w dzienniku zapisałem zarówno czas zdjęcia, jak i czas odczytu przegubów.

### 3.4. Zależności czasowe

Wszystkie czasy podaję według zegara symulacji. W ustalonych odstępach program odczytuje czas $t_d$, wybiera obraz z bufora i oblicza odchylenie znacznika. Jeżeli odchylenie przekracza 4 px, publikuje zadane kąty. [Program pomiarowy](opoznienia/pomiar.py) zapisuje w dzienniku czas odczytany przed wyborem obrazu oraz wynik obliczeń. Z dziennika można zatem ustalić, przy której decyzji wysłano polecenie. Dokładna chwila jego publikacji i chwila przyjęcia przez kontroler trajektorii pozostają nieznane.

Program obsługujący przeguby sprawdza żądania ruchu co 100 ms. Przekazuje nowe położenia do kontrolera trajektorii, gdy co najmniej jedno z nich różni się od poprzednio wysłanego o 0,001 rad lub więcej. Kontroler pracuje z częstotliwością 200 Hz, a zadany czas trajektorii wynosi 1,5 s. W zestawieniach liczę polecenia wysłane przez program wizyjny. Liczba takich żądań nie przesądza o liczbie wykonanych trajektorii.

![Czas wyboru zdjęcia, odczytu stanu i drugiej decyzji w próbie 1 bloku 1](schematy/czas.svg)

Rys. 4. Przykład z pierwszej próby pierwszego bloku serii głównej. Czasy podano względem pierwszej decyzji. Obrys przerywany przedstawia założony przebieg czasowy trajektorii przy jej rozpoczęciu w najbliższym cyklu obsługi poleceń. Punkty na dolnej osi odpowiadają zarejestrowanym klatkom. Źródło własne na podstawie [dziennika decyzji](faza/seria_01/decyzje_1.csv), czasów wywołań programu obsługi i zapisu detekcji.

### 3.5. Rejestrowane wielkości

W dzienniku decyzji zapisywałem, które zdjęcie i który odczyt przegubów wykorzystał program. W osobnym pliku zachowywałem współrzędne znacznika ze wszystkich odebranych klatek. Dzięki temu dla tej samej decyzji mogłem zestawić wskazanie sterownika z położeniem znacznika na zdjęciach wykonanych tuż przed nią i tuż po niej. Na potrzeby tej analizy przechowywałem wyniki detekcji bez pełnej sekwencji obrazów RGB.

Od serii głównej zapisywałem też położenie i orientację kamery bezpośrednio w Gazebo. Zapis osi pozwala sprawdzić, czy przerwie w obserwacji towarzyszyło wyjście z pasma. Oba pomiary dotyczą tej samej symulacji. Różnią się częstotliwością próbkowania oraz tym, że wyznaczenie kierunku osi nie wymaga detekcji znacznika.

W zapisie osi każda próbka zawiera czas symulacji, trzy współrzędne środka kamery w metrach i trzy składowe wektora kierunku patrzenia. Wtyczka wyszukuje kamerę w modelu po jej nazwie i obraca jednostkowy wektor osi X zgodnie z orientacją sensora. Nie odczytuje wyniku detekcji ani zadanych kątów. W części pomiarowej zapisuję więc również ruchy, w których kamera przechodzi przez właściwy kierunek między dwiema klatkami.

Przy odtwarzaniu próby najpierw ustalam numer bloku i numer ruchu w tym bloku. Od czasów z poszczególnych dzienników odejmuję czas pierwszej decyzji. Dopiero po takim przeliczeniu nakładam na siebie przebiegi z oddzielnych ruchów. W próbce osi kolumny fx, fy i fz oznaczają składowe kierunku patrzenia. W komunikacie CameraInfo podobne oznaczenia dotyczą ogniskowych w pikselach.

Zachowany zapis pozwala ustalić, na jakiej klatce program oparł decyzję. Ponieważ w próbach centrowania nie zapisywałem oddzielnie czasu odbioru każdego obrazu, po pomiarze nie da się samodzielnie odtworzyć pełnej zawartości bufora w dowolnej chwili. W dodatkowym doświadczeniu jednoosiowym rejestrowałem obie chwile, wykonania i odbioru zdjęcia.

## 4. Czas odpowiedzi przegubów gimbala

### 4.1. Metoda pomiaru

Przed rozpoczęciem prób z kamerą sprawdziłem, jak długo po zakończeniu zadanej trajektorii przeguby dochodzą do położenia docelowego. W tym celu wyłączyłem sprzężenie wizyjne i podawałem kąty docelowe bezpośrednio na wejście sterownika gimbala. Generator trajektorii i interfejs pozycyjny pozostały takie jak w próbach z kamerą.

Każdą oś obracałem osobno z położenia zerowego o 0,1 lub 0,2 rad. Po każdym ruchu sprowadzałem przegub do zera. Kolejne polecenia dzieliło około 2,5 s czasu symulacji. W jednym uruchomieniu Gazebo powtórzyłem całą sekwencję trzykrotnie. Do obliczeń wykorzystałem 12 ruchów od zera, a na podstawie przebiegów powrotnych sprawdziłem warunki początkowe.

Kontroler otrzymywał od razu docelowy kąt, ale zmieniał położenie zadane stopniowo przez 1,5 s. Z komunikatów stanu odczytywałem czas, chwilowe położenie zadane oraz położenie i prędkość przegubu. Początek ruchu wyznaczała pierwsza próbka, w której położenie zadane zmieniło się względem wartości początkowej o więcej niż 0,000001 rad. Pomiar pomija zatem czas oczekiwania na przyjęcie polecenia.

Czas narastania mierzyłem między pierwszym osiągnięciem 10% i 90% amplitudy. Za koniec regulacji przyjąłem wejście w pasmo ±2% amplitudy, o ile przegub pozostał w nim do końca obserwacji przez co najmniej 0,25 s. Przeregulowanie określiłem jako największe dodatnie przekroczenie kąta docelowego podzielone przez amplitudę ruchu.

W trakcie rampy obliczałem wartość skuteczną (RMS) różnicy między chwilowym położeniem zadanym a zmierzonym. Od 1,8 do 2,0 s po rozpoczęciu rampy wyznaczałem też średni błąd bezwzględny względem kąta docelowego. Jest to kontrola po ustaleniu położenia. W pętli wizyjnej okres 1,8 s liczy się od początku decyzji, a rampa zaczyna się później.

### 4.2. Wyniki serii pomiarowej

W zapisie 12 444 komunikatów stanu mediana odstępu między próbkami wyniosła 5 ms, a największy odstęp 16 ms. W 52 przypadkach kolejny komunikat miał taki sam znacznik czasu jak poprzedni. Wyniki w tabeli 3 obliczyłem z całego zapisu. Gdy dla każdej chwili pozostawiłem tylko ostatnią próbkę, czasy narastania i regulacji nie zmieniły się w żadnej próbie, a różnica RMS nie przekroczyła 0,0023 mrad.

Tabela 3. Odpowiedź przegubów dla trajektorii trwającej 1,5 s. Źródło własne.

| Oś | Ruch [rad] | Średni czas narastania [s] | Średni czas regulacji [s] | Średni RMS nadążania [mrad] |
|---|---:|---:|---:|---:|
| Azymut | 0,1 | 1,202 | 1,515 | 2,931 |
| Azymut | 0,2 | 1,200 | 1,517 | 5,862 |
| Elewacja kamery | 0,1 | 1,199 | 1,515 | 2,931 |
| Elewacja kamery | 0,2 | 1,200 | 1,515 | 5,863 |

![Przebiegi referencji i zmierzonej pozycji obu osi](dynamika/pomiar_02/odpowiedz.png)

Rys. 5. Przebiegi z pierwszego powtórzenia dla obu osi i obu kątów docelowych. Zacieniowany obszar odpowiada tolerancji ±2% amplitudy. Źródło własne.

W 12 próbach przeguby osiągały pasmo tolerancji po 1,513 do 1,520 s bez przeregulowania. Różnica średnich czasów regulacji obu osi była mniejsza niż typowy odstęp między próbkami (5 ms). W przedziale od 1,8 do 2,0 s średni błąd bezwzględny w poszczególnych próbach wynosił od 1,09 do 2,33 µrad.

Dla rampy trwającej 1,5 s przejście od 10% do 90% amplitudy zajmuje 1,2 s. Prawie taki sam czas narastania otrzymałem z pomiaru położenia przegubów. Wynik mówi więc głównie o tym, jak generator rozłożył ruch w czasie. Przy dwukrotnie większej amplitudzie rosła też dwukrotnie prędkość zadana. Wartość RMS uchybu stanowiła w każdym przypadku około 2,93% amplitudy.

Między najdłuższym zmierzonym czasem regulacji (1,520 s) a okresem decyzji (1,8 s) pozostaje 280 ms. W pętli wizyjnej część tego czasu upływa jeszcze przed rozpoczęciem rampy. Dlatego nawet wtedy, gdy w chwili drugiej decyzji przegub już się zatrzymał, obraz sprzed 200 lub 300 ms może przedstawiać końcowy fragment ruchu.

### 4.3. Wpływ czasu trajektorii na błąd nadążania

Przy stałym czasie rampy zwiększenie amplitudy oznaczało jednocześnie zwiększenie prędkości. Żeby porównać dwa ruchy o tej samej prędkości zadanej, powtórzyłem pomiary po skróceniu czasu rampy do 0,75 s. Czas pierwszej serii (pomiar 02) odtworzyłem z konfiguracji stanowiska. Od pomiaru 04 program zapisywał go razem z wynikami. W obu seriach sprawdziłem, czy przejście położenia zadanego od 10% do 90% amplitudy trwało 80% przyjętego czasu rampy. Dopuściłem odchylenie do dwukrotności największego odstępu między próbkami w danej próbie.

Tabela 4. Odpowiedź przegubów dla trajektorii trwającej 0,75 s. Źródło własne.

| Oś | Kąt [rad] | Czas zadany [s] | Prędkość zadana [rad/s] | Narastanie 10–90% [s] | Wejście w pasmo ±2% do końca obserwacji [s] | RMS [mrad] |
|---|---:|---:|---:|---:|---:|---:|
| Azymut | 0,1 | 0,75 | 0,133 | 0,600 | 0,800 | 5,721 |
| Azymut | 0,2 | 0,75 | 0,267 | 0,600 | 0,800 | 11,450 |
| Elewacja kamery | 0,1 | 0,75 | 0,133 | 0,604 | 0,801 | 5,717 |
| Elewacja kamery | 0,2 | 0,75 | 0,267 | 0,604 | 0,800 | 11,439 |

![Błąd nadążania przy jednakowej prędkości zadanej](dynamika/porownanie.png)

Rys. 6. Uchyb nadążania przy tej samej prędkości zadanej 0,133 rad/s. Dla każdej kombinacji kąta i czasu rampy pokazano trzy powtórzenia. Źródło własne.

Po skróceniu rampy z 1,5 do 0,75 s czas narastania zmalał z około 1,2 do 0,6 s. Przy tej samej amplitudzie RMS uchybu wzrósł około 1,95 raza. Inny wynik otrzymałem po zestawieniu dwóch ruchów o jednakowej prędkości zadanej 0,133 rad/s. Dla obrotu o 0,2 rad w 1,5 s RMS wyniósł około 5,86 mrad, a dla obrotu o 0,1 rad w 0,75 s około 5,72 mrad. W środkowej części obu ruchów uchyb był bliski 6 mrad. W krótszej próbie większą część czasu zajmowało jego początkowe narastanie.

Między 40% a 80% amplitudy podzieliłem medianę uchybu przez prędkość zadaną. Średnie tego ilorazu z trzech powtórzeń wyniosły od 44,85 do 45,33 ms. Przesunięcie rampy w czasie o około 45 ms dałoby więc na tym odcinku podobną różnicę położeń. Tego wyniku nie można utożsamiać ze zwłoką w przekazaniu polecenia. Jak wynika z podrozdziału 2.8, podobny uchyb występuje także w układzie inercyjnym.

W seriach wystąpiły odpowiednio 52 i 50 powtórzeń znacznika czasu. Po pozostawieniu tylko pierwszej lub tylko ostatniej próbki dla każdego znacznika największa zmiana RMS względem pełnego zapisu wyniosła 0,011 mrad. Ten sposób traktowania powtórzeń nie zmienia wniosku o wzroście błędu przy szybszym ruchu.

Dla każdego czasu rampy uruchomiłem symulator osobno i zachowałem stałą kolejność ruchów. Jednakową prędkość mogłem porównać tylko dla jednej pary ustawień. Wynik dotyczy dodatnich obrotów modelu sterowanego pozycyjnie.

Do prób centrowania pozostawiłem rampę 1,5 s. Zestawienie obu czasów ruchu pokazuje, dlaczego wiek obrazu trzeba rozpatrywać łącznie z przebiegiem trajektorii. Po 1,5 s od rozpoczęcia krótszej rampy położenie przegubu było już ustalone w granicach przyjętej tolerancji. Przy dłuższej rampie w tej samej chwili kończyła się dopiero zmiana kąta zadanego.

### 4.4. Skąd wynika wartość 45 ms

Dla okresu aktualizacji $T_s=5$ ms przyjąłem domyślne wzmocnienie $k=0{,}1$ z [dokumentacji gz_ros2_control](https://control.ros.org/jazzy/doc/gz_ros2_control/doc/index.html). W konfiguracji nie znalazłem innej nastawy. Podczas prób nie zapisywałem tej wartości z działającej wtyczki.

Przez $q_{r,i}$ oznaczam wartość zadaną z wiersza $i$ zapisu, a przez $\hat q_i$ położenie obliczone po wykonaniu kroku w kierunku tej wartości. Przy założeniu, że przegub przez cały okres realizuje prędkość z podrozdziału 2.8, otrzymuję

$$
\hat q_i=\hat q_{i-1}+k(q_{r,i}-\hat q_{i-1}).
$$

Jeżeli w każdym cyklu wartość zadana rośnie o $h=v_r T_s$, to przed kolejną zmianą położenia odległość do pokonania jest sumą poprzedniego uchybu i przyrostu $h$. Po wykonaniu kroku pozostaje część $1-k$ tej sumy. Dla uchybu modelu $\hat\varepsilon_i=q_{r,i}-\hat q_i$ mam więc

$$
\hat\varepsilon_i=(1-k)(\hat\varepsilon_{i-1}+h).
$$

W środkowej części dostatecznie długiej rampy uchyb zmienia się już nieznacznie. Po przyrównaniu jego kolejnych wartości otrzymuję

$$
\frac{\hat\varepsilon}{v_r}\simeq\frac{1-k}{k}T_s=9\cdot 5\ \mathrm{ms}=45\ \mathrm{ms}.
$$

Porównuję położenie po kroku z bieżącą wartością zadaną. Przed krokiem uchyb byłby większy o jeden przyrost rampy, a iloraz wyniósłby 50 ms.

Gdyby przebieg był jedynie przesunięty w czasie, uchyb zniknąłby 45 ms po zakończeniu rampy. W modelu dyskretnym po dziesięciu krokach pozostaje $0{,}9^{10}$, czyli około 35% uchybu. W pierwszej próbie obrotu azymutu o 0,1 rad w 1,5 s w chwili osiągnięcia końcowej wartości zadanej brakowało 2,985 mrad. Dziesięć zapisów później, po 51 ms, brakowało jeszcze 1,041 mrad (34,9%), a po 101 ms już tylko 0,363 mrad.

Dla sześciu obrotów azymutu o 0,1 rad odtworzyłem ruch na podstawie położenia początkowego i przebiegu zadanego. Od początku zmiany zadania do 200 ms po jej zakończeniu RMS różnicy między modelem a odczytem wynosił od 5,0 do 13,2 µrad. Przyjąłem jeden krok na wiersz, również przy powtórzonym czasie. Liczby cykli nie rejestrowałem osobno. Wartość 45 ms wynika w tym modelu z nadążania za rampą. Nie określa czasu transmisji ani stałej czasowej rzeczywistego silnika.

## 5. Metoda oceny centrowania

### 5.1. Dobór warunków pomiaru

Przyjąłem, że program ma oceniać wynik poprzedniego obrotu i w razie potrzeby zlecić następny. Wybrałem okres dłuższy od zadanej trajektorii, aby przy najnowszym obrazie program zwykle widział już końcowe ustawienie kamery. Z rozdziału 4 wynika, że po rozpoczęciu rampy najdłuższy zmierzony czas wejścia przegubu w pasmo ±2% wynosił 1,520 s. Przy okresie decyzji 1,8 s pozostawało 0,280 s na oczekiwanie na obsługę żądania i pojawienie się obrazu po ruchu. Jest to oszacowanie do zaplanowania prób. Tolerancja przegubu i dopuszczalne odchylenie w kadrze opisują różne wielkości.

Przy takim harmonogramie program wykonuje osobne korekty położenia. Można wtedy przypisać zmianę w kolejnej części przebiegu konkretnej decyzji. Układ sterowany po każdym zdjęciu mógłby zmienić zadanie jeszcze podczas poprzedniego ruchu. Badanie takiego układu wymagałoby innego planu prób.

Drugą decyzję sterownika zaplanowałem 1,8 s po pierwszej. Gdyby ruch rozpoczął się natychmiast i trwał dokładnie 1,5 s, zdjęcie sprzed 300 ms przedstawiałoby sam koniec rampy. Zdjęcie sprzed 200 ms powstałoby już 100 ms później. O tyle właśnie mógł przesunąć się początek rampy wskutek oczekiwania na kolejny cykl obsługi poleceń. Dlatego do porównania z najnowszym obrazem wybrałem te dwie wartości.

Czas rejestracji obrazu odczytywałem z nagłówka komunikatu Image zgodnie z [definicją w ROS 2 Jazzy](https://github.com/ros2/common_interfaces/blob/jazzy/sensor_msgs/msg/Image.msg). Dla każdej decyzji zapisywałem też czas ostatniego pomiaru kątów przegubów. W próbie odniesienia program wybierał najnowszy dostępny obraz. W pozostałych pomijał klatki młodsze niż 200 albo 300 ms i wybierał najnowszą z pozostałych. Ograniczenie dotyczyło wieku zdjęcia w chwili wyboru. Program nie wprowadzał dodatkowej zwłoki w przesyłaniu obrazów.

Za przybliżone ustawienie centralne przyjąłem azymut 0,010 rad i elewację 0,139 rad. Oba kąty zmniejszałem o tę samą wartość. Dla nominalnego odchylenia $a_0$ równego 0,1 lub 0,2 rad zadawałem $\psi_0=0{,}010-a_0/\sqrt{2}$ oraz $\theta_0=0{,}139-a_0/\sqrt{2}$. Po 2,6 s sprawdzałem, czy długość wektora odchyleń obu przegubów od zadanej pozycji początkowej nie przekracza 0,0005 rad. Wielkość $a_0$ opisuje zmianę położeń przegubów. Rzeczywisty kąt między osią kamery a kierunkiem do znacznika wyznaczałem oddzielnie.

Dla odchylenia 0,2 rad każda ze zmian kąta wynosiła około 0,1414 rad, ponieważ długość wektora o dwóch takich składowych jest równa 0,2 rad. Zmniejszając obie składowe do połowy, otrzymałem drugi warunek, 0,1 rad. Przyjąłem takie same wartości jak w badaniu odpowiedzi pojedynczych przegubów, lecz w centrowaniu dotyczą one długości wektora. Dzięki dwóm położeniom można sprawdzić, czy skutek wyboru klatki powtarza się po zmianie zakresu ruchu.

Fazy 15 i 75 ms wybrałem po pilotażu, aby porównać wcześniejszą i późniejszą część cyklu obsługi o długości 100 ms. Oba terminy leżą wewnątrz cyklu. Przyjęta różnica 60 ms odpowiada prawie dwóm nominalnym odstępom między zdjęciami. W końcowej części ruchu może to przesunąć chwilę zdjęcia z jednej strony granicy tolerancji na drugą. W każdym bloku sprawdzałem fazę zarejestrowaną przez program.

### 5.2. Czas centrowania i błąd końcowy

Próg 4 px był nastawą roboczą programu. Jest to 1/320 szerokości obrazu i około 3,61 mrad dla rzutu środka kuli. Zachowałem ten sam promień w obu położeniach początkowych, aby końcowe wymaganie było jednakowe. Nie miałem zewnętrznej specyfikacji narzucającej dokładnie tę granicę. W podrozdziale 9.5 sprawdzam wrażliwość wyniku na wybór tolerancji przy ocenie zapisanych ruchów. W pierwszych czterech seriach czas potwierdzenia dobrałem równy okresowi decyzji, żeby odróżnić chwilowe przejście przez środek kadru od pozostania w paśmie do następnej możliwości korekty.

Przy ocenie czasu centrowania korzystałem ze wszystkich odebranych klatek, również tych pominiętych przez sterownik. Szukałem pierwszego odcinka trwającego co najmniej 1,8 s, w którym odchylenie na każdej klatce wynosiło najwyżej 4 px. Brak detekcji lub przerwa dłuższa niż dwa okresy kamery (2/30 s) przerywały odliczanie. Czas centrowania liczyłem od początku pierwszej decyzji do pierwszej klatki takiego odcinka. Nie doliczałem czasu potwierdzenia. Gdyby w ciągu 12 s nie udało się potwierdzić wejścia, wynik pozostałby nieokreślony.

Drugą miarą był końcowy błąd kątowy, czyli mediana kąta między osią optyczną a kierunkiem do środka kuli w ostatniej sekundzie próby. W pilotażu wyznaczyłem go z geometrii gimbala i odczytów przegubów. W kolejnych seriach wykorzystałem bezpośredni zapis osi z Gazebo (podrozdział 7.2). Porównując wersje sterownika i okresy decyzji, również czas centrowania wyznaczyłem z tego zapisu, aby obie wersje ocenić według wspólnej granicy kątowej.

### 5.3. Porównanie decyzji z obrazem

Dla drugiej decyzji odszukałem ostatni obraz o czasie rejestracji nie późniejszym niż początek decyzji i pierwszy obraz późniejszy. Jeśli na obu odchylenie przekraczało 4 px, a sterownik na podstawie wybranej klatki pozostawił zadane kąty bez zmian, sprawdzałem, czy wydał polecenie w kolejnym cyklu. Taki przebieg nazywam odroczeniem korekty. W sytuacji odwrotnej sprawdzałem, czy po wysłaniu polecenia znacznik opuścił pasmo.

Obie klatki kontrolne musiały zawierać wynik detekcji i dzieliły je najwyżej dwa okresy kamery. Jeśli wskazania na tych klatkach znajdowały się po przeciwnych stronach progu, ocenę pozostawiałem nierozstrzygniętą. Sąsiednie klatki przybliżają położenie w chwili decyzji. Obraz wykonany później służy wyłącznie do analizy przebiegu.

### 5.4. Kolejność doświadczeń

W pilotażu wykonałem 18 prób. Na ich podstawie sformułowałem przewidywania, które sprawdziłem w 36 nowych próbach serii głównej. W kolejnych 12 próbach porównałem dwa kierunki rozpoczęcia ruchu, a w następnych 12 dwie wersje programu. Później wykonałem 18 dodatkowych prób z trzema okresami decyzji. W każdej serii jeden blok oznacza osobne uruchomienie Gazebo. Każdy warunek występuje raz w każdym z trzech bloków. Kilkaset klatek tej samej próby opisuje jeden przebieg ruchu.

![Kolejność pomiarów i zakres poszczególnych serii](schematy/doswiadczenia.svg)

Rys. 7. Kolejność doświadczeń przed zmianą okresu decyzji. W badaniu przegubów uwzględniłem po 12 obrotów dla każdego z dwóch czasów rampy. Cztery środkowe etapy obejmują łącznie 78 prób centrowania. W kontroli jednoosiowej obraz służył tylko do obserwacji. Źródło własne.

Tabela 5. Plan prób centrowania i podstawowa miara czasu. Źródło własne.

| Seria | Warunki w jednym bloku | Liczba prób | Początek pobytu w paśmie |
|---|---|---|---|
| Pilotaż | Dwa odchylenia i trzy reguły wieku, faza swobodna | 3 × 6 = 18 | Z obrazów |
| Główna | Dwa odchylenia, trzy reguły wieku i dwie fazy | 3 × 12 = 36 | Z obrazów, dodatkowo z osi |
| Weryfikacja | Dwie strony startu, dwie reguły wieku, faza 15 ms | 3 × 4 = 12 | Z obrazów, dodatkowo z osi |
| Wersje A i B | Dwie wersje, dwie reguły wieku, faza 75 ms | 3 × 4 = 12 | Z osi, dodatkowo z obrazów |
| Okres decyzji | Trzy okresy, dwie reguły wieku, faza 15 ms | 3 × 6 = 18 | Z osi, dodatkowo z obrazów |

### 5.5. Porównania w obrębie bloku

Dla danego odchylenia i fazy w każdym bloku serii głównej porównuję trzy czasy. Od czasu dla minimum 200 ms i osobno dla 300 ms odejmuję czas dla najnowszej klatki. Dodatnia różnica oznacza dłuższe centrowanie. Oba porównania mają wspólne odniesienie.

Podaję trzy różnice i ich medianę, czyli środkową wartość po uporządkowaniu. Przy dużej rozbieżności sprawdzam dziennik decyzji, czas zdjęcia i przerwy w rejestracji. Nie odrzucam prób na podstawie uzyskanego czasu.

Przy okresie 1,8 s siódma decyzja wypada po 10,8 s. Do końca próby pozostaje 1,2 s. Wejścia dopiero w tej chwili nie można już potwierdzić przez 1,8 s.

## 6. Pilotaż wpływu wieku obrazu na centrowanie znacznika

### 6.1. Przebieg pilotażu

W każdym bloku wykonałem sześć prób, po jednej dla każdej kombinacji dwóch odchyleń początkowych i trzech reguł wyboru zdjęcia. Między blokami zmieniałem cyklicznie kolejność prób. Obserwacja trwała 12 s czasu symulacji i obejmowała siedem decyzji. W pilotażu nie ustalałem fazy pierwszej decyzji względem cyklu programu obsługującego przeguby.

W tabeli 6 podaję końcowy błąd w obrazie jako medianę odległości od punktu zadanego na klatkach z ostatniej sekundy próby. Odpowiadające mu [wyniki kątowe](opoznienia/seria_01/warunki.csv) pochodzą z odczytów przegubów.

### 6.2. Wyniki pilotażu

W 18 próbach zarejestrowałem 126 decyzji i 6434 klatki w oknach obserwacji. Na każdej odebranej klatce detektor znalazł znacznik. Wiek najnowszego dostępnego obrazu wynosił od 17 do 49 ms. Dla minimalnego wieku 200 ms uzyskałem od 201 do 232 ms, a dla 300 ms od 300 do 329 ms. Zakresy nie pokrywały się. Przed pierwszym ruchem przy każdym odchyleniu początkowym wynik detekcji był zbliżony we wszystkich wariantach wieku, odpowiednio około 114 i 230 px.

Tabela 6. Wyniki 18 prób pilotażowych w zamkniętej pętli. Źródło własne.

| Odchylenie [rad] | Wybór obrazu | Mediana czasu [s] | Zakres czasu [s] | Mediana liczby poleceń | Mediana końcowego błędu [px] |
|---|---|---:|---:|---:|---:|
| 0,1 | najnowszy | 1,511 | 1,505–1,532 | 1 | 2,33 |
| 0,1 | ≥ 200 ms | 1,544 | 1,505–1,578 | 1 | 2,33 |
| 0,1 | ≥ 300 ms | 4,911 | 4,744–6,744 | 3 | 0,56 |
| 0,2 | najnowszy | 2,368 | 2,333–2,398 | 2 | 0,06 |
| 0,2 | ≥ 200 ms | 4,143 | 4,120–4,166 | 2 | 0,15 |
| 0,2 | ≥ 300 ms | 4,976 | 4,963–5,071 | 3 | 0,73 |

![Błąd na kolejnych obrazach dla sześciu warunków doświadczenia](opoznienia/seria_01/przebiegi.png)

Rys. 8. Błąd centrowania na bieżących klatkach. Każda linia przedstawia jedną próbę. Zielone pole oznacza pasmo tolerancji. Skala pionowa jest liniowa do 4 px i logarytmiczna powyżej tej wartości. Źródło własne.

Przy odchyleniu 0,2 rad i minimalnym wieku 200 ms we wszystkich trzech blokach sterownik pominął korektę przy drugiej decyzji. W próbie 2 pierwszego bloku wybrał zdjęcie sprzed 231 ms, na którym odchylenie wynosiło 3,24 px. Na klatkach tuż przed decyzją i tuż po niej wynosiło już 5,67 i 5,70 px. Drugie polecenie pojawiło się dopiero w następnym cyklu. Liczba poleceń była taka sama jak przy najnowszym obrazie, a różnica median czasu centrowania wyniosła 1,775 s.

Przy odchyleniu 0,1 rad i minimalnym wieku 300 ms we wszystkich trzech blokach sterownik zlecił ruch, chociaż na obu klatkach kontrolnych znacznik mieścił się już w paśmie. Kamera ponownie wyszła poza pasmo. Ostatecznie ustawiła się dokładniej niż przy najnowszym obrazie, ale potrzebowała na to więcej czasu.

Przy odchyleniu 0,2 rad i tym samym minimalnym wieku także klatki kontrolne wskazywały potrzebę korekty. Różniła się jej wielkość. W pierwszym bloku odchylenie na wybranym zdjęciu wynosiło 17,97 px, a na klatkach kontrolnych około 5,6 px.

### 6.3. Wpływ przerw w rejestracji obrazu

We wszystkich 18 próbach po potwierdzonym wejściu znacznik pozostał w paśmie do końca obserwacji. W jednej z prób przy odchyleniu 0,1 rad i minimalnym wieku 300 ms potwierdzanie przerwała luka w zapisie. Gdy dopuściłem odstęp do 100 ms, wyznaczony czas zmalał z 6,744 do 4,533 s, a mediana tego wariantu z 4,911 do 4,744 s. W pozostałych 17 próbach wynik się nie zmienił. W tabeli 6 pozostawiłem pierwotne kryterium ciągłości zapisu.

W ostatniej sekundzie prób środek wykrytego obszaru pozostawał oddalony od rzutu środka kuli o około 0,65 do 0,81 px. Przed oceną drobnych różnic w końcowym ustawieniu kamery należało więc sprawdzić, skąd bierze się to przesunięcie.

W serii głównej dodałem bezpośredni zapis orientacji kamery. Pozwolił on sprawdzić, czy późniejsze wejście do pasma widać również w przebiegu kąta, gdy między zdjęciami występuje przerwa.

[Dane, procedura i skrypty analizy](opoznienia/README.md) · [Literatura](Literatura.md)

## 7. Wiek obrazu i faza pierwszej decyzji w serii głównej

### 7.1. Plan doświadczenia

W [planie doświadczenia](faza/Protokol.md) przed rozpoczęciem serii zapisałem dwa przewidywania wynikające z pilotażu. Przy odchyleniu 0,2 rad i minimalnym wieku 200 ms spodziewałem się odroczenia korekty. Przy 0,1 rad i 300 ms oczekiwałem dodatkowego ruchu, mimo że znacznik znalazł się już w paśmie. Sprawdziłem, czy oba zjawiska powtórzą się po zmianie fazy pierwszej decyzji.

Pierwszą decyzję zaplanowałem na 15 albo 75 ms po sprawdzeniu poleceń przez program obsługujący przeguby. Przy okresie 100 ms do następnego sprawdzenia pozostawało odpowiednio 85 albo 25 ms. Różnica 60 ms mogła przesądzić o tym, czy zdjęcie pokaże kamerę jeszcze w ruchu. Nie sterowałem osobno zegarem kamery.

Każde z trzech uruchomień Gazebo stanowiło jeden blok. W każdym bloku wykonałem w losowej kolejności wszystkie 12 kombinacji dwóch faz, dwóch odchyleń i trzech reguł wyboru klatki. Zgodnie z zasadą [blokowania i losowania kolejności doświadczeń](https://www.itl.nist.gov/div898/handbook/pri/section3/pri332.htm) porównywałem próby wykonane w tym samym uruchomieniu, przy tej samej fazie i tym samym odchyleniu. Od czasu uzyskanego dla starszej klatki odejmowałem czas dla najnowszej. Do tych porównań nie włączałem prób pilotażowych.

Nominalnym odchyleniom 0,1 i 0,2 rad w przestrzeni przegubów odpowiadały początkowe odchylenia osi optycznej wynoszące około 102,06 i 203,74 mrad.

### 7.2. Pomiar kierunku osi kamery w Gazebo

Dodałem do symulatora wtyczkę, która co 5 ms [po kroku symulacji](https://gazebosim.org/api/sim/8/createsystemplugins.html) odczytuje położenie i orientację encji sensora za pomocą [worldPose](https://gazebosim.org/api/sim/8/namespacegz_1_1sim.html). Rejestruję pozycję środka kamery oraz kierunek jej lokalnej osi X wyrażone w świecie. Wektor ten odpowiada osi Z w [konwencji ramki optycznej ROS](https://github.com/ros-infrastructure/rep/blob/master/rep-0103.rst). W ten sposób mogę sprawdzić kierunek obserwacji bez korzystania z wyniku detekcji. Oba odczyty nadal dotyczą jednego modelu symulacyjnego.

Niech $a$ oznacza jednostkowy kierunek patrzenia kamery, $C$ jej środek, a $P$ środek znacznika. Błąd kątowy w chwili pomiaru obliczam jako

$$
\alpha=\operatorname{atan2}(\lVert a\times(P-C)\rVert, a\cdot(P-C)).
$$

Do obliczenia czasu centrowania z pomiaru osi stosuję warunek $\alpha\leq\arctan(4/1108{,}7654)$ oraz ten sam czas potwierdzenia 1,8 s co w analizie obrazów. Odstępy między próbkami orientacji wynoszą 5 ms. Różnice względem wyniku z obrazu mogą więc wynikać zarówno z przyjętego punktu odniesienia, jak i z innych chwil próbkowania.

Oddzielnie porównuję kierunek z Gazebo z kierunkiem wyznaczonym z odczytów przegubów. Kąty przegubów interpoluję liniowo do chwil pomiaru sensora. Przy powtórzeniu znacznika czasu pozostawiam pierwszy odczyt. Podczas ruchu nawet niewielka różnica chwil pomiaru może wpłynąć na wynik porównania. Dlatego osobno oceniam początkowe 1,8 s próby i ostatnią sekundę.

W pierwszych 1,8 s próby największa różnica między kierunkami wyniosła 0,545 mrad. W ostatniej sekundzie żadnej próby nie przekroczyła 0,003 mrad. Oba sposoby wyznaczania osi dały więc zbliżone wyniki po zatrzymaniu kamery. Podczas ruchu nawet niewielkie przesunięcie czasowe między pomiarami mogło zmienić wynik porównania.

### 7.3. Od zdjęcia do wyniku jednej pary prób

Przebieg opisany we wstępie można odtworzyć z [dziennika decyzji pierwszego bloku](faza/seria_01/decyzje_1.csv). W próbach 1 i 4 nominalne odchylenie wynosiło 0,2 rad, a faza 15 ms. W próbie 4 program pobierał najnowszy dostępny obraz. W próbie 1 pomijał zdjęcia młodsze niż 200 ms. Kolejność numerów wynika z losowania. W tabeli 7 najpierw podaję próbę odniesienia.

Tabela 7. Druga decyzja i czas centrowania w dwóch próbach pierwszego bloku. Źródło własne.

| Wielkość | Próba 4, najnowsza klatka | Próba 1, minimum 200 ms |
|---|---:|---:|
| Pierwsza decyzja na zegarze symulacji [ms] | 49 415 | 4916 |
| Druga decyzja na tym samym zegarze [ms] | 51 215 | 6716 |
| Czas wybranego zdjęcia na tym zegarze [ms] | 51 184 | 6502 |
| Wiek wybranego zdjęcia [ms] | 31 | 214 |
| Odchylenie na tym zdjęciu [px] | 5,54 | 1,70 |
| Wynik drugiej decyzji | wysłano polecenie | bez polecenia |
| Decyzja z drugim poleceniem od początku próby [s] | 1,800 | 3,600 |
| Początek potwierdzonego pobytu z obrazów [s] | 2,396 | 4,193 |
| Pierwsze wejście osi do pasma [s] | 1,572 | 1,571 |
| Ostatnie wejście osi do pasma [s] | 2,572 | 4,366 |

W próbie 1 od chwili rejestracji zdjęcia do chwili drugiej decyzji upłynęło 6716 − 6502 = 214 ms. Program zapisał na tej klatce składowe odchylenia równe w przybliżeniu −1,46981 i −0,85182 px. Z twierdzenia Pitagorasa otrzymuję

$$
\rho=\sqrt{(-1{,}46981)^2+(-0{,}85182)^2}\simeq 1{,}70\ \mathrm{px}.
$$

Obie składowe były ujemne, więc środek znacznika znajdował się na lewo i powyżej punktu zadanego. Wynik mieścił się w promieniu 4 px. Na zdjęciach z chwil 6700 i 6733 ms obie składowe były już dodatnie, a odległości wynosiły 5,60 i 5,63 px. Jedno z tych zdjęć powstało 16 ms przed decyzją, drugie 17 ms po niej. Na ich podstawie mogłem ocenić sytuację po zakończeniu próby. Program w chwili decyzji nie znał jeszcze drugiego zdjęcia.

Pierwsza klatka rozpoczynająca dostatecznie długi pobyt w paśmie miała znacznik czasu 9109 ms. Po odjęciu czasu pierwszej decyzji otrzymuję 9109 − 4916 = 4193 ms. Potwierdzenie wymagało 56 kolejnych obrazów łącznie z pierwszym. Ostatni z nich wykonano po 6,008 s od początku próby. Jako wynik zapisuję 4,193 s, czyli chwilę wejścia.

W próbie 4 odchylenie wynosiło 5,54 px. Program zlecił ruch już przy drugiej decyzji. Różnica wieku obrazów w parze wyniosła 214 − 31 = 183 ms. Różnica czasów centrowania z obrazów wyniosła 4,193 − 2,396 = 1,797 s. Oś kamery po raz pierwszy weszła do pasma po 1,572 i 1,571 s. Różnica 1 ms jest mniejsza od odstępu próbkowania osi wynoszącego 5 ms. W obu próbach od pierwszej do ostatniej próbki w tym przejściu minęło tylko 65 ms. Dopiero przy powrocie do pasma, po którym oś pozostała w nim do końca próby, różnica wyniosła 4,366 − 2,572 = 1,794 s. Zbliżoną wartość uzyskałem z obrazów.

### 7.4. Wyniki serii głównej

W 36 próbach zapisałem 252 decyzje i 12 941 klatek. Detektor znalazł znacznik na każdej z nich. W ciągu 300 ms przed pierwszą decyzją odchylenie w obrazie pozostawało stałe na wszystkich 8 lub 9 klatkach danej próby. Każda próba zakończyła się potwierdzonym wejściem do pasma bez późniejszego wyjścia.

W wariancie minimum 300 ms pierwsze wybrane zdjęcie mogło poprzedzać całe okno kontroli postoju. Dlatego po zakończeniu badań porównałem obie współrzędne na tym zdjęciu ze współrzędnymi na wszystkich zdjęciach z ostatnich 300 ms przed decyzją. W 12 próbach wiek pierwszej klatki wynosił od 307 do 326 ms. W każdej próbie oba wskazania były identyczne z odczytami z okna kontroli. Porównanie dotyczy wyników detekcji. Pełnych obrazów z tych prób nie zachowałem.

Zmierzona faza wynosiła od 15 do 21 ms albo od 73 do 80 ms. Żadna próba nie wymagała oznaczenia odchyłki fazy powyżej 10 ms. Od pierwszej do drugiej decyzji upływało od 1800 do 1806 ms. Wiek obrazu we wszystkich decyzjach wynosił od 18 do 74 ms dla najnowszej klatki, od 201 do 265 ms dla minimum 200 ms oraz od 300 do 332 ms dla minimum 300 ms. Przy drugiej decyzji odczyt kątów przegubów miał od 1 do 11 ms.

Tabela 8. Czas centrowania i mediany różnic wewnątrz bloków serii głównej. Źródło własne.

| Odchylenie [rad] | Faza [ms] | Najnowszy [s] | ≥ 200 ms [s] | ≥ 300 ms [s] | Zmiana dla 200 ms [s] | Zmiana dla 300 ms [s] |
|---|---:|---:|---:|---:|---:|---:|
| 0,1 | 15 | 1,584 | 1,571 | 4,733 | +0,002 | +3,148 |
| 0,1 | 75 | 1,511 | 1,495 | 4,264 | −0,024 | +1,349 |
| 0,2 | 15 | 2,396 | 4,194 | 5,103 | +1,797 | +2,707 |
| 0,2 | 75 | 2,335 | 4,133 | 4,808 | +1,799 | +2,474 |

W tabeli 8 trzy środkowe kolumny zawierają mediany czasów, a dwie ostatnie mediany różnic obliczonych w blokach. Przykładowo dla 0,1 rad, fazy 75 ms i minimum 200 ms różnice wyniosły −1,567, +0,022 i −0,024 s. Ich mediana wynosi −0,024 s, choć po odjęciu czasów z tabeli otrzymuje się 1,495 − 1,511 = −0,016 s. Wszystkie 24 różnice podaję w załączniku B.

Dla każdego warunku wyznaczyłem również medianę trzech końcowych błędów kątowych z odczytu sensora w Gazebo. Każda próba ma taką samą wagę niezależnie od liczby zapisanych próbek.

Tabela 9. Końcowy błąd kątowy osi kamery w serii głównej. Źródło własne.

| Odchylenie [rad] | Faza [ms] | Najnowszy [mrad] | ≥ 200 ms [mrad] | ≥ 300 ms [mrad] |
|---:|---:|---:|---:|---:|
| 0,1 | 15 | 2,822 | 2,823 | 1,248 |
| 0,1 | 75 | 2,822 | 2,823 | 0,777 |
| 0,2 | 15 | 0,635 | 0,558 | 1,795 |
| 0,2 | 75 | 0,595 | 0,558 | 0,847 |

![Czas centrowania i obrót kamery od chwili rejestracji zdjęcia do drugiej decyzji](faza/seria_01/fazy.png)

Rys. 9. Pełne punkty przedstawiają kolejne bloki od lewej do prawej, a poziome linie ich mediany. Puste punkty wskazują zmianę wyniku po dopuszczeniu luk do 100 ms. Źródło własne.

W sześciu parach dla 0,2 rad rzeczywista różnica wieku między klatką w wariancie minimum 200 ms a najnowszą klatką przy drugiej decyzji wynosiła od 163 do 185 ms. W każdej z sześciu prób ze starszym obrazem detektor wskazał na wybranej klatce odchylenie nieprzekraczające 4 px. Na obu zdjęciach sąsiadujących z drugą decyzją odchylenie przekraczało już 4 px. Sterownik odłożył korektę do trzeciej decyzji. W porównaniu z najnowszym obrazem czas centrowania wzrósł o 1,783 do 1,800 s przy fazie 15 ms oraz o 1,795 do 1,800 s przy fazie 75 ms. Przy odchyleniu 0,1 rad i tym samym minimalnym wieku we wszystkich sześciu próbach wystarczyło pierwsze polecenie.

Przy odchyleniu 0,2 rad i minimalnym wieku 300 ms w pięciu próbach sterownik wydał trzy polecenia, a w próbie 6 pierwszego bloku cztery. Względem najnowszego obrazu czas wzrósł o 2,618 do 3,595 s przy fazie 15 ms i o 2,473 do 2,724 s przy fazie 75 ms.

Drugie przewidywanie z pilotażu potwierdziło się w pięciu z sześciu prób. Przy 0,1 rad i minimum 300 ms sterownik zlecił ruch mimo obecności znacznika w paśmie we wszystkich trzech próbach przy fazie 15 ms i w dwóch przy 75 ms. W tej ostatniej grupie czas centrowania wynosił od 1,491 do 4,411 s. Do porównania na rys. 10 wybrałem dwie próby, w których wiek zdjęcia przy drugiej decyzji był identyczny i wynosił 314 ms.

![Przykład dwóch różnych decyzji dla klatek w jednakowym wieku](faza/seria_01/prog.png)

Rys. 10. Przykład wybrany po analizie wyników. Po lewej przebiegi wokół drugiej decyzji. Po prawej wartości użyte do porównania z progiem. Źródło własne.

W próbie 9 bloku 2 od początku próby do wykonania zdjęcia upłynęło 1491 ms, a do drugiej decyzji 1805 ms. W próbie 5 bloku 3 czasy te wyniosły 1492 i 1806 ms. Wiek zdjęć był taki sam, ale w ciągu tych 314 ms oś kamery obróciła się odpowiednio o 5,48 i 5,63 mrad. Na wybranych zdjęciach detektor wskazał 3,822 oraz 4,002 px. Na klatkach kontrolnych w obu próbach wskazania były już zbliżone i wynosiły około 2,29 i 2,32 px.

W pierwszej próbie wystarczyło jedno polecenie, w drugiej program wysłał trzy. Czasy centrowania wyniosły 1,491 i 4,264 s. W drugim przypadku wynik przekroczył próg zaledwie o 0,002 px. Jest to różnica liczb porównywanych przez program. Nie wyznacza ona dokładności detektora. Na podstawie tych dwóch prób nie da się ustalić, jaka część różnicy wskazań wynikała z przesunięcia chwili rozpoczęcia ruchu.

### 7.5. Wrażliwość wyniku i ograniczenia

Dopuszczenie przerw do 100 ms zmieniło czas w trzech z 36 prób. W bloku 1 w próbie 12 wynik zmalał z 3,062 do 1,511 s. Dla tej samej próby z ciągłego zapisu kierunku sensora otrzymałem 1,486 s przy granicy kątowej odpowiadającej 4 px. Wynik podstawowy uwzględnia brak ciągłości obserwacji. Z tego powodu nie interpretuję go jako czasu samego ruchu. Pozostałe zmiany wyniosły 0,330 i 0,891 s. Żadna nie dotyczyła porównania 0,2 rad i 200 ms z najnowszym obrazem. Dla 0,1 rad przy fazie 75 ms pojedyncza luka w wariancie odniesienia wpłynęła na różnice sparowane. Nie ma podstaw do wnioskowania o przyspieszeniu centrowania na podstawie ujemnej wartości −0,024 s.

### 7.6. Pierwsze i ostatnie wejście w pasmo kątowe

Okres decyzji i wymagany czas potwierdzenia wynosiły po 1,8 s. Po zakończeniu pomiarów sprawdziłem, czy zbliżona do tej wartości różnica czasu utrzyma się po usunięciu warunku potwierdzenia. Wykorzystałem zapis osi kamery, w którym próbki dzieliło 5 ms. Zachowałem granicę kątową odpowiadającą 4 px.

Dla każdej próby wyznaczyłem pierwszą próbkę w paśmie oraz początek ostatniego odcinka, na którym oś pozostawała w paśmie do końca dwunastosekundowej obserwacji. Drugą chwilę można wyznaczyć dopiero po zakończeniu próby. Obie porównałem z wcześniej obliczonym czasem wejścia potwierdzonego przez 1,8 s. Tej dodatkowej oceny nie uwzględniałem w pierwotnym planie.

![Pierwsze i ostatnie wejście osi kamery w pasmo dla odchylenia 0,2 rad](dyskusja/wejscia.png)

Rys. 11. Punkt pusty oznacza pierwsze wejście, pełny ostatnie wejście w tej samej próbie. Odcinek łączy dwie chwile pomiaru. Przez część tego czasu oś znajdowała się poza pasmem. Źródło własne.

W pierwszym bloku przy fazie 15 ms oś po raz pierwszy znalazła się w paśmie po 1,572 s dla najnowszej klatki i po 1,571 s dla minimum 200 ms. W obu próbach pierwszy i ostatni odczyt tego krótkiego pobytu dzieliło 65 ms. Następnie oś opuściła pasmo. Powróciła do niego odpowiednio po 2,572 i 4,366 s od początku próby. Różnica wyniosła 1,794 s.

W sześciu parach z rys. 11 różnice czasu pierwszego wejścia mieściły się między −2 a +5 ms, czyli w granicach jednego odstępu próbkowania. Dla ostatniego wejścia otrzymałem od 1,790 do 1,800 s. W każdej z 36 prób serii głównej czas ostatniego wejścia był równy czasowi wyznaczonemu z osi przy wymaganym potwierdzeniu przez 1,8 s. Wybór starszej klatki wydłużył tu powrót do pasma po jego opuszczeniu. Pierwsze przejście przez pasmo nastąpiło jeszcze przed drugą decyzją.

### 7.7. Sprawdzenie wpływu kształtu znacznika

Po zakończeniu serii sprawdziłem dodatkowo, czy rozbieżność między detekcją a rzutem środka znacznika da się wyjaśnić perspektywicznym odwzorowaniem kuli. Dla każdej próbki położenia przegubów z ostatniej sekundy próby obliczyłem rzut środka kuli i środek idealnej elipsy według zależności z podrozdziału 2.6. Największa odległość między tymi punktami we wszystkich 36 próbach wyniosła 0,0019 px po zaokrągleniu. Następnie dla każdej próby obliczyłem osobno mediany obu współrzędnych projekcji oraz detekcji i wyznaczyłem odległość między tak otrzymanymi punktami.

Tabela 10. Rozbieżność położenia środka znacznika w ostatniej sekundzie 36 prób. Źródło własne.

| Punkt odniesienia | Najmniejsza rozbieżność [px] | Największa rozbieżność [px] |
|---|---:|---:|
| Rzut środka kuli | 0,691 | 0,808 |
| Środek idealnej elipsy | 0,692 | 0,810 |

W położeniu początkowym testu projekcji uwzględnienie kształtu znacznika zmniejszyło rozbieżność o około 0,078 px. Po wycentrowaniu wpływ tej poprawki jest zbyt mały, aby wyjaśnić obserwowaną różnicę. Do sprawdzenia pozostają między innymi sposób przypisania współrzędnych środkom pikseli i przebieg krawędzi po wydzieleniu barwy. W rozdziale 8 sprawdzam pierwszą z tych możliwości na nieruchomej kamerze. [Skrypt obliczeniowy](teoria/geometria.py) korzysta z zarejestrowanych stanów przegubów i obrazów.

[Protokół](faza/Protokol.md) · [Dane, definicje miar i odtworzenie](faza/README.md)

## 8. Weryfikacja pomiaru położenia i czasu centrowania

### 8.1. Początek układu współrzędnych obrazu

Odległość między detekcją a rzutem środka kuli z tabeli 10 nie mówi, w którą stronę przesunięty był wynik. Dlatego sprawdziłem obie składowe różnicy. W ostatniej sekundzie 36 prób mediana wyniosła −0,510 px w poziomie i −0,553 px w pionie. Przesunięcie o blisko pół piksela w obu osiach nasunęło pytanie, od którego miejsca liczone są współrzędne obrazu.

Środkowe kolumny obrazu o szerokości 1280 px mają indeksy 639 i 640. Środek kadru leży między nimi, więc w układzie indeksów jego współrzędna wynosi 639,5. Jeśli zacznę mierzyć od lewej krawędzi obrazu, do środka pierwszej kolumny muszę doliczyć pół piksela. Ten sam punkt ma wtedy współrzędną 640. Dla 720 wierszy otrzymuję odpowiednio 359,5 i 360. W obu układach współrzędna pionowa rośnie w dół.

![Dwie współrzędne tego samego środka obrazu](schematy/piksele.svg)

Rys. 12. Cztery środkowe kolumny obrazu o szerokości 1280 px. Pionowa linia wyznacza środek kadru. Górny i dolny opis odnoszą się do tych samych punktów. Źródło własne.

Funkcja wyznaczająca środek obszaru w [bibliotece OpenCV](https://github.com/opencv/opencv/blob/4.6.0/modules/imgproc/src/connectedcomponents.cpp#L140-L156) uśrednia indeksy kolumn i wierszy. Sprawdziłem to na maskach kwadratów o bokach 10, 11 i 64 pikseli. W każdym przypadku wynik odpowiadał średniej arytmetycznej skrajnych indeksów. Przykład drugiego sposobu liczenia współrzędnych podaje [specyfikacja języka GLSL](https://github.com/KhronosGroup/GLSL/blob/main/chapters/variables.adoc) w opisie domyślnego położenia środków pikseli w oknie. Aby ustalić, jakie wartości otrzymuję na wyjściu symulatora, wykonałem osobny pomiar.

W pustej scenie Gazebo ustawiłem nieruchomą kamerę. Na jej osi optycznej, w odległości 5 m, umieściłem kolejno kwadratową płytkę o boku 0,30 m i kulę o promieniu 0,12 m. Dla każdego obiektu zapisałem pięć kolejnych obrazów. Detektor używany do centrowania na wszystkich dziesięciu klatkach zwrócił $(639{,}5,\ 359{,}5)$ px. W komunikacie CameraInfo punkt główny miał współrzędne $(640,\ 360)$ px. Odległość między tymi parami liczb wynosi

$$
\sqrt{0{,}5^2+0{,}5^2}=0{,}7071\ \mathrm{px}.
$$

Taką samą różnicę uzyskałem dla dwóch kształtów przy nieruchomej kamerze, bez korzystania z odczytów przegubów. Przed serią weryfikacyjną przyjąłem więc przeliczenie $u'=\hat u+0{,}5$ i $v'=\hat v+0{,}5$. Dotyczy ono sposobu zapisu współrzędnych na tym stanowisku. Dla innej kamery należałoby najpierw ustalić, w jakim układzie wyznaczono punkt główny.

### 8.2. Rozpoczęcie ruchu po przeciwnej stronie znacznika

W serii głównej przy 0,2 rad i minimum 200 ms sterownik sześciokrotnie odroczył drugie polecenie. Każdy ruch rozpoczynał się po tej samej stronie znacznika. W weryfikacji powtórzyłem to ustawienie i dodałem drugie, w którym zmieniłem znaki obu odchyleń przegubów.

We wzorach z podrozdziału 5.1 przyjąłem $a_0=+0{,}2$ rad dla dotychczasowego kierunku i $a_0=-0{,}2$ rad dla przeciwnego. Kąt między osią kamery a kierunkiem do znacznika wynosił na początku odpowiednio 203,74 i 202,89 mrad. Symetryczne zmiany położeń przegubów dały zatem nieco inne odchylenia optyczne.

Pierwsze uruchomienie zakończyło się podczas inicjalizacji połączeń ROS 2, zanim program podjął pierwszą decyzję. [Kompletny zapis](weryfikacja/README.md) obejmuje trzy kolejne uruchomienia Gazebo. W każdym wykonałem w losowej kolejności cztery próby. Dla obu kierunków porównałem najnowszą klatkę z klatką w wieku co najmniej 200 ms. Przy zadanej fazie 15 ms zmierzyłem od 14 do 18 ms. Wiek zdjęć we wszystkich decyzjach wynosił odpowiednio od 20 do 56 ms i od 200 do 232 ms.

Sterownik działał tak samo jak w serii głównej. Przeliczenie współrzędnych o pół piksela zastosowałem dopiero przy analizie zapisu.

### 8.3. Porównanie pomiaru z geometrią

W każdej próbie porównałem dwa okresy postoju, ostatnie 300 ms przed pierwszą decyzją i ostatnią sekundę obserwacji. Dla każdego okresu obliczyłem osobno mediany współrzędnych środka wykrytego obszaru i środka elipsy wyznaczonego z geometrii. Następnie obliczyłem odległość między tymi punktami. W tabeli 11 podaję mediany odległości z sześciu prób dla każdego kierunku.

Tabela 11. Mediany rozbieżności dla dwóch kierunków startu w weryfikacji. Źródło własne.

| Kierunek startu | Okno pomiaru | Przed przeliczeniem [px] | Po przeliczeniu [px] |
|---|---|---:|---:|
| Dotychczasowy | Przed ruchem | 0,679 | 0,043 |
| Przeciwny | Przed ruchem | 0,739 | 0,032 |
| Dotychczasowy | Ostatnia sekunda | 0,725 | 0,032 |
| Przeciwny | Ostatnia sekunda | 0,750 | 0,047 |

Dla wszystkich 12 prób mediana odległości w ostatniej sekundzie zmalała z 0,736 do 0,041 px. Największa odległość po przeliczeniu wyniosła 0,053 px. Podobną poprawę uzyskałem przed ruchem, ponad 220 px od środka kadru. Zmiana początku układu współrzędnych wyjaśnia zatem większość rozbieżności w obu położeniach.

Wartość 0,041 px opisuje zgodność dwóch sposobów wyznaczania położenia na podstawie wielu próbek. Nie określa dokładności pojedynczej detekcji ani ustawienia osi. W pozostałej różnicy mogą się mieścić skutki odwzorowania krawędzi kuli na siatce pikseli, progowania barwy i uproszczeń modelu geometrycznego. Ich udziału nie rozdzieliłem.

![Porównanie położeń i sparowane czasy centrowania](weryfikacja/seria_02/weryfikacja.png)

Rys. 13. Po lewej odległość między detekcją a środkiem idealnej elipsy przed przeliczeniem współrzędnych i po nim. Poziome kreski oznaczają mediany z 12 prób. Po prawej każda linia łączy dwie próby z tego samego bloku i kierunku startu. Źródło własne.

### 8.4. Czas centrowania i przebieg kolejnego ruchu

Zarejestrowałem 4317 klatek i 84 decyzje. Detektor odnalazł znacznik na każdej klatce. We wszystkich 12 próbach po potwierdzonym wejściu znacznik pozostał w paśmie do końca obserwacji. Dopuszczenie przerw do 100 ms nie zmieniło żadnego z wyznaczonych czasów.

Tabela 12. Czasy i liczba poleceń w sześciu parach weryfikacyjnych. Źródło własne.

| Kierunek startu | Blok | Najnowszy obraz [s] | Minimum 200 ms [s] | Różnica [s] | Liczba poleceń dla starszych zdjęć |
|---|---:|---:|---:|---:|---:|
| Dotychczasowy | 1 | 2,411 | 4,637 | 2,226 | 3 |
| Dotychczasowy | 2 | 2,410 | 4,190 | 1,780 | 2 |
| Dotychczasowy | 3 | 2,394 | 4,639 | 2,245 | 3 |
| Przeciwny | 1 | 2,474 | 4,704 | 2,230 | 3 |
| Przeciwny | 2 | 2,461 | 4,671 | 2,210 | 3 |
| Przeciwny | 3 | 2,476 | 4,259 | 1,783 | 2 |

W każdej parze użycie starszego obrazu wydłużyło czas centrowania. Mediana różnic wyniosła 2,226 s dla dotychczasowego kierunku oraz 2,210 s dla przeciwnego. Sprawdziłem również czas wejścia do pasma kątowego na podstawie orientacji kamery odczytanej z Gazebo. Także według tego kryterium czas wzrósł we wszystkich sześciu parach, o 1,797–2,242 s. Końcowy błąd kątowy z Gazebo mieścił się w zakresie 0,558–0,745 mrad. Dla dotychczasowego kierunku mediany przy najnowszym i starszym obrazie wyniosły odpowiednio 0,635 i 0,608 mrad, a dla przeciwnego 0,717 i 0,713 mrad. Przy trzech parach dla każdego kierunku nie rozstrzygam, czy tak małe różnice końcowe są powtarzalne.

Przy najnowszym obrazie w każdej próbie wystarczyły dwa polecenia. Przy starszym obrazie tylko w dwóch z sześciu prób wystąpiło oczekiwane odroczenie drugiego polecenia. Po jednym takim przypadku zaobserwowałem dla każdej strony startu. Różnice czasu wyniosły 1,780 oraz 1,783 s. W pozostałych czterech próbach drugie polecenie wysłano bez odroczenia, ale następnie potrzebne było jeszcze trzecie. W tych parach czas wzrósł o 2,210–2,245 s.

Po pierwszym bloku porównałem też kierunki wektorów odchylenia. W próbie 4 tego bloku zdjęcie sprzed 232 ms wskazywało przesunięcie $(-3{,}38,\ -2{,}72)$ px. Na klatkach tuż przed decyzją i tuż po niej odczytałem $(3{,}62,\ 4{,}28)$ i $(3{,}64,\ 4{,}32)$ px. Wszystkie trzy odległości przekraczały 4 px, lecz obie składowe zmieniły znak. Przy trzeciej decyzji odległość wynosiła już 9,87 px.

We wszystkich sześciu próbach ze starszym obrazem wektor z wybranej klatki tworzył kąt rozwarty z każdym z dwóch wektorów kontrolnych. Dotyczyło to również dwóch prób z odroczeniem. W nich odległość na wybranym zdjęciu nie przekraczała 4 px, więc sterownik w ogóle nie wykorzystał kierunku wektora do zadania ruchu. Dopiero zestawienie kierunku z wynikiem porównania z progiem pozwala rozróżnić oba przebiegi.

### 8.5. Wpływ przeliczenia współrzędnych na decyzję o korekcie

Po przeliczeniu współrzędnych zmienił się wynik porównania z progiem 4 px w trzech z dwunastu klatek wykorzystanych do drugiej decyzji. We wszystkich trzech przypadkach sterownik korzystał ze starszego obrazu. Dwa wskazania spadły poniżej progu, a jedno wzrosło powyżej niego.

Przeliczenie tych klatek pomija wpływ pierwszego polecenia. Zmiana współrzędnych już na początku próby prowadzi do wyznaczenia innych kątów zadanych. Po obrocie kamery znacznik może więc znaleźć się w innym miejscu kadru. Z tego powodu obie wersje programu porównałem jeszcze w osobnych próbach w zamkniętej pętli (podrozdział 8.6).

[Plan przed pomiarami](weryfikacja/Protokol.md) · [Dane i sposób odtworzenia obliczeń](weryfikacja/README.md)

### 8.6. Porównanie dwóch wersji sterownika w zamkniętej pętli

Do ponownego doświadczenia wybrałem odchylenie +0,2 rad i fazę 75 ms. Właśnie dla tego ustawienia przeliczenie trzech zdjęć z serii głównej zmieniło wynik porównania z progiem. Chciałem sprawdzić, czy po zmianie programu kamera wykona korektę już przy drugiej decyzji.

Wersja A obliczała odchylenie tak jak w rozdziałach 6 do 8. W wersji B do obu współrzędnych środka maski dodałem po 0,5 px i odjąłem współrzędne punktu głównego z CameraInfo. Tak wyznaczony wektor wykorzystywałem od pierwszej decyzji zarówno do sprawdzenia progu, jak i do obliczenia zadanych kątów. Oznaczenia A i B dotyczą tu wyłącznie programu. Masa i momenty bezwładności były stałe.

Przed pomiarami zapisałem [plan porównania](wspolrzedne/Protokol.md). W każdym z trzech uruchomień Gazebo przeprowadziłem cztery próby w losowej kolejności. Dla każdej wersji wybierałem raz najnowszy dostępny obraz, a raz obraz o wieku co najmniej 200 ms. Przed każdą próbą przywracałem początkowe ustawienie kamery. Zmierzone fazy wyniosły od 75 do 81 ms. Do oceny obu wersji przyjąłem wspólne kryterium kątowe z Gazebo. Za czas wejścia uznałem początek pierwszego pobytu w paśmie 3,608 mrad trwającego co najmniej 1,8 s.

Tabela 13. Mediany czasu wejścia i końcowego błędu kątowego z trzech prób. Wiek dotyczy zdjęcia użytego w drugiej decyzji. Źródło własne.

| Wersja | Wybór zdjęcia | Zakres wieku [ms] | Czas [s] | Kąt końcowy [mrad] | Odroczenia |
|---|---|---:|---:|---:|---:|
| A | najnowsze | 42 do 52 | 2,509 | 0,616 | 0/3 |
| B | najnowsze | 27 do 36 | 2,327 | 0,023 | 0/3 |
| A | minimum 200 ms | 210 do 221 | 4,300 | 0,558 | 3/3 |
| B | minimum 200 ms | 227 do 232 | 4,122 | 0,096 | 3/3 |

![Błąd ustawienia osi dla dwóch wersji sterownika i dwóch sposobów wyboru zdjęcia](wspolrzedne/seria_01/porownanie.png)

Rys. 14. Fragment czterech przebiegów z pierwszego bloku. Pionowe linie oznaczają nominalne chwile drugiej i trzeciej decyzji. Punkt na każdej krzywej oznacza początek potwierdzonego pobytu w paśmie. Źródło własne.

Podczas pierwszego obrotu oś na krótko znalazła się w paśmie, po czym je opuściła. W pierwszym bloku przy minimalnym wieku 200 ms program A wykorzystał zdjęcie sprzed 210 ms. Odczytał na nim 3,803 px. Po przeliczeniu tego zdjęcia według reguły B otrzymałem 4,507 px. Tymczasem w osobnej próbie program B wykorzystał zdjęcie sprzed 231 ms, na którym odczytał 3,007 px. Na dwóch klatkach sąsiadujących z chwilą decyzji odległość wynosiła już 5,684 i 5,692 px. Program B odroczył więc korektę tak samo jak A.

We wszystkich sześciu próbach ze starszym obrazem drugie polecenie wysłano dopiero przy trzeciej decyzji, około 3,6 s od rozpoczęcia pomiaru. Przy najnowszym obrazie następowało to około 1,8 s od początku. W każdej próbie program wysłał łącznie dwa polecenia centrowania. W obrębie bloków wybór starszego zdjęcia wydłużał czas w A o 1,788 do 1,793 s, a w B o 1,790 do 1,795 s. Mediany różnic wyniosły odpowiednio 1,793 i 1,795 s.

We wszystkich sześciu parach ostatnie wejście osi w pasmo nastąpiło wcześniej w wersji B. W tych 12 próbach także pokrywało się ono z początkiem pierwszego pobytu trwającego co najmniej 1,8 s. W każdym bloku od wyniku B odjąłem wynik A. Dla najnowszego obrazu mediana różnic czasu wyniosła −182 ms, a końcowego błędu kątowego −0,592 mrad. Dla minimum 200 ms otrzymałem odpowiednio −180 ms i −0,463 mrad. Poszczególne pary zestawiłem w załączniku B.

Różnicę ustawienia kamery widać już przy drugiej decyzji. Kąt odchylenia osi wynosił wtedy od 5,777 do 5,786 mrad w A i od 5,143 do 5,150 mrad w B. W chwili drugiej decyzji oś w wersji B była więc bliżej granicy pasma. Od początku decyzji, w której program wydał drugie polecenie, do wejścia w pasmo upłynęło od 700 do 712 ms w A i od 516 do 526 ms w B. Przy najnowszym obrazie była to druga decyzja, przy starszym trzecia. Krótszy czas do przekroczenia granicy nie dowodzi zmiany dynamiki przegubów.

Oceniając ruch wyłącznie z obrazów, w drugim bloku uzyskałbym dla starszych zdjęć przeciwny wynik. W B odstęp 99 ms między klatkami z chwil 4,807 i 4,906 s przerwał potwierdzanie. Przy dopuszczalnej przerwie 2/30 s czas w B był o 577 ms dłuższy niż w A. Przy dopuszczalnej przerwie 100 ms był o 182 ms krótszy. Z ciągłego zapisu osi otrzymałem w tej parze skrócenie o 180 ms. Ten przykład pokazuje, jak przerwa w obserwacji może zmienić nawet znak porównania dwóch wersji.

Przy drugiej decyzji najnowsza klatka w B była o 15 do 16 ms młodsza niż w A. Przy minimum 200 ms była z kolei o 11 do 21 ms starsza. W żadnym z tych porównań zakresy wieku się nie pokrywały. Mogę więc porównać przebiegi obu wersji programu, ale nie potrafię przypisać całej różnicy wskazań na wybranych klatkach samemu przeliczeniu współrzędnych.

[Próby i opis obliczeń](wspolrzedne/README.md) · [Różnice w parach](wspolrzedne/seria_01/pary.csv)

### 8.7. Wpływ okresu decyzji na czas centrowania

W przykładzie z tabeli 7 różnica czasu była prawie równa okresowi decyzji. Jedno z możliwych wyjaśnień wynika z samej organizacji pomiaru. Jeżeli program ominie jedną okazję do korekty, trzeba czekać do następnej. Pozostaje jednak pytanie, czy po zmianie okresu program nadal ominie tę okazję.

Do dodatkowego porównania wybrałem warunki z tego przykładu. Zachowałem odchylenie +0,2 rad, fazę 15 ms i wersję A programu. Kamera wciąż wykonywała nominalnie 30 zdjęć na sekundę. Zmieniłem czas między decyzjami o jeden cykl obsługi żądań w obie strony. Przy okresach 1,7, 1,8 i 1,9 s między decyzjami mieści się odpowiednio 51, 54 i 57 nominalnych okresów kamery. We wszystkich wariantach decyzja przypada w tej samej części nominalnego cyklu obsługi żądań.

Przy fazie 15 ms do najbliższego sprawdzenia żądań pozostaje około 85 ms. Po dodaniu 1500 ms zadanej trajektorii otrzymuję 1585 ms od pierwszej decyzji. Jest to oszacowanie chwili zakończenia rampy. Przy wymaganym wieku co najmniej 200 ms najpóźniejszy dopuszczalny czas zdjęcia dla drugiej decyzji wynosił nominalnie 1500, 1600 lub 1700 ms od początku próby. Względem szacowanego końca rampy wypadał więc 85 ms wcześniej, 15 ms później albo 115 ms później.

Przed pomiarami zapisałem [plan porównania](okres/Protokol.md). Dla starszych zdjęć przy 1,7 s przewidywałem dodatkowy ruch, przy 1,8 s odroczenie, a przy 1,9 s drugie polecenie bez odroczenia i mniejszą różnicę czasu niż przy 1,8 s. W każdym z trzech nowych uruchomień Gazebo wykonałem sześć prób w losowej kolejności. Dla każdego okresu porównałem najnowszą klatkę z klatką w wieku co najmniej 200 ms. Wszystkie ruchy oceniałem z zapisu osi przy granicy 3,608 mrad oraz niezmienionym wymaganiu pobytu przez 1,8 s. W każdej próbie program podejmował siedem decyzji w ciągu 12 s.

![Czas centrowania osi i różnice w parach przy trzech okresach decyzji](okres/seria_01/okresy.png)

Rys. 15. Każdy wiersz odpowiada dwóm ruchom przy tym samym okresie decyzji w jednym bloku. Po prawej od czasu dla starszej klatki odjąłem czas dla najnowszej. Linia przerywana oznacza różnicę równą jednemu okresowi decyzji. Źródło własne.

Przy 1,7 s na starszych zdjęciach znacznik był jeszcze daleko od środka kadru. Odchylenie wynosiło od 14,69 do 19,65 px. W każdym z trzech bloków program wydał polecenie przy drugiej decyzji, a później jeszcze jedno. Najmniejsza różnica czasu, 0,756 s w pierwszym bloku, wynikała głównie z przebiegu próby odniesienia. Nawet najnowsza dostępna klatka miała wtedy 48 ms. Program odczytał 3,81 px i odłożył poprawkę. Na zdjęciach wokół decyzji było już 4,80 i 5,21 px. W tej próbie oś wróciła do pasma po 4,161 s, a w pozostałych dwóch próbach odniesienia po 2,527 i 2,517 s.

Przy 1,8 s w dwóch blokach program odłożył drugie polecenie przy starszej klatce. Zdjęcia miały 215 i 218 ms, a odchylenia wynosiły 2,15 i 2,22 px. W pierwszym bloku zdjęcie miało 230 ms. Odchylenie 4,16 px przekraczało próg. Program zlecił ruch, po którym przy trzeciej decyzji odczytał 9,66 px i ponownie zmienił położenie zadane.

Przy 1,9 s w każdej próbie wystarczyły dwa polecenia. Starsze zdjęcia pochodziły z chwil od 1671 do 1695 ms po rozpoczęciu próby. Program odczytał na nich od 4,43 do 5,08 px. W każdym bloku różnica czasu była mniejsza niż przy 1,8 s. Przy starszym obrazie końcowy błąd kątowy był jednak większy niż przy najnowszym o 0,532 do 1,140 mrad.

W 18 próbach zapisałem 126 decyzji i 6487 wyników detekcji. Zmierzona faza wynosiła od 14 do 21 ms. Największe odchylenie od zaplanowanego terminu decyzji wyniosło 10 ms. Przy 1,7 s kolejna, ósma decyzja przypadłaby po 11,9 s. Poprzestałem na siedmiu zgodnie z planem. W każdym przypadku przy siódmej decyzji znacznik mieścił się już w paśmie i pozostał w nim do końca obserwacji. We wszystkich próbach czas potwierdzonego wejścia osi pokrywał się z czasem ostatniego wejścia. Po zapisie każdego bloku przy zamykaniu serwera wystąpił błąd Gazebo. Sprawdziłem ciągłość próbek osi co 5 ms w każdym oknie 12 s. [Dzienniki i obliczenia](okres/README.md) obejmują wszystkie trzy bloki.

## 9. Dyskusja wyników

### 9.1. Przyczyna odroczenia drugiego polecenia

Dla odchylenia 0,2 rad w serii głównej sterownik wydawał dwa polecenia zarówno przy najnowszym obrazie, jak i przy minimum 200 ms. Różnił się moment podjęcia decyzji o drugim poleceniu. W pierwszym przypadku przypadała ona po około 1,8 s, w drugim po 3,6 s. Przy odchyleniu 0,1 rad w obu wariantach wystarczało jedno polecenie. Okres programu wyjaśnia wielkość zwłoki po pominięciu korekty. Pozostaje wyjaśnić, dlaczego sterownik ją pominął.

W pierwszej próbie serii głównej, opisanej we wstępie, program obsługujący przeguby sprawdził żądania ruchu 85 ms po rozpoczęciu próby (rys. 4). Gdyby rampa zaczęła się dokładnie wtedy, zakończyłaby się po 1585 ms. Zdjęcie pochodziło z chwili 1586 ms. Różnica 1 ms dotyczy obliczonego terminu zakończenia rampy. Z zapisu osi wynika, że w ciągu 214 ms od wykonania zdjęcia do drugiej decyzji kamera obróciła się jeszcze o 6,44 mrad.

Po zakończeniu badań zestawiłem czas rejestracji każdej z sześciu starszych klatek z zapisem kierunku osi. Przy fazie 15 ms wszystkie trzy zdjęcia wykonano 15 ms po pierwszej próbce w paśmie. W chwilach rejestracji błąd kątowy wynosił od 0,947 do 1,072 mrad. Zarówno odczyt z obrazu, jak i położenie osi wskazywały wtedy na prawidłowe ustawienie. Do chwili decyzji kamera zdążyła opuścić pasmo.

Przy fazie 75 ms zdjęcia powstały od 79 do 83 ms po pierwszej próbce w paśmie. Od pierwszej do ostatniej próbki w trakcie tego przejścia upłynęło 65 ms. W bloku 2 znacznik czasu zdjęcia pokrywał się z pomiarem kąta. Błąd wynosił 4,127 mrad przy granicy 3,608 mrad, a detektor wskazywał 3,81 px przy granicy 4 px. W pozostałych dwóch blokach obie próbki kąta sąsiadujące z chwilą rejestracji przekraczały granicę. Nie interpolowałem kąta między nimi. W tej grupie trzeba więc uwzględnić również sposób obliczania odchylenia na obrazie (podrozdział 9.4).

Część obrotu po wykonaniu zdjęcia można wyjaśnić uchybem nadążania. W rozdziale 4 iloraz uchybu i prędkości zadanej wynosił około 45 ms w środkowej części rampy. Po jej zakończeniu prędkość zadana spada do zera, więc taki iloraz traci sens. W próbach centrowania zapisałem początek każdej decyzji i jej wynik. Brakuje dokładnych chwil publikacji i przyjęcia polecenia oraz przebiegu położenia zadanego. Nie mogę zatem rozdzielić wpływu oczekiwania na początek ruchu i uchybu nadążania.

### 9.2. Dodatkowy ruch w serii weryfikacyjnej

W serii głównej przy odchyleniu 0,2 rad i minimalnym wieku klatki 200 ms sterownik za każdym razem odkładał drugie polecenie o jeden cykl. W serii weryfikacyjnej zdarzyło się to tylko w dwóch z sześciu prób ze starszym obrazem. W pozostałych czterech sterownik wysłał drugie polecenie już po 1,8 s, a następnie musiał wykonać jeszcze jedną korektę. Dwa z tych czterech przypadków wystąpiły przy pierwotnym kierunku ruchu. Odwrócenie kierunku nie wyjaśnia więc różnicy między seriami.

Porównałem dokładniej próby z takim samym odchyleniem 0,2 rad, dotychczasowym kierunkiem, fazą nominalną 15 ms i minimalnym wiekiem obrazu 200 ms. W serii głównej podczas drugiej decyzji wykorzystano zdjęcia w wieku 213, 213 i 214 ms. W serii weryfikacyjnej było to 232, 222 i 230 ms w kolejności bloków. Przy wieku 222 ms odczytano 2,01 px i wstrzymano korektę. Przy 232 i 230 ms odczytano odpowiednio 4,34 i 4,18 px, a przy trzeciej decyzji błąd na wybranym obrazie przekroczył 9 px. O wyniku porównania z progiem decydowało położenie znacznika na konkretnej klatce. Rozpatrywane przedziały wieku w obu seriach nie pokrywają się. Nie da się na tej podstawie wyznaczyć granicznego wieku zdjęcia ani oddzielić wpływu jego wieku od innych różnic w przebiegu prób.

[Liu i współautorzy (2024)](https://doi.org/10.3390/s24144626) wykorzystali wcześniejsze obserwacje i pomiary prędkości manipulatora do dostrajania parametrów predyktora. W moim programie decyzja zależy od położenia na jednej klatce. Porównanie z rys. 10 pokazuje, jakiej informacji wtedy brakuje. Mimo jednakowego wieku obu klatek kamera wykonała po ich rejestracji różne obroty. Wielkość tych obrotów odtworzyłem z zapisu symulatora po zakończeniu próby. Nie badałem skuteczności predykcji.

### 9.3. Czas centrowania a końcowy błąd kątowy

Przy najnowszej klatce i odchyleniu początkowym 0,1 rad sterownik kończył centrowanie po jednym poleceniu. Mediana błędu końcowego wyniosła 2,822 mrad dla obu faz. Po zwiększeniu początkowego odchylenia do 0,2 rad sterownik wydawał jeszcze jedno polecenie. Po nim mediana błędu wynosiła 0,635 mrad przy fazie 15 ms i 0,595 mrad przy fazie 75 ms. Mniejszy błąd po starcie z dalszej pozycji jest zgodny z regułą zatrzymania. Sterownik pozostawia bez dalszej korekty każde wskazanie do 4 px. W tych próbach po drugim ruchu oś znalazła się bliżej środka pasma niż po jednym ruchu z mniejszego odchylenia.

Przy fazie 15 ms wybór klatki w wieku co najmniej 300 ms wydłużył centrowanie w każdym bloku. Dla odchylenia 0,1 rad towarzyszył temu spadek mediany błędu końcowego z 2,822 do 1,248 mrad. Dla 0,2 rad mediana wzrosła z 0,635 do 1,795 mrad (tabela 9). Na podstawie samego czasu centrowania nie można więc przewidzieć, z jakim błędem kamera zakończy centrowanie.

Dla minimalnego wieku 200 ms i odchylenia 0,2 rad w serii głównej błąd końcowy był mniejszy niż przy najnowszej klatce we wszystkich sześciu parach, o 0,030 do 0,107 mrad. W serii weryfikacyjnej przy tej samej wartości bezwzględnej odchylenia w trzech parach zmalał, a w trzech wzrósł. Zmiany wyniosły od −0,050 do +0,027 mrad. W obu seriach powtórzyło się wydłużenie czasu, natomiast kierunek zmiany błędu końcowego nie był stały.

### 9.4. Wpływ sposobu pomiaru na wyznaczony czas centrowania

Po rozpoznaniu przesunięcia o pół piksela sprawdziłem ponownie chwile wejścia do pasma na wszystkich zapisanych klatkach serii głównej i weryfikacyjnej. Do obu składowych błędu dodałem po 0,5 px i ponownie zastosowałem promień 4 px oraz czas potwierdzenia 1,8 s. Jest to analiza dodatkowa wykonana po zakończeniu badań. Zmieniłem wyłącznie sposób oceny zarejestrowanych trajektorii. Polecenia pozostały takie, jakie rzeczywiście wysłano w symulacji.

W tabeli podaję najmniejszą i największą różnicę czasu w parach dla odchylenia o wartości bezwzględnej 0,2 rad. Od czasu uzyskanego przy minimalnym wieku 200 ms odjąłem czas dla najnowszego obrazu. W serii głównej sześć par pochodzi z dwóch faz, a w weryfikacyjnej z dwóch kierunków startu. Każda seria obejmuje trzy uruchomienia Gazebo.

Tabela 14. Zakres wydłużenia czasu centrowania przy zastosowaniu trzech kryteriów oceny. Źródło własne.

| Kryterium wejścia | Seria główna [s] | Weryfikacja [s] |
|---|---:|---:|
| Obraz, pierwotna definicja | 1,783–1,800 | 1,780–2,245 |
| Obraz po przeliczeniu współrzędnych | 1,764–1,816 | 1,813–2,263 |
| Kierunek osi z Gazebo | 1,790–1,800 | 1,797–2,242 |

W każdej parze z tabeli 14 starszy obraz wiązał się z dłuższym czasem centrowania według wszystkich trzech kryteriów. Są to trzy oceny tych samych ruchów. Również w 12 próbach weryfikacyjnych czas potwierdzonego wejścia osi pokrywał się z czasem ostatniego wejścia przed końcem obserwacji (podrozdział 7.6).

Osobno sprawdziłem, jak zmieniłoby się samo porównanie z progiem na zdjęciu użytym do drugiej decyzji. W serii głównej wynik zmienił stronę progu w czterech z 36 prób. Trzy z nich stanowiły cały zestaw dla odchylenia 0,2 rad, fazy 75 ms i minimalnego wieku 200 ms. Odległości 3,91, 3,81 i 3,74 px po przeliczeniu wyniosły odpowiednio 4,61, 4,52 i 4,45 px. Na każdej z tych trzech klatek zmiana sposobu liczenia błędu wystarczyłaby do wydania polecenia. Czwarty przypadek dotyczył wyniku 4,002 px z rys. 10. Po przeliczeniu otrzymałem 3,296 px. Zestawienie obejmuje te same zdjęcia w obu obliczeniach. W osobnych próbach z podrozdziału 8.6 wersja B nadal odkładała drugie polecenie we wszystkich trzech blokach. Już pierwszy ruch ustawił kamerę pod innym kątem, a do drugiej decyzji program wybrał zdjęcie z innej chwili ruchu. Przeliczenie współrzędnych jednej klatki pozwala sprawdzić, po której stronie progu wypadnie wynik. Nie wystarcza do przewidzenia następnej decyzji po zmianie programu.

Przy mniejszym odchyleniu początkowym znaczenie miała także ciągłość rejestracji. Dla 0,1 rad, fazy 75 ms i minimalnego wieku 200 ms w pierwszym bloku otrzymałem różnicę −1,567 s. Po dopuszczeniu przerw między klatkami do 100 ms różnica wyniosła −0,016 s, a przy ocenie z kierunku osi +0,001 s. Przyczyną tak dużej zmiany było późniejsze potwierdzenie wejścia do pasma w próbie odniesienia. Z kolei przy minimalnym wieku 300 ms, tym samym odchyleniu i tej samej fazie w jednym z trzech bloków różnica czasu wyniosła zaledwie 0,003 s. Wobec nominalnego odstępu 0,033 s między zdjęciami nie przypisuję tej pojedynczej różnicy znaczenia praktycznego.

[Zestawienie różnic wewnątrz bloków](dyskusja/roznice.csv) · [Sposób przeliczenia](dyskusja/README.md)

### 9.5. Jak wymaganie dokładności zmienia ocenę czasu

Czy różnica zbliżona do jednego okresu decyzji utrzyma się, jeżeli oceniający dopuści większe odchylenie osi? Po zamknięciu doświadczeń przeliczyłem ponownie te same ruchy. Zostawiłem programowi wszystkie rzeczywiście wysłane polecenia. Zmieniałem jedynie granicę, względem której po zakończeniu pomiarów oceniałem kierunek kamery. Dla promienia $r$ w pikselach przyjmowałem kąt $\arctan(r/1108{,}7654)$ i wymagany pobyt przez 1,8 s.

Wybrałem pięć kolejnych całkowitych promieni od 3 do 7 px. Zakres obejmuje przyjęty próg 4 px oraz położenia obserwowane pod koniec pierwszego ruchu. W ostatniej próbce osi o czasie nie późniejszym niż druga decyzja przeliczone odchylenie wynosiło od 3,08 do 3,12 px dla startu z 0,1 rad i od 6,34 do 6,41 px dla 0,2 rad. Są to wartości wyznaczone z kierunku osi we wszystkich 18 próbach dla każdego odchylenia w serii głównej. Detektor korzystał z obrazu wykonanego wcześniej i z innej konwencji współrzędnych.

Tabela 15. Zmiana czasu po wyborze starszej klatki przy różnych granicach oceny osi. Źródło własne.

| Promień oceny [px] | Seria główna, 0,1 rad [ms] | Seria główna, 0,2 rad [ms] | Weryfikacja, ±0,2 rad [ms] |
|---:|---:|---:|---:|
| 3 | brak potwierdzenia | 1780 do 1797 | 1792 do 2142 |
| 4 | −5 do 5 | 1790 do 1800 | 1797 do 2242 |
| 5 | −5 do 5 | 1794 do 1802 | 1797 do 2342 |
| 6 | −5 do 1 | 1799 do 1808 | 0 do 2677 |
| 7 | −5 do 5 | −2 do 2 | −3 do 2738 |

Każda kolumna wyników obejmuje sześć par. Dla każdej pary od czasu dla minimum 200 ms odjąłem czas dla najnowszej klatki. W tabeli podaję najmniejszą i największą różnicę. Przy starcie z 0,1 rad w żadnej z dwunastu prób obu porównywanych wariantów nie potwierdziłem pobytu w paśmie 3 px. Kamera zakończyła ruch z odchyleniem nieco większym od tej granicy. W tym przypadku różnica czasów pozostaje nieokreślona.

Przy starcie z 0,2 rad w serii głównej wynik był zbliżony do jednego okresu decyzji dla każdego ze sprawdzonych promieni od 3 do 6 px. Przy 7 px wystarczało już ustawienie uzyskane podczas pierwszego ruchu. W przykładzie z tabeli 7 przy 4 px otrzymałem z osi 1794 ms różnicy. Przy 7 px czasy wyniosły 1551 i 1552 ms, czyli różnica wyniosła −1 ms. Program nadal wysyłał drugie polecenie w różnych chwilach, ale przy takiej tolerancji nie wpływało to już na ocenę czasu w granicach rozdzielczości zapisu osi.

W weryfikacji rozpiętość wyników dla 7 px wymaga rozdzielenia dwóch przebiegów. W dwóch parach z odroczeniem różnice wyniosły −3 i 0 ms. W czterech parach z dodatkowym poleceniem różnice nadal wynosiły od 2530 do 2738 ms. W tych próbach po drugim poleceniu oś odchylała się tak daleko, że nawet szersze pasmo nie obejmowało całego dalszego ruchu.

Podział według liczby poleceń powstał po pomiarach. Tak samo dobrałem zakres promieni do kontroli wyników. Przeliczenie pokazuje, jakie wymaganie spełnił zarejestrowany ruch. Aby ustalić zachowanie programu po zmianie jego progu, trzeba byłoby powtórzyć próby w zamkniętej pętli z inną nastawą.

### 9.6. Obraz przy obrocie samego azymutu

Żeby oddzielić zmianę wskazania od skutków kolejnej korekty, po zakończeniu prób centrowania wykonałem w Gazebo dodatkową serię. Ustawiłem elewację kamery na 0,139 rad i zadałem obrót w azymucie od −0,090 do 0,010 rad. Po wysłaniu tego polecenia program tylko rejestrował ruch. Do chwili zakończenia obserwacji nie podawał następnej poprawki.

Dla tej samej zmiany kąta przyjąłem dwa czasy trajektorii, 1,50 i 0,75 s. Chwilę oceny pozostawiłem w obu przypadkach 1,80 s po wydaniu polecenia. Po krótszej rampie nawet najwcześniejsza z rozpatrywanych klatek powinna już przedstawiać postój. Po dłuższej spodziewałem się różnicy zależnej od tego, kiedy sterownik zaczął wykonywać polecenie.

Dla każdego obrotu wybrałem ostatnie klatki odebrane do 1,50, 1,60 i 1,80 s. Za czas odbioru przyjąłem wskazanie zegara symulacji na początku obsługi obrazu w programie. W próbach centrowania kryterium wyboru dotyczyło czasu wykonania zdjęcia. Tutaj celowo użyłem czasu odbioru, który można odczytać także przy pracy z kamerą bez dostępu do chwili ekspozycji. Od współrzędnej poziomej z ostatniej klatki odejmowałem wynik z każdej wcześniejszej i brałem wartość bezwzględną. Nie interpolowałem położenia między obrazami.

![Położenie znacznika na kolejnych klatkach przy obrocie w azymucie](jedna_os/obraz/klatki.png)

Rys. 16. Pierwsze podejście w bloku 1. Linie pionowe oznaczają terminy wyboru klatek. Pełne punkty i wycinki po prawej dotyczą ruchu trwającego 1,50 s. Nad wycinkami podano czas odbioru i wynik detekcji. Linia przerywana na obrazach przechodzi przez środek kadru. Źródło własne.

W dłuższym ruchu z rys. 16 wartość zadana przestała się zmieniać po 1,590 s. Klatkę odebraną w chwili 1,597 s wykonano w 1,580 s, jeszcze przed końcem rampy. Między tą klatką a odebraną w 1,793 s środek znacznika przesunął się o 4,11 px. Ta różnica opisuje zmianę między dwoma obrazami. Próg 4 px z prób centrowania dotyczył odległości od środka kadru na jednym obrazie.

W pięciu zaplanowanych parach porównałem dłuższą i krótszą rampę. Sprawdzałem ciągłość znaczników czasu zdjęć oraz odstępy między wywołaniami funkcji odbierającej obrazy. W czterech parach przy pierwszym podejściu tylko drugi rodzaj odstępu przekroczył limit dwóch okresów kamery w oknie kontroli. W jednej parze obie wielkości przekroczyły limit. Długa przerwa w obsłudze obrazów nie musi zatem oznaczać, że zabrakło zdjęcia o pośrednim czasie rejestracji.

W pierwszych podejściach przy dłuższej rampie mediana zmiany położenia wyniosła 2,16 px dla odstępu 200 ms i 9,27 px dla 300 ms. Po krótszej rampie wszystkie wybrane zdjęcia przedstawiały postój i w każdym z pięciu ruchów różnica wyniosła 0 px. Po powtórzeniach tylko jedna para spełniła warunki ciągłości dla obu ruchów. Z tego względu wyniki traktuję jako ilustrację metody odczytu. Szczegóły podaję w załączniku C.

W jednym z powtórzeń program odebrał zdjęcie po 1,499 s, a następne po 1,607 s. Gdy wybierałem ostatnie zdjęcie odebrane do 1,60 s, otrzymałem zmianę o 11,04 px względem odczytu do 1,80 s. Przy wyborze według czasu wykonania mogłem uwzględnić drugie zdjęcie. Powstało po 1,587 s, miało w chwili oceny 213 ms i zdążyło już dotrzeć do programu. Otrzymałem wówczas 3,58 px. Obie liczby dotyczą tego samego obrotu. Przy porównywaniu symulacji z zapisem zewnętrznej kamery trzeba więc stosować po obu stronach tę samą definicję czasu.

### 9.7. Czy zmiana okresu decyzji zmienia wniosek

Przy okresach 1,7, 1,8 i 1,9 s mediany wydłużenia czasu centrowania z pomiaru osi wyniosły odpowiednio 2,340, 1,800 i 0,125 s. Wybór starszej klatki wydłużył czas we wszystkich dziewięciu parach. Jedynie przy środkowym ustawieniu mediana odpowiadała okresowi decyzji. Przy ocenie z obrazów otrzymałem odpowiednio 2,468, 1,801 i 0,065 s. Oba sposoby oceny prowadzą do tego samego uporządkowania wyników.

Zwiększenie okresu z 1,8 do 1,9 s miało różne skutki dla obu reguł wyboru zdjęcia. Przy najnowszej klatce czas wejścia osi wzrósł o 95 do 100 ms. Przy starszej zmalał o 1,575 do 1,885 s. Późniejsze sprawdzenie pozwoliło w tych trzech próbach wykorzystać zdjęcie wykonane już po przejściu znacznika przez środek kadru i zlecić korektę przy drugiej decyzji. Wartość 1,9 s nie jest wyznaczonym optimum. Zmieniając okres, przesuwałem zarówno chwilę wyboru zdjęcia, jak i termin następnego możliwego polecenia. Nie rozdzieliłem tych wpływów.

### 9.8. Zakres stosowalności wyników

Porównanie wersji programu ograniczyłem do ustawienia, dla którego przeliczenie zapisanych klatek zmieniało decyzję we wszystkich trzech blokach serii głównej. Nie sprawdzałem wersji B przy fazie 15 ms, przy której w serii weryfikacyjnej pojawiał się dodatkowy ruch. Z tego powodu wynik dla fazy 75 ms nie rozstrzyga, czy zmiana współrzędnych zmniejszyłaby również liczbę poleceń w tamtych warunkach.

W doświadczeniu zmieniałem wiek klatki pobieranej z bufora. W czterech pierwszych seriach okres decyzji wynosił 1,8 s. W piątej sprawdziłem także 1,7 i 1,9 s dla jednej fazy i jednego położenia początkowego. W rzeczywistym układzie wydłużenie obliczeń może przesunąć również chwilę podjęcia decyzji lub spowodować utratę kolejnych obrazów. Tych zjawisk nie wymuszałem. Przyjęte wartości 200 i 300 ms pozwoliły porównać klatki z okolicy planowanego końca ruchu trwającego 1,5 s. Przy innym czasie trajektorii zdjęcie w tym samym wieku może przedstawiać wcześniejszą lub późniejszą fazę obrotu.

Każdy wariant centrowania powtórzyłem w trzech uruchomieniach Gazebo. Przy tej samej fazie i tym samym odchyleniu porównania dla minimum 200 i 300 ms mają wspólną próbę odniesienia. Wyniki obu porównań są więc powiązane. Nawet przy kilkuset klatkach na próbę do oceny powtarzalności danego wariantu pozostają trzy przebiegi.

We wszystkich próbach centrowania środek kuli zajmował to samo miejsce względem podstawy. Odległość od kamery zmieniała się nieznacznie podczas jej obrotu. Położenia początkowe przegubów leżały na jednej przekątnej w przestrzeni ich kątów. W programie przez cały czas obowiązywał próg 4 px. W podrozdziale 9.5 zmieniałem wyłącznie tolerancję przy ocenie wykonanych ruchów. Nie wiem więc, jak często odroczenie wystąpiłoby przy innym progu lub przy przeliczaniu zadania po każdym zdjęciu. W Gazebo mogłem sprawdzić kierunek osi bez użycia detektora. Obraz i kierunek pochodzą jednak z tego samego modelu, co ogranicza ocenę dokładności do symulacji.

## 10. Wnioski końcowe

O czasie centrowania decydowało to, którą część obrotu zarejestrowała kamera na wybranym zdjęciu. Gdy znacznik przechodził przez środek kadru, program mógł uznać ustawienie za wystarczające, chociaż kamera obracała się dalej. W innych próbach program zlecał ruch, mimo że znacznik zdążył już znaleźć się w dopuszczalnym obszarze. W tabeli 16 zestawiłem przewidywania zapisane przed pomiarami z liczbą prób, w których wystąpił oczekiwany przebieg.

Tabela 16. Przewidywania przed serią główną i weryfikacyjną oraz ich sprawdzenie. Źródło własne.

| Przewidywanie przed daną serią | Wynik | Warunki porównania |
|---|---|---|
| Program odłoży drugie polecenie | 6 z 6 prób | Seria główna, 0,2 rad, minimum 200 ms |
| Program zleci ruch mimo obecności znacznika w paśmie | 5 z 6 prób | Seria główna, 0,1 rad, minimum 300 ms |
| Odroczenie powtórzy się w każdym bloku dla obu stron startu | 2 z 6 prób, po jednej z każdej strony | Weryfikacja, ±0,2 rad, minimum 200 ms |

**Przebieg ruchu.** Przy odchyleniu 0,2 rad i minimalnym wieku 200 ms różnice czasu pierwszego wejścia osi do pasma względem najnowszej klatki mieściły się w granicach jednego odstępu próbkowania, czyli 5 ms. Dopiero powrót do pasma po jego opuszczeniu nastąpił w serii głównej o 1,790 do 1,800 s później. Odpowiada to okresowi, po którym program mógł ponownie ocenić położenie. Przy starcie z 0,1 rad w obu wariantach wystarczyło jedno polecenie. W serii weryfikacyjnej czas wzrósł we wszystkich sześciu parach, choć w czterech program wysłał drugie polecenie bez odroczenia. W tych czterech przypadkach potrzebny był trzeci ruch.

**Ocena położenia.** W sześciu próbach z odroczeniem dla 0,2 rad i minimum 200 ms obraz wskazywał odchylenie do 4 px. Przy fazie 15 ms potwierdzał to pomiar osi z chwili zdjęcia. Przy fazie 75 ms w trzech próbach z odroczeniem próbki kąta przy rejestracji zdjęcia wskazywały już przekroczenie granicy. Po ujednoliceniu współrzędnych środka piksela i punktu głównego mediana rozbieżności detekcji i geometrycznego środka sylwetki na końcu 12 prób weryfikacyjnych zmalała z 0,736 do 0,041 px. Przeliczyłem te same zapisy detekcji.

**Dokładność końcowa.** Dłuższy czas centrowania nie przesądzał o większym błędzie końcowym. Przy minimalnym wieku 300 ms i fazie 15 ms mediana błędu zmalała po starcie z 0,1 rad i wzrosła po starcie z 0,2 rad. Po zmianie sposobu liczenia współrzędnych w samym programie błąd końcowy był mniejszy we wszystkich sześciu parach A i B. Przy starszym zdjęciu obie wersje nadal odkładały drugie polecenie. Porównanie objęło tylko jeden kierunek i fazę 75 ms, a rzeczywisty wiek klatek różnił się między wersjami.

**Okres decyzji.** Po zmianie okresu z 1,8 na 1,9 s mediana wydłużenia czasu po wyborze starszej klatki spadła z 1,800 do 0,125 s. Porównanie dotyczy jednej fazy i jednego położenia początkowego. W analizie tych samych ruchów serii głównej przy 0,2 rad rozszerzenie tolerancji oceny z 4 do 7 px zmniejszyło różnicę czasu do najwyżej 2 ms. Podając czas centrowania, trzeba więc podać również granicę dopuszczalnego odchylenia i sposób potwierdzenia wejścia. Na podstawie tych prób nie można wyznaczyć dopuszczalnego opóźnienia rzeczywistej kamery.

## Bibliografia

### Publikacje naukowe

Bengtsson J., Haage M., Johansson R. (2002). [Variable Time Delays in Visual Servoing and Task Execution Control](https://doi.org/10.1016/S1474-6670(17)33946-0). *IFAC Proceedings Volumes*, 35(2), s. 229–234.

Casini D., Blaß T., Lütkebohle I., Brandenburg B. B. (2019). [Response-Time Analysis of ROS 2 Processing Chains Under Reservation-Based Scheduling](https://doi.org/10.4230/LIPIcs.ECRTS.2019.6). *31st Euromicro Conference on Real-Time Systems*, LIPIcs, 133, s. 6:1–6:23.

Chaumette F., Hutchinson S. (2006). [Visual Servo Control. I. Basic Approaches](https://doi.org/10.1109/MRA.2006.250573). *IEEE Robotics and Automation Magazine*, 13(4), s. 82–90.

Corke P. I., Good M. C. (1996). [Dynamic Effects in Visual Closed-Loop Systems](https://doi.org/10.1109/70.538973). *IEEE Transactions on Robotics and Automation*, 12(5), s. 671–683.

Davis J., Chen X. (2003). [Calibrating Pan-Tilt Cameras in Wide-Area Surveillance Networks](https://doi.org/10.1109/ICCV.2003.1238329). *Proceedings of the Ninth IEEE International Conference on Computer Vision*, t. 1, s. 144–149.

Drioli C., Foresti G. L. (2015). [Time-varying Delay Measurement of Video Capture-to-display Components with Application to Visual Servoing](https://doi.org/10.1016/j.image.2015.08.003). *Signal Processing: Image Communication*, 39, część A, s. 84–97.

Haage M. (2010). [On the Programming and System Integration of Robots in Flexible Manufacturing](https://www.lunduniversity.lu.se/publication/f8260536-2278-4c13-a2fb-067de37e6508). Rozprawa doktorska, Lund University. ISBN 978-91-7473-050-0.

Henriksson D., Olsson T. (2004). [Maximizing the Use of Computational Resources in Multi-Camera Feedback Control](https://doi.org/10.1109/RTTAS.2004.1317282). *10th IEEE Real-Time and Embedded Technology and Applications Symposium*, s. 360–367.

Hutchinson S., Hager G. D., Corke P. I. (1996). [A Tutorial on Visual Servo Control](https://doi.org/10.1109/70.538972). *IEEE Transactions on Robotics and Automation*, 12(5), s. 651–670.

Kadmiry B., Bergsten P. (2004). [Robust Fuzzy Gain Scheduled Visual-Servoing with Sampling Time Uncertainties](https://doi.org/10.1109/ISIC.2004.1387689). *Proceedings of the 2004 IEEE International Symposium on Intelligent Control*, s. 239–245.

Khan M. M., Nahiyan M. H. A., Rahman M. S., Anik F. I. (2026). [Manipulator Control Using CSRT Algorithm in Image-Based Visual Servoing Technique and ROS 2 Tools](https://doi.org/10.1155/joro/9230273). *Journal of Robotics*, 2026(1), art. 9230273.

Liu C., Ye C., Shi H., Lin W. (2024). [Discrete-Time Visual Servoing Control with Adaptive Image Feature Prediction Based on Manipulator Dynamics](https://doi.org/10.3390/s24144626). *Sensors*, 24(14), art. 4626.

Luhmann T. (2014). [Eccentricity in Images of Circular and Spherical Targets and its Impact to 3D Object Reconstruction](https://doi.org/10.5194/isprsarchives-XL-5-363-2014). *The International Archives of the Photogrammetry, Remote Sensing and Spatial Information Sciences*, XL-5, s. 363–370.

Weiss L. E. (1984). [Dynamic Visual Servo Control of Robots: An Adaptive Image-Based Approach](https://www.cs.cmu.edu/~lew/PUBLICATION%20PDFs/TECH%20REPORTS/CMU-RI-TR-84-16.pdf). Raport CMU-RI-TR-84-16, The Robotics Institute, Carnegie-Mellon University, Pittsburgh.

Yates R. D., Sun Y., Brown D. R. III, Kaul S. K., Modiano E., Ulukus S. (2021). [Age of Information: An Introduction and Survey](https://doi.org/10.1109/JSAC.2021.3065072). *IEEE Journal on Selected Areas in Communications*, 39(5), s. 1183–1210.

Zhang Z. (2000). [A Flexible New Technique for Camera Calibration](https://doi.org/10.1109/34.888718). *IEEE Transactions on Pattern Analysis and Machine Intelligence*, 22(11), s. 1330–1334.

### Dokumentacja techniczna i metodyka doświadczeń

Foote T. [Clock and Time](https://design.ros2.org/articles/clock_and_time.html). ROS 2 Design, dostęp 27.12.2026.

Foote T., Purvis M. [REP 103. Standard Units of Measure and Coordinate Conventions](https://github.com/ros-infrastructure/rep/blob/master/rep-0103.rst). ROS, dostęp 27.12.2026.

Gazebo Sim 8. [Create System Plugins](https://gazebosim.org/api/sim/8/createsystemplugins.html). Interfejs ISystemPostUpdate, dostęp 27.12.2026.

Gazebo Sim 8. [Namespace Reference](https://gazebosim.org/api/sim/8/namespacegz_1_1sim.html). Funkcja worldPose, dostęp 27.12.2026.

Khronos Group. [The OpenGL Shading Language. Built-In Language Variables](https://github.com/KhronosGroup/GLSL/blob/main/chapters/variables.adoc). Opis gl_FragCoord, dostęp 27.12.2026.

NIST/SEMATECH. [Randomized Block Designs](https://www.itl.nist.gov/div898/handbook/pri/section3/pri332.htm). *e-Handbook of Statistical Methods*, rozdz. 5.3.3.2, dostęp 27.12.2026.

OpenCV. [Connected Components, CCStatsOp](https://github.com/opencv/opencv/blob/4.6.0/modules/imgproc/src/connectedcomponents.cpp#L140-L156). Kod biblioteki, wersja 4.6.0, dostęp 27.12.2026.

ROS 2 Jazzy. [sensor_msgs/CameraInfo](https://github.com/ros2/common_interfaces/blob/jazzy/sensor_msgs/msg/CameraInfo.msg). Definicja komunikatu, dostęp 27.12.2026.

ROS 2 Jazzy. [sensor_msgs/Image](https://github.com/ros2/common_interfaces/blob/jazzy/sensor_msgs/msg/Image.msg). Definicja komunikatu, dostęp 27.12.2026.

ros2_control. [gz_ros2_control](https://control.ros.org/jazzy/doc/gz_ros2_control/doc/index.html). Jazzy, część Position Command Interface, dostęp 27.12.2026.

## Wykaz symboli i skrótów

### Geometria i obraz

$P, C, a$ • środek kuli, środek rzutów i jednostkowy kierunek osi optycznej.

$Q, b, d$ • macierz orientacji kamery i dwa wektory przesunięć w modelu gimbala.

$X,Y,Z$ • współrzędne środka kuli w układzie optycznym [m].

$R$ • promień kuli [m].

$f_x,f_y$ • ogniskowe w jednostkach obrazu [px].

$(c_x,c_y)$ • punkt główny kamery [px].

$(u_0,v_0)$ • rzut środka kuli [px].

$(u_e,v_e)$ • środek elipsy stanowiącej idealny kontur obrazu kuli [px].

$(\hat u,\hat v)$ • środek wykrytego obszaru w układzie indeksów pikseli [px].

$(u_z,v_z)$ • punkt zadany w obrazie [px].

$e,\rho,r$ • wektor odchylenia, jego długość i promień pasma tolerancji [px].

### Ruch i czas

$\psi,\theta$ • azymut i elewacja kamery [rad].

$a_0$ • nominalne odchylenie w przestrzeni przegubów ze znakiem kierunku [rad].

$\alpha$ • kąt między osią optyczną a kierunkiem do środka kuli [rad].

$q_r,q,\varepsilon$ • położenie zadane, położenie zmierzone i uchyb nadążania [rad].

$t_i,t_q,t_d$ • chwile rejestracji obrazu, pomiaru przegubów i rozpoczęcia decyzji [s].

$A_i,A_q,A_{\min}$ • wiek obrazu, wiek stanu i zadany minimalny wiek obrazu [s].

$T_s,k$ • okres aktualizacji [s] i bezwymiarowe wzmocnienie interfejsu pozycyjnego.

$T_r,T_d,T_c$ • czas trajektorii, okres decyzji i okres sprawdzania poleceń [s].

$\varphi$ • faza pierwszej decyzji względem cyklu sprawdzania poleceń [s].

$s$ • czas zdjęcia względem planowanego końca rampy [s].

### Skróty

IBVS • sterowanie na podstawie cech obrazu (image-based visual servoing).

PBVS • sterowanie na podstawie położenia w przestrzeni (position-based visual servoing).

RGB • składowe barwne obrazu, czerwona, zielona i niebieska.

RMS • pierwiastek ze średniej kwadratów (root mean square).

ROS 2 • Robot Operating System 2, środowisko komunikacji i uruchamiania programów robota.

GLSL • OpenGL Shading Language, język programowania jednostek cieniujących.

## Spis załączników

Załącznik A. Zestawienie danych i programów wykorzystanych do obliczeń.

Załącznik B. Wyniki porównań w poszczególnych blokach.

Załącznik C. Kontrola rejestracji przy obrocie jednej osi.

## Załącznik A. Zestawienie danych i programów

Dane z prób centrowania i pomiarów przegubów pochodzą z wersji 2fe2e575ff76d5e5a1b08b8ba93beed74e4a3489 projektu PiotrIdz/dev_ws. Ścieżki podaję względem katalogu głównego. Wykresy przygotowałem w Pythonie za pomocą biblioteki Matplotlib. W archiwum dołączyłem instrukcję odtworzenia wyników w pliku Odtworzenie.md.

**Geometria.** Plik camera_projection.csv i program praca/teoria/geometria.py służą do porównania rzutu środka kuli ze środkiem jej sylwetki. Wyniki prób z szumem na jednej klatce i z dociążeniem modułu optycznego są dostępne w materiałach pomocniczych. W próbach centrowania nie dodawałem szumu ani nie zmieniałem masy.

**Dynamika.** W katalogu praca/dynamika zapisano przebiegi zadane i zmierzone, wyniki dla poszczególnych osi oraz porównanie wariantów obciążenia. Pomiar 04 jest wspólny dla analizy czasu trajektorii i porównania obciążenia.

**Model dyskretny.** Wyniki z podrozdziału 4.4 odtwarza program praca/jedna_os/kontrola.py z wersji 4effd69. Plik kontrola.csv zawiera różnice położeń i czasy od osiągnięcia końcowej wartości zadanej dla sześciu ruchów z pomiarów 02 i 04.

**Obrót w azymucie z obrazem.** W katalogu praca/jedna_os/obraz zamieściłem plan, wyniki wszystkich podejść, przebiegi zadane i zmierzone oraz obrazy od sekundy przed poleceniem do trzech sekund po nim. Program podsumowanie.py zestawia próby i powtórzenia techniczne. Program wykres.py odtwarza rys. 16 z zapisu pierwszej pary. Dwa podejścia wstępne oraz dwie serie z pilotażem i pięcioma parami w każdej dały razem 26 zapisów. Przy zamykaniu serwera po zapisie występował błąd procesu Gazebo. Z archiwów odczytałem ponownie 3100 klatek RGB i sprawdziłem zgodność detekcji z wynikami zapisanymi podczas ruchu.

**Centrowanie.** Pilotaż znajduje się w praca/opoznienia/seria_01, seria główna w praca/faza/seria_01, weryfikacja w praca/weryfikacja/seria_02, a porównanie wersji programu w praca/wspolrzedne/seria_01. W obrębie serii próbę identyfikują łącznie numer bloku i numer ruchu. Pliki z nazwą obrazy zawierają współrzędne detekcji. W tych seriach centrowania nie przechowywałem pełnych obrazów z ruchu.

**Okres decyzji.** W praca/okres program ocena_okres.py odtwarza 18 wyników i dziewięć różnic w parach. Program wykres_okres.py tworzy rys. 15 z pliku seria_01/pary.csv.

**Widok stanowiska.** Trzy pliki PNG w katalogu praca/stanowisko pochodzą z osobnego uruchomienia Gazebo. Do wykonania rys. 2 dodałem do świata dwie zewnętrzne kamery. Nie korzystałem z nich w pomiarach.

**Kontrola wyników.** W katalogu praca/dyskusja program kontrola_czasu.py ponownie ocenia czas z obrazów w serii głównej i weryfikacyjnej. Z 60 zapisów osi program wejscia.py odtwarza pierwsze, potwierdzone i ostatnie wejście w pasmo oraz zestawia czas zdjęcia z czasem pomiaru kąta. Tworzy plik wejscia.csv oraz rys. 11. W pilotażu zapisów osi nie było.

**Dodatkowe kontrole.** W tym samym katalogu [przyklad.py](dyskusja/przyklad.py) odtwarza tabelę 7 z zapisów obrazu i osi. Program [sprawdzenie_oceny.py](dyskusja/sprawdzenie_oceny.py) odczytuje cztery serie, sprawdza pierwszą klatkę dla minimum 300 ms i przelicza czas z orientacji dla pięciu tolerancji z tabeli 15.

**Model i programy.** W src/rws_1 są model, świat, konfiguracja sterowania, wtyczka pomiarowa i program centrowania. W src/rws_control jest program obsługi poleceń przegubów.

## Załącznik B. Wyniki porównań w poszczególnych blokach

W tabeli 17 od czasu centrowania dla starszego obrazu odjąłem czas dla najnowszej klatki w tym samym bloku. Czasy wyznaczyłem z kolejnych obrazów przy dopuszczalnej przerwie 2/30 s. Dwa wiersze z tą samą fazą i tym samym odchyleniem mają w każdym bloku wspólną próbę odniesienia.

Tabela 17. Różnice czasu centrowania w serii głównej. Źródło własne.

| Odchylenie [rad] | Faza [ms] | Wiek min. [ms] | Blok 1 [s] | Blok 2 [s] | Blok 3 [s] | Mediana [s] |
|---:|---:|---:|---:|---:|---:|---:|
| 0,1 | 15 | 200 | +0,015 | −0,014 | +0,002 | +0,002 |
| 0,1 | 15 | 300 | +3,233 | +3,148 | +3,146 | +3,148 |
| 0,1 | 75 | 200 | −1,567 | +0,022 | −0,024 | −0,024 |
| 0,1 | 75 | 300 | +1,349 | +0,003 | +2,753 | +1,349 |
| 0,2 | 15 | 200 | +1,797 | +1,783 | +1,800 | +1,797 |
| 0,2 | 15 | 300 | +2,707 | +2,618 | +3,595 | +2,707 |
| 0,2 | 75 | 200 | +1,800 | +1,799 | +1,795 | +1,799 |
| 0,2 | 75 | 300 | +2,724 | +2,474 | +2,473 | +2,474 |

W tabeli 18 od wyniku wersji B odjąłem wynik wersji A. Obie wersje oceniłem na podstawie kierunku osi kamery w Gazebo. Ujemna różnica czasu oznacza wcześniejsze wejście w pasmo w B, a ujemna różnica błędu oznacza dokładniejsze ustawienie końcowe. Ostatnia kolumna dotyczy rzeczywistego wieku klatki przy drugiej decyzji.

Tabela 18. Różnice między wersjami B i A dla odchylenia +0,2 rad i fazy 75 ms. Źródło własne.

| Wybór klatki | Blok | Różnica czasu [ms] | Różnica błędu [mrad] | Różnica wieku [ms] |
|---|---:|---:|---:|---:|
| Najnowsza | 1 | −181 | −0,573 | −15 |
| Najnowsza | 2 | −182 | −0,592 | −16 |
| Najnowsza | 3 | −185 | −0,611 | −16 |
| Minimum 200 ms | 1 | −184 | −0,463 | +21 |
| Minimum 200 ms | 2 | −180 | −0,462 | +16 |
| Minimum 200 ms | 3 | −178 | −0,463 | +11 |

Zestawienia sporządziłem na podstawie [różnic w serii głównej](dyskusja/roznice.csv) i [porównań obu wersji programu](wspolrzedne/seria_01/pary.csv). Mediany obliczyłem przed zaokrągleniem wyników poszczególnych prób.

## Załącznik C. Kontrola rejestracji przy obrocie jednej osi

Po pilotażu wykonałem pięć zaplanowanych par prób. W każdej parze oba czasy ruchu sprawdziłem przy tej samej zadanej fazie wysłania komendy. W kolejnych parach wynosiła ona 15, 75, 45, 75 i 15 ms. Na tych dziesięciu przebiegach sprawdziłem dodatkowo model z podrozdziału 4.4. Iloraz uchybu i prędkości wynosił od 44,84 do 45,44 ms. Po dziesięciu zapisach od końca rampy (49–53 ms) pozostawało od 34,67 do 34,87% uchybu. Do tego sprawdzenia nie zmieniałem współczynnika modelu.

W każdym z pięciu bloków w przynajmniej jednym przebiegu wystąpił odstęp między zdjęciami lub odbiorami powyżej 66,7 ms w oknie od 0,5 s przed poleceniem do 2,4 s po nim. Dlatego powtórzyłem całe pary. Limit jednego powtórzenia technicznego na blok przyjąłem w trakcie pierwszej pary po stwierdzeniu przerw w pilotażu. Tylko powtórzenie piątej pary spełniło kryterium ciągłości dla obu ruchów. Przy dłuższej rampie zmiana wyniosła w tej parze 6,65 px dla 200 ms i 11,60 px dla 300 ms, a przy krótszej w obu przypadkach 0 px. Jedna para nie wystarcza do oceny powtarzalności.

Osobno zestawiłem wszystkie pierwsze podejścia. Żaden z 30 terminów wyboru obrazu nie przypadł w przerwie odbioru dłuższej niż 66,7 ms. Poniższe wyniki opisują dostępne klatki mimo nieciągłości w innych częściach zapisu. W pięciu ruchach z dłuższą rampą położenie zadane osiągało wartość końcową od 1,529 do 1,590 s po komendzie. Dla odstępu 200 ms otrzymałem zmiany od 1,07 do 6,66 px z medianą 2,16 px, a dla 300 ms od 9,19 do 11,64 px z medianą 9,27 px. Cały obrót przesuwał znacznik o 113,07 px. Rzeczywiste odstępy między wykonaniem wybranych zdjęć wynosiły odpowiednio 198 do 231 ms oraz 297 do 330 ms. Po krótszej rampie nawet najwcześniejsze z tych zdjęć pochodziło z postoju. We wszystkich pięciu obrotach różnice wynosiły wtedy 0 px. Również na obu dziesięciosekundowych postojach w każdej próbie 95. percentyl przesunięcia dla obu odstępów wynosił 0 px.

W pierwszych podejściach wynik zależał od chwili wyboru obrazu. Gdy przesunąłem wszystkie trzy terminy o 33,3 ms wcześniej, mediana dla dłuższej rampy i odstępu 200 ms wzrosła z 2,16 do 4,28 px. Po przesunięciu o tyle samo w drugą stronę zmalała do 1,10 px. Zmiana wskazania była widoczna, gdy wcześniejsza klatka przedstawiała jeszcze ruch. Sama różnica czasu między zdjęciami nie wystarcza do przewidzenia zmiany wskazania. W tej próbie program nie korygował położenia, więc z przesunięcia w pikselach nie wyznaczam czasu centrowania.

Po obejrzeniu zapisów sprawdziłem dodatkowo, czy doszedłbym do tego samego wyniku, stosując kryterium wieku z prób centrowania. Spośród klatek odebranych do 1,80 s wybierałem wówczas najpóźniej wykonaną do 1,60 lub 1,50 s. W pierwszych pięciu próbach z dłuższą rampą zmieniło to wybór w trzech z dziesięciu porównań. Różnice wskazań zmalały w nich o 2,43 do 2,53 px.

W powtórzeniu pierwszego bloku terminy 1,50 i 1,60 s przypadły w tej samej przerwie w odbiorze. Do obu porównań program wybrał wówczas to samo zdjęcie. Wpływ wyboru czasu odbioru lub czasu rejestracji dla tego przebiegu opisałem w podrozdziale 9.6.
