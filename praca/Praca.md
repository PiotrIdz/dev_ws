# Wpływ wieku obrazu na czas i dokładność centrowania nieruchomego znacznika przez dwuosiowy gimbal w środowisku Gazebo

Piotr Idźkowski

## Streszczenie

**Wpływ wieku obrazu na czas i dokładność centrowania nieruchomego znacznika przez dwuosiowy gimbal w środowisku Gazebo**

Podczas obrotu kamery położenie nieruchomego znacznika w obrazie może się zmienić na tyle, że sterownik wykorzystujący starszą klatkę pominie potrzebną korektę. W pracy zbadałem, w jakich warunkach wybór starszego obrazu wydłuża centrowanie i jak wpływa na końcowe ustawienie osi optycznej.

W środowisku Gazebo zbudowałem model dwuosiowego gimbala z kamerą. Program w ROS 2 wyznaczał środek barwnego obszaru i co 1,8 s sprawdzał, czy odchylenie przekracza 4 px. Z bufora pobierał najnowszy dostępny obraz lub ostatnią klatkę o wieku co najmniej 200 albo 300 ms. W serii głównej wykonałem 36 prób przy dwóch odchyleniach początkowych i dwóch fazach rozpoczęcia pomiaru względem cyklu obsługi poleceń. Wynik z obrazu porównałem z kierunkiem osi kamery odczytanym bezpośrednio z symulatora.

Dla odchylenia 0,2 rad w każdej z sześciu par serii głównej centrowanie trwało dłużej po wybraniu obrazu w wieku co najmniej 200 ms. Mediany różnic czasu wyznaczonego z obrazów wyniosły 1,797 i 1,799 s dla poszczególnych faz. Przy odchyleniu 0,1 rad w analogicznym porównaniu wystarczało jedno polecenie, a różnice czasu wyznaczonego z orientacji kamery nie przekraczały 5 ms co do wartości bezwzględnej.

W osobnej serii weryfikacyjnej zaobserwowałem zarówno odroczenie korekty, jak i wykonanie dodatkowego ruchu. Po ujednoliceniu współrzędnych detektora i kamery końcowy błąd kątowy zmalał we wszystkich sześciu parach serii porównawczej. Przy starszym obrazie obie wersje programu nadal odraczały korektę o jeden okres decyzji. Wyniki dotyczą nieruchomego znacznika i przyjętych czasów pracy układu symulacyjnego.

**Słowa kluczowe**  sterowanie wizyjne, wiek obrazu, gimbal dwuosiowy, błąd kątowy, Gazebo

## Abstract

**Effect of Image Age on the Time and Accuracy of Centering a Stationary Marker with a Two-Axis Gimbal in Gazebo**

As a camera rotates, a stationary marker can move far enough across the image for a controller using an older frame to skip a necessary correction. This study examines when selecting an older frame increases centering time and how it affects the final orientation of the optical axis.

I developed a two-axis camera gimbal model in Gazebo. A ROS 2 node located the centroid of a colored region and checked every 1.8 s whether its displacement exceeded 4 pixels. It selected either the latest available frame or the most recent frame at least 200 or 300 ms old. The main experiment comprised 36 trials with two initial offsets and two starting phases relative to the command polling cycle. I compared the image measurements with the optical axis direction recorded directly in the simulator.

At an initial offset of 0.2 rad, selecting a frame at least 200 ms old increased centering time in all six pairs of the main experiment. The median paired increases measured from images were 1.797 and 1.799 s for the two phases. At 0.1 rad, a single command sufficed under both frame selection rules in the same comparison. The absolute differences in centering time measured from camera orientation did not exceed 5 ms.

A separate verification series revealed two mechanisms behind longer centering times. The controller either deferred a correction or issued an additional command. Aligning the detector and camera coordinate conventions reduced the final angular error in all six pairs of a subsequent comparison. With older frames, both controller versions still deferred the correction by one decision period. These findings apply to a stationary marker and the timing parameters of the simulated system.

**Keywords**  visual servoing, image age, two-axis gimbal, angular error, Gazebo

## 1. Cel i zakres pracy

Podczas obrotu kamery nieruchomy znacznik przesuwa się w obrazie. Jeśli na zdjęciu znajdował się akurat w środku kadru, sterownik może zrezygnować z korekty, mimo że do chwili podjęcia decyzji kamera zdążyła obrócić się dalej. Po ustaniu ruchu nawet znacznie starsze zdjęcie może nadal poprawnie opisywać położenie znacznika.

Celem pracy jest ustalenie, jak początkowe odchylenie kamery i wiek obrazu wpływają na czas centrowania nieruchomego znacznika oraz na końcowy błąd kątowy osi optycznej. Wiek obrazu wyznaczam jako różnicę między chwilą decyzji a znacznikiem czasu wybranej klatki. Obie wartości odczytuję w czasie symulacji.

Porównuję położenie środka znacznika w obrazie, kierunek osi optycznej odczytany w Gazebo oraz położenia przegubów względem wartości zadanych. Mogę dzięki temu rozróżnić zmianę wyniku detekcji przy nieruchomej kamerze i zmianę wynikającą z ruchu napędu. Okres decyzji i zadany czas trajektorii pozostają stałe.

### 1.1. Pytania badawcze i sposób oceny

Za punkt odniesienia przyjąłem pracę z najnowszą klatką dostępną na początku decyzji. W obrębie każdego bloku łączyłem w pary próby o tym samym odchyleniu początkowym i tej samej nominalnej fazie, różniące się regułą wyboru klatki. W serii głównej sprawdzałem, czy różnica czasów ma ten sam znak w kolejnych uruchomieniach symulatora. Następnie ustalałem, przy której decyzji rozeszły się przebiegi i czy po zakończeniu ruchu pozostała różnica ustawienia osi.

Dwa pytania wynikły z przebiegu badań. Czy po zmianie strony rozpoczęcia ruchu powtórzy się przyczyna wydłużenia czasu zaobserwowana w serii głównej? Czy po ujednoliceniu współrzędnych detektora i kamery zmieni się działanie sterownika? Pierwsze pytanie sprawdziłem w rozdziale 8. Drugie wymagało ponownego wykonania ruchów obiema wersjami programu, co opisuję w podrozdziale 9.5.

### 1.2. Zakres opracowania

Na potrzeby doświadczenia przygotowałem model gimbala, program wyboru zdjęcia i rejestracji decyzji oraz wtyczkę zapisującą kierunek osi kamery po kroku symulacji. W analizie zestawiłem zdjęcie użyte przez sterownik z klatkami sąsiadującymi z chwilą decyzji i z zapisem orientacji. Dzięki temu mogłem rozpoznać, kiedy program czekał na następny cykl, kiedy zlecał dodatkowy ruch, a kiedy wydłużenie zmierzonego czasu wynikało z przerwy w rejestracji obrazów.

## 2. Przegląd literatury i podstawy teoretyczne

### 2.1. Sterowanie położeniem kamery na podstawie obrazu

Na pojedynczym zdjęciu można sprawdzić, czy środek znacznika pokrywa się ze środkiem kadru. Gdy kamera wykonuje ruch, trzeba jeszcze ustalić, przy jakim jej położeniu powstało zdjęcie. W badanym układzie sterownik może otrzymać poprawny wynik pomiaru już po tym, jak znacznik przesunął się w obrazie na drugą stronę osi optycznej. Z tego względu osobno rozpatruję sposób wyznaczania położenia znacznika i chwilę wykorzystania tej informacji.

[Hutchinson, Hager i Corke (1996)](https://doi.org/10.1109/70.538972) porządkują układy sterowania wizyjnego między innymi według miejsca zamocowania kamery oraz wielkości wykorzystywanej w sprzężeniu zwrotnym. Na moim stanowisku kamera jest zamocowana na ruchomym członie. Wykonanie polecenia zmienia więc jednocześnie kierunek obserwacji i warunki kolejnego pomiaru. Gdybym tę samą kamerę zamocował na nieruchomej podstawie i obserwował przez nią ruch gimbala, środek nieruchomego znacznika pozostawałby w tym samym miejscu kadru. Do oceny ruchu potrzebowałbym wówczas dodatkowej informacji o położeniu modułu optycznego.

[Chaumette i Hutchinson (2006)](https://doi.org/10.1109/MRA.2006.250573) opisują zadanie regulacji za pomocą różnicy między bieżącymi a zadanymi wartościami wybranych cech. W sterowaniu opartym na obrazie (IBVS) takimi cechami mogą być współrzędne punktu w obrazie. W sterowaniu opartym na położeniu przestrzennym (PBVS) na podstawie pomiarów wizyjnych odtwarza się położenie i orientację obiektu względem kamery. Rozróżnienie to ma znaczenie przy interpretacji danych z symulatora. Znam położenie środka znacznika w świecie Gazebo i korzystam z niego podczas oceny dokładności. O potrzebie ruchu decyduję na podstawie dwóch współrzędnych uzyskanych z obrazu. Do wyznaczenia położeń zadanych wykorzystuję jeszcze ogniskowe i odczyt przegubów.

W ogólnym opisie IBVS macierz interakcji wiąże prędkość kamery ze zmianami cech obrazu. W badanym programie wyznaczam dwie poprawki kątowe i po dodaniu ich do odczytanych położeń przekazuję wartości zadane do układu pozycjonowania przegubów. W kolejnej chwili decyzji sprawdzam odchylenie na wybranym zdjęciu. Program nie czeka na potwierdzenie zakończenia poprzedniej trajektorii. Zastosowanie dwóch współrzędnych nie wystarcza do odtworzenia pełnego położenia obiektu w przestrzeni. Wszystkie punkty leżące na tym samym promieniu wychodzącym ze środka kamery mają ten sam rzut.

### 2.2. Co można wyznaczyć z obrazu znacznika

[Zhang (2000)](https://doi.org/10.1109/34.888718) przedstawił metodę wyznaczania parametrów kamery z obrazów płaskiego wzorca obserwowanego w kilku orientacjach. Uwzględnił przy tym dystorsję radialną. Na stanowisku symulacyjnym parametry wewnętrzne odczytuję z komunikatu [CameraInfo](https://github.com/ros2/common_interfaces/blob/jazzy/sensor_msgs/msg/CameraInfo.msg). Mogę w ten sposób sprawdzić zgodność rzutu obliczonego z podanych parametrów z obrazem otrzymanym z symulatora. Taki test nie mówi, z jaką dokładnością udałoby się wyznaczyć parametry kamery na podstawie zdjęć wzorca.

W kamerze obracanej w dwóch osiach trzeba też znać położenie tych osi względem środka rzutów. [Davis i Chen (2003)](https://doi.org/10.1109/ICCV.2003.1238329) opisali model, w którym każda z osi obrotu może mieć dowolne położenie w przestrzeni. W gimbalu zbudowanym w Gazebo znam położenie przegubów z opisu mechanizmu. Wystarczy więc przeliczyć podane w nim przesunięcia dla aktualnych kątów. Ma to znaczenie zwłaszcza dla obrotu w azymucie, ponieważ moduł optyczny umieściłem z boku platformy.

Osobną kwestią jest wybór punktu, którego współrzędne mierzę. [Tahri i Chaumette (2005)](https://doi.org/10.1109/TRO.2005.853500) rozpatrują momenty wyznaczane z układu punktów oraz z obszaru ograniczonego konturem. Ich praca dotyczy obiektów płaskich. W moim przypadku korzystam z momentów obszaru, ponieważ po rozdzieleniu barw mam do dyspozycji zbiór pikseli należących do znacznika. Gdybym zachował tylko obrys i uśrednił współrzędne jego punktów, wagi poszczególnych części obrazu zależałyby również od sposobu próbkowania brzegu.

Znacznik zastosowany w symulacji ma kształt kuli. Nawet przy bezbłędnym wyznaczeniu jej konturu pozostaje pytanie, jaki punkt przestrzenny reprezentuje środek otrzymanej figury. [Luhmann (2014)](https://doi.org/10.5194/isprsarchives-XL-5-363-2014) omawia przesunięcie środka elipsy względem rzutu środka znacznika kołowego i kulistego oraz jego wpływ na rekonstrukcję przestrzenną. W przypadku kuli promienie styczne tworzą stożek, którego oś na ogół nie pokrywa się z osią kamery. W położeniu współosiowym przesunięcie zanika. Pozwala to odróżnić wpływ perspektywy od stałego przesunięcia współrzędnych detektora. Zależność wyprowadzam w podrozdziale 2.5, aby porównać jej wartość przed wycentrowaniem i po zakończeniu ruchu.

### 2.3. Dynamika ruchu i aktualność pomiaru w literaturze

[Corke i Good (1996)](https://doi.org/10.1109/70.538973) analizują wpływ dynamiki toru wizyjnego i manipulatora na zachowanie układu ze sprzężeniem zwrotnym. Rozpatrują między innymi trzy warianty wewnętrznej pętli regulacji, w których steruje się odpowiednio położeniem, prędkością lub momentem. W przypadku gimbala między obliczeniem poprawki a zmianą obrazu pracuje jeszcze generator trajektorii. Zanim oceniłem centrowanie na podstawie kolejnych zdjęć, osobno zarejestrowałem przebieg zadany przez ten generator i ruch przegubu. Dzięki temu mogłem ustalić, jaka część czasu odpowiedzi wynika z przyjętego sposobu zadawania ruchu.

[Bengtsson, Haage i Johansson (2002)](https://doi.org/10.1016/S1474-6670(17)33946-0) rozpatrują zmienne opóźnienia w zadaniu chwytania poruszającego się obiektu. W takim doświadczeniu w czasie oczekiwania na pomiar mogą zmienić się położenia zarówno obiektu, jak i kamery. Utrzymując znacznik w stałym miejscu, mogę przypisać zmianę jego idealnego rzutu ruchowi samej kamery. Pozostałe różnice między obrazami mogą pochodzić między innymi ze sposobu odwzorowania krawędzi i wyznaczania środka.

[Liu i współautorzy (2024)](https://doi.org/10.3390/s24144626) wykorzystują wcześniejsze obserwacje cech obrazu i informacje o prędkości w metodzie przewidywania zmian tych cech. W ich rozwiązaniu uwzględniono dynamikę manipulatora o sześciu stopniach swobody. W badaniu gimbala porównuję położenia znacznika zapisane przed ruchem, w trakcie ruchu i po jego zakończeniu. Obrót kamery pomiędzy wykonaniem zdjęcia a decyzją znam dopiero po zarejestrowaniu tego odcinka ruchu. Mogę więc sprawdzić, na ile tłumaczy on różnicę położeń w obrazie. Do oceny przewidywania położenia należałoby ograniczyć dostępne dane do tych, które były znane w chwili sporządzania prognozy.

W literaturze dotyczącej przesyłania danych [Yates i współautorzy (2021)](https://doi.org/10.1109/JSAC.2021.3065072) określają wiek informacji na podstawie czasu wytworzenia najświeższej informacji dostępnej odbiorcy. W moim doświadczeniu odbiorca przechowuje kilka obrazów. Może już dysponować nową klatką, a do obliczeń pobrać wcześniejszą. W dalszej części pracy podaję wiek wybranej klatki. Z tego powodu nawet w dwóch próbach o jednakowym czasie przesyłania obrazów mogę uzyskać różny wiek pomiaru wykorzystanego przez sterownik.

[Casini i współautorzy (2019)](https://doi.org/10.4230/LIPIcs.ECRTS.2019.6) analizują czas odpowiedzi łańcuchów przetwarzania w ROS 2 przy określonym sposobie przydziału czasu procesora. Ich analiza dotyczy wersji Crystal Clemmys. [Günzel i współautorzy (2023)](https://doi.org/10.4230/LIPIcs.ECRTS.2023.10) wykazują równoważność maksymalnego wieku danych i maksymalnego czasu reakcji po przejściu danych przez cały rozpatrywany łańcuch po raz pierwszy. Wynik ten dotyczy wartości maksymalnych dla przepływu danych. W moich pomiarach czas centrowania obejmuje również ruch mechanizmu i może objąć kilka kolejnych decyzji. Z największego wieku klatki zarejestrowanego w serii nie da się bezpośrednio wyznaczyć tego czasu.

[Henriksson i Olsson (2004)](https://doi.org/10.1109/RTTAS.2004.1317282) wiążą czas uzyskania estymaty między innymi z liczbą kamer i liczbą punktów użytych do wykrywania krawędzi. W takim układzie zwiększenie liczby pomiarów może poprawić estymację kosztem późniejszego udostępnienia wyniku. W moim doświadczeniu detektor w każdej próbie przetwarza obraz o tej samej rozdzielczości. Zmieniam regułę odczytu bufora, dlatego z wyników nie wyznaczam czasu potrzebnego na przetworzenie zdjęcia.

Inną możliwość powiązania obrazu z zegarem sterownika opisuje [Haage (2010, rozdz. 2)](https://fileadmin.cs.lth.se/cs/Personal/Mathias_Haage/phdthesis_mathias_C5.pdf). Przy zmiennych odstępach między obserwacjami autor wykorzystuje znaczniki czasu do przeliczenia przebiegów cech obrazu na siatkę czasu regulatora. W moim programie do sterownika trafia pomiar z jednej wybranej klatki. Interpolacja dwóch zdjęć wokół decyzji służy wyłącznie późniejszej analizie. W chwili podejmowania decyzji drugie z tych zdjęć mogło jeszcze nie istnieć.

Istotny jest też sposób określenia końca ruchu. [Khan i współautorzy (2026)](https://doi.org/10.1155/joro/9230273) w badaniu manipulatora sterowanego w ROS 2 stosują pięcioprocentowe pasmo przy ocenie czasu regulacji. W zadaniu centrowania interesuje mnie ta sama dopuszczalna odległość od środka kadru niezależnie od punktu startu. Przykładowo 5% początkowego odchylenia równego 114 px daje 5,7 px, a dla 230 px już 11,5 px. Przyjąłem stały promień 4 px. Zmiana odchylenia początkowego nie zmienia wtedy dopuszczalnego obszaru końcowego.

Z porównania tych prac wynika wybór dwóch chwil, które analizuję szczegółowo. Pierwszą jest rejestracja obrazu użytego do drugiej decyzji. Drugą jest początek tej decyzji. W odstępie między nimi kamera może jeszcze wykonywać pierwsze polecenie. Sprawdzam, czy po obu stronach tego odstępu wynik pomiaru prowadzi do tej samej decyzji o potrzebie dalszego ruchu. Jest to pytanie o konkretny układ z okresową korektą położenia i ustalonym progiem błędu.

### 2.4. Położenie kamery i rzut środka znacznika

Przyjmuję układ związany z podstawą gimbala. W położeniu zerowym oś $x$ jest skierowana do przodu, $y$ w lewo, a $z$ do góry. Kąt obrotu platformy oznaczam przez $\psi$, a kąt elewacji modułu optycznego przez $\theta$. Dodatnia elewacja oznacza skierowanie kamery w górę. Macierze $R_z$ i $R_y$ opisują obroty wokół odpowiednich osi zgodnie z regułą prawej dłoni. Orientację korpusu kamery względem podstawy opisuję macierzą

$$
Q=R_z(\psi)R_y(-\theta).
$$

Położenie przegubu elewacji względem początku układu podstawy przy zerowym azymucie określa wektor $b=(0,\ -0{,}40,\ 0{,}59)^T$ m. Od przegubu do środka kamery pozostaje przesunięcie $d=(0{,}14,\ 0,\ -0{,}04)^T$ m wyrażone w układzie modułu. Położenie środka kamery $C$ i kierunek jej osi optycznej $a$ wynoszą

$$
C=R_z(\psi)b+Qd,\qquad a=Q(1,0,0)^T.
$$

Przy zerowych kątach otrzymuję $C=(0{,}14,\ -0{,}40,\ 0{,}55)^T$ m. Widać stąd, że przy obrocie platformy środek kamery zatacza łuk. Jeżeli w obliczeniach zmieniłbym sam kierunek osi, pominąłbym zmianę miejsca obserwacji. Wpływ takiego uproszczenia zależy od odległości do znacznika.

![Położenie przegubów i kamery w dwóch rzutach](schematy/geometria.svg)

Rys. 1. Geometria gimbala przy zerowych kątach. O oznacza początek układu podstawy, B początek układu przegubu elewacji, a C środek kamery. W widoku bocznym punkty O i B mają tę samą współrzędną poziomą. Przesunięcie poprzeczne widać w rzucie z góry. Źródło własne na podstawie [opisu mechanizmu](../src/rws_1/description/robot_core.xacro).

Niech $P$ będzie środkiem kuli w układzie podstawy. Najpierw wyrażam wektor do znacznika w układzie korpusu kamery, obliczając $h=Q^T(P-C)$. Zgodnie z [konwencją osi optycznych ROS](https://github.com/ros-infrastructure/rep/blob/master/rep-0103.rst) współrzędne punktu w układzie optycznym mają postać $(X,Y,Z)=(-h_y,-h_z,h_x)$. Współrzędna $X$ rośnie w prawo, $Y$ w dół, a $Z$ wzdłuż kierunku patrzenia. Głębokość $Z$ jest rzutem wektora do znacznika na oś optyczną. Jest równa odległości od środka kamery tylko dla punktu leżącego na tej osi przed kamerą.

Dla modelu kamery otworkowej bez dystorsji, przy $Z>0$, współrzędne rzutu środka kuli są równe

$$
u_0=c_x+f_x\frac{X}{Z},\qquad v_0=c_y+f_y\frac{Y}{Z}.
$$

Wielkości $f_x$ i $f_y$ oznaczają ogniskowe wyrażone w pikselach, a $(c_x,c_y)$ jest punktem głównym. Dla środkowego znacznika przy zerowych kątach otrzymuję $X=-0{,}05$ m, $Y=-0{,}70$ m i $Z=4{,}86$ m. Obie współrzędne poprzeczne są ujemne. Znacznik powinien być widoczny powyżej środka obrazu i nieco na lewo. Jest to prosta kontrola znaków w przekształceniu współrzędnych.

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

Przesunięcie ma kierunek od punktu głównego na zewnątrz obrazu. Przy stałej głębokości maleje proporcjonalnie do odległości rzutu od punktu głównego. Dla kuli leżącej na osi optycznej znika całkowicie. Jest to przydatna własność przy ocenie wyników końcowych. Jeżeli po wycentrowaniu wciąż występuje niemal stała różnica między detekcją a rzutem, można sprawdzić, jaką część tej różnicy w ogóle da się wyjaśnić kształtem znacznika.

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

Przy jednakowych ogniskowych $f$ okręgowi o promieniu $r$ w obrazie odpowiada stożek o kącie połówkowym $\arctan(r/f)$. W obliczeniach przyjąłem $f=1108{,}7654$ px. Promieniowi 4 px odpowiada wówczas około 3,608 mrad. Jest to geometryczny odpowiednik progu. Jeżeli środek obszaru i rzut środka kuli się różnią, spełnienie warunku $\rho\leq 4$ px nie zapewnia spełnienia warunku kątowego. Dlatego w serii głównej wyznaczam również kąt bezpośrednio z położenia i orientacji sensora.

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

Po upływie kilku stałych czasowych iloraz $\varepsilon/v_r$ jest bliski $\tau$. W środkowej części długiej rampy dla $L=\tau$ oba modele dają więc prawie ten sam wynik. Różnią się po zatrzymaniu wartości zadanej. Przy czystym opóźnieniu krótszym od rampy położenie zmienia się jeszcze przez czas $L$ z dotychczasową prędkością. Dla członu inercyjnego uchyb maleje wykładniczo od wartości osiągniętej w chwili $T_r$. Z tego powodu w rozdziale 5 porównuję również końcowe fragmenty przebiegów.

W [dokumentacji interfejsu pozycyjnego gz_ros2_control](https://control.ros.org/jazzy/doc/gz_ros2_control/doc/index.html) prędkość zadana przegubu jest proporcjonalna do uchybu położenia i częstotliwości aktualizacji. Dla współczynnika $k$ i częstotliwości $f_s$ zależność ma postać $\dot q_z=k f_s(q_r-q)$. Gdyby przegub dokładnie realizował tę prędkość przez okres $1/f_s$, to przy stałym odniesieniu po jednym kroku pozostałaby część $1-k$ poprzedniego uchybu. Jest to uproszczony opis działania interfejsu. W równaniu brakuje informacji o momencie wymaganym do uzyskania tej prędkości.

Dla obrotu wokół jednej nieruchomej osi przy stałym momencie bezwładności $J$ wypadkowy moment sił wynosi $J\ddot q$. Moment bezwładności bryły względem osi odległej o $l$ od równoległej osi przechodzącej przez środek masy wynosi $J=J_C+ml^2$. Dwa zespoły o różnych wartościach $J$ mogą wykonać ten sam ruch, jeżeli napęd zapewni odpowiednie momenty. Rejestrując tylko położenie, mogę ocenić wrażliwość przebiegu na zmianę obciążenia w zastosowanym modelu. Do oceny zapasu momentu silnika taki pomiar nie wystarcza.

### 2.8. Chwila wykonania zdjęcia i chwila decyzji

Dla każdej decyzji rozróżniam czas zdjęcia $t_i$, czas odczytu położenia przegubów $t_q$ oraz czas rozpoczęcia decyzji $t_d$. Za czas zdjęcia przyjmuję znacznik z nagłówka komunikatu [Image](https://github.com/ros2/common_interfaces/blob/jazzy/sensor_msgs/msg/Image.msg). Wszystkie trzy wartości wyrażam w [czasie symulacji ROS 2](https://design.ros2.org/articles/clock_and_time.html). Wiek obrazu $A_i$, wiek stanu $A_q$ i odstęp między pomiarami są równe

$$
A_i=t_d-t_i,\qquad A_q=t_d-t_q,\qquad t_q-t_i=A_i-A_q.
$$

Przykładowo przy wieku klatki 231 ms i wieku stanu 5 ms algorytm łączy pomiary odległe od siebie o 226 ms. To właśnie w tym czasie mogło zmienić się ustawienie przegubów, do którego dodawana jest poprawka z obrazu. Obliczenia wykonywane po chwili $t_d$ oraz oczekiwanie na przyjęcie polecenia dodatkowo przesuwają początek ruchu.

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

### 2.9. Faza rozpoczęcia ruchu względem cyklu sterownika

Rozpatruję odstęp między pierwszą i drugą decyzją wizyjną. Oznaczam go przez $T_d$. Program przekazujący żądane położenie do kontrolera trajektorii sprawdza polecenia co $T_c$. Fazą $\varphi$ nazywam czas od ostatniego takiego sprawdzenia do pierwszej decyzji. Przyjmuję na razie, że polecenie zdąży dotrzeć przed następnym sprawdzeniem i wtedy rozpocznie się rampa. Czas oczekiwania wyniesie $T_c-\varphi$.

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

Dla progu 4 px wyniki 3,99 i 4,01 px różnią się o 0,02 px. W pierwszym przypadku program pozostawia dotychczasowe polecenie, w drugim wyznacza kolejną pozycję zadaną. Jeżeli potrzebna korekta zostanie pominięta, następna możliwość jej wydania pojawi się po jednym okresie decyzji. Czas centrowania może się wtedy wydłużyć o około 1,8 s, choć różnica wieku porównywanych klatek jest znacznie mniejsza. Jest to przewidywany skutek okresowego sprawdzania warunku. Jego wystąpienie można zweryfikować w zapisie kolejnych poleceń.

Kamera zwykle nie wykonuje zdjęcia dokładnie w chwili $t_d$. Dlatego przy ocenie decyzji sprawdzam obie sąsiednie klatki. Jeżeli jedna wskazuje położenie w paśmie, a druga poza nim, sam zapis nie rozstrzyga, w której chwili nastąpiło przekroczenie. Nawet przy zgodnych wskazaniach pozostaje odstęp czasu, w którym nie mam bezpośredniej obserwacji.

Czas wejścia do pasma wyznaczam z całej sekwencji odebranych klatek. Rozróżniam chwilę wejścia i chwilę, w której można je potwierdzić. Gdy pierwszy poprawny pomiar wystąpi po 1,5 s i kolejne pozostaną w paśmie przez wymagane 1,8 s, jako wynik zapiszę 1,5 s. Potwierdzenie będzie dostępne najwcześniej po 3,3 s od początku próby. Przerwa w zapisie może opóźnić potwierdzenie nawet przy nieruchomej kamerze. Z tego względu obok czasu centrowania podaję końcowy błąd kątowy, liczbę poleceń oraz wynik kontroli ciągłości pomiarów.

## 3. Stanowisko symulacyjne

### 3.1. Tor obserwacji

Stanowisko wykorzystuje ROS 2 Jazzy i Gazebo Sim. Kamera jest zamocowana na module optycznym. Obrót platformy wokół osi pionowej zmienia azymut kamery, a przegub modułu optycznego umożliwia zmianę jej elewacji. Początek układu przegubu elewacji jest przesunięty poprzecznie o 0,40 m względem osi obrotu platformy. Wskutek tego przy zmianie azymutu zmienia się również położenie środka kamery w przestrzeni.

Kamera generuje obrazy RGB o wymiarach 1280 × 720 pikseli. Nominalna częstotliwość generowania obrazu wynosi 30 Hz. Detektor rozdziela piksele na podstawie przedziałów wartości składowych RGB. Dla wybranego koloru wyszukuje największy spójny obszar. Odrzuca obszary o powierzchni mniejszej niż 25 pikseli i obszary stykające się z krawędzią obrazu. Wynikiem pomiaru jest środek ciężkości pozostałego obszaru.

W próbach centrowania podstawa modelu znajduje się na wysokości 0 m, a środek turkusowej kuli ma w układzie podstawy współrzędne (5,00, −0,35, 1,25) m. Promień kuli wynosi 0,12 m. Dla tej barwy przyjmuję wartości składowej czerwonej od 0 do 90, a zielonej i niebieskiej od 150 do 255 włącznie. Przy przygotowaniu prób korzystam ze znanej geometrii sceny, aby wybrać ustawienie początkowe. Podczas centrowania program nie odczytuje współrzędnych przestrzennych znacznika. Służą one do oceny ustawienia osi.

![Przepływ danych między kamerą, programem centrowania i modelem przegubów](schematy/petla.svg)

Rys. 2. Pętla centrowania kamery i dwa sposoby oceny przebiegu próby. Strzałki w górnej części przedstawiają przepływ informacji i wpływ ruchu modelu na kamerę. Źródło własne na podstawie [programu pomiarowego](opoznienia/pomiar.py) oraz [konfiguracji kontrolera](../src/rws_1/config/controllers.yaml).

Obrazy i parametry kamery przekazuję z Gazebo do ROS 2 przez ros_gz_bridge. Na każdej odebranej klatce wyznaczam współrzędne znacznika do późniejszej oceny przebiegu. W chwili decyzji program wybiera klatkę z bufora i ponownie uruchamia na niej tę samą funkcję detekcji. Odczyt położenia przegubów pochodzi z ostatniego dostępnego komunikatu JointState. Podczas ruchu kamery trzeci przegub modelu zachowuje dotychczasowe położenie. W badaniach wykorzystuję tylko azymut i elewację modułu optycznego.

### 3.2. Zależności czasowe

Co 1,8 s program wybiera najnowszą klatkę spełniającą warunek minimalnego wieku. Sterownik przegubów sprawdza polecenia z częstotliwością 10 Hz. Zadany czas wykonania trajektorii wynosi 1,5 s. Z różnicy tych czasów wynika nominalny odstęp 0,3 s między końcem trajektorii rozpoczętej bez zwłoki a następną korektą. Rzeczywisty odstęp zależy od chwili odebrania polecenia i przebiegu ruchu.

W zapisie rozróżniam publikację zadanych kątów, sprawdzenie polecenia przez program obsługi przegubów i pracę kontrolera trajektorii. W trybie centrowania program obsługi porównuje nowe pozycje z ostatnio wysłanymi. Wymaga zmiany przynajmniej jednej z nich o co najmniej 0,001 rad. Kontroler trajektorii pracuje z nominalną częstotliwością aktualizacji 200 Hz. Przez liczbę poleceń w wynikach pętli wizyjnej rozumiem liczbę publikacji zadanych kątów przez algorytm centrowania. W tych próbach nie rejestrowałem osobnego potwierdzenia przyjęcia każdej trajektorii.

![Czas wyboru zdjęcia, odczytu stanu i drugiej decyzji w próbie 1 bloku 1](schematy/czas.svg)

Rys. 3. Przykład z pierwszej próby pierwszego bloku serii głównej. Czasy podano względem pierwszej decyzji. Obrys przerywany przedstawia założony przebieg czasowy trajektorii przy jej rozpoczęciu w najbliższym cyklu obsługi poleceń. Punkty na dolnej osi odpowiadają zarejestrowanym klatkom. Źródło własne na podstawie [dziennika decyzji](faza/seria_01/decyzje_1.csv), czasów wywołań programu obsługi i zapisu detekcji.

### 3.3. Kolejność badań i sposób porównania

Po sprawdzeniu detekcji i odpowiedzi obu osi wykonałem 18 prób pilotażowych, 36 prób serii głównej, 12 weryfikacyjnych i 12 porównujących dwie wersje programu. Każdą serię analizuję osobno. W trzech ostatnich rejestrowałem też orientację kamery w Gazebo.

Czas centrowania liczę od pierwszej decyzji do początku potwierdzonego pobytu w paśmie tolerancji. W rozdziałach 6 do 8 korzystam z obrazów. Przyjąłem roboczy promień 4 px i czas potwierdzenia równy okresowi decyzji, aby odróżnić przejście przez środek od pozostania w paśmie do następnej możliwości korekty. W podrozdziale 9.5 obie wersje programu oceniam według wspólnego kryterium kątowego z Gazebo, niezależnego od przyjętej konwencji współrzędnych obrazu. Końcowy błąd definiuję jako medianę kąta między osią kamery a kierunkiem do środka kuli w ostatniej sekundzie próby.

## 4. Badania pilotażowe

### 4.1. Wrażliwość detekcji na zakłócenia obrazu

Przed rozpoczęciem serii dynamicznej sprawdziłem, w jakim stopniu zakłócenia obrazu zmieniają położenie środka wykrytego znacznika. W tym celu zapisałem jedną klatkę z symulatora, a następnie wielokrotnie przetworzyłem ją przy różnych parametrach zakłóceń. Wykorzystanie tej samej klatki pozwoliło zachować identyczną geometrię sceny i położenie kamery.

![Klatka odniesienia z symulatora](pilotaz/klatka.png)

Rys. 4. Klatka odniesienia z trzema znacznikami. Źródło własne, Gazebo Sim.

Porównałem obraz bez rozmycia z obrazem po zastosowaniu filtru Gaussa o odchyleniu standardowym 3 px. W obu wariantach dodałem do poszczególnych składowych RGB szum gaussowski o średniej równej zeru. Przyjąłem odchylenia standardowe 0, 15, 30, 45 i 60 poziomów skali ośmiobitowej. Wartości po dodaniu szumu zaokrągliłem i ograniczyłem do przedziału od 0 do 255. Podane parametry opisują szum przed ograniczeniem zakresu. Są to poziomy przyjęte do próby obciążeniowej. Nie wyznaczałem ich z pomiaru fizycznej matrycy.

Dla każdego niezerowego poziomu szumu wygenerowałem 20 realizacji. Użyłem ziaren od 0 do 19, wspólnych dla porównywanych wariantów. Dla zerowego poziomu szumu wystarczyło jedno przetworzenie każdego wariantu rozmycia. Łącznie otrzymałem 162 obrazy pochodzące z jednej klatki. Każdy obraz zawierał trzy znaczniki.

Za punkt odniesienia przyjąłem środek wyznaczony przez ten sam detektor na obrazie bez zakłóceń. Dla każdego znacznika obliczyłem pierwiastek ze średniej kwadratów odległości od punktu odniesienia.

$$
D_{\mathrm{RMS}}=\sqrt{\frac{1}{N}\sum_{i=1}^{N}[(u_i-u_{\mathrm{ref}})^2+(v_i-v_{\mathrm{ref}})^2]}.
$$

Współrzędne $(u_{\mathrm{ref}},v_{\mathrm{ref}})$ oznaczają wynik detekcji na niezakłóconym obrazie, a $(u_i,v_i)$ wynik dla i-tej realizacji zakłócenia. Liczba $N$ oznacza liczbę obrazów z wynikiem detekcji w danym wariancie. Miara opisuje zmianę wskazania względem obrazu wejściowego. Stały błąd detektora obecny również na obrazie odniesienia może pozostać niewidoczny.

### 4.2. Wyniki pilotażu

Detektor zwrócił współrzędne we wszystkich 486 przypadkach. W tabeli zestawiłem skrajne poziomy szumu. Trzy ostatnie kolumny zawierają wartości RMS przesunięcia w pikselach.

Tabela 2. Przesunięcie środka obszaru względem detekcji na klatce odniesienia [px]. Źródło własne.

| Rozmycie [px] | Odchylenie szumu | Różowy | Turkusowy | Żółty |
|---:|---:|---:|---:|---:|
| 0 | 0 | 0,000 | 0,000 | 0,000 |
| 0 | 60 | 0,144 | 0,176 | 0,165 |
| 3 | 0 | 0,080 | 0,084 | 0,119 |
| 3 | 60 | 0,221 | 0,292 | 0,306 |

![Przesunięcie środka dla pięciu poziomów szumu](pilotaz/wykres.png)

Rys. 5. Przesunięcie środka znacznika względem detekcji na obrazie odniesienia. Źródło własne.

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

Tabela 3. Odpowiedź przegubów dla trajektorii trwającej 1,5 s. Źródło własne.

| Oś | Ruch [rad] | Średni czas narastania [s] | Średni czas regulacji [s] | Średni RMS nadążania [mrad] |
|---|---:|---:|---:|---:|
| Azymut | 0,1 | 1,202 | 1,515 | 2,931 |
| Azymut | 0,2 | 1,200 | 1,517 | 5,862 |
| Elewacja kamery | 0,1 | 1,199 | 1,515 | 2,931 |
| Elewacja kamery | 0,2 | 1,200 | 1,515 | 5,863 |

![Przebiegi referencji i zmierzonej pozycji obu osi](dynamika/pomiar_02/odpowiedz.png)

Rys. 6. Pierwsze powtórzenie każdego warunku. Zielone pasmo wyznacza granice tolerancji. Źródło własne.

We wszystkich 12 próbach czas regulacji mieścił się między 1,513 a 1,520 s. Nie zaobserwowałem przekroczenia pozycji końcowej. Różnice średnich czasów regulacji obu osi były mniejsze od mediany odstępu między próbkami. Na tej podstawie nie rozstrzygam, która oś reaguje szybciej.

Dwukrotny wzrost amplitudy przy zachowaniu tego samego czasu ruchu wiązał się z około dwukrotnym wzrostem błędu nadążania. Po podzieleniu RMS przez amplitudę otrzymałem około 2,93% w każdym z czterech wariantów. Dla liniowej referencji przejście od 10% do 90% zajmuje 0,8 × 1,5 s, czyli 1,2 s. Zmierzone czasy narastania są bliskie tej wartości. Wynik zależy więc w dużej mierze od zadanego przebiegu trajektorii i interfejsu pozycyjnego. Nie pozwala wyznaczyć dynamiki fizycznego silnika.

W badanej konfiguracji odstęp między kolejnymi decyzjami algorytmu wizyjnego wynosi 1,8 s. Od tego odstępu do najdłuższego zmierzonego czasu regulacji pozostaje 0,28 s. Część tego czasu zajmuje przekazanie komendy i rozpoczęcie ruchu. W badaniu zamkniętej pętli trzeba sprawdzić, czy klatka wykorzystana do kolejnej decyzji pochodzi jeszcze z fazy ruchu.

### 5.3. Wpływ czasu trajektorii na błąd nadążania

W pierwszej serii wraz z amplitudą zmieniała się prędkość zadana. Aby sprawdzić, czy podobny błąd wystąpi przy różnych amplitudach i tej samej prędkości, skróciłem czas trajektorii z 1,5 do 0,75 s. Zachowałem kolejność ruchów, kąty oraz liczbę powtórzeń. Dla każdej osi i amplitudy wykonałem po trzy ruchy z pozycji zerowej. Tabela zawiera średnie z tych powtórzeń. RMS obliczyłem w przedziale od początku zmiany referencji przez zadany czas trajektorii.

Tabela 4. Odpowiedź przegubów dla trajektorii trwającej 0,75 s. Źródło własne.

| Oś | Kąt [rad] | Czas zadany [s] | Prędkość zadana [rad/s] | Narastanie 10–90% [s] | Wejście w pasmo ±2% do końca obserwacji [s] | RMS [mrad] |
|---|---:|---:|---:|---:|---:|---:|
| Azymut | 0,1 | 0,75 | 0,133 | 0,600 | 0,800 | 5,721 |
| Azymut | 0,2 | 0,75 | 0,267 | 0,600 | 0,800 | 11,450 |
| Elewacja kamery | 0,1 | 0,75 | 0,133 | 0,604 | 0,801 | 5,717 |
| Elewacja kamery | 0,2 | 0,75 | 0,267 | 0,604 | 0,800 | 11,439 |

![Błąd nadążania przy jednakowej prędkości zadanej](dynamika/porownanie.png)

Rys. 7. Różnica między referencją a położeniem odczytanym w Gazebo dla prędkości zadanej 0,133 rad/s. Każdy kolor obejmuje trzy powtórzenia. Źródło własne.

Po skróceniu czasu trajektorii o połowę czas narastania zmalał z około 1,2 do 0,6 s. W obu seriach odpowiada to czasowi przejścia liniowej referencji między progami pomiarowymi. Przy stałej amplitudzie RMS wzrósł około 1,95 raza. Natomiast dla jednakowej prędkości zadanej na obu osiach błąd w środkowej części ruchu wynosił około 6 mrad mimo dwukrotnej różnicy amplitud. RMS całego ruchu wynosił odpowiednio około 5,72 i 5,86 mrad. W krótszej próbie początkowe narastanie błędu zajmowało większą część okna obliczeń.

Między 40% a 80% amplitudy obliczyłem iloraz mediany błędu i nachylenia referencji. Dla wszystkich wariantów średnie z trzech powtórzeń mieściły się w granicach 44,85–45,33 ms. Taką samą różnicę położeń dałoby przesunięcie liniowej referencji w czasie o około 45 ms. Na podstawie samego odcinka liniowego nie można rozróżnić czystego opóźnienia i bezwładności układu. Po zatrzymaniu referencji błąd zanikał stopniowo.

W seriach wystąpiły odpowiednio 52 i 50 powtórzeń znacznika czasu. Po pozostawieniu tylko pierwszej lub tylko ostatniej próbki dla każdego znacznika największa zmiana RMS względem pełnego zapisu wyniosła 0,011 mrad. Ten sposób traktowania powtórzeń nie zmienia wniosku o wzroście błędu przy szybszym ruchu.

Każdy czas trajektorii sprawdziłem w osobnym uruchomieniu symulatora, w stałej kolejności prób. Powtórzenia opisują powtarzalność w obrębie sesji. Wspólna prędkość wystąpiła tylko dla jednej pary wariantów. Wyniki dotyczą dodatnich ruchów modelu z interfejsem pozycyjnym. Nie wystarczają do oceny rzeczywistych napędów ani do ustalenia, który czas ruchu daje mniejszy błąd na obrazie kamery.

### 5.4. Wrażliwość odpowiedzi położeniowej na obciążenie modułu optycznego

Sprawdziłem, czy zmiana właściwości bezwładnościowych modułu optycznego wpływa na przebieg kąta odczytanego z symulatora. Wykorzystałem serię 04 jako punkt odniesienia (A1). Następnie podwoiłem masę korpusu oraz wszystkie trzy główne momenty bezwładności względem jego środka masy (B, seria 05). Na końcu przywróciłem parametry początkowe i ponownie uruchomiłem symulację (A2, seria 06). Czas zadany wynosił 0,75 s. Każda seria obejmowała po trzy ruchy z położenia zerowego dla każdej kombinacji osi i kąta.

Kamera i dalmierz miały łącznie 0,5 kg. Po scaleniu elementów połączonych na stałe odczytałem z Gazebo masę zespołu 20,5 kg w serii B i 10,5 kg w serii A2. Dla A1 zachował się opis modelu, bez osobnego odczytu masy z symulatora. Po przeliczeniu momentu bezwładności całego zespołu ze środka masy na oś elewacji za pomocą twierdzenia Steinera otrzymałem odpowiednio 0,17368 i 0,09238 kg·m². Oznacza to wzrost o około 88%. Środek masy samego korpusu leży na osi elewacji, więc zwiększenie jego masy nie wprowadza dodatkowego momentu grawitacyjnego wokół tej osi.

Tabela 5. Błąd nadążania przed zmianą obciążenia, po zmianie i po przywróceniu modelu. Źródło własne.

| Oś i kąt | RMS A1 [mrad] | RMS B [mrad] | RMS A2 [mrad] | B względem średniej A1 i A2 [mrad] |
|---|---:|---:|---:|---:|
| Azymut 0,1 rad | 5,721 | 5,726 | 5,727 | +0,002 |
| Azymut 0,2 rad | 11,450 | 11,458 | 11,457 | +0,004 |
| Elewacja 0,1 rad | 5,717 | 5,717 | 5,719 | −0,001 |
| Elewacja 0,2 rad | 11,439 | 11,435 | 11,455 | −0,012 |

![Rozrzut błędu nadążania dla dwóch mas korpusu](dynamika/obciazenie.png)

Rys. 8. Punkty przedstawiają kolejne powtórzenia, poziome kreski oznaczają średnie. Zakresy pionowe zawężono, aby uwidocznić rozrzut. Źródło własne. Wykres wykonano w Pythonie za pomocą biblioteki Matplotlib na podstawie danych z ROS 2.

We wszystkich czterech warunkach bezwzględna różnica RMS między serią B a średnią z A1 i A2 była mniejsza od różnicy między A1 i A2. Dla czasu narastania i czasu wejścia w pasmo ±2% analogiczne różnice nie przekroczyły 2,2 ms przy medianie odstępu próbkowania 5 ms. Jest to porównanie opisowe. Sam okres próbkowania nie wyznacza granicy wykrywalności różnicy średnich.

Sprawdziłem również pierwsze 100 ms po zakończeniu rampy. Dla elewacji o 0,2 rad średni błąd bezwzględny w B był mniejszy o 0,238 mrad od średniej z A1 i A2, gdy za koniec rampy przyjąłem pierwszą próbkę osiągającą poziom docelowy z tolerancją 0,000001 rad. Po wyznaczeniu tej chwili z prostej dopasowanej do środkowej części referencji (20–80% amplitudy) różnica zmalała do 0,005 mrad. Wynik w krótkim oknie zależy więc od synchronizacji. Nie ma podstaw, aby przypisać tę poprawę dociążeniu.

W badanym zakresie nie wykazałem wyraźnego wpływu łącznej zmiany masy i bezwładności na dokładność odwzorowania trajektorii. Użyłem interfejsu pozycyjnego i nie mierzyłem momentu napędowego. Podobne kąty mogą wymagać różnych momentów. Jedna sesja z większym obciążeniem nie pozwala potwierdzić równoważności wariantów ani oddzielić wpływu masy od wpływu bezwładności.

## 6. Pilotaż wpływu wieku obrazu na centrowanie znacznika

### 6.1. Pytanie badawcze i metoda

Czy przy tym samym czasie trajektorii i okresie korekty wybór starszego obrazu zmienia czas potrzebny do wycentrowania nieruchomego znacznika? Szczególnie istotna jest druga decyzja w próbie, podejmowana 1,8 s po wydaniu pierwszego polecenia. Wtedy bieżące ustawienie kamery może już różnić się od ustawienia, przy którym powstał analizowany obraz. Zagadnienie zmiennych opóźnień w sterowaniu wizyjnym omawiają [Bengtsson, Haage i Johansson (2002)](https://doi.org/10.1016/S1474-6670(17)33946-0). W tym doświadczeniu badam nieruchomy znacznik i prosty wybór klatki z bufora.

Wiek obrazu wyznaczyłem jako różnicę między wskazaniem zegara symulacji na początku decyzji i znacznikiem czasu z nagłówka komunikatu Image. Przyjąłem interpretację nagłówka zgodną z [definicją komunikatu w ROS 2 Jazzy](https://github.com/ros2/common_interfaces/blob/jazzy/sensor_msgs/msg/Image.msg). Czas ten nie obejmuje obliczeń wykonywanych po wyborze klatki. Osobno rejestrowałem czas pomiaru położenia przegubów.

Porównałem najnowszą dostępną klatkę z najnowszą dostępną klatką w wieku co najmniej 200 lub 300 ms. Poziomy dobrałem wstępnie na podstawie przebiegów z prób z trajektorią trwającą 1,5 s opisanych w podrozdziale 5.2. Nie są to opóźnienia zmierzone na fizycznym stanowisku. Kamera obserwowała ten sam turkusowy znacznik. Dwa nominalne początkowe odchylenia w przestrzeni przegubów, 0,1 i 0,2 rad, rozłożyłem równomiernie na obie osie. Podstawę ustawiłem na wysokości 0 m, tak jak w teście projekcji. W trzech uruchomieniach symulatora wykonałem po sześć prób w cyklicznie zmienionej kolejności. Każda trwała 12 s czasu symulacji i obejmowała siedem decyzji co 1,8 s. Czas trajektorii pozostawiłem równy 1,5 s.

Za czas centrowania przyjąłem początek pierwszego odcinka trwającego co najmniej 1,8 s, w którym na kolejnych odebranych obrazach odległość środka znacznika od punktu głównego nie przekraczała 4 px. Brak detekcji lub odstęp między klatkami powyżej dwóch nominalnych okresów obrazu przerywał potwierdzanie. Położenie na wszystkich odebranych klatkach oceniałem tym samym detektorem co w sterowniku, niezależnie od wyboru klatki w buforze. Końcowy błąd kątowy obliczyłem z geometrii oraz położeń przegubów w ostatniej sekundzie. W pilotażu nie rejestrowałem jeszcze położenia i orientacji kamery bezpośrednio w Gazebo. W tabeli 6 podaję błąd w obrazie, liczony jako mediana odległości od punktu zadanego na klatkach z ostatniej sekundy. Odpowiadające mu wyniki kątowe z przegubów znajdują się w [zestawieniu pilotażu](opoznienia/seria_01/warunki.csv).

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

Rys. 9. Błąd centrowania na bieżących klatkach. Każda linia przedstawia jedną próbę. Zielone pole oznacza pasmo tolerancji. Skala pionowa jest liniowa do 4 px i logarytmiczna powyżej tej wartości. Źródło własne, Python i Matplotlib.

Przy odchyleniu 0,2 rad i minimalnym wieku 200 ms we wszystkich trzech blokach podczas drugiej decyzji sterownik uznał położenie za wystarczająco dokładne. Na dwóch obrazach sąsiadujących w czasie z tą decyzją błąd przekraczał jednak 4 px. W pierwszym bloku wybrany obraz miał 231 ms, a stan przegubów 5 ms. Błąd na wybranym obrazie wynosił 3,24 px. Klatki kontrolne wskazały 5,67 i 5,70 px. Kolejne polecenie wysłano dopiero po upływie następnego okresu decyzji. Liczba poleceń pozostała taka sama jak dla najnowszego obrazu. Różnica median czasu wyniosła 1,775 s.

Przy odchyleniu 0,1 rad i minimalnym wieku 300 ms we wszystkich blokach wystąpiła odwrotna sytuacja. Sterownik zlecił ruch, chociaż obie klatki kontrolne wskazywały błąd poniżej 4 px. Kamera ponownie wyszła poza pasmo przed potwierdzeniem centrowania. W tym wariancie końcowy błąd był mniejszy niż przy najnowszym obrazie, jednak osiągnięcie wyniku trwało dłużej. Przy odchyleniu 0,2 rad i wieku co najmniej 300 ms sama zgodność decyzji o przekroczeniu progu nie gwarantowała prawidłowej wielkości korekty. W bloku 1 wybrana klatka wskazywała 17,97 px wobec około 5,6 px na klatkach kontrolnych.

### 6.3. Ograniczenia i decyzja o dalszych badaniach

W każdej próbie potwierdziłem centrowanie przed końcem obserwacji. Po potwierdzeniu nie odnotowałem kolejnego wyjścia poza pasmo. W jednej próbie przy odchyleniu 0,1 rad i wieku co najmniej 300 ms przerwa w rejestracji wpłynęła na wyznaczony czas. Po zwiększeniu dopuszczalnej luki do 100 ms wynik zmienił się z 6,744 na 4,533 s, a mediana tego wariantu z 4,911 na 4,744 s. W pozostałych 17 próbach czasy się nie zmieniły. Wartość podstawową zachowałem zgodnie z przyjętym wcześniej kryterium.

W ostatniej sekundzie różnica między położeniem środka znacznika z rzutu geometrycznego i z detekcji wynosiła około 0,65–0,81 px. Z tego względu różnic rzędu setnych części piksela nie interpretuję jako potwierdzenia dokładności bezwzględnej. Wyniki dotyczą jednego znacznika, jednego kierunku początkowego odchylenia i trzech powtórzeń każdego warunku. Zmierzone czasy obejmują działanie konkretnego sterownika z okresem decyzji 1,8 s. Nie wyznaczają uniwersalnej granicy stabilności.

Na podstawie pilotażu w badaniu głównym sprawdziłem, czy zależność utrzyma się po zmianie fazy początku próby względem zegarów kamery i sterownika. W tym celu dodałem również bezpośredni odczyt orientacji kamery z symulatora. Pilotaż wskazuje, że końcowy błąd sam w sobie nie opisuje kosztu dodatkowego ruchu ani oczekiwania na kolejną decyzję.

[Dane, procedura i skrypty analizy](opoznienia/README.md) · [Literatura](Literatura.md)

## 7. Wpływ fazy rozpoczęcia próby na wynik centrowania

### 7.1. Plan doświadczenia

W pilotażu moment pierwszej decyzji wynikał z chwili zakończenia przygotowania stanowiska. W serii głównej sprawdziłem, czy obserwowane zjawiska powtórzą się po zmianie położenia tej decyzji w cyklu sterownika przegubów. Przez fazę rozumiem tutaj czas od poprzedniego wywołania funkcji sprawdzającej żądanie ruchu. Przy nominalnym okresie 100 ms wybrałem fazy 15 i 75 ms. Do następnego wywołania pozostaje wtedy odpowiednio około 85 i 25 ms. Różnica 60 ms może zmienić etap ruchu zarejestrowany na zdjęciu wykorzystanym w kolejnej decyzji. Nie sterowałem niezależnie zegarem kamery.

Połączyłem oba ustawienia fazy z dwoma początkowymi odchyleniami oraz trzema wariantami wyboru obrazu. Każde uruchomienie Gazebo stanowiło jeden blok zawierający wszystkie 12 kombinacji w wylosowanej kolejności. Zastosowałem zasadę [blokowania i losowania kolejności doświadczeń](https://www.itl.nist.gov/div898/handbook/pri/section3/pri332.htm). Wewnątrz każdego bloku porównałem czasy dla starszych obrazów z czasem dla najnowszego obrazu przy tym samym odchyleniu i tej samej fazie. W dalszej części podaję medianę trzech takich różnic. Wcześniejszy pilotaż służył do wyboru warunków i nie wchodzi do tego zestawienia. Odchylenia 0,1 i 0,2 rad oznaczają długość wektora zadanej zmiany obu kątów względem przybliżonej pozycji środkowej. Z odczytu osi kamery w Gazebo na początku prób otrzymałem odpowiednio około 102,06 i 203,74 mrad.

### 7.2. Weryfikacja osi obserwacji

Dodałem do symulatora wtyczkę, która co 5 ms [po kroku symulacji](https://gazebosim.org/api/sim/8/createsystemplugins.html) odczytuje położenie i orientację encji sensora za pomocą [worldPose](https://gazebosim.org/api/sim/8/namespacegz_1_1sim.html). Rejestruję pozycję środka kamery oraz kierunek jej lokalnej osi X wyrażone w świecie. Wektor ten odpowiada osi Z w [konwencji ramki optycznej ROS](https://github.com/ros-infrastructure/rep/blob/master/rep-0103.rst). W ten sposób mogę sprawdzić kierunek obserwacji bez korzystania z wyniku detekcji. Oba odczyty nadal dotyczą jednego modelu symulacyjnego.

Niech $a$ oznacza jednostkowy kierunek patrzenia kamery, $C$ jej środek, a $P$ środek znacznika. Błąd kątowy w chwili pomiaru obliczam jako

$$
\alpha=\operatorname{atan2}(\lVert a\times(P-C)\rVert, a\cdot(P-C)).
$$

Do obliczenia czasu centrowania z pomiaru osi stosuję warunek $\alpha\leq\arctan(4/1108{,}7654)$ oraz ten sam czas potwierdzenia 1,8 s co w analizie obrazów. Odstępy między próbkami orientacji wynoszą 5 ms. Różnice względem wyniku z obrazu mogą więc wynikać zarówno z przyjętego punktu odniesienia, jak i z innych chwil próbkowania.

Oddzielnie porównuję kierunek z Gazebo z kierunkiem wyznaczonym z odczytów przegubów. Kąty przegubów interpoluję liniowo do chwil pomiaru sensora. Przy powtórzeniu znacznika czasu pozostawiam pierwszy odczyt. W przypadku ruchu przesunięcie podstawy czasu może wpływać na to porównanie. Dlatego osobno oceniam początkowe 1,8 s próby i ostatnią sekundę.

W pierwszych 1,8 s maksymalna różnica między osiami w całej serii wyniosła 0,545 mrad, a w ostatniej sekundzie żadnej próby nie przekroczyła 0,003 mrad. Zgodność po ustaleniu wspiera poprawność modelu geometrycznego. Porównanie nie potwierdza dokładności fizycznego urządzenia ani idealnej synchronizacji obrazu ze stanem sensora.

### 7.3. Wyniki serii głównej

Zarejestrowałem 36 prób, 252 decyzje oraz 12 941 klatek w oknach obserwacji. Wszystkie próby spełniły kryterium centrowania w ciągu 12 s. W żadnej nie wystąpiło ponowne wyjście poza pasmo po potwierdzeniu. We wszystkich odebranych klatkach detektor odnalazł znacznik. W 300 ms przed pierwszą decyzją rozstęp długości błędu na 8 lub 9 obrazach w każdej próbie wynosił zero. Zmierzone fazy mieściły się w przedziałach 15–21 i 73–80 ms. Wiek obrazu w kolejnych wariantach wynosił odpowiednio 18–74, 201–265 i 300–332 ms.

Tabela 7. Czas centrowania i mediany różnic wewnątrz bloków serii głównej. Źródło własne.

| Odchylenie [rad] | Faza [ms] | Najnowszy [s] | ≥ 200 ms [s] | ≥ 300 ms [s] | Zmiana dla 200 ms [s] | Zmiana dla 300 ms [s] |
|---|---:|---:|---:|---:|---:|---:|
| 0,1 | 15 | 1,584 | 1,571 | 4,733 | +0,002 | +3,148 |
| 0,1 | 75 | 1,511 | 1,495 | 4,264 | −0,024 | +1,349 |
| 0,2 | 15 | 2,396 | 4,194 | 5,103 | +1,797 | +2,707 |
| 0,2 | 75 | 2,335 | 4,133 | 4,808 | +1,799 | +2,474 |

Czasy w trzech środkowych kolumnach są medianami z trzech prób. Dwie ostatnie kolumny przedstawiają mediany różnic obliczonych wewnątrz bloków. Z tego powodu wartości te mogą się różnić od wyniku odejmowania median w tym samym wierszu.

Dla każdego warunku wyznaczyłem również medianę trzech końcowych błędów kątowych z odczytu sensora w Gazebo. Każda próba ma taką samą wagę niezależnie od liczby zapisanych próbek.

Tabela 8. Końcowy błąd kątowy osi kamery w serii głównej. Źródło własne.

| Odchylenie [rad] | Faza [ms] | Najnowszy [mrad] | ≥ 200 ms [mrad] | ≥ 300 ms [mrad] |
|---:|---:|---:|---:|---:|
| 0,1 | 15 | 2,822 | 2,823 | 1,248 |
| 0,1 | 75 | 2,822 | 2,823 | 0,777 |
| 0,2 | 15 | 0,635 | 0,558 | 1,795 |
| 0,2 | 75 | 0,595 | 0,558 | 0,847 |

![Czas centrowania i obrót kamery od chwili rejestracji zdjęcia do drugiej decyzji](faza/seria_01/fazy.png)

Rys. 10. Pełne punkty przedstawiają kolejne bloki od lewej do prawej, a poziome linie ich mediany. Puste punkty wskazują zmianę wyniku po dopuszczeniu luk do 100 ms. Źródło własne.

Dla odchylenia 0,2 rad i wieku co najmniej 200 ms we wszystkich sześciu próbach wybrana klatka wskazywała błąd do 4 px, podczas gdy obrazy sąsiadujące z drugą decyzją wskazywały przekroczenie progu. Dopiero przy kolejnej decyzji wysłano polecenie korekty. Czas względem najnowszej klatki wydłużył się o 1,783–1,800 s przy fazie 15 ms oraz o 1,795–1,800 s przy fazie 75 ms. Wynik odpowiada w przybliżeniu jednemu okresowi decyzji. Przy odchyleniu 0,1 rad i tym samym wariancie wieku żadna z sześciu prób nie wykazała takiej rozbieżności.

Dla odchylenia 0,1 rad i wieku co najmniej 300 ms dodatkowa korekta przy aktualnym obrazie w paśmie wystąpiła w trzech próbach przy fazie 15 ms i w dwóch przy fazie 75 ms. Szczególnie duży rozrzut wystąpił w drugiej grupie, od 1,491 do 4,411 s. W dwóch z tych prób wiek klatki przy drugiej decyzji wynosił dokładnie 314 ms.

![Przykład dwóch różnych decyzji dla klatek w jednakowym wieku](faza/seria_01/prog.png)

Rys. 11. Przykład wybrany po analizie wyników. Po lewej przebiegi wokół drugiej decyzji. Po prawej wartości użyte do porównania z progiem. Źródło własne.

W próbie 9 bloku 2 detektor wskazał 3,822 px. W próbie 5 bloku 3 wynik wyniósł 4,002 px. Na sąsiednich klatkach kontrolnych w obu przypadkach odczytano około 2,29 i 2,32 px. W pierwszej próbie wystarczyło jedno polecenie, w drugiej wysłano trzy. Czasy centrowania wyniosły 1,491 oraz 4,264 s. Wskazanie powyżej granicy o 0,002 px zmieniło wynik porównania w programie. Ta liczba nie określa dokładności pomiaru optycznego. Nie można też przypisać różnicy czasu wyłącznie fazie, ponieważ oba przypadki pochodzą z różnych uruchomień tego samego wariantu.

### 7.4. Wrażliwość wyniku i ograniczenia

Dopuszczenie przerw do 100 ms zmieniło czas w trzech z 36 prób. W bloku 1 w próbie 12 wynik zmalał z 3,062 do 1,511 s. Dla tej samej próby z ciągłego zapisu kierunku sensora otrzymałem 1,486 s przy granicy kątowej odpowiadającej 4 px. Wynik podstawowy uwzględnia brak ciągłości obserwacji. Z tego powodu nie interpretuję go jako czasu samego ruchu. Pozostałe zmiany wyniosły 0,330 i 0,891 s. Żadna nie dotyczyła porównania 0,2 rad i 200 ms z najnowszym obrazem. Dla 0,1 rad przy fazie 75 ms pojedyncza luka w wariancie odniesienia wpłynęła na różnice sparowane. Nie ma podstaw do wnioskowania o przyspieszeniu centrowania na podstawie ujemnej wartości −0,024 s.

W analizie dodatkowej opracowanej po obejrzeniu części danych porównałem dwa opisy przesunięcia środka znacznika od wykonania zdjęcia do drugiej decyzji. Współrzędne w chwili decyzji interpolowałem z sąsiednich obrazów odległych od siebie najwyżej o 33 ms. Do pierwszej prostej z wyrazem wolnym jako zmienną objaśniającą wprowadziłem wiek zdjęcia, a do drugiej obrót osi kamery odczytany z Gazebo. Każdorazowo dopasowywałem prostą na dwóch blokach i sprawdzałem ją na trzecim. Średni błąd bezwzględny na trzech kolejnych blokach testowych wynosił odpowiednio 3,10–3,46 px i 0,041–0,046 px.

![Zależność przesunięcia środka od wieku zdjęcia i obrotu kamery](faza/seria_01/przesuniecie.png)

Rys. 12. Po jednym punkcie z drugiej decyzji każdej próby. Niektóre punkty nakładają się. Źródło własne.

Dla nieruchomego znacznika ruch obrazu jest bezpośrednio związany z ruchem kamery. Wynik stanowi kontrolę spójności geometrycznej. Nie oznacza, że w chwili wykonywania zdjęcia można było przewidzieć późniejszy obrót ani że taki model przewiduje czas centrowania. Wniosek o odroczeniu korekty przy 0,2 rad i 200 ms powtórzył się dla obu badanych faz. Zachowanie przy 0,1 rad i 300 ms zależało od wyniku porównania z progiem. Trzy bloki, jeden kierunek odchylenia, jedna scena i ustalony okres 1,8 s ograniczają możliwość uogólnienia tych obserwacji.

Po zakończeniu serii sprawdziłem dodatkowo, czy rozbieżność między detekcją a rzutem środka znacznika da się wyjaśnić perspektywicznym odwzorowaniem kuli. Dla każdej próbki położenia przegubów z ostatniej sekundy próby obliczyłem rzut środka kuli i środek idealnej elipsy według zależności z podrozdziału 2.5. Największa odległość między tymi punktami we wszystkich 36 próbach wyniosła 0,0019 px po zaokrągleniu. Następnie dla każdej próby obliczyłem osobno mediany obu współrzędnych projekcji oraz detekcji i wyznaczyłem odległość między tak otrzymanymi punktami.

Tabela 9. Rozbieżność położenia środka znacznika w ostatniej sekundzie 36 prób. Źródło własne.

| Punkt odniesienia | Najmniejsza rozbieżność [px] | Największa rozbieżność [px] |
|---|---:|---:|
| Rzut środka kuli | 0,691 | 0,808 |
| Środek idealnej elipsy | 0,692 | 0,810 |

W położeniu początkowym testu projekcji uwzględnienie kształtu znacznika zmniejszyło rozbieżność o około 0,078 px. Po wycentrowaniu wpływ tej poprawki jest zbyt mały, aby wyjaśnić obserwowaną różnicę. Do sprawdzenia pozostają między innymi sposób przypisania współrzędnych środkom pikseli i przebieg krawędzi po wydzieleniu barwy. W rozdziale 8 sprawdzam pierwszą z tych możliwości na nieruchomej kamerze. [Skrypt obliczeniowy](teoria/geometria.py) korzysta z zarejestrowanych stanów przegubów i obrazów.

[Protokół](faza/Protokol.md) · [Dane, definicje miar i odtworzenie](faza/README.md)

## 8. Weryfikacja pomiaru położenia i czasu centrowania

### 8.1. Skąd wynika różnica około 0,7 px

W podrozdziale 7.4 porównywałem długości wektorów różnic. Po rozłożeniu ich na składowe zauważyłem, że w 36 próbach mediana różnicy między wynikiem detekcji a rzutem środka kuli w ostatniej sekundzie wyniosła −0,510 px w poziomie i −0,553 px w pionie. Zbliżone wartości oraz jednakowy znak obu składowych skłoniły mnie do sprawdzenia, gdzie w każdym z obliczeń znajduje się początek układu współrzędnych.

W obrazie o szerokości 1280 pikseli pierwsza kolumna ma indeks 0, a ostatnia 1279. Środkowe kolumny mają indeksy 639 i 640. Punkt leżący dokładnie między ich środkami ma więc współrzędną 639,5. Jeżeli odległość liczę od lewej krawędzi obrazu, środek pierwszego piksela leży w odległości 0,5 px od tej krawędzi. W tym układzie ten sam punkt ma współrzędną 640. Dla 720 wierszy otrzymuję odpowiednio 359,5 i 360. W obu opisach przyjmuję zwrot osi pionowej w dół.

![Dwie współrzędne tego samego środka obrazu](schematy/piksele.svg)

Rys. 13. Cztery środkowe kolumny obrazu o szerokości 1280 px. Pionowa linia wyznacza środek kadru. Górny i dolny opis odnoszą się do tych samych punktów. Źródło własne.

Funkcja wyznaczająca środek obszaru w [bibliotece OpenCV](https://github.com/opencv/opencv/blob/4.x/modules/imgproc/src/connectedcomponents.cpp) uśrednia indeksy kolumn i wierszy. Sprawdziłem to na maskach kwadratów o bokach 10, 11 i 64 pikseli. W każdym przypadku wynik odpowiadał średniej arytmetycznej skrajnych indeksów. Przykład drugiego sposobu liczenia współrzędnych podaje [specyfikacja języka GLSL](https://github.com/KhronosGroup/GLSL/blob/main/chapters/variables.adoc) w opisie domyślnego położenia środków pikseli w oknie. Aby ustalić, jakie wartości otrzymuję na wyjściu symulatora, wykonałem osobny pomiar.

W pustej scenie Gazebo umieściłem nieruchomą kamerę. W odległości 5 m na jej osi optycznej umieściłem kolejno środek kwadratowej płytki o boku 0,30 m i środek kuli o promieniu 0,12 m. Dla obu obiektów użyłem tego samego detektora co w próbach centrowania. W każdym ustawieniu na pięciu kolejnych obrazach otrzymałem środek $(639{,}5,\ 359{,}5)$ px. W komunikacie CameraInfo punkt główny miał współrzędne $(640,\ 360)$ px. Odległość między tymi parami liczb wynosi

$$
\sqrt{0{,}5^2+0{,}5^2}=0{,}7071\ \mathrm{px}.
$$

Wynik odtworzyłem dla dwóch kształtów bez przegubów, ruchu kamery i obliczania transformacji z odczytów położenia. Do dalszego porównania z rzutem geometrycznym przeliczyłem wynik detekcji według zależności $u'=\hat u+0{,}5$ i $v'=\hat v+0{,}5$. Obie wartości ustaliłem przed nową serią prób. Przeliczenie dotyczy porównania współrzędnych na tym stanowisku. W przypadku innej kamery należałoby najpierw sprawdzić, w jakim układzie wyznaczono jej punkt główny.

### 8.2. Zmiana strony rozpoczęcia ruchu

W serii głównej przy odchyleniu 0,2 rad i minimalnym wieku obrazu 200 ms druga korekta została odroczona we wszystkich sześciu próbach. Sprawdziłem, czy taki sam przebieg otrzymam po zmianie znaków obu początkowych odchyleń przegubów. Pozostawiłem też dotychczasowe ustawienie, żeby ocenić powtarzalność wcześniejszego wyniku w nowych uruchomieniach symulatora.

Pozycje początkowe wyznaczyłem ze wzorów $\psi_0=0{,}010-a_0/\sqrt{2}$ oraz $\theta_0=0{,}139-a_0/\sqrt{2}$ w radianach. Dla dotychczasowego kierunku przyjąłem $a_0=0{,}2$ rad, a dla przeciwnego $a_0=-0{,}2$ rad. Znak określa stronę startu względem przybliżonej pozycji środkowej. Początkowy kąt między osią kamery a kierunkiem do znacznika wynosił odpowiednio około 203,74 i 202,89 mrad. Symetria zadanych zmian kątów przegubów nie zapewnia więc dokładnej symetrii odchyleń optycznych.

W każdym z trzech uruchomień Gazebo przeprowadziłem cztery próby w wylosowanej kolejności. Dla obu kierunków porównałem najnowszy obraz z obrazem w wieku co najmniej 200 ms. Fazę ustaliłem na 15 ms. Zmierzone wartości wyniosły od 14 do 18 ms. Wiek wykorzystanych zdjęć we wszystkich decyzjach mieścił się odpowiednio w przedziałach 20–56 i 200–232 ms. Zachowałem kryterium centrowania z rozdziału 6 i dotychczasowe obliczenia sterownika. Zmianę współrzędnych o pół piksela sprawdzałem dopiero na zarejestrowanych pomiarach.

### 8.3. Porównanie pomiaru z geometrią

Przed pierwszą decyzją uwzględniłem ostatnie 300 ms postoju, a po ruchu ostatnią sekundę każdej próby. W obu oknach dla każdej współrzędnej wyznaczyłem medianę detekcji i medianę położenia środka elipsy obliczonego z geometrii. W tabeli podaję mediany odległości między tymi punktami z sześciu prób dla każdego kierunku.

Tabela 10. Mediany rozbieżności dla dwóch kierunków startu w weryfikacji. Źródło własne.

| Kierunek startu | Okno pomiaru | Przed przeliczeniem [px] | Po przeliczeniu [px] |
|---|---|---:|---:|
| Dotychczasowy | Przed ruchem | 0,679 | 0,043 |
| Przeciwny | Przed ruchem | 0,739 | 0,032 |
| Dotychczasowy | Ostatnia sekunda | 0,725 | 0,032 |
| Przeciwny | Ostatnia sekunda | 0,750 | 0,047 |

W ostatniej sekundzie dla wszystkich 12 prób mediana rozbieżności zmalała z 0,736 do 0,041 px. Największa pozostała różnica wyniosła 0,053 px. Podobny spadek wystąpił w pozycjach początkowych, gdy środek znacznika był oddalony od środka kadru o ponad 220 px. Wynik potwierdza, że główną część zaobserwowanej rozbieżności wyjaśnia sposób przypisania współrzędnych pikselom. W pozostałej części mogą mieć udział odwzorowanie brzegu kuli na siatce pikseli, sposób wydzielenia barwy i dokładność modelu geometrycznego. Ich udziału nie rozdzieliłem.

![Porównanie położeń i sparowane czasy centrowania](weryfikacja/seria_02/weryfikacja.png)

Rys. 14. Po lewej odległość między detekcją a środkiem idealnej elipsy przed przeliczeniem współrzędnych i po nim. Poziome kreski oznaczają mediany z 12 prób. Po prawej każda linia łączy dwie próby z tego samego bloku i kierunku startu. Źródło własne, Python i Matplotlib.

### 8.4. Czas centrowania i przebieg drugiej korekty

W oknach obserwacji zarejestrowałem 4317 klatek oraz 84 decyzje. Na każdej odebranej klatce wykryłem znacznik. We wszystkich 12 próbach centrowanie zostało potwierdzone i do końca obserwacji nie wystąpiło kolejne wyjście poza pasmo. Zwiększenie dopuszczalnej przerwy między zdjęciami do 100 ms nie zmieniło żadnego czasu wejścia.

Tabela 11. Czasy i liczba poleceń w sześciu parach weryfikacyjnych. Źródło własne.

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

Po zauważeniu tej różnicy w pierwszym bloku dodatkowo porównałem kierunki wektorów błędu. W próbie 4 bloku 1 zdjęcie w wieku 232 ms wskazywało przesunięcie $(-3{,}38,\ -2{,}72)$ px. Na klatkach bezpośrednio przed decyzją i po niej uzyskałem odpowiednio $(3{,}62,\ 4{,}28)$ i $(3{,}64,\ 4{,}32)$ px. Wszystkie trzy odległości przekraczały 4 px, lecz obie składowe zmieniły znak. Przy trzeciej decyzji odległość wynosiła już 9,87 px. We wszystkich czterech próbach z dodatkowym poleceniem wektor z wybranego zdjęcia tworzył kąt rozwarty z każdym z dwóch wektorów kontrolnych. Sprawdzenie samego przekroczenia progu pomija tę różnicę.

### 8.5. Znaczenie wyniku dla oceny układu

Przy ponownym porównaniu zapisanych drugich decyzji z progiem 4 px po przeliczeniu współrzędnych trzy z dwunastu wyników znalazły się po drugiej stronie progu. W dwóch przypadkach odległość zmalała poniżej granicy, a w jednym wzrosła powyżej niej. Dotyczyło to wyłącznie wariantu ze starszym obrazem. Już pierwsza poprawka obliczona w zmienionym układzie współrzędnych mogłaby zmienić późniejsze położenie kamery. Z zapisanych zdjęć nie wyznaczę więc czasu centrowania po zmianie programu.

W serii weryfikacyjnej powtórzył się wzrost czasu centrowania dla obu stron startu. Wcześniejszy wniosek o oczekiwaniu przez jeden okres decyzji wymaga zawężenia do prób, w których sterownik rzeczywiście pominął korektę. W pozostałych przypadkach wydłużeniu czasu towarzyszyło dodatkowe polecenie ruchu. W badanym układzie do wyjaśnienia przebiegu potrzebne są czas zdjęcia, obie składowe błędu i historia poleceń. Wnioski dotyczą dwóch stron jednej przekątnej w przestrzeni przegubów, jednej fazy nominalnej, jednej sceny i trzech uruchomień symulatora.

[Plan przed pomiarami](weryfikacja/Protokol.md) · [Dane i sposób odtworzenia obliczeń](weryfikacja/README.md)

## 9. Dyskusja wyników

### 9.1. Kiedy starszy obraz wydłużał centrowanie

W serii głównej dla początkowego odchylenia 0,1 rad wybór obrazu o minimalnym wieku 200 ms praktycznie nie zmienił przebiegu ruchu. Przy obu fazach i w każdym z trzech bloków wystarczyło jedno polecenie, podobnie jak dla najnowszego obrazu. Po zwiększeniu odchylenia do 0,2 rad w obu wariantach potrzeba było dwóch poleceń. Różnica dotyczyła chwili wysłania drugiego z nich. Dla starszego obrazu następowało to o jeden cykl decyzji później. Odpowiadające temu mediany wydłużenia czasu wyniosły 1,797 i 1,799 s.

Przyczynę tej różnicy można prześledzić w pierwszej próbie pierwszego bloku, pokazanej na rys. 3. Od pierwszej decyzji do następnego sprawdzenia polecenia przez program obsługi przegubów upłynęło 85 ms. Przy założeniu natychmiastowego rozpoczęcia trajektorii w tym momencie rampa powinna skończyć się w chwili 1585 ms. Zdjęcie wykorzystane do drugiej decyzji powstało w chwili 1586 ms. Między rejestracją tego zdjęcia a decyzją kierunek osi kamery zmienił się jeszcze o 6,44 mrad. Na wybranej klatce odległość środka znacznika od punktu zadanego wynosiła 1,70 px. Na sąsiednich klatkach wokół decyzji uzyskałem 5,60 i 5,63 px. Zapis orientacji potwierdza ruch w tym przedziale. Do rozdzielenia wpływu późniejszego rozpoczęcia trajektorii i uchybu nadążania potrzebny byłby także przebieg odniesienia z tej samej próby.

Znaczenie tego przykładu widać po zestawieniu go z badaniami przegubów. Przy wymuszeniu liniowym przez znaczną część ruchu utrzymywał się uchyb odpowiadający około 45 ms przesunięcia referencji. Jest to iloraz różnicy położeń i prędkości zadanej. Dodanie tej liczby do wieku zdjęcia jako stałego opóźnienia kamery byłoby błędem. Po zakończeniu rampy zmienia się prędkość, a iloraz traci dotychczasową interpretację. Rozpatrywanie osobno toru wizyjnego i odpowiedzi układu pozycjonowania, zgodnie z ujęciem [Corke’a i Gooda (1996)](https://doi.org/10.1109/70.538973), pozwoliło wskazać, które wielkości trzeba znać w chwili drugiej decyzji.

### 9.2. Dlaczego weryfikacja dała inny przebieg ruchu

Po odwróceniu kierunku startu ponownie stwierdziłem wydłużenie czasu centrowania. Weryfikacja podważyła jednak przypuszczenie, że zawsze wynika ono z odroczenia drugiego polecenia. W czterech z sześciu prób ze starszym obrazem program wydał drugie polecenie bez zwłoki o cały okres, po czym potrzebne było jeszcze trzecie. Dwa takie przypadki wystąpiły również przy powtórzeniu dotychczasowego kierunku. Samej zmiany przebiegu nie można więc przypisać odwróceniu kierunku ruchu.

Porównałem dokładniej próby z takim samym odchyleniem 0,2 rad, dotychczasowym kierunkiem, fazą nominalną 15 ms i minimalnym wiekiem obrazu 200 ms. W serii głównej podczas drugiej decyzji wykorzystano zdjęcia w wieku 213, 213 i 214 ms. W weryfikacji było to 232, 222 i 230 ms w kolejności bloków. Przy wieku 222 ms odczytano 2,01 px i wstrzymano korektę. Przy 232 i 230 ms odczytano odpowiednio 4,34 i 4,18 px, a przy trzeciej decyzji błąd na wybranym obrazie przekroczył 9 px. O wyniku porównania z progiem decydowało położenie znacznika na konkretnej klatce. Rozpatrywane przedziały wieku w obu seriach nie pokrywają się. Nie da się na tej podstawie wyznaczyć granicznego wieku zdjęcia ani oddzielić wpływu jego wieku od innych różnic w przebiegu prób.

W zadaniach z opóźnionym pomiarem [Bengtsson, Haage i Johansson (2002)](https://doi.org/10.1016/S1474-6670(17)33946-0) rozpatrują przewidywanie położenia przy ruchu obiektu, a [Liu i współautorzy (2024)](https://doi.org/10.3390/s24144626) wykorzystują historię cech obrazu i informację o prędkości robota. W moim doświadczeniu znacznik pozostawał nieruchomy. Obserwowane rozbieżności wystąpiły już podczas ruchu samej kamery. Zależność z podrozdziału 7.4 między zmierzonym obrotem a przesunięciem obrazu jest w tej sytuacji oczekiwana z geometrii rzutu. Nawet przy sprawdzeniu dopasowania na osobnym bloku korzystam z obrotu zarejestrowanego aż do chwili decyzji. Mały błąd dopasowania nie dowodzi skuteczności przewidywania ruchu.

### 9.3. Czas centrowania a końcowy błąd kątowy

Najkrótszy ruch wcale nie musiał kończyć się najmniejszym odchyleniem osi. Przy najnowszym obrazie i odchyleniu początkowym 0,1 rad po pierwszym poleceniu środek znacznika pozostawał już w paśmie tolerancji. Mediana końcowego błędu kątowego wyniosła 2,822 mrad dla każdej z faz. Dla początkowego odchylenia 0,2 rad pierwsza korekta nie wystarczała. Po drugiej mediany błędu końcowego wyniosły 0,635 i 0,595 mrad. Jeżeli wybrana klatka wskazuje położenie w paśmie, program w danym cyklu nie wysyła nowego polecenia. W następnym cyklu ponownie sprawdza warunek. W jego obrębie różne położenia końcowe spełniają ten sam warunek.

Dla minimalnego wieku 300 ms zależność między czasem a błędem końcowym zmieniała się wraz z warunkiem początkowym. Przy odchyleniu 0,1 rad i fazie 15 ms w każdym bloku czas się wydłużył, a końcowy błąd kątowy zmalał. Przy odchyleniu 0,2 rad i tej samej fazie w każdym bloku wzrosły obie wielkości. W pierwszym przypadku dodatkowy ruch zmniejszył odchylenie osi kamery od kierunku do środka znacznika, chociaż wcześniej znacznik był już w paśmie. Sam spadek błędu końcowego nie uzasadnia wyboru starszego obrazu. Przy innym położeniu początkowym zmienił się nawet znak różnicy błędu końcowego.

### 9.4. Czy wynik zależy od sposobu pomiaru

Po rozpoznaniu przesunięcia o pół piksela sprawdziłem ponownie chwile wejścia do pasma na wszystkich zapisanych klatkach serii głównej i weryfikacyjnej. Do obu składowych błędu dodałem po 0,5 px i ponownie zastosowałem promień 4 px oraz czas potwierdzenia 1,8 s. Jest to analiza dodatkowa wykonana po zakończeniu badań. Zmieniłem wyłącznie sposób oceny zarejestrowanych trajektorii. Polecenia pozostały takie, jakie rzeczywiście wysłano w symulacji.

W tabeli podaję najmniejszą i największą różnicę czasu w parach dla odchylenia o wartości bezwzględnej 0,2 rad. Od czasu uzyskanego przy minimalnym wieku 200 ms odjąłem czas dla najnowszego obrazu. W serii głównej sześć par pochodzi z dwóch faz, a w weryfikacyjnej z dwóch kierunków startu. Każda seria obejmuje trzy uruchomienia Gazebo.

Tabela 12. Zakres wydłużenia czasu centrowania przy zastosowaniu trzech kryteriów oceny. Źródło własne.

| Kryterium wejścia | Seria główna [s] | Weryfikacja [s] |
|---|---:|---:|
| Obraz, pierwotna definicja | 1,783–1,800 | 1,780–2,245 |
| Obraz po przeliczeniu współrzędnych | 1,764–1,816 | 1,813–2,263 |
| Kierunek osi z Gazebo | 1,790–1,800 | 1,797–2,242 |

Dla każdego z trzech kryteriów we wszystkich rozpatrywanych parach zarejestrowałem wydłużenie czasu. Odczyt kierunku osi pozwala sprawdzić wynik z pominięciem detektora, choć pochodzi z tej samej symulacji. Podobieństwo wyników zmniejsza prawdopodobieństwo, że obserwowane wydłużenie czasu jest wyłącznie skutkiem różnicy początków układów współrzędnych. W tych obliczeniach zachowałem jednak wszystkie pierwotne polecenia.

Osobno sprawdziłem, jak zmieniłoby się samo porównanie z progiem na zdjęciu użytym do drugiej decyzji. W serii głównej wynik zmienił stronę progu w czterech z 36 prób. Trzy z nich stanowiły cały zestaw dla odchylenia 0,2 rad, fazy 75 ms i minimalnego wieku 200 ms. Odległości 3,91, 3,81 i 3,74 px po przeliczeniu wyniosły odpowiednio 4,61, 4,52 i 4,45 px. Na każdej z tych trzech klatek zmiana sposobu liczenia błędu wystarczyłaby do wydania polecenia. Czwarty przypadek dotyczył wyniku 4,002 px z rys. 11. Po przeliczeniu otrzymałem 3,296 px. Zestawienie obejmuje te same zdjęcia w obu obliczeniach. Wpływ pierwszego polecenia na położenie kamery sprawdziłem w osobnej serii opisanej w podrozdziale 9.5.

Przy mniejszym odchyleniu początkowym znaczenie miała także ciągłość rejestracji. Dla 0,1 rad, fazy 75 ms i minimalnego wieku 200 ms w pierwszym bloku otrzymałem różnicę −1,567 s. Po dopuszczeniu przerw między klatkami do 100 ms różnica wyniosła −0,016 s, a przy ocenie z kierunku osi +0,001 s. Przyczyną tak dużej zmiany było późniejsze potwierdzenie wejścia do pasma w próbie odniesienia. Z kolei przy minimalnym wieku 300 ms, tym samym odchyleniu i tej samej fazie w jednym z trzech bloków różnica czasu wyniosła zaledwie 0,003 s. Wobec nominalnego odstępu 0,033 s między zdjęciami nie przypisuję tej pojedynczej różnicy znaczenia praktycznego.

[Zestawienie różnic wewnątrz bloków](dyskusja/roznice.csv) · [Sposób przeliczenia](dyskusja/README.md)

### 9.5. Porównanie dwóch wersji sterownika w zamkniętej pętli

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

Rys. 15. Fragment czterech przebiegów z pierwszego bloku. Pionowe linie oznaczają nominalne chwile drugiej i trzeciej decyzji. Punkt na każdej krzywej oznacza początek potwierdzonego pobytu w paśmie. Źródło własne, Python i Matplotlib.

Podczas pierwszego obrotu oś na krótko znalazła się w paśmie, po czym je opuściła. W pierwszym bloku przy minimalnym wieku 200 ms program A wykorzystał zdjęcie sprzed 210 ms. Odczytał na nim 3,803 px. Po przeliczeniu tego zdjęcia według reguły B otrzymałem 4,507 px. Tymczasem w osobnej próbie program B wykorzystał zdjęcie sprzed 231 ms, na którym odczytał 3,007 px. Na dwóch klatkach sąsiadujących z chwilą decyzji odległość wynosiła już 5,684 i 5,692 px. Program B odroczył więc korektę tak samo jak A.

We wszystkich sześciu próbach ze starszym obrazem drugie polecenie wysłano dopiero przy trzeciej decyzji, około 3,6 s od rozpoczęcia pomiaru. Przy najnowszym obrazie następowało to około 1,8 s od początku. W każdej próbie program wysłał łącznie dwa polecenia centrowania. W obrębie bloków wybór starszego zdjęcia wydłużał czas w A o 1,788 do 1,793 s, a w B o 1,790 do 1,795 s. Mediany różnic wyniosły odpowiednio 1,793 i 1,795 s.

Wersja B weszła do pasma wcześniej w każdej z sześciu par. Dla najnowszego obrazu mediana skrócenia czasu wyniosła 182 ms, a dla starszego 180 ms. Żeby wyjaśnić tę różnicę, po pomiarach sprawdziłem kąt w chwili drugiej decyzji. Dla A wynosił od 5,777 do 5,786 mrad, a dla B od 5,143 do 5,150 mrad. Już po pierwszym poleceniu w próbach z wersją B kierunek osi był więc bliższy granicy pasma. Od opublikowania drugiego polecenia do wejścia do pasma upłynęło w A od 700 do 712 ms, a w B od 516 do 526 ms. Do wyjaśnienia krótszego czasu nie trzeba zakładać zmiany dynamiki napędu.

Oceniając ruch wyłącznie z obrazów, w drugim bloku uzyskałbym dla starszych zdjęć przeciwny wynik. W B odstęp 99 ms między klatkami z chwil 4,807 i 4,906 s przerwał potwierdzanie. Przy dopuszczalnej przerwie 2/30 s czas w B był o 577 ms dłuższy niż w A. Przy dopuszczalnej przerwie 100 ms był o 182 ms krótszy. Z ciągłego zapisu osi otrzymałem w tej parze skrócenie o 180 ms. Ten przykład pokazuje, jak przerwa w obserwacji może zmienić nawet znak porównania dwóch wersji.

W drugiej decyzji rzeczywiste zakresy wieku zdjęć w A i B nie pokrywały się przy żadnym ze sposobów wyboru klatki. Z tego względu nie przypisuję całej różnicy odczytów na wybranych zdjęciach zmianie współrzędnych. Zapis osi pozwala natomiast stwierdzić, że różnica ustawienia wystąpiła już w chwili drugiej decyzji. Próby dotyczą jednego celowo wybranego ustawienia. Nie sprawdzałem w tej serii, jak zmieni się liczba dodatkowych ruchów przy fazie 15 ms.

[Próby i opis obliczeń](wspolrzedne/README.md) · [Różnice w parach](wspolrzedne/seria_01/pary.csv)

### 9.6. Zakres stosowalności wyników

W Gazebo mogłem zmienić sposób wyboru zdjęcia, zachowując położenie znacznika, geometrię kamery i parametry ruchu. Po każdej decyzji kamera wykonywała ruch i dostarczała następne obrazy z nowego położenia. Tego sprzężenia nie odtworzyłbym przez ponowne przetworzenie jednego nagrania. Jednocześnie wyznaczałem kierunek osi obserwacji bez korzystania z wyniku detekcji. Te dwie możliwości uzasadniają zastosowanie symulatora do postawionego pytania.

Ograniczeniem jest sposób wprowadzania zwłoki. Wybierałem starsze zdjęcie z bufora przy zachowanym nominalnym rytmie decyzji. W rzeczywistym układzie długie przetwarzanie obrazu może dodatkowo opóźniać podjęcie decyzji lub prowadzić do utraty następnych zdjęć. W przeprowadzonych badaniach oba zjawiska nie były niezależnie wymuszane. Minimalny wiek 200 i 300 ms wybrałem tak, aby w pobliżu końca zadanej trajektorii o czasie 1,5 s porównać zdjęcia rejestrowane w różnych chwilach. Okres decyzji wynosił 1,8 s. Przy innych czasach trajektorii i decyzji ten sam wiek obrazu może odpowiadać innemu etapowi ruchu.

W seriach centrowania opisanych w rozdziałach 6 do 9 dysponuję trzema powtórzeniami każdego warunku w oddzielnych uruchomieniach. Warunki w obrębie jednego uruchomienia mają wspólne środowisko wykonania. Ponadto w serii głównej porównania dla 200 i 300 ms korzystają z tej samej próby odniesienia w danym bloku, przy tej samej fazie i odchyleniu. Nie traktuję tych różnic ani tysięcy kolejnych klatek jako niezależnych powtórzeń. Rozstępy w tabeli opisują zaobserwowane wartości. Nie określają przedziału, w którym musi znaleźć się wynik kolejnej próby.

Stały kolor znacznika i brak zasłonięć ułatwiły analizę czasu. W pilotażu zakłóceń przetwarzałem pojedyncze ujęcie, więc nie sprawdziłem, jak szum zmieni przebieg całego ruchu. Podobnie mała zmiana odpowiedzi po dociążeniu modułu dotyczy tylko przegubów sterowanych pozycyjnie w tym modelu. Bez pomiaru momentu i bez doświadczenia na rzeczywistym stanowisku wyniki nie wystarczają do oceny obciążalności napędu ani dokładności fizycznego gimbala.

## 10. Wnioski końcowe

W badanym układzie wpływ wieku zdjęcia na czas centrowania zależał od położenia początkowego kamery. Dla nominalnego odchylenia o wartości bezwzględnej 0,2 rad wybór zdjęcia w wieku co najmniej 200 ms wydłużył centrowanie we wszystkich porównaniach serii głównej i weryfikacyjnej. Dla odchylenia 0,1 rad w serii głównej przy takim samym sposobie wyboru zdjęcia wystarczało jedno polecenie, a w pomiarze z orientacji kamery różnice czasu mieściły się w granicach od −5 do +5 ms.

W próbach z dłuższym czasem centrowania zaobserwowałem dwa przebiegi działania sterownika. Gdy na starszej klatce znacznik znajdował się w paśmie, potrzebna korekta mogła zostać przesunięta o jeden okres decyzji. Gdy odległość przekraczała próg zarówno na zdjęciu wybranym, jak i na bieżących klatkach, pozostawała możliwość zmiany kierunku błędu. W czterech z sześciu prób weryfikacyjnych ze starszym obrazem zarejestrowałem wówczas trzecie polecenie. Do rozróżnienia tych przypadków potrzebne były obie współrzędne znacznika i czasy kolejnych decyzji.

Zmiana wieku zdjęcia nie powodowała jednokierunkowej zmiany końcowego błędu kątowego. Przy minimalnym wieku 300 ms i fazie 15 ms błąd końcowy malał dla odchylenia 0,1 rad, a wzrastał dla 0,2 rad w porównaniu z najnowszym obrazem. Z tego względu przy ocenie centrowania podaję łącznie czas wejścia do pasma i odchylenie osi po zakończeniu ruchu.

Różnicę około 0,7 px między detekcją a rzutem geometrycznym w przeważającej części wyjaśniło przesunięcie początku współrzędnych o pół piksela w obu osiach. Po przeliczeniu współrzędnych mediana rozbieżności w ostatniej sekundzie 12 prób weryfikacyjnych zmalała z 0,736 do 0,041 px. Wartość 0,041 px opisuje zgodność dwóch sposobów wyznaczenia środka znacznika. Zmierzony w tych samych próbach końcowy błąd ustawienia osi wyniósł od 0,558 do 0,745 mrad.

Po ujednoliceniu współrzędnych w sterowniku końcowy błąd ustawienia osi zmalał we wszystkich sześciu parach nowych prób. Przy najnowszym obrazie mediana zmniejszenia błędu w parach wyniosła 0,592 mrad, a przy minimalnym wieku 200 ms wyniosła 0,463 mrad. Dla odchylenia +0,2 rad i fazy 75 ms zmiana ta skróciła czas wejścia do pasma w badanych parach o 178 do 185 ms. Przy starszym obrazie obie wersje nadal odkładały korektę o jeden okres decyzji. Ujednolicenie współrzędnych zmniejszyło zatem błąd końcowy, ale w sprawdzonym ustawieniu nie usunęło skutku wyboru starszej klatki.

W ocenie takiego układu istotne jest zachowanie znacznika czasu zdjęcia wykorzystanego do decyzji wraz z wynikiem pomiaru i treścią wydanego polecenia. Sam zapis końcowego ustawienia kamery nie pozwoliłby rozpoznać odroczonych korekt. Z kolei przy ocenie czasu wyłącznie z obrazów przerwa w rejestracji mogła odwrócić wynik porównania. Wnioski ograniczam do badanego modelu, ustalonej tolerancji i ruchu kamery względem widocznego, nieruchomego znacznika. Z tych prób nie wynika dopuszczalny czas przetwarzania obrazu na rzeczywistym stanowisku.

## Bibliografia

### Publikacje naukowe

Bengtsson J., Haage M., Johansson R. (2002). [Variable Time Delays in Visual Servoing and Task Execution Control](https://doi.org/10.1016/S1474-6670(17)33946-0). *IFAC Proceedings Volumes*, 35(2), s. 229–234.

Casini D., Blaß T., Lütkebohle I., Brandenburg B. B. (2019). [Response-Time Analysis of ROS 2 Processing Chains Under Reservation-Based Scheduling](https://doi.org/10.4230/LIPIcs.ECRTS.2019.6). *31st Euromicro Conference on Real-Time Systems*, LIPIcs, 133, s. 6:1–6:23.

Chaumette F., Hutchinson S. (2006). [Visual Servo Control. I. Basic Approaches](https://doi.org/10.1109/MRA.2006.250573). *IEEE Robotics and Automation Magazine*, 13(4), s. 82–90.

Corke P. I., Good M. C. (1996). [Dynamic Effects in Visual Closed-Loop Systems](https://doi.org/10.1109/70.538973). *IEEE Transactions on Robotics and Automation*, 12(5), s. 671–683.

Davis J., Chen X. (2003). [Calibrating Pan-Tilt Cameras in Wide-Area Surveillance Networks](https://doi.org/10.1109/ICCV.2003.1238329). *Proceedings of the Ninth IEEE International Conference on Computer Vision*, s. 144–149.

Günzel M., Teper H., Chen K.-H., von der Brüggen G., Chen J.-J. (2023). [On the Equivalence of Maximum Reaction Time and Maximum Data Age for Cause-Effect Chains](https://doi.org/10.4230/LIPIcs.ECRTS.2023.10). *35th Euromicro Conference on Real-Time Systems*, LIPIcs, 262, s. 10:1–10:22.

Haage M. (2010). [On the Programming and System Integration of Robots in Flexible Manufacturing](https://fileadmin.cs.lth.se/cs/Personal/Mathias_Haage/phdthesis_mathias_C5.pdf). Rozprawa doktorska, Lund University, rozdz. 2. ISBN 978-91-7473-050-0.

Henriksson D., Olsson T. (2004). [Maximizing the Use of Computational Resources in Multi-Camera Feedback Control](https://doi.org/10.1109/RTTAS.2004.1317282). *10th IEEE Real-Time and Embedded Technology and Applications Symposium*, s. 360–367.

Hutchinson S., Hager G. D., Corke P. I. (1996). [A Tutorial on Visual Servo Control](https://doi.org/10.1109/70.538972). *IEEE Transactions on Robotics and Automation*, 12(5), s. 651–670.

Khan M. M., Nahiyan M. H. A., Rahman M. S., Anik F. I. (2026). [Manipulator Control Using CSRT Algorithm in Image-Based Visual Servoing Technique and ROS 2 Tools](https://doi.org/10.1155/joro/9230273). *Journal of Robotics*, 2026(1), art. 9230273.

Liu C., Ye C., Shi H., Lin W. (2024). [Discrete-Time Visual Servoing Control with Adaptive Image Feature Prediction Based on Manipulator Dynamics](https://doi.org/10.3390/s24144626). *Sensors*, 24(14), art. 4626.

Luhmann T. (2014). [Eccentricity in Images of Circular and Spherical Targets and its Impact to 3D Object Reconstruction](https://doi.org/10.5194/isprsarchives-XL-5-363-2014). *The International Archives of the Photogrammetry, Remote Sensing and Spatial Information Sciences*, XL-5, s. 363–370.

Tahri O., Chaumette F. (2005). [Point-Based and Region-Based Image Moments for Visual Servoing of Planar Objects](https://doi.org/10.1109/TRO.2005.853500). *IEEE Transactions on Robotics*, 21(6), s. 1116–1127.

Yates R. D., Sun Y., Brown D. R. III, Kaul S. K., Modiano E., Ulukus S. (2021). [Age of Information: An Introduction and Survey](https://doi.org/10.1109/JSAC.2021.3065072). *IEEE Journal on Selected Areas in Communications*, 39(5), s. 1183–1210.

Zhang Z. (2000). [A Flexible New Technique for Camera Calibration](https://doi.org/10.1109/34.888718). *IEEE Transactions on Pattern Analysis and Machine Intelligence*, 22(11), s. 1330–1334.

### Dokumentacja techniczna i metodyka doświadczeń

Foote T. [Clock and Time](https://design.ros2.org/articles/clock_and_time.html). ROS 2 Design, dostęp 22.12.2026.

Foote T., Purvis M. [REP 103. Standard Units of Measure and Coordinate Conventions](https://github.com/ros-infrastructure/rep/blob/master/rep-0103.rst). ROS, dostęp 22.12.2026.

Gazebo Sim 8. [Create System Plugins](https://gazebosim.org/api/sim/8/createsystemplugins.html). Interfejs ISystemPostUpdate, dostęp 22.12.2026.

Gazebo Sim 8. [Namespace Reference](https://gazebosim.org/api/sim/8/namespacegz_1_1sim.html). Funkcja worldPose, dostęp 22.12.2026.

Khronos Group. [The OpenGL Shading Language. Built-In Language Variables](https://github.com/KhronosGroup/GLSL/blob/main/chapters/variables.adoc). Opis gl_FragCoord, dostęp 23.12.2026.

NIST/SEMATECH. [Randomized Block Designs](https://www.itl.nist.gov/div898/handbook/pri/section3/pri332.htm). *e-Handbook of Statistical Methods*, rozdz. 5.3.3.2, dostęp 22.12.2026.

OpenCV. [Connected Components, CCStatsOp](https://github.com/opencv/opencv/blob/4.x/modules/imgproc/src/connectedcomponents.cpp). Kod biblioteki, gałąź 4.x, dostęp 23.12.2026.

ROS 2 Jazzy. [sensor_msgs/CameraInfo](https://github.com/ros2/common_interfaces/blob/jazzy/sensor_msgs/msg/CameraInfo.msg). Definicja komunikatu, dostęp 22.12.2026.

ROS 2 Jazzy. [sensor_msgs/Image](https://github.com/ros2/common_interfaces/blob/jazzy/sensor_msgs/msg/Image.msg). Definicja komunikatu, dostęp 22.12.2026.

ros2_control. [gz_ros2_control](https://control.ros.org/jazzy/doc/gz_ros2_control/doc/index.html). Jazzy, część Position Command Interface, dostęp 22.12.2026.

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

$J$ • moment bezwładności względem rozpatrywanej osi [kg·m²].

$t_i,t_q,t_d$ • chwile rejestracji obrazu, pomiaru przegubów i rozpoczęcia decyzji [s].

$A_i,A_q,A_{\min}$ • wiek obrazu, wiek stanu i zadany minimalny wiek obrazu [s].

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

## Załącznik A. Zestawienie danych i programów

Podstawą obliczeń jest wersja 19431b1b73afa7f795916062ec45b65de7f11e48 repozytorium PiotrIdz/dev_ws. Poniższe ścieżki podaję względem katalogu głównego tej wersji. Do ponownego przeliczenia wyników służą zapisane pliki. Nowe uruchomienie symulatora może zmienić chwile dostępności zdjęć.

**Detekcja i geometria.** W katalogu praca/pilotaz znajdują się klatka odniesienia, skrypt nakładający zakłócenia oraz wyniki dla kolejnych realizacji. Plik camera_projection.csv i program praca/teoria/geometria.py służą do porównania rzutu środka kuli ze środkiem jej sylwetki.

**Dynamika.** W katalogu praca/dynamika zapisano przebiegi zadane i zmierzone, wyniki dla poszczególnych osi oraz porównanie wariantów obciążenia. Pomiar 04 jest wspólny dla analizy czasu trajektorii i porównania obciążenia.

**Centrowanie.** Pilotaż znajduje się w praca/opoznienia/seria_01, seria główna w praca/faza/seria_01, weryfikacja w praca/weryfikacja/seria_02, a porównanie wersji programu w praca/wspolrzedne/seria_01. W obrębie serii próbę identyfikują łącznie numer bloku i numer ruchu. Pliki z nazwą obrazy zawierają współrzędne detekcji. Pełnego nagrania ruchu nie przechowywałem.

**Kontrola wyników.** W katalogu praca/dyskusja znajdują się skrypt ponownej oceny czasu oraz tabele różnic i decyzji. Obliczenia dotyczą wyłącznie serii głównej i weryfikacyjnej. W katalogach obu serii oraz porównania wersji programu zachowałem plany pomiarów i instrukcje odtworzenia.

**Model i programy.** W katalogu src/rws_1 znajdują się opis modelu, świat, konfiguracja sterowania, wtyczka pomiarowa i program centrowania. W katalogu src/rws_control znajduje się program obsługi poleceń przegubów. Pliki pomiarowe i skrypty analizy są powiązane z tą wersją modelu.
