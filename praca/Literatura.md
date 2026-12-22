# Literatura do pracy

[Plik BibTeX do importu w Zotero](bibliografia.bib) zawiera publikacje i dokumentację techniczną. Poniżej zapisuję, do czego służy każda pozycja. Własne wyniki liczbowe pochodzą z danych eksperymentalnych. Nie przypisuję ich autorom publikacji.

## Od czego zacząć

1. **F. Chaumette, S. Hutchinson (2006)**, [Visual Servo Control. I. Basic Approaches](https://doi.org/10.1109/MRA.2006.250573), s. 82–90. [Tekst udostępniony przez autora](https://faculty.cc.gatech.edu/~seth/ResPages/pdfs/ChaHut06.pdf). Na s. 82 odszukaj definicję błędu cech obrazu i porównaj ją z naszymi kolumnami du, dv. Do rozdziału o sprzężeniu wizyjnym. W projekcie używamy uproszczonej korekty kątowej, nie odtwarzamy całego regulatora z artykułu.
2. **S. Hutchinson, G. D. Hager, P. I. Corke (1996)**, [A Tutorial on Visual Servo Control](https://doi.org/10.1109/70.538972), s. 651–670. [Kopia na stronie Johns Hopkins](https://www.cs.jhu.edu/~hager/Public/Publications/TutorialTRA96.pdf). Odszukaj omówienie opóźnień i różnych okresów próbkowania pod koniec artykułu. Do opisu drogi od wykonania zdjęcia do polecenia ruchu.
3. **J. Bengtsson, M. Haage, R. Johansson (2002)**, [Variable Time Delays in Visual Servoing and Task Execution Control](https://doi.org/10.1016/S1474-6670(17)33946-0), s. 229–234. Na podstawie [streszczenia w repozytorium Uniwersytetu w Lund](https://portal.research.lu.se/en/publications/variable-time-delays-in-visual-servoing-and-task-execution-contro-2/) można uzasadnić rozróżnienie opóźnienia nominalnego i zmiennego. Autorzy badają inne stanowisko z poruszającym się obiektem. Przed opisaniem ich metody lub wyników trzeba przeczytać pełny artykuł. Nie przenosimy stamtąd wartości czasów do naszego pilotażu.

## Jak czytać rozdział 2

Przy każdym artykule zapisuję, z jakiej części korzystałem. Tam, gdzie podstawą jest streszczenie, ograniczam się do przedmiotu pracy i ogólnej zasady metody. Własne wzory dla gimbala i liczby z pomiarów można sprawdzić bez dostępu do wydawnictw.

### Ustawienie kamery i środek znacznika

**Z. Zhang (2000)**. [A Flexible New Technique for Camera Calibration](https://doi.org/10.1109/34.888718). [Streszczenie na stronie autora](https://www.microsoft.com/en-us/research/publication/a-flexible-new-technique-for-camera-calibration/). W podrozdziale 2.2 wykorzystuję opis wzorca płaskiego oglądanego pod różnymi kątami. Zastanów się, które parametry należałoby wyznaczyć po zamontowaniu prawdziwej kamery. W Gazebo gotową macierz K dostajemy wraz z opisem obrazu.

**J. Davis i X. Chen (2003)**. [Calibrating Pan-Tilt Cameras in Wide-Area Surveillance Networks](https://doi.org/10.1109/ICCV.2003.1238329). [Artykuł w materiałach konferencji](https://lear.inrialpes.fr/people/triggs/events/iccv03/cdrom/iccv03/0144_davis.pdf). We wstępie i na rysunku 1 porównaj model obrotu wokół środka rzutów z modelem o dowolnych osiach. Narysuj z góry naszą podstawę i zaznacz przesunięcie poprzeczne 0,40 m. W równaniu na C w podrozdziale 2.4 sprawdź, który wektor zmienia się przy samej elewacji.

**O. Tahri i F. Chaumette (2005)**. [Point-Based and Region-Based Image Moments for Visual Servoing of Planar Objects](https://doi.org/10.1109/TRO.2005.853500). Ze streszczenia wykorzystuję podział według sposobu wyznaczania momentów. W podrozdziale 2.5 potrzebne są tylko powierzchnia i dwa momenty pierwszego rzędu. Przygotuj na kartce prostokąt z pikseli i dopisz jeden piksel przy prawym brzegu. Porównaj ponownie obliczoną średnią ze wzorem na zmianę środka.

**T. Luhmann (2014)**. [Eccentricity in Images of Circular and Spherical Targets and its Impact to 3D Object Reconstruction](https://isprs-archives.copernicus.org/articles/XL-5/363/2014/). Ze streszczenia pochodzi rozróżnienie środka elipsy i rzutu środka obiektu. W podrozdziale 2.5 wychodzę od styczności promienia do kuli i samodzielnie przeliczam różnicę w pikselach. Przy odtwarzaniu obliczeń istotny jest warunek widoczności całej sylwetki. Fragment kuli zasłonięty innym obiektem zmieni środek maski.

### Ruch gimbala, czas i decyzja

**P. I. Corke i M. C. Good (1996)**. [Dynamic Effects in Visual Closed-Loop Systems](https://doi.org/10.1109/70.538973). We wstępie i opisie wariantów sterowania osiami zwróć uwagę na wielkość zadaną w pętli wewnętrznej. W podrozdziale 2.7 porównuję dwa proste modele odpowiedzi na rampę. Ich parametry służą do interpretacji przebiegów. Nie są parametrami manipulatora autorów.

**R. D. Yates i współautorzy (2021)**. [Age of Information: An Introduction and Survey](https://doi.org/10.1109/JSAC.2021.3065072). [Tekst artykułu](https://spinlab.wpi.edu/pubs/Yates_JSAC_2021.pdf). Zacznij od definicji wieku informacji we wprowadzeniu. Jeżeli w chwili 1,80 s w buforze są zdjęcia z 1,59 i 1,77 s, wiek najświeższej informacji wynosi 30 ms. Przy wymaganym minimum 200 ms program wybierze zdjęcie w wieku 210 ms. Oba wyniki dotyczą tego samego bufora.

**D. Casini i współautorzy (2019)**. [Response-Time Analysis of ROS 2 Processing Chains Under Reservation-Based Scheduling](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.ECRTS.2019.6). W streszczeniu sprawdź założenia dotyczące przydziału czasu procesora i wersji ROS 2. W pracy mierzę odstępy czasu symulacji w Jazzy. Z największego odstępu zarejestrowanego w próbach nie wynika gwarancja dotrzymania terminu na innym komputerze.

**M. Günzel i współautorzy (2023)**. [On the Equivalence of Maximum Reaction Time and Maximum Data Age for Cause-Effect Chains](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.ECRTS.2023.10). W streszczeniu zwróć uwagę na słowo „maximum” i sposób powiązania kolejnych wykonań zadań. Przed porównaniem dwóch miar czasu zaznacz ich początek i koniec. W naszej pracy chwila wykonania zdjęcia, decyzja i potwierdzenie centrowania to trzy odrębne zdarzenia.

**C. Liu, C. Ye, H. Shi i W. Lin (2024)**. [Discrete-Time Visual Servoing Control with Adaptive Image Feature Prediction Based on Manipulator Dynamics](https://www.mdpi.com/1424-8220/24/14/4626). Wykorzystałem streszczenie i wnioski z części 5. Przy lekturze porównaj informacje dostępne przed wyznaczeniem prognozy z tymi, które odczytujemy po zakończeniu próby w podrozdziale 7.4. Niski błąd dopasowania do zmierzonego już obrotu kamery nie mówi, jak trafnie przewidzielibyśmy ten obrót.

## Sprawdzenie rachunku z podrozdziałów 2.5 i 7.4

Z katalogu głównego repozytorium uruchom w Pythonie 3 z NumPy i Matplotlib

```bash
python3 praca/teoria/geometria.py
```

[Skrypt](teoria/geometria.py) najpierw czyta [test projekcji](../camera_projection.csv). W tym pliku zachował się rzut wyznaczony z transformacji TF w chwili obrazu. Do oszacowania samego mnożnika we wzorze na przesunięcie przyjmuję nominalną głębokość 4,86 m. Potem dla każdej z 36 prób odtwarzam wartość kolumny projekcja_px z [zestawienia serii](faza/seria_01/proby.csv) i powtarzam rachunek dla środka elipsy. Porównanie dotyczy median współrzędnych z ostatniej sekundy. To dodatkowe obliczenie po zakończeniu doświadczenia. Protokół i kryterium centrowania pozostały bez zmian.

## Dokumentacja stanowiska

- [T. Foote, Clock and Time](https://design.ros2.org/articles/clock_and_time.html), części ROS Time i Default Time Source. Wyjaśnia działanie zegara symulacji i ograniczenia dystrybucji czasu.
- [Image.msg](https://github.com/ros2/common_interfaces/blob/jazzy/sensor_msgs/msg/Image.msg), komentarz przy nagłówku. Znacznik powinien opisywać akwizycję. Nie gwarantuje synchronizacji wszystkich strumieni.
- [CameraInfo.msg](https://github.com/ros2/common_interfaces/blob/jazzy/sensor_msgs/msg/CameraInfo.msg), opis macierzy K oraz układu optycznego. Do geometrii obrazu i interpretacji ogniskowej w pikselach.
- [gz_ros2_control](https://control.ros.org/jazzy/doc/gz_ros2_control/doc/index.html), sekcja Position Command Interface. Do interpretacji eksperymentu ze zmianą masy i ograniczeń modelu. Lokalna wersja pakietu podczas pilotażu to 1.2.17.

## Zasada uzupełniania

Przy kolejnych doświadczeniach dopisuję źródło, identyfikator DOI lub adres dokumentacji, zakres lektury i tezę, którą można poprzeć. Numer strony konkretnego twierdzenia wpisuję po sprawdzeniu pełnego tekstu. Publikacje naukowe służą do dyskusji metod, dokumentacja do opisu implementacji. Przed oddaniem pracy trzeba ujednolicić styl cytowań w całym tekście.

## Geometria i plan serii głównej

1. **T. Foote i M. Purvis**, [REP 103, Standard Units of Measure and Coordinate Conventions](https://github.com/ros-infrastructure/rep/blob/master/rep-0103.rst). W Coordinate Frame Conventions porównaj osie korpusu oraz ramki z przyrostkiem optical. Ułatwia sprawdzenie znaków współrzędnych. Ta konwencja nie określa parametrów kalibracji naszej kamery.
2. **Gazebo Sim 8**, [funkcja worldPose](https://gazebosim.org/api/sim/8/namespacegz_1_1sim.html) oraz [Create System Plugins](https://gazebosim.org/api/sim/8/createsystemplugins.html). Wyszukaj worldPose i ISystemPostUpdate. Uzasadniają sposób pobrania stanu encji sensora po kroku symulacji. Stan encji i chwila renderowania klatki są różnymi obserwacjami.
3. **NIST/SEMATECH**, [e-Handbook of Statistical Methods, 5.3.3.2. Randomized block designs](https://www.itl.nist.gov/div898/handbook/pri/section3/pri332.htm). Przeczytaj opis blokowania i losowania kolejności. U nas blokiem jest jedno uruchomienie Gazebo, a w każdym bloku pojawiają się wszystkie kombinacje czynników. To zastosowanie zasady planowania doświadczeń. Liczba trzech uruchomień jest decyzją projektową, nie rekomendacją NIST.

## Współrzędne środka piksela

- [OpenCV, connectedcomponents.cpp](https://github.com/opencv/opencv/blob/4.x/modules/imgproc/src/connectedcomponents.cpp). W strukturze CCStatsOp wyszukaj fragmenty z integral.x, integral.y oraz centroid. Widać, że funkcja sumuje numery kolumn i wierszy i dzieli je przez liczbę pikseli obszaru. Do sprawdzenia lokalnej wersji 4.6.0 służy test masek w [test_weryfikacja.py](weryfikacja/test_weryfikacja.py).
- [Khronos Group, specyfikacja GLSL](https://github.com/KhronosGroup/GLSL/blob/main/chapters/variables.adoc). Odszukaj opis gl_FragCoord i pixel_center_integer. Wynika z niego, skąd bierze się pół piksela w domyślnych współrzędnych okna. Kierunek pionowej osi obrazu trzeba rozpatrywać osobno. Sam opis standardu nie przesądza, jakie przekształcenia wykonano do chwili przekazania obrazu do ROS. Dlatego w [kontroli osi](weryfikacja/kontrola_osi.py) porównuję położenie symetrycznej figury z rzeczywistym komunikatem CameraInfo.
