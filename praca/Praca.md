# Wpływ wieku obrazu na czas i dokładność centrowania nieruchomego znacznika przez dwuosiowy gimbal w środowisku Gazebo

Piotr Idźkowski

## Streszczenie

**Wpływ wieku obrazu na czas i dokładność centrowania nieruchomego znacznika przez dwuosiowy gimbal w środowisku Gazebo**

W pracy sprawdziłem, kiedy wybór starszego zdjęcia wydłuża ustawianie kamery względem nieruchomego znacznika. Wiek obrazu liczę od rejestracji klatki do rozpoczęcia decyzji przez program. Dokładność ustawienia oceniam na podstawie kąta między osią optyczną a kierunkiem do środka znacznika.

Model gimbala z kamerą przygotowałem w środowisku Gazebo. Program w ROS 2 co 1,8 s sprawdzał, czy odległość środka znacznika od środka kadru przekracza 4 px. Z bufora pobierał najnowszą klatkę albo ostatnią spośród zarejestrowanych co najmniej 200 lub 300 ms wcześniej. W serii głównej wykonałem 36 prób. Zmieniałem odchylenie początkowe kamery oraz chwilę rozpoczęcia próby względem cyklu obsługi poleceń. Przebieg ruchu oceniłem na podstawie obrazów i zapisu orientacji kamery w symulatorze.

W serii głównej przy odchyleniu początkowym 0,1 rad wystarczało jedno polecenie zarówno dla najnowszej klatki, jak i dla minimalnego wieku 200 ms. Przy 0,2 rad sterownik na podstawie starszej klatki uznawał odchylenie za dopuszczalne i odkładał drugie polecenie o jeden cykl. Przy fazie 75 ms próbki kąta najbliższe chwili wykonania zdjęcia wskazywały już przekroczenie tolerancji. Mediany wydłużenia czasu centrowania wyznaczonego z obrazów wyniosły 1,797 s dla fazy 15 ms i 1,799 s dla fazy 75 ms.

Z zapisu osi kamery wynika, że przy 0,2 rad w tych samych sześciu parach pierwsze wejście w pasmo następowało z różnicą czasu najwyżej 5 ms. Różnica bliska 1,8 s dotyczyła wejścia, po którym kamera pozostała w paśmie do końca próby. W serii weryfikacyjnej czas ponownie wzrósł we wszystkich sześciu parach, ale tylko w dwóch sterownik odłożył korektę. W czterech wydał dodatkowe polecenie. W serii głównej przy minimum 300 ms i fazie 15 ms centrowanie trwało dłużej dla obu odchyleń początkowych, natomiast końcowy błąd kątowy zmalał dla 0,1 rad i wzrósł dla 0,2 rad.

**Słowa kluczowe**  sterowanie wizyjne, wiek obrazu, gimbal dwuosiowy, błąd kątowy, Gazebo

## Abstract

**Effect of Image Age on the Time and Accuracy of Centering a Stationary Marker with a Two-Axis Gimbal in Gazebo**

I investigated when selecting an older camera frame increases the time needed to center a stationary marker. I measured frame age from image acquisition to the start of the decision cycle. I assessed final alignment using the angle between the optical axis and the direction to the marker center.

I modeled a two-axis camera gimbal in Gazebo. Every 1.8 s, a ROS 2 node checked whether the marker centroid was more than 4 pixels from the image center. The node used either the latest available frame or the most recent one acquired at least 200 or 300 ms earlier. The main experiment comprised 36 trials. I varied the initial angular offset and the starting phase relative to the command polling cycle. I evaluated the motion using both the image sequence and the camera orientation recorded in Gazebo.

In the main experiment, one command sufficed at an initial offset of 0.1 rad for both the latest frame and a minimum frame age of 200 ms. At 0.2 rad, the controller accepted the offset measured in the older frame and deferred the second command by one cycle. At a starting phase of 75 ms, angular samples at or around exposure already exceeded the tolerance limit. The median increases in image-based centering time were 1.797 s at 15 ms and 1.799 s at 75 ms.

In those six pairs at 0.2 rad, the optical axis first entered the angular tolerance band within 5 ms of the corresponding time in the paired trial. The difference of nearly 1.8 s concerned the entry after which the axis stayed inside the band until the end of the trial. In the verification series, centering again took longer in all six pairs. The controller deferred a correction in two cases and issued an additional command in four. In the main experiment, at a minimum frame age of 300 ms and a starting phase of 15 ms, centering took longer at both initial offsets, but the final angular error decreased at 0.1 rad and increased at 0.2 rad.

**Keywords**  visual servoing, image age, two-axis gimbal, angular error, Gazebo

## 1. Cel i zakres pracy

Po 1,8 s od rozpoczęcia pierwszej próby serii głównej sterownik ponownie sprawdził położenie znacznika. Na wybranej klatce znacznik znajdował się 1,70 px od środka kadru. Przy dopuszczalnym odchyleniu 4 px oznaczało to, że można pozostawić zadane kąty bez zmian. Tymczasem na klatkach zarejestrowanych tuż przed drugą decyzją i tuż po niej odległość wynosiła odpowiednio 5,60 i 5,63 px. Wszystkie trzy pomiary pochodziły z tej samej kamery, a znacznik przez cały czas pozostawał nieruchomy.

Sterownik wykorzystał klatkę zarejestrowaną 214 ms wcześniej. W tym czasie kamera kończyła obrót. Gdy znacznik przesuwał się w pobliżu środka kadru, błąd chwilowo zmalał poniżej dopuszczalnej wartości. Sterownik sprawdził położenie znacznika ponownie dopiero po kolejnych 1,8 s.

Celem pracy było ustalenie, kiedy wybór starszej klatki zmienia decyzję o kolejnym ruchu kamery i jakie ma to skutki dla czasu centrowania oraz końcowego błędu kątowego. Wiek obrazu liczę od rejestracji wybranej klatki do początku decyzji, według zegara symulacji.

W badanym układzie kamera może przejść przez położenie, w którym znacznik znajduje się w środku kadru, i zatrzymać się już poza dopuszczalnym obszarem. Z tego powodu dla oceny centrowania istotne jest, czy znacznik pozostaje w pobliżu środka również po zakończeniu ruchu.

### 1.1. Zakres badań

W środowisku Gazebo przygotowałem model gimbala z kamerą obracaną w azymucie i elewacji. Znacznik miał postać barwnej kuli widocznej w całym zakresie badanego ruchu. Stałe położenie kuli pozwoliło obliczyć kierunek od środka kamery do środka znacznika w każdej chwili próby. Kierunek ten służył do oceny dokładności. Sterownik korzystał z obrazu i odczytów położenia przegubów.

Najpierw zmierzyłem odpowiedź przegubów na zadany ruch. Na tej podstawie wybrałem do porównania zdjęcia z okolicy planowanego końca obrotu i zdjęcia dostępne tuż przed następną decyzją. W dodatkowej serii z ruchem samego azymutu sprawdziłem, jak zmieniało się położenie znacznika na klatkach dostępnych pod koniec obrotu. W próbach centrowania zmieniałem odchylenie początkowe, regułę wyboru klatki i chwilę rozpoczęcia próby względem cyklu obsługi poleceń. Czas zadanej trajektorii i okres podejmowania decyzji pozostawiłem stałe.

### 1.2. Sposób porównania prób

W serii głównej w ramach jednego uruchomienia symulatora porównywałem próby o jednakowym odchyleniu początkowym i tej samej nominalnej fazie. Od czasu uzyskanego dla starszej klatki odejmowałem czas centrowania z użyciem najnowszego dostępnego obrazu. W każdej parze porównałem też końcowe ustawienie osi optycznej.

Do analizy wykorzystałem zapis decyzji sterownika i wyniki detekcji na kolejnych klatkach. Od serii głównej zapisywałem również orientację kamery za pomocą opracowanej w tym celu wtyczki Gazebo. Ten pomiar pozwolił sprawdzić, czy różnicy czasu wyznaczonej z obrazów odpowiadała rzeczywista różnica przebiegu ruchu w symulatorze.

## 2. Przegląd literatury i podstawy teoretyczne

### 2.1. Sterowanie położeniem kamery na podstawie obrazu

Kamera na gimbalu obraca się wraz z modułem optycznym. W trakcie obrotu obraz nieruchomego znacznika przesuwa się w kadrze. Program wizyjny wyznacza zadane kąty, a osobny sterownik przegubów odpowiada za wykonanie ruchu. Taki podział zadań odpowiada hierarchicznej strukturze sterowania, którą omawiają [Hutchinson, Hager i Corke (1996, s. 655)](https://doi.org/10.1109/70.538972).

Sposób zamocowania kamery pozostawia swobodę wyboru wielkości regulowanej. W sterowaniu wizyjnym opartym na położeniu przestrzennym (PBVS) sygnał błędu wyznacza się na podstawie parametrów przestrzennych oszacowanych z obrazu, np. położenia obiektu względem kamery. W sterowaniu opartym na cechach obrazu (IBVS) uchyb można wyznaczyć bezpośrednio ze współrzędnych punktu w kadrze. Oba podejścia opisują [Chaumette i Hutchinson (2006, s. 82)](https://doi.org/10.1109/MRA.2006.250573).

Do centrowania wystarczą dwie składowe odchylenia środka znacznika od punktu zadanego. Pojedynczy pomiar tych współrzędnych określa kierunek obserwacji. Odległość pozostaje nieznana, ponieważ wszystkie punkty leżące na tym samym promieniu wychodzącym ze środka kamery mają ten sam rzut.

W ogólnym opisie IBVS macierz interakcji wiąże prędkość kamery z szybkością zmian cech obrazu. W badanym układzie sterownik przegubów przyjmuje zadane położenia kątowe. Program przelicza więc odchylenie w pikselach na dwie poprawki kątowe i dodaje je do odczytanych położeń przegubów. Termin następnego pomiaru wynika z okresu pracy programu, niezależnie od chwili zakończenia poprzedniej trajektorii.

### 2.2. Parametry kamery i położenie znacznika w obrazie

[Zhang (2000)](https://doi.org/10.1109/34.888718) przedstawił metodę wyznaczania parametrów kamery z obrazów płaskiego wzorca obserwowanego w kilku orientacjach. Uwzględnił przy tym dystorsję radialną. Na stanowisku symulacyjnym parametry wewnętrzne odczytuję z komunikatu [CameraInfo](https://github.com/ros2/common_interfaces/blob/jazzy/sensor_msgs/msg/CameraInfo.msg). Mogę w ten sposób sprawdzić zgodność rzutu obliczonego z podanych parametrów z obrazem otrzymanym z symulatora. Taki test nie mówi, z jaką dokładnością udałoby się wyznaczyć parametry kamery na podstawie zdjęć wzorca.

Do obliczenia położenia kamery na podstawie kątów przegubów potrzebne jest także położenie obu osi obrotu względem środka rzutów. [Davis i Chen (2003, rys. 2)](https://doi.org/10.1109/ICCV.2003.1238329) opisali model, w którym każda z osi obrotu może mieć dowolne położenie w przestrzeni. W gimbalu zbudowanym w Gazebo znam położenie przegubów z opisu mechanizmu. Wystarczy więc przeliczyć podane w nim przesunięcia dla aktualnych kątów. Ma to znaczenie zwłaszcza dla obrotu w azymucie, ponieważ moduł optyczny umieściłem z boku platformy.

Po wydzieleniu znacznika według barwy dysponuję zbiorem pikseli należących do jego sylwetki. Każdemu z nich przypisuję jednakową wagę. Gdybym zamiast tego uśrednił współrzędne punktów samego obrysu, wynik zależałby również od sposobu próbkowania krawędzi.

Znacznik zastosowany w symulacji ma kształt kuli. Nawet przy bezbłędnym wyznaczeniu jej konturu pozostaje pytanie, jaki punkt przestrzenny reprezentuje środek otrzymanej figury. [Luhmann (2014, s. 365)](https://doi.org/10.5194/isprsarchives-XL-5-363-2014) omawia przesunięcie środka elipsy względem rzutu środka znacznika kołowego i kulistego oraz jego wpływ na rekonstrukcję przestrzenną. W przypadku kuli promienie styczne tworzą stożek, którego oś na ogół nie pokrywa się z osią kamery. W położeniu współosiowym przesunięcie zanika. Pozwala to odróżnić wpływ perspektywy od stałego przesunięcia współrzędnych detektora. Zależność wyprowadzam w podrozdziale 2.5, aby porównać jej wartość przed wycentrowaniem i po zakończeniu ruchu.

### 2.3. Dynamika ruchu i wiek pomiaru

Od chwili wykonania zdjęcia do zakończenia ruchu upływa czas potrzebny na przetworzenie i przekazanie pomiaru, wyznaczenie poprawki oraz jej wykonanie. Podział ten ma znaczenie przy porównywaniu układów o różnych napędach. [Corke i Good (1996)](https://doi.org/10.1109/70.538973) analizowali dynamikę toru wizyjnego i manipulatora przy sterowaniu położeniem, prędkością i momentem. W badanym gimbalu czas ruchu zależy również od generatora trajektorii. Dlatego w rozdziale 4 porównuję położenie przegubu z chwilową wartością zadaną przez generator.

Czas od rejestracji obrazu do uzyskania wyniku zależy m.in. od ilości przetwarzanych danych. W modelu, który przedstawili [Henriksson i Olsson (2004, wzór 7)](https://doi.org/10.1109/RTTAS.2004.1317282), uwzględniono liczbę kamer i łączną liczbę punktów użytych do wykrywania krawędzi. W doświadczeniu z gimbalem unieruchomiłem znacznik i zachowałem te same parametry detekcji. Rzut środka kuli zmieniał położenie wyłącznie wskutek ruchu kamery.

[Yates i współautorzy (2021)](https://doi.org/10.1109/JSAC.2021.3065072) odnoszą wiek informacji do najświeższej wiadomości dostępnej u odbiorcy. W sterowniku gimbala dostępnych jest jednocześnie kilka klatek. Przykładowo, jeśli ostatni obraz ma 30 ms, a program sięga po klatkę sprzed 210 ms, do analizy decyzji przyjmuję 210 ms. Różnica 180 ms wynika w tym przykładzie z reguły odczytu bufora.

Inną wielkością jest czas reakcji całego układu. [Casini i współautorzy (2019)](https://doi.org/10.4230/LIPIcs.ECRTS.2019.6) analizowali czas odpowiedzi łańcuchów przetwarzania w ROS 2 Crystal Clemmys przy zadanym przydziale czasu procesora. W badanym układzie nie wyznaczam maksymalnego czasu obsługi komunikatu. Do czasu centrowania wliczam zarówno ruch przegubów, jak i oczekiwanie na kolejne decyzje.

[Haage (2010, s. 17)](https://www.lunduniversity.lu.se/publication/f8260536-2278-4c13-a2fb-067de37e6508) przed identyfikacją modelu ruchu wykorzystał znaczniki czasu, aby wyznaczyć położenia punktów obrazu w równych odstępach odpowiadających okresowi pracy regulatora. [Liu i współautorzy (2024)](https://doi.org/10.3390/s24144626) przewidywali zmiany tych cech na podstawie wcześniejszych obserwacji i informacji o prędkości manipulatora. W badanym programie do sterowania służy pojedyncza klatka. Po zakończeniu próby można oszacować położenie znacznika w chwili decyzji przez interpolację sąsiednich pomiarów. Takiego wyniku sterownik nie mógł wykorzystać, gdyż drugi z pomiarów pochodził już z późniejszej chwili.

Na porównanie czasów ruchu wpływa także przyjęta tolerancja. [Khan i współautorzy (2026, rys. 14)](https://doi.org/10.1155/joro/9230273) zastosowali w badaniu manipulatora w ROS 2 pasmo pięcioprocentowe. Gdybym w swoim układzie przyjął za promień pasma 5% początkowego odchylenia w obrazie, otrzymałbym 5,7 px przy odchyleniu 114 px i 11,5 px przy 230 px. Przyjąłem stały promień 4 px, aby w obu przypadkach wymagać tej samej dokładności centrowania.

W dalszej części pracy rozpatruję sytuację, w której program otrzymał już nowszy obraz, ale zgodnie z przyjętą regułą wybiera z bufora wcześniejszy. Pozwala to zmieniać wiek pomiaru bez celowego spowalniania obliczeń. W takim doświadczeniu można prześledzić, jak położenie znacznika na wybranym zdjęciu wpływa na kolejną decyzję. Nie da się na tej podstawie ocenić wydajności komputera ani łącza kamery.

### 2.4. Położenie kamery i rzut środka znacznika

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

### 2.5. Środek obszaru a rzut środka kuli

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

### 2.6. Odchylenie w obrazie i błąd kątowy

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

### 2.7. Odpowiedź przegubu na zmianę położenia zadanego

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

### 2.8. Chwila wykonania zdjęcia i chwila decyzji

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

### 2.9. Faza pierwszej decyzji względem cyklu sterownika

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

### 2.10. Wpływ progu na czas centrowania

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

### 3.2. Zależności czasowe

Wszystkie czasy podaję według zegara symulacji. W nominalnych odstępach 1,8 s program odczytuje czas $t_d$, wybiera obraz z bufora i oblicza odchylenie znacznika. Jeżeli odchylenie przekracza 4 px, publikuje zadane kąty. [Program pomiarowy](opoznienia/pomiar.py) zapisuje w dzienniku czas odczytany przed wyborem obrazu oraz wynik obliczeń. Z dziennika można zatem ustalić, przy której decyzji wysłano polecenie. Dokładna chwila jego publikacji i chwila przyjęcia przez kontroler trajektorii pozostają nieznane.

Program obsługujący przeguby sprawdza żądania ruchu co 100 ms. Przekazuje nowe położenia do kontrolera trajektorii, gdy co najmniej jedno z nich różni się od poprzednio wysłanego o 0,001 rad lub więcej. Kontroler pracuje z częstotliwością 200 Hz, a zadany czas trajektorii wynosi 1,5 s. W zestawieniach liczę polecenia wysłane przez program wizyjny. Liczba takich żądań nie przesądza o liczbie wykonanych trajektorii.

![Czas wyboru zdjęcia, odczytu stanu i drugiej decyzji w próbie 1 bloku 1](schematy/czas.svg)

Rys. 4. Przykład z pierwszej próby pierwszego bloku serii głównej. Czasy podano względem pierwszej decyzji. Obrys przerywany przedstawia założony przebieg czasowy trajektorii przy jej rozpoczęciu w najbliższym cyklu obsługi poleceń. Punkty na dolnej osi odpowiadają zarejestrowanym klatkom. Źródło własne na podstawie [dziennika decyzji](faza/seria_01/decyzje_1.csv), czasów wywołań programu obsługi i zapisu detekcji.

### 3.3. Rejestrowane wielkości

W dzienniku decyzji zapisywałem, które zdjęcie i który odczyt przegubów wykorzystał program. W osobnym pliku zachowywałem współrzędne znacznika ze wszystkich odebranych klatek. Dzięki temu dla tej samej decyzji mogłem zestawić wskazanie sterownika z położeniem znacznika na zdjęciach wykonanych tuż przed nią i tuż po niej. Na potrzeby tej analizy przechowywałem wyniki detekcji bez pełnej sekwencji obrazów RGB.

Od serii głównej zapisywałem też położenie i orientację kamery bezpośrednio w Gazebo. Zapis osi pozwala sprawdzić, czy przerwie w obserwacji towarzyszyło wyjście z pasma. Oba pomiary dotyczą tej samej symulacji. Różnią się częstotliwością próbkowania oraz tym, że wyznaczenie kierunku osi nie wymaga detekcji znacznika.

## 4. Czas odpowiedzi przegubów gimbala

### 4.1. Metoda pomiaru

Przed rozpoczęciem prób z kamerą sprawdziłem, jak długo po zakończeniu zadanej trajektorii przeguby dochodzą do położenia docelowego. W tym celu wyłączyłem sprzężenie wizyjne i podawałem kąty docelowe bezpośrednio na wejście sterownika gimbala. Generator trajektorii i interfejs pozycyjny pozostały takie jak w próbach z kamerą.

Każdą oś obracałem osobno z położenia zerowego o 0,1 lub 0,2 rad. Po każdym ruchu sprowadzałem przegub do zera. Kolejne polecenia dzieliło około 2,5 s czasu symulacji. W jednym uruchomieniu Gazebo powtórzyłem całą sekwencję trzykrotnie. Do obliczeń wykorzystałem 12 ruchów od zera, a na podstawie przebiegów powrotnych sprawdziłem warunki początkowe.

Kontroler otrzymywał od razu docelowy kąt, ale zmieniał położenie zadane stopniowo przez 1,5 s. Z komunikatów stanu odczytywałem czas, chwilowe położenie zadane oraz położenie i prędkość przegubu. Początek ruchu wyznaczała pierwsza próbka, w której położenie zadane zmieniło się względem wartości początkowej o więcej niż 0,000001 rad. Pomiar pomija zatem czas oczekiwania na przyjęcie polecenia.

Czas narastania mierzyłem między pierwszym osiągnięciem 10% i 90% amplitudy. Za koniec regulacji przyjąłem wejście w pasmo ±2% amplitudy, o ile przegub pozostał w nim do końca obserwacji przez co najmniej 0,25 s. Przeregulowanie określiłem jako największe dodatnie przekroczenie kąta docelowego podzielone przez amplitudę ruchu.

W trakcie rampy obliczałem wartość skuteczną (RMS) różnicy między chwilowym położeniem zadanym a zmierzonym. Od 1,8 do 2,0 s po rozpoczęciu rampy wyznaczałem też średni błąd bezwzględny względem kąta docelowego. Jest to kontrola po ustaleniu położenia. W pętli wizyjnej okres 1,8 s liczy się od początku decyzji, a rampa zaczyna się później.

### 4.2. Wyniki serii pomiarowej

W zapisie 12 444 komunikatów stanu mediana odstępu między próbkami wyniosła 5 ms, a największy odstęp 16 ms. W 52 przypadkach kolejny komunikat miał taki sam znacznik czasu jak poprzedni. Wyniki w tabeli 2 obliczyłem z całego zapisu. Gdy dla każdej chwili pozostawiłem tylko ostatnią próbkę, czasy narastania i regulacji nie zmieniły się w żadnej próbie, a różnica RMS nie przekroczyła 0,0023 mrad.

Tabela 2. Odpowiedź przegubów dla trajektorii trwającej 1,5 s. Źródło własne.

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

Tabela 3. Odpowiedź przegubów dla trajektorii trwającej 0,75 s. Źródło własne.

| Oś | Kąt [rad] | Czas zadany [s] | Prędkość zadana [rad/s] | Narastanie 10–90% [s] | Wejście w pasmo ±2% do końca obserwacji [s] | RMS [mrad] |
|---|---:|---:|---:|---:|---:|---:|
| Azymut | 0,1 | 0,75 | 0,133 | 0,600 | 0,800 | 5,721 |
| Azymut | 0,2 | 0,75 | 0,267 | 0,600 | 0,800 | 11,450 |
| Elewacja kamery | 0,1 | 0,75 | 0,133 | 0,604 | 0,801 | 5,717 |
| Elewacja kamery | 0,2 | 0,75 | 0,267 | 0,604 | 0,800 | 11,439 |

![Błąd nadążania przy jednakowej prędkości zadanej](dynamika/porownanie.png)

Rys. 6. Uchyb nadążania przy tej samej prędkości zadanej 0,133 rad/s. Dla każdej kombinacji kąta i czasu rampy pokazano trzy powtórzenia. Źródło własne.

Po skróceniu rampy z 1,5 do 0,75 s czas narastania zmalał z około 1,2 do 0,6 s. Przy tej samej amplitudzie RMS uchybu wzrósł około 1,95 raza. Inny wynik otrzymałem po zestawieniu dwóch ruchów o jednakowej prędkości zadanej 0,133 rad/s. Dla obrotu o 0,2 rad w 1,5 s RMS wyniósł około 5,86 mrad, a dla obrotu o 0,1 rad w 0,75 s około 5,72 mrad. W środkowej części obu ruchów uchyb był bliski 6 mrad. W krótszej próbie większą część czasu zajmowało jego początkowe narastanie.

Między 40% a 80% amplitudy podzieliłem medianę uchybu przez prędkość zadaną. Średnie tego ilorazu z trzech powtórzeń wyniosły od 44,85 do 45,33 ms. Przesunięcie rampy w czasie o około 45 ms dałoby więc na tym odcinku podobną różnicę położeń. Tego wyniku nie można utożsamiać ze zwłoką w przekazaniu polecenia. Jak wynika z podrozdziału 2.7, podobny uchyb występuje także w układzie inercyjnym.

W seriach wystąpiły odpowiednio 52 i 50 powtórzeń znacznika czasu. Po pozostawieniu tylko pierwszej lub tylko ostatniej próbki dla każdego znacznika największa zmiana RMS względem pełnego zapisu wyniosła 0,011 mrad. Ten sposób traktowania powtórzeń nie zmienia wniosku o wzroście błędu przy szybszym ruchu.

Dla każdego czasu rampy uruchomiłem symulator osobno i zachowałem stałą kolejność ruchów. Jednakową prędkość mogłem porównać tylko dla jednej pary ustawień. Wynik dotyczy dodatnich obrotów modelu sterowanego pozycyjnie.

Do prób centrowania pozostawiłem rampę 1,5 s. Zestawienie obu czasów ruchu pokazuje, dlaczego wiek obrazu trzeba rozpatrywać łącznie z przebiegiem trajektorii. Po 1,5 s od rozpoczęcia krótszej rampy położenie przegubu było już ustalone w granicach przyjętej tolerancji. Przy dłuższej rampie w tej samej chwili kończyła się dopiero zmiana kąta zadanego.

### 4.4. Skąd wynika wartość 45 ms

Dla okresu aktualizacji $T_s=5$ ms przyjąłem domyślne wzmocnienie $k=0{,}1$ z [dokumentacji gz_ros2_control](https://control.ros.org/jazzy/doc/gz_ros2_control/doc/index.html). W konfiguracji nie znalazłem innej nastawy. Podczas prób nie zapisywałem tej wartości z działającej wtyczki.

Przez $q_{r,i}$ oznaczam wartość zadaną z wiersza $i$ zapisu, a przez $\hat q_i$ położenie obliczone po wykonaniu kroku w kierunku tej wartości. Przy założeniu, że przegub przez cały okres realizuje prędkość z podrozdziału 2.7, otrzymuję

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

Drugą decyzję sterownika zaplanowałem 1,8 s po pierwszej. Gdyby ruch rozpoczął się natychmiast i trwał dokładnie 1,5 s, zdjęcie sprzed 300 ms przedstawiałoby sam koniec rampy. Zdjęcie sprzed 200 ms powstałoby już 100 ms później. O tyle właśnie mógł przesunąć się początek rampy wskutek oczekiwania na kolejny cykl obsługi poleceń. Dlatego do porównania z najnowszym obrazem wybrałem te dwie wartości.

Czas rejestracji obrazu odczytywałem z nagłówka komunikatu Image zgodnie z [definicją w ROS 2 Jazzy](https://github.com/ros2/common_interfaces/blob/jazzy/sensor_msgs/msg/Image.msg). Dla każdej decyzji zapisywałem też czas ostatniego pomiaru kątów przegubów. W próbie odniesienia program wybierał najnowszy dostępny obraz. W pozostałych pomijał klatki młodsze niż 200 albo 300 ms i wybierał najnowszą z pozostałych. Ograniczenie dotyczyło wieku zdjęcia w chwili wyboru. Program nie wprowadzał dodatkowej zwłoki w przesyłaniu obrazów.

Za przybliżone ustawienie centralne przyjąłem azymut 0,010 rad i elewację 0,139 rad. Oba kąty zmniejszałem o tę samą wartość. Dla nominalnego odchylenia $a_0$ równego 0,1 lub 0,2 rad zadawałem $\psi_0=0{,}010-a_0/\sqrt{2}$ oraz $\theta_0=0{,}139-a_0/\sqrt{2}$. Po 2,6 s sprawdzałem, czy długość wektora odchyleń obu przegubów od zadanej pozycji początkowej nie przekracza 0,0005 rad. Wielkość $a_0$ opisuje zmianę położeń przegubów. Rzeczywisty kąt między osią kamery a kierunkiem do znacznika wyznaczałem oddzielnie.

### 5.2. Czas centrowania i błąd końcowy

Próg 4 px przyjąłem jako tolerancję roboczą stanowiska. Czas potwierdzenia dobrałem równy okresowi decyzji, żeby odróżnić chwilowe przejście przez środek kadru od pozostania w paśmie do następnej możliwości korekty.

Przy ocenie czasu centrowania korzystałem ze wszystkich odebranych klatek, również tych pominiętych przez sterownik. Szukałem pierwszego odcinka trwającego co najmniej 1,8 s, w którym odchylenie na każdej klatce wynosiło najwyżej 4 px. Brak detekcji lub przerwa dłuższa niż dwa okresy kamery (2/30 s) przerywały odliczanie. Czas centrowania liczyłem od początku pierwszej decyzji do pierwszej klatki takiego odcinka. Nie doliczałem czasu potwierdzenia. Gdyby w ciągu 12 s nie udało się potwierdzić wejścia, wynik pozostałby nieokreślony.

Drugą miarą był końcowy błąd kątowy, czyli mediana kąta między osią optyczną a kierunkiem do środka kuli w ostatniej sekundzie próby. W pilotażu wyznaczyłem go z geometrii gimbala i odczytów przegubów. W kolejnych seriach wykorzystałem bezpośredni zapis osi z Gazebo (podrozdział 7.2). Przy porównaniu dwóch wersji sterownika również czas centrowania wyznaczyłem z tego zapisu, aby obie wersje ocenić według wspólnej granicy kątowej.

### 5.3. Porównanie decyzji z obrazem

Dla drugiej decyzji odszukałem ostatni obraz o czasie rejestracji nie późniejszym niż początek decyzji i pierwszy obraz późniejszy. Jeśli na obu odchylenie przekraczało 4 px, a sterownik na podstawie wybranej klatki pozostawił zadane kąty bez zmian, sprawdzałem, czy wydał polecenie w kolejnym cyklu. Taki przebieg nazywam odroczeniem korekty. W sytuacji odwrotnej sprawdzałem, czy po wysłaniu polecenia znacznik opuścił pasmo.

Obie klatki kontrolne musiały zawierać wynik detekcji i dzieliły je najwyżej dwa okresy kamery. Jeśli wskazania na tych klatkach znajdowały się po przeciwnych stronach progu, ocenę pozostawiałem nierozstrzygniętą. Sąsiednie klatki przybliżają położenie w chwili decyzji. Obraz wykonany później służy wyłącznie do analizy przebiegu.

### 5.4. Kolejność doświadczeń

W pilotażu wykonałem 18 prób. Na ich podstawie sformułowałem przewidywania, które sprawdziłem w 36 nowych próbach serii głównej. W kolejnych 12 próbach porównałem dwa kierunki rozpoczęcia ruchu, a w ostatnich 12 porównałem dwie wersje programu. W każdej serii jeden blok oznacza osobne uruchomienie Gazebo. Każdy warunek występuje raz w każdym z trzech bloków. Kilkaset klatek tej samej próby opisuje jeden przebieg ruchu.

## 6. Pilotaż wpływu wieku obrazu na centrowanie znacznika

### 6.1. Przebieg pilotażu

W każdym bloku wykonałem sześć prób, po jednej dla każdej kombinacji dwóch odchyleń początkowych i trzech reguł wyboru zdjęcia. Między blokami zmieniałem cyklicznie kolejność prób. Obserwacja trwała 12 s czasu symulacji i obejmowała siedem decyzji. W pilotażu nie ustalałem fazy pierwszej decyzji względem cyklu programu obsługującego przeguby.

W tabeli 4 podaję końcowy błąd w obrazie jako medianę odległości od punktu zadanego na klatkach z ostatniej sekundy próby. Odpowiadające mu [wyniki kątowe](opoznienia/seria_01/warunki.csv) pochodzą z odczytów przegubów.

### 6.2. Wyniki pilotażu

W 18 próbach zarejestrowałem 126 decyzji i 6434 klatki w oknach obserwacji. Na każdej odebranej klatce detektor znalazł znacznik. Wiek najnowszego dostępnego obrazu wynosił od 17 do 49 ms. Dla minimalnego wieku 200 ms uzyskałem od 201 do 232 ms, a dla 300 ms od 300 do 329 ms. Zakresy nie pokrywały się. Przed pierwszym ruchem przy każdym odchyleniu początkowym wynik detekcji był zbliżony we wszystkich wariantach wieku, odpowiednio około 114 i 230 px.

Tabela 4. Wyniki 18 prób pilotażowych w zamkniętej pętli. Źródło własne.

| Odchylenie [rad] | Wybór obrazu | Mediana czasu [s] | Zakres czasu [s] | Mediana liczby poleceń | Mediana końcowego błędu [px] |
|---|---|---:|---:|---:|---:|
| 0,1 | najnowszy | 1,511 | 1,505–1,532 | 1 | 2,33 |
| 0,1 | ≥ 200 ms | 1,544 | 1,505–1,578 | 1 | 2,33 |
| 0,1 | ≥ 300 ms | 4,911 | 4,744–6,744 | 3 | 0,56 |
| 0,2 | najnowszy | 2,368 | 2,333–2,398 | 2 | 0,06 |
| 0,2 | ≥ 200 ms | 4,143 | 4,120–4,166 | 2 | 0,15 |
| 0,2 | ≥ 300 ms | 4,976 | 4,963–5,071 | 3 | 0,73 |

![Błąd na kolejnych obrazach dla sześciu warunków doświadczenia](opoznienia/seria_01/przebiegi.png)

Rys. 7. Błąd centrowania na bieżących klatkach. Każda linia przedstawia jedną próbę. Zielone pole oznacza pasmo tolerancji. Skala pionowa jest liniowa do 4 px i logarytmiczna powyżej tej wartości. Źródło własne.

Przy odchyleniu 0,2 rad i minimalnym wieku 200 ms we wszystkich trzech blokach sterownik pominął korektę przy drugiej decyzji. W próbie 2 pierwszego bloku wybrał zdjęcie sprzed 231 ms, na którym odchylenie wynosiło 3,24 px. Na klatkach tuż przed decyzją i tuż po niej wynosiło już 5,67 i 5,70 px. Drugie polecenie pojawiło się dopiero w następnym cyklu. Liczba poleceń była taka sama jak przy najnowszym obrazie, a różnica median czasu centrowania wyniosła 1,775 s.

Przy odchyleniu 0,1 rad i minimalnym wieku 300 ms we wszystkich trzech blokach sterownik zlecił ruch, chociaż na obu klatkach kontrolnych znacznik mieścił się już w paśmie. Kamera ponownie wyszła poza pasmo. Ostatecznie ustawiła się dokładniej niż przy najnowszym obrazie, ale potrzebowała na to więcej czasu.

Przy odchyleniu 0,2 rad i tym samym minimalnym wieku także klatki kontrolne wskazywały potrzebę korekty. Różniła się jej wielkość. W pierwszym bloku odchylenie na wybranym zdjęciu wynosiło 17,97 px, a na klatkach kontrolnych około 5,6 px.

### 6.3. Wpływ przerw w rejestracji obrazu

We wszystkich 18 próbach po potwierdzonym wejściu znacznik pozostał w paśmie do końca obserwacji. W jednej z prób przy odchyleniu 0,1 rad i minimalnym wieku 300 ms potwierdzanie przerwała luka w zapisie. Gdy dopuściłem odstęp do 100 ms, wyznaczony czas zmalał z 6,744 do 4,533 s, a mediana tego wariantu z 4,911 do 4,744 s. W pozostałych 17 próbach wynik się nie zmienił. W tabeli 4 pozostawiłem pierwotne kryterium ciągłości zapisu.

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

### 7.3. Wyniki serii głównej

W 36 próbach zapisałem 252 decyzje i 12 941 klatek. Detektor znalazł znacznik na każdej z nich. W ciągu 300 ms przed pierwszą decyzją odchylenie w obrazie pozostawało stałe na wszystkich 8 lub 9 klatkach danej próby. Każda próba zakończyła się potwierdzonym wejściem do pasma bez późniejszego wyjścia.

Zmierzona faza wynosiła od 15 do 21 ms albo od 73 do 80 ms. Żadna próba nie wymagała oznaczenia odchyłki fazy powyżej 10 ms. Od pierwszej do drugiej decyzji upływało od 1800 do 1806 ms. Wiek obrazu we wszystkich decyzjach wynosił od 18 do 74 ms dla najnowszej klatki, od 201 do 265 ms dla minimum 200 ms oraz od 300 do 332 ms dla minimum 300 ms. Przy drugiej decyzji odczyt kątów przegubów miał od 1 do 11 ms.

Tabela 5. Czas centrowania i mediany różnic wewnątrz bloków serii głównej. Źródło własne.

| Odchylenie [rad] | Faza [ms] | Najnowszy [s] | ≥ 200 ms [s] | ≥ 300 ms [s] | Zmiana dla 200 ms [s] | Zmiana dla 300 ms [s] |
|---|---:|---:|---:|---:|---:|---:|
| 0,1 | 15 | 1,584 | 1,571 | 4,733 | +0,002 | +3,148 |
| 0,1 | 75 | 1,511 | 1,495 | 4,264 | −0,024 | +1,349 |
| 0,2 | 15 | 2,396 | 4,194 | 5,103 | +1,797 | +2,707 |
| 0,2 | 75 | 2,335 | 4,133 | 4,808 | +1,799 | +2,474 |

W tabeli 5 trzy środkowe kolumny zawierają mediany czasów, a dwie ostatnie mediany różnic obliczonych w blokach. Przykładowo dla 0,1 rad, fazy 75 ms i minimum 200 ms różnice wyniosły −1,567, +0,022 i −0,024 s. Ich mediana wynosi −0,024 s, choć po odjęciu czasów z tabeli otrzymuje się 1,495 − 1,511 = −0,016 s. Wszystkie 24 różnice podaję w załączniku B.

Dla każdego warunku wyznaczyłem również medianę trzech końcowych błędów kątowych z odczytu sensora w Gazebo. Każda próba ma taką samą wagę niezależnie od liczby zapisanych próbek.

Tabela 6. Końcowy błąd kątowy osi kamery w serii głównej. Źródło własne.

| Odchylenie [rad] | Faza [ms] | Najnowszy [mrad] | ≥ 200 ms [mrad] | ≥ 300 ms [mrad] |
|---:|---:|---:|---:|---:|
| 0,1 | 15 | 2,822 | 2,823 | 1,248 |
| 0,1 | 75 | 2,822 | 2,823 | 0,777 |
| 0,2 | 15 | 0,635 | 0,558 | 1,795 |
| 0,2 | 75 | 0,595 | 0,558 | 0,847 |

![Czas centrowania i obrót kamery od chwili rejestracji zdjęcia do drugiej decyzji](faza/seria_01/fazy.png)

Rys. 8. Pełne punkty przedstawiają kolejne bloki od lewej do prawej, a poziome linie ich mediany. Puste punkty wskazują zmianę wyniku po dopuszczeniu luk do 100 ms. Źródło własne.

Przy odchyleniu 0,2 rad i minimalnym wieku 200 ms w każdej z sześciu prób detektor wskazał na wybranej klatce odchylenie nieprzekraczające 4 px. Na obu zdjęciach sąsiadujących z drugą decyzją odchylenie przekraczało już 4 px. Sterownik odłożył korektę do trzeciej decyzji. W porównaniu z najnowszym obrazem czas centrowania wzrósł o 1,783 do 1,800 s przy fazie 15 ms oraz o 1,795 do 1,800 s przy fazie 75 ms. Przy odchyleniu 0,1 rad i tym samym minimalnym wieku we wszystkich sześciu próbach wystarczyło pierwsze polecenie.

Przy odchyleniu 0,2 rad i minimalnym wieku 300 ms w pięciu próbach sterownik wydał trzy polecenia, a w próbie 6 pierwszego bloku cztery. Względem najnowszego obrazu czas wzrósł o 2,618 do 3,595 s przy fazie 15 ms i o 2,473 do 2,724 s przy fazie 75 ms.

Drugie przewidywanie z pilotażu potwierdziło się w pięciu z sześciu prób. Przy 0,1 rad i minimum 300 ms sterownik zlecił ruch mimo obecności znacznika w paśmie we wszystkich trzech próbach przy fazie 15 ms i w dwóch przy 75 ms. W tej ostatniej grupie czas centrowania wynosił od 1,491 do 4,411 s. Do porównania na rys. 9 wybrałem dwie próby, w których wiek zdjęcia przy drugiej decyzji był identyczny i wynosił 314 ms.

![Przykład dwóch różnych decyzji dla klatek w jednakowym wieku](faza/seria_01/prog.png)

Rys. 9. Przykład wybrany po analizie wyników. Po lewej przebiegi wokół drugiej decyzji. Po prawej wartości użyte do porównania z progiem. Źródło własne.

W próbie 9 bloku 2 od początku próby do wykonania zdjęcia upłynęło 1491 ms, a do drugiej decyzji 1805 ms. W próbie 5 bloku 3 czasy te wyniosły 1492 i 1806 ms. Wiek zdjęć był taki sam, ale w ciągu tych 314 ms oś kamery obróciła się odpowiednio o 5,48 i 5,63 mrad. Na wybranych zdjęciach detektor wskazał 3,822 oraz 4,002 px. Na klatkach kontrolnych w obu próbach wskazania były już zbliżone i wynosiły około 2,29 i 2,32 px.

W pierwszej próbie wystarczyło jedno polecenie, w drugiej program wysłał trzy. Czasy centrowania wyniosły 1,491 i 4,264 s. W drugim przypadku wynik przekroczył próg zaledwie o 0,002 px. Jest to różnica liczb porównywanych przez program. Nie wyznacza ona dokładności detektora. Na podstawie tych dwóch prób nie da się ustalić, jaka część różnicy wskazań wynikała z przesunięcia chwili rozpoczęcia ruchu.

### 7.4. Wrażliwość wyniku i ograniczenia

Dopuszczenie przerw do 100 ms zmieniło czas w trzech z 36 prób. W bloku 1 w próbie 12 wynik zmalał z 3,062 do 1,511 s. Dla tej samej próby z ciągłego zapisu kierunku sensora otrzymałem 1,486 s przy granicy kątowej odpowiadającej 4 px. Wynik podstawowy uwzględnia brak ciągłości obserwacji. Z tego powodu nie interpretuję go jako czasu samego ruchu. Pozostałe zmiany wyniosły 0,330 i 0,891 s. Żadna nie dotyczyła porównania 0,2 rad i 200 ms z najnowszym obrazem. Dla 0,1 rad przy fazie 75 ms pojedyncza luka w wariancie odniesienia wpłynęła na różnice sparowane. Nie ma podstaw do wnioskowania o przyspieszeniu centrowania na podstawie ujemnej wartości −0,024 s.

### 7.5. Pierwsze i ostatnie wejście w pasmo kątowe

Okres decyzji i wymagany czas potwierdzenia wynosiły po 1,8 s. Po zakończeniu pomiarów sprawdziłem, czy zbliżona do tej wartości różnica czasu utrzyma się po usunięciu warunku potwierdzenia. Wykorzystałem zapis osi kamery, w którym próbki dzieliło 5 ms. Zachowałem granicę kątową odpowiadającą 4 px.

Dla każdej próby wyznaczyłem pierwszą próbkę w paśmie oraz początek ostatniego odcinka, na którym oś pozostawała w paśmie do końca dwunastosekundowej obserwacji. Drugą chwilę można wyznaczyć dopiero po zakończeniu próby. Obie porównałem z wcześniej obliczonym czasem wejścia potwierdzonego przez 1,8 s. Tej dodatkowej oceny nie uwzględniałem w pierwotnym planie.

![Pierwsze i ostatnie wejście osi kamery w pasmo dla odchylenia 0,2 rad](dyskusja/wejscia.png)

Rys. 10. Punkt pusty oznacza pierwsze wejście, pełny ostatnie wejście w tej samej próbie. Odcinek łączy dwie chwile pomiaru. Przez część tego czasu oś znajdowała się poza pasmem. Źródło własne.

W pierwszym bloku przy fazie 15 ms oś po raz pierwszy znalazła się w paśmie po 1,572 s dla najnowszej klatki i po 1,571 s dla minimum 200 ms. W obu próbach pierwszy i ostatni odczyt tego krótkiego pobytu dzieliło 65 ms. Następnie oś opuściła pasmo. Powróciła do niego odpowiednio po 2,572 i 4,366 s od początku próby. Różnica wyniosła 1,794 s.

W sześciu parach z rys. 10 różnice czasu pierwszego wejścia mieściły się między −2 a +5 ms, czyli w granicach jednego odstępu próbkowania. Dla ostatniego wejścia otrzymałem od 1,790 do 1,800 s. W każdej z 36 prób serii głównej czas ostatniego wejścia był równy czasowi wyznaczonemu z osi przy wymaganym potwierdzeniu przez 1,8 s. Wybór starszej klatki wydłużył tu powrót do pasma po jego opuszczeniu. Pierwsze przejście przez pasmo nastąpiło jeszcze przed drugą decyzją.

### 7.6. Sprawdzenie wpływu kształtu znacznika

Po zakończeniu serii sprawdziłem dodatkowo, czy rozbieżność między detekcją a rzutem środka znacznika da się wyjaśnić perspektywicznym odwzorowaniem kuli. Dla każdej próbki położenia przegubów z ostatniej sekundy próby obliczyłem rzut środka kuli i środek idealnej elipsy według zależności z podrozdziału 2.5. Największa odległość między tymi punktami we wszystkich 36 próbach wyniosła 0,0019 px po zaokrągleniu. Następnie dla każdej próby obliczyłem osobno mediany obu współrzędnych projekcji oraz detekcji i wyznaczyłem odległość między tak otrzymanymi punktami.

Tabela 7. Rozbieżność położenia środka znacznika w ostatniej sekundzie 36 prób. Źródło własne.

| Punkt odniesienia | Najmniejsza rozbieżność [px] | Największa rozbieżność [px] |
|---|---:|---:|
| Rzut środka kuli | 0,691 | 0,808 |
| Środek idealnej elipsy | 0,692 | 0,810 |

W położeniu początkowym testu projekcji uwzględnienie kształtu znacznika zmniejszyło rozbieżność o około 0,078 px. Po wycentrowaniu wpływ tej poprawki jest zbyt mały, aby wyjaśnić obserwowaną różnicę. Do sprawdzenia pozostają między innymi sposób przypisania współrzędnych środkom pikseli i przebieg krawędzi po wydzieleniu barwy. W rozdziale 8 sprawdzam pierwszą z tych możliwości na nieruchomej kamerze. [Skrypt obliczeniowy](teoria/geometria.py) korzysta z zarejestrowanych stanów przegubów i obrazów.

[Protokół](faza/Protokol.md) · [Dane, definicje miar i odtworzenie](faza/README.md)

## 8. Weryfikacja pomiaru położenia i czasu centrowania

### 8.1. Początek układu współrzędnych obrazu

Odległość między detekcją a rzutem środka kuli z tabeli 7 nie mówi, w którą stronę przesunięty był wynik. Dlatego sprawdziłem obie składowe różnicy. W ostatniej sekundzie 36 prób mediana wyniosła −0,510 px w poziomie i −0,553 px w pionie. Przesunięcie o blisko pół piksela w obu osiach nasunęło pytanie, od którego miejsca liczone są współrzędne obrazu.

Środkowe kolumny obrazu o szerokości 1280 px mają indeksy 639 i 640. Środek kadru leży między nimi, więc w układzie indeksów jego współrzędna wynosi 639,5. Jeśli zacznę mierzyć od lewej krawędzi obrazu, do środka pierwszej kolumny muszę doliczyć pół piksela. Ten sam punkt ma wtedy współrzędną 640. Dla 720 wierszy otrzymuję odpowiednio 359,5 i 360. W obu układach współrzędna pionowa rośnie w dół.

![Dwie współrzędne tego samego środka obrazu](schematy/piksele.svg)

Rys. 11. Cztery środkowe kolumny obrazu o szerokości 1280 px. Pionowa linia wyznacza środek kadru. Górny i dolny opis odnoszą się do tych samych punktów. Źródło własne.

Funkcja wyznaczająca środek obszaru w [bibliotece OpenCV](https://github.com/opencv/opencv/blob/4.6.0/modules/imgproc/src/connectedcomponents.cpp#L140-L156) uśrednia indeksy kolumn i wierszy. Sprawdziłem to na maskach kwadratów o bokach 10, 11 i 64 pikseli. W każdym przypadku wynik odpowiadał średniej arytmetycznej skrajnych indeksów. Przykład drugiego sposobu liczenia współrzędnych podaje [specyfikacja języka GLSL](https://github.com/KhronosGroup/GLSL/blob/main/chapters/variables.adoc) w opisie domyślnego położenia środków pikseli w oknie. Aby ustalić, jakie wartości otrzymuję na wyjściu symulatora, wykonałem osobny pomiar.

W pustej scenie Gazebo ustawiłem nieruchomą kamerę. Na jej osi optycznej, w odległości 5 m, umieściłem kolejno kwadratową płytkę o boku 0,30 m i kulę o promieniu 0,12 m. Dla każdego obiektu zapisałem pięć kolejnych obrazów. Detektor używany do centrowania na wszystkich dziesięciu klatkach zwrócił $(639{,}5,\ 359{,}5)$ px. W komunikacie CameraInfo punkt główny miał współrzędne $(640,\ 360)$ px. Odległość między tymi parami liczb wynosi

$$
\sqrt{0{,}5^2+0{,}5^2}=0{,}7071\ \mathrm{px}.
$$

Taką samą różnicę uzyskałem dla dwóch kształtów przy nieruchomej kamerze, bez korzystania z odczytów przegubów. Przed serią weryfikacyjną przyjąłem więc przeliczenie $u'=\hat u+0{,}5$ i $v'=\hat v+0{,}5$. Dotyczy ono sposobu zapisu współrzędnych na tym stanowisku. Dla innej kamery należałoby najpierw ustalić, w jakim układzie wyznaczono punkt główny.

### 8.2. Rozpoczęcie ruchu po przeciwnej stronie znacznika

W serii głównej przy 0,2 rad i minimum 200 ms sterownik sześciokrotnie odroczył drugą korektę. Każdy ruch rozpoczynał się po tej samej stronie znacznika. W weryfikacji powtórzyłem to ustawienie i dodałem drugie, w którym zmieniłem znaki obu odchyleń przegubów.

We wzorach z podrozdziału 5.1 przyjąłem $a_0=+0{,}2$ rad dla dotychczasowego kierunku i $a_0=-0{,}2$ rad dla przeciwnego. Kąt między osią kamery a kierunkiem do znacznika wynosił na początku odpowiednio 203,74 i 202,89 mrad. Symetryczne zmiany położeń przegubów dały zatem nieco inne odchylenia optyczne.

Pierwsze uruchomienie zakończyło się podczas inicjalizacji połączeń ROS 2, zanim program podjął pierwszą decyzję. [Kompletny zapis](weryfikacja/README.md) obejmuje trzy kolejne uruchomienia Gazebo. W każdym wykonałem w losowej kolejności cztery próby. Dla obu kierunków porównałem najnowszą klatkę z klatką w wieku co najmniej 200 ms. Przy zadanej fazie 15 ms zmierzyłem od 14 do 18 ms. Wiek zdjęć we wszystkich decyzjach wynosił odpowiednio od 20 do 56 ms i od 200 do 232 ms.

Sterownik działał tak samo jak w serii głównej. Przeliczenie współrzędnych o pół piksela zastosowałem dopiero przy analizie zapisu.

### 8.3. Porównanie pomiaru z geometrią

W każdej próbie porównałem dwa okresy postoju, ostatnie 300 ms przed pierwszą decyzją i ostatnią sekundę obserwacji. Dla każdego okresu obliczyłem osobno mediany współrzędnych środka wykrytego obszaru i środka elipsy wyznaczonego z geometrii. Następnie obliczyłem odległość między tymi punktami. W tabeli 8 podaję mediany odległości z sześciu prób dla każdego kierunku.

Tabela 8. Mediany rozbieżności dla dwóch kierunków startu w weryfikacji. Źródło własne.

| Kierunek startu | Okno pomiaru | Przed przeliczeniem [px] | Po przeliczeniu [px] |
|---|---|---:|---:|
| Dotychczasowy | Przed ruchem | 0,679 | 0,043 |
| Przeciwny | Przed ruchem | 0,739 | 0,032 |
| Dotychczasowy | Ostatnia sekunda | 0,725 | 0,032 |
| Przeciwny | Ostatnia sekunda | 0,750 | 0,047 |

Dla wszystkich 12 prób mediana odległości w ostatniej sekundzie zmalała z 0,736 do 0,041 px. Największa odległość po przeliczeniu wyniosła 0,053 px. Podobną poprawę uzyskałem przed ruchem, ponad 220 px od środka kadru. Zmiana początku układu współrzędnych wyjaśnia zatem większość rozbieżności w obu położeniach.

Wartość 0,041 px opisuje zgodność dwóch sposobów wyznaczania położenia na podstawie wielu próbek. Nie określa dokładności pojedynczej detekcji ani ustawienia osi. W pozostałej różnicy mogą się mieścić skutki odwzorowania krawędzi kuli na siatce pikseli, progowania barwy i uproszczeń modelu geometrycznego. Ich udziału nie rozdzieliłem.

![Porównanie położeń i sparowane czasy centrowania](weryfikacja/seria_02/weryfikacja.png)

Rys. 12. Po lewej odległość między detekcją a środkiem idealnej elipsy przed przeliczeniem współrzędnych i po nim. Poziome kreski oznaczają mediany z 12 prób. Po prawej każda linia łączy dwie próby z tego samego bloku i kierunku startu. Źródło własne.

### 8.4. Czas centrowania i przebieg drugiej korekty

Zarejestrowałem 4317 klatek i 84 decyzje. Detektor odnalazł znacznik na każdej klatce. We wszystkich 12 próbach po potwierdzonym wejściu znacznik pozostał w paśmie do końca obserwacji. Dopuszczenie przerw do 100 ms nie zmieniło żadnego z wyznaczonych czasów.

Tabela 9. Czasy i liczba poleceń w sześciu parach weryfikacyjnych. Źródło własne.

| Kierunek startu | Blok | Najnowszy obraz [s] | Minimum 200 ms [s] | Różnica [s] | Liczba poleceń dla starszych zdjęć |
|---|---:|---:|---:|---:|---:|
| Dotychczasowy | 1 | 2,411 | 4,637 | 2,226 | 3 |
| Dotychczasowy | 2 | 2,410 | 4,190 | 1,780 | 2 |
| Dotychczasowy | 3 | 2,394 | 4,639 | 2,245 | 3 |
| Przeciwny | 1 | 2,474 | 4,704 | 2,230 | 3 |
| Przeciwny | 2 | 2,461 | 4,671 | 2,210 | 3 |
| Przeciwny | 3 | 2,476 | 4,259 | 1,783 | 2 |

W każdej parze użycie starszego obrazu wydłużyło czas centrowania. Mediana różnic wyniosła 2,226 s dla dotychczasowego kierunku oraz 2,210 s dla przeciwnego. Sprawdziłem również czas wejścia do pasma kątowego na podstawie orientacji kamery odczytanej z Gazebo. Także według tego kryterium czas wzrósł we wszystkich sześciu parach, o 1,797–2,242 s. Końcowy błąd kątowy z Gazebo mieścił się w zakresie 0,558–0,745 mrad. Dla dotychczasowego kierunku mediany przy najnowszym i starszym obrazie wyniosły odpowiednio 0,635 i 0,608 mrad, a dla przeciwnego 0,717 i 0,713 mrad. Przy trzech parach dla każdego kierunku nie rozstrzygam, czy tak małe różnice końcowe są powtarzalne.

Przy najnowszym obrazie w każdej próbie wystarczyły dwa polecenia. Przy starszym obrazie tylko w dwóch z sześciu prób wystąpiło oczekiwane odroczenie drugiej korekty. Po jednym takim przypadku zaobserwowałem dla każdej strony startu. Różnice czasu wyniosły 1,780 oraz 1,783 s. W pozostałych czterech próbach drugie polecenie wysłano bez odroczenia, ale następnie potrzebne było jeszcze trzecie. W tych parach czas wzrósł o 2,210–2,245 s.

Po pierwszym bloku porównałem też kierunki wektorów odchylenia. W próbie 4 tego bloku zdjęcie sprzed 232 ms wskazywało przesunięcie $(-3{,}38,\ -2{,}72)$ px. Na klatkach tuż przed decyzją i tuż po niej odczytałem $(3{,}62,\ 4{,}28)$ i $(3{,}64,\ 4{,}32)$ px. Wszystkie trzy odległości przekraczały 4 px, lecz obie składowe zmieniły znak. Przy trzeciej decyzji odległość wynosiła już 9,87 px.

We wszystkich sześciu próbach ze starszym obrazem wektor z wybranej klatki tworzył kąt rozwarty z każdym z dwóch wektorów kontrolnych. Dotyczyło to również dwóch prób z odroczeniem. W nich odległość na wybranym zdjęciu nie przekraczała 4 px, więc sterownik w ogóle nie wykorzystał kierunku wektora do zadania ruchu. Dopiero zestawienie kierunku z wynikiem porównania z progiem pozwala rozróżnić oba przebiegi.

### 8.5. Wpływ przeliczenia współrzędnych na decyzję o korekcie

Po przeliczeniu współrzędnych zmienił się wynik porównania z progiem 4 px w trzech z dwunastu klatek wykorzystanych do drugiej decyzji. We wszystkich trzech przypadkach sterownik korzystał ze starszego obrazu. Dwa wskazania spadły poniżej progu, a jedno wzrosło powyżej niego.

Przeliczenie tych klatek pomija wpływ pierwszego polecenia. Zmiana współrzędnych już na początku próby prowadzi do wyznaczenia innych kątów zadanych. Po obrocie kamery znacznik może więc znaleźć się w innym miejscu kadru. Z tego powodu obie wersje programu porównałem jeszcze w osobnych próbach w zamkniętej pętli (podrozdział 9.5).

[Plan przed pomiarami](weryfikacja/Protokol.md) · [Dane i sposób odtworzenia obliczeń](weryfikacja/README.md)

## 9. Dyskusja wyników

### 9.1. Przyczyna odroczenia drugiego polecenia

Dla odchylenia 0,2 rad w serii głównej sterownik wydawał dwa polecenia zarówno przy najnowszym obrazie, jak i przy minimum 200 ms. Różnił się moment podjęcia decyzji o drugiej korekcie. W pierwszym przypadku przypadała ona po około 1,8 s, w drugim po 3,6 s. Przy odchyleniu 0,1 rad w obu wariantach wystarczało jedno polecenie. Okres programu wyjaśnia wielkość zwłoki po pominięciu korekty. Pozostaje wyjaśnić, dlaczego sterownik ją pominął.

W pierwszej próbie serii głównej, opisanej we wstępie, program obsługujący przeguby sprawdził żądania ruchu 85 ms po rozpoczęciu próby (rys. 4). Gdyby rampa zaczęła się dokładnie wtedy, zakończyłaby się po 1585 ms. Zdjęcie pochodziło z chwili 1586 ms. Różnica 1 ms dotyczy obliczonego terminu zakończenia rampy. Z zapisu osi wynika, że w ciągu 214 ms od wykonania zdjęcia do drugiej decyzji kamera obróciła się jeszcze o 6,44 mrad.

Po zakończeniu badań zestawiłem czas rejestracji każdej z sześciu starszych klatek z zapisem kierunku osi. Przy fazie 15 ms wszystkie trzy zdjęcia wykonano 15 ms po pierwszej próbce w paśmie. W chwilach rejestracji błąd kątowy wynosił od 0,947 do 1,072 mrad. Zarówno odczyt z obrazu, jak i położenie osi wskazywały wtedy na prawidłowe ustawienie. Do chwili decyzji kamera zdążyła opuścić pasmo.

Przy fazie 75 ms zdjęcia powstały od 79 do 83 ms po pierwszej próbce w paśmie. Od pierwszej do ostatniej próbki w trakcie tego przejścia upłynęło 65 ms. W bloku 2 znacznik czasu zdjęcia pokrywał się z pomiarem kąta. Błąd wynosił 4,127 mrad przy granicy 3,608 mrad, a detektor wskazywał 3,81 px przy granicy 4 px. W pozostałych dwóch blokach obie próbki kąta sąsiadujące z chwilą rejestracji przekraczały granicę. Nie interpolowałem kąta między nimi. W tej grupie trzeba więc uwzględnić również sposób obliczania odchylenia na obrazie (podrozdział 9.4).

Część obrotu po wykonaniu zdjęcia można wyjaśnić uchybem nadążania. W rozdziale 4 iloraz uchybu i prędkości zadanej wynosił około 45 ms w środkowej części rampy. Po jej zakończeniu prędkość zadana spada do zera, więc taki iloraz traci sens. W próbach centrowania zapisałem początek każdej decyzji i jej wynik. Brakuje dokładnych chwil publikacji i przyjęcia polecenia oraz przebiegu położenia zadanego. Nie mogę zatem rozdzielić wpływu oczekiwania na początek ruchu i uchybu nadążania.

### 9.2. Dodatkowy ruch w serii weryfikacyjnej

W serii głównej przy odchyleniu 0,2 rad i minimalnym wieku klatki 200 ms sterownik za każdym razem odkładał drugie polecenie o jeden cykl. W serii weryfikacyjnej zdarzyło się to tylko w dwóch z sześciu prób ze starszym obrazem. W pozostałych czterech sterownik wysłał drugie polecenie już po 1,8 s, a następnie musiał wykonać jeszcze jedną korektę. Dwa z tych czterech przypadków wystąpiły przy pierwotnym kierunku ruchu. Odwrócenie kierunku nie wyjaśnia więc różnicy między seriami.

Porównałem dokładniej próby z takim samym odchyleniem 0,2 rad, dotychczasowym kierunkiem, fazą nominalną 15 ms i minimalnym wiekiem obrazu 200 ms. W serii głównej podczas drugiej decyzji wykorzystano zdjęcia w wieku 213, 213 i 214 ms. W serii weryfikacyjnej było to 232, 222 i 230 ms w kolejności bloków. Przy wieku 222 ms odczytano 2,01 px i wstrzymano korektę. Przy 232 i 230 ms odczytano odpowiednio 4,34 i 4,18 px, a przy trzeciej decyzji błąd na wybranym obrazie przekroczył 9 px. O wyniku porównania z progiem decydowało położenie znacznika na konkretnej klatce. Rozpatrywane przedziały wieku w obu seriach nie pokrywają się. Nie da się na tej podstawie wyznaczyć granicznego wieku zdjęcia ani oddzielić wpływu jego wieku od innych różnic w przebiegu prób.

[Liu i współautorzy (2024)](https://doi.org/10.3390/s24144626) wykorzystali wcześniejsze obserwacje i pomiary prędkości manipulatora do dostrajania parametrów predyktora. W moim programie decyzja zależy od położenia na jednej klatce. Porównanie z rys. 9 pokazuje, jakiej informacji wtedy brakuje. Mimo jednakowego wieku obu klatek kamera wykonała po ich rejestracji różne obroty. Wielkość tych obrotów odtworzyłem z zapisu symulatora po zakończeniu próby. Nie badałem skuteczności predykcji.

### 9.3. Czas centrowania a końcowy błąd kątowy

Przy najnowszej klatce i odchyleniu początkowym 0,1 rad sterownik kończył centrowanie po jednym poleceniu. Mediana błędu końcowego wyniosła 2,822 mrad dla obu faz. Po zwiększeniu początkowego odchylenia do 0,2 rad sterownik wydawał jeszcze jedno polecenie. Po nim mediana błędu wynosiła 0,635 mrad przy fazie 15 ms i 0,595 mrad przy fazie 75 ms. Mniejszy błąd po starcie z dalszej pozycji jest zgodny z regułą zatrzymania. Sterownik pozostawia bez dalszej korekty każde wskazanie do 4 px. W tych próbach po drugim ruchu oś znalazła się bliżej środka pasma niż po jednym ruchu z mniejszego odchylenia.

Przy fazie 15 ms wybór klatki w wieku co najmniej 300 ms wydłużył centrowanie w każdym bloku. Dla odchylenia 0,1 rad towarzyszył temu spadek mediany błędu końcowego z 2,822 do 1,248 mrad. Dla 0,2 rad mediana wzrosła z 0,635 do 1,795 mrad (tabela 6). Na podstawie samego czasu centrowania nie można więc przewidzieć, z jakim błędem kamera zakończy centrowanie.

Dla minimalnego wieku 200 ms i odchylenia 0,2 rad w serii głównej błąd końcowy był mniejszy niż przy najnowszej klatce we wszystkich sześciu parach, o 0,030 do 0,107 mrad. W serii weryfikacyjnej przy tej samej wartości bezwzględnej odchylenia w trzech parach zmalał, a w trzech wzrósł. Zmiany wyniosły od −0,050 do +0,027 mrad. W obu seriach powtórzyło się wydłużenie czasu, natomiast kierunek zmiany błędu końcowego nie był stały.

### 9.4. Wpływ sposobu pomiaru na wyznaczony czas centrowania

Po rozpoznaniu przesunięcia o pół piksela sprawdziłem ponownie chwile wejścia do pasma na wszystkich zapisanych klatkach serii głównej i weryfikacyjnej. Do obu składowych błędu dodałem po 0,5 px i ponownie zastosowałem promień 4 px oraz czas potwierdzenia 1,8 s. Jest to analiza dodatkowa wykonana po zakończeniu badań. Zmieniłem wyłącznie sposób oceny zarejestrowanych trajektorii. Polecenia pozostały takie, jakie rzeczywiście wysłano w symulacji.

W tabeli podaję najmniejszą i największą różnicę czasu w parach dla odchylenia o wartości bezwzględnej 0,2 rad. Od czasu uzyskanego przy minimalnym wieku 200 ms odjąłem czas dla najnowszego obrazu. W serii głównej sześć par pochodzi z dwóch faz, a w weryfikacyjnej z dwóch kierunków startu. Każda seria obejmuje trzy uruchomienia Gazebo.

Tabela 10. Zakres wydłużenia czasu centrowania przy zastosowaniu trzech kryteriów oceny. Źródło własne.

| Kryterium wejścia | Seria główna [s] | Weryfikacja [s] |
|---|---:|---:|
| Obraz, pierwotna definicja | 1,783–1,800 | 1,780–2,245 |
| Obraz po przeliczeniu współrzędnych | 1,764–1,816 | 1,813–2,263 |
| Kierunek osi z Gazebo | 1,790–1,800 | 1,797–2,242 |

W każdej parze z tabeli 10 starszy obraz wiązał się z dłuższym czasem centrowania według wszystkich trzech kryteriów. Są to trzy oceny tych samych ruchów. Również w 12 próbach weryfikacyjnych czas potwierdzonego wejścia osi pokrywał się z czasem ostatniego wejścia przed końcem obserwacji (podrozdział 7.5).

Osobno sprawdziłem, jak zmieniłoby się samo porównanie z progiem na zdjęciu użytym do drugiej decyzji. W serii głównej wynik zmienił stronę progu w czterech z 36 prób. Trzy z nich stanowiły cały zestaw dla odchylenia 0,2 rad, fazy 75 ms i minimalnego wieku 200 ms. Odległości 3,91, 3,81 i 3,74 px po przeliczeniu wyniosły odpowiednio 4,61, 4,52 i 4,45 px. Na każdej z tych trzech klatek zmiana sposobu liczenia błędu wystarczyłaby do wydania polecenia. Czwarty przypadek dotyczył wyniku 4,002 px z rys. 9. Po przeliczeniu otrzymałem 3,296 px. Zestawienie obejmuje te same zdjęcia w obu obliczeniach. Wpływ pierwszego polecenia na położenie kamery sprawdziłem w osobnej serii opisanej w podrozdziale 9.5.

Przy mniejszym odchyleniu początkowym znaczenie miała także ciągłość rejestracji. Dla 0,1 rad, fazy 75 ms i minimalnego wieku 200 ms w pierwszym bloku otrzymałem różnicę −1,567 s. Po dopuszczeniu przerw między klatkami do 100 ms różnica wyniosła −0,016 s, a przy ocenie z kierunku osi +0,001 s. Przyczyną tak dużej zmiany było późniejsze potwierdzenie wejścia do pasma w próbie odniesienia. Z kolei przy minimalnym wieku 300 ms, tym samym odchyleniu i tej samej fazie w jednym z trzech bloków różnica czasu wyniosła zaledwie 0,003 s. Wobec nominalnego odstępu 0,033 s między zdjęciami nie przypisuję tej pojedynczej różnicy znaczenia praktycznego.

[Zestawienie różnic wewnątrz bloków](dyskusja/roznice.csv) · [Sposób przeliczenia](dyskusja/README.md)

### 9.5. Porównanie dwóch wersji sterownika w zamkniętej pętli

Do ponownego doświadczenia wybrałem odchylenie +0,2 rad i fazę 75 ms. Właśnie dla tego ustawienia przeliczenie trzech zdjęć z serii głównej zmieniło wynik porównania z progiem. Chciałem sprawdzić, czy po zmianie programu kamera wykona korektę już przy drugiej decyzji.

Wersja A obliczała odchylenie tak jak w rozdziałach 6 do 8. W wersji B do obu współrzędnych środka maski dodałem po 0,5 px i odjąłem współrzędne punktu głównego z CameraInfo. Tak wyznaczony wektor wykorzystywałem od pierwszej decyzji zarówno do sprawdzenia progu, jak i do obliczenia zadanych kątów. Oznaczenia A i B dotyczą tu wyłącznie programu. Masa i momenty bezwładności były stałe.

Przed pomiarami zapisałem [plan porównania](wspolrzedne/Protokol.md). W każdym z trzech uruchomień Gazebo przeprowadziłem cztery próby w losowej kolejności. Dla każdej wersji wybierałem raz najnowszy dostępny obraz, a raz obraz o wieku co najmniej 200 ms. Przed każdą próbą przywracałem początkowe ustawienie kamery. Zmierzone fazy wyniosły od 75 do 81 ms. Do oceny obu wersji przyjąłem wspólne kryterium kątowe z Gazebo. Za czas wejścia uznałem początek pierwszego pobytu w paśmie 3,608 mrad trwającego co najmniej 1,8 s.

Tabela 11. Mediany czasu wejścia i końcowego błędu kątowego z trzech prób. Wiek dotyczy zdjęcia użytego w drugiej decyzji. Źródło własne.

| Wersja | Wybór zdjęcia | Zakres wieku [ms] | Czas [s] | Kąt końcowy [mrad] | Odroczenia |
|---|---|---:|---:|---:|---:|
| A | najnowsze | 42 do 52 | 2,509 | 0,616 | 0/3 |
| B | najnowsze | 27 do 36 | 2,327 | 0,023 | 0/3 |
| A | minimum 200 ms | 210 do 221 | 4,300 | 0,558 | 3/3 |
| B | minimum 200 ms | 227 do 232 | 4,122 | 0,096 | 3/3 |

![Błąd ustawienia osi dla dwóch wersji sterownika i dwóch sposobów wyboru zdjęcia](wspolrzedne/seria_01/porownanie.png)

Rys. 13. Fragment czterech przebiegów z pierwszego bloku. Pionowe linie oznaczają nominalne chwile drugiej i trzeciej decyzji. Punkt na każdej krzywej oznacza początek potwierdzonego pobytu w paśmie. Źródło własne.

Podczas pierwszego obrotu oś na krótko znalazła się w paśmie, po czym je opuściła. W pierwszym bloku przy minimalnym wieku 200 ms program A wykorzystał zdjęcie sprzed 210 ms. Odczytał na nim 3,803 px. Po przeliczeniu tego zdjęcia według reguły B otrzymałem 4,507 px. Tymczasem w osobnej próbie program B wykorzystał zdjęcie sprzed 231 ms, na którym odczytał 3,007 px. Na dwóch klatkach sąsiadujących z chwilą decyzji odległość wynosiła już 5,684 i 5,692 px. Program B odroczył więc korektę tak samo jak A.

We wszystkich sześciu próbach ze starszym obrazem drugie polecenie wysłano dopiero przy trzeciej decyzji, około 3,6 s od rozpoczęcia pomiaru. Przy najnowszym obrazie następowało to około 1,8 s od początku. W każdej próbie program wysłał łącznie dwa polecenia centrowania. W obrębie bloków wybór starszego zdjęcia wydłużał czas w A o 1,788 do 1,793 s, a w B o 1,790 do 1,795 s. Mediany różnic wyniosły odpowiednio 1,793 i 1,795 s.

We wszystkich sześciu parach ostatnie wejście osi w pasmo nastąpiło wcześniej w wersji B. W tych 12 próbach także pokrywało się ono z początkiem pierwszego pobytu trwającego co najmniej 1,8 s. W każdym bloku od wyniku B odjąłem wynik A. Dla najnowszego obrazu mediana różnic czasu wyniosła −182 ms, a końcowego błędu kątowego −0,592 mrad. Dla minimum 200 ms otrzymałem odpowiednio −180 ms i −0,463 mrad. Poszczególne pary zestawiłem w załączniku B.

Różnicę ustawienia kamery widać już przy drugiej decyzji. Kąt odchylenia osi wynosił wtedy od 5,777 do 5,786 mrad w A i od 5,143 do 5,150 mrad w B. W chwili drugiej decyzji oś w wersji B była więc bliżej granicy pasma. Od początku decyzji, w której program wydał drugie polecenie, do wejścia w pasmo upłynęło od 700 do 712 ms w A i od 516 do 526 ms w B. Przy najnowszym obrazie była to druga decyzja, przy starszym trzecia. Krótszy czas do przekroczenia granicy nie dowodzi zmiany dynamiki przegubów.

Oceniając ruch wyłącznie z obrazów, w drugim bloku uzyskałbym dla starszych zdjęć przeciwny wynik. W B odstęp 99 ms między klatkami z chwil 4,807 i 4,906 s przerwał potwierdzanie. Przy dopuszczalnej przerwie 2/30 s czas w B był o 577 ms dłuższy niż w A. Przy dopuszczalnej przerwie 100 ms był o 182 ms krótszy. Z ciągłego zapisu osi otrzymałem w tej parze skrócenie o 180 ms. Ten przykład pokazuje, jak przerwa w obserwacji może zmienić nawet znak porównania dwóch wersji.

Przy drugiej decyzji najnowsza klatka w B była o 15 do 16 ms młodsza niż w A. Przy minimum 200 ms była z kolei o 11 do 21 ms starsza. W żadnym z tych porównań zakresy wieku się nie pokrywały. Mogę więc porównać przebiegi obu wersji programu, ale nie potrafię przypisać całej różnicy wskazań na wybranych klatkach samemu przeliczeniu współrzędnych.

[Próby i opis obliczeń](wspolrzedne/README.md) · [Różnice w parach](wspolrzedne/seria_01/pary.csv)

### 9.6. Obraz przy obrocie samego azymutu

Żeby oddzielić zmianę wskazania od skutków kolejnej korekty, po zakończeniu prób centrowania wykonałem w Gazebo dodatkową serię. Ustawiłem elewację kamery na 0,139 rad i zadałem obrót w azymucie od −0,090 do 0,010 rad. Po wysłaniu tego polecenia program tylko rejestrował ruch. Do chwili zakończenia obserwacji nie podawał następnej poprawki.

Dla tej samej zmiany kąta przyjąłem dwa czasy trajektorii, 1,50 i 0,75 s. Chwilę oceny pozostawiłem w obu przypadkach 1,80 s po wydaniu polecenia. Po krótszej rampie nawet najwcześniejsza z rozpatrywanych klatek powinna już przedstawiać postój. Po dłuższej spodziewałem się różnicy zależnej od tego, kiedy sterownik zaczął wykonywać polecenie.

Dla każdego obrotu wybrałem ostatnie klatki odebrane do 1,50, 1,60 i 1,80 s. Za czas odbioru przyjąłem wskazanie zegara symulacji na początku obsługi obrazu w programie. W próbach centrowania kryterium wyboru dotyczyło czasu wykonania zdjęcia. Tutaj celowo użyłem czasu odbioru, który można odczytać także przy pracy z kamerą bez dostępu do chwili ekspozycji. Od współrzędnej poziomej z ostatniej klatki odejmowałem wynik z każdej wcześniejszej i brałem wartość bezwzględną. Nie interpolowałem położenia między obrazami.

![Położenie znacznika na kolejnych klatkach przy obrocie w azymucie](jedna_os/obraz/klatki.png)

Rys. 14. Pierwsze podejście w bloku 1. Linie pionowe oznaczają terminy wyboru klatek. Pełne punkty i wycinki po prawej dotyczą ruchu trwającego 1,50 s. Nad wycinkami podano czas odbioru i wynik detekcji. Linia przerywana na obrazach przechodzi przez środek kadru. Źródło własne.

W dłuższym ruchu z rys. 14 wartość zadana przestała się zmieniać po 1,590 s. Klatkę odebraną w chwili 1,597 s wykonano w 1,580 s, jeszcze przed końcem rampy. Między tą klatką a odebraną w 1,793 s środek znacznika przesunął się o 4,11 px. Ta różnica opisuje zmianę między dwoma obrazami. Próg 4 px z prób centrowania dotyczył odległości od środka kadru na jednym obrazie.

Po pilotażu wykonałem pięć zaplanowanych par prób. W każdej parze oba czasy ruchu sprawdziłem przy tej samej zadanej fazie wysłania komendy. W kolejnych parach wynosiła ona 15, 75, 45, 75 i 15 ms. Na tych dziesięciu przebiegach sprawdziłem dodatkowo model z podrozdziału 4.4. Iloraz uchybu i prędkości wynosił od 44,84 do 45,44 ms. Po dziesięciu zapisach od końca rampy (49–53 ms) pozostawało od 34,67 do 34,87% uchybu. Do tego sprawdzenia nie zmieniałem współczynnika modelu.

W każdym z pięciu bloków w przynajmniej jednym przebiegu wystąpił odstęp między zdjęciami lub odbiorami powyżej 66,7 ms w oknie od 0,5 s przed poleceniem do 2,4 s po nim. Dlatego powtórzyłem całe pary. Limit jednego powtórzenia technicznego na blok przyjąłem w trakcie pierwszej pary po stwierdzeniu przerw w pilotażu. Tylko powtórzenie piątej pary spełniło kryterium ciągłości dla obu ruchów. Przy dłuższej rampie zmiana wyniosła w tej parze 6,65 px dla 200 ms i 11,60 px dla 300 ms, a przy krótszej w obu przypadkach 0 px. Jedna para nie wystarcza do oceny powtarzalności.

Osobno zestawiłem wszystkie pierwsze podejścia. Żaden z 30 terminów wyboru obrazu nie przypadł w przerwie odbioru dłuższej niż 66,7 ms. Poniższe wyniki opisują dostępne klatki mimo nieciągłości w innych częściach zapisu. W pięciu ruchach z dłuższą rampą położenie zadane osiągało wartość końcową od 1,529 do 1,590 s po komendzie. Dla odstępu 200 ms otrzymałem zmiany od 1,07 do 6,66 px z medianą 2,16 px, a dla 300 ms od 9,19 do 11,64 px z medianą 9,27 px. Cały obrót przesuwał znacznik o 113,07 px. Rzeczywiste odstępy między wykonaniem wybranych zdjęć wynosiły odpowiednio 198 do 231 ms oraz 297 do 330 ms. Po krótszej rampie nawet najwcześniejsze z tych zdjęć pochodziło z postoju. We wszystkich pięciu obrotach różnice wynosiły wtedy 0 px. Również na obu dziesięciosekundowych postojach w każdej próbie 95. percentyl przesunięcia dla obu odstępów wynosił 0 px.

W powtórzeniu pierwszego bloku wystąpiła przerwa, która objęła oba wcześniejsze terminy. Jedną klatkę odebrałem po 1,499 s, a następną po 1,607 s. Zarówno do 1,50 s, jak i do 1,60 s ostatnim dostępnym obrazem było więc to samo zdjęcie. Dla obu odstępów otrzymałem 11,04 px. W tym czasie kamera wciąż się obracała.

W pierwszych podejściach wynik zależał od chwili wyboru obrazu. Gdy przesunąłem wszystkie trzy terminy o 33,3 ms wcześniej, mediana dla dłuższej rampy i odstępu 200 ms wzrosła z 2,16 do 4,28 px. Po przesunięciu o tyle samo w drugą stronę zmalała do 1,10 px. Zmiana wskazania była widoczna, gdy wcześniejsza klatka przedstawiała jeszcze ruch. Sama różnica czasu między zdjęciami nie wystarcza do przewidzenia zmiany wskazania. W tej próbie program nie korygował położenia, więc z przesunięcia w pikselach nie wyznaczam czasu centrowania.

Po obejrzeniu zapisów sprawdziłem dodatkowo, czy doszedłbym do tego samego wyniku, stosując kryterium wieku z prób centrowania. Spośród klatek odebranych do 1,80 s wybierałem wówczas najpóźniej wykonaną do 1,60 lub 1,50 s. W pierwszych pięciu próbach z dłuższą rampą zmieniło to wybór w trzech z dziesięciu porównań. Różnice wskazań zmalały w nich o 2,43 do 2,53 px.

W powtórzeniu z przerwą od 1,499 do 1,607 s zdjęcie odebrane na końcu przerwy wykonano w 1,587 s. W chwili oceny było już w buforze i miało 213 ms. Przy wymaganym wieku co najmniej 200 ms skorzystałbym więc z tego zdjęcia. Zamiast 11,04 px otrzymałem 3,58 px. Różnica między tymi wynikami powstała na tym samym nagraniu. Przy porównaniu z kamerą, dla której znam tylko czas odbioru, tę samą regułę odbioru trzeba zastosować po obu stronach.

### 9.7. Zakres stosowalności wyników

Porównanie wersji programu ograniczyłem do ustawienia, dla którego przeliczenie zapisanych klatek zmieniało decyzję we wszystkich trzech blokach serii głównej. Nie sprawdzałem wersji B przy fazie 15 ms, przy której w serii weryfikacyjnej pojawiał się dodatkowy ruch. Z tego powodu wynik dla fazy 75 ms nie rozstrzyga, czy zmiana współrzędnych zmniejszyłaby również liczbę poleceń w tamtych warunkach.

W doświadczeniu zmieniałem wiek klatki pobieranej z bufora. Nominalny okres decyzji pozostawał równy 1,8 s. W rzeczywistym układzie wydłużenie obliczeń może przesunąć również chwilę podjęcia decyzji lub spowodować utratę kolejnych obrazów. Tych zjawisk nie wymuszałem. Przyjęte wartości 200 i 300 ms pozwoliły porównać klatki z okolicy planowanego końca ruchu trwającego 1,5 s. Przy innym czasie trajektorii zdjęcie w tym samym wieku może przedstawiać wcześniejszą lub późniejszą fazę obrotu.

Każdy wariant centrowania powtórzyłem w trzech uruchomieniach Gazebo. Przy tej samej fazie i tym samym odchyleniu porównania dla minimum 200 i 300 ms mają wspólną próbę odniesienia. Wyniki obu porównań są więc powiązane. Nawet przy kilkuset klatkach na próbę do oceny powtarzalności danego wariantu pozostają trzy przebiegi.

We wszystkich próbach centrowania środek kuli zajmował to samo miejsce względem podstawy. Odległość od kamery zmieniała się nieznacznie podczas jej obrotu. Położenia początkowe przegubów leżały na jednej przekątnej w przestrzeni ich kątów. Próg 4 px i okres decyzji 1,8 s były ustawieniami stanowiska. Nie porównywałem ich z innymi nastawami. Nie wiem więc, jak często odroczenie wystąpiłoby przy innym progu lub krótszym okresie decyzji. W Gazebo mogłem sprawdzić kierunek osi bez użycia detektora. Obraz i kierunek pochodzą jednak z tego samego modelu, co ogranicza ocenę dokładności do symulacji.

## 10. Wnioski końcowe

W serii głównej wybór starszego zdjęcia miał największe znaczenie po pierwszym wejściu osi kamery w pasmo tolerancji. Przy odchyleniu 0,2 rad porównałem najnowszą klatkę z klatką w wieku co najmniej 200 ms. W sześciu parach serii głównej różnice czasu pierwszego wejścia osi w pasmo nie przekroczyły 5 ms. W obu wariantach oś po chwili opuściła pasmo. Przy starszym obrazie ostatnie wejście następowało o 1,790 do 1,800 s później.

We wszystkich sześciu próbach ze starszą klatką sterownik uznał odchylenie za dopuszczalne i odłożył drugie polecenie do następnego cyklu. Przy fazie 15 ms w chwili wykonania zdjęcia oś rzeczywiście znajdowała się w paśmie, które opuściła przed decyzją. Przy fazie 75 ms pomiar kąta wskazywał na przekroczenie granicy już w okolicy wykonania zdjęcia. W tych trzech próbach samo przesunięcie początku współrzędnych zmieniało ocenę tej samej klatki. Nie można więc tłumaczyć wszystkich odroczeń wyłącznie ruchem kamery między wykonaniem zdjęcia a decyzją.

Przy odchyleniu 0,1 rad i tych samych dwóch regułach wyboru klatki wystarczało jedno polecenie. W serii głównej różnice czasu wyznaczonego z orientacji kamery mieściły się w granicach od −5 do +5 ms. O tym, czy wiek zdjęcia miał znaczenie dla czasu centrowania, decydowało więc również położenie kamery po pierwszym obrocie.

W serii weryfikacyjnej przy odchyleniach +0,2 i −0,2 rad centrowanie przy starszym obrazie trwało dłużej we wszystkich sześciu parach. Przewidywanie, że przy obu kierunkach sterownik za każdym razem odłoży korektę, nie potwierdziło się. W dwóch próbach ją odłożył, a w czterech wydał drugie polecenie już przy drugiej decyzji. W tych czterech przypadkach odchylenia na wybranym zdjęciu i na klatkach kontrolnych przekraczały próg, ale ich wektory tworzyły kąt rozwarty. Po drugim poleceniu potrzebne było jeszcze trzecie.

Rozbieżność między detekcją a rzutem geometrycznym miała w dużej mierze przyczynę w sposobie przypisania współrzędnych środkom pikseli. Po przesunięciu obu współrzędnych o pół piksela mediana rozbieżności w ostatniej sekundzie 12 prób weryfikacyjnych zmalała z 0,736 do 0,041 px. Zmieniłem wtedy wyłącznie sposób oceny zapisanych danych. Błąd ustawienia osi w tych samych próbach wynosił od 0,558 do 0,745 mrad.

Po wprowadzeniu przeliczenia do sterownika powtórzyłem pomiary dla odchylenia +0,2 rad i fazy 75 ms. Błąd końcowy zmalał we wszystkich sześciu parach. Mediana spadku wyniosła 0,592 mrad dla najnowszej klatki i 0,463 mrad dla minimalnego wieku 200 ms. Skrócenie czasu potwierdzonego wejścia osi kamery w pasmo tolerancji wynosiło od 178 do 185 ms. Przy starszej klatce obie wersje nadal odkładały drugie polecenie. Rzeczywisty wiek klatek różnił się między wersjami, co ogranicza ocenę wpływu samej zmiany współrzędnych.

W dodatkowej próbie z ruchem samego azymutu skrócenie trajektorii pozostawiło więcej czasu na postój przed oceną. Po zatrzymaniu kamery odczyty z trzech wybranych klatek były jednakowe. Porównując różne układy, trzeba zatem znać również chwilę zakończenia ruchu względem chwili wykonania zdjęcia.

Z wydłużenia centrowania nie wynika pogorszenie końcowego ustawienia kamery. Przy minimalnym wieku 300 ms i fazie 15 ms czas wzrósł dla obu odchyleń początkowych, a końcowy błąd kątowy zmalał dla 0,1 rad i wzrósł dla 0,2 rad. Wyniki centrowania dotyczą wyboru klatki z bufora przy trajektorii trwającej 1,5 s i nominalnym okresie decyzji 1,8 s. Nie wyznaczają dopuszczalnego opóźnienia kamery w urządzeniu rzeczywistym.

## Bibliografia

### Publikacje naukowe

Casini D., Blaß T., Lütkebohle I., Brandenburg B. B. (2019). [Response-Time Analysis of ROS 2 Processing Chains Under Reservation-Based Scheduling](https://doi.org/10.4230/LIPIcs.ECRTS.2019.6). *31st Euromicro Conference on Real-Time Systems*, LIPIcs, 133, s. 6:1–6:23.

Chaumette F., Hutchinson S. (2006). [Visual Servo Control. I. Basic Approaches](https://doi.org/10.1109/MRA.2006.250573). *IEEE Robotics and Automation Magazine*, 13(4), s. 82–90.

Corke P. I., Good M. C. (1996). [Dynamic Effects in Visual Closed-Loop Systems](https://doi.org/10.1109/70.538973). *IEEE Transactions on Robotics and Automation*, 12(5), s. 671–683.

Davis J., Chen X. (2003). [Calibrating Pan-Tilt Cameras in Wide-Area Surveillance Networks](https://doi.org/10.1109/ICCV.2003.1238329). *Proceedings of the Ninth IEEE International Conference on Computer Vision*, t. 1, s. 144–149.

Haage M. (2010). [On the Programming and System Integration of Robots in Flexible Manufacturing](https://www.lunduniversity.lu.se/publication/f8260536-2278-4c13-a2fb-067de37e6508). Rozprawa doktorska, Lund University. ISBN 978-91-7473-050-0.

Henriksson D., Olsson T. (2004). [Maximizing the Use of Computational Resources in Multi-Camera Feedback Control](https://doi.org/10.1109/RTTAS.2004.1317282). *10th IEEE Real-Time and Embedded Technology and Applications Symposium*, s. 360–367.

Hutchinson S., Hager G. D., Corke P. I. (1996). [A Tutorial on Visual Servo Control](https://doi.org/10.1109/70.538972). *IEEE Transactions on Robotics and Automation*, 12(5), s. 651–670.

Khan M. M., Nahiyan M. H. A., Rahman M. S., Anik F. I. (2026). [Manipulator Control Using CSRT Algorithm in Image-Based Visual Servoing Technique and ROS 2 Tools](https://doi.org/10.1155/joro/9230273). *Journal of Robotics*, 2026(1), art. 9230273.

Liu C., Ye C., Shi H., Lin W. (2024). [Discrete-Time Visual Servoing Control with Adaptive Image Feature Prediction Based on Manipulator Dynamics](https://doi.org/10.3390/s24144626). *Sensors*, 24(14), art. 4626.

Luhmann T. (2014). [Eccentricity in Images of Circular and Spherical Targets and its Impact to 3D Object Reconstruction](https://doi.org/10.5194/isprsarchives-XL-5-363-2014). *The International Archives of the Photogrammetry, Remote Sensing and Spatial Information Sciences*, XL-5, s. 363–370.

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

## Załącznik A. Zestawienie danych i programów

Dane z prób centrowania i pierwotnych pomiarów przegubów oraz odpowiadający im kod pochodzą z wersji 19431b1b73afa7f795916062ec45b65de7f11e48 repozytorium PiotrIdz/dev_ws. Ścieżki podaję względem katalogu głównego projektu. Dodatkowe obliczenia i serię jednoosiową z obrazem wymieniam osobno. Do odtworzenia tabel i wykresów wystarczą zapisane dane. Wykresy przygotowałem w Pythonie, korzystając z biblioteki Matplotlib. Nowe uruchomienie symulatora może zmienić chwile dostępności zdjęć.

**Geometria.** Plik camera_projection.csv i program praca/teoria/geometria.py służą do porównania rzutu środka kuli ze środkiem jej sylwetki. Wyniki prób z szumem na jednej klatce i z dociążeniem modułu optycznego są dostępne w materiałach pomocniczych. W próbach centrowania nie dodawałem szumu ani nie zmieniałem masy.

**Dynamika.** W katalogu praca/dynamika zapisano przebiegi zadane i zmierzone, wyniki dla poszczególnych osi oraz porównanie wariantów obciążenia. Pomiar 04 jest wspólny dla analizy czasu trajektorii i porównania obciążenia.

**Model dyskretny.** Wyniki z podrozdziału 4.4 odtwarza program praca/jedna_os/kontrola.py z wersji 4effd69. Plik kontrola.csv zawiera różnice położeń i czasy od osiągnięcia końcowej wartości zadanej dla sześciu ruchów z pomiarów 02 i 04.

**Obrót w azymucie z obrazem.** W katalogu praca/jedna_os/obraz zamieściłem plan, wyniki wszystkich podejść, przebiegi zadane i zmierzone oraz obrazy od sekundy przed poleceniem do trzech sekund po nim. Program podsumowanie.py zestawia próby i powtórzenia techniczne. Program wykres.py odtwarza rys. 14 z zapisu pierwszej pary. Dwa podejścia wstępne oraz dwie serie z pilotażem i pięcioma parami w każdej dały razem 26 zapisów. Przy zamykaniu serwera po zapisie występował błąd procesu Gazebo. Z archiwów odczytałem ponownie 3100 klatek RGB i sprawdziłem zgodność detekcji z wynikami zapisanymi podczas ruchu.

**Centrowanie.** Pilotaż znajduje się w praca/opoznienia/seria_01, seria główna w praca/faza/seria_01, weryfikacja w praca/weryfikacja/seria_02, a porównanie wersji programu w praca/wspolrzedne/seria_01. W obrębie serii próbę identyfikują łącznie numer bloku i numer ruchu. Pliki z nazwą obrazy zawierają współrzędne detekcji. W tych seriach centrowania nie przechowywałem pełnych obrazów z ruchu.

**Widok stanowiska.** Trzy pliki PNG w katalogu praca/stanowisko pochodzą z osobnego uruchomienia Gazebo. Do wykonania rys. 2 dodałem do świata dwie zewnętrzne kamery. Nie korzystałem z nich w pomiarach.

**Kontrola wyników.** W katalogu praca/dyskusja skrypt kontrola_czasu.py ponownie ocenia czas z obrazów w serii głównej i weryfikacyjnej. Po zamknięciu pomiarów dodałem skrypt wejscia.py. Z 60 zapisów osi odtwarza on pierwsze, potwierdzone i ostatnie wejście w pasmo. Zestawia także czas zdjęcia użytego przy drugiej decyzji z czasem pomiaru kąta. Tworzy plik wejscia.csv oraz rys. 10. W pilotażu zapisów osi nie było. Plany i opis prób znajdują się przy danych [serii głównej](faza/README.md), [weryfikacji](weryfikacja/README.md) i [porównania wersji programu](wspolrzedne/README.md).

**Model i programy.** W katalogu src/rws_1 znajdują się opis modelu, świat, konfiguracja sterowania, wtyczka pomiarowa i program centrowania. W katalogu src/rws_control znajduje się program obsługi poleceń przegubów. Pliki pomiarowe i skrypty analizy są powiązane z tą wersją modelu.

## Załącznik B. Wyniki porównań w poszczególnych blokach

W tabeli 12 od czasu centrowania dla starszego obrazu odjąłem czas dla najnowszej klatki w tym samym bloku. Czasy wyznaczyłem z kolejnych obrazów przy dopuszczalnej przerwie 2/30 s. Dwa wiersze z tą samą fazą i tym samym odchyleniem mają w każdym bloku wspólną próbę odniesienia.

Tabela 12. Różnice czasu centrowania w serii głównej. Źródło własne.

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

W tabeli 13 od wyniku wersji B odjąłem wynik wersji A. Obie wersje oceniłem na podstawie kierunku osi kamery w Gazebo. Ujemna różnica czasu oznacza wcześniejsze wejście w pasmo w B, a ujemna różnica błędu oznacza dokładniejsze ustawienie końcowe. Ostatnia kolumna dotyczy rzeczywistego wieku klatki przy drugiej decyzji.

Tabela 13. Różnice między wersjami B i A dla odchylenia +0,2 rad i fazy 75 ms. Źródło własne.

| Wybór klatki | Blok | Różnica czasu [ms] | Różnica błędu [mrad] | Różnica wieku [ms] |
|---|---:|---:|---:|---:|
| Najnowsza | 1 | −181 | −0,573 | −15 |
| Najnowsza | 2 | −182 | −0,592 | −16 |
| Najnowsza | 3 | −185 | −0,611 | −16 |
| Minimum 200 ms | 1 | −184 | −0,463 | +21 |
| Minimum 200 ms | 2 | −180 | −0,462 | +16 |
| Minimum 200 ms | 3 | −178 | −0,463 | +11 |

Zestawienia sporządziłem na podstawie [różnic w serii głównej](dyskusja/roznice.csv) i [porównań obu wersji programu](wspolrzedne/seria_01/pary.csv). Mediany obliczyłem przed zaokrągleniem wyników poszczególnych prób.
